# Plan d'adressage et adresses MAC du lab (fictif, magasin 13)

Les MAC sont fixées dans chaque `.vmx` (`ethernetN.addressType = "static"`, plage VMware `00:50:56:00-3F:xx:xx`),
format `00:50:56:13:<VLAN>:<hôte>`. Elles servent à relier sans ambiguïté chaque carte pfSense à son vmnet,
et aux réservations DHCP.

## pfSense `hb_pfsense-mag`

FreeBSD n'énumère pas les cartes vmxnet3 dans l'ordre du `.vmx` (emplacements PCIe) : correspondance relevée à l'installation.

| Carte .vmx | Réseau VMware | MAC | Interface pfSense | Nom | Adresse |
|---|---|---|---|---|---|
| ethernet0 | NAT (vmnet8) | 00:50:56:13:08:01 | vmx0 | WAN | DHCP VMware (192.168.237.129 au 15/12) |
| ethernet1 | VMnet10 | 00:50:56:13:10:01 | vmx2 | CAISSES (lan) | 10.13.10.1/24 |
| ethernet2 | VMnet11 | 00:50:56:13:20:01 | vmx4 | STAFF (opt1) | 10.13.20.1/24 |
| ethernet3 | VMnet12 | 00:50:56:13:30:01 | vmx5 | CLIENTS (opt2) | 10.13.30.1/24 |
| ethernet4 | VMnet13 | 00:50:56:13:40:01 | vmx1 | CAMERAS (opt3) | 10.13.40.1/24 |
| ethernet5 | VMnet14 | 00:50:56:13:99:01 | vmx3 | ADMIN (opt4) | 10.13.99.1/24 |

## Réservations DHCP (pfSense) et MAC des VM à créer

| VM | Réseau | MAC | Adresse |
|---|---|---|---|
| `hb_caisse-01` | VMnet10 | 00:50:56:13:10:10 | 10.13.10.10 |
| `hb_staff-pc` | VMnet11 | 00:50:56:13:20:10 | 10.13.20.10 |
| `hb_kali` | VMnet12 | 00:50:56:13:30:66 | 10.13.30.66 |
| `hb_dvr-sim` | VMnet13 | 00:50:56:13:40:10 | 10.13.40.10 |
| `hb_wazuh` | VMnet14 | 00:50:56:13:99:10 | 10.13.99.10 |

Plages dynamiques : `.100` à `.199` sur chaque VLAN.

## Réseau NAT (vmnet8) et tunnel

| Élément | Adresse |
|---|---|
| Passerelle NAT VMware | 192.168.237.2 |
| PC hôte (carte VMnet8) | 192.168.237.1 (alias `HOTE_LAB`) |
| `hb_pos-srv` (IP fixe, Phase 3) | 192.168.237.50 (hors plage DHCP VMware .128–.254) |
| Tunnel WireGuard (Phase 4) | 10.200.13.0/24 ; pos-srv = 10.200.13.1 (alias `POS_WG`) |
