# Phase 8 (optionnelle) : trunk 802.1Q dans VMware Workstation

## Question
Le lab utilise **un vmnet host-only par VLAN** (VMnet10→14). Un vrai trunk 802.1Q (plusieurs VLAN taggés sur un seul lien) est-il possible dans VMware Workstation ?

## Test réalisé (réversible, sans rien de persistant)
Sur le segment VMnet12, en superposant un VLAN taggé **50** au VLAN Clients existant :
- pfSense : `ifconfig vmx5.50 create` + `ifconfig vmx5.50 inet 10.13.50.1/24 up` (interface VLAN taggée, non assignée au GUI) ;
- Kali : `ip link add link eth0 name eth0.50 type vlan id 50` + IP 10.13.50.66/24 ;
- capture `tcpdump` sur pfSense pendant que Kali émet des trames taggées.

## Résultat : **les tags 802.1Q passent**
```
# sur vmx5 (pfSense), filtre "vlan 50" :
00:50:56:13:30:01 > 00:50:56:13:30:66, ethertype 802.1Q (0x8100), vlan 50, ARP Reply 10.13.50.1 is-at ...
# sur vmx5.50 : l'ARP Request de Kali (10.13.50.66) arrive et reçoit sa réponse.
```
→ VMware Workstation **transporte bien les trames 802.1Q** sur un réseau host-only : l'échange ARP taggé fonctionne dans les deux sens.
Le premier essai (ping KO) ne venait **pas** de VMware mais du **pare-feu pfSense** : une interface VLAN non assignée dans le GUI n'a aucune règle → `pf` bloque le trafic L3 par défaut (l'ARP, en L2, passe quand même).

## Conclusion / choix retenu
Un trunk 802.1Q est **faisable** dans ce lab : il suffirait d'assigner des interfaces VLAN (`vmx_.<tag>`) dans pfSense sur un seul vmnet et d'y porter les règles.
**On garde néanmoins un vmnet par VLAN** pour le lab, car :
- l'isolation est plus simple à lire et à démontrer (un câble = un VLAN, pas de mauvaise surprise de tag) ;
- cela n'exige pas une VM switch (Open vSwitch) supplémentaire ;
- le portfolio montre déjà le cloisonnement inter-VLAN par pfSense, qui est le vrai sujet.
Le test prouve que la migration vers un trunk serait possible sans changer d'hyperviseur.
