"""Phase 3 : installe SQL Server 2022 Express + la base fictive hb_pos dans hb_pos-srv (via vmrun).

Les secrets (mot de passe sa, compte applicatif, PIN de test) viennent de secrets/.env, sont déposés dans la VM
dans des fichiers temporaires puis supprimés. Usage : phase3-pos-sql.py [sql|base|tout]
"""
import hashlib
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VMRUN = r"C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe"
VMX = r"D:\hb_vm\hb_pos-srv\hb_pos-srv.vmx"
ENV = ROOT / "secrets" / ".env"


def env(name: str, gen=None) -> str:
    lines = ENV.read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line.startswith(name + "=") and line.split("=", 1)[1].strip():
            return line.split("=", 1)[1].strip()
    if gen is None:
        raise SystemExit(f"{name} absent de secrets/.env")
    v = gen()
    with ENV.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{name}={v}\n")
    return v


def vm(*args, check=True):
    cmd = [VMRUN, "-T", "ws", "-gu", "Administrateur", "-gp", env("WIN_SERVER_ADMIN_PASSWORD"), args[0], VMX, *args[1:]]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"vmrun {args[0]} : {r.stdout}{r.stderr}")
    return r


def ps(script_in_guest: str):
    return vm("runProgramInGuest", r"C:\Windows\System32\cmd.exe",
              f"/c powershell -NoProfile -ExecutionPolicy Bypass -File {script_in_guest}", check=False)


def put_text(text: str, guest: str):
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tmp", encoding="utf-8") as f:
        f.write(text)
    try:
        vm("CopyFileFromHostToGuest", f.name, guest)
    finally:
        Path(f.name).unlink()


def get_text(guest: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "out.txt"
        r = vm("CopyFileFromGuestToHost", guest, str(p), check=False)
        return p.read_text(encoding="utf-8-sig", errors="replace") if r.returncode == 0 else ""


def ini() -> str:
    return "\r\n".join([
        "[OPTIONS]", 'ACTION="Install"', 'FEATURES=SQLENGINE', 'INSTANCENAME="MSSQLSERVER"', 'QUIET="True"',
        'IACCEPTSQLSERVERLICENSETERMS="True"', 'UPDATEENABLED="False"', 'SECURITYMODE="SQL"',
        f'SAPWD="{env("SQL_SA_PASSWORD")}"', 'SQLSYSADMINACCOUNTS="BUILTIN\\Administrateurs"',
        'TCPENABLED="1"', 'NPENABLED="0"', 'SQLSVCSTARTUPTYPE="Automatic"', 'BROWSERSVCSTARTUPTYPE="Disabled"', ""])


def clean():
    for f in (r"C:\Windows\Temp\hb_sql.ini", r"C:\Windows\Temp\hb_pos.sql", r"C:\Windows\Temp\01-sql-install.ps1",
              r"C:\Windows\Temp\02-base-hb_pos.ps1"):
        vm("deleteFileInGuest", f, check=False)


def sql():
    put_text(ini(), r"C:\Windows\Temp\hb_sql.ini")
    vm("CopyFileFromHostToGuest", str(ROOT / "scripts" / "pos-srv" / "01-sql-install.ps1"), r"C:\Windows\Temp\01-sql-install.ps1")
    r = ps(r"C:\Windows\Temp\01-sql-install.ps1")
    print("install exit", r.returncode)
    print(get_text(r"C:\hb_lab\sql-install.log"))


def base():
    sql_txt = (ROOT / "scripts" / "pos-srv" / "hb_pos.sql").read_text(encoding="utf-8")
    sql_txt = sql_txt.replace("$(APP_PASSWORD)", env("SQL_HB_POS_APP_PASSWORD").replace("'", "''"))
    for i in (1, 2, 3):
        pin = env(f"CAISSIER_PIN_{i}", gen=lambda: f"{secrets.randbelow(10000):04d}")
        sel = secrets.token_hex(8)
        sql_txt = sql_txt.replace(f"$(SEL{i})", sel).replace(f"$(HASH{i})", hashlib.sha256((sel + pin).encode()).hexdigest())
    put_text(ini(), r"C:\Windows\Temp\hb_sql.ini")
    put_text(sql_txt, r"C:\Windows\Temp\hb_pos.sql")
    vm("CopyFileFromHostToGuest", str(ROOT / "scripts" / "pos-srv" / "02-base-hb_pos.ps1"), r"C:\Windows\Temp\02-base-hb_pos.ps1")
    r = ps(r"C:\Windows\Temp\02-base-hb_pos.ps1")
    print("base exit", r.returncode, r.stdout, r.stderr)
    print(get_text(r"C:\hb_lab\base-ok.txt"))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "tout"
    try:
        if what in ("sql", "tout"):
            sql()
        if what in ("base", "tout"):
            base()
    finally:
        clean()
