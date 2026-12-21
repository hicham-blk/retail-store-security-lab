# hb_pos-srv : exécute C:\Windows\Temp\hb_pos.sql (déjà rempli par le script hôte) en sa, lot par lot (GO),
# avec System.Data.SqlClient (fourni par .NET, pas besoin de sqlcmd). Le mot de passe sa est lu dans hb_sql.ini.
$ErrorActionPreference = 'Stop'
$sa = ((Get-Content C:\Windows\Temp\hb_sql.ini) -match '^SAPWD=' -replace '^SAPWD="?(.*?)"?$', '$1')
$cn = New-Object System.Data.SqlClient.SqlConnection("Server=127.0.0.1,6543;Database=master;User ID=sa;Password=$sa;Encrypt=False")
$cn.Open()
$sql = Get-Content -Raw -Encoding utf8 C:\Windows\Temp\hb_pos.sql
$n = 0
foreach ($lot in ($sql -split '(?m)^\s*GO\s*$')) {
    if ($lot.Trim()) { $c = $cn.CreateCommand(); $c.CommandText = $lot; [void]$c.ExecuteNonQuery(); $n++ }
}
$c = $cn.CreateCommand()
$c.CommandText = "SELECT (SELECT COUNT(*) FROM hb_pos.dbo.articles), (SELECT COUNT(*) FROM hb_pos.dbo.caissiers), @@VERSION"
$r = $c.ExecuteReader(); [void]$r.Read()
"lots=$n articles=$($r[0]) caissiers=$($r[1])`n$($r[2])" | Out-File -Encoding utf8 C:\hb_lab\base-ok.txt
$cn.Close()
