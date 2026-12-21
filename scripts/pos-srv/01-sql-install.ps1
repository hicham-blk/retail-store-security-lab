# hb_pos-srv : installe SQL Server 2022 Express (source officielle Microsoft), instance par défaut, TCP 6543.
# Exécuté DANS la VM par scripts/phase3-pos-sql.py. Le mot de passe sa est lu dans C:\Windows\Temp\hb_sql.ini
# (déposé puis supprimé par le script hôte), jamais en argument ni dans Git.
$ErrorActionPreference = 'Stop'
trap { "$(Get-Date -Format s) ERREUR : $_ (ligne $($_.InvocationInfo.ScriptLineNumber))" | Out-File -Append -Encoding utf8 'C:\hb_lab\sql-install.log'; exit 1 }
$log = 'C:\hb_lab\sql-install.log'
function Write-Log($m) { "$(Get-Date -Format s) $m" | Out-File -Append -Encoding utf8 $log }
New-Item -ItemType Directory -Force C:\hb_lab\sql | Out-Null
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

if (-not (Get-Service MSSQLSERVER -ErrorAction SilentlyContinue)) {
$ssei = 'C:\hb_lab\sql\SQL2022-SSEI-Expr.exe'
if (-not (Test-Path $ssei)) {
    Write-Log 'telechargement SSEI Express (go.microsoft.com linkid=2216019)'
    Invoke-WebRequest -UseBasicParsing 'https://go.microsoft.com/fwlink/p/?linkid=2216019' -OutFile $ssei
}
$sig = Get-AuthenticodeSignature $ssei
Write-Log "signature SSEI : $($sig.Status) $($sig.SignerCertificate.Subject)"
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation') { throw 'signature SSEI invalide' }

$media = 'C:\hb_lab\sql\media'
if (-not (Get-ChildItem $media -Filter 'SQLEXPR*.exe' -ErrorAction SilentlyContinue)) {
    Write-Log 'telechargement du media Core'
    Start-Process $ssei -ArgumentList "/ACTION=Download /MEDIAPATH=$media /MEDIATYPE=Core /QUIET" -Wait
}
$pkg = (Get-ChildItem $media -Filter 'SQLEXPR*.exe' | Select-Object -First 1).FullName
$sig = Get-AuthenticodeSignature $pkg
Write-Log "media : $pkg signature $($sig.Status)"
if ($sig.Status -ne 'Valid') { throw 'signature media invalide' }
Start-Process $pkg -ArgumentList '/q /x:C:\hb_lab\sql\setup' -Wait

Write-Log 'installation'
$p = Start-Process 'C:\hb_lab\sql\setup\SETUP.EXE' -ArgumentList '/ConfigurationFile=C:\Windows\Temp\hb_sql.ini' -Wait -PassThru
Write-Log "setup exit $($p.ExitCode)"
if ($p.ExitCode -ne 0 -and $p.ExitCode -ne 3010) { throw "setup a echoue ($($p.ExitCode))" }
} else { Write-Log 'SQL Server deja installe : etape installation sautee' }

# Port TCP fixe 6543 (comme le serveur de caisse simulé), pas de port dynamique
$id = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Microsoft SQL Server\Instance Names\SQL').MSSQLSERVER
Write-Log "identifiant d'instance : $id"
$base = "HKLM:\SOFTWARE\Microsoft\Microsoft SQL Server\$id\MSSQLServer"
$k = "$base\SuperSocketNetLib\Tcp"
Set-ItemProperty "$k" -Name Enabled -Value 1
Set-ItemProperty "$k\IPAll" -Name TcpPort -Value '6543'
Set-ItemProperty "$k\IPAll" -Name TcpDynamicPorts -Value ''
# Journal des échecs ET des succès de connexion (AuditLevel 3) : utile pour Wazuh en Phase 7
Set-ItemProperty $base -Name AuditLevel -Value 3
Restart-Service MSSQLSERVER -Force
Write-Log 'port 6543 + audit des connexions, service redemarre'

# Pare-feu Windows : 6543 seulement depuis le tunnel WireGuard (10.200.13.0/24) ; Phase 4 pose le tunnel.
Get-NetFirewallRule -DisplayName 'hb SQL 6543 depuis WireGuard' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName 'hb SQL 6543 depuis WireGuard' -Direction Inbound -Protocol TCP -LocalPort 6543 `
    -RemoteAddress 10.200.13.0/24 -Action Allow -Profile Any | Out-Null
Write-Log 'regle pare-feu ok'
'OK' | Out-File -Encoding ascii C:\hb_lab\sql-install.ok
