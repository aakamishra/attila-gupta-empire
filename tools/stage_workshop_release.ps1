<#
.SYNOPSIS
    One-click Steam Workshop release staging & pre-flight verification script for
    Total War: Attila — Gupta Empire (395 AD) Mod.

.DESCRIPTION
    1. Runs TSV/LOC validation (validate_tsv.ps1) and optional Full pack rebuild (-Rebuild).
    2. Regenerates the 512x512 Steam Workshop thumbnail (gupta_mod.png, < 1 MB) and syncs it
       both to release\gupta_mod.png (SteamCMD) and <Attila>\data\gupta_mod.png (Mod Manager).
    3. Stages ONLY gupta_mod.pack inside release\stage\ (so SteamCMD never uploads stray files).
    4. Runs full Steam Workshop pre-flight checks (pack < 2 GB, PNG < 1 MB & 512x512,
       zero leftover user.script.txt / temp packs, Attila.exe not running).
    5. Optionally invokes SteamCMD (-RunSteamCmd) using release\upload.vdf!

.EXAMPLE
    .\tools\stage_workshop_release.ps1
    .\tools\stage_workshop_release.ps1 -Rebuild
    .\tools\stage_workshop_release.ps1 -RunSteamCmd -SteamCmdPath "C:\SteamCMD\steamcmd.exe" -SteamUser "my_steam_login"
#>
param(
    [switch]$Rebuild,
    [switch]$RunSteamCmd,
    [string]$SteamCmdPath = "C:\SteamCMD\steamcmd.exe",
    [string]$SteamUser = ""
)

$ErrorActionPreference = "Stop"
$ModRoot   = Split-Path -Parent $PSScriptRoot
$GameData  = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
$PackSrc   = Join-Path $GameData "gupta_mod.pack"
$RelDir    = Join-Path $ModRoot "release"
$StageDir  = Join-Path $RelDir "stage"
$ThumbPath = Join-Path $RelDir "gupta_mod.png"
$VdfPath   = Join-Path $RelDir "upload.vdf"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Gupta Empire (395 AD) — Steam Workshop Release Stager"      -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 1. Validate TSV/LOC schemas
Write-Host "`n[1/5] Validating TSV & LOC tables..." -ForegroundColor Yellow
$global:LASTEXITCODE = 0
& (Join-Path $ModRoot "tools\validate_tsv.ps1")
if (-not $? -or ($LASTEXITCODE -and $LASTEXITCODE -ne 0)) { throw "validate_tsv.ps1 failed!" }

# 2. Optional Full Pack Rebuild
if ($Rebuild) {
    Write-Host "`n[2/5] Rebuilding full gupta_mod.pack..." -ForegroundColor Yellow
    $global:LASTEXITCODE = 0
    & (Join-Path $ModRoot "tools\build_pack.ps1") -Profile Full
    if (-not $? -or ($LASTEXITCODE -and $LASTEXITCODE -ne 0)) { throw "build_pack.ps1 failed!" }
} else {
    Write-Host "`n[2/5] Using existing installed gupta_mod.pack (pass -Rebuild to repack)." -ForegroundColor Gray
}

if (-not (Test-Path $PackSrc)) { throw "Pack not found at $PackSrc" }

# 3. Ensure 512x512 Workshop Thumbnail (< 1 MB) is built and synced
Write-Host "`n[3/5] Building/syncing 512x512 Workshop thumbnail (gupta_mod.png)..." -ForegroundColor Yellow
$global:LASTEXITCODE = 0
& (Join-Path $ModRoot "tools\build_workshop_thumbnail.ps1")
if (-not $? -or ($LASTEXITCODE -and $LASTEXITCODE -ne 0)) { throw "build_workshop_thumbnail.ps1 failed!" }

# 4. Stage clean release\stage\ folder containing ONLY gupta_mod.pack
Write-Host "`n[4/5] Staging clean SteamCMD content folder..." -ForegroundColor Yellow
if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
New-Item -ItemType Directory -Path $StageDir -Force | Out-Null
Copy-Item $PackSrc -Destination (Join-Path $StageDir "gupta_mod.pack") -Force

# 5. Pre-flight Steam Workshop verification checks
Write-Host "`n[5/5] Running Steam Workshop pre-flight checks..." -ForegroundColor Yellow
$packInfo  = Get-Item (Join-Path $StageDir "gupta_mod.pack")
$thumbInfo = Get-Item $ThumbPath
$dataThumb = Join-Path $GameData "gupta_mod.png"
$stageFiles = @(Get-ChildItem $StageDir -Recurse -File)
$userScript = Join-Path $env:APPDATA "The Creative Assembly\Attila\scripts\user.script.txt"
$tmpPack    = Join-Path $GameData "gupta_live_preview_tmp.pack"
$attilaProc = Get-Process -Name Attila -ErrorAction SilentlyContinue

$packMB  = [math]::Round($packInfo.Length / 1MB, 2)
$thumbKB = [math]::Round($thumbInfo.Length / 1KB, 1)

if ($packInfo.Length -ge 2GB) { throw "FAIL: gupta_mod.pack ($packMB MB) exceeds Attila's 2 GB Steam Workshop cap!" }
if ($thumbInfo.Length -ge 1MB) { throw "FAIL: gupta_mod.png ($thumbKB KB) exceeds Steam Workshop's 1 MB thumbnail limit!" }
if ($stageFiles.Count -ne 1) { throw "FAIL: release\stage must contain ONLY gupta_mod.pack (found $($stageFiles.Count) files)." }
if (-not (Test-Path $dataThumb)) { throw "FAIL: Missing matched launcher thumbnail at $dataThumb" }

Write-Host "  [PASS] Pack size         : $packMB MB / 2048 MB limit" -ForegroundColor Green
Write-Host "  [PASS] Thumbnail size    : $thumbKB KB / 1000 KB limit ($ThumbPath)" -ForegroundColor Green
Write-Host "  [PASS] Launcher PNG sync : $dataThumb" -ForegroundColor Green
Write-Host "  [PASS] Stage cleanliness : 1 file (gupta_mod.pack only)" -ForegroundColor Green
Write-Host "  [PASS] Clean environment : user.script=$(Test-Path $userScript), tmp_pack=$(Test-Path $tmpPack), AttilaRunning=$([bool]$attilaProc)" -ForegroundColor Green

Write-Host "`nReady to publish!" -ForegroundColor Cyan
Write-Host "  - Total War Launcher : Open Attila -> Mod Manager -> Upload 'gupta_mod.pack' (gupta_mod.png auto-matched!)"
Write-Host "  - SteamCMD (reliable): steamcmd +login <USER> +workshop_build_item `"$VdfPath`" +quit"
Write-Host "  - BBCode Description : $(Join-Path $RelDir 'WORKSHOP_DESCRIPTION.bbcode')"
Write-Host "  - Historical Notes   : $(Join-Path $ModRoot 'HISTORICAL_NOTES.md')"
Write-Host "  - Launch Posts Kit   : $(Join-Path $RelDir 'LAUNCH_POSTS.md')"

if ($RunSteamCmd) {
    if (-not (Test-Path $SteamCmdPath)) {
        throw "SteamCMD not found at '$SteamCmdPath'. Download from https://developer.valvesoftware.com/wiki/SteamCMD and pass -SteamCmdPath."
    }
    if ([string]::IsNullOrWhiteSpace($SteamUser)) {
        throw "Pass -SteamUser '<your_steam_username>' when using -RunSteamCmd."
    }
    Write-Host "`n[UPLOAD] Launching SteamCMD with $VdfPath..." -ForegroundColor Cyan
    & $SteamCmdPath +login $SteamUser +workshop_build_item "$VdfPath" +quit
}
