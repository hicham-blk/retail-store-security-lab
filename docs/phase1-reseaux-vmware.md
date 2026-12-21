# Phase 1 : réseaux VMware (vmnet10 à vmnet14)

Fait à la main dans **Edit > Virtual Network Editor** (VMware Workstation 17.6.1, interface en anglais).

| Réseau | Type | Connexion à l'hôte | DHCP VMware | Sous-réseau affiché | VLAN |
|---|---|---|---|---|---|
| VMnet10 | Host-only | non | non | 10.13.10.0 / 255.255.255.0 | 10 Caisses |
| VMnet11 | Host-only | non | non | 10.13.20.0 / 255.255.255.0 | 20 Personnel |
| VMnet12 | Host-only | non | non | 10.13.30.0 / 255.255.255.0 | 30 Wi-Fi clients |
| VMnet13 | Host-only | non | non | 10.13.40.0 / 255.255.255.0 | 40 Caméras |
| VMnet14 | Host-only | non | non | 10.13.99.0 / 255.255.255.0 | 99 Admin / IT |

Sans connexion à l'hôte, le PC Windows n'a aucune carte sur ces réseaux : il ne peut ni joindre les VM
ni servir de passerelle. Le sous-réseau saisi est seulement indicatif (c'est pfSense qui fait le DHCP).

## Étapes

1. VMware Workstation > menu **Edit > Virtual Network Editor…**
2. En bas à droite : **Change Settings** (accepter la demande administrateur).
3. **Add Network…** > choisir **VMnet10** > **OK**.
4. VMnet10 sélectionné dans la liste, en bas :
   - cocher **Host-only (connect VMs internally in a private network)** ;
   - **décocher** « Connect a host virtual adapter to this network » ;
   - **décocher** « Use local DHCP service to distribute IP address to VMs » ;
   - Subnet IP : `10.13.10.0`, Subnet mask : `255.255.255.0`.
5. **Apply**.
6. Recommencer les étapes 3 à 5 pour VMnet11 (`10.13.20.0`), VMnet12 (`10.13.30.0`),
   VMnet13 (`10.13.40.0`), VMnet14 (`10.13.99.0`).
7. Ne **pas** toucher à VMnet0 (Bridged), VMnet1 ni VMnet8 (NAT). Aucune VM du lab ne sera branchée sur VMnet0.
8. **OK** pour fermer.

## Méthode réellement utilisée (2026-12-15)

À la demande de Hicham, les réseaux ont été créés **en ligne de commande** plutôt que dans l'interface :
`scripts/phase1-creer-vmnets.ps1`, lancé en administrateur (fenêtre UAC acceptée par Hicham). Il appelle
`vnetlib64.exe -- add vnet vmnetN`, `set vnet vmnetN mask`, `set vnet vmnetN addr`, sans `add adapter` ni `add dhcp`.
La configuration VMware d'avant est sauvegardée dans `D:\hb_vm\vmnet-config-avant-20261215-142045.txt`
(ruche de registre binaire ; restauration : `vnetlib64.exe -- import <fichier>` en administrateur).

Vérification (lecture seule) : `tests/phase1/verifier-vmnets.ps1` → `tests/phase1/resultat-verification.txt`.
