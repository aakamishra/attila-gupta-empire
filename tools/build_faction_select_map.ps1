<#
.SYNOPSIS
    Generates ui\frontend ui\maps\map_att_fact_makran.png (360x301 RGBA PNG)
    highlighting Makran (Pura, Harmosia, Phra) from vanilla main_attila_lookup.tga
    over our Gupta parchment map, plus a side-by-side QA sheet against vanilla maps.
#>
$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$outPath = Join-Path $modRoot "ui\frontend ui\maps\map_att_fact_makran.png"
New-Item -ItemType Directory -Path (Split-Path -Parent $outPath) -Force | Out-Null

$cs = @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;

public static class FactionSelectMapBuilder {
    public static void BuildMakranMap(string parchmentPath, string lookupTgaPath, string outPath, string qaPath, string vanSasPath, string vanHimPath) {
        byte[] tga = File.ReadAllBytes(lookupTgaPath);
        int cmLen = BitConverter.ToUInt16(tga, 5);
        int lw = BitConverter.ToUInt16(tga, 12);
        int lh = BitConverter.ToUInt16(tga, 14);
        bool topOrigin = (tga[17] & 0x20) != 0;
        int pixOff = 18 + cmLen * 3;

        Func<int, int, byte> getReg = (x, y) => {
            if (x < 0 || x >= lw || y < 0 || y >= lh) return (byte)0;
            int ry = topOrigin ? y : (lh - 1 - y);
            return tga[pixOff + ry * lw + x];
        };
        // Exact Makran 3-region lookup IDs: Pura=73, Phra=89, Harmosia=175
        Func<byte, bool> isMakran = (v) => (v == 73 || v == 89 || v == 175);

        int puraSx = 0, puraSy = 0, puraCnt = 0;
        for (int y = 1000; y < 1400; y++) {
            for (int x = 1950; x < 2300; x++) {
                if (getReg(x, y) == 73) { puraSx += x; puraSy += y; puraCnt++; }
            }
        }
        float puraCx = puraSx / (float)puraCnt;
        float puraCy = puraSy / (float)puraCnt;

        int cropW = 864;
        int cropH = (int)Math.Round(cropW * 301.0 / 360.0); // 722
        int cropX = lw - cropW; // x=1536..2400
        int cropY = 835;        // y=835..1557

        using (var srcBmp = new Bitmap(parchmentPath))
        using (var cropBmp = new Bitmap(cropW, cropH, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(cropBmp)) {
                g.DrawImage(srcBmp, new Rectangle(0, 0, cropW, cropH), new Rectangle(cropX, cropY, cropW, cropH), GraphicsUnit.Pixel);
            }

            var rect = new Rectangle(0, 0, cropW, cropH);
            var bd = cropBmp.LockBits(rect, ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
            byte[] buf = new byte[Math.Abs(bd.Stride) * cropH];
            Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
            int stride = bd.Stride;

            bool[,] mask = new bool[cropW, cropH];
            byte[,] regId = new byte[cropW, cropH];
            for (int y = 0; y < cropH; y++) {
                for (int x = 0; x < cropW; x++) {
                    byte rv = getReg(cropX + x, cropY + y);
                    regId[x, y] = rv;
                    mask[x, y] = isMakran(rv);
                }
            }

            for (int y = 0; y < cropH; y++) {
                for (int x = 0; x < cropW; x++) {
                    if (!mask[x, y]) continue;
                    int idx = y * stride + x * 4;
                    float b = buf[idx + 0] / 255f;
                    float g = buf[idx + 1] / 255f;
                    float r = buf[idx + 2] / 255f;

                    int minDistSq = 999;
                    bool isInnerSeam = false;
                    byte me = regId[x, y];
                    for (int dy = -4; dy <= 4; dy++) {
                        int ny = y + dy;
                        for (int dx = -4; dx <= 4; dx++) {
                            int nx = x + dx;
                            bool outM = (nx < 0 || nx >= cropW || ny < 0 || ny >= cropH || !mask[nx, ny]);
                            if (outM) {
                                int d2 = dx * dx + dy * dy;
                                if (d2 < minDistSq) minDistSq = d2;
                            } else if (Math.Abs(dx) <= 1 && Math.Abs(dy) <= 1 && regId[nx, ny] != me) {
                                isInnerSeam = true;
                            }
                        }
                    }

                    if (minDistSq <= 8) {
                        buf[idx + 0] = 16;
                        buf[idx + 1] = 18;
                        buf[idx + 2] = 22;
                    } else {
                        float nr = Math.Min(1f, r * 0.88f + 0.06f);
                        float ng = Math.Min(1f, g * 0.36f);
                        float nb = Math.Min(1f, b * 0.24f);
                        if (minDistSq <= 20) {
                            nr *= 0.82f; ng *= 0.78f; nb *= 0.78f;
                        } else if (isInnerSeam) {
                            nr *= 0.78f; ng *= 0.74f; nb *= 0.74f;
                        }
                        buf[idx + 0] = (byte)Math.Max(0, Math.Min(255, (int)(nb * 255f)));
                        buf[idx + 1] = (byte)Math.Max(0, Math.Min(255, (int)(ng * 255f)));
                        buf[idx + 2] = (byte)Math.Max(0, Math.Min(255, (int)(nr * 255f)));
                    }
                }
            }

            // Subtle dark vignette matching vanilla map_att_fact_*.png
            for (int y = 0; y < cropH; y++) {
                float ny = (y / (float)cropH - 0.5f) * 2f;
                for (int x = 0; x < cropW; x++) {
                    float nx = (x / (float)cropW - 0.5f) * 2f;
                    float dist = (float)Math.Sqrt(nx * nx * 0.85f + ny * ny * 0.85f);
                    float vig = Math.Max(0.62f, Math.Min(1.0f, 1.18f - dist * dist * 0.36f));
                    int idx = y * stride + x * 4;
                    buf[idx + 0] = (byte)(buf[idx + 0] * vig);
                    buf[idx + 1] = (byte)(buf[idx + 1] * vig);
                    buf[idx + 2] = (byte)(buf[idx + 2] * vig);
                }
            }

            Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
            cropBmp.UnlockBits(bd);

            using (var finalBmp = new Bitmap(360, 301, PixelFormat.Format32bppArgb)) {
                using (var g = Graphics.FromImage(finalBmp)) {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.SmoothingMode = SmoothingMode.AntiAlias;
                    g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                    g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                    g.DrawImage(cropBmp, new Rectangle(0, 0, 360, 301));

                    float px = (puraCx - cropX) * (360f / cropW);
                    float py = (puraCy - cropY) * (301f / cropH) + 5f;

                    using (var outBrush = new SolidBrush(Color.FromArgb(255, 18, 14, 10)))
                    using (var goldBrush = new SolidBrush(Color.FromArgb(255, 245, 212, 102))) {
                        g.FillEllipse(outBrush, px - 4.2f, py - 4.2f, 8.4f, 8.4f);
                        g.FillEllipse(goldBrush, px - 2.6f, py - 2.6f, 5.2f, 5.2f);
                    }

                    string label = "PURA";
                    using (var path = new GraphicsPath())
                    using (var ff = new FontFamily("Georgia")) {
                        var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Far };
                        path.AddString(label, ff, (int)FontStyle.Bold, 17.5f, new PointF(px - 4f, py - 5f), sf);
                        using (var pen = new Pen(Color.FromArgb(255, 20, 14, 10), 4.0f) { LineJoin = LineJoin.Round })
                        using (var brush = new LinearGradientBrush(new RectangleF(px - 40, py - 26, 80, 22),
                            Color.FromArgb(255, 255, 232, 138), Color.FromArgb(255, 224, 178, 68), 90f)) {
                            g.DrawPath(pen, path);
                            g.FillPath(brush, path);
                        }
                    }
                }
                finalBmp.Save(outPath, ImageFormat.Png);

                using (var sas = new Bitmap(vanSasPath))
                using (var him = new Bitmap(vanHimPath))
                using (var qa = new Bitmap(360 * 3 + 20, 330, PixelFormat.Format32bppArgb)) {
                    using (var g = Graphics.FromImage(qa)) {
                        g.Clear(Color.FromArgb(255, 24, 24, 28));
                        g.DrawImage(sas, 0, 24, 360, 301);
                        g.DrawImage(him, 370, 24, 360, 301);
                        g.DrawImage(finalBmp, 740, 24, 360, 301);
                        using (var f = new Font("Segoe UI", 10.5f, FontStyle.Bold))
                        using (var wb = new SolidBrush(Color.White)) {
                            g.DrawString("Vanilla: Sassanid Empire", f, wb, 8, 3);
                            g.DrawString("Vanilla: Himyar", f, wb, 378, 3);
                            g.DrawString("NEW: Gupta Empire (Pura, Harmosia, Phra)", f, wb, 748, 3);
                        }
                    }
                    qa.Save(qaPath, ImageFormat.Png);
                }
            }
        }
    }
}
'@
Add-Type -TypeDefinition $cs -ReferencedAssemblies System.Drawing
[FactionSelectMapBuilder]::BuildMakranMap(
    (Join-Path $modRoot "campaign_maps\main_attila_map\main_attila_map.png"),
    (Join-Path $modRoot "work\previews\main_attila_lookup.tga"),
    $outPath,
    (Join-Path $modRoot "work\previews\makran_map_qa.png"),
    (Join-Path $modRoot "work\previews\map_att_fact_sassanid_empire.png"),
    (Join-Path $modRoot "work\previews\map_att_fact_himyar.png")
)
Write-Host "[OK] Built $outPath ($((Get-Item $outPath).Length) bytes)" -ForegroundColor Green
