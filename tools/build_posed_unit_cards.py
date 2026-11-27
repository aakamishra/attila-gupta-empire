#!/usr/bin/env python3
"""
Builds ALL full-height, vanilla-Attila-proportioned 64x152 RGBA unit cards for the Gupta Empire:
  - 13 Land Units from tall narrow vertical (4:9 / 3:4) painted-ink full-body illustrations
    (ZERO cut-off legs! ZERO shrunken silhouettes! Head-to-boot stature matching vanilla Attila's
    64x152 cards: topY ~ 4..30, botY = 150, weapons/shields held cleanly in tall heroic stances!)
    + keeps gupta_sindhu_light_cavalry.png (already perfect top=25, bot=151) and all 7 gupta_shp_*.png!
  - Automatically syncs all 7 disembarked marine unit cards (gupta_mar_*.png) from their matching
    full-height land unit cards!
  - Generates a full 28-card visual audit contact sheet side-by-side with vanilla Attila reference
    cards at: work/previews/gupta_all_unit_cards_audit.png
  - Uses pure Windows .NET System.Drawing (zero external Python dependencies!).
"""
import os, shutil, subprocess

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR  = os.path.join(MOD_ROOT, "ui", "units", "icons")
ART_DIR  = r"C:\Users\aakam\.gemini\antigravity-cli\brain\27c6578d-2456-4b90-a86e-c23af3bb21d2"
QA_DIR   = os.path.join(MOD_ROOT, "work", "previews")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)

GRID_1      = os.path.join(ART_DIR, "gupta_unit_cards_grid_1_1795608410810.jpg")
TALL_MELEE  = os.path.join(ART_DIR, "gupta_cards_tall_melee_1x4_1795723402577.jpg")
TALL_RANGED = os.path.join(ART_DIR, "gupta_cards_tall_ranged_1x4_1795723420172.jpg")
TALL_SPEARS = os.path.join(ART_DIR, "gupta_cards_tall_spears_1x2_1795723567438.jpg")
TALL_MOUNTS = os.path.join(ART_DIR, "gupta_cards_tall_mounts_1x2_1795723373781.jpg")

# (src_path, rows, cols, row, col, output_key, target_h, max_w, bot_y)
# Vanilla Attila 64x152 targets:
#   - Standard infantry (no spear rising far above head): target_h = 124, bot_y = 150 -> head top ~ 26!
#   - Tall spear/bow/whip/lance units: target_h = 144..148, bot_y = 150 -> weapon tip ~ 2..6, head ~ 24..32!
#   - War Elephant (front-3/4 with howdah): target_h = 138, bot_y = 150 -> howdah/archer top ~ 12!
SPECS = [
    # Standard upright infantry (head top ~ 24..28, boots at y=150)
    (TALL_MELEE,  1, 4, 0, 0, "gupta_royal_khadgadhara",      126, 76, 150,  0),
    (TALL_MELEE,  1, 4, 0, 1, "gupta_vira_champions",         128, 76, 150,  0),
    (TALL_MELEE,  1, 4, 0, 2, "gupta_khandadhara",            126, 76, 150,  0),
    (TALL_MELEE,  1, 4, 0, 3, "gupta_katar_infiltrators",     124, 72, 150,  0),
    # Tall weapon infantry (spear/bow/whip rises above head -> head sits at y~25..32, boots at y=150!)
    (TALL_RANGED, 1, 4, 0, 0, "gupta_dhanurdhara",            136, 76, 150,  0),
    (TALL_RANGED, 1, 4, 0, 1, "gupta_sikhardhara",            136, 76, 150,  0),
    (TALL_RANGED, 1, 4, 0, 2, "gupta_deccan_skirmishers",     144, 74, 150,  0),
    (TALL_RANGED, 1, 4, 0, 3, "gupta_urumi_skirmishers",      140, 74, 150,  0),
    (TALL_SPEARS, 1, 2, 0, 0, "gupta_gujarat_shield_bearers", 144, 74, 150,  0),
    (TALL_SPEARS, 1, 2, 0, 1, "gupta_kunta_heavy_spearmen",   144, 74, 150,  0),
    (GRID_1,      2, 3, 0, 0, "gupta_forest_levy_spearmen",   144, 82, 150, +9),
    # Tall steep front-3/4 mounts (hooves/feet at y=150!)
    (TALL_MOUNTS, 1, 2, 0, 0, "gupta_ashvarohi",              146, 78, 150,  0),
    (TALL_MOUNTS, 1, 2, 0, 1, "gupta_indian_war_elephants",   138, 76, 150,  0),
]

MARINE_SYNC = {
    "gupta_mar_coastal_boatmen.png":    "gupta_forest_levy_spearmen.png",
    "gupta_mar_dhanurdhara.png":        "gupta_dhanurdhara.png",
    "gupta_mar_saurashtra_raiders.png": "gupta_khandadhara.png",
    "gupta_mar_gujarat_boarders.png":   "gupta_gujarat_shield_bearers.png",
    "gupta_mar_sikhardhara.png":        "gupta_sikhardhara.png",
    "gupta_mar_royal_mandira.png":      "gupta_royal_khadgadhara.png",
    "gupta_mar_artillery_crew.png":     "gupta_deccan_skirmishers.png",
}


def main():
    cs = r"""
using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;

public static class GuptaUnitCardFramer {
    static int Clamp(double v, int lo, int hi) {
        int iv = (int)Math.Round(v);
        return iv < lo ? lo : (iv > hi ? hi : iv);
    }

    static bool IsWhiteBg(byte b, byte g, byte r) {
        int mx = Math.Max(r, Math.Max(g, b));
        int mn = Math.Min(r, Math.Min(g, b));
        return r >= 224 && g >= 224 && b >= 224 && (mx - mn) <= 24;
    }

    static Bitmap RemoveWhiteBgAndCrop(Bitmap cell, out double torsoCenterFracX) {
        int w = cell.Width, h = cell.Height;
        BitmapData bd = cell.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] buf = new byte[w * h * 4];
        Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
        cell.UnlockBits(bd);

        // Edge-seeded BFS flood-fill (keeps white turbans/dhotis/tusks 100% opaque!)
        byte[] vis = new byte[w * h];
        int[] qx = new int[w * h];
        int[] qy = new int[w * h];
        int qh = 0, qt = 0;

        Action<int, int> trySeed = (sx, sy) => {
            int idx = sy * w + sx;
            if (vis[idx] != 0) return;
            int o = idx * 4;
            if (IsWhiteBg(buf[o], buf[o + 1], buf[o + 2])) {
                vis[idx] = 1; qx[qt] = sx; qy[qt] = sy; qt++;
            }
        };
        for (int x = 0; x < w; x++) { trySeed(x, 0); trySeed(x, 1); trySeed(x, h - 2); trySeed(x, h - 1); }
        for (int y = 0; y < h; y++) { trySeed(0, y); trySeed(1, y); trySeed(w - 2, y); trySeed(w - 1, y); }

        int[] dx = { -1, 1, 0, 0 }, dy = { 0, 0, -1, 1 };
        while (qh < qt) {
            int cx = qx[qh], cy = qy[qh]; qh++;
            int o = (cy * w + cx) * 4;
            buf[o] = 0; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = 0;
            for (int d = 0; d < 4; d++) {
                int nx = cx + dx[d], ny = cy + dy[d];
                if (nx < 0 || nx >= w || ny < 0 || ny >= h) continue;
                int ni = ny * w + nx;
                if (vis[ni] != 0) continue;
                int no = ni * 4;
                if (IsWhiteBg(buf[no], buf[no + 1], buf[no + 2])) {
                    vis[ni] = 1; qx[qt] = nx; qy[qt] = ny; qt++;
                }
            }
        }

        // Also clear enclosed pure-white gaps inside bowstrings/legs/whip loops ONLY if bright pure white >= 246 & neutral!
        // (Safe: white turbans & dhotis have warm shading/creases < 245, pure white #FFFFFF background is >= 248!)
        for (int i = 0; i < w * h; i++) {
            int o = i * 4;
            if (buf[o + 3] == 0) continue;
            byte b = buf[o], g = buf[o + 1], r = buf[o + 2];
            int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b));
            if (r >= 246 && g >= 246 && b >= 246 && (mx - mn) <= 6) {
                buf[o] = 0; buf[o + 1] = 0; buf[o + 2] = 0; buf[o + 3] = 0;
            }
        }

        // Soften 1px anti-aliased white halo fringe
        byte[] alphaCopy = new byte[w * h];
        for (int i = 0; i < w * h; i++) alphaCopy[i] = buf[i * 4 + 3];
        for (int y = 1; y < h - 1; y++) {
            for (int x = 1; x < w - 1; x++) {
                int i = y * w + x, o = i * 4;
                if (alphaCopy[i] == 0) continue;
                byte b = buf[o], g = buf[o + 1], r = buf[o + 2];
                int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b));
                if (r > 185 && g > 185 && b > 185 && (mx - mn) < 26) {
                    if (alphaCopy[i - 1] == 0 || alphaCopy[i + 1] == 0 || alphaCopy[i - w] == 0 || alphaCopy[i + w] == 0) {
                        double lum = (r + g + b) / 3.0;
                        buf[o + 3] = (byte)Clamp((242.0 - lum) * 4.2, 0, 255);
                    }
                }
            }
        }

        // Compute tight bounding box
        int x0 = w, y0 = h, x1 = -1, y1 = -1;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                if (buf[(y * w + x) * 4 + 3] > 28) {
                    if (x < x0) x0 = x; if (x > x1) x1 = x;
                    if (y < y0) y0 = y; if (y > y1) y1 = y;
                }
            }
        }
        if (x1 < x0) { x0 = 0; y0 = 0; x1 = w - 1; y1 = h - 1; }
        int cw = x1 - x0 + 1, ch = y1 - y0 + 1;

        // Compute torso/body horizontal centroid (y in [20%..78%] of cropped figure so spears/bows don't skew center!)
        double sumX = 0, sumW = 0;
        int cyStart = y0 + (int)(ch * 0.20), cyEnd = y0 + (int)(ch * 0.78);
        for (int y = cyStart; y <= cyEnd; y++) {
            for (int x = x0; x <= x1; x++) {
                byte a = buf[(y * w + x) * 4 + 3];
                if (a > 80) { sumX += (x - x0); sumW += 1.0; }
            }
        }
        torsoCenterFracX = (sumW > 10) ? (sumX / sumW) / (double)cw : 0.5;

        Bitmap cropped = new Bitmap(cw, ch, PixelFormat.Format32bppArgb);
        BitmapData cbd = cropped.LockBits(new Rectangle(0, 0, cw, ch), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        byte[] cbuf = new byte[cw * ch * 4];
        for (int y = 0; y < ch; y++) {
            Buffer.BlockCopy(buf, ((y0 + y) * w + x0) * 4, cbuf, y * cw * 4, cw * 4);
        }
        Marshal.Copy(cbuf, 0, cbd.Scan0, cbuf.Length);
        cropped.UnlockBits(cbd);
        return cropped;
    }

    static Bitmap EnhanceCardRgb(Bitmap src) {
        int w = src.Width, h = src.Height;
        Bitmap dst = (Bitmap)src.Clone();
        BitmapData bd = dst.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
        byte[] buf = new byte[w * h * 4];
        Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
        for (int i = 0; i < w * h; i++) {
            int o = i * 4;
            if (buf[o + 3] < 4) continue;
            double b = buf[o], g = buf[o + 1], r = buf[o + 2];
            // Subtle contrast (1.07) & saturation (1.08) boost so 64x152 cards pop sharply in HUD!
            r = (r - 128.0) * 1.07 + 128.0;
            g = (g - 128.0) * 1.07 + 128.0;
            b = (b - 128.0) * 1.07 + 128.0;
            double lum = 0.299 * r + 0.587 * g + 0.114 * b;
            r = lum + (r - lum) * 1.08;
            g = lum + (g - lum) * 1.08;
            b = lum + (b - lum) * 1.08;
            buf[o]     = (byte)Clamp(b, 0, 255);
            buf[o + 1] = (byte)Clamp(g, 0, 255);
            buf[o + 2] = (byte)Clamp(r, 0, 255);
        }
        Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
        dst.UnlockBits(bd);
        return dst;
    }

    public static void BuildCard(string srcPath, int rows, int cols, int r, int c, string outPath, int targetH, int maxW, int botY, int biasX) {
        using (Bitmap grid = new Bitmap(srcPath)) {
            int pw = grid.Width / cols;
            int ph = grid.Height / rows;
            // Trim inset cleanly off any black panel divider lines
            int padX = Math.Max(8, (int)(pw * 0.025));
            int padY = Math.Max(6, (int)(ph * 0.012));
            Rectangle cellRect = new Rectangle(c * pw + padX, r * ph + padY, pw - 2 * padX, ph - 2 * padY);
            using (Bitmap cell = new Bitmap(cellRect.Width, cellRect.Height, PixelFormat.Format32bppArgb)) {
                using (Graphics g = Graphics.FromImage(cell)) {
                    g.DrawImage(grid, new Rectangle(0, 0, cell.Width, cell.Height), cellRect, GraphicsUnit.Pixel);
                }
                double torsoFracX;
                using (Bitmap cut = RemoveWhiteBgAndCrop(cell, out torsoFracX)) {
                    // HEIGHT-FIRST VANILLA FRAMING!
                    double scale = targetH / (double)cut.Height;
                    if (cut.Width * scale > maxW) {
                        scale = maxW / (double)cut.Width;
                    }
                    int nw = Math.Max(1, (int)Math.Round(cut.Width * scale));
                    int nh = Math.Max(1, (int)Math.Round(cut.Height * scale));

                    using (Bitmap resized = new Bitmap(nw, nh, PixelFormat.Format32bppArgb)) {
                        using (Graphics g = Graphics.FromImage(resized)) {
                            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                            g.SmoothingMode = SmoothingMode.HighQuality;
                            g.DrawImage(cut, 0, 0, nw, nh);
                        }
                        using (Bitmap popped = EnhanceCardRgb(resized))
                        using (Bitmap canvas = new Bitmap(64, 152, PixelFormat.Format32bppArgb)) {
                            using (Graphics g = Graphics.FromImage(canvas)) {
                                g.Clear(Color.Transparent);
                                // Center horizontally on torso/body centroid, allowing outer weapon/shield edge up to ~6px bleed like vanilla!
                                int ox = (int)Math.Round(32.0 - torsoFracX * nw) + biasX;
                                if (nw <= 64) {
                                    // Keep fully inside 64px if it fits!
                                    if (ox < 0) ox = 0;
                                    if (ox + nw > 64) ox = 64 - nw;
                                } else {
                                    // Clamp bleed cleanly so neither side loses too much
                                    int minOx = 64 - nw;
                                    if (ox < minOx) ox = minOx;
                                    if (ox > 0) ox = 0;
                                }
                                int oy = Math.Max(1, botY - nh);
                                g.DrawImage(popped, ox, oy, nw, nh);
                            }
                            canvas.Save(outPath, ImageFormat.Png);
                        }
                    }
                }
            }
        }
    }

    public static void BuildAuditSheet(string iconsDir, string vanDir, string outPng) {
        string[] guptaFiles = Directory.GetFiles(iconsDir, "gupta_*.png");
        Array.Sort(guptaFiles);
        List<string> all = new List<string>();
        if (Directory.Exists(vanDir)) {
            string[] vf = Directory.GetFiles(vanDir, "att_est_*.png");
            Array.Sort(vf);
            all.AddRange(vf);
        }
        all.AddRange(guptaFiles);

        int cols = 8;
        int rows = (all.Count + cols - 1) / cols;
        int cw = 112, ch = 196;
        using (Bitmap sheet = new Bitmap(cols * cw + 24, rows * ch + 24, PixelFormat.Format32bppArgb)) {
            using (Graphics g = Graphics.FromImage(sheet)) {
                g.Clear(Color.FromArgb(255, 24, 26, 30));
                Font fLbl = new Font("Consolas", 7.5f, FontStyle.Bold);
                Pen pBorder = new Pen(Color.FromArgb(255, 180, 140, 80), 1f);
                Pen pGuide  = new Pen(Color.FromArgb(140, 255, 220, 60), 1f);
                for (int i = 0; i < all.Count; i++) {
                    string fp = all[i];
                    string name = Path.GetFileNameWithoutExtension(fp);
                    bool isVan = name.StartsWith("att_est_");
                    string shortN = name.Replace("gupta_", "").Replace("att_est_", "VAN:");
                    if (shortN.Length > 15) shortN = shortN.Substring(0, 15);
                    int col = i % cols, row = i / cols;
                    int x0 = 12 + col * cw, y0 = 12 + row * ch;
                    int cx = x0 + 24, cy = y0 + 20;

                    using (Bitmap card = new Bitmap(fp)) {
                        // Measure opaque vertical span
                        int topY = 152, botY = -1;
                        for (int py = 0; py < card.Height; py++) {
                            for (int px = 0; px < card.Width; px++) {
                                if (card.GetPixel(px, py).A > 20) {
                                    if (py < topY) topY = py;
                                    if (py > botY) botY = py;
                                }
                            }
                        }
                        using (SolidBrush br = new SolidBrush(isVan ? Color.FromArgb(255, 194, 182, 156) : Color.FromArgb(255, 198, 186, 162))) {
                            g.FillRectangle(br, cx, cy, 64, 152);
                        }
                        g.DrawImage(card, cx, cy, 64, 152);
                        g.DrawRectangle(isVan ? Pens.Cyan : pBorder, cx, cy, 64, 152);
                        // Vanilla head-height guide line at y=28
                        g.DrawLine(pGuide, cx, cy + 28, cx + 64, cy + 28);
                        g.DrawString(shortN, fLbl, isVan ? Brushes.Cyan : Brushes.White, x0 + 4, y0 + 3);
                        bool ok = (topY <= 38 && botY >= 146);
                        g.DrawString(string.Format("top={0} bot={1}", topY, botY), fLbl, ok ? Brushes.LimeGreen : Brushes.OrangeRed, x0 + 10, cy + 155);
                    }
                }
            }
            sheet.Save(outPng, ImageFormat.Png);
        }
    }
}
"""
    calls = []
    for src, rows, cols, r, c, key, th, mw, by, bx in SPECS:
        assert os.path.exists(src), f"Missing source art: {src}"
        out_p = os.path.join(OUT_DIR, f"{key}.png")
        calls.append(f"[GuptaUnitCardFramer]::BuildCard('{src}', {rows}, {cols}, {r}, {c}, '{out_p}', {th}, {mw}, {by}, {bx})")

    ps_body = "\n".join(calls)
    ps = f"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
{ps_body}
"""
    ps_path = os.path.join(QA_DIR, "_tmp_unit_cards.ps1")
    open(ps_path, "w", encoding="utf-8").write(ps)
    try:
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path], check=True)
    finally:
        if os.path.exists(ps_path):
            os.remove(ps_path)
    for _, _, _, _, _, key, _, _, _, _ in SPECS:
        print(f"[CARD] Built full-height 64x152 RGBA -> ui/units/icons/{key}.png")

    # Sync all 7 disembarked marine unit cards!
    for dst_fn, src_fn in MARINE_SYNC.items():
        shutil.copyfile(os.path.join(OUT_DIR, src_fn), os.path.join(OUT_DIR, dst_fn))
    print(f"[CARD] Synced all {len(MARINE_SYNC)} disembarked marine cards from full-height land cards")

    # Build full audit contact sheet side-by-side with vanilla Attila reference cards!
    van_dir = os.path.join(QA_DIR, "_van_cards")
    audit_png = os.path.join(QA_DIR, "gupta_all_unit_cards_audit.png")
    ps_audit = f"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
[GuptaUnitCardFramer]::BuildAuditSheet('{OUT_DIR}', '{van_dir}', '{audit_png}')
"""
    ps_audit_path = os.path.join(QA_DIR, "_tmp_unit_cards_audit.ps1")
    open(ps_audit_path, "w", encoding="utf-8").write(ps_audit)
    try:
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_audit_path], check=True)
    finally:
        if os.path.exists(ps_audit_path):
            os.remove(ps_audit_path)
    print(f"[QA  ] Saved full unit cards audit sheet -> {audit_png}")


if __name__ == "__main__":
    main()
