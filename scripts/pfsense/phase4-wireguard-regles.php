<?php
/*
 * hb_lab : côté pfSense de la Phase 4 (+ règles agents Wazuh de la Phase 7). Exécuté sur pfSense par
 * scripts/phase4-pfsense.py : php /tmp/hb_phase4.php /tmp/hb_wg.json  (le JSON contient les clés, supprimé après).
 * $argv est vidé avant les require : wg_service.inc démarre son mode service dès que $argv[1] existe.
 * Idempotent : relançable sans doublon (règles repérées par leur description, tunnel/peer réutilisés).
 */
$hb_json = isset($argv[1]) ? $argv[1] : "/tmp/hb_wg.json";
$argv = array();
$argc = 0;
require_once("config.inc");
require_once("filter.inc");
require_once("util.inc");
require_once("/usr/local/pkg/wireguard/includes/wg.inc");

$k = json_decode(file_get_contents($hb_json), true);
$out = array();

/* ---------- WireGuard : tunnel + peer ---------- */
wg_globals();
global $wgg;
$tun_idx = '';
foreach ((array)$wgg['tunnels'] as $i => $t) { if ($t['name'] == 'tun_wg0') { $tun_idx = $i; } }
$r = wg_do_tunnel_post(array(
	'index' => $tun_idx, 'enabled' => 'yes', 'descr' => 'hb magasin 13 vers hb_pos-srv',
	'listenport' => '51820', 'privatekey' => $k['pfsense_priv'], 'mtu' => '',
	'address0' => '10.200.13.2', 'address_subnet0' => '24', 'address_descr0' => 'hb tunnel'));
$out[] = 'tunnel : ' . (empty($r['input_errors']) ? 'ok ' . $r['pconfig']['name'] : implode(' | ', $r['input_errors']));

wg_globals();
$peer_idx = '';
foreach ((array)$wgg['peers'] as $i => $p) { if ($p['descr'] == 'hb_pos-srv') { $peer_idx = $i; } }
$r = wg_do_peer_post(array(
	'index' => $peer_idx, 'enabled' => 'yes', 'tun' => 'tun_wg0', 'descr' => 'hb_pos-srv',
	'endpoint' => '192.168.237.50', 'port' => '51820', 'persistentkeepalive' => '25',
	'publickey' => $k['pos_pub'], 'presharedkey' => $k['psk'],
	'address0' => '10.200.13.1', 'address_subnet0' => '32', 'address_descr0' => 'hb_pos-srv'));
$out[] = 'peer : ' . (empty($r['input_errors']) ? 'ok' : implode(' | ', $r['input_errors']));

$r = wg_do_settings_post(array('enable' => 'yes', 'keep_conf' => 'yes', 'interface_group' => 'all',
	'resolve_interval_track' => 'no', 'hide_secrets' => 'yes', 'hide_peers' => 'no'));
$out[] = 'service : ' . (empty($r['input_errors']) ? 'ok' : implode(' | ', $r['input_errors']));
wg_tunnel_sync(array('tun_wg0'), true);

/* ---------- Règles de pare-feu ---------- */
$rules = config_get_path('filter/rule', array());

function hb_rule($iface, $type, $descr, $src, $dst, $proto = null, $port = null, $disabled = false, $log = false, $dst_not = false) {
	$r = array('type' => $type, 'interface' => $iface, 'ipprotocol' => 'inet', 'descr' => $descr,
		'tracker' => (string)(1765900000 + crc32($descr) % 99999));
	if ($proto) { $r['protocol'] = $proto; }
	$r['source'] = ($src == 'any') ? array('any' => '') : array('address' => $src);
	$r['destination'] = ($dst == 'any') ? array('any' => '') : array('address' => $dst);
	if ($dst_not) { $r['destination']['not'] = ''; }
	if ($port) { $r['destination']['port'] = $port; }
	if ($disabled) { $r['disabled'] = ''; }
	if ($log) { $r['log'] = ''; }
	$r['created'] = array('time' => (string)time(), 'username' => 'hb_lab script');
	return $r;
}
function hb_find($rules, $descr) {
	foreach ($rules as $i => $r) { if (html_entity_decode($r['descr']) == $descr) { return $i; } }
	return null;
}
/* insère (ou remplace) une règle juste avant la première règle de blocage de l'interface */
function hb_put(&$rules, $rule, &$out) {
	$i = hb_find($rules, $rule['descr']);
	if ($i !== null) { $rule['tracker'] = $rules[$i]['tracker']; $rules[$i] = $rule; $out[] = "regle maj : {$rule['descr']}"; return; }
	$pos = count($rules);
	foreach ($rules as $j => $r) {
		if ($r['interface'] == $rule['interface'] && $r['type'] == 'block' && !isset($r['floating'])) { $pos = $j; break; }
	}
	array_splice($rules, $pos, 0, array($rule));
	$out[] = "regle ajoutee : {$rule['descr']}";
}

// 1. Règle caisse d'origine (la règle avait été transformée à la main en « caisse -> tout »)
hb_put($rules, hb_rule('lan', 'pass', 'Caisses -> pos-srv SQL 6543 (tunnel)', 'NET_CAISSES', 'POS_WG', 'tcp', 'PORT_POS'), $out);
// 2. Exception Internet de la caisse, DÉSACTIVÉE, limitée à Internet (tout sauf RFC1918), journalisée
hb_put($rules, hb_rule('lan', 'pass', 'TEMPORAIRE - Internet caisse-01 (desactivee par defaut)', '10.13.10.10', 'RFC1918', null, null, true, true, true), $out);
// 3. Agents Wazuh (Phase 7) : 1514-1515/tcp vers hb_wazuh seulement
hb_put($rules, hb_rule('lan', 'pass', 'Caisses -> Wazuh agent 1514-1515', 'NET_CAISSES', '10.13.99.10', 'tcp', '1514-1515'), $out);
hb_put($rules, hb_rule('opt1', 'pass', 'Personnel -> Wazuh agent 1514-1515', 'NET_STAFF', '10.13.99.10', 'tcp', '1514-1515'), $out);
hb_put($rules, hb_rule('WireGuard', 'pass', 'Tunnel : pos-srv -> Wazuh agent 1514-1515', '10.200.13.1', '10.13.99.10', 'tcp', '1514-1515'), $out);

config_set_path('filter/rule', $rules);
write_config('hb_lab : Phase 4 WireGuard + regles agents Wazuh, regle caisse restauree');
filter_configure_sync();
$out[] = 'filtre recharge';
echo implode("\n", $out) . "\n";
