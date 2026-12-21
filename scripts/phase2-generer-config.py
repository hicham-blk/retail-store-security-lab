"""Phase 2 : génère le config.xml de hb_pfsense-mag à partir du config.xml d'usine.

Entrée  : D:/hb_vm/hb_pfsense-mag/conf/config-usine.xml (récupéré par SSH après installation)
Sorties : D:/hb_vm/hb_pfsense-mag/conf/config.xml          (complet, avec secrets, HORS Git)
          configs/pfsense/config.sanitized.xml              (sans hash ni clé privée, dans Git)

Correspondance des interfaces relevée après installation (MAC fixées dans le .vmx) :
  vmx0 00:50:56:13:08:01 NAT     -> WAN
  vmx2 00:50:56:13:10:01 VMnet10 -> lan  CAISSES  10.13.10.1/24
  vmx4 00:50:56:13:20:01 VMnet11 -> opt1 STAFF    10.13.20.1/24
  vmx5 00:50:56:13:30:01 VMnet12 -> opt2 CLIENTS  10.13.30.1/24
  vmx1 00:50:56:13:40:01 VMnet13 -> opt3 CAMERAS  10.13.40.1/24
  vmx3 00:50:56:13:99:01 VMnet14 -> opt4 ADMIN    10.13.99.1/24
"""
import copy
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import bcrypt

ROOT = Path(__file__).resolve().parent.parent
SRC = Path("D:/hb_vm/hb_pfsense-mag/conf/config-usine.xml")
OUT = Path("D:/hb_vm/hb_pfsense-mag/conf/config.xml")
SAN = ROOT / "configs" / "pfsense" / "config.sanitized.xml"

# Interfaces : clé pfSense -> (vmx, description, adresse, VLAN)
IFACES = {
    "lan":  ("vmx2", "CAISSES", "10.13.10.1", 10),
    "opt1": ("vmx4", "STAFF",   "10.13.20.1", 20),
    "opt2": ("vmx5", "CLIENTS", "10.13.30.1", 30),
    "opt3": ("vmx1", "CAMERAS", "10.13.40.1", 40),
    "opt4": ("vmx3", "ADMIN",   "10.13.99.1", 99),
}
# Réservations DHCP (MAC fixées dans les .vmx des VM clientes)
STATIC = {
    "lan":  [("00:50:56:13:10:10", "10.13.10.10", "hb-caisse-01")],
    "opt1": [("00:50:56:13:20:10", "10.13.20.10", "hb-staff-pc")],
    "opt2": [("00:50:56:13:30:66", "10.13.30.66", "hb-kali")],
    "opt3": [("00:50:56:13:40:10", "10.13.40.10", "hb-dvr-sim")],
    "opt4": [("00:50:56:13:99:10", "10.13.99.10", "hb-wazuh")],
}
ALIASES = [
    ("NET_CAISSES", "network", "10.13.10.0/24", "VLAN 10 Caisses"),
    ("NET_STAFF",   "network", "10.13.20.0/24", "VLAN 20 Personnel"),
    ("NET_CLIENTS", "network", "10.13.30.0/24", "VLAN 30 Wi-Fi clients"),
    ("NET_CAMERAS", "network", "10.13.40.0/24", "VLAN 40 Cameras"),
    ("NET_ADMIN",   "network", "10.13.99.0/24", "VLAN 99 Admin IT"),
    ("RFC1918",     "network", "10.0.0.0/8 172.16.0.0/12 192.168.0.0/16", "Reseaux prives"),
    ("NET_WG",      "network", "10.200.13.0/24", "Tunnel WireGuard magasin 13 (Phase 4)"),
    ("POS_WG",   "host",    "10.200.13.1", "hb_pos-srv cote tunnel (Phase 4)"),
    ("HOTE_LAB",    "host",    "192.168.237.1", "PC hote (carte VMnet8) - gestion du lab"),
    ("PORT_POS",    "port",    "6543", "SQL Server hb_pos"),
    ("PORTS_GESTION", "port",  "22 443", "SSH + webGUI pfSense"),
]


def env(name: str) -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit(f"{name} absent de secrets/.env")


def sub(parent, tag, text=None):
    e = ET.SubElement(parent, tag)
    if text is not None:
        e.text = text
    return e


def setval(parent, tag, text):
    e = parent.find(tag)
    if e is None:
        e = sub(parent, tag)
    e.text = text
    return e


def drop(parent, *tags):
    for t in tags:
        for e in parent.findall(t):
            parent.remove(e)


_tracker = [1765800000]


def rule(filt, iface, typ, descr, src=None, dst=None, proto=None, dport=None,
         log=False, floating=False, direction=None, quick=False):
    r = sub(filt, "rule")
    sub(r, "type", typ)
    sub(r, "interface", iface)
    sub(r, "ipprotocol", "inet")
    _tracker[0] += 1
    sub(r, "tracker", str(_tracker[0]))
    if proto:
        sub(r, "protocol", proto)
    s = sub(r, "source")
    if src is None:
        sub(s, "any", "")
    elif src.startswith("net:"):
        sub(s, "network", src[4:])
    else:
        sub(s, "address", src)
    d = sub(r, "destination")
    if dst is None:
        sub(d, "any", "")
    elif dst.startswith("net:"):
        sub(d, "network", dst[4:])
    else:
        sub(d, "address", dst)
    if dport:
        sub(d, "port", dport)
    if log:
        sub(r, "log", "")
    if floating:
        sub(r, "floating", "yes")
        sub(r, "direction", direction or "any")
    if quick:
        sub(r, "quick", "yes")
    sub(r, "descr", descr)
    return r


def build() -> ET.ElementTree:
    tree = ET.parse(SRC)
    root = tree.getroot()
    system = root.find("system")

    # --- Système
    setval(system, "hostname", "hb-pfsense-mag")
    setval(system, "domain", "hb-lab.internal")
    setval(system, "timezone", "Africa/Casablanca")
    drop(system, "ipv6allow")
    webgui = system.find("webgui")
    setval(webgui, "noantilockout", "")          # GUI seulement depuis ADMIN (+ hôte via WAN)
    admin = next(u for u in system.findall("user") if u.findtext("name") == "admin")
    pw = env("PFSENSE_ADMIN_PASSWORD").encode()
    setval(admin, "bcrypt-hash", bcrypt.hashpw(pw, bcrypt.gensalt(rounds=10)).decode().replace("$2b$", "$2y$", 1))

    # --- Interfaces
    ifs = root.find("interfaces")
    wan = ifs.find("wan")
    setval(wan, "descr", "WAN")
    drop(wan, "blockpriv")                       # le « WAN » du lab est le NAT VMware, privé
    setval(wan, "ipaddrv6", "")
    for key, (vmx, descr, ip, vlan) in IFACES.items():
        node = ifs.find(key)
        for child in list(node):
            node.remove(child)
        sub(node, "descr", descr)
        sub(node, "if", vmx)
        sub(node, "enable", "")
        sub(node, "ipaddr", ip)
        sub(node, "subnet", "24")
        sub(node, "spoofmac", "")

    # --- DHCP (pfSense est le seul serveur DHCP du lab)
    drop(root, "dhcpd", "dhcpdv6")
    dhcpd = sub(root, "dhcpd")
    for key, (vmx, descr, ip, vlan) in IFACES.items():
        n = sub(dhcpd, key)
        sub(n, "enable", "")
        rg = sub(n, "range")
        base = ip.rsplit(".", 1)[0]
        sub(rg, "from", f"{base}.100")
        sub(rg, "to", f"{base}.199")
        for mac, sip, host in STATIC.get(key, []):
            sm = sub(n, "staticmap")
            sub(sm, "mac", mac)
            sub(sm, "ipaddr", sip)
            sub(sm, "hostname", host)
            sub(sm, "descr", host)

    # --- Alias
    drop(root, "aliases")
    al = sub(root, "aliases")
    for name, typ, addr, descr in ALIASES:
        a = sub(al, "alias")
        sub(a, "name", name)
        sub(a, "type", typ)
        sub(a, "address", addr)
        sub(a, "descr", descr)
        sub(a, "detail", "")

    # --- Règles (première règle qui correspond gagne ; défaut pfSense = bloqué + journalisé)
    drop(root, "filter")
    f = sub(root, "filter")
    # Flottante : rien vers le tunnel ne doit sortir en clair par le WAN (tunnel coupé = bloqué)
    rule(f, "wan", "block", "Anti-fuite : reseau du tunnel jamais par le WAN",
         dst="NET_WG", log=True, floating=True, direction="out", quick=True)
    # WAN : gestion du lab depuis le PC hôte seulement (exception documentée)
    rule(f, "wan", "pass", "Gestion lab : PC hote -> pfSense SSH/webGUI",
         src="HOTE_LAB", dst="net:wanip", proto="tcp", dport="PORTS_GESTION", log=True)
    # VLAN 10 Caisses : uniquement pos-srv:6543 par le tunnel
    rule(f, "lan", "pass", "Caisses -> pos-srv SQL 6543 (tunnel)",
         src="NET_CAISSES", dst="POS_WG", proto="tcp", dport="PORT_POS")
    rule(f, "lan", "block", "Caisses : tout le reste bloque", log=True)
    # VLAN 20 Personnel : DNS pfSense, pos-srv, Internet ; pas les autres VLAN
    rule(f, "opt1", "pass", "Personnel -> DNS pfSense",
         src="NET_STAFF", dst="net:opt1ip", proto="tcp/udp", dport="53")
    rule(f, "opt1", "pass", "Personnel -> pos-srv SQL 6543 (tunnel)",
         src="NET_STAFF", dst="POS_WG", proto="tcp", dport="PORT_POS")
    rule(f, "opt1", "block", "Personnel -> pfSense (admin) bloque", dst="net:(self)", log=True)
    rule(f, "opt1", "block", "Personnel -> Caisses bloque", dst="NET_CAISSES", log=True)
    rule(f, "opt1", "block", "Personnel -> Cameras bloque", dst="NET_CAMERAS", log=True)
    rule(f, "opt1", "block", "Personnel -> autres reseaux internes bloque", dst="RFC1918", log=True)
    rule(f, "opt1", "pass", "Personnel -> Internet", src="NET_STAFF")
    # VLAN 30 Clients : DNS pfSense + Internet seulement
    rule(f, "opt2", "pass", "Clients -> DNS pfSense",
         src="NET_CLIENTS", dst="net:opt2ip", proto="tcp/udp", dport="53")
    rule(f, "opt2", "block", "Clients -> pfSense (admin) bloque", dst="net:(self)", log=True)
    rule(f, "opt2", "block", "Clients -> reseau interne bloque", dst="RFC1918", log=True)
    rule(f, "opt2", "pass", "Clients -> Internet", src="NET_CLIENTS")
    # VLAN 40 Caméras : aucune sortie (le DHCP reste autorisé automatiquement par pfSense)
    rule(f, "opt3", "block", "Cameras : aucune sortie", log=True)
    # VLAN 99 Admin : tout
    rule(f, "opt4", "pass", "Admin IT -> tout (administration)", src="NET_ADMIN")

    # --- Syslog distant vers hb_wazuh
    drop(root, "syslog")
    sl = sub(root, "syslog")
    sub(sl, "filterdescriptions", "1")
    sub(sl, "enable", "")
    sub(sl, "remoteserver", "10.13.99.10:514")
    sub(sl, "remoteserver2", "")
    sub(sl, "remoteserver3", "")
    sub(sl, "sourceip", "opt4")
    sub(sl, "ipproto", "ipv4")
    sub(sl, "logall", "")

    # --- Révision
    rev = root.find("revision")
    setval(rev, "time", str(int(time.time())))
    setval(rev, "description", "hb_lab Phase 2 : VLAN, DHCP, alias, regles, syslog (scripts/phase2-generer-config.py)")
    setval(rev, "username", "hb_lab")
    return tree


def sanitize(tree: ET.ElementTree) -> ET.ElementTree:
    t = copy.deepcopy(tree)
    for e in t.getroot().iter():
        if e.tag in ("bcrypt-hash", "prv", "crt"):
            e.text = "SUPPRIME"
    return t


def main() -> None:
    tree = build()
    ET.indent(tree, "\t")
    tree.write(OUT, encoding="utf-8", xml_declaration=True)
    SAN.parent.mkdir(parents=True, exist_ok=True)
    sanitize(tree).write(SAN, encoding="utf-8", xml_declaration=True)
    print(f"ecrit : {OUT}\necrit : {SAN}")


if __name__ == "__main__":
    main()
