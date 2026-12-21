"""Phase 4 côté pfSense : dépose les clés (JSON temporaire) + scripts/pfsense/phase4-wireguard-regles.php,
l'exécute avec php, puis efface les fichiers temporaires."""
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ROOT = Path(__file__).resolve().parent.parent
W = ROOT / "secrets" / "wg"
PF = [sys.executable, str(ROOT / "scripts" / "pf_ssh.py")]
os.environ["MSYS_NO_PATHCONV"] = "1"


def rd(name: str) -> str:
    return (W / name).read_text(encoding="ascii").strip()


def main() -> None:
    cpub = X25519PrivateKey.from_private_bytes(base64.b64decode(rd("pos.key"))).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    data = {"pfsense_priv": rd("pfsense.key"), "pos_pub": base64.b64encode(cpub).decode(), "psk": rd("psk.key")}
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".json") as f:
        json.dump(data, f)
    try:
        subprocess.run(PF + ["push", f.name, "/tmp/hb_wg.json"], check=True)
        subprocess.run(PF + ["push", str(ROOT / "scripts" / "pfsense" / "phase4-wireguard-regles.php"), "/tmp/hb_phase4.php"], check=True)
        subprocess.run(PF + ["run", "chmod 600 /tmp/hb_wg.json; php /tmp/hb_phase4.php /tmp/hb_wg.json 2>&1 | tail -20; "
                                    "rm -f /tmp/hb_wg.json /tmp/hb_phase4.php"], check=True)
    finally:
        Path(f.name).unlink()


if __name__ == "__main__":
    main()
