# retail-store-security-lab

Lab de sécurité sous VMware Workstation qui reproduit un **magasin de détail type (fictif)** :
pare-feu pfSense avec un réseau par VLAN, VPN WireGuard site à site vers un serveur de caisse
simulé (Windows Server + SQL Server), caisse Windows 10 avec un logiciel de caisse factice,
attaquant Kali et supervision Wazuh.

Toutes les données (adresses, noms, comptes, articles) sont **inventées**. Code magasin fictif : `13`.

## Emplacements

| Quoi | Où | Dans Git |
|---|---|---|
| Dépôt (docs, configs, scripts, tests) | `D:\retail-store-security-lab` | oui |
| Disques des VM | `D:\hb_vm\<nom_vm>` | non |
| ISO et images | `D:\hb_iso` | non |
| Secrets | `secrets/.env` (modèle : `secrets/.env.example`) | non |

## Plan d'adressage

| Réseau VMware | VLAN | Sous-réseau | VM |
|---|---|---|---|
| NAT (vmnet8) | WAN | DHCP VMware | WAN pfSense, `hb_pos-srv` |
| vmnet10 | 10 Caisses | 10.13.10.0/24 | `hb_caisse-01` |
| vmnet11 | 20 Personnel | 10.13.20.0/24 | `hb_staff-pc` |
| vmnet12 | 30 Wi-Fi clients | 10.13.30.0/24 | `hb_kali` |
| vmnet13 | 40 Caméras | 10.13.40.0/24 | `hb_dvr-sim` |
| vmnet14 | 99 Admin / IT | 10.13.99.0/24 | `hb_wazuh` |

Schéma complet et matrice de pare-feu : **`docs/architecture.md`**. Avancement détaillé : `JOURNAL.md`.

## Règles non négociables du lab

1. **Isolation totale** : aucune VM en bridged, un seul NAT pour Internet, aucun lien vers un vrai réseau.
2. **Aucune donnée réelle** : adresses, noms, comptes, articles — tout est inventé.
3. **Secrets hors Git** : mots de passe et clés dans `secrets/.env` et `secrets/wg/` (dans `.gitignore`).
4. Toutes les VM et tous les dossiers commencent par `hb_`.

## Reconstruire le lab

Prérequis : VMware Workstation 17, Python du dépôt (`.venv`), les ISO/images dans `D:\hb_iso` (voir `docs/sources-iso.md`, sources officielles + SHA-256), et `secrets/.env` rempli (modèle `secrets/.env.example`).

| Étape | Commande | Phase |
|---|---|---|
| Réseaux VMware (vmnet10-14) | `scripts/phase1-creer-vmnets.ps1` (élévation) | 1 |
| Config pfSense | `scripts/phase2-generer-config.py` puis restauration dans le GUI | 2 |
| Caisse Windows 10 | `scripts/phase3-caisse-unattend.py` + démarrage VM | 3 |
| VM Linux (staff, dvr) | `scripts/phase3-linux-vms.py staff dvr` | 3 |
| Serveur Windows + SQL + base | `scripts/phase3-pos.py` + `scripts/phase3-pos-sql.py tout` | 3 |
| VPN WireGuard (serveur) | `scripts/phase4-wg-pos.py` | 4 |
| VPN WireGuard (pfSense) + règles | `scripts/phase4-pfsense.py` | 4 |
| SIEM + agents | `scripts/phase3-linux-vms.py wazuh`, script Wazuh, agents | 7 |
| Kali (déplacement par VLAN) | `scripts/phase6-kali.py <30\|10\|20>` | 6 |

Pilotage des consoles sans clavier physique : `scripts/vnc.py` (VNC local) et `scripts/pf_ssh.py` (SSH pfSense).

## Tests

Matrice T1–T12 et résultats : `tests/phase5/matrice-resultats.md`.
Attaques Kali et détections Wazuh : `tests/phase6/attaques-kali.md`.
**Bilan : 11/12 tests conformes** (T1–T12), détections Wazuh validées (compromission caisse + brute force SSH).

## État des phases

0 ✅ · 1 ✅ · 2 ✅ · 3 ✅ · 4 ✅ · 5 ✅ (11/12) · 6 ✅ · 7 ✅ · 8 ✅ (trunk testé) · 9 (ce document)

Chaque phase est validée par l'utilisateur avant la suivante (voir `JOURNAL.md`).
