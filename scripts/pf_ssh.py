"""SSH/SFTP vers hb_pfsense-mag depuis l'hôte (WAN, réseau NAT VMware).

Usage :
  pf_ssh.py run "<commande>"
  pf_ssh.py get <distant> <local>
  pf_ssh.py put <local> <distant>
  pf_ssh.py push <local> <distant>   (par cat, marche pour /conf)
Hôte : HB_PF_HOST (défaut 192.168.237.129). Compte : admin.
Mot de passe : HB_PF_PASS si défini (ex. « pfsense » avant restauration),
sinon PFSENSE_ADMIN_PASSWORD de secrets/.env.
Le shell de admin est le menu pfSense : les commandes passent par « exec_command »
qui lance /bin/sh -c, pas le menu.
"""
import os
import sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parent.parent


def env(name: str) -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    return ""


def main() -> None:
    cmd, *args = sys.argv[1:]
    host = os.environ.get("HB_PF_HOST", "192.168.237.129")
    pw = os.environ.get("HB_PF_PASS") or env("PFSENSE_ADMIN_PASSWORD")
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())  # lab : clé d'hôte neuve à chaque installation
    c.connect(host, username="admin", password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    try:
        if cmd == "run":
            _, out, err = c.exec_command(args[0], timeout=120)
            sys.stdout.write(out.read().decode(errors="replace"))
            sys.stderr.write(err.read().decode(errors="replace"))
            sys.exit(out.channel.recv_exit_status())
        if cmd == "push":  # SFTP ne voit pas /conf : écriture par cat
            stdin, out, err = c.exec_command(f"cat > {args[1]}", timeout=60)
            stdin.write(Path(args[0]).read_bytes())
            stdin.channel.shutdown_write()
            sys.exit(out.channel.recv_exit_status())
        sftp = c.open_sftp()
        if cmd == "get":
            sftp.get(args[0], args[1])
        elif cmd == "put":
            sftp.put(args[0], args[1])
        sftp.close()
    finally:
        c.close()


if __name__ == "__main__":
    main()
