<#
.SYNOPSIS
    Extracts DB tables (as exact RPFM-compatible TSVs), .loc files (as RPFM TSVs),
    and raw files (.variantmeshdefinition, .lua, etc.) directly from Total War: Attila PFH4 .pack files
    using RPFM's installed schema_att.ron.
.EXAMPLE
    .\tools\extract_vanilla.ps1 -PackPath .\vanilla_ref\data.pack -DbTables @("factions_tables","main_units_tables")
    .\tools\extract_vanilla.ps1 -PackPath "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\local_en.pack" -LocFiles @("text\db\factions__.loc")
    .\tools\extract_vanilla.ps1 -PackPath .\vanilla_ref\data.pack -ListPattern "variantmeshdefinitions\\.*archer"
    .\tools\extract_vanilla.ps1 -PackPath .\vanilla_ref\data.pack -RawFiles @("variantmeshes\variantmeshdefinitions\eas_persian_archers.variantmeshdefinition") -RawOutDir .\vanilla_ref\variantmeshes
#>
param(
    [string]$PackPath = "",
    [string]$SchemaPath = "$env:APPDATA\FrodoWazEre\rpfm\config\schemas\schema_att.ron",
    [string[]]$DbTables = @(),
    [string]$DbOutDir = "",
    [string[]]$LocFiles = @(),
    [string]$LocOutDir = "",
    [string[]]$RawFiles = @(),
    [string]$RawOutDir = "",
    [string]$ListPattern = ""
)

$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
if ($PackPath -eq "") { $PackPath = Join-Path $modRoot "vanilla_ref\data.pack" }
$PackPath = (Resolve-Path $PackPath).Path
$SchemaPath = (Resolve-Path $SchemaPath).Path
if ($DbOutDir -eq "") { $DbOutDir = Join-Path $modRoot "vanilla_ref\db" } else { $DbOutDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($DbOutDir) }
if ($LocOutDir -eq "") { $LocOutDir = Join-Path $modRoot "vanilla_ref\text\db" } else { $LocOutDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($LocOutDir) }
if ($RawOutDir -eq "") { $RawOutDir = Join-Path $modRoot "vanilla_ref" } else { $RawOutDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($RawOutDir) }

$csharp = @'
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

public class PackEntry {
    public string Path;
    public long Offset;
    public uint Size;
}

public class FieldDef {
    public string Name;
    public string FieldType;
    public int? ColourGroup;
}

public class TableDef {
    public int Version;
    public List<FieldDef> Fields = new List<FieldDef>();
}

public static class AttilaPackTool {
    public static List<PackEntry> ReadIndex(string packPath) {
        var entries = new List<PackEntry>();
        using (var fs = File.OpenRead(packPath))
        using (var br = new BinaryReader(fs, Encoding.ASCII)) {
            string magic = new string(br.ReadChars(4));
            if (magic != "PFH4") throw new Exception("Unsupported pack magic: " + magic);
            uint flags = br.ReadUInt32();
            bool hasExtendedHeader = (flags & 0x40) != 0;
            bool indexHasTimestamp = (flags & 0x20) != 0;
            uint packIndexCount = br.ReadUInt32();
            uint packIndexSize = br.ReadUInt32();
            uint fileCount = br.ReadUInt32();
            uint fileIndexSize = br.ReadUInt32();
            uint timestamp = br.ReadUInt32();
            if (hasExtendedHeader) {
                fs.Seek(20, SeekOrigin.Current);
            }
            fs.Seek(packIndexSize, SeekOrigin.Current);
            long dataOffset = fs.Position + fileIndexSize;

            long curData = dataOffset;
            var pathBytes = new List<byte>(256);
            for (uint i = 0; i < fileCount; i++) {
                uint size = br.ReadUInt32();
                if (indexHasTimestamp) br.ReadUInt32();
                pathBytes.Clear();
                byte b;
                while ((b = br.ReadByte()) != 0) {
                    pathBytes.Add(b);
                }
                string p = Encoding.UTF8.GetString(pathBytes.ToArray());
                entries.Add(new PackEntry { Path = p, Offset = curData, Size = size });
                curData += size;
            }
        }
        return entries;
    }

    public static byte[] ReadEntryBytes(string packPath, PackEntry entry) {
        using (var fs = File.OpenRead(packPath)) {
            fs.Seek(entry.Offset, SeekOrigin.Begin);
            byte[] buf = new byte[entry.Size];
            int read = 0;
            while (read < buf.Length) {
                int r = fs.Read(buf, read, buf.Length - read);
                if (r == 0) break;
                read += r;
            }
            return buf;
        }
    }

    public static TableDef ParseSchemaTable(string schemaPath, string tableName, int targetVersion) {
        string text = File.ReadAllText(schemaPath, Encoding.UTF8);
        string marker = "\"" + tableName + "\": [";
        int start = text.IndexOf(marker, StringComparison.Ordinal);
        if (start < 0) throw new Exception("Table not found in schema: " + tableName);

        // Find matching closing bracket of the definitions list for this table
        int listStart = text.IndexOf('[', start);
        int depth = 0;
        int pos = listStart;
        bool inStr = false;
        while (pos < text.Length) {
            char c = text[pos];
            if (c == '"' && (pos == 0 || text[pos - 1] != '\\')) inStr = !inStr;
            else if (!inStr) {
                if (c == '[') depth++;
                else if (c == ']') {
                    depth--;
                    if (depth == 0) break;
                }
            }
            pos++;
        }
        string tableBlock = text.Substring(listStart, pos - listStart + 1);

        // Find version blocks: look for "version: <N>,"
        var verMatches = Regex.Matches(tableBlock, @"version:\s*(-?\d+),");
        var defs = new List<TableDef>();
        for (int i = 0; i < verMatches.Count; i++) {
            int ver = int.Parse(verMatches[i].Groups[1].Value);
            int vStart = verMatches[i].Index;
            int vEnd = (i + 1 < verMatches.Count) ? verMatches[i + 1].Index : tableBlock.Length;
            string vBlock = tableBlock.Substring(vStart, vEnd - vStart);

            // Isolate fields: [ ... ],
            int fIdx = vBlock.IndexOf("fields: [", StringComparison.Ordinal);
            if (fIdx < 0) continue;
            int fListStart = vBlock.IndexOf('[', fIdx);
            int fd = 0;
            int fp = fListStart;
            bool finStr = false;
            while (fp < vBlock.Length) {
                char c = vBlock[fp];
                if (c == '"' && (fp == 0 || vBlock[fp - 1] != '\\')) finStr = !finStr;
                else if (!finStr) {
                    if (c == '[') fd++;
                    else if (c == ']') {
                        fd--;
                        if (fd == 0) break;
                    }
                }
                fp++;
            }
            string fieldsBlock = vBlock.Substring(fListStart, fp - fListStart + 1);

            var td = new TableDef { Version = ver };
            var fieldMatches = Regex.Matches(fieldsBlock,
                @"name:\s*""([^""]+)"",\s*field_type:\s*(\w+),.*?is_part_of_colour:\s*(None|Some\((\d+)\))",
                RegexOptions.Singleline);
            foreach (Match fm in fieldMatches) {
                int? cg = null;
                if (fm.Groups[4].Success) cg = int.Parse(fm.Groups[4].Value);
                td.Fields.Add(new FieldDef {
                    Name = fm.Groups[1].Value,
                    FieldType = fm.Groups[2].Value,
                    ColourGroup = cg
                });
            }
            defs.Add(td);
        }

        var exact = defs.FirstOrDefault(d => d.Version == targetVersion);
        if (exact != null) return exact;
        throw new Exception("Version " + targetVersion + " not found in schema for " + tableName +
            " (available: " + string.Join(",", defs.Select(d => d.Version.ToString())) + ")");
    }

    private static string EscapeTsv(string s) {
        if (s == null) return "";
        return s.Replace("\t", "\\t").Replace("\r\n", "\\n").Replace("\n", "\\n");
    }

    public static void DecodeDbToTsv(byte[] data, string tableName, string internalPath, string schemaPath, string outTsvPath) {
        using (var ms = new MemoryStream(data))
        using (var br = new BinaryReader(ms)) {
            // Optional GUID marker: FD FE FC FF
            if (ms.Length - ms.Position >= 4) {
                uint m = br.ReadUInt32();
                if (m == 0xFFFCFEFD) {
                    ushort guidLen = br.ReadUInt16();
                    br.ReadBytes(guidLen * 2);
                } else {
                    ms.Seek(-4, SeekOrigin.Current);
                }
            }
            // Optional Version marker: FC FD FE FF
            int version = 0;
            if (ms.Length - ms.Position >= 4) {
                uint m = br.ReadUInt32();
                if (m == 0xFFFEFDFC) {
                    version = br.ReadInt32();
                } else {
                    ms.Seek(-4, SeekOrigin.Current);
                }
            }
            byte markerByte = br.ReadByte(); // usually 1
            uint rowCount = br.ReadUInt32();

            var def = ParseSchemaTable(schemaPath, tableName, version);

            // Identify colour groups (RPFM combines is_part_of_colour R/G/B into <prefix>_hex at end of row)
            var colourGroups = new SortedDictionary<int, List<int>>();
            var normalIndices = new List<int>();
            for (int i = 0; i < def.Fields.Count; i++) {
                if (def.Fields[i].ColourGroup.HasValue) {
                    int cg = def.Fields[i].ColourGroup.Value;
                    if (!colourGroups.ContainsKey(cg)) colourGroups[cg] = new List<int>();
                    colourGroups[cg].Add(i);
                } else {
                    normalIndices.Add(i);
                }
            }

            var outHeaders = new List<string>();
            foreach (int idx in normalIndices) outHeaders.Add(def.Fields[idx].Name);
            foreach (var kv in colourGroups) {
                string sampleName = def.Fields[kv.Value[0]].Name;
                string prefix = Regex.Replace(sampleName, @"_(r|g|b|red|green|blue)$", "", RegexOptions.IgnoreCase);
                outHeaders.Add(prefix + "_hex");
            }

            Directory.CreateDirectory(Path.GetDirectoryName(outTsvPath));
            using (var sw = new StreamWriter(outTsvPath, false, new UTF8Encoding(false))) {
                sw.WriteLine(string.Join("\t", outHeaders));
                string normPath = internalPath.Replace('\\', '/');
                sw.Write("#" + tableName + ";" + version + ";" + normPath);
                for (int c = 1; c < outHeaders.Count; c++) sw.Write("\t");
                sw.WriteLine();

                string[] rawVals = new string[def.Fields.Count];
                for (uint r = 0; r < rowCount; r++) {
                    for (int f = 0; f < def.Fields.Count; f++) {
                        string ft = def.Fields[f].FieldType;
                        switch (ft) {
                            case "Boolean":
                                rawVals[f] = br.ReadByte() != 0 ? "true" : "false";
                                break;
                            case "I32":
                                rawVals[f] = br.ReadInt32().ToString(CultureInfo.InvariantCulture);
                                break;
                            case "I64":
                                rawVals[f] = br.ReadInt64().ToString(CultureInfo.InvariantCulture);
                                break;
                            case "F32":
                                float fv = br.ReadSingle();
                                rawVals[f] = fv.ToString("0.####", CultureInfo.InvariantCulture);
                                break;
                            case "StringU8": {
                                ushort len = br.ReadUInt16();
                                rawVals[f] = Encoding.UTF8.GetString(br.ReadBytes(len));
                                break;
                            }
                            case "StringU16": {
                                ushort len = br.ReadUInt16();
                                rawVals[f] = Encoding.Unicode.GetString(br.ReadBytes(len * 2));
                                break;
                            }
                            case "OptionalStringU8": {
                                byte has = br.ReadByte();
                                if (has != 0) {
                                    ushort len = br.ReadUInt16();
                                    rawVals[f] = Encoding.UTF8.GetString(br.ReadBytes(len));
                                } else rawVals[f] = "";
                                break;
                            }
                            case "OptionalStringU16": {
                                byte has = br.ReadByte();
                                if (has != 0) {
                                    ushort len = br.ReadUInt16();
                                    rawVals[f] = Encoding.Unicode.GetString(br.ReadBytes(len * 2));
                                } else rawVals[f] = "";
                                break;
                            }
                            default:
                                throw new Exception("Unsupported field type: " + ft + " in " + tableName);
                        }
                    }

                    var rowOut = new List<string>(outHeaders.Count);
                    foreach (int idx in normalIndices) rowOut.Add(EscapeTsv(rawVals[idx]));
                    foreach (var kv in colourGroups) {
                        int rv = 0, gv = 0, bv = 0;
                        foreach (int idx in kv.Value) {
                            string fn = def.Fields[idx].Name.ToLowerInvariant();
                            int v = int.Parse(rawVals[idx]);
                            if (v < 0) v = 0; if (v > 255) v = 255;
                            if (fn.EndsWith("_r") || fn.EndsWith("_red")) rv = v;
                            else if (fn.EndsWith("_g") || fn.EndsWith("_green")) gv = v;
                            else if (fn.EndsWith("_b") || fn.EndsWith("_blue")) bv = v;
                        }
                        rowOut.Add(string.Format("{0:X2}{1:X2}{2:X2}", rv, gv, bv));
                    }
                    sw.WriteLine(string.Join("\t", rowOut));
                }
            }
        }
    }

    public static void DecodeLocToTsv(byte[] data, string internalPath, string outTsvPath) {
        using (var ms = new MemoryStream(data))
        using (var br = new BinaryReader(ms)) {
            ushort bom = br.ReadUInt16(); // 0xFEFF
            byte[] tag = br.ReadBytes(4); // "LOC\0"
            uint version = br.ReadUInt32();
            uint count = br.ReadUInt32();

            Directory.CreateDirectory(Path.GetDirectoryName(outTsvPath));
            using (var sw = new StreamWriter(outTsvPath, false, new UTF8Encoding(false))) {
                sw.WriteLine("key\ttext\ttooltip");
                string normPath = internalPath.Replace('\\', '/');
                sw.WriteLine("#Loc;" + version + ";" + normPath + "\t\t");
                for (uint i = 0; i < count; i++) {
                    ushort kLen = br.ReadUInt16();
                    string k = Encoding.Unicode.GetString(br.ReadBytes(kLen * 2));
                    ushort tLen = br.ReadUInt16();
                    string t = Encoding.Unicode.GetString(br.ReadBytes(tLen * 2));
                    bool tip = br.ReadByte() != 0;
                    sw.WriteLine(EscapeTsv(k) + "\t" + EscapeTsv(t) + "\t" + (tip ? "true" : "false"));
                }
            }
        }
    }
}
'@

if (-not ("AttilaPackTool" -as [type])) {
    Add-Type -TypeDefinition $csharp -Language CSharp
}

$entries = [AttilaPackTool]::ReadIndex($PackPath)

if ($ListPattern -ne "") {
    $entries | Where-Object { $_.Path -match $ListPattern } | ForEach-Object { Write-Output "$($_.Path) ($($_.Size) bytes)" }
}

foreach ($tbl in $DbTables) {
    $prefix = "db\$tbl\"
    $matches = $entries | Where-Object { $_.Path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase) }
    if (-not $matches) {
        Write-Warning "No DB entries found for $tbl in $PackPath"
        continue
    }
    foreach ($e in $matches) {
        $fileName = [IO.Path]::GetFileName($e.Path)
        $outPath = Join-Path $DbOutDir "$tbl\$fileName.tsv"
        $bytes = [AttilaPackTool]::ReadEntryBytes($PackPath, $e)
        [AttilaPackTool]::DecodeDbToTsv($bytes, $tbl, $e.Path, $SchemaPath, $outPath)
        Write-Host "[DB] $($e.Path) -> $outPath" -ForegroundColor Green
    }
}

foreach ($loc in $LocFiles) {
    $normLoc = $loc.Replace('/', '\')
    $match = $entries | Where-Object { $_.Path.Equals($normLoc, [StringComparison]::OrdinalIgnoreCase) } | Select-Object -First 1
    if (-not $match) {
        Write-Warning "Loc file not found: $loc in $PackPath"
        continue
    }
    $fileName = [IO.Path]::GetFileName($match.Path)
    $outPath = Join-Path $LocOutDir "$fileName.tsv"
    $bytes = [AttilaPackTool]::ReadEntryBytes($PackPath, $match)
    [AttilaPackTool]::DecodeLocToTsv($bytes, $match.Path, $outPath)
    Write-Host "[LOC] $($match.Path) -> $outPath" -ForegroundColor Green
}

foreach ($rf in $RawFiles) {
    $normRf = $rf.Replace('/', '\')
    $match = $entries | Where-Object { $_.Path.Equals($normRf, [StringComparison]::OrdinalIgnoreCase) } | Select-Object -First 1
    if (-not $match) {
        Write-Warning "Raw file not found: $rf in $PackPath"
        continue
    }
    $fileName = [IO.Path]::GetFileName($match.Path)
    $outPath = Join-Path $RawOutDir $fileName
    New-Item -ItemType Directory -Path (Split-Path -Parent $outPath) -Force | Out-Null
    $bytes = [AttilaPackTool]::ReadEntryBytes($PackPath, $match)
    [IO.File]::WriteAllBytes($outPath, $bytes)
    Write-Host "[RAW] $($match.Path) -> $outPath ($($bytes.Length) bytes)" -ForegroundColor Green
}
