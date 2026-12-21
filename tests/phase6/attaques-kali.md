# Phase 6 : attaques depuis hb_kali — résultats (2026-12-18)

Kali = machine de l'attaquant. Déplacée entre VLAN en changeant sa carte réseau (`scripts/phase6-kali.py <vlan>`).

## 1. Kali sur le VLAN 30 Clients (position normale, 10.13.30.66)
- `nmap` vers la caisse (10.13.10.10, allumée) : tous les ports **filtered** → la caisse est **invisible** depuis le Wi-Fi clients. ✅
- Internet : OK (200). Autres clients du VLAN : aucun hôte visible à part la passerelle. ✅
- → pfSense cloisonne correctement : un client Wi-Fi ne voit rien du réseau interne.

## 2. Kali sur le VLAN 10 Caisses (attaquant branché sur la prise des caisses, 10.13.10.100)
Démonstration du risque **« tout le monde est admin »** (compte local partagé, mot de passe faible).

- **Défense en profondeur constatée** : même sur le même VLAN, le **pare-feu Windows de la caisse bloque SMB/RDP par défaut** (ports filtered). Bon point.
- Pour matérialiser le risque, SMB a été **exposé volontairement et temporairement** sur la caisse (profil réseau Privé + partage de fichiers, comme une caisse de magasin administrée), puis **refermé** (`scripts/wazuh/phase6-fermer-caisse.ps1`).
- SMB exposé → `nxc smb` avec le compte `caisse` + mot de passe faible :
  - mauvais mot de passe → `STATUS_LOGON_FAILURE` ✅
  - bon mot de passe faible → **`Pwn3d!`**, partages **ADMIN$ et C$ en READ/WRITE** = contrôle administrateur total. ⚠️ (le risque démontré)
- **Détection Wazuh** : l'attaque remonte en règle **92652 niv 6** « connexion distante NTLM réussie — User:caisse, possible pass-the-hash » depuis **10.13.10.100** (Kali). ✅

## 3. Kali sur le VLAN 20 Personnel (10.13.20.100)
- Internet OK, `personnel → pos-srv:6543` (tunnel) OK, `personnel → caisse` bloqué par pfSense (filtered), `staff-pc` joignable en SSH (même VLAN). ✅
- **Brute force SSH** vers `hb_staff-pc` (auth par mot de passe **autorisée temporairement** puis refermée, `scripts/wazuh/staff-ssh-demo.sh`), `hydra -l hbadmin` 15 mots de passe courants → tous échouent (le vrai mot de passe est aléatoire). ✅
- **Détection Wazuh** : 13× règle 5760, règle native 5763 (niv 10), et surtout ma règle personnalisée **100100 niv 12** « brute force SSH — plus de 10 échecs en 2 min depuis 10.13.20.100 ». ✅

## Bilan
| Objectif brief | Résultat |
|---|---|
| Client ne voit rien du réseau interne | ✅ |
| Démo « tout le monde est admin » | ✅ Pwn3d! quand SMB exposé ; pare-feu bloque sinon |
| Détection de la compromission dans Wazuh | ✅ 92652 (NTLM) |
| Brute force SSH détecté (>10 échecs / 2 min) | ✅ règle hb 100100 niv 12 |

État laissé : Kali de retour sur VLAN 30 ; SSH par mot de passe refermé sur staff ; exposition SMB caisse refermée avant son extinction (contrôle final au prochain démarrage).
