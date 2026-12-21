# Agent Wazuh Windows (hb_pos-srv, hb_caisse-01) : MSI officiel 4.14.11 (signature Wazuh, Inc vérifiée sur l'hôte)
# déposé dans C:\Windows\Temp par vmrun.
param([string]$Nom)
$msi = 'C:\Windows\Temp\wazuh-agent-4.14.11-1.msi'
$p = Start-Process msiexec -ArgumentList "/i `"$msi`" /q WAZUH_MANAGER=10.13.99.10 WAZUH_AGENT_NAME=$Nom" -Wait -PassThru
Start-Sleep 5
Start-Service WazuhSvc
Start-Sleep 20
$conf = Get-Content 'C:\Program Files (x86)\ossec-agent\ossec.conf' -Raw
$st = (Get-Service WazuhSvc).Status
$log = Get-Content 'C:\Program Files (x86)\ossec-agent\ossec.log' -Tail 200 | Select-String 'Connected to the server|Valid key|ERROR' | Select-Object -Last 3
@("msiexec=$($p.ExitCode) service=$st", "canaux : $(([regex]::Matches($conf,'<location>([^<]+)</location>') | ForEach-Object { $_.Groups[1].Value }) -join ', ')") + ($log | ForEach-Object { $_.Line }) |
    Out-File -Encoding utf8 C:\Users\Public\agent.txt
Remove-Item $msi -Force
