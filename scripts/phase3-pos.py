"""Phase 3 : prépare la VM hb_pos-srv (Windows Server 2022 éval) : ISO de réponses + disque + .vmx.

- configs/windows/autounattend-pos.template.xml -> D:/hb_vm/hb_pos-srv/unattend.iso (mot de passe : HORS Git)
- disque 80 Go LSI SAS, 2 vCPU, 6 Go, e1000e sur le NAT avec MAC fixe 00:50:56:13:08:50 (IP fixe posée par l'unattend)
- pas de son / USB, VNC 127.0.0.1:5950
Usage : phase3-pos.py            (prépare)
        phase3-pos.py --vider    (remplace l'ISO de réponses par une ISO vide après installation)
"""
import io
import subprocess
import sys
from pathlib import Path

import pycdlib

ROOT = Path(__file__).resolve().parent.parent
D = Path("D:/hb_vm/hb_pos-srv")
VMX = D / "hb_pos-srv.vmx"
VDISK = Path(r"C:\Program Files (x86)\VMware\VMware Workstation\vmware-vdiskmanager.exe")


def env(name: str) -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit(f"{name} absent de secrets/.env")


def write_iso(path: Path, files: dict, label: str) -> None:
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, joliet=3, vol_ident=label)
    for i, (name, data) in enumerate(files.items()):
        iso.add_fp(io.BytesIO(data), len(data), f"/F{i}.;1", joliet_path=f"/{name}")
    iso.write(str(path))
    iso.close()


def main() -> None:
    D.mkdir(parents=True, exist_ok=True)
    if "--vider" in sys.argv:
        write_iso(D / "unattend.iso", {"LISEZMOI.txt": b"ISO videe apres installation (scripts/phase3-pos.py)\r\n"},
                  "HB_UNATTEND_VIDE")
        print("ISO de reponses videe")
        return
    tpl = (ROOT / "configs" / "windows" / "autounattend-pos.template.xml").read_text(encoding="utf-8")
    xml = tpl.replace("__ADMIN_PASSWORD__", env("WIN_SERVER_ADMIN_PASSWORD"))
    write_iso(D / "unattend.iso", {"autounattend.xml": xml.encode("utf-8")}, "HB_UNATTEND")
    disk = D / "hb_pos-srv.vmdk"
    if not disk.exists():
        subprocess.run([str(VDISK), "-c", "-s", "80GB", "-a", "lsilogic", "-t", "0", str(disk)], check=True)
    if not VMX.exists():
        bridges = "".join(
            f'pciBridge{n}.present = "TRUE"\npciBridge{n}.virtualDev = "pcieRootPort"\npciBridge{n}.functions = "8"\n'
            for n in (4, 5, 6, 7))
        VMX.write_text(f'''.encoding = "UTF-8"
config.version = "8"
virtualHW.version = "21"
displayName = "hb_pos-srv"
guestOS = "windows2019srvnext-64"
firmware = "bios"
numvcpus = "2"
cpuid.coresPerSocket = "2"
memsize = "6144"
pciBridge0.present = "TRUE"
{bridges}scsi0.present = "TRUE"
scsi0.virtualDev = "lsisas1068"
scsi0:0.present = "TRUE"
scsi0:0.fileName = "hb_pos-srv.vmdk"
sata0.present = "TRUE"
sata0:1.present = "TRUE"
sata0:1.deviceType = "cdrom-image"
sata0:1.fileName = "D:\\hb_iso\\WS2022-eval-fr-fr.iso"
sata0:1.startConnected = "TRUE"
sata0:2.present = "TRUE"
sata0:2.deviceType = "cdrom-image"
sata0:2.fileName = "{D / 'unattend.iso'}"
sata0:2.startConnected = "TRUE"
sata0:3.present = "TRUE"
sata0:3.deviceType = "cdrom-image"
sata0:3.fileName = "D:\\hb_iso\\VMware-tools-windows-13.1.10-25901045.iso"
sata0:3.startConnected = "TRUE"
bios.bootOrder = "hdd,cdrom"
ethernet0.present = "TRUE"
ethernet0.virtualDev = "e1000e"
ethernet0.connectionType = "nat"
ethernet0.addressType = "static"
ethernet0.address = "00:50:56:13:08:50"
ethernet0.startConnected = "TRUE"
sound.present = "FALSE"
sound.autoDetect = "FALSE"
usb.present = "FALSE"
ehci.present = "FALSE"
usb_xhci.present = "FALSE"
floppy0.present = "FALSE"
serial0.present = "FALSE"
mks.enable3d = "FALSE"
sharedFolder.maxNum = "0"
isolation.tools.hgfs.disable = "TRUE"
isolation.tools.copy.disable = "TRUE"
isolation.tools.paste.disable = "TRUE"
isolation.tools.dnd.disable = "TRUE"
RemoteDisplay.vnc.enabled = "TRUE"
RemoteDisplay.vnc.ip = "127.0.0.1"
RemoteDisplay.vnc.port = "5950"
RemoteDisplay.vnc.password = "{env('VNC_POS_PASSWORD')}"
tools.syncTime = "TRUE"
'''.replace("\\\\", "\\"), encoding="utf-8")
    print(f"pret : {VMX}")


if __name__ == "__main__":
    main()
