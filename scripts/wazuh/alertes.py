#!/usr/bin/env python3
"""Résumé des alertes Wazuh (sur hb_wazuh, en sudo) : python3 alertes.py [agent|regle-prefixe] [n]"""
import json, sys
filtre = sys.argv[1] if len(sys.argv) > 1 else ""
n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
c, last, ex = {}, {}, {}
for l in open('/var/ossec/logs/alerts/alerts.json', encoding='utf-8', errors='replace'):
    a = json.loads(l)
    r, ag = a['rule'], a.get('agent', {}).get('name', '')
    if filtre and filtre != ag and not r['id'].startswith(filtre):
        continue
    k = (r['id'], r['level'], r['description'][:90], ag)
    c[k] = c.get(k, 0) + 1
    last[k] = a['timestamp'][:19]
    ex[k] = a.get('data', {}).get('srcip') or a.get('data', {}).get('win', {}).get('eventdata', {}).get('ipAddress', '')
for k, v in sorted(c.items(), key=lambda x: last[x[0]])[-n:]:
    print(f"{v:4} x regle {k[0]} niv {k[1]} | {k[2]} | agent {k[3]} | ip {ex[k]} | dernier {last[k]}")
