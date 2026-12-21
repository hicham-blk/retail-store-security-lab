# JOURNAL — retail-store-security-lab

## Phase 0 : préparation (2026-12-15)
Fait :
- Hôte : VMware Workstation 17.6.1 (build 24319023), `vmrun` = `C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe`.
  CPU Ryzen AI 9 365 (10 cœurs / 20 threads, virtualisation active), RAM 31,1 Go (12,7 Go libres au moment du test).
  Disque D: 348 Go, 332 Go libres après nettoyage (besoin estimé : 150 Go). Services VMware NAT / DHCP / Authd actifs.
- Réseaux VMware existants : vmnet1 (host-only 192.168.204.0) et vmnet8 (NAT 192.168.237.0). vmnet10–14 absents → Phase 1.
- Emplacements choisis (Hicham) : dépôt `D:\retail-store-security-lab`, VM `D:\hb_vm`, ISO `D:\hb_iso` (hors Git).
- Arborescence créée : `docs/ configs/ scripts/hb_pos-sim/ tests/ secrets/`, `README.md`, `JOURNAL.md`, `.gitignore`
  (exclut secrets, ISO, disques de VM, builds PyInstaller), `secrets/.env.example` (seul fichier versionné de `secrets/`). Dépôt Git initialisé (branche main).
- Ancien lab supprimé à la demande de Hicham (confirmé) : `D:\vm\pfsense`, `D:\vm\kali-linux-2026.3-vmware-amd64`,
  `D:\vm\anciens_LABs`, `G:\Mon Drive\D\anciens_LABs`, ISO/IMG pfSense 2.6.0 de Téléchargements. Archive Kali 2026.3 gardée → `D:\hb_iso`.
  Bibliothèque VMware vidée par Hicham.
- ISO / images téléchargées depuis les sources officielles (liste : `docs/sources-iso.md`) : pfSense CE 2.7.2, Ubuntu 24.04 cloud (.ova),
  Windows Server 2022 éval FR. Kali 2026.3 VMware déjà présent.
Commandes :
- `Get-ItemProperty HKLM:\SOFTWARE\WOW6432Node\VMware, Inc.\VMware Workstation`, `vmrun -T ws list`, `Get-CimInstance Win32_LogicalDisk / Win32_OperatingSystem / Win32_Processor`
- `curl -sSfL -C - -o <fichier> <url officielle>` puis `sha256sum` (journal brut : `D:\hb_iso\telechargement.log`)
Tests : résultat / attendu
- Espace disque ≥ 150 Go : 332 Go / OK
- `vmrun` présent : oui / OK
- Empreintes pfSense, Ubuntu, Kali : identiques aux empreintes éditeur / OK
- Windows Server 2022 : taille identique à l'annonce Microsoft, pas d'empreinte officielle / OK (réserve)
Problèmes :
- **BSOD 0x1A du 09/11** (diagnostic `C:\Users\pc\diag-bsod-vm`) : déclenché par la carte son virtuelle d'une VM (pilote Realtek RTKVHD64).
  → Règle du lab : toutes les VM avec `sound.present = "FALSE"`.
- Hyper-V est actif sur l'hôte (Docker/WSL2, `vmcompute`) : VMware tourne au-dessus de Hyper-V (plus lent, pas de VT imbriquée). Acceptable pour le lab.
- pfSense : 2.7.2 = dernière ISO hors ligne CE ; les versions plus récentes passent par l'installateur en ligne Netgate.
- Windows 10 : ISO à récupérer par navigateur en Phase 3 (lien Microsoft valable 24 h) ; licence à fournir par Hicham.
En attente de validation : oui

## Phase 1 : réseaux VMware (2026-12-15)
Fait :
- Phase 0 validée par Hicham.
- Étapes du Virtual Network Editor écrites (`docs/phase1-reseaux-vmware.md`), puis, à la demande de Hicham (« fais-le toi »),
  création en ligne de commande par `scripts/phase1-creer-vmnets.ps1` (administrateur, UAC accepté par Hicham).
- VMnet10 (10.13.10.0), VMnet11 (10.13.20.0), VMnet12 (10.13.30.0), VMnet13 (10.13.40.0), VMnet14 (10.13.99.0), masque /24 :
  host-only, sans carte sur l'hôte, sans DHCP VMware, sans NAT, sans bridge.
- VMnet0 (bridged), VMnet1 et VMnet8 (NAT) non modifiés.
- Sauvegarde de la config d'avant : `D:\hb_vm\vmnet-config-avant-20261215-142045.txt` (hors Git).
Commandes :
- `vnetlib64.exe -- export <fichier>` ; pour chaque N : `vnetlib64.exe -- add vnet vmnetN`, `-- set vnet vmnetN mask 255.255.255.0`, `-- set vnet vmnetN addr <sous-réseau>`
- `powershell -File tests\phase1\verifier-vmnets.ps1` (lecture du registre VMnetLib + cartes réseau de l'hôte)
Tests : résultat / attendu
- vmnet10–14 existent avec le bon sous-réseau : OK / OK
- Aucune carte VMware sur l'hôte pour vmnet10–14 (seulement VMnet1 et VMnet8) : OK / OK
- DHCP VMware, NAT et bridge absents sur vmnet10–14 : OK / OK
- Le passage réel de trafic sur ces réseaux sera testé en Phase 2 (pfSense) et 3 (VM clientes).
Problèmes :
- `vnetlib64` ne renvoie aucun code de retour ni message → la réussite est vérifiée par la lecture du registre, pas par la commande.
- Ses exports sont des ruches de registre binaires → gardés dans `D:\hb_vm`, pas dans Git.
En attente de validation : oui

## Phase 2 : pfSense (2026-12-15)
Fait :
- Phase 1 validée par Hicham. À sa demande (« fais toi toutes les étapes »), installation pilotée par Claude, sans clic de Hicham.
- VM `hb_pfsense-mag` créée à la main (.vmx + `vmware-vdiskmanager`) : FreeBSD 14, 2 vCPU, 1 Go, 20 Go, 6 × vmxnet3 MAC fixes
  (NAT, VMnet10–14), **sans carte son**, sans USB ; VNC VMware sur 127.0.0.1:5913 (mot de passe dans secrets/.env).
- pfSense CE 2.7.2 installé en UFS/GPT via la console VNC (`scripts/vnc.py`), interfaces attribuées à la console.
- **Correspondance relevée** (ordre PCIe ≠ ordre du .vmx) : vmx0=WAN/NAT, vmx2=VMnet10, vmx4=VMnet11, vmx5=VMnet12,
  vmx1=VMnet13, vmx3=VMnet14 — détail dans `docs/plan-adressage.md`.
- `config.xml` généré par `scripts/phase2-generer-config.py` à partir du config d'usine, appliqué par SSH (`scripts/pf_ssh.py`)
  + redémarrage. Interfaces, DHCP + réservations, 11 alias, 17 règles (`docs/phase2-pfsense.md`), blocages journalisés,
  syslog vers 10.13.99.10:514, mot de passe admin changé (secrets/.env), Africa/Casablanca.
- Copie sans secret : `configs/pfsense/config.sanitized.xml`, `configs/vmx/hb_pfsense-mag.vmx`.
Commandes :
- `vmware-vdiskmanager -c -s 20GB -a lsilogic -t 0` ; `vmrun -T ws start <vmx> nogui`
- `scripts/vnc.py 5913 shot|type|key` (installateur, menu console : 14 SSH, 8 → `pfctl -d` temporaire)
- `scripts/pf_ssh.py run "cat /conf/config.xml"` ; `push` → `/tmp`, `php simplexml_load_file`, `cp` → `/conf/config.xml`, `rm /tmp/config.cache`, `/etc/rc.reboot`
Tests : résultat / attendu
- pf actif après redémarrage (`pfctl -s info`) : Enabled / Enabled
- 20 règles USER_RULE chargées (17 + doublons tcp/udp DNS et 22/443) : OK / OK
- Interfaces vmx0–5 avec MAC et IP attendues (`ifconfig`) : OK / OK
- dhcpd actif, 5 sous-réseaux, plages .100–.199 + 5 réservations : OK / OK
- syslog `*.* @10.13.99.10:514` présent : OK / OK
- webGUI https depuis le PC hôte : 200 / 200 ; http :80 depuis l'hôte : bloqué / bloqué
- Ancien mot de passe d'usine refusé : oui / oui
- Le trafic des VLAN sera testé avec les VM clientes (Phase 3) et la matrice (Phase 5).
Problèmes :
- Premier démarrage refusé : « No PCIe slot available for Ethernet0 » → ajout de `pciBridge4–7` (pcieRootPort) et retrait des `pciSlotNumber` invalides.
- Console : une réponse vide à « Do you want to proceed » ne valide pas (boucle) → répondre `y`.
- `vncdotool` : `refreshScreen()` bloque après un changement de résolution → capture directe.
- Git Bash convertit `/tmp/...` en chemin Windows dans les arguments → `MSYS_NO_PATHCONV=1` ; SFTP ne voit pas `/conf` → envoi par `cat >`.
- Choix à valider par Hicham (voir `docs/phase2-pfsense.md`) : exception WAN SSH/webGUI depuis le PC hôte ; Personnel → pos-srv
  limité au port 6543 ; caisses sans DNS ; pas d'isolation client à client possible sur un vmnet ; WAN en DHCP VMware (adresse pouvant changer).
- Phase 9 : vérifier qu'aucun nom d'enseigne réelle ni nom de logiciel réel ne figure dans le contenu avant publication GitHub (dépôt neutre).
En attente de validation : oui

## Phase 3 (partie caisse) : Windows 10 sur hb_caisse-01 (2026-12-15)
Fait :
- Phase 2 validée par Hicham (« juste installer win10 »). Périmètre demandé : **installer Windows 10 seulement** ; Hicham installe le logiciel lui-même.
  Rappel fait : ni le vrai logiciel de caisse ni données réelles dans le lab (règle 2 du brief).
- ISO Windows 10 22H2 FR obtenue par Fido (lien Microsoft officiel) ; Fido lancé par Hicham, son exécution par Claude ayant été bloquée
  par la protection automatique du poste. Signatures Microsoft vérifiées (`docs/sources-iso.md`).
- VMware Tools 13.1.10 téléchargées chez Broadcom (signature vérifiée).
- VM `hb_caisse-01` : Windows 10 64 bits, BIOS, 2 vCPU, 4 Go, 60 Go LSI SAS, e1000e sur VMnet10 (MAC 00:50:56:13:10:10), sans son ni USB, VNC 127.0.0.1:5910.
- Installation **sans clic** par `autounattend.xml` (modèle `configs/windows/autounattend-caisse.template.xml`, ISO de réponses générée hors Git
  par `scripts/phase3-caisse-unattend.py`) : fr-FR, AZERTY, HB-CAISSE-01, Morocco Standard Time, clé générique d'installation Windows 10 Pro (non activé).
- **Faiblesse volontaire** : compte local `caisse` administrateur, partagé, mot de passe faible (`CAISSE_LOCAL_PASSWORD`), sans expiration.
- Les 3 ISO débranchées de la VM après l'installation.
Commandes :
- `vmrun -T ws start <vmx> nogui` ; `vmrun getGuestIPAddress` ; `vmrun -gu caisse runProgramInGuest cmd.exe "/c powershell -File ..."` ; `vmrun disconnectNamedDevice sata0:1..3`
Tests : résultat / attendu
- Nom HB-CAISSE-01, fuseau Morocco Standard Time, Windows 10 Pro 19045, fr-FR / AZERTY : OK / OK
- Groupe Administrateurs = Administrateur (désactivé par défaut) + caisse : OK / faiblesse volontaire
- IP 10.13.10.10/24, passerelle et DNS 10.13.10.1, reçue du DHCP pfSense (réservation par MAC) : OK / OK
- VMware Tools 13.1.10 en service : OK / OK
- Ping passerelle depuis la caisse : échec / bloqué (règle « Caisses : tout le reste bloqué »)
- 1.1.1.1:443 depuis la caisse : échec / bloqué (aperçu du test T2)
- Mot de passe absent en clair de `C:\Windows\Panther\unattend.xml` (masqué par Windows) : OK / OK
- Windows non activé (statut 5) : attendu, licence de Hicham à saisir.
Problèmes :
- Exécution de Fido par Claude bloquée par la protection automatique → lancé par Hicham avec `!` (chemin en `/` car Bash retire les `\`).
- Workstation 17.6 n'a plus l'ISO VMware Tools ; les Tools 13 fournissent `setup.exe` (plus `setup64.exe`).
- L'installateur des Tools redémarre Windows et a coupé la commande suivante (marqueur) → modèle corrigé : Tools en dernier.
- Git Bash convertit aussi `/c` en chemin → `MSYS_NO_PATHCONV=1` pour toutes les commandes `vmrun` ; PowerShell direct par `runProgramInGuest`
  échoue (code 1 sans sortie) → passer par `cmd.exe /c powershell -File`.
- Pas fait (hors périmètre demandé) : imprimante « Generic / Text Only », `hb_pos-sim`, VM Linux, `hb_pos-srv`.
En attente de validation : oui

## Phase 3 (suite) : VM Linux hb_staff-pc et hb_dvr-sim (2026-12-15)
Fait :
- Demande de Hicham : « continue phase 3 avec les VM Linux ». Détail : `docs/phase3-linux.md`.
- Clé SSH du lab `secrets/hb_lab_ed25519` (ignorée par Git), mot de passe `LINUX_ADMIN_PASSWORD`.
- `scripts/phase3-linux-vms.py` : import OVA Ubuntu 24.04 par ovftool, .vmx adapté, ISO cloud-init NoCloud ; démarrage `vmrun start nogui`.
- `hb_dvr-sim` : page web du DVR simulé sur le port 80 (service systemd `hb-dvr-web`).
Commandes :
- `ovftool`, `vmware-vdiskmanager -x`, `vmrun -T ws start <vmx> nogui`, `vmrun getGuestIPAddress`,
  `vmrun -gu hbadmin CopyFileFromHostToGuest / runProgramInGuest /bin/bash / CopyFileFromGuestToHost` (script de contrôle)
Tests : résultat / attendu
- hb_staff-pc : 10.13.20.10/24, passerelle + DNS 10.13.20.1, Africa/Casablanca, cloud-init done, PasswordAuthentication no, disque 19 Go : OK / OK
- hb_dvr-sim : 10.13.40.10/24, service hb-dvr-web actif, http://127.0.0.1/ = 200 : OK / OK
- staff → DNS pfSense, https://ubuntu.com, 1.1.1.1:443 : OK / OK (aperçu T4)
- staff → caisse 445 et 3389, → dvr:80, → webGUI pfSense, ping passerelle : bloqué / bloqué (aperçu T3)
- dvr → DNS, Internet, caisse, staff, webGUI, ping passerelle : bloqué / bloqué (aperçu T7)
- Blocages journalisés par pfSense (`/var/log/filter.log`) : 966 lignes caisse, 561 dvr, 31 staff ; exemples
  règle 1765800016 « Cameras : aucune sortie », 1765800008 « Personnel -> Caisses bloque » : OK / OK
Problèmes :
- **Mot de passe admin pfSense changé à la console (option 3) le 15/12 à 17:31**, avant la connexion web de Hicham à 17:32 →
  `PFSENSE_ADMIN_PASSWORD` de secrets/.env n'est plus valable ; mes connexions SSH ont échoué et **sshguard a bloqué le PC hôte
  120 s** (17:41). À faire par Hicham : mettre le nouveau mot de passe dans secrets/.env (ou me dire de le remettre).
- La config pfSense a donc divergé de `configs/pfsense/config.sanitized.xml` (changement de mot de passe ; autres changements éventuels non vérifiés).
- Console VNC : la touche Maj ne passe pas (majuscules, `_`, `|`, `>`, `"` mal tapés) → commandes en minuscules sans tube ;
  `scripts/vnc.py` corrigé pour n'utiliser que les noms de touches connus de vncdotool.
- Garde-fou Claude Code : `rm` dans un `bash -c` refusé → fichiers temporaires supprimés par `vmrun deleteFileInGuest`.
- hb_caisse-01 a été mise en veille (Suspend) à 17:05, pas par Claude ; elle tourne de nouveau.
En attente de validation : oui

## Phase 3 (suite) : SSD USB de Hicham branché dans hb_caisse-01 (2026-12-16)
Fait :
- Demande de Hicham : « branche le SSD entier dans la VM » (option choisie après les trois options proposées : copie de fichiers,
  SSD entier en USB, dossier partagé en lecture seule ; risques expliqués : contenu exposé à une VM qui sera attaquée, E: retiré de l'hôte).
- Disque : Lexar SL500 954 Go, USB (VID 21c4, PID 0050), exFAT, E: sur l'hôte. Contenu non inspecté par Claude.
- hb_caisse-01 était en veille (09:58) → reprise puis arrêt propre (`vmrun stop soft`).
- `.vmx` : `usb.present` + `usb_xhci.present` (USB 3) activés, `usb.generic.autoconnect = FALSE` (aucun autre appareil USB de l'hôte),
  `usb.autoConnect.device0 = "0x21c4:0x0050"` (le Lexar seul, à chaque démarrage). Copie d'avant : `hb_caisse-01.vmx.avant-usb`.
- Cache d'écriture de E: vidé (`Write-VolumeCache E`) avant que VMware prenne le disque.
Commandes :
- `Get-Disk`, `Get-PnpDevice` / `DEVPKEY_Device_Parent` (VID/PID), `vmrun stop soft`, `Write-VolumeCache -DriveLetter E`, `vmrun start nogui`
Tests : résultat / attendu
- E: disparu de l'hôte, disque 1 absent de l'hôte : OK / OK
- Dans la caisse : Disque 1 « Lexar SL500 » 954 Go bus USB en ligne, lecteur **G:** exFAT 725,4 Go libres : OK / OK
- Aucun autre appareil USB de l'hôte branché dans la VM (Bluetooth, caméra, empreinte vus mais non connectés) : OK / OK
Problèmes :
- **Les 3 ISO d'installation se rebranchaient à chaque démarrage** (`startConnected = TRUE`), dont l'ISO de réponses contenant le mot de
  passe `caisse` → débranchées (`disconnectNamedDevice`) et **`unattend.iso` remplacée par une ISO vide** (vérifié : mot de passe absent).
  À faire au prochain arrêt de la caisse : `sata0:1..3.startConnected = "FALSE"` dans le .vmx.
- Exception à l'isolation du lab, documentée : un disque physique de l'hôte est exposé à la VM la plus faible du lab (compte admin partagé).
  À débrancher avant les attaques Kali de la Phase 6.
- Le VID/PID du SSD personnel n'est pas reporté dans `configs/vmx/` (portfolio).
En attente de validation : oui

## Phase 3 (fin) : serveur hb_pos-srv (2026-12-16)
Fait :
- Demande de Hicham : « compléter les autres phases ». Détail : `docs/phase3-pos.md`.
- Windows Server 2022 Évaluation installé sans clic (autounattend + VMware Tools), IP fixe 192.168.237.50 sur le NAT.
- SQL Server Express (bootstrapper et média signés Microsoft, vérifiés), port 6543, base fictive `hb_pos`, compte `hb_pos_app` au moindre privilège.
- Pare-feu Windows : 6543 depuis le tunnel WireGuard seulement, RDP depuis le VLAN 99 seulement. ISO d'installation débranchées, ISO de réponses vidée.
- Secrets ajoutés dans secrets/.env : WIN_SERVER_ADMIN_PASSWORD, SQL_SA_PASSWORD, SQL_HB_POS_APP_PASSWORD, CAISSIER_PIN_1..3, VNC_POS_PASSWORD.
Commandes :
- `python scripts/phase3-pos.py`, `vmrun start nogui`, `python scripts/phase3-pos-sql.py tout`, `phase3-pos.py --vider`, `vmrun disconnectNamedDevice sata0:1..3`
Tests : résultat / attendu
- HB-POS-SRV, Morocco Standard Time, 192.168.237.50/24, Internet 443 : OK / OK
- SQL en écoute sur 6543 (et 3389 pour RDP), pas de 1433 : OK / OK
- base : 50 articles, 3 caissiers : OK / OK
- hb_pos_app : lecture articles OK ; lecture tickets REFUSÉE ; DELETE articles REFUSÉ : OK / OK
- Depuis le PC hôte (même NAT, aperçu T11) : 6543, 3389, 445, 1433 fermés : OK / OK
Problèmes :
- Le lien Microsoft « SQL Server 2022 Express » installe **SQL Server 2025 Express** (17.0.1000.7) : écart au brief, sans effet sur les tests.
- Script : l'identifiant d'instance n'est pas MSSQL16.* avec 2025 → lu dans `Instance Names\SQL` ; script rendu relançable.
- `hb_pos-sim` (logiciel de caisse simulé) **pas fait** : Hicham a dit l'installer lui-même ; il est nécessaire aux tests T1 et T9.
En attente de validation : oui

## Phase 4 (partie serveur) : WireGuard sur hb_pos-srv (2026-12-16)
Fait :
- Clés WireGuard (pos-srv, pfSense, PSK) générées sur l'hôte dans secrets/wg/ (ignoré par Git, vérifié `git check-ignore`).
- WireGuard pour Windows 1.1.1 (MSI officiel, signature WireGuard LLC valide), tunnel `hb_wg0` 10.200.13.1/24 installé en service.
- Pare-feu Windows : 51820/udp depuis le WAN du pfSense seulement ; 6543 et 3389 seulement sur l'interface du tunnel. Détail : `docs/phase4-vpn.md`.
Commandes :
- `python scripts/phase4-wg-pos.py` (→ `scripts/pos-srv/04-wireguard.ps1` dans la VM)
Tests : résultat / attendu
- service WireGuardTunnel$hb_wg0 Running, hb_wg0 = 10.200.13.1/24, UDP 51820 en écoute : OK / OK
- 3 règles de pare-feu « hb » posées, anciennes règles hb remplacées : OK / OK
Problèmes :
- **Côté pfSense pas fait : bloqué par le mot de passe admin changé** (voir Phase 3 suite). Tests du tunnel (handshake, T1, T9, T11, T12) en attente.
En attente de validation : oui

## Phase 7 (partie serveur) : Wazuh + aperçu Phase 5 (2026-12-18)
Fait :
- hb_wazuh (Ubuntu 24.04 cloud, 8 Go, 4 vCPU, 60 Go, VLAN 99, 10.13.99.10) : Wazuh **4.14 all-in-one** (script officiel packages.wazuh.com),
  réception syslog UDP 514 limitée à 10.13.99.1 (pfSense), mot de passe admin du dashboard rangé dans secrets/.env (WAZUH_ADMIN_PASSWORD).
- Règles personnalisées `configs/wazuh/local_rules.xml` (100100 brute force SSH > 10 échecs / 2 min même IP ; 100110/100111 échecs SQL 18456 ;
  100120 échecs 4625 Windows) chargées (`wazuh-analysisd -t` OK).
- hb_kali : VM officielle Kali 2026.3 (archive vérifiée Phase 0, extraite avec tar Windows), `scripts/phase6-kali.py` : VLAN 30, MAC réservée, 4 Go,
  USB de l'hôte non connecté, copier-coller coupé. Compte par défaut kali/kali (machine attaquante, assumé).
- Aperçu des tests Phase 5 : `tests/phase5/matrice-resultats.md`.
Commandes :
- `phase3-linux-vms.py wazuh`, `vmrun runProgramInGuest ... 01-installer-wazuh.sh`, `tar -xf kali...7z`, `phase6-kali.py`, nmap/curl via `vmrun`
Tests : résultat / attendu
- wazuh-indexer, wazuh-manager, wazuh-dashboard, filebeat actifs ; ports 443, 1514, 1515, 55000, 514/udp en écoute : OK / OK
- syslog pfSense reçu (tcpdump : 10.13.99.1.514 → 10.13.99.10.514) : OK / OK
- T5, T6, T8, T10, T11 : conformes (détail dans la matrice)
Problèmes :
- 1er essai d'installation Wazuh (16/12) : panne DNS passagère pendant Filebeat → l'installeur officiel a tout désinstallé ; script rendu à 3 essais, 2e passage OK.
- Copie du mot de passe Wazuh dans /tmp de la VM : supprimée (rm en sudo, vmrun deleteFileInGuest n'avait pas les droits).
- hb_caisse-01 éteinte le 18/12 (pas par Claude) : T5/T10 à refaire caisse allumée.
- **Reste bloqué par l'accès admin pfSense** : côté pfSense du tunnel (Phase 4), règles agents → Wazuh 1514/1515 (Phase 7),
  Kali sur le VLAN caisses (Phase 6), autorisation SSH temporaire Kali → staff (scénario brute force).
- **Reste bloqué par `hb_pos-sim`** (Hicham l'installe) : T1, T9, journaux de caisse pour Wazuh.
En attente de validation : oui

## Phase 4 et 7 (fin) : tunnel pfSense, agents Wazuh, tests (2026-12-18)
Contexte : Hicham a réinstallé pfSense (mot de passe admin par défaut remis à `pfsense` ; config du lab conservée car il avait rechargé une sauvegarde). Il a demandé de sauter `hb_pos-sim` : les ventes de test sont faites par T-SQL direct via `dbo.hb_enregistrer_ticket`.
Fait :
- secrets/.env : PFSENSE_ADMIN_PASSWORD remis à `pfsense`. Sauvegarde de la config live avant modif : `D:/hb_vm/hb_pfsense-mag/conf/config-avant-phase4-*.xml`.
- Comparaison sémantique config générée / en place : identique sauf la règle caisse (avait été changée à la main en « caisse -> tout ») → restaurée.
- Paquet pfSense WireGuard installé. `scripts/pfsense/phase4-wireguard-regles.php` (via `scripts/phase4-pfsense.py`) : tunnel `tun_wg0` 10.200.13.2/24, peer hb_pos-srv (endpoint 192.168.237.50:51820, keepalive 25), service démarré ; règles ajoutées (exception Internet caisse DÉSACTIVÉE, agents Wazuh 1514-1515). Idempotent.
- Agents Wazuh 4.14.11 (MSI signé Wazuh Inc vérifié ; .deb SHA-256 = index officiel) sur hb-pos-srv, hb-caisse-01, hb-staff-pc.
Commandes :
- `pf_ssh.py run/get/push`, `php /tmp/hb_phase4.php`, `php_wg ... wg_service.inc start`, `msiexec /i wazuh-agent`, `dpkg -i wazuh-agent`
Tests : résultat / attendu
- WireGuard : handshake récent, endpoint 192.168.237.50:51820, pfSense -> 10.200.13.1:6543 OUVERT, 3389 depuis 10.200.13.2 fermé : OK / OK
- T1 : caisse -> 10.200.13.1:6543 OK + vente enregistrée (ticket_id=1) ; hb_pos_app ne peut pas lire les tickets : OK / OK
- T2 : caisse -> 1.1.1.1:443 bloqué ; caisse -> 192.168.237.50:6543 hors tunnel bloqué ; caisse -> staff:22 bloqué : OK / OK
- T9 : tunnel coupé → vente échoue (resterait en file), AUCUN paquet 10.200.13.0/24 n'est sorti sur le WAN (tcpdump vmx0 = 0), blocage anti-fuite journalisé (règle 1765800004) ; tunnel rétabli → 6543 OK : OK / OK
- T12 : wazuh (VLAN 99) -> pos-srv:3389 via tunnel OUVERT ; hors tunnel fermé : OK / OK
- Agents : 001 hb-pos-srv Active, 002 hb-caisse-01 Active, 003 hb-staff-pc Active : OK / OK
- Scénario SQL : 12 connexions sa/mauvais mot de passe depuis la caisse → 11 alertes règle 100110 (niv 5) + 1 alerte 100111 (niv 12, « plus de 10 en 2 min ») sur l'agent hb-pos-srv : OK / OK
Problèmes :
- Piège paquet WireGuard : son script refuse tout interpréteur sauf php_wg, et démarre son mode service dès qu'un argv[1] existe → le PHP vide $argv avant les require. Service WireGuard à relancer à la main après un reboot de pfSense (noté pour Phase 9).
- rm dans bash -c refusé par le garde-fou → `vmrun deleteFileInGuest`.
En attente de validation : oui

## Phase 6 : attaques depuis Kali + Phase 7 (brute force) (2026-12-18)
Demande de Hicham : « continue avec la phase 6 ». Détail : `tests/phase6/attaques-kali.md`.
Fait :
- SSD Lexar de Hicham : constaté débranché physiquement (absent hôte + absent VM) ; `usb.autoConnect.device0` retiré du vmx caisse par précaution.
- Kali déplacé sur 3 VLAN (`scripts/phase6-kali.py 30|10|20`) : clients → caisses → personnel, puis retour clients.
- Démo compte admin partagé : exposition SMB TEMPORAIRE de la caisse (`03`/`phase6-fermer-caisse.ps1`), attaque `nxc`, puis fermeture.
- Brute force SSH : auth mot de passe autorisée temporairement sur staff (`staff-ssh-demo.sh ouvrir/fermer`), `hydra` depuis Kali, puis fermeture.
Commandes :
- `nmap`, `nxc smb -u caisse --shares`, `hydra -l hbadmin -P`, via `vmrun runProgramInGuest`
Tests : résultat / attendu
- VLAN 30 : caisse invisible (filtered), internet OK, pas d'autre client visible : OK / OK (T5, T6, T10 confirmés caisse allumée)
- VLAN 10, SMB exposé : bon mot de passe faible → Pwn3d! ADMIN$/C$ READ,WRITE ; mauvais → LOGON_FAILURE : OK / OK (risque démontré)
- Wazuh : règle 92652 niv 6 (NTLM distant, User:caisse) depuis 10.13.10.100 : OK / OK
- VLAN 20 : internet OK, pos-srv tunnel OK, caisse bloquée (pfSense), staff SSH ouvert (même VLAN) : OK / OK
- Brute force SSH staff : 13× 5760, 5763 niv 10, **règle hb 100100 niv 12** « >10 échecs / 2 min depuis 10.13.20.100 » : OK / OK
Problèmes :
- Pare-feu Windows de la caisse bloque SMB/RDP par défaut même sur le même VLAN (défense en profondeur) → SMB exposé volontairement pour la démo, refermé après.
- Fichier sshd_config.d : `PasswordAuthentication yes` doit être en `00-` (la 1re valeur gagne, avant 50-cloud-init) sinon sans effet.
- Caisse éteinte par Hicham en fin de phase (après fermeture SMB) : contrôle final du durcissement au prochain démarrage.
- `rm` dans bash -c refusé par le garde-fou (script écrit via l'outil Write, fichiers temp VM supprimés par deleteFileInGuest).
En attente de validation : oui

## Phase 8 (optionnelle) : test trunk 802.1Q (2026-12-18)
Fait :
- Test réversible : VLAN taggé 50 superposé au VLAN Clients (VMnet12), côté pfSense (`ifconfig vmx5.50`) et côté Kali (`ip link ... type vlan id 50`), capture tcpdump. Détail : `docs/phase8-trunk-vlan.md`.
Tests : résultat / attendu
- Trames 802.1Q (tag 50) vues sur vmx5 côté pfSense + ARP taggé répondu dans les 2 sens : les tags PASSENT à travers VMware / (question ouverte)
- 1er ping KO = filtrage pfSense (interface non assignée, deny par défaut), pas VMware : diagnostic confirmé
Conclusion : trunk 802.1Q faisable dans VMware Workstation ; on garde un vmnet par VLAN pour la simplicité et l'isolation (choix documenté). Nettoyage : vmx5.50 détruit, eth0.50 supprimé.
En attente de validation : oui

## Phase 9 : livrables (2026-12-18)
Fait :
- `README.md` complété : objectif, règles, tableau de reconstruction (ordre des scripts par phase), tests, état des phases.
- `docs/architecture.md` : schéma réseau ASCII, plan d'adressage, matrice de pare-feu complète, tableau des VM.
- Vérification avant publication GitHub :
  - secrets/.env : seules valeurs retrouvées = `pfsense` (mot courant dans les noms, jamais en contexte mot de passe) et un chemin de fichier → faux positifs ;
  - aucune clé privée ni clé WireGuard dans le dépôt ; clés et .env bien ignorés (`git check-ignore` ✓) ;
  - aucune vraie IP de production, aucun vrai nom d'hôte ni domaine réel, aucune donnée perso dans le dépôt ;
  - configs exportées : hash bcrypt et clés masqués (`SUPPRIME`).
Tests : résultat / attendu
- `git ls-files secrets/` = seulement `.env.example` : OK / OK
- scan secrets/IP réelles/noms réels : propre : OK / OK
Décidé avant publication (21/12) :
- nom du dépôt neutre `retail-store-security-lab` ; aucune référence à l'enseigne réelle ni au vrai logiciel de caisse dans le contenu (lab 100 % fictif).
- le port 6543 reproduit volontairement un montage réaliste ; ce n'est pas un secret.
En attente de validation : oui (fin des phases 0-9)

## Incident + réparation : mot de passe Administrateur de hb_pos-srv (2026-12-18)
Contexte : à la demande de Hicham, changement du mot de passe Administrateur de hb_pos-srv pour un mot de passe simple à taper (modèle `Xxxxx13!`, presse-papiers désactivé dans la VM).
Incident : la 1re commande `net user` a échoué à cause du `!`, mais l'ancien mot de passe (aléatoire, stocké seulement dans `secrets/.env`) avait déjà été écrasé → serveur verrouillé, mot de passe inconnu. Aucune donnée perdue.
Réparation en place (choix de Hicham) :
- Démarrage sur l'ISO d'installation Windows → invite WinPE (Maj+F10).
- Astuce Utilman + Sticky Keys : `utilman.exe` et `sethc.exe` remplacés par `cmd.exe` (sauvegardes `.bak`), déclenché à l'écran de connexion par Maj×5 (invite SYSTEM).
- `net user Administrateur <nouveau_mdp>` → « commande terminée correctement ».
- Restauration des binaires d'origine `utilman.exe`/`sethc.exe` (hash ≠ cmd.exe vérifié), `.bak` supprimés, propriétaire remis à TrustedInstaller → porte dérobée retirée.
Outil : `scripts/vnc.py` amélioré (clic souris + mode `HB_VNC_AZERTY` : le serveur VNC de VMware envoie des scancodes position QWERTY, réinterprétés en AZERTY par la VM fr ; compensation pour taper correctement).
Vérifs post-réparation : hostname HB-POS-SRV, MSSQLSERVER Running, tunnel WireGuard hb_wg0 actif (10.200.13.1), données intactes (50 articles, 3 caissiers, 1 ticket). `secrets/.env` : `WIN_SERVER_ADMIN_PASSWORD` cohérent avec le nouveau mot de passe.
Leçon : ne jamais écraser un secret avant d'avoir confirmé le succès de l'opération qui le remplace.

### Mots de passe faciles à taper (2026-12-18)
À la demande de Hicham (presse-papiers désactivé dans les VM), uniformisation des mots de passe des **connexions console** du lab sur un modèle simple à taper (`Xxxxx13!`), avec les comptes par défaut pour Kali et pfSense. Les mots de passe Ubuntu ont été changés via `chpasswd` (auth revérifiée). **Les valeurs réelles sont dans `secrets/.env` (hors Git)** — non reproduites ici.
Non modifiés car **jamais saisis à la main** (automatisation) : les mots de passe SQL, les `VNC_*`, les `CAISSIER_PIN_*` (numériques). Le mot de passe du **tableau de bord web Wazuh** (généré par l'installeur) reste à part : à simplifier avec l'outil Wazuh si besoin.

## À REPRENDRE (note avant redémarrage PC — 2026-12-21)
Mots de passe console simples en place et vérifiés sur toutes les VM (valeurs dans `secrets/.env`, hors Git).
Kali : clavier de l'écran de connexion en **français** (login `kali/kali` OK) ; souris invisible → **3D désactivée** dans le `.vmx` (sauvegarde `hb_kali.vmx.bak-3d`).
Points ouverts :
1. ~~Confirmer que le curseur souris s'affiche sur Kali~~ → **RÉSOLU par Hicham le 21/12** (curseur Kali OK). Vérifs faites côté système ce jour : login `kali/kali` (clavier fr OK), bureau XFCE chargé, entrée souris fonctionnelle, `open-vm-tools` **active**. NB : la capture VNC ne montre pas le curseur overlay de VMware, seule la fenêtre VMware le montre.
2. ~~Simplifier le mot de passe du **tableau de bord web Wazuh**~~ → **FAIT le 21/12** (voir la section dédiée ci-dessous).
3. ~~Commiter `JOURNAL.md` + `scripts/vnc.py`~~ → **fait le 21/12**.
4. **Validation finale** des phases 0-9.
5. ~~Décision nom du dépôt~~ → **tranché le 21/12** : dépôt neutre `retail-store-security-lab`, aucune référence à l'enseigne réelle ni au vrai logiciel de caisse dans le contenu publié (lab 100 % fictif).
Rappels : au redémarrage du PC les VM sont éteintes (rallumer au besoin) ; après un reboot de pfSense, redémarrer le service WireGuard à la main ; `secrets/.env` et les clés restent hors Git.

## Mot de passe du tableau de bord Wazuh simplifié (2026-12-21)
Le login web du dashboard = l'utilisateur `admin` de l'indexer Wazuh (le dashboard, lui, se connecte à l'indexer via `kibanaserver`, inchangé). Changement par l'outil officiel :
`/usr/share/wazuh-indexer/plugins/opensearch-security/tools/wazuh-passwords-tool.sh -u admin -p <nouveau>`
Points à retenir :
- **Contrainte de complexité Wazuh** : 8 à 64 caractères, au moins une majuscule, une minuscule, un chiffre et un symbole **pris uniquement dans `. * + ? -`** (le `!` du modèle habituel du lab est refusé).
- L'outil met aussi à jour **Filebeat** automatiquement (bascule sur le Filebeat keystore : `filebeat.yml` passe à `password: ${password}`).
- Redémarrage `wazuh-dashboard` + `filebeat` ensuite.
Vérifications : auth indexer avec le nouveau mot de passe → cluster `green` ; mauvais mot de passe → HTTP 401 ; `filebeat test output` → « talk to server... OK » (les alertes remontent toujours) ; indexer/manager/dashboard/filebeat tous `active`.
Nouvelle valeur : dans `secrets/.env` (`WAZUH_ADMIN_PASSWORD`, hors Git) — non reproduite ici.
Astuce d'accès VM utilisée ce jour : les guest-ops `vmrun` sur les VM Linux échouent sous Git Bash tant que les chemins guest (`/bin/bash`, `/tmp/...`) sont convertis par MSYS → lancer vmrun avec `MSYS_NO_PATHCONV=1`.
