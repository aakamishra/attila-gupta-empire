<#
.SYNOPSIS
    Validates RPFM-compatible TSV files in db/ and text/db/.
.DESCRIPTION
    Checks every .tsv file under the target folder(s) for:
      - Non-empty file with header + RPFM metadata line (#...)
      - Consistent column count on every data row
      - No empty trailing whitespace-only lines that break RPFM imports
.EXAMPLE
    .\tools\validate_tsv.ps1
    .\tools\validate_tsv.ps1 -Path .\db\main_units_tables
#>
param(
    [string]$Path = ""
)

$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot

$targets = @()
if ($Path -ne "") {
    $targets += (Resolve-Path $Path).Path
} else {
    $targets += (Join-Path $modRoot "db")
    $targets += (Join-Path $modRoot "text\db")
}

$files = foreach ($t in $targets) {
    if (Test-Path $t) {
        Get-ChildItem -Path $t -Filter "*.tsv" -Recurse -File
    }
}

if (-not $files -or $files.Count -eq 0) {
    Write-Host "No .tsv files found to validate." -ForegroundColor Yellow
    exit 0
}

$errorCount = 0
$passCount = 0

foreach ($file in $files) {
    $relPath = $file.FullName.Substring($modRoot.Length + 1)
    $lines = Get-Content -Path $file.FullName -Encoding UTF8

    if (-not $lines -or $lines.Count -lt 2) {
        Write-Host "[FAIL] $relPath : Needs at least 2 lines (header + RPFM metadata line)." -ForegroundColor Red
        $errorCount++
        continue
    }

    $headerCols = ($lines[0] -split "`t").Count
    $metaLine = $lines[1]
    $fileOk = $true

    if (-not $metaLine.StartsWith("#")) {
        Write-Host "[WARN] $relPath : Line 2 does not start with '#' (expected RPFM metadata like #table_name;version;path)." -ForegroundColor Yellow
    }

    for ($i = 2; $i -lt $lines.Count; $i++) {
        $lineNum = $i + 1
        $line = $lines[$i]
        if ([string]::IsNullOrWhiteSpace($line)) {
            Write-Host "[FAIL] $relPath (Line $lineNum): Blank line found inside TSV." -ForegroundColor Red
            $fileOk = $false
            continue
        }
        $cols = ($line -split "`t").Count
        if ($cols -ne $headerCols) {
            Write-Host "[FAIL] $relPath (Line $lineNum): Expected $headerCols columns, found $cols." -ForegroundColor Red
            $fileOk = $false
        }
    }

    $rowCount = [Math]::Max(0, $lines.Count - 2)
    if ($fileOk) {
        Write-Host "[PASS] $relPath ($headerCols cols, $rowCount data rows)" -ForegroundColor Green
        $passCount++
    } else {
        $errorCount++
    }
}

Write-Host ""
Write-Host "Validation complete: $passCount passed, $errorCount failed."
if ($errorCount -gt 0) { exit 1 }
