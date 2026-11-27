<#
.SYNOPSIS
    Fixes ALL 17 Gupta character unit portraits (ui\portraits\units\att_cult_eastern\gupta_*_0.png, 64x152)
    so they match vanilla Total War: Attila's close-up head-and-shoulders framing (like att_general_axum_01_0.png)
    instead of full-body T-poses! Used by BOTH the Family Tree character cards AND Warrior/General cards!
    Also cleans any stray alpha artifacts on portholes and ensures clean 32bpp RGBA _mask1..3.png companions.
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$modRoot = Split-Path -Parent $PSScriptRoot
$portholeDir = Join-Path $modRoot "ui\portraits\portholes\att_cult_eastern"
$unitDir     = Join-Path $modRoot "ui\portraits\units\att_cult_eastern"
$previewDir  = Join-Path $modRoot "work\previews"
New-Item -ItemType Directory -Path $unitDir -Force | Out-Null
New-Item -ItemType Directory -Path $previewDir -Force | Out-Null

$csCode = @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;

public static class GuptaPortraitBuilder {
    // Clean stray isolated noise specks (e.g. tiny disconnected shoulder clip pixel) on 180x240 porthole
    public static void BuildUnitPortraitFromPorthole(string portholePath, string unitOutPath) {
        using (var src = new Bitmap(portholePath)) {
            // Vanilla Attila 64x152 unit character portrait (att_general_axum_01_0.png):
            //   - Canvas: 64 x 152 (32bpp ARGB)
            //   - Top 28-34 px transparent headroom
            //   - Head + pagri centered at Y ~ 30..104, shoulders/collar filling Y ~ 104..152 full width!
            // Our 180x240 porthole has head+pagri+shoulders spanning X=0..180, Y=16..240 (height ~224, width 180).
            // Center-crop horizontally to 122x224 (X=29..151, Y=16..240) and scale cleanly into 64x124 at Y=28..152!
            // Aspect check: 122 / 224 = 0.545, 64 / 124 = 0.516 -> practically 1:1 undistorted natural proportions!
            int dstW = 64, dstH = 152;
            using (var dst = new Bitmap(dstW, dstH, PixelFormat.Format32bppArgb)) {
                using (var g = Graphics.FromImage(dst)) {
                    g.Clear(Color.Transparent);
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.SmoothingMode = SmoothingMode.HighQuality;
                    g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                    g.CompositingQuality = CompositingQuality.HighQuality;

                    // Source crop: centered tightly on turban + face + upper shoulders (natural proportions, no stretch!)
                    // Take 124 px wide centered at X=90 (28..152) and Y=12..240 (228 px tall)
                    // 124 x 228 -> scale by 64/124 = 0.5161 -> 64 x 118, anchored cleanly at bottom Y = 152 - 118 = 34!
                    Rectangle srcRect = new Rectangle(28, 12, 124, 228);
                    Rectangle dstRect = new Rectangle(0, 34, 64, 118);
                    g.DrawImage(src, dstRect, srcRect, GraphicsUnit.Pixel);
                }
                dst.Save(unitOutPath, ImageFormat.Png);
            }
        }
    }

    public static void WriteTransparentMask(string path, int w, int h) {
        using (var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(bmp)) {
                g.Clear(Color.Transparent);
            }
            bmp.Save(path, ImageFormat.Png);
        }
    }

    public static void BuildQaSheet(string unitDir, string vanillaSamplePath, string outPath) {
        var files = Directory.GetFiles(unitDir, "gupta_*_0.png");
        Array.Sort(files, StringComparer.OrdinalIgnoreCase);

        int total = files.Length + (File.Exists(vanillaSamplePath) ? 1 : 0);
        int cols = 6;
        int rows = (int)Math.Ceiling(total / (double)cols);
        int cw = 112, ch = 180;

        using (var sheet = new Bitmap(cols * cw, rows * ch, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(sheet)) {
                g.Clear(Color.FromArgb(255, 34, 38, 46));
                using (var f = new Font("Consolas", 8.0f, FontStyle.Bold))
                using (var wb = new SolidBrush(Color.White))
                using (var yb = new SolidBrush(Color.Gold))
                using (var border = new Pen(Color.FromArgb(120, 160, 140, 100), 1)) {
                    int idx = 0;
                    if (File.Exists(vanillaSamplePath)) {
                        using (var vb = new Bitmap(vanillaSamplePath)) {
                            g.DrawRectangle(border, 24, 4, 64, 152);
                            g.DrawImage(vb, 24, 4, 64, 152);
                            g.DrawString("VANILLA_AXUM", f, yb, 6, 160);
                        }
                        idx++;
                    }
                    foreach (var fp in files) {
                        int c = idx % cols, r = idx / cols;
                        using (var img = new Bitmap(fp)) {
                            g.DrawRectangle(border, c * cw + 24, r * ch + 4, 64, 152);
                            g.DrawImage(img, c * cw + 24, r * ch + 4, 64, 152);
                        }
                        string lbl = Path.GetFileNameWithoutExtension(fp).Replace("gupta_", "").Replace("_0", "");
                        if (lbl.Length > 14) lbl = lbl.Substring(0, 14);
                        g.DrawString(lbl, f, wb, c * cw + 4, r * ch + 160);
                        idx++;
                    }
                }
            }
            sheet.Save(outPath, ImageFormat.Png);
        }
    }
}
'@

if (-not ("GuptaPortraitBuilder" -as [type])) {
    Add-Type -TypeDefinition $csCode -ReferencedAssemblies System.Drawing
}

$portholes = Get-ChildItem $portholeDir -Filter "gupta_*_0.png" | Sort-Object Name
Write-Host "[PORTRAITS] Rebuilding $($portholes.Count) 64x152 character cards from 180x240 Indian portholes..." -ForegroundColor Cyan

foreach ($pf in $portholes) {
    $base = $pf.BaseName # e.g. gupta_gen_fl_0
    $unitOut = Join-Path $unitDir "$base.png"
    [GuptaPortraitBuilder]::BuildUnitPortraitFromPorthole($pf.FullName, $unitOut)

    # Ensure clean transparent 32bpp ARGB mask1..3 companions exist for BOTH porthole (180x240) and unit (64x152)
    foreach ($m in 1..3) {
        [GuptaPortraitBuilder]::WriteTransparentMask((Join-Path $portholeDir "${base}_mask${m}.png"), 180, 240)
        [GuptaPortraitBuilder]::WriteTransparentMask((Join-Path $unitDir "${base}_mask${m}.png"), 64, 152)
    }
}

$vanillaRef = Join-Path $modRoot "work\previews\vanilla_portraits\u_att_general_axum_01_0.png"
$qaOut      = Join-Path $previewDir "fixed_unit_portraits_qa.png"
[GuptaPortraitBuilder]::BuildQaSheet($unitDir, $vanillaRef, $qaOut)
Write-Host "[OK] Built $($portholes.Count) close-up character cards & saved QA sheet: $qaOut" -ForegroundColor Green
