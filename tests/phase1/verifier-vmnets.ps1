# Phase 1 : vérifie vmnet10-14 (host-only, pas de carte hôte, pas de DHCP, pas de NAT, pas de bridge).
# Lecture seule. Usage : powershell -File tests\phase1\verifier-vmnets.ps1
$base = 'HKLM:\SOFTWARE\WOW6432Node\VMware, Inc.\VMnetLib\VMnetConfig'
$attendu = [ordered]@{ vmnet10='10.13.10.0'; vmnet11='10.13.20.0'; vmnet12='10.13.30.0'; vmnet13='10.13.40.0'; vmnet14='10.13.99.0' }
$hostNics = (Get-NetAdapter -IncludeHidden | Where-Object InterfaceDescription -like '*VMware*').InterfaceDescription
$bridges  = Get-ChildItem 'HKLM:\SOFTWARE\WOW6432Node\VMware, Inc.\VMnetLib\VMnetBridge' -Recurse -ErrorAction SilentlyContinue | Out-String
$ok = $true
foreach ($n in $attendu.Keys) {
    $k = Join-Path $base $n
    $existe = Test-Path $k
    $p = if ($existe) { Get-ItemProperty $k } else { $null }
    $adapter = (Get-ItemProperty "$k\Adapter" -ErrorAction SilentlyContinue).UseAdapter
    $dhcp    = (Get-ItemProperty "$k\DHCP"    -ErrorAction SilentlyContinue).UseDHCP
    $nat     = (Get-ItemProperty "$k\NAT"     -ErrorAction SilentlyContinue).UseNAT
    $nic     = $hostNics -match "for $($n.Replace('vmnet','VMnet'))$"
    $bridge  = $bridges -match "(?i)\b$n\b"
    $res = $existe -and $p.IPSubnetAddress -eq $attendu[$n] -and $p.IPSubnetMask -eq '255.255.255.0' -and `
           ($adapter -ne 1) -and ($dhcp -ne 1) -and ($nat -ne 1) -and (-not $nic) -and (-not $bridge)
    if (-not $res) { $ok = $false }
    "{0,-8} existe={1} sous-reseau={2}/{3} carteHote={4} dhcp={5} nat={6} bridge={7} => {8}" -f `
        $n, $existe, $p.IPSubnetAddress, $p.IPSubnetMask, [bool]$nic, ($dhcp -eq 1), ($nat -eq 1), [bool]$bridge, $(if ($res) {'OK'} else {'ECHEC'})
}
"Cartes VMware sur l'hote : " + ($hostNics -join ', ')
"RESULTAT GLOBAL : " + $(if ($ok) {'OK'} else {'ECHEC'})
