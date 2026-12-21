# Referme l'exposition SMB de la caisse ouverte pour la demo Phase 6.
Get-NetFirewallRule -DisplayName 'hb DEMO SMB caisses' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
Disable-NetFirewallRule -DisplayGroup 'Partage de fichiers et d''imprimantes' -ErrorAction SilentlyContinue
Remove-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System' -Name LocalAccountTokenFilterPolicy -ErrorAction SilentlyContinue
"regle demo supprimee : " + [bool](Get-NetFirewallRule -DisplayName 'hb DEMO SMB caisses' -ErrorAction SilentlyContinue)
