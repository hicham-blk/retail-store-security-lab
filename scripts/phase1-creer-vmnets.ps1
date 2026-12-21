# Phase 1 : crée VMnet10 à VMnet14 en host-only, sans carte sur l'hôte, sans DHCP VMware.
# À lancer en administrateur. Sauvegarde la config avant (restauration : vnetlib64 -- import <fichier>).
$ErrorActionPreference = 'Continue'
$vnet = 'C:\Program Files (x86)\VMware\VMware Workstation\vnetlib64.exe'
$out  = Join-Path (Split-Path $PSScriptRoot -Parent) 'tests\phase1'   # racine du dépôt, quel que soit son nom
New-Item -ItemType Directory -Force $out | Out-Null
$log  = Join-Path $out 'creation-vmnets.log'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = "D:\hb_vm\vmnet-config-avant-$stamp.txt"   # hors Git
New-Item -ItemType Directory -Force 'D:\hb_vm' | Out-Null

function Invoke-Vnet([string[]]$a) {
    $r = & $vnet -- @a 2>&1
    "vnetlib64 -- $($a -join ' ')  => code $LASTEXITCODE $r" | Out-File -FilePath $log -Append -Encoding utf8
}

"=== $(Get-Date -Format s) creation vmnet10-14" | Out-File $log -Encoding utf8
Invoke-Vnet @('export', $backup)

$nets = [ordered]@{ vmnet10='10.13.10.0'; vmnet11='10.13.20.0'; vmnet12='10.13.30.0'; vmnet13='10.13.40.0'; vmnet14='10.13.99.0' }
foreach ($n in $nets.Keys) {
    Invoke-Vnet @('add', 'vnet', $n)
    Invoke-Vnet @('set', 'vnet', $n, 'mask', '255.255.255.0')
    Invoke-Vnet @('set', 'vnet', $n, 'addr', $nets[$n])
    # Pas de 'add adapter' (pas de carte hôte) ni de 'add dhcp' (pfSense fera le DHCP)
}
Invoke-Vnet @('export', "D:\hb_vm\vmnet-config-apres-$stamp.txt")
"=== fin" | Out-File -FilePath $log -Append -Encoding utf8
