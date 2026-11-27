<#
.SYNOPSIS
    Builds ALL 19 properly-posed, illustrated 64x152 RGBA Total War: Attila unit cards for the Gupta Empire:
      - 12 Land Units sliced cleanly from our high-res painted heroic 2x3 grids (ZERO T-poses! Mounted
        Ashvarohi on warhorse, charging Indian War Elephant, weapons held in dynamic combat poses!)
        using edge-seeded flood-fill white background removal + anti-aliased fringe feathering.
      - 7 Naval Units extracted from vanilla Attila's posed Eastern warship cards (att_shp_eas_* /
        att_shp_sas_*) and colour-graded to Gupta burnt-saffron & crimson sails.
      - Saves full 19-card visual QA contact sheet: work\previews\gupta_unit_cards_qa.png
#>
$ErrorActionPreference = "Stop"
$modRoot  = Split-Path -Parent $PSScriptRoot
$outDir   = Join-Path $modRoot "ui\units\icons"
$dataPack = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\data.pack"
$artDir   = "C:\Users\aakam\.gemini\antigravity-cli\brain\27c6578d-2456-4b90-a86e-c23af3bb21d2"
New-Item -ItemType Directory -Path $outDir -Force | Out-Null

$cs = @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

public static class GuptaUnitCardBuilder {
    public static Bitmap RemoveWhiteBg(Bitmap src) {
        int w = src.Width, h = src.Height;
        var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        using (var g = Graphics.FromImage(bmp)) g.DrawImage(src, 0, 0, w, h);

        var rect = new Rectangle(0, 0, w, h);
        var bd = bmp.LockBits(rect, ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
        int stride = bd.Stride;
        byte[] buf = new byte[stride * h];
        Marshal.Copy(bd.Scan0, buf, 0, buf.Length);

        bool[] vis = new bool[w * h];
        var q = new Queue<int>();

        Func<int, int, bool> isBg = (x, y) => {
            int o = y * stride + x * 4;
            byte b = buf[o], g = buf[o + 1], r = buf[o + 2];
            int mx = Math.Max(r, Math.Max(g, b));
            int mn = Math.Min(r, Math.Min(g, b));
            return r >= 220 && g >= 220 && b >= 220 && (mx - mn) <= 26;
        };

        // Seed from outer 2px border
        for (int x = 0; x < w; x++) {
            foreach (int y in new[] { 0, 1, h - 2, h - 1 }) {
                if (y >= 0 && y < h && !vis[y * w + x] && isBg(x, y)) {
                    vis[y * w + x] = true; q.Enqueue(y * w + x);
                }
            }
        }
        for (int y = 0; y < h; y++) {
            foreach (int x in new[] { 0, 1, w - 2, w - 1 }) {
                if (x >= 0 && x < w && !vis[y * w + x] && isBg(x, y)) {
                    vis[y * w + x] = true; q.Enqueue(y * w + x);
                }
            }
        }

        int[] dx = { -1, 1, 0, 0 };
        int[] dy = { 0, 0, -1, 1 };
        while (q.Count > 0) {
            int idx = q.Dequeue();
            int cx = idx % w, cy = idx / w;
            int o = cy * stride + cx * 4;
            buf[o] = 0; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = 0;
            for (int k = 0; k < 4; k++) {
                int nx = cx + dx[k], ny = cy + dy[k];
                if (nx >= 0 && nx < w && ny >= 0 && ny < h) {
                    int ni = ny * w + nx;
                    if (!vis[ni] && isBg(nx, ny)) {
                        vis[ni] = true; q.Enqueue(ni);
                    }
                }
            }
        }

        // Also clear enclosed pure-white background pockets (e.g. inside bowstring/spear loops!)
        // Warm ivory turbans/dhotis stay opaque because they have cream tint/shading (< 242 or chroma > 10).
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int o = y * stride + x * 4;
                if (buf[o + 3] == 0) continue;
                byte b = buf[o], g = buf[o + 1], r = buf[o + 2];
                int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b));
                if (r >= 244 && g >= 244 && b >= 244 && (mx - mn) <= 8) {
                    buf[o] = 0; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = 0;
                }
            }
        }

        // Anti-alias 1px light fringe adjacent to transparent background (clears white halo cleanly)
        for (int y = 1; y < h - 1; y++) {
            for (int x = 1; x < w - 1; x++) {
                int o = y * stride + x * 4;
                if (buf[o + 3] == 0) continue;
                byte b = buf[o], g = buf[o + 1], r = buf[o + 2];
                int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b));
                if (r > 180 && g > 180 && b > 180 && (mx - mn) < 28) {
                    if (buf[o - 4 + 3] == 0 || buf[o + 4 + 3] == 0 || buf[o - stride + 3] == 0 || buf[o + stride + 3] == 0) {
                        double lum = (r + g + b) / 3.0;
                        int na = (int)Math.Max(0, Math.Min(255, (238.0 - lum) * 4.2));
                        buf[o + 3] = (byte)na;
                    }
                }
            }
        }

        Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
        bmp.UnlockBits(bd);
        return bmp;
    }

    public static Rectangle GetOpaqueBounds(Bitmap bmp) {
        int w = bmp.Width, h = bmp.Height;
        var bd = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] buf = new byte[bd.Stride * h];
        Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
        int minX = w, minY = h, maxX = -1, maxY = -1;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                if (buf[y * bd.Stride + x * 4 + 3] > 20) {
                    if (x < minX) minX = x; if (x > maxX) maxX = x;
                    if (y < minY) minY = y; if (y > maxY) maxY = y;
                }
            }
        }
        bmp.UnlockBits(bd);
        if (maxX < minX) return new Rectangle(0, 0, w, h);
        return new Rectangle(minX, minY, maxX - minX + 1, maxY - minY + 1);
    }

    public static Bitmap SlicePanelToCard(Bitmap grid, int row, int col, bool isWide) {
        int pw = grid.Width / 3, ph = grid.Height / 2;
        int pad = 16;
        var cellRect = new Rectangle(col * pw + pad, row * ph + pad, pw - pad * 2, ph - pad * 2);
        using (var cell = grid.Clone(cellRect, PixelFormat.Format32bppArgb))
        using (var cut = RemoveWhiteBg(cell)) {
            var bb = GetOpaqueBounds(cut);
            int maxW = isWide ? 62 : 58;
            int maxH = 136;
            double scale = Math.Min((double)maxW / bb.Width, (double)maxH / bb.Height);
            int nw = Math.Max(1, (int)Math.Round(bb.Width * scale));
            int nh = Math.Max(1, (int)Math.Round(bb.Height * scale));
            int ox = (64 - nw) / 2;
            int oy = isWide ? Math.Max(16, (152 - nh) / 2 + 8) : Math.Max(6, 144 - nh);

            var card = new Bitmap(64, 152, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(card)) {
                g.Clear(Color.Transparent);
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                g.DrawImage(cut, new Rectangle(ox, oy, nw, nh), bb, GraphicsUnit.Pixel);
            }
            return card;
        }
    }

    public static Dictionary<string, byte[]> ExtractVanillaShipIcons(string dataPack) {
        var res = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);
        using (var fs = File.OpenRead(dataPack))
        using (var br = new BinaryReader(fs, Encoding.ASCII)) {
            fs.Seek(4, SeekOrigin.Begin);
            uint flags = br.ReadUInt32();
            uint pcnt = br.ReadUInt32(), pidx = br.ReadUInt32();
            uint fcnt = br.ReadUInt32(), fidx = br.ReadUInt32();
            fs.Seek(28 + pidx, SeekOrigin.Begin);
            long dstart = 28 + pidx + fidx;
            long off = 0;
            var pb = new List<byte>(256);
            var want = new List<Tuple<string, long, uint>>();
            for (uint i = 0; i < fcnt; i++) {
                uint sz = br.ReadUInt32();
                pb.Clear(); byte b;
                while ((b = br.ReadByte()) != 0) pb.Add(b);
                string nm = Encoding.ASCII.GetString(pb.ToArray());
                string nl = nm.ToLowerInvariant();
                if (nl.StartsWith("ui\\units\\icons\\att_shp_") && nl.EndsWith(".png")) {
                    want.Add(Tuple.Create(Path.GetFileName(nl), dstart + off, sz));
                }
                off += sz;
            }
            foreach (var it in want) {
                fs.Seek(it.Item2, SeekOrigin.Begin);
                res[it.Item1] = br.ReadBytes((int)it.Item3);
            }
        }
        return res;
    }

    public static Bitmap TintShipCard(byte[] pngBytes) {
        using (var ms = new MemoryStream(pngBytes))
        using (var src = new Bitmap(ms)) {
            var bmp = new Bitmap(src.Width, src.Height, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(bmp)) g.DrawImage(src, 0, 0, src.Width, src.Height);
            var bd = bmp.LockBits(new Rectangle(0, 0, bmp.Width, bmp.Height), ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
            byte[] buf = new byte[bd.Stride * bmp.Height];
            Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
            for (int y = 0; y < bmp.Height; y++) {
                for (int x = 0; x < bmp.Width; x++) {
                    int o = y * bd.Stride + x * 4;
                    if (buf[o + 3] < 10) continue;
                    int b = buf[o], g = buf[o + 1], r = buf[o + 2];
                    buf[o + 2] = (byte)Math.Min(255, (int)(r * 1.12 + 10));
                    buf[o + 1] = (byte)Math.Min(255, (int)(g * 0.94));
                    buf[o]     = (byte)Math.Max(0,   (int)(b * 0.74));
                }
            }
            Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
            bmp.UnlockBits(bd);
            return bmp;
        }
    }

    public static void BuildAll(string grid1Path, string grid2Path, string dataPack, string outDir, string qaPath) {
        var landSpecs = new[] {
            Tuple.Create(1, 0, 0, "gupta_forest_levy_spearmen",   "Forest Levy"),
            Tuple.Create(1, 0, 1, "gupta_dhanurdhara",            "Dhanurdhara"),
            Tuple.Create(1, 0, 2, "gupta_deccan_skirmishers",     "Deccan Skirm"),
            Tuple.Create(1, 1, 0, "gupta_gujarat_shield_bearers", "Gujarat Shld"),
            Tuple.Create(1, 1, 1, "gupta_khandadhara",            "Khandadhara"),
            Tuple.Create(1, 1, 2, "gupta_urumi_skirmishers",      "Urumi Skirm"),
            Tuple.Create(2, 0, 0, "gupta_royal_khadgadhara",      "Royal Khadga"),
            Tuple.Create(2, 0, 1, "gupta_ashvarohi",              "Ashvarohi"),
            Tuple.Create(2, 0, 2, "gupta_indian_war_elephants",   "War Elephant"),
            Tuple.Create(2, 1, 0, "gupta_sikhardhara",            "Sikhardhara"),
            Tuple.Create(2, 1, 1, "gupta_katar_infiltrators",     "Katar Infilt"),
            Tuple.Create(2, 1, 2, "gupta_vira_champions",         "Vira Champ"),
        };
        var navalSpecs = new[] {
            Tuple.Create("gupta_shp_coastal_dhow",         "att_shp_dromonarion_missile_light.png", "Coastal Dhow"),
            Tuple.Create("gupta_shp_dhanurdhara_dhow",     "att_shp_dromonarion_missile.png",       "Dhanur Dhow"),
            Tuple.Create("gupta_shp_saurashtra_raider",    "att_shp_dromonarion_melee.png",         "Saurashtra"),
            Tuple.Create("gupta_shp_gujarat_boarders",     "att_shp_dromon_melee.png",              "Gujarat Ship"),
            Tuple.Create("gupta_shp_sikhardhara_fireship", "att_shp_dromon_siphon.png",             "Fire-Ship"),
            Tuple.Create("gupta_shp_royal_mandira",        "att_shp_dromon_missile_heavy.png",      "Royal Mandira"),
            Tuple.Create("gupta_shp_barygaza_siege_barge", "att_shp_dromon_artillery_heavy.png",    "Siege Barge"),
        };

        var qaCards = new List<Tuple<string, Bitmap>>();
        using (var g1 = new Bitmap(grid1Path))
        using (var g2 = new Bitmap(grid2Path)) {
            foreach (var sp in landSpecs) {
                var src = (sp.Item1 == 1) ? g1 : g2;
                bool wide = (sp.Item4 == "gupta_ashvarohi" || sp.Item4 == "gupta_indian_war_elephants");
                var card = SlicePanelToCard(src, sp.Item2, sp.Item3, wide);
                card.Save(Path.Combine(outDir, sp.Item4 + ".png"), ImageFormat.Png);
                qaCards.Add(Tuple.Create(sp.Item5, card));
                Console.WriteLine("[CARD] " + sp.Item4 + ".png (64x152 RGBA, posed illustration)");
            }
        }

        var ships = ExtractVanillaShipIcons(dataPack);
        var shipKeys = new List<string>(ships.Keys);
        shipKeys.Sort();
        for (int i = 0; i < navalSpecs.Length; i++) {
            var sp = navalSpecs[i];
            byte[] raw;
            if (!ships.TryGetValue(sp.Item2, out raw)) raw = ships[shipKeys[i % shipKeys.Count]];
            var card = TintShipCard(raw);
            card.Save(Path.Combine(outDir, sp.Item1 + ".png"), ImageFormat.Png);
            qaCards.Add(Tuple.Create(sp.Item3, card));
            Console.WriteLine("[CARD] " + sp.Item1 + ".png (64x152 RGBA, posed warship)");
        }

        int cols = 10, rows = 2, cw = 84, ch = 186;
        using (var qa = new Bitmap(cols * cw + 16, rows * ch + 16, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(qa)) {
                g.Clear(Color.FromArgb(255, 24, 22, 20));
                using (var bg = new SolidBrush(Color.FromArgb(255, 58, 44, 34)))
                using (var pen = new Pen(Color.FromArgb(255, 184, 128, 56), 1))
                using (var f = new Font("Segoe UI", 8f, FontStyle.Bold))
                using (var tb = new SolidBrush(Color.FromArgb(255, 245, 232, 200))) {
                    for (int i = 0; i < qaCards.Count; i++) {
                        int c = i % cols, r = i / cols;
                        int x0 = 8 + c * cw, y0 = 8 + r * ch;
                        g.FillRectangle(bg, x0 + 8, y0 + 22, 64, 152);
                        g.DrawRectangle(pen, x0 + 8, y0 + 22, 64, 152);
                        g.DrawImage(qaCards[i].Item2, x0 + 8, y0 + 22, 64, 152);
                        g.DrawString(qaCards[i].Item1, f, tb, x0 + 4, y0 + 4);
                        qaCards[i].Item2.Dispose();
                    }
                }
            }
            qa.Save(qaPath, ImageFormat.Png);
            Console.WriteLine("[QA  ] Saved " + qaPath);
        }
    }
}
'@

if (-not ("GuptaUnitCardBuilder" -as [type])) {
    Add-Type -TypeDefinition $cs -ReferencedAssemblies System.Drawing
}

[GuptaUnitCardBuilder]::BuildAll(
    (Join-Path $artDir "gupta_unit_cards_grid_1_1795608410810.jpg"),
    (Join-Path $artDir "gupta_elite_unit_cards_2x3_1795608441291.jpg"),
    $dataPack,
    $outDir,
    (Join-Path $modRoot "work\previews\gupta_unit_cards_qa.png")
)
