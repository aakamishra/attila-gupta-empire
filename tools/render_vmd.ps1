<#
.SYNOPSIS
    Offline 3D software renderer for Total War: Attila .variantmeshdefinition files!
    Loads .rigid_model_v2 meshes and .dds diffuse/mask textures directly from Attila's .pack files,
    applies faction colors + <TINT> + mask0/1/2 remapping, and renders a multi-angle turnaround PNG
    to work\previews\<unit>.png WITHOUT launching the game.
.EXAMPLE
    .\tools\render_vmd.ps1 -VmdPath .\variantmeshes\variantmeshdefinitions\gupta_dhanurdhara.variantmeshdefinition
    .\tools\render_vmd.ps1 -VmdPath .\variantmeshes\variantmeshdefinitions\gupta_dhanurdhara.variantmeshdefinition -Seed 2
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$VmdPath,
    [string]$OutPng = "",
    [string]$AttilaDataDir = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data",
    [string]$PrimaryHex   = "E69F00",
    [string]$SecondaryHex = "8B1A1A",
    [string]$TertiaryHex  = "F5E6C8",
    [int]$Seed = 1
)

$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$VmdPath = (Resolve-Path $VmdPath).Path
if ($OutPng -eq "") {
    $name = [IO.Path]::GetFileNameWithoutExtension($VmdPath)
    $OutPng = Join-Path $modRoot "work\previews\$name.png"
} else {
    $OutPng = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutPng)
}
New-Item -ItemType Directory -Path (Split-Path -Parent $OutPng) -Force | Out-Null

$csharp = @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using System.Xml;

public class PackRef {
    public string PackFile;
    public long Offset;
    public uint Size;
}

public class VfsIndex {
    public Dictionary<string, PackRef> Files = new Dictionary<string, PackRef>(StringComparer.OrdinalIgnoreCase);
    public string LocalModRoot;

    public void AddPack(string packPath) {
        if (!File.Exists(packPath)) return;
        using (var fs = File.OpenRead(packPath))
        using (var br = new BinaryReader(fs, Encoding.ASCII)) {
            string magic = new string(br.ReadChars(4));
            if (magic != "PFH4") return;
            uint flags = br.ReadUInt32();
            bool hasExt = (flags & 0x40) != 0;
            bool hasTs  = (flags & 0x20) != 0;
            br.ReadUInt32(); // pack_index_count
            uint packIdxSize = br.ReadUInt32();
            uint fileCount = br.ReadUInt32();
            uint fileIdxSize = br.ReadUInt32();
            br.ReadUInt32(); // timestamp
            if (hasExt) fs.Seek(20, SeekOrigin.Current);
            fs.Seek(packIdxSize, SeekOrigin.Current);
            long curData = fs.Position + fileIdxSize;
            var pBytes = new List<byte>(256);
            for (uint i = 0; i < fileCount; i++) {
                uint size = br.ReadUInt32();
                if (hasTs) br.ReadUInt32();
                pBytes.Clear();
                byte b;
                while ((b = br.ReadByte()) != 0) pBytes.Add(b);
                string p = Encoding.UTF8.GetString(pBytes.ToArray()).Replace('/', '\\');
                if (!Files.ContainsKey(p)) {
                    Files[p] = new PackRef { PackFile = packPath, Offset = curData, Size = size };
                }
                curData += size;
            }
        }
    }

    public byte[] ReadBytes(string vfsPath) {
        string norm = vfsPath.Replace('/', '\\').TrimStart('\\');
        if (!string.IsNullOrEmpty(LocalModRoot)) {
            string local = Path.Combine(LocalModRoot, norm);
            if (File.Exists(local)) return File.ReadAllBytes(local);
        }
        PackRef pr;
        if (!Files.TryGetValue(norm, out pr)) return null;
        using (var fs = File.OpenRead(pr.PackFile)) {
            fs.Seek(pr.Offset, SeekOrigin.Begin);
            byte[] buf = new byte[pr.Size];
            int rd = 0;
            while (rd < buf.Length) {
                int r = fs.Read(buf, rd, buf.Length - rd);
                if (r == 0) break;
                rd += r;
            }
            return buf;
        }
    }
}

public class RgbaTex {
    public int W, H;
    public byte[] Pixels; // RGBA
}

public class MeshItem {
    public string ModelPath;
    public string SlotName;
    public float TintR = 1f, TintG = 1f, TintB = 1f;
    public bool HasTint = false;
    public int[] MaskMap = new int[] { 0, 1, 2 }; // channel remap
}

public class LoadedGroup {
    public float[] Vx, Vy, Vz;
    public float[] Nx, Ny, Nz;
    public float[] U, V;
    public ushort[] Indices;
    public RgbaTex Diffuse;
    public RgbaTex Mask;
    public MeshItem Meta;
    public bool IsAttachment;
}

public static class AttilaVmdRenderer {
    private static Dictionary<string, RgbaTex> TexCache = new Dictionary<string, RgbaTex>(StringComparer.OrdinalIgnoreCase);

    private static float HalfToFloat(ushort h) {
        int s = (h >> 15) & 1;
        int e = (h >> 10) & 0x1F;
        int f = h & 0x3FF;
        if (e == 0) {
            if (f == 0) return s == 1 ? -0f : 0f;
            float val = (float)(f * Math.Pow(2, -24));
            return s == 1 ? -val : val;
        } else if (e == 31) {
            return 0f;
        }
        float v = (float)((1.0 + f / 1024.0) * Math.Pow(2, e - 15));
        return s == 1 ? -v : v;
    }

    private static void DecodeRgb565(ushort c, out byte r, out byte g, out byte b) {
        r = (byte)(((c >> 11) & 31) * 255 / 31);
        g = (byte)(((c >> 5) & 63) * 255 / 63);
        b = (byte)((c & 31) * 255 / 31);
    }

    public static RgbaTex DecodeDds(byte[] data) {
        if (data == null || data.Length < 128) return null;
        if (data[0] != 'D' || data[1] != 'D' || data[2] != 'S' || data[3] != ' ') return null;
        int h = BitConverter.ToInt32(data, 12);
        int w = BitConverter.ToInt32(data, 16);
        string fourcc = Encoding.ASCII.GetString(data, 84, 4);
        int pfFlags = BitConverter.ToInt32(data, 80);
        int bpp = BitConverter.ToInt32(data, 88);
        int off = 128;

        byte[] px = new byte[w * h * 4];
        if (fourcc == "DXT1" || fourcc == "DXT3" || fourcc == "DXT5") {
            int bw = Math.Max(1, (w + 3) / 4);
            int bh = Math.Max(1, (h + 3) / 4);
            int blockSize = (fourcc == "DXT1") ? 8 : 16;
            byte[] cr = new byte[4], cg = new byte[4], cb = new byte[4], ca = new byte[4];
            byte[] aLUT = new byte[8];
            for (int by = 0; by < bh; by++) {
                for (int bx = 0; bx < bw; bx++) {
                    if (off + blockSize > data.Length) break;
                    int alphaOff = off;
                    int colOff = (fourcc == "DXT1") ? off : off + 8;

                    ushort c0 = BitConverter.ToUInt16(data, colOff);
                    ushort c1 = BitConverter.ToUInt16(data, colOff + 2);
                    uint cBits = BitConverter.ToUInt32(data, colOff + 4);
                    DecodeRgb565(c0, out cr[0], out cg[0], out cb[0]); ca[0] = 255;
                    DecodeRgb565(c1, out cr[1], out cg[1], out cb[1]); ca[1] = 255;
                    if (fourcc != "DXT1" || c0 > c1) {
                        cr[2] = (byte)((2 * cr[0] + cr[1]) / 3); cg[2] = (byte)((2 * cg[0] + cg[1]) / 3); cb[2] = (byte)((2 * cb[0] + cb[1]) / 3); ca[2] = 255;
                        cr[3] = (byte)((cr[0] + 2 * cr[1]) / 3); cg[3] = (byte)((cg[0] + 2 * cg[1]) / 3); cb[3] = (byte)((cb[0] + 2 * cb[1]) / 3); ca[3] = 255;
                    } else {
                        cr[2] = (byte)((cr[0] + cr[1]) / 2); cg[2] = (byte)((cg[0] + cg[1]) / 2); cb[2] = (byte)((cb[0] + cb[1]) / 2); ca[2] = 255;
                        cr[3] = 0; cg[3] = 0; cb[3] = 0; ca[3] = 0;
                    }

                    ulong aBits = 0;
                    if (fourcc == "DXT5") {
                        aLUT[0] = data[alphaOff]; aLUT[1] = data[alphaOff + 1];
                        if (aLUT[0] > aLUT[1]) {
                            for (int i = 1; i <= 6; i++) aLUT[i + 1] = (byte)(((7 - i) * aLUT[0] + i * aLUT[1]) / 7);
                        } else {
                            for (int i = 1; i <= 4; i++) aLUT[i + 1] = (byte)(((5 - i) * aLUT[0] + i * aLUT[1]) / 5);
                            aLUT[6] = 0; aLUT[7] = 255;
                        }
                        aBits = (ulong)data[alphaOff + 2] | ((ulong)data[alphaOff + 3] << 8) | ((ulong)data[alphaOff + 4] << 16)
                              | ((ulong)data[alphaOff + 5] << 24) | ((ulong)data[alphaOff + 6] << 32) | ((ulong)data[alphaOff + 7] << 40);
                    }

                    for (int py = 0; py < 4; py++) {
                        int y = by * 4 + py;
                        if (y >= h) continue;
                        for (int pxIdx = 0; pxIdx < 4; pxIdx++) {
                            int x = bx * 4 + pxIdx;
                            if (x >= w) continue;
                            int idx = py * 4 + pxIdx;
                            int ci = (int)((cBits >> (idx * 2)) & 3);
                            byte a = ca[ci];
                            if (fourcc == "DXT3") {
                                int nibble = (data[alphaOff + (idx >> 1)] >> ((idx & 1) * 4)) & 0xF;
                                a = (byte)(nibble * 17);
                            } else if (fourcc == "DXT5") {
                                int ai = (int)((aBits >> (idx * 3)) & 7);
                                a = aLUT[ai];
                            }
                            int dst = (y * w + x) * 4;
                            px[dst] = cr[ci]; px[dst + 1] = cg[ci]; px[dst + 2] = cb[ci]; px[dst + 3] = a;
                        }
                    }
                    off += blockSize;
                }
            }
            return new RgbaTex { W = w, H = h, Pixels = px };
        } else if ((pfFlags & 0x40) != 0 && bpp == 32) {
            for (int i = 0; i < w * h && off + 4 <= data.Length; i++, off += 4) {
                px[i * 4]     = data[off + 2];
                px[i * 4 + 1] = data[off + 1];
                px[i * 4 + 2] = data[off];
                px[i * 4 + 3] = data[off + 3];
            }
            return new RgbaTex { W = w, H = h, Pixels = px };
        }
        return null;
    }

    private static RgbaTex GetTex(VfsIndex vfs, string path) {
        if (string.IsNullOrEmpty(path)) return null;
        RgbaTex cached;
        if (TexCache.TryGetValue(path, out cached)) return cached;
        byte[] b = vfs.ReadBytes(path);
        RgbaTex t = DecodeDds(b);
        TexCache[path] = t;
        return t;
    }

    public static void CollectMeshes(XmlNode node, VfsIndex vfs, Random rng, string curSlot, List<MeshItem> outList) {
        if (node.Name == "VARIANT_MESH") {
            string model = node.Attributes != null && node.Attributes["model"] != null ? node.Attributes["model"].Value : null;
            if (!string.IsNullOrEmpty(model)) {
                var item = new MeshItem { ModelPath = model, SlotName = curSlot };
                if (node.Attributes["mask0"] != null) item.MaskMap[0] = int.Parse(node.Attributes["mask0"].Value);
                if (node.Attributes["mask1"] != null) item.MaskMap[1] = int.Parse(node.Attributes["mask1"].Value);
                if (node.Attributes["mask2"] != null) item.MaskMap[2] = int.Parse(node.Attributes["mask2"].Value);

                var tints = new List<XmlNode>();
                foreach (XmlNode ch in node.ChildNodes) {
                    if (ch.Name == "TINT") tints.Add(ch);
                }
                if (tints.Count > 0) {
                    var t = tints[rng.Next(tints.Count)];
                    item.HasTint = true;
                    item.TintR = float.Parse(t.Attributes["red"].Value, CultureInfo.InvariantCulture);
                    item.TintG = float.Parse(t.Attributes["green"].Value, CultureInfo.InvariantCulture);
                    item.TintB = float.Parse(t.Attributes["blue"].Value, CultureInfo.InvariantCulture);
                }
                outList.Add(item);
            }
            foreach (XmlNode ch in node.ChildNodes) {
                if (ch.Name == "SLOT") CollectMeshes(ch, vfs, rng, ch.Attributes["name"] != null ? ch.Attributes["name"].Value : curSlot, outList);
            }
        } else if (node.Name == "SLOT") {
            string sName = node.Attributes != null && node.Attributes["name"] != null ? node.Attributes["name"].Value : curSlot;
            // Skip attachments positioned at origin (weapons/shields) or render only body/head/clothing/helmets/hair/accessories/vambraces/greaves/cloaks
            var choices = new List<XmlNode>();
            foreach (XmlNode ch in node.ChildNodes) {
                if (ch.Name == "VARIANT_MESH" || ch.Name == "VARIANT_MESH_REFERENCE") choices.Add(ch);
            }
            if (choices.Count == 0) return;
            var picked = choices[rng.Next(choices.Count)];
            if (picked.Name == "VARIANT_MESH") {
                CollectMeshes(picked, vfs, rng, sName, outList);
            } else if (picked.Name == "VARIANT_MESH_REFERENCE") {
                string defPath = picked.Attributes["definition"].Value;
                byte[] bytes = vfs.ReadBytes(defPath);
                if (bytes == null) return;
                var doc = new XmlDocument();
                doc.LoadXml(Encoding.UTF8.GetString(bytes));
                CollectMeshes(doc.DocumentElement, vfs, rng, sName, outList);
            }
        }
    }

    public static List<LoadedGroup> LoadRmv2(VfsIndex vfs, MeshItem item) {
        var result = new List<LoadedGroup>();
        // Skip origin-space handheld weapons/shields so they don't float at character's feet
        string sl = (item.SlotName ?? "").ToLowerInvariant();
        if (sl.StartsWith("weapon") || sl == "shield" || sl == "shields" || sl == "boss") return result;

        byte[] b = vfs.ReadBytes(item.ModelPath);
        if (b == null || b.Length < 160) return result;
        if (Encoding.ASCII.GetString(b, 0, 4) != "RMV2") return result;
        uint ver = BitConverter.ToUInt32(b, 4);
        if (ver != 6) return result;

        uint groupCount = BitConverter.ToUInt32(b, 140);
        uint startOff = BitConverter.ToUInt32(b, 152);
        uint cur = startOff;

        for (uint g = 0; g < groupCount; g++) {
            if (cur + 48 > b.Length) break;
            uint gSize = BitConverter.ToUInt32(b, (int)cur + 4);
            uint vOff  = BitConverter.ToUInt32(b, (int)cur + 8);
            uint vCnt  = BitConverter.ToUInt32(b, (int)cur + 12);
            uint iOff  = BitConverter.ToUInt32(b, (int)cur + 16);
            uint iCnt  = BitConverter.ToUInt32(b, (int)cur + 20);
            if (vCnt == 0 || iCnt == 0 || cur + iOff + iCnt * 2 > b.Length) { cur += gSize; continue; }

            int stride = (int)((iOff - vOff) / vCnt);
            string matStr = Encoding.ASCII.GetString(b, (int)cur, (int)vOff);
            var ddsMatches = Regex.Matches(matStr, @"[A-Za-z0-9_\\/.-]+\.dds");
            string diffPath = null, maskPath = null;
            foreach (Match m in ddsMatches) {
                string p = m.Value;
                if (diffPath == null && p.IndexOf("diffuse", StringComparison.OrdinalIgnoreCase) >= 0) diffPath = p;
                if (maskPath == null && p.IndexOf("mask", StringComparison.OrdinalIgnoreCase) >= 0) maskPath = p;
            }
            if (diffPath == null && ddsMatches.Count > 0) diffPath = ddsMatches[0].Value;

            var grp = new LoadedGroup {
                Vx = new float[vCnt], Vy = new float[vCnt], Vz = new float[vCnt],
                Nx = new float[vCnt], Ny = new float[vCnt], Nz = new float[vCnt],
                U  = new float[vCnt], V  = new float[vCnt],
                Indices = new ushort[iCnt],
                Diffuse = GetTex(vfs, diffPath),
                Mask = GetTex(vfs, maskPath),
                Meta = item
            };

            int vBase = (int)(cur + vOff);
            for (int i = 0; i < vCnt; i++) {
                int o = vBase + i * stride;
                if (stride == 28 || stride == 32) {
                    grp.Vx[i] = HalfToFloat(BitConverter.ToUInt16(b, o));
                    grp.Vy[i] = HalfToFloat(BitConverter.ToUInt16(b, o + 2));
                    grp.Vz[i] = HalfToFloat(BitConverter.ToUInt16(b, o + 4));
                    int normOff = (stride == 28) ? o + 12 : o + 16;
                    int uvOff   = (stride == 28) ? o + 16 : o + 20;
                    grp.Nx[i] = (b[normOff] / 255f) * 2f - 1f;
                    grp.Ny[i] = (b[normOff + 1] / 255f) * 2f - 1f;
                    grp.Nz[i] = (b[normOff + 2] / 255f) * 2f - 1f;
                    grp.U[i]  = HalfToFloat(BitConverter.ToUInt16(b, uvOff));
                    grp.V[i]  = HalfToFloat(BitConverter.ToUInt16(b, uvOff + 2));
                } else if (stride >= 36) {
                    grp.Vx[i] = BitConverter.ToSingle(b, o);
                    grp.Vy[i] = BitConverter.ToSingle(b, o + 4);
                    grp.Vz[i] = BitConverter.ToSingle(b, o + 8);
                    grp.U[i]  = HalfToFloat(BitConverter.ToUInt16(b, o + 12));
                    grp.V[i]  = HalfToFloat(BitConverter.ToUInt16(b, o + 14));
                    grp.Nx[i] = (b[o + 20] / 255f) * 2f - 1f;
                    grp.Ny[i] = (b[o + 21] / 255f) * 2f - 1f;
                    grp.Nz[i] = (b[o + 22] / 255f) * 2f - 1f;
                }
            }
            int iBase = (int)(cur + iOff);
            for (int i = 0; i < iCnt; i++) {
                grp.Indices[i] = BitConverter.ToUInt16(b, iBase + i * 2);
            }
            result.Add(grp);
            cur += gSize;
        }
        return result;
    }

    private static float[] ParseHexColor(string hex) {
        int r = Convert.ToInt32(hex.Substring(0, 2), 16);
        int g = Convert.ToInt32(hex.Substring(2, 2), 16);
        int b = Convert.ToInt32(hex.Substring(4, 2), 16);
        return new float[] { r / 255f, g / 255f, b / 255f };
    }

    private static void RenderPanel(
        byte[] fb, float[] zb, int fullW, int panelX, int panelW, int panelH,
        List<LoadedGroup> groups, float yawDeg, float[][] facCols
    ) {
        // Vertical studio gradient background
        for (int y = 0; y < panelH; y++) {
            float t = y / (float)panelH;
            byte bgR = (byte)(42 - t * 18);
            byte bgG = (byte)(46 - t * 18);
            byte bgB = (byte)(56 - t * 20);
            for (int x = 0; x < panelW; x++) {
                int idx = (y * fullW + (panelX + x)) * 4;
                fb[idx] = bgB; fb[idx + 1] = bgG; fb[idx + 2] = bgR; fb[idx + 3] = 255;
                zb[y * fullW + (panelX + x)] = float.MaxValue;
            }
        }

        double rad = yawDeg * Math.PI / 180.0;
        float cosY = (float)Math.Cos(rad);
        float sinY = (float)Math.Sin(rad);

        // Camera framing: human height ~0.0 .. 1.90m, center at y=0.92m
        float camY = 0.92f;
        float camDist = 2.75f;
        float focal = panelH * 1.25f;
        float cx = panelX + panelW * 0.5f;
        float cy = panelH * 0.52f;

        // Light direction (front-top-right in camera space)
        float lx = 0.45f, ly = 0.65f, lz = 0.61f;

        foreach (var g in groups) {
            int vc = g.Vx.Length;
            float[] sx = new float[vc], sy = new float[vc], sz = new float[vc];
            float[] rnx = new float[vc], rny = new float[vc], rnz = new float[vc];

            for (int i = 0; i < vc; i++) {
                float x = g.Vx[i], y = g.Vy[i], z = g.Vz[i];
                float rx = x * cosY + z * sinY;
                float rz = -x * sinY + z * cosY;
                float dz = camDist - rz;
                if (dz < 0.1f) dz = 0.1f;
                sx[i] = cx + (rx / dz) * focal;
                sy[i] = cy - ((y - camY) / dz) * focal;
                sz[i] = dz;

                rnx[i] = g.Nx[i] * cosY + g.Nz[i] * sinY;
                rny[i] = g.Ny[i];
                rnz[i] = -g.Nx[i] * sinY + g.Nz[i] * cosY;
            }

            float[][] mappedCols = new float[3][];
            for (int c = 0; c < 3; c++) {
                int m = g.Meta.MaskMap[c];
                mappedCols[c] = (m >= 0 && m < 3) ? facCols[m] : facCols[c];
            }

            for (int t = 0; t + 2 < g.Indices.Length; t += 3) {
                int i0 = g.Indices[t], i1 = g.Indices[t + 1], i2 = g.Indices[t + 2];
                if (i0 >= vc || i1 >= vc || i2 >= vc) continue;

                float x0 = sx[i0], y0 = sy[i0], z0 = sz[i0];
                float x1 = sx[i1], y1 = sy[i1], z1 = sz[i1];
                float x2 = sx[i2], y2 = sy[i2], z2 = sz[i2];

                float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
                if (Math.Abs(area) < 0.05f) continue;

                int minX = Math.Max(panelX, (int)Math.Floor(Math.Min(x0, Math.Min(x1, x2))));
                int maxX = Math.Min(panelX + panelW - 1, (int)Math.Ceiling(Math.Max(x0, Math.Max(x1, x2))));
                int minY = Math.Max(0, (int)Math.Floor(Math.Min(y0, Math.Min(y1, y2))));
                int maxY = Math.Min(panelH - 1, (int)Math.Ceiling(Math.Max(y0, Math.Max(y1, y2))));

                float invArea = 1f / area;
                for (int py = minY; py <= maxY; py++) {
                    float fpy = py + 0.5f;
                    for (int px = minX; px <= maxX; px++) {
                        float fpx = px + 0.5f;
                        float w0 = ((x1 - fpx) * (y2 - fpy) - (x2 - fpx) * (y1 - fpy)) * invArea;
                        float w1 = ((x2 - fpx) * (y0 - fpy) - (x0 - fpx) * (y2 - fpy)) * invArea;
                        float w2 = 1f - w0 - w1;
                        if (w0 < 0f || w1 < 0f || w2 < 0f) continue;

                        float depth = w0 * z0 + w1 * z1 + w2 * z2;
                        int zIdx = py * fullW + px;
                        if (depth >= zb[zIdx]) continue;

                        float u = w0 * g.U[i0] + w1 * g.U[i1] + w2 * g.U[i2];
                        float v = w0 * g.V[i0] + w1 * g.V[i1] + w2 * g.V[i2];
                        u = u - (float)Math.Floor(u);
                        v = v - (float)Math.Floor(v);

                        float cr = 0.72f, cg = 0.68f, cb = 0.64f, alpha = 1f;
                        if (g.Diffuse != null) {
                            int tx = Math.Min(g.Diffuse.W - 1, Math.Max(0, (int)(u * g.Diffuse.W)));
                            int ty = Math.Min(g.Diffuse.H - 1, Math.Max(0, (int)(v * g.Diffuse.H)));
                            int to = (ty * g.Diffuse.W + tx) * 4;
                            cr = g.Diffuse.Pixels[to] / 255f;
                            cg = g.Diffuse.Pixels[to + 1] / 255f;
                            cb = g.Diffuse.Pixels[to + 2] / 255f;
                            alpha = g.Diffuse.Pixels[to + 3] / 255f;
                            if (alpha < 0.35f) continue;
                        }

                        // Apply faction color mask or <TINT> (never apply faction color to skin/body_mask!)
                        string slotLow = (g.Meta.SlotName ?? "").ToLowerInvariant();
                        bool isSkin = (slotLow == "skin");
                        if (!isSkin && g.Mask != null) {
                            int mx = Math.Min(g.Mask.W - 1, Math.Max(0, (int)(u * g.Mask.W)));
                            int my = Math.Min(g.Mask.H - 1, Math.Max(0, (int)(v * g.Mask.H)));
                            int mo = (my * g.Mask.W + mx) * 4;
                            float mr = g.Mask.Pixels[mo] / 255f;
                            float mg = g.Mask.Pixels[mo + 1] / 255f;
                            float mb = g.Mask.Pixels[mo + 2] / 255f;
                            float mSum = Math.Min(1f, mr + mg + mb);
                            if (mSum > 0.02f) {
                                float tr, tg, tb;
                                if (g.Meta.HasTint) {
                                    tr = g.Meta.TintR; tg = g.Meta.TintG; tb = g.Meta.TintB;
                                } else {
                                    float norm = (mr + mg + mb > 1f) ? (mr + mg + mb) : 1f;
                                    tr = (mr * mappedCols[0][0] + mg * mappedCols[1][0] + mb * mappedCols[2][0]) / norm;
                                    tg = (mr * mappedCols[0][1] + mg * mappedCols[1][1] + mb * mappedCols[2][1]) / norm;
                                    tb = (mr * mappedCols[0][2] + mg * mappedCols[1][2] + mb * mappedCols[2][2]) / norm;
                                }
                                float lum = Math.Min(1.35f, (cr * 0.3f + cg * 0.59f + cb * 0.11f) * 1.45f);
                                cr = cr * (1f - mSum) + (tr * lum) * mSum;
                                cg = cg * (1f - mSum) + (tg * lum) * mSum;
                                cb = cb * (1f - mSum) + (tb * lum) * mSum;
                            }
                        } else if (g.Meta.HasTint) {
                            cr *= g.Meta.TintR; cg *= g.Meta.TintG; cb *= g.Meta.TintB;
                        }

                        // Directional + ambient studio lighting
                        float nx = w0 * rnx[i0] + w1 * rnx[i1] + w2 * rnx[i2];
                        float ny = w0 * rny[i0] + w1 * rny[i1] + w2 * rny[i2];
                        float nz = w0 * rnz[i0] + w1 * rnz[i1] + w2 * rnz[i2];
                        float nLen = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz);
                        if (nLen > 0.0001f) { nx /= nLen; ny /= nLen; nz /= nLen; }
                        float ndl = Math.Max(0f, nx * lx + ny * ly + nz * lz);
                        float rim = Math.Max(0f, -nz) * 0.18f;
                        float shade = 0.42f + 0.68f * ndl + rim;

                        zb[zIdx] = depth;
                        int fIdx = zIdx * 4;
                        fb[fIdx]     = (byte)Math.Min(255, Math.Max(0, (int)(cb * shade * 255f)));
                        fb[fIdx + 1] = (byte)Math.Min(255, Math.Max(0, (int)(cg * shade * 255f)));
                        fb[fIdx + 2] = (byte)Math.Min(255, Math.Max(0, (int)(cr * shade * 255f)));
                        fb[fIdx + 3] = 255;
                    }
                }
            }
        }
    }

    public static string RenderTurnaround(
        string vmdFilePath, string outPngPath, string modRoot, string attDataDir,
        string primHex, string secHex, string tertHex, int seed
    ) {
        var vfs = new VfsIndex { LocalModRoot = modRoot };
        vfs.AddPack(Path.Combine(attDataDir, "models3.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models2.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models.pack"));

        var doc = new XmlDocument();
        doc.Load(vmdFilePath);

        float[][] facCols = new float[][] { ParseHexColor(primHex), ParseHexColor(secHex), ParseHexColor(tertHex) };

        // Build Variant A (Front, 3/4, Back) and Variant B (Front)
        var rngA = new Random(seed);
        var itemsA = new List<MeshItem>();
        CollectMeshes(doc.DocumentElement, vfs, rngA, "root", itemsA);
        var groupsA = new List<LoadedGroup>();
        foreach (var it in itemsA) groupsA.AddRange(LoadRmv2(vfs, it));

        var rngB = new Random(seed + 77);
        var itemsB = new List<MeshItem>();
        CollectMeshes(doc.DocumentElement, vfs, rngB, "root", itemsB);
        var groupsB = new List<LoadedGroup>();
        foreach (var it in itemsB) groupsB.AddRange(LoadRmv2(vfs, it));

        int panelW = 360, panelH = 640;
        int fullW = panelW * 4, fullH = panelH;
        byte[] fb = new byte[fullW * fullH * 4];
        float[] zb = new float[fullW * fullH];

        RenderPanel(fb, zb, fullW, 0,          panelW, panelH, groupsA,   0f, facCols);
        RenderPanel(fb, zb, fullW, panelW,     panelW, panelH, groupsA,  38f, facCols);
        RenderPanel(fb, zb, fullW, panelW * 2, panelW, panelH, groupsA, 180f, facCols);
        RenderPanel(fb, zb, fullW, panelW * 3, panelW, panelH, groupsB, -25f, facCols);

        using (var bmp = new Bitmap(fullW, fullH, PixelFormat.Format32bppArgb)) {
            var bd = bmp.LockBits(new Rectangle(0, 0, fullW, fullH), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            System.Runtime.InteropServices.Marshal.Copy(fb, 0, bd.Scan0, fb.Length);
            bmp.UnlockBits(bd);

            using (var g = Graphics.FromImage(bmp)) {
                g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
                using (var font = new Font("Segoe UI", 12, FontStyle.Bold))
                using (var brush = new SolidBrush(Color.FromArgb(235, 240, 245)))
                using (var pen = new Pen(Color.FromArgb(80, 255, 255, 255), 1)) {
                    string unitName = Path.GetFileNameWithoutExtension(vmdFilePath);
                    string[] labels = new string[] {
                        unitName + " — Front",
                        "3/4 View",
                        "Back",
                        "Variant #2"
                    };
                    for (int p = 0; p < 4; p++) {
                        if (p > 0) g.DrawLine(pen, p * panelW, 0, p * panelW, fullH);
                        g.DrawString(labels[p], font, brush, p * panelW + 12, 10);
                    }
                }
            }
            bmp.Save(outPngPath, ImageFormat.Png);
        }

        var sb = new StringBuilder();
        sb.AppendLine("Rendered " + outPngPath + " (" + fullW + "x" + fullH + ")");
        sb.AppendLine("Variant A meshes (" + groupsA.Count + " groups): " + string.Join(", ", itemsA.Select(x => x.SlotName + "=" + Path.GetFileName(x.ModelPath))));
        sb.AppendLine("Variant B meshes (" + groupsB.Count + " groups): " + string.Join(", ", itemsB.Select(x => x.SlotName + "=" + Path.GetFileName(x.ModelPath))));
        return sb.ToString();
    }
}
'@

if (-not ("AttilaVmdRenderer" -as [type])) {
    Add-Type -TypeDefinition $csharp -Language CSharp -ReferencedAssemblies System.Drawing, System.Xml
}

$summary = [AttilaVmdRenderer]::RenderTurnaround($VmdPath, $OutPng, $modRoot, $AttilaDataDir, $PrimaryHex, $SecondaryHex, $TertiaryHex, $Seed)
Write-Host $summary -ForegroundColor Green
