"""Phase 4 : génère les clés WireGuard du lab (hors Git, secrets/wg/) et installe le tunnel hb_wg0 sur hb_pos-srv.

Plan : tunnel 10.200.13.0/24, hb_pos-srv = 10.200.13.1 écoute UDP 51820 sur 192.168.237.50 ;
pfSense = 10.200.13.2, c'est lui qui initie (keepalive 25 s). Pas de NAT dans le tunnel : les IP des VLAN 10/20/99
arrivent telles quelles sur le serveur (traçabilité Wazuh).
Sortie : secrets/wg/pfsense-peer.txt = ce qu'il faut saisir dans pfSense (clé privée pfSense, clé publique pos-srv, PSK).
"""
import base64
import importlib.util
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ROOT = Path(__file__).resolve().parent.parent
W = ROOT / "secrets" / "wg"
spec = importlib.util.spec_from_file_location("c", ROOT / "scripts" / "phase3-pos-sql.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def keypair(name: str):
    f = W / f"{name}.key"
    if not f.exists():
        k = X25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                                                      serialization.NoEncryption())
        f.write_text(base64.b64encode(k).decode() + "\n", encoding="ascii")
    priv = f.read_text(encoding="ascii").strip()
    pub = X25519PrivateKey.from_private_bytes(base64.b64decode(priv)).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return priv, base64.b64encode(pub).decode()


def main() -> None:
    W.mkdir(parents=True, exist_ok=True)
    c_priv, c_pub = keypair("pos")
    p_priv, p_pub = keypair("pfsense")
    psk_f = W / "psk.key"
    if not psk_f.exists():
        import os
        psk_f.write_text(base64.b64encode(os.urandom(32)).decode() + "\n", encoding="ascii")
    psk = psk_f.read_text(encoding="ascii").strip()
    conf = (f"[Interface]\r\nPrivateKey = {c_priv}\r\nAddress = 10.200.13.1/24\r\nListenPort = 51820\r\n\r\n"
            f"[Peer]\r\n# hb_pfsense-mag\r\nPublicKey = {p_pub}\r\nPresharedKey = {psk}\r\n"
            f"AllowedIPs = 10.200.13.2/32, 10.13.10.0/24, 10.13.20.0/24, 10.13.99.0/24\r\n")
    (W / "pfsense-peer.txt").write_text(
        "A saisir dans pfSense (VPN > WireGuard), jamais dans Git\n"
        f"Tunnel tun_wg0 : cle privee = {p_priv} ; port d'ecoute 51820 ; adresse interface 10.200.13.2/24\n"
        f"Peer hb_pos-srv : endpoint 192.168.237.50:51820 ; keepalive 25 ; cle publique = {c_pub}\n"
        f"Pre-shared key = {psk}\nAllowed IPs = 10.200.13.1/32\n", encoding="utf-8")
    c.vm("runProgramInGuest", r"C:\Windows\System32\cmd.exe", r"/c mkdir C:\hb_lab\wg", check=False)
    c.put_text(conf, r"C:\hb_lab\wg\hb_wg0.conf")
    c.vm("CopyFileFromHostToGuest", str(ROOT / "scripts" / "pos-srv" / "04-wireguard.ps1"), r"C:\Windows\Temp\04.ps1")
    r = c.ps(r"C:\Windows\Temp\04.ps1")
    c.vm("deleteFileInGuest", r"C:\Windows\Temp\04.ps1", check=False)
    print("exit", r.returncode)
    print(c.get_text(r"C:\hb_lab\wg-install.log"))
    print(c.get_text(r"C:\hb_lab\wg-verif.txt"))
    print("cle publique pos-srv :", c_pub, "| cle publique pfSense :", p_pub)


if __name__ == "__main__":
    main()
