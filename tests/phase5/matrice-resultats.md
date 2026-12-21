# Matrice de tests (Phase 5) : état au 2026-12-18

Légende : ✅ conforme · ⏳ en attente (raison) · ❌ non conforme

| Test | Source → destination | Attendu | Résultat | Preuve |
|---|---|---|---|---|
| T1 | caisse-01 → pos-srv:6543 + vente | OK, ticket en base | ✅ (18/12) | ticket_id=1 via `hb_enregistrer_ticket` (tunnel) |
| T2 | caisse-01 → 1.1.1.1:443 | Bloqué | ✅ (15/12) | `Test-NetConnection` False |
| T3 | staff-pc → caisse-01 (ping, 445, 3389) | Bloqué | ✅ (15/12) | filter.log règle 1765800008 |
| T4 | staff-pc → Internet | OK | ✅ (15/12) | curl https 200 |
| T5 | kali → caisse, staff, dvr (nmap) | Rien de visible | ✅ (18/12) | tous ports `filtered` |
| T6 | kali → Internet | OK | ✅ (18/12) | curl https://www.kali.org 200 |
| T7 | dvr-sim → Internet | Bloqué | ✅ (15/12) | filter.log règle 1765800016 |
| T8 | wazuh → dvr-sim:80 | OK | ✅ (18/12) | curl 200 |
| T9 | tunnel coupé, vente caisse | file d'attente, pas de fuite, renvoi | ✅ (18/12) | 0 paquet 10.200.13/24 sur le WAN, blocage anti-fuite journalisé |
| T10 | kali → caisse 445 / 3389 | Bloqué | ✅ (18/12) | `filtered` |
| T11 | NAT hors tunnel → pos-srv 6543 / 3389 | Bloqué | ✅ (16/12 depuis l'hôte, 18/12 depuis kali) | `ferme` / `filtered` |
| T12 | wazuh (VLAN 99) via tunnel → pos-srv:3389 | OK | ✅ (18/12) | TCP 3389 OUVERT via tunnel, fermé hors tunnel |

Constat en plus : kali ne voit aucun autre hôte du VLAN 30 que la passerelle (`nmap -sn` : 2 hôtes, pfSense + lui-même).

**Bilan 18/12 : 11 tests conformes (T1 à T12).** T5/T10 confirmés caisse ALLUMÉE le 18/12 (tous ports filtered depuis le VLAN clients).

## Scénarios Wazuh (Phase 7)
- Échecs SQL (sa, mauvais mot de passe) depuis la caisse → règle 100110 x11 + 100111 (niv 12) sur hb-pos-srv : ✅
- Agents actifs : hb-pos-srv, hb-caisse-01, hb-staff-pc : ✅
- Brute force SSH Kali → hb-staff-pc : ✅ règle hb 100100 niv 12 (18/12, `tests/phase6/attaques-kali.md`).
- Compromission caisse (compte admin partagé) détectée : ✅ règle 92652 NTLM depuis Kali.
