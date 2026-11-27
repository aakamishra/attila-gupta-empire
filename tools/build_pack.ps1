<#
.SYNOPSIS
    Compiles all mod TSVs (db/, text/db/) and raw assets (variantmeshes/, script/, ui/, campaigns/)
    directly into a Total War: Attila PFH4 Mod .pack file using RPFM's schema_att.ron,
    round-trip verifies every compiled table, and installs to Attila's data folder.
.EXAMPLE
    .\tools\build_pack.ps1
#>
param(
    [string]$OutPack = "C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod.pack",
    [string]$InstallPath = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\gupta_mod.pack",
    [string]$SchemaPath = "$env:APPDATA\FrodoWazEre\rpfm\config\schemas\schema_att.ron",
    [ValidateSet("Full", "NoStartpos", "Phase3No3B", "CoreAndArt", "CoreOnly")]
    [string]$Profile = "Full",
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$SchemaPath = (Resolve-Path $SchemaPath).Path

$csharp = @'
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

public class PackWriteEntry {
    public string PackPath;
    public byte[] Data;
}

public class EncFieldDef {
    public string Name;
    public string FieldType;
    public int? ColourGroup;
}

public class EncTableDef {
    public int Version;
    public List<EncFieldDef> Fields = new List<EncFieldDef>();
}

public static class AttilaPackBuilder {
    private static string UnescapeTsv(string s) {
        if (string.IsNullOrEmpty(s)) return "";
        return s.Replace("\\n", "\n").Replace("\\t", "\t");
    }

    public static EncTableDef ParseSchemaTable(string schemaText, string tableName, int targetVersion) {
        string marker = "\"" + tableName + "\": [";
        int start = schemaText.IndexOf(marker, StringComparison.Ordinal);
        if (start < 0) throw new Exception("Table not found in schema: " + tableName);

        int listStart = schemaText.IndexOf('[', start);
        int depth = 0, pos = listStart;
        bool inStr = false;
        while (pos < schemaText.Length) {
            char c = schemaText[pos];
            if (c == '"' && (pos == 0 || schemaText[pos - 1] != '\\')) inStr = !inStr;
            else if (!inStr) {
                if (c == '[') depth++;
                else if (c == ']') { depth--; if (depth == 0) break; }
            }
            pos++;
        }
        string tableBlock = schemaText.Substring(listStart, pos - listStart + 1);
        var verMatches = Regex.Matches(tableBlock, @"version:\s*(-?\d+),");
        for (int i = 0; i < verMatches.Count; i++) {
            int ver = int.Parse(verMatches[i].Groups[1].Value);
            if (ver != targetVersion) continue;
            int vStart = verMatches[i].Index;
            int vEnd = (i + 1 < verMatches.Count) ? verMatches[i + 1].Index : tableBlock.Length;
            string vBlock = tableBlock.Substring(vStart, vEnd - vStart);
            int fIdx = vBlock.IndexOf("fields: [", StringComparison.Ordinal);
            if (fIdx < 0) continue;
            int fListStart = vBlock.IndexOf('[', fIdx);
            int fd = 0, fp = fListStart;
            bool finStr = false;
            while (fp < vBlock.Length) {
                char c = vBlock[fp];
                if (c == '"' && (fp == 0 || vBlock[fp - 1] != '\\')) finStr = !finStr;
                else if (!finStr) {
                    if (c == '[') fd++;
                    else if (c == ']') { fd--; if (fd == 0) break; }
                }
                fp++;
            }
            string fieldsBlock = vBlock.Substring(fListStart, fp - fListStart + 1);
            var td = new EncTableDef { Version = ver };
            var fieldMatches = Regex.Matches(fieldsBlock,
                @"name:\s*""([^""]+)"",\s*field_type:\s*(\w+),.*?is_part_of_colour:\s*(None|Some\((\d+)\))",
                RegexOptions.Singleline);
            foreach (Match fm in fieldMatches) {
                int? cg = null;
                if (fm.Groups[4].Success) cg = int.Parse(fm.Groups[4].Value);
                td.Fields.Add(new EncFieldDef {
                    Name = fm.Groups[1].Value,
                    FieldType = fm.Groups[2].Value,
                    ColourGroup = cg
                });
            }
            return td;
        }
        throw new Exception("Version " + targetVersion + " not found in schema for " + tableName);
    }

    public static PackWriteEntry EncodeDbTsv(string tsvPath, string schemaText) {
        string[] lines = File.ReadAllLines(tsvPath, Encoding.UTF8);
        if (lines.Length < 2) throw new Exception("TSV too short: " + tsvPath);

        string[] headers = lines[0].Split('\t');
        string metaCell = lines[1].Split('\t')[0];
        if (!metaCell.StartsWith("#")) throw new Exception("Missing RPFM metadata line in " + tsvPath);
        string[] metaParts = metaCell.Substring(1).Split(';');
        string tableName = metaParts[0];
        int version = int.Parse(metaParts[1], CultureInfo.InvariantCulture);
        string packPath = metaParts[2].Replace('/', '\\');

        var def = ParseSchemaTable(schemaText, tableName, version);

        // Build map of TSV column name -> index
        var headerMap = new Dictionary<string, int>(StringComparer.Ordinal);
        for (int i = 0; i < headers.Length; i++) headerMap[headers[i]] = i;

        // Build map for colour groups -> hex column name
        var colourGroupToHexCol = new Dictionary<int, int>();
        var seenGroups = new HashSet<int>();
        foreach (var f in def.Fields) {
            if (f.ColourGroup.HasValue && !seenGroups.Contains(f.ColourGroup.Value)) {
                seenGroups.Add(f.ColourGroup.Value);
                string prefix = Regex.Replace(f.Name, @"_(r|g|b|red|green|blue)$", "", RegexOptions.IgnoreCase);
                string hexColName = prefix + "_hex";
                if (!headerMap.ContainsKey(hexColName)) {
                    throw new Exception("Missing colour hex column '" + hexColName + "' in " + tsvPath);
                }
                colourGroupToHexCol[f.ColourGroup.Value] = headerMap[hexColName];
            }
        }

        var dataRows = new List<string[]>();
        for (int i = 2; i < lines.Length; i++) {
            if (string.IsNullOrWhiteSpace(lines[i])) continue;
            string[] cols = lines[i].Split('\t');
            if (cols.Length != headers.Length) {
                throw new Exception("Column count mismatch at line " + (i + 1) + " in " + tsvPath);
            }
            dataRows.Add(cols);
        }

        using (var ms = new MemoryStream())
        using (var bw = new BinaryWriter(ms)) {
            // 1. GUID marker + UTF-16LE GUID (matches RPFM v5)
            bw.Write((uint)0xFFFCFEFD);
            string guid = Guid.NewGuid().ToString("D");
            bw.Write((ushort)guid.Length);
            bw.Write(Encoding.Unicode.GetBytes(guid));

            // 2. Version marker (only written when version > 0, matching RPFM v5)
            if (version > 0) {
                bw.Write((uint)0xFFFEFDFC);
                bw.Write((int)version);
            }

            // 3. Unknown marker byte (0x01) + row count
            bw.Write((byte)1);
            bw.Write((uint)dataRows.Count);

            // 4. Rows in exact schema field order
            foreach (var row in dataRows) {
                foreach (var f in def.Fields) {
                    string rawVal;
                    if (f.ColourGroup.HasValue) {
                        string hex = row[colourGroupToHexCol[f.ColourGroup.Value]].Trim();
                        if (hex.Length != 6) throw new Exception("Invalid hex colour '" + hex + "' in " + tsvPath);
                        string fn = f.Name.ToLowerInvariant();
                        int cv = 0;
                        if (fn.EndsWith("_r") || fn.EndsWith("_red")) cv = Convert.ToInt32(hex.Substring(0, 2), 16);
                        else if (fn.EndsWith("_g") || fn.EndsWith("_green")) cv = Convert.ToInt32(hex.Substring(2, 2), 16);
                        else if (fn.EndsWith("_b") || fn.EndsWith("_blue")) cv = Convert.ToInt32(hex.Substring(4, 2), 16);
                        rawVal = cv.ToString(CultureInfo.InvariantCulture);
                    } else {
                        if (!headerMap.ContainsKey(f.Name)) {
                            throw new Exception("Missing column '" + f.Name + "' in " + tsvPath);
                        }
                        rawVal = UnescapeTsv(row[headerMap[f.Name]]);
                    }

                    switch (f.FieldType) {
                        case "Boolean":
                            bw.Write((byte)(rawVal.Equals("true", StringComparison.OrdinalIgnoreCase) || rawVal == "1" ? 1 : 0));
                            break;
                        case "I32":
                            bw.Write(int.Parse(rawVal, CultureInfo.InvariantCulture));
                            break;
                        case "I64":
                            bw.Write(long.Parse(rawVal, CultureInfo.InvariantCulture));
                            break;
                        case "F32":
                            bw.Write(float.Parse(rawVal, CultureInfo.InvariantCulture));
                            break;
                        case "StringU8": {
                            byte[] sb = Encoding.UTF8.GetBytes(rawVal);
                            bw.Write((ushort)sb.Length);
                            bw.Write(sb);
                            break;
                        }
                        case "StringU16": {
                            bw.Write((ushort)rawVal.Length);
                            bw.Write(Encoding.Unicode.GetBytes(rawVal));
                            break;
                        }
                        case "OptionalStringU8": {
                            if (string.IsNullOrEmpty(rawVal)) {
                                bw.Write((byte)0);
                            } else {
                                bw.Write((byte)1);
                                byte[] sb = Encoding.UTF8.GetBytes(rawVal);
                                bw.Write((ushort)sb.Length);
                                bw.Write(sb);
                            }
                            break;
                        }
                        case "OptionalStringU16": {
                            if (string.IsNullOrEmpty(rawVal)) {
                                bw.Write((byte)0);
                            } else {
                                bw.Write((byte)1);
                                bw.Write((ushort)rawVal.Length);
                                bw.Write(Encoding.Unicode.GetBytes(rawVal));
                            }
                            break;
                        }
                        default:
                            throw new Exception("Unsupported field type: " + f.FieldType);
                    }
                }
            }

            return new PackWriteEntry { PackPath = packPath, Data = ms.ToArray() };
        }
    }

    public static PackWriteEntry EncodeLocTsv(string tsvPath) {
        string[] lines = File.ReadAllLines(tsvPath, Encoding.UTF8);
        if (lines.Length < 2) throw new Exception("Loc TSV too short: " + tsvPath);
        string metaCell = lines[1].Split('\t')[0];
        string[] metaParts = metaCell.Substring(1).Split(';');
        uint version = uint.Parse(metaParts[1], CultureInfo.InvariantCulture);
        string packPath = metaParts[2].Replace('/', '\\');

        var rows = new List<string[]>();
        for (int i = 2; i < lines.Length; i++) {
            if (string.IsNullOrWhiteSpace(lines[i])) continue;
            rows.Add(lines[i].Split('\t'));
        }

        using (var ms = new MemoryStream())
        using (var bw = new BinaryWriter(ms)) {
            bw.Write((ushort)0xFEFF);
            bw.Write(new byte[] { (byte)'L', (byte)'O', (byte)'C', 0 });
            bw.Write(version);
            bw.Write((uint)rows.Count);
            foreach (var r in rows) {
                string k = UnescapeTsv(r[0]);
                string t = UnescapeTsv(r[1]);
                bool tip = r.Length > 2 && (r[2].Equals("true", StringComparison.OrdinalIgnoreCase) || r[2] == "1");
                bw.Write((ushort)k.Length);
                bw.Write(Encoding.Unicode.GetBytes(k));
                bw.Write((ushort)t.Length);
                bw.Write(Encoding.Unicode.GetBytes(t));
                bw.Write((byte)(tip ? 1 : 0));
            }
            return new PackWriteEntry { PackPath = packPath, Data = ms.ToArray() };
        }
    }

    public static void WritePfh4ModPack(string outPackPath, List<PackWriteEntry> entries) {
        // Sort entries case-insensitively by pack path
        entries.Sort((a, b) => string.Compare(a.PackPath, b.PackPath, StringComparison.OrdinalIgnoreCase));

        // Precompute file index bytes
        byte[] indexBytes;
        using (var ims = new MemoryStream())
        using (var ibw = new BinaryWriter(ims)) {
            foreach (var e in entries) {
                ibw.Write((uint)e.Data.Length);
                ibw.Write(Encoding.UTF8.GetBytes(e.PackPath));
                ibw.Write((byte)0);
            }
            indexBytes = ims.ToArray();
        }

        uint unixTs = (uint)(DateTimeOffset.UtcNow.ToUnixTimeSeconds());
        Directory.CreateDirectory(Path.GetDirectoryName(outPackPath));
        using (var fs = File.Create(outPackPath))
        using (var bw = new BinaryWriter(fs)) {
            bw.Write(Encoding.ASCII.GetBytes("PFH4"));
            bw.Write((uint)3); // 3 = PFHFileType::Mod
            bw.Write((uint)0); // pack_index_count
            bw.Write((uint)0); // pack_index_size
            bw.Write((uint)entries.Count);
            bw.Write((uint)indexBytes.Length);
            bw.Write(unixTs);
            bw.Write(indexBytes);
            foreach (var e in entries) {
                bw.Write(e.Data);
            }
        }
    }
}
'@

if (-not ("AttilaPackBuilder" -as [type])) {
    Add-Type -TypeDefinition $csharp -Language CSharp
}

Write-Host "Loading schema_att.ron (Profile: $Profile)..." -ForegroundColor Cyan
$schemaText = [IO.File]::ReadAllText($SchemaPath, [Text.Encoding]::UTF8)

$phase3bDbTables = @(
    "agent_string_faction_overrides_tables",
    "armed_citizenry_units_to_unit_groups_junctions_tables",
    "cdir_events_dilemma_choice_details_tables",
    "cdir_events_dilemma_option_junctions_tables",
    "cdir_events_dilemma_payloads_tables",
    "cdir_events_incident_option_junctions_tables",
    "cdir_events_incident_payloads_tables",
    "dilemmas_tables",
    "incidents_tables",
    "ministerial_positions_culture_details_tables",
    "provincial_initiative_records_tables",
    "provincial_initiatives_to_subculture_junctions_tables"
)
$phase3DbTables = @(
    "building_chains_tables",
    "building_chain_availabilities_tables",
    "building_chain_availability_sets_tables",
    "building_chain_availability_set_ids_tables",
    "building_chain_to_slots_tables",
    "building_culture_variants_tables",
    "building_effects_junction_tables",
    "building_levels_tables",
    "building_upgrades_junction_tables",
    "campaign_faction_religion_effects_tables",
    "campaign_religious_relations_tables",
    "diplomatic_relations_religion_tables",
    "effects_tables",
    "effect_bonus_value_religion_junction_tables",
    "effect_bundles_tables",
    "effect_bundles_to_effects_junctions_tables",
    "faction_political_parties_junctions_tables",
    "faction_rebellion_units_junctions_tables",
    "frontend_faction_leaders_tables",
    "political_parties_tables",
    "religions_tables",
    "subculture_religion_voiceover_junctions_tables"
)

$entries = New-Object 'System.Collections.Generic.List[PackWriteEntry]'

# 1. Compile all DB TSVs under db/
$dbDir = Join-Path $modRoot "db"
$dbFiles = Get-ChildItem -Path $dbDir -Filter "*.tsv" -Recurse -File | Where-Object {
    $tbl = $_.Directory.Name
    $fn  = $_.Name
    if ($Profile -eq "Phase3No3B") {
        if ($phase3bDbTables -contains $tbl) { return $false }
        if ($fn -like "gupta_phase3b_*") { return $false }
    } elseif ($Profile -in @("CoreAndArt", "CoreOnly")) {
        if ($phase3bDbTables -contains $tbl -or $phase3DbTables -contains $tbl) { return $false }
    }
    return $true
}
foreach ($f in $dbFiles) {
    $entry = [AttilaPackBuilder]::EncodeDbTsv($f.FullName, $schemaText)
    $entries.Add($entry)
    Write-Host "[DB ] $($entry.PackPath) ($($entry.Data.Length) bytes)" -ForegroundColor Green
}

# 1b. Pack any pre-compiled binary DB tables (e.g. tables with SequenceU32 like models_building_tables)
$dbBinFiles = Get-ChildItem -Path $dbDir -Filter "*.bin" -Recurse -File -ErrorAction SilentlyContinue
foreach ($bf in $dbBinFiles) {
    $rel = $bf.FullName.Substring($modRoot.Length + 1)
    $packRel = $rel.Substring(0, $rel.Length - 4) # strip .bin
    $entry = New-Object PackWriteEntry
    $entry.PackPath = $packRel
    $entry.Data = [IO.File]::ReadAllBytes($bf.FullName)
    $entries.Add($entry)
    Write-Host "[DBB] $($entry.PackPath) ($($entry.Data.Length) bytes)" -ForegroundColor DarkGreen
}

# 2. Compile all Loc TSVs under text/db/
$locDir = Join-Path $modRoot "text\db"
$locFiles = Get-ChildItem -Path $locDir -Filter "*.loc.tsv" -File -ErrorAction SilentlyContinue | Where-Object {
    if ($Profile -eq "Phase3No3B" -and $_.Name -eq "!gupta_phase3b_culture.loc.tsv") { return $false }
    if ($Profile -in @("CoreAndArt", "CoreOnly") -and $_.Name -in @("!gupta_phase3.loc.tsv", "!gupta_phase3b_culture.loc.tsv")) { return $false }
    return $true
}
foreach ($f in $locFiles) {
    $entry = [AttilaPackBuilder]::EncodeLocTsv($f.FullName)
    $entries.Add($entry)
    Write-Host "[LOC] $($entry.PackPath) ($($entry.Data.Length) bytes)" -ForegroundColor Cyan
}

# 3. Pack all raw asset folders (variantmeshes, rigidmodels, script, ui, campaigns, campaign_maps, terrain)
$rawFolders = switch ($Profile) {
    "Full"       { @("variantmeshes", "rigidmodels", "script", "ui", "campaigns", "campaign_maps", "terrain") }
    "NoStartpos" { @("variantmeshes", "rigidmodels", "script", "ui", "campaign_maps", "terrain") }
    "Phase3No3B" { @("variantmeshes", "rigidmodels", "script", "ui", "campaign_maps") }
    "CoreAndArt" { @("variantmeshes", "ui", "campaign_maps") }
    "CoreOnly"   { @("variantmeshes") }
}
foreach ($rf in $rawFolders) {
    $rfPath = Join-Path $modRoot $rf
    if (-not (Test-Path $rfPath)) { continue }
    $files = Get-ChildItem -Path $rfPath -Recurse -File
    foreach ($f in $files) {
        $rel = $f.FullName.Substring($modRoot.Length + 1)
        $bytes = [IO.File]::ReadAllBytes($f.FullName)
        $entry = New-Object PackWriteEntry
        $entry.PackPath = $rel
        $entry.Data = $bytes
        $entries.Add($entry)
        Write-Host "[RAW] $($entry.PackPath) ($($entry.Data.Length) bytes)" -ForegroundColor White
    }
}

# 4. Write PFH4 Mod Pack
[AttilaPackBuilder]::WritePfh4ModPack($OutPack, $entries)
$packInfo = Get-Item $OutPack
Write-Host "`nBuilt PFH4 Mod Pack: $($packInfo.FullName) ($($entries.Count) files, $($packInfo.Length) bytes)" -ForegroundColor Yellow

# 5. Round-trip verification: decode every DB & LOC back out and diff against source TSVs
Write-Host "`n=== Round-Trip Pack Verification ===" -ForegroundColor Cyan
$verifyDir = Join-Path $modRoot "work\_verify_pack"
Remove-Item $verifyDir -Recurse -Force -ErrorAction SilentlyContinue

$dbTableNames = $dbFiles | ForEach-Object { $_.Directory.Name } | Sort-Object -Unique
& (Join-Path $PSScriptRoot "extract_vanilla.ps1") -PackPath $OutPack -DbOutDir (Join-Path $verifyDir "db") -DbTables $dbTableNames | Out-Null

$locPackPaths = $entries | Where-Object { $_.PackPath -like "*.loc" } | ForEach-Object { $_.PackPath }
if ($locPackPaths.Count -gt 0) {
    & (Join-Path $PSScriptRoot "extract_vanilla.ps1") -PackPath $OutPack -LocOutDir (Join-Path $verifyDir "text\db") -LocFiles $locPackPaths | Out-Null
}

$mismatches = 0
foreach ($src in ($dbFiles + $locFiles)) {
    $rel = $src.FullName.Substring($modRoot.Length + 1)
    $dec = Join-Path $verifyDir $rel
    if (-not (Test-Path $dec)) {
        Write-Host "[FAIL] Missing round-trip decoded file: $rel" -ForegroundColor Red
        $mismatches++
        continue
    }
    $sLines = Get-Content $src.FullName -Encoding UTF8
    $dLines = Get-Content $dec -Encoding UTF8
    if ($sLines.Count -ne $dLines.Count) {
        Write-Host "[FAIL] Line count diff in $rel (src=$($sLines.Count) vs dec=$($dLines.Count))" -ForegroundColor Red
        $mismatches++
        continue
    }
    $ok = $true
    for ($i = 0; $i -lt $sLines.Count; $i++) {
        if ($sLines[$i] -ne $dLines[$i]) {
            Write-Host "[FAIL] Diff in $rel line $($i+1):`n  SRC: $($sLines[$i])`n  DEC: $($dLines[$i])" -ForegroundColor Red
            $ok = $false
            $mismatches++
            break
        }
    }
    if ($ok) { Write-Host "[OK]   $rel" -ForegroundColor Green }
}
Remove-Item $verifyDir -Recurse -Force -ErrorAction SilentlyContinue

if ($mismatches -gt 0) {
    throw "Round-trip verification FAILED with $mismatches mismatch(es)!"
}
Write-Host "Round-trip verification PASSED (100% lossless match on all DB & LOC tables)!" -ForegroundColor Green

# 6. Install to Attila data folder
if (-not $SkipInstall) {
    Copy-Item -Path $OutPack -Destination $InstallPath -Force
    $inst = Get-Item $InstallPath
    Write-Host "`n[INSTALLED] $($inst.FullName) ($($inst.Length) bytes, $($inst.LastWriteTime))" -ForegroundColor Yellow
}
