# Phase 7, scénario serveur : 12 connexions SQL avec un mauvais mot de passe depuis la caisse vers hb_pos-srv:6543 (tunnel).
$o = @()
1..12 | ForEach-Object {
    try {
        $cn = New-Object System.Data.SqlClient.SqlConnection("Server=10.200.13.1,6543;Database=master;User ID=sa;Password=MauvaisMotDePasse$_;Encrypt=False;Connect Timeout=5;Pooling=False")
        $cn.Open(); $o += "$_ : connexion ACCEPTEE (anormal)"; $cn.Close()
    } catch { $o += "$_ : refusee ($($_.Exception.Number))" }
}
$o | Out-File -Encoding utf8 C:\Users\Public\sql.txt
