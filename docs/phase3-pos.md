# Phase 3 : serveur `hb_pos-srv` (serveur de caisse simulé)

| Élément | Valeur |
|---|---|
| OS | Windows Server 2022 Standard **Évaluation** (180 jours), expérience de bureau, fr-FR, Morocco Standard Time |
| VM | 2 vCPU, 6 Go, disque 80 Go LSI SAS, e1000e sur le NAT VMware (vmnet8), MAC fixe 00:50:56:13:08:50 |
| IP | **192.168.237.50/24** fixe (passerelle / DNS 192.168.237.2 = NAT VMware) : « dans le cloud », hors du magasin |
| SQL | **SQL Server 2025 Express** (17.0.1000.7) : le lien officiel « SQL 2022 Express » de Microsoft (`go.microsoft.com/fwlink/p/?linkid=2216019`) installe désormais 2025 ; écart au brief sans effet sur le lab |
| Instance | par défaut `MSSQLSERVER`, **TCP 6543 fixe**, canaux nommés coupés, SQL Browser désactivé, auth mixte, audit des connexions = échecs + succès (pour Wazuh) |
| Pare-feu Windows | 6543 entrant **seulement depuis 10.200.13.0/24** (tunnel WireGuard, Phase 4) ; 3389 **seulement depuis 10.13.99.0/24** (VLAN 99 à travers le tunnel) ; règles RDP Windows par défaut désactivées ; NLA exigée |

Construction (aucun clic) :
1. `scripts/phase3-pos.py` : ISO de réponses depuis `configs/windows/autounattend-pos.template.xml` (mot de passe injecté depuis `secrets/.env`), disque, `.vmx` ;
   `vmrun start` → installation complète + VMware Tools ; puis `phase3-pos.py --vider` remplace l'ISO de réponses par une ISO vide.
2. `scripts/phase3-pos-sql.py tout` (via `vmrun`, fichiers temporaires supprimés) :
   - `scripts/pos-srv/01-sql-install.ps1` : télécharge le bootstrapper Express, **vérifie la signature Authenticode Microsoft** du bootstrapper et du média, installe en silencieux (`hb_sql.ini` temporaire), port 6543, audit, pare-feu ;
   - `scripts/pos-srv/hb_pos.sql` + `02-base-hb_pos.ps1` : base fictive `hb_pos`.
3. `scripts/pos-srv/03-durcir-verifier.ps1` : RDP limité au VLAN 99 + contrôles.

## Base fictive `hb_pos`

- `articles` : 50 articles inventés (EAN fictifs préfixe 200, prix en DH, rayons) ;
- `caissiers` : 3 matricules de test `131001..131003`, PIN **haché** SHA-256 salé (PIN en clair seulement dans `secrets/.env`) ;
- `tickets` / `lignes_ticket` : `ref_locale` unique → un ticket renvoyé après une coupure du tunnel n'est pas compté deux fois (T9) ;
- procédure `dbo.hb_enregistrer_ticket` (JSON des lignes, total recalculé côté serveur avec les prix de la base).
- Compte applicatif **`hb_pos_app`** : SELECT sur `articles` et `caissiers`, EXECUTE sur la procédure, **rien d'autre** (pas de `sa` dans la caisse).
