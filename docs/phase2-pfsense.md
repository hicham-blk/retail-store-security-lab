# Phase 2 : pfSense `hb_pfsense-mag`

## VM
- `D:\hb_vm\hb_pfsense-mag\hb_pfsense-mag.vmx` (copie sans secret : `configs/vmx/hb_pfsense-mag.vmx`).
- FreeBSD 14 64 bits, 2 vCPU, 1 Go, disque 20 Go LSI Logic, BIOS, 6 × vmxnet3 à MAC fixe, **pas de carte son**
  (BSOD 0x1A du 09/11), pas d'USB, pas de dossiers partagés ni copier-coller.
- 4 ports racine PCIe (`pciBridge4–7.virtualDev = "pcieRootPort"`) obligatoires : sans eux, « No PCIe slot available for Ethernet0 ».
- Console VNC VMware sur **127.0.0.1:5913** uniquement, mot de passe `VNC_PFSENSE_PASSWORD` (secrets/.env).
  Sert à piloter l'installateur et la console (`scripts/vnc.py`).

## Installation (pilotée par VNC, 15/12)
Accept → Install → **Auto (UFS)** (1 Go de RAM, ZFS déconseillé) → Entire Disk → **GPT** → Finish → Commit → Reboot.
Premier démarrage : VLAN = n ; WAN = vmx0 ; LAN = vmx2 ; OPT1 = vmx4 ; OPT2 = vmx5 ; OPT3 = vmx1 ; OPT4 = vmx3 ; **y** (une réponse vide ne valide pas).
Console : 14 (SSH), puis 8 → `pfctl -d` le temps de récupérer `/conf/config.xml` d'usine.

## Configuration
`scripts/phase2-generer-config.py` part du config.xml d'usine et écrit :
- `D:\hb_vm\hb_pfsense-mag\conf\config.xml` (complet, hash du mot de passe, clé du certificat : **hors Git**) ;
- `configs/pfsense/config.sanitized.xml` (hash, certificat et clé remplacés par `SUPPRIME`).

Contenu : nom `hb-pfsense-mag.hb-lab.internal`, fuseau Africa/Casablanca, IPv6 désactivé, anti-lockout désactivé,
nouveau mot de passe admin, 5 interfaces, DHCP `.100–.199` + réservations, 11 alias, 17 règles, syslog
`10.13.99.10:514` (tout, source ADMIN).

Application : `scripts/pf_ssh.py push` vers `/tmp`, contrôle PHP (`simplexml_load_file`), copie vers `/conf/config.xml`
(usine gardée dans `/conf/config-usine.xml`), `rm /tmp/config.cache`, `/etc/rc.reboot`.

## Règles (ordre d'évaluation)

| Interface | Action | Source → destination | Journal |
|---|---|---|---|
| WAN (flottante, sortie) | bloque | tout → `NET_WG` 10.200.13.0/24 (anti-fuite hors tunnel) | oui |
| WAN | passe | `HOTE_LAB` → pfSense tcp 22, 443 (gestion du lab) | oui |
| CAISSES | passe | `NET_CAISSES` → `POS_WG` tcp 6543 | non |
| CAISSES | bloque | tout le reste | oui |
| STAFF | passe | → DNS pfSense 53 ; → `POS_WG` tcp 6543 | non |
| STAFF | bloque | → pfSense ; → CAISSES ; → CAMERAS ; → autres réseaux privés | oui |
| STAFF | passe | → Internet | non |
| CLIENTS | passe | → DNS pfSense 53 | non |
| CLIENTS | bloque | → pfSense ; → réseaux privés | oui |
| CLIENTS | passe | → Internet | non |
| CAMERAS | bloque | tout (seul le DHCP, autorisé d'office par pfSense) | oui |
| ADMIN | passe | `NET_ADMIN` → tout | non |
| toutes | bloque | défaut pfSense | oui |

## Choix à valider
- **Exception WAN** : SSH + webGUI ouverts depuis le seul PC hôte (192.168.237.1), car l'hôte n'a pas de carte sur VLAN 99.
  À fermer plus tard si on administre depuis une VM du VLAN 99.
- **Personnel → pos-srv** limité au port 6543 (le brief dit « hb_pos-srv » sans port).
- **Caisses sans DNS** : `hb_pos-sim` se connectera par adresse IP.
- **Isolation client à client** (VLAN 30) impossible au pare-feu : deux clients du même vmnet se parlent sans passer par pfSense
  (sur le vrai Wi-Fi, c'est l'isolation du point d'accès).
- `blockpriv` retiré du WAN : le « WAN » du lab est le NAT VMware, en adresses privées.
- WAN en DHCP VMware : l'adresse 192.168.237.129 peut changer (réservation VMware possible plus tard).
