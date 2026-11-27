<#
.SYNOPSIS
    Automated 20-second Total War: Attila Main Menu boot smoke test for gupta_mod.pack.
    Exits 0 (PASS) if Attila loads past DB initialization (>450 MB) cleanly; exits 1 (FAIL) if it hangs or crashes.
#>
$ErrorActionPreference = "Stop"
$attilaDir  = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila"
$userScript = "$env:APPDATA\The Creative Assembly\Attila\scripts\user.script.txt"
$hadScript  = Test-Path $userScript
if ($hadScript) { Copy-Item $userScript "$userScript.bak_bootverify" -Force }
try {
    Set-Content -Path $userScript -Value 'mod "gupta_mod.pack";' -Encoding ASCII
    $p = Start-Process -FilePath "$attilaDir\Attila.exe" -WorkingDirectory $attilaDir -PassThru
    $passed = $false; $maxWs = 0
    for ($i = 1; $i -le 22; $i++) {
        Start-Sleep -Seconds 1
        $p.Refresh()
        if ($p.HasExited) {
            Write-Host "[FAIL] Attila.exe exited at t=${i}s (code=$($p.ExitCode))" -ForegroundColor Red
            break
        }
        $ws = [math]::Round($p.WorkingSet64 / 1MB, 1)
        if ($ws -gt $maxWs) { $maxWs = $ws }
        if ($ws -gt 450) {
            Write-Host "[PASS] Attila.exe booted past DB load to Main Menu (${ws} MB at t=${i}s)!" -ForegroundColor Green
            $passed = $true
            break
        }
    }
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    if (-not $passed) {
        Write-Host "[FAIL] Attila.exe hung before Main Menu (maxWs=${maxWs} MB)" -ForegroundColor Red
        exit 1
    }
} finally {
    if ($hadScript) { Move-Item "$userScript.bak_bootverify" $userScript -Force }
    else { Remove-Item $userScript -Force -ErrorAction SilentlyContinue }
}
