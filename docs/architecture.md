# Architecture du lab retail-store-security-lab

Tout est **fictif** (adresses, noms, comptes). Magasin fictif : code `13`. Le lab est **totalement isolé** :
aucune VM en mode bridged, un seul NAT pour Internet, aucune donnée réelle.

## Schéma réseau

```
                              Internet
                                 │
                        ┌────────┴────────┐
                        │  NAT VMware      │  192.168.237.0/24 (vmnet8)
                        │  (vmnet8)        │
                        └───┬─────────┬────┘
                            │         │
              WAN vmx0 (DHCP)│         │ 192.168.237.50 (IP fixe)
                            │         │
                   ┌────────┴───┐  ┌──┴───────────────────────┐
                   │ hb_pfsense │  │ hb_pos-srv            │
                   │   -mag     │  │ Windows Server 2022      │
                   │ pfSense CE │  │ SQL Server :6543         │
                   │ 6 cartes   │  │ serveur WireGuard        │
                   └─┬─┬─┬─┬─┬──┘  │ 10.200.13.1 (tunnel)     │
         ┌───────────┘ │ │ │ └──────────┐     └──────┬───────────────────┘
         │       ┌─────┘ │ └─────┐       │            │
         │       │       │       │       │   tunnel WireGuard 10.200.13.0/24
   VLAN 10     VLAN 20  VLAN 30 VLAN 40 VLAN 99   (chiffré, par-dessus le NAT)
   Caisses    Personnel Clients Caméras Admin/IT       │
  10.13.10   10.13.20  10.13.30 10.13.40 10.13.99      │
     .1/24      .1/24    .1/24   .1/24   .1/24          │
      │          │         │       │       │           │
 ┌────┴─────┐ ┌──┴────┐ ┌──┴───┐ ┌─┴─────┐ ┌┴────────┐ │
 │hb_caisse │ │hb_    │ │hb_   │ │hb_dvr │ │hb_wazuh │◄┘ (RDP/SQL admin
 │-01 Win10 │ │staff- │ │kali  │ │-sim   │ │ Wazuh   │    via le tunnel)
 │.10 +agent│ │pc .10 │ │.66   │ │:80 .10│ │ .10     │
 │ Wazuh    │ │+agent │ │Kali  │ │ DVR   │ │ SIEM    │
 └──────────┘ └───────┘ └──────┘ └───────┘ └─────────┘
  vmnet10      vmnet11   vmnet12  vmnet13   vmnet14

Chaque VLAN = un réseau host-only VMware dédié (pas de DHCP VMware, c'est pfSense qui sert le DHCP).
Le serveur de caisse est « dans le cloud » (côté NAT) : les caisses ne l'atteignent QUE par le tunnel WireGuard.
```

## Plan d'adressage

| Réseau VMware | VLAN | Sous-réseau | pfSense | VM (réservation DHCP) |
|---|---|---|---|---|
| NAT (vmnet8) | WAN | 192.168.237.0/24 | vmx0 (DHCP) | `hb_pos-srv` 192.168.237.50 (fixe) |
| vmnet10 | 10 Caisses | 10.13.10.0/24 | 10.13.10.1 | `hb_caisse-01` 10.13.10.10 |
| vmnet11 | 20 Personnel | 10.13.20.0/24 | 10.13.20.1 | `hb_staff-pc` 10.13.20.10 |
| vmnet12 | 30 Clients | 10.13.30.0/24 | 10.13.30.1 | `hb_kali` 10.13.30.66 |
| vmnet13 | 40 Caméras | 10.13.40.0/24 | 10.13.40.1 | `hb_dvr-sim` 10.13.40.10 |
| vmnet14 | 99 Admin/IT | 10.13.99.0/24 | 10.13.99.1 | `hb_wazuh` 10.13.99.10 |
| tunnel | WireGuard | 10.200.13.0/24 | 10.200.13.2 | `hb_pos-srv` 10.200.13.1 |

MAC statiques : `00:50:56:13:<VLAN>:<hôte>` (ex. caisse 00:50:56:13:10:10, pfSense 00:50:56:13:10:01).

## Matrice de pare-feu (reproduite sur pfSense)

| Source | Autorisé | Bloqué (et **journalisé**) |
|---|---|---|
| **VLAN 10 Caisses** | `hb_pos-srv`:6543 **via le tunnel** uniquement ; agents Wazuh :1514-1515 | Internet, tous les autres VLAN |
| **VLAN 20 Personnel** | Internet ; `hb_pos-srv`:6543 via tunnel ; DNS pfSense ; Wazuh :1514-1515 | VLAN 10 Caisses, VLAN 40 Caméras, admin pfSense |
| **VLAN 30 Clients** | Internet seulement ; DNS pfSense | Tout le réseau interne (y compris les autres clients), admin pfSense |
| **VLAN 40 Caméras** | Rien en sortie | Internet et tout le reste ; seul le VLAN 99 peut consulter le DVR |
| **VLAN 99 Admin** | Tous les VLAN (administration), pos-srv :3389/:6543 via tunnel | — |
| **WAN** | gestion pfSense (SSH/GUI) depuis le PC hôte uniquement ; retour WireGuard | tout le reste, dont 6543/3389 vers pos-srv hors tunnel |

Règle anti-fuite (flottante) : rien ne doit sortir vers le réseau du tunnel (`NET_WG`) par le WAN en clair.
Export de la configuration **sans secret** : `configs/pfsense/config.sanitized.xml` et `config-live-sanitize.xml`.

## VM et ressources

| VM | OS | RAM | Rôle |
|---|---|---|---|
| `hb_pfsense-mag` | pfSense CE 2.7.2 | 1 Go | Pare-feu, DHCP, client WireGuard, syslog → Wazuh |
| `hb_pos-srv` | Windows Server 2022 (éval) | 6 Go | Serveur de caisse simulé : SQL Server :6543 + serveur WireGuard |
| `hb_caisse-01` | Windows 10 Pro | 4 Go | Caisse (logiciel laissé à l'utilisateur), agent Wazuh |
| `hb_staff-pc` | Ubuntu 24.04 | 1 Go | Poste du personnel, agent Wazuh |
| `hb_dvr-sim` | Ubuntu 24.04 | 512 Mo | Enregistreur vidéo simulé (page web :80) |
| `hb_kali` | Kali Linux 2026.3 | 4 Go | Attaquant |
| `hb_wazuh` | Ubuntu 24.04 | 8 Go | SIEM Wazuh (all-in-one) |

Total ≈ 24,5 Go : sur 32 Go de RAM, éteindre Kali ou Wazuh pendant les phases Windows lourdes.
