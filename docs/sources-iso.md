# ISO et images : sources officielles

Stockage : `D:\hb_iso` (hors Git). Empreintes vérifiées dans `D:\hb_iso\telechargement.log`.

| VM | Image | Source officielle | Contrôle |
|---|---|---|---|
| `hb_pfsense-mag` | pfSense CE 2.7.2 (ISO, gz) | https://atxfiles.netgate.com/mirror/downloads/pfSense-CE-2.7.2-RELEASE-amd64.iso.gz | `.sha256` publié par Netgate |
| `hb_staff-pc`, `hb_dvr-sim`, `hb_wazuh` | Ubuntu Server 24.04 LTS image cloud (.ova) | https://cloud-images.ubuntu.com/noble/current/noble-server-cloudimg-amd64.ova | `SHA256SUMS` Canonical |
| `hb_kali` | Kali 2026.3 VMware (.7z) | https://www.kali.org/get-kali/#kali-virtual-machines (déjà sur le PC : `D:\vm\kali-linux-2026.3-vmware-amd64.7z`) | `SHA256SUMS` kali.download |
| `hb_pos-srv` | Windows Server 2022 évaluation 180 j, français | https://www.microsoft.com/fr-fr/evalcenter/download-windows-server-2022 | Microsoft ne publie pas d'empreinte pour l'éval → empreinte notée au téléchargement |
| `hb_caisse-01` | Windows 10 22H2 x64, français | https://www.microsoft.com/fr-fr/software-download/windows10ISO | à télécharger via navigateur (lien valable 24 h) ; licence fournie par Hicham |

Notes :
- pfSense : depuis la 2.7.x, Netgate pousse un installateur en ligne ; la 2.7.2 est la dernière **ISO hors ligne** CE sur leur miroir. Suffisant pour le lab.
- SQL Server 2022 Express/Developer et WireGuard pour Windows seront téléchargés **depuis la VM** en Phase 3/4 (sites Microsoft et wireguard.com).
- Aucune image ne vient d'un dépôt GitHub tiers : seulement des sources éditeur, avec empreinte.

## Empreintes SHA-256 vérifiées (2026-12-15)

| Fichier | SHA-256 | Résultat |
|---|---|---|
| `pfSense-CE-2.7.2-RELEASE-amd64.iso.gz` | `883fb7bc64fe548442ed007911341dd34e178449f8156ad65f7381a02b7cd9e4` | = Netgate |
| `noble-server-cloudimg-amd64.ova` | `8245a6c648307366cec85a0df8bbdf68bb47c086e2996bd4aa3ce6ca8b8e49a3` | = Canonical |
| `kali-linux-2026.3-vmware-amd64.7z` | `f7a008dfc78de660f8e98b8cbbf94c36688e5441bf53d6c32643f0573177a096` | = kali.download |
| `WS2022-eval-fr-fr.iso` (5 061 216 256 octets) | `a32de43bd5201f3665d323d3f384c6eec4091e8b7eb4e7f35ae18455274e3ee8` | pas d'empreinte publiée ; taille = Content-Length Microsoft |

## Ajouts Phase 3 (2026-12-15)

| Fichier | Source | Contrôle |
|---|---|---|
| `Win10_22H2_French_x64.iso` (6 156 857 344 octets) | lien officiel `software.download.prss.microsoft.com`, obtenu avec Fido (github.com/pbatard/Fido, lancé par Hicham) | SHA-256 `7b7f99e804b50f5e738ffdfc571803ccdcfe139599392496048fd32c5eaedff9` ; `setup.exe` et `sources/setup.exe` signés Microsoft (Authenticode valide) |
| `VMware-tools-windows-13.1.10-25901045.iso` | https://packages-prod.broadcom.com/tools/releases/latest/windows/ (Workstation 17.6 n'embarque plus les Tools) | `setup.exe` signé Broadcom Inc (Authenticode valide) ; le `.sha` publié est au format binaire VMware |
