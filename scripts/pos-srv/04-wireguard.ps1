# hb_pos-srv : WireGuard pour Windows (MSI officiel download.wireguard.com, signature vérifiée), tunnel hb_wg0 en service.
# La config (clé privée) est déposée par scripts/phase4-wg-pos.py dans C:\hb_lab\wg\hb_wg0.conf (ACL : Administrateurs + SYSTEM).
$ErrorActionPreference = 'Stop'
$log = 'C:\hb_lab\wg-install.log'
trap { "$(Get-Date -Format s) ERREUR : $_ (ligne $($_.InvocationInfo.ScriptLineNumber))" | Out-File -Append -Encoding utf8 $log; exit 1 }
function Write-Log($m) { "$(Get-Date -Format s) $m" | Out-File -Append -Encoding utf8 $log }
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$wg = 'C:\Program Files\WireGuard\wireguard.exe'
if (-not (Test-Path $wg)) {
    $msi = 'C:\hb_lab\wg\wireguard-amd64-1.1.1.msi'
    Invoke-WebRequest -UseBasicParsing 'https://download.wireguard.com/windows-client/wireguard-amd64-1.1.1.msi' -OutFile $msi
    $sig = Get-AuthenticodeSignature $msi
    Write-Log "MSI signature : $($sig.Status) $($sig.SignerCertificate.Subject)"
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'WireGuard LLC') { throw 'signature MSI invalide' }
    $p = Start-Process msiexec -ArgumentList "/i `"$msi`" /qn DO_NOT_LAUNCH=1" -Wait -PassThru
    Write-Log "msiexec exit $($p.ExitCode)"
}
$conf = 'C:\hb_lab\wg\hb_wg0.conf'
icacls C:\hb_lab\wg /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' | Out-Null
if (Get-Service 'WireGuardTunnel$hb_wg0' -ErrorAction SilentlyContinue) { & $wg /uninstalltunnelservice hb_wg0; Start-Sleep 3 }
& $wg /installtunnelservice $conf
Start-Sleep 8
Write-Log "service : $((Get-Service 'WireGuardTunnel$hb_wg0').Status)"

# Pare-feu Windows : WireGuard UDP 51820 seulement depuis le WAN du pfSense ; 6543 et 3389 seulement SUR l'interface du tunnel
Get-NetFirewallRule -DisplayName 'hb *' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName 'hb WireGuard 51820 depuis pfSense' -Direction Inbound -Protocol UDP -LocalPort 51820 `
    -RemoteAddress 192.168.237.129 -Action Allow -Profile Any | Out-Null
New-NetFirewallRule -DisplayName 'hb SQL 6543 via tunnel' -Direction Inbound -Protocol TCP -LocalPort 6543 -InterfaceAlias hb_wg0 `
    -RemoteAddress 10.200.13.0/24,10.13.10.0/24,10.13.20.0/24 -Action Allow -Profile Any | Out-Null
New-NetFirewallRule -DisplayName 'hb RDP 3389 via tunnel depuis VLAN 99' -Direction Inbound -Protocol TCP -LocalPort 3389 -InterfaceAlias hb_wg0 `
    -RemoteAddress 10.13.99.0/24 -Action Allow -Profile Any | Out-Null
# Le tunnel n'est pas un réseau « public » : profil Privé pour l'interface
Get-NetConnectionProfile -InterfaceAlias hb_wg0 -ErrorAction SilentlyContinue | Set-NetConnectionProfile -NetworkCategory Private
$o = @()
$o += (Get-NetIPAddress -InterfaceAlias hb_wg0 -AddressFamily IPv4 | ForEach-Object { "hb_wg0 = $($_.IPAddress)/$($_.PrefixLength)" })
$o += (Get-NetFirewallRule -DisplayName 'hb *' | ForEach-Object { $a = $_ | Get-NetFirewallAddressFilter; $i = $_ | Get-NetFirewallInterfaceFilter; $p = $_ | Get-NetFirewallPortFilter; "pare-feu : $($_.DisplayName) $($p.Protocol)/$($p.LocalPort) depuis $($a.RemoteAddress -join ',') interface $($i.InterfaceAlias)" })
$o += "ecoute UDP 51820 : " + [bool](Get-NetUDPEndpoint -LocalPort 51820 -ErrorAction SilentlyContinue)
$o | Out-File -Encoding utf8 C:\hb_lab\wg-verif.txt
Write-Log 'OK'
