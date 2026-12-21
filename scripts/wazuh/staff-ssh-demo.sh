#!/bin/bash
# Phase 7 : autorise/ferme TEMPORAIREMENT l'auth SSH par mot de passe sur hb_staff-pc (demo brute force).
# Usage (en sudo) : staff-ssh-demo.sh ouvrir|fermer
CONF=/etc/ssh/sshd_config.d/00-hb-demo.conf
case "$1" in
  ouvrir) echo "PasswordAuthentication yes" > "$CONF" ;;
  fermer) [ -f "$CONF" ] && unlink "$CONF" ;;
esac
systemctl restart ssh
sshd -T 2>/dev/null | grep ^passwordauthentication
