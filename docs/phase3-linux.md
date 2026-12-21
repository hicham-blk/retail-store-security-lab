# Phase 3 : VM Linux `hb_staff-pc` et `hb_dvr-sim`

Construites par `scripts/phase3-linux-vms.py staff dvr` à partir de l'image cloud officielle Ubuntu 24.04
(`noble-server-cloudimg-amd64.ova`, empreinte vérifiée en Phase 0) :

1. `ovftool --acceptAllEulas --allowExtraConfig --name=<vm> <ova> D:/hb_vm/` (fourni avec Workstation) ;
2. disque agrandi (`vmware-vdiskmanager -x`), la partition est agrandie au boot par cloud-init ;
3. `.vmx` adapté : vmxnet3 sur le bon vmnet avec la MAC réservée sur pfSense, pas de son / USB / port série,
   copier-coller et dossiers partagés coupés, VNC 127.0.0.1 ;
4. `seed.iso` (NoCloud, volume `cidata`, **hors Git**) : `user-data`, `meta-data`, `network-config` (DHCP sur la MAC).

| VM | vmnet / VLAN | MAC | IP (réservation pfSense) | RAM | Disque | VNC |
|---|---|---|---|---|---|---|
| `hb_staff-pc` | VMnet11 / 20 Personnel | 00:50:56:13:20:10 | 10.13.20.10 | 1 Go | 20 Go | 5911 |
| `hb_dvr-sim` | VMnet13 / 40 Caméras | 00:50:56:13:40:10 | 10.13.40.10 | 512 Mo | 10 Go | 5914 |

cloud-init : nom d'hôte, fuseau Africa/Casablanca, clavier fr, compte `hbadmin` (sudo, clé `secrets/hb_lab_ed25519.pub`,
mot de passe `LINUX_ADMIN_PASSWORD` en hash bcrypt pour `vmrun` et la console), **SSH par mot de passe désactivé**, root désactivé.
`hb_dvr-sim` : page `/opt/hb_dvr/www/index.html` servie sur le port 80 par `python3 -m http.server`
(service `hb-dvr-web`, DynamicUser + CAP_NET_BIND_SERVICE) ; aucun paquet à installer, le VLAN 40 n'ayant pas Internet.

Administration depuis l'hôte : l'hôte n'a pas de carte sur les VLAN → `vmrun -gu hbadmin` (open-vm-tools est dans l'image)
ou console VNC.
