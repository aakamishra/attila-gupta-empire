<#
.SYNOPSIS
    Slices gupta_indian_women_3x2_1795747062648.jpg into 6 alpha-keyed 180x240 porthole PNGs
    and 64x152 unit/family-tree PNGs (+ neutral masks _mask1..3.png) for gupta_wife_01..06,
    copies numbered variants (_0.._5), and builds a visual QA contact sheet!
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$ModRoot = Split-Path -Parent $PSScriptRoot
$SrcImg  = "C:\Users\aakam\.gemini\antigravity-cli\brain\27c6578d-2456-4b90-a86e-c23af3bb21d2\gupta_indian_women_3x2_1795747062648.jpg"
$WorkSrc = Join-Path $ModRoot "work\previews\gupta_indian_women_3x2.jpg"
$PortDir = Join-Path $ModRoot "ui\portraits\portholes\att_cult_eastern"
$UnitDir = Join-Path $ModRoot "ui\portraits\units\att_cult_eastern"
$QaOut   = Join-Path $ModRoot "work\previews\gupta_indian_women_qa.png"

Copy-Item $SrcImg $WorkSrc -Force
New-Item -ItemType Directory -Path $PortDir -Force | Out-Null
New-Item -ItemType Directory -Path $UnitDir -Force | Out-Null

# Compile tiny C# helper for fast border flood-fill white background removal + soft anti-aliased edge feathering
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

public static class WifePortraitSlicer {
    public static Bitmap RemoveWhiteBgAndCrop(Bitmap cell) {
        int w = cell.Width, h = cell.Height;
        bool[,] bg = new bool[w, h];
        var q = new Queue<int>();

        Func<Color, bool> isWhiteish = (c) => (c.R > 234 && c.G > 234 && c.B > 234 && Math.Max(c.R, Math.Max(c.G, c.B)) - Math.Min(c.R, Math.Min(c.G, c.B)) < 18);

        for (int x = 0; x < w; x++) {
            if (isWhiteish(cell.GetPixel(x, 0)))     { bg[x, 0] = true;     q.Enqueue(x); }
            if (isWhiteish(cell.GetPixel(x, h - 1))) { bg[x, h - 1] = true; q.Enqueue((h - 1) * w + x); }
        }
        for (int y = 0; y < h; y++) {
            if (isWhiteish(cell.GetPixel(0, y)))     { bg[0, y] = true;     q.Enqueue(y * w); }
            if (isWhiteish(cell.GetPixel(w - 1, y))) { bg[w - 1, y] = true; q.Enqueue(y * w + (w - 1)); }
        }

        int[] dx = {1, -1, 0, 0};
        int[] dy = {0, 0, 1, -1};
        while (q.Count > 0) {
            int p = q.Dequeue();
            int cx = p % w, cy = p / w;
            for (int d = 0; d < 4; d++) {
                int nx = cx + dx[d], ny = cy + dy[d];
                if (nx >= 0 && nx < w && ny >= 0 && ny < h && !bg[nx, ny]) {
                    Color c = cell.GetPixel(nx, ny);
                    int lum = (c.R + c.G + c.B) / 3;
                    int sat = Math.Max(c.R, Math.Max(c.G, c.B)) - Math.Min(c.R, Math.Min(c.G, c.B));
                    if (lum > 224 && sat < 24) {
                        bg[nx, ny] = true;
                        q.Enqueue(ny * w + nx);
                    }
                }
            }
        }

        // Build RGBA image with soft 1-2px anti-aliased fringe decontamination (no white halo!)
        var rgba = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        int minX = w, maxX = 0, minY = h, maxY = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                Color c = cell.GetPixel(x, y);
                if (bg[x, y]) {
                    rgba.SetPixel(x, y, Color.FromArgb(0, 0, 0, 0));
                } else {
                    int bgNbrs = 0;
                    for (int oy = -1; oy <= 1; oy++) {
                        for (int ox = -1; ox <= 1; ox++) {
                            int nx = x + ox, ny = y + oy;
                            if (nx >= 0 && nx < w && ny >= 0 && ny < h && bg[nx, ny]) bgNbrs++;
                        }
                    }
                    int alpha = 255;
                    int r = c.R, g = c.G, b = c.B;
                    if (bgNbrs > 0) {
                        int lum = (r + g + b) / 3;
                        if (lum > 185) {
                            alpha = Math.Max(40, 255 - (lum - 175) * 3);
                            // decontaminate white fringe slightly
                            r = (int)(r * 0.85); g = (int)(g * 0.85); b = (int)(b * 0.85);
                        } else if (bgNbrs >= 3) {
                            alpha = 185;
                        }
                    }
                    rgba.SetPixel(x, y, Color.FromArgb(alpha, r, g, b));
                    if (alpha > 80) {
                        if (x < minX) minX = x;
                        if (x > maxX) maxX = x;
                        if (y < minY) minY = y;
                        if (y > maxY) maxY = y;
                    }
                }
            }
        }
        if (maxX <= minX || maxY <= minY) return rgba;
        var crop = new Rectangle(minX, minY, maxX - minX + 1, maxY - minY + 1);
        var trimmed = rgba.Clone(crop, PixelFormat.Format32bppArgb);
        rgba.Dispose();
        return trimmed;
    }

    public static Bitmap FrameToCanvas(Bitmap fg, int dstW, int dstH, float topMarginFrac, float fillHeightFrac) {
        var outBmp = new Bitmap(dstW, dstH, PixelFormat.Format32bppArgb);
        using (var g = Graphics.FromImage(outBmp)) {
            g.Clear(Color.FromArgb(0, 0, 0, 0));
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.SmoothingMode     = SmoothingMode.HighQuality;
            g.PixelOffsetMode   = PixelOffsetMode.HighQuality;

            // Scale so figure fills target height & anchors cleanly to bottom edge (exact Attila bust framing!)
            float targetH = dstH * fillHeightFrac;
            float scale   = targetH / (float)fg.Height;
            // Ensure width covers nicely without clipping face (allow slight shoulder bleed if wider than canvas)
            float drawW = fg.Width * scale;
            float drawH = fg.Height * scale;
            if (drawW > dstW * 1.18f) {
                scale = (dstW * 1.18f) / (float)fg.Width;
                drawW = fg.Width * scale;
                drawH = fg.Height * scale;
            }
            float drawX = (dstW - drawW) / 2.0f;
            float drawY = dstH - drawH;
            if (drawY < dstH * topMarginFrac) drawY = dstH * topMarginFrac;
            g.DrawImage(fg, drawX, drawY, drawW, drawH);
        }
        return outBmp;
    }

    public static Bitmap MakeNeutralMask(int dstW, int dstH) {
        // Solid transparent black mask so Attila does not overwrite silk sari colors with monochrome faction tint!
        var m = new Bitmap(dstW, dstH, PixelFormat.Format32bppArgb);
        using (var g = Graphics.FromImage(m)) {
            g.Clear(Color.FromArgb(0, 0, 0, 0));
        }
        return m;
    }
}
"@

$sheet = [System.Drawing.Bitmap]::FromFile($WorkSrc)
$cw = [int]($sheet.Width / 3)
$ch = [int]($sheet.Height / 2)

$maskPort = [WifePortraitSlicer]::MakeNeutralMask(180, 240)
$maskUnit = [WifePortraitSlicer]::MakeNeutralMask(64, 152)

$qa = New-Object System.Drawing.Bitmap((180 * 6 + 14 * 7), (240 + 48), [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$qg = [System.Drawing.Graphics]::FromImage($qa)
$qg.Clear([System.Drawing.Color]::FromArgb(34, 24, 20))
$qfont = New-Object System.Drawing.Font("Segoe UI", 11, [System.Drawing.FontStyle]::Bold)
$qbrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 220, 140))

try {
    for ($idx = 0; $idx -lt 6; $idx++) {
        $col = $idx % 3
        $row = [int][Math]::Floor($idx / 3)
        # Small 4px inward margin to avoid touching neighbor cells
        $rect = New-Object System.Drawing.Rectangle(($col * $cw + 4), ($row * $ch + 4), ($cw - 8), ($ch - 8))
        $cell = $sheet.Clone($rect, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
        $fg   = [WifePortraitSlicer]::RemoveWhiteBgAndCrop($cell)
        $cell.Dispose()

        $pBmp = [WifePortraitSlicer]::FrameToCanvas($fg, 180, 240, 0.04, 0.96)
        $uBmp = [WifePortraitSlicer]::FrameToCanvas($fg, 64, 152, 0.08, 0.88)
        $fg.Dispose()

        $stem = "gupta_wife_{0:D2}" -f ($idx + 1)
        for ($v = 0; $v -le 5; $v++) {
            $pBmp.Save((Join-Path $PortDir "${stem}_${v}.png"), [System.Drawing.Imaging.ImageFormat]::Png)
            $uBmp.Save((Join-Path $UnitDir "${stem}_${v}.png"), [System.Drawing.Imaging.ImageFormat]::Png)
            for ($m = 1; $m -le 3; $m++) {
                $maskPort.Save((Join-Path $PortDir "${stem}_${v}_mask${m}.png"), [System.Drawing.Imaging.ImageFormat]::Png)
                $maskUnit.Save((Join-Path $UnitDir "${stem}_${v}_mask${m}.png"), [System.Drawing.Imaging.ImageFormat]::Png)
            }
        }

        # Draw onto QA contact sheet
        $qx = 14 + $idx * (180 + 14)
        $qg.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(62, 46, 38))), $qx, 12, 180, 240)
        $qg.DrawImage($pBmp, $qx, 12, 180, 240)
        $qg.DrawString($stem, $qfont, $qbrush, ($qx + 38), 258)

        $pBmp.Dispose()
        $uBmp.Dispose()
        Write-Host "[WIFE] Built ${stem}_0..5 (180x240 porthole + 64x152 unit + masks)"
    }
    $qa.Save($QaOut, [System.Drawing.Imaging.ImageFormat]::Png)
    Write-Host "[QA  ] Saved Indian Noblewomen QA sheet -> $QaOut"
}
finally {
    $qfont.Dispose(); $qbrush.Dispose(); $qg.Dispose(); $qa.Dispose()
    $maskPort.Dispose(); $maskUnit.Dispose(); $sheet.Dispose()
}
