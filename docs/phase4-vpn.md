# Phase 4 : VPN site à site WireGuard (magasin 13 ↔ hb_pos-srv)

| | hb_pos-srv (serveur) | hb_pfsense-mag (client) |
|---|---|---|
| Adresse tunnel | 10.200.13.1/24 (`hb_wg0`) | 10.200.13.2/24 (`tun_wg0`) |
| Écoute | UDP 51820 sur 192.168.237.50 | initie la connexion, keepalive 25 s |
| AllowedIPs | 10.200.13.2/32, 10.13.10.0/24, 10.13.20.0/24, 10.13.99.0/24 | 10.200.13.1/32 |
| Logiciel | WireGuard pour Windows 1.1.1 (MSI signé WireGuard LLC, vérifié), service `WireGuardTunnel$hb_wg0` | paquet officiel pfSense `WireGuard` |

- **Pas de NAT dans le tunnel** : le serveur voit les vraies IP des VLAN (10.13.10.10 pour la caisse) → journaux et alertes Wazuh lisibles.
- Clés générées sur l'hôte (`scripts/phase4-wg-pos.py`, X25519 + clé pré-partagée) dans `secrets/wg/` (**hors Git**).
  `secrets/wg/pfsense-peer.txt` contient ce qu'il faut saisir côté pfSense.
- Pare-feu Windows de hb_pos-srv :
  - UDP 51820 seulement depuis 192.168.237.129 (WAN du pfSense) ;
  - TCP 6543 **seulement sur l'interface `hb_wg0`**, depuis 10.200.13.0/24, 10.13.10.0/24, 10.13.20.0/24 ;
  - TCP 3389 **seulement sur `hb_wg0`**, depuis 10.13.99.0/24.
- Côté pfSense (à faire, accès admin requis) : paquet WireGuard, tunnel + peer, interface assignée `WG_POS`,
  passerelle et route 10.200.13.1/32 via le tunnel, règles déjà prévues en Phase 2 (alias `POS_WG`, `PORT_POS`),
  règle flottante anti-fuite existante (rien vers `NET_WG` par le WAN).
