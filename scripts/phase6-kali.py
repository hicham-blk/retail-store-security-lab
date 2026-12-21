"""Phase 6 : adapte la VM officielle Kali (kali-linux-2026.3-vmware-amd64, extraite dans D:/hb_vm/hb_kali).

Une seule carte vmxnet3 sur le VLAN 30 Clients (VMnet12) avec la MAC réservée sur pfSense (10.13.30.66),
4 Go, pas de son / Bluetooth / USB de l'hôte (souris USB virtuelle gardée), copier-coller coupé, VNC 127.0.0.1:5930.
Usage : phase6-kali.py [vlan]   vlan = 30 (défaut), 10 ou 20 : déplace Kali (Phase 6 : caisses puis personnel).
VM éteinte obligatoire. Compte Kali par défaut (kali/kali) : c'est la machine de l'attaquant, documenté.
"""
import secrets
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = Path("D:/hb_vm/hb_kali")
VNETS = {"30": "VMnet12", "10": "VMnet10", "20": "VMnet11"}


def env(name: str) -> str:
    p = ROOT / "secrets" / ".env"
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "=") and line.split("=", 1)[1].strip():
            return line.split("=", 1)[1].strip()
    v = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(8))
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{name}={v}\n")
    return v


def main() -> None:
    vlan = sys.argv[1] if len(sys.argv) > 1 else "30"
    src = next(D.glob("kali-linux-*.vmx"), None)
    vmx = D / "hb_kali.vmx"
    if src and not vmx.exists():
        src.rename(vmx)
    drop = ("ethernet", "sound", "usb.vbluetooth", "displayname", "memsize", "numvcpus", "remotedisplay.",
            "isolation.tools.", "sharedfolder.", "usb.generic.autoconnect", "serial", "floppy", "uuid.action")
    lines = [l for l in vmx.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.split("=")[0].strip().lower().startswith(drop)]
    add = {
        "displayName": "hb_kali", "memsize": "4096", "numvcpus": "2",
        "ethernet0.present": "TRUE", "ethernet0.virtualDev": "vmxnet3", "ethernet0.connectionType": "custom",
        "ethernet0.vnet": VNETS[vlan], "ethernet0.addressType": "static",
        "ethernet0.address": f"00:50:56:13:{vlan}:66", "ethernet0.startConnected": "TRUE",
        "sound.present": "FALSE", "usb.generic.autoconnect": "FALSE", "usb.vbluetooth.startConnected": "FALSE",
        "serial0.present": "FALSE", "floppy0.present": "FALSE", "sharedFolder.maxNum": "0",
        "isolation.tools.hgfs.disable": "TRUE", "isolation.tools.copy.disable": "TRUE",
        "isolation.tools.paste.disable": "TRUE", "isolation.tools.dnd.disable": "TRUE",
        "RemoteDisplay.vnc.enabled": "TRUE", "RemoteDisplay.vnc.ip": "127.0.0.1", "RemoteDisplay.vnc.port": "5930",
        "RemoteDisplay.vnc.password": env("VNC_KALI_PASSWORD"), "uuid.action": "create",
    }
    lines += [f'{k} = "{v}"' for k, v in add.items()]
    vmx.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"hb_kali sur VLAN {vlan} ({VNETS[vlan]}) : {vmx}")


if __name__ == "__main__":
    main()
