<#
.SYNOPSIS
    Copies gupta_mod.pack into Total War: Attila's data folder.
#>
$ErrorActionPreference = "Stop"
$src  = "C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod.pack"
$dest = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\gupta_mod.pack"

Copy-Item -Path $src -Destination $dest -Force
$item = Get-Item $dest
Write-Host "Installed $($item.FullName) ($($item.Length) bytes, $($item.LastWriteTime))" -ForegroundColor Green
