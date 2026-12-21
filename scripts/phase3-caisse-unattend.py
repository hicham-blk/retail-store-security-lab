"""Phase 3 : construit l'ISO de réponses de hb_caisse-01 (autounattend.xml à la racine).

Entrée  : configs/windows/autounattend-caisse.template.xml (sans secret, dans Git)
Sortie  : D:/hb_vm/hb_caisse-01/unattend.iso (contient le mot de passe : HORS Git)
Le programme d'installation de Windows lit autounattend.xml à la racine de tout lecteur amovible.
"""
import io
from pathlib import Path

import pycdlib

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "configs" / "windows" / "autounattend-caisse.template.xml"
OUT = Path("D:/hb_vm/hb_caisse-01/unattend.iso")


def env(name: str) -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit(f"{name} absent de secrets/.env")


def main() -> None:
    xml = TEMPLATE.read_text(encoding="utf-8").replace("__CAISSE_PASSWORD__", env("CAISSE_LOCAL_PASSWORD"))
    assert "__" not in xml.split("-->", 1)[1], "jeton non remplacé"
    data = xml.encode("utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, joliet=3, vol_ident="HB_UNATTEND")
    iso.add_fp(io.BytesIO(data), len(data), "/AUTOUNAT.XML;1", joliet_path="/autounattend.xml")
    iso.write(str(OUT))
    iso.close()
    print(f"ecrit : {OUT} ({len(data)} octets de XML)")


if __name__ == "__main__":
    main()
