# hb_pos-srv : RDP ouvert seulement depuis le VLAN 99 (à travers le tunnel), puis contrôles. Résultat : C:\hb_lab\verif.txt
$ErrorActionPreference = 'Continue'
Set-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server' -Name fDenyTSConnections -Value 0
Set-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp' -Name UserAuthentication -Value 1
Get-NetFirewallRule -DisplayGroup 'Bureau à distance' -ErrorAction SilentlyContinue | Disable-NetFirewallRule
Get-NetFirewallRule -DisplayName 'hb RDP 3389 depuis VLAN 99' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName 'hb RDP 3389 depuis VLAN 99' -Direction Inbound -Protocol TCP -LocalPort 3389 `
    -RemoteAddress 10.13.99.0/24 -Action Allow -Profile Any | Out-Null
$o = @()
$o += "nom=$env:COMPUTERNAME fuseau=$((Get-TimeZone).Id)"
$o += (Get-NetIPAddress -AddressFamily IPv4 | Where-Object IPAddress -ne '127.0.0.1' | ForEach-Object { "ip=$($_.IPAddress)/$($_.PrefixLength) $($_.InterfaceAlias)" })
$o += "ecoute : " + ((Get-NetTCPConnection -State Listen | Where-Object LocalPort -in 6543,3389,1433 | ForEach-Object { "$($_.LocalAddress):$($_.LocalPort)" } | Sort-Object -Unique) -join ' ')
$o += (Get-NetFirewallRule -DisplayName 'hb *' | ForEach-Object { $a = $_ | Get-NetFirewallAddressFilter; $p = $_ | Get-NetFirewallPortFilter; "pare-feu : $($_.DisplayName) port $($p.LocalPort) depuis $($a.RemoteAddress) actif=$($_.Enabled)" })
$o += "regles RDP par defaut actives : " + @(Get-NetFirewallRule -DisplayGroup 'Bureau à distance' -ErrorAction SilentlyContinue | Where-Object Enabled -eq 'True').Count
$o += "internet 443 : " + (Test-NetConnection 1.1.1.1 -Port 443 -WarningAction SilentlyContinue).TcpTestSucceeded
$o | Out-File -Encoding utf8 C:\hb_lab\verif.txt
