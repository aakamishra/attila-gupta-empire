<#
.SYNOPSIS
    Inspects extracted vanilla TSV files in vanilla_ref/ for headers, RPFM metadata, and matching rows.
.EXAMPLE
    .\tools\inspect_vanilla.ps1 -Pattern "att_fact_makran"
    .\tools\inspect_vanilla.ps1 -Pattern "sas_.*archer|eas_.*archer" -Table "main_units"
    .\tools\inspect_vanilla.ps1 -ShowHeadersOnly
#>
param(
    [string]$Pattern = "",
    [string]$Table = "",
    [switch]$ShowHeadersOnly,
    [int]$MaxMatchesPerFile = 15
)

$modRoot = Split-Path -Parent $PSScriptRoot
$refRoot = Join-Path $modRoot "vanilla_ref"

$files = Get-ChildItem -Path $refRoot -Filter "*.tsv" -Recurse -File -ErrorAction SilentlyContinue
if ($Table -ne "") {
    $files = $files | Where-Object { $_.FullName -match $Table }
}

if (-not $files -or $files.Count -eq 0) {
    Write-Host "No .tsv files found in $refRoot." -ForegroundColor Yellow
    Write-Host "Export vanilla tables from RPFM into vanilla_ref\db\ or vanilla_ref\text\db\ first."
    exit 0
}

foreach ($file in $files) {
    $relPath = $file.FullName.Substring($refRoot.Length + 1)
    $lines = Get-Content -Path $file.FullName -Encoding UTF8

    if ($lines.Count -lt 2) { continue }

    $headers = $lines[0] -split "`t"
    $meta = $lines[1]

    if ($ShowHeadersOnly -or $Pattern -eq "") {
        Write-Host "=== $relPath ===" -ForegroundColor Cyan
        Write-Host "  Meta   : $meta"
        Write-Host "  Columns: $($headers.Count) -> $($headers -join ', ')"
        Write-Host "  Rows   : $([Math]::Max(0, $lines.Count - 2))"
        continue
    }

    $matchedRows = @()
    for ($i = 2; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match $Pattern) {
            $matchedRows += @{ LineNum = ($i + 1); Line = $lines[$i] }
            if ($matchedRows.Count -ge $MaxMatchesPerFile) { break }
        }
    }

    if ($matchedRows.Count -gt 0) {
        Write-Host "=== $relPath ($($matchedRows.Count) match(es)) ===" -ForegroundColor Cyan
        Write-Host "  Meta: $meta"
        foreach ($m in $matchedRows) {
            $vals = $m.Line -split "`t"
            Write-Host "  --- Line $($m.LineNum) ---" -ForegroundColor DarkGray
            for ($c = 0; $c -lt [Math]::Min($headers.Count, $vals.Count); $c++) {
                if ($vals[$c] -ne "" -and $vals[$c] -ne "false") {
                    Write-Host ("    {0,-42} = {1}" -f $headers[$c], $vals[$c])
                }
            }
        }
    }
}
