#!/bin/bash
# hb_wazuh : installation all-in-one officielle (indexer + manager + dashboard), Wazuh 4.14.
# Exécuté dans la VM par vmrun (sudo). Les mots de passe générés restent dans la VM
# (/root/wazuh-install-files.tar) ; le script hôte récupère seulement le mot de passe admin du dashboard dans secrets/.env.
set -euo pipefail
LOG=/var/log/hb_wazuh-install.log
exec >>"$LOG" 2>&1
echo "== $(date -Is) debut"
cd /root
curl -sSfO https://packages.wazuh.com/4.14/wazuh-install.sh
# 3 essais : une panne DNS passagère fait échouer l'installeur, qui nettoie tout (vu le 16/12 sur Filebeat)
for essai in 1 2 3; do
  echo "== essai $essai"
  if bash ./wazuh-install.sh -a -i -o; then break; fi
  [ "$essai" = 3 ] && { echo "== echec apres 3 essais"; exit 1; }
  sleep 30
done
# Réception syslog du pfSense (UDP 514) depuis le VLAN 99 uniquement
python3 - <<'PY'
p='/var/ossec/etc/ossec.conf'
s=open(p).read()
bloc='''  <remote>
    <connection>syslog</connection>
    <port>514</port>
    <protocol>udp</protocol>
    <allowed-ips>10.13.99.1</allowed-ips>
    <local_ip>10.13.99.10</local_ip>
  </remote>
'''
if '<connection>syslog</connection>' not in s:
    s=s.replace('</ossec_config>', bloc+'</ossec_config>',1)
    open(p,'w').write(s)
PY
systemctl restart wazuh-manager
echo "== $(date -Is) fin OK"
touch /root/hb_wazuh-install.ok
