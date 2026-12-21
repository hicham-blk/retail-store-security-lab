"""Phase 3 : crée hb_staff-pc et hb_dvr-sim depuis l'image cloud Ubuntu 24.04 + ISO cloud-init (NoCloud).

Usage : phase3-linux-vms.py <staff|dvr|wazuh> [...]
- importe l'OVA officielle (D:/hb_iso) avec ovftool dans D:/hb_vm/<nom>/
- adapte le .vmx : VLAN, MAC réservée sur pfSense, RAM, pas de son/USB/série, VNC 127.0.0.1
- agrandit le disque, construit seed.iso (user-data, meta-data, network-config) HORS Git
Le compte « hbadmin » reçoit la clé secrets/hb_lab_ed25519.pub et le mot de passe LINUX_ADMIN_PASSWORD
(hash bcrypt ; SSH par mot de passe désactivé, le mot de passe sert à vmrun et à la console).
"""
import io
import subprocess
import sys
from pathlib import Path

import bcrypt
import pycdlib

ROOT = Path(__file__).resolve().parent.parent
OVA = Path("D:/hb_iso/noble-server-cloudimg-amd64.ova")
VMWARE = Path(r"C:\Program Files (x86)\VMware\VMware Workstation")
OVFTOOL = VMWARE / "OVFTool" / "ovftool.exe"
VDISK = VMWARE / "vmware-vdiskmanager.exe"

VMS = {
    "staff": dict(name="hb_staff-pc", host="hb-staff-pc", vnet="VMnet11", mac="00:50:56:13:20:10",
                  mem=1024, cpus=1, disk="20GB", vnc=5911, vncvar="VNC_STAFF_PASSWORD"),
    "dvr": dict(name="hb_dvr-sim", host="hb-dvr-sim", vnet="VMnet13", mac="00:50:56:13:40:10",
                mem=512, cpus=1, disk="10GB", vnc=5914, vncvar="VNC_DVR_PASSWORD"),
    # Phase 7 : SIEM Wazuh all-in-one (8 Go exigés par Wazuh pour indexer + manager + dashboard)
    "wazuh": dict(name="hb_wazuh", host="hb-wazuh", vnet="VMnet14", mac="00:50:56:13:99:10",
                  mem=8192, cpus=4, disk="60GB", vnc=5999, vncvar="VNC_WAZUH_PASSWORD"),
}

DVR_PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>hb_dvr-sim</title></head>
<body style="font-family:sans-serif;background:#111;color:#ddd">
<h1>DVR simulé - magasin 13 (lab)</h1>
<p>Enregistreur vidéo fictif du lab hb_lab-securite. Aucune caméra réelle.</p>
<ul><li>CAM-01 Entrée</li><li>CAM-02 Caisses</li><li>CAM-03 Réserve</li></ul>
</body></html>
"""

DVR_UNIT = """[Unit]
Description=hb_dvr-sim : page web du DVR simulé (port 80)
After=network-online.target

[Service]
ExecStart=/usr/bin/python3 -m http.server 80 --bind 0.0.0.0 --directory /opt/hb_dvr/www
DynamicUser=yes
AmbientCapabilities=CAP_NET_BIND_SERVICE
Restart=always

[Install]
WantedBy=multi-user.target
"""


def env(name: str) -> str:
    for line in (ROOT / "secrets" / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    raise SystemExit(f"{name} absent de secrets/.env")


def indent(text: str, n: int) -> str:
    pad = " " * n
    return "".join(pad + line + "\n" for line in text.splitlines())


def user_data(vm: dict, kind: str) -> str:
    pub = (ROOT / "secrets" / "hb_lab_ed25519.pub").read_text(encoding="utf-8").strip()
    pw = bcrypt.hashpw(env("LINUX_ADMIN_PASSWORD").encode(), bcrypt.gensalt(rounds=10)).decode()
    ud = f"""#cloud-config
hostname: {vm['host']}
fqdn: {vm['host']}.hb-lab.internal
prefer_fqdn_over_hostname: false
timezone: Africa/Casablanca
keyboard:
  layout: fr
ssh_pwauth: false
disable_root: true
users:
  - name: hbadmin
    gecos: Admin du lab
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    lock_passwd: false
    passwd: "{pw}"
    ssh_authorized_keys:
      - {pub}
package_update: false
package_upgrade: false
"""
    if kind == "dvr":
        ud += f"""write_files:
  - path: /opt/hb_dvr/www/index.html
    permissions: "0644"
    content: |
{indent(DVR_PAGE, 6)}  - path: /etc/systemd/system/hb-dvr-web.service
    permissions: "0644"
    content: |
{indent(DVR_UNIT, 6)}runcmd:
  - [systemctl, daemon-reload]
  - [systemctl, enable, --now, hb-dvr-web.service]
"""
    ud += "final_message: \"hb_lab : cloud-init termine apres $UPTIME s\"\n"
    return ud


def seed_iso(vm: dict, kind: str, out: Path) -> None:
    files = {
        "user-data": user_data(vm, kind),
        "meta-data": f"instance-id: {vm['host']}-001\nlocal-hostname: {vm['host']}\n",
        "network-config": (
            "version: 2\nethernets:\n  lan0:\n    match:\n"
            f"      macaddress: \"{vm['mac'].lower()}\"\n    dhcp4: true\n"
        ),
    }
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, joliet=3, rock_ridge="1.09", vol_ident="cidata")
    for i, (name, text) in enumerate(files.items()):
        data = text.encode("utf-8")
        iso.add_fp(io.BytesIO(data), len(data), f"/F{i}.;1", rr_name=name, joliet_path=f"/{name}")
    iso.write(str(out))
    iso.close()


def edit_vmx(path: Path, vm: dict) -> None:
    drop = ("ethernet", "sound.", "usb", "ehci.", "serial", "floppy", "remotedisplay.", "sata0:1.", "ide1:0.",
            "displayname", "memsize", "numvcpus", "cpuid.corespersocket", "isolation.tools.", "sharedfolder.",
            "mks.enable3d", "tools.synctime", "uuid.action")
    lines = [l for l in path.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.split("=")[0].strip().lower().startswith(drop)]
    keys = {l.split("=")[0].strip().lower() for l in lines}
    add = {
        "displayName": vm["name"], "memsize": str(vm["mem"]), "numvcpus": str(vm["cpus"]),
        "ethernet0.present": "TRUE", "ethernet0.virtualDev": "vmxnet3", "ethernet0.connectionType": "custom",
        "ethernet0.vnet": vm["vnet"], "ethernet0.addressType": "static", "ethernet0.address": vm["mac"],
        "ethernet0.startConnected": "TRUE",
        "sata0.present": "TRUE", "sata0:1.present": "TRUE", "sata0:1.deviceType": "cdrom-image",
        "sata0:1.fileName": str(path.parent / "seed.iso"), "sata0:1.startConnected": "TRUE",
        "sound.present": "FALSE", "sound.autoDetect": "FALSE", "usb.present": "FALSE", "ehci.present": "FALSE",
        "usb_xhci.present": "FALSE", "floppy0.present": "FALSE", "serial0.present": "FALSE",
        "mks.enable3d": "FALSE", "sharedFolder.maxNum": "0",
        "isolation.tools.hgfs.disable": "TRUE", "isolation.tools.copy.disable": "TRUE",
        "isolation.tools.paste.disable": "TRUE", "isolation.tools.dnd.disable": "TRUE",
        "RemoteDisplay.vnc.enabled": "TRUE", "RemoteDisplay.vnc.ip": "127.0.0.1",
        "RemoteDisplay.vnc.port": str(vm["vnc"]), "RemoteDisplay.vnc.password": env(vm["vncvar"]),
        "tools.syncTime": "TRUE", "uuid.action": "create",
    }
    for k in ("pciBridge0", "pciBridge4", "pciBridge5", "pciBridge6", "pciBridge7"):
        if f"{k.lower()}.present" not in keys:
            add[f"{k}.present"] = "TRUE"
            if k != "pciBridge0":
                add[f"{k}.virtualDev"] = "pcieRootPort"
                add[f"{k}.functions"] = "8"
    lines += [f'{k} = "{v}"' for k, v in add.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(kind: str) -> None:
    vm = VMS[kind]
    d = Path("D:/hb_vm") / vm["name"]
    vmx = d / f"{vm['name']}.vmx"
    if not vmx.exists():
        subprocess.run([str(OVFTOOL), "--acceptAllEulas", "--allowExtraConfig", f"--name={vm['name']}",
                        str(OVA), "D:/hb_vm/"], check=True)
        disks = sorted(d.glob("*.vmdk"))
        subprocess.run([str(VDISK), "-x", vm["disk"], str(disks[0])], check=True)
    edit_vmx(vmx, vm)
    seed_iso(vm, kind, d / "seed.iso")
    print(f"pret : {vmx}")


if __name__ == "__main__":
    for k in sys.argv[1:]:
        build(k)
