<#
.SYNOPSIS
    Phase 4 Visual Polish Processor:
      1. Gupta Garuda Faction Flags: ui/flags/makran/mon_256, mon_64, mon_24 (.png + DXT5 mipmapped .dds)
      2. Hinduism Religion Icon: 24x24 RGBA PNG in ui/campaign ui/religion_icons/ & ui/skins/default/
      3. 5 Hindu Temple Building Icons: 108x76 (.png) & 220x155 (_large.png) in ui/buildings/icons/
      4. Campaign Parchment Map & Minimap ("GUPTA HEARTLAND"):
         campaign_maps/main_attila_map/main_attila_map.png (2400x1702)
         campaign_maps/main_attila_map/main_attila_map_minimap.png & .tga (524x372)
      5. Contact-sheet QA preview: work/previews/phase4_ui_qa.png
#>
param(
    [string]$ArtifactDir = "C:\Users\aakam\.gemini\antigravity-cli\brain\27c6578d-2456-4b90-a86e-c23af3bb21d2"
)
$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot

$csharp = @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public static class Phase4ArtProcessor {
    // -------------------------------------------------------------------------
    // 1. Clean DXT5 (BC3) Encoder + Full Mipmap DDS Writer (matches Attila specs!)
    // -------------------------------------------------------------------------
    private static ushort ToRgb565(int r, int g, int b) {
        return (ushort)(((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3));
    }

    private static void DecodeRgb565(ushort c, out int r, out int g, out int b) {
        r = ((c >> 11) & 31) * 255 / 31;
        g = ((c >> 5) & 63) * 255 / 63;
        b = (c & 31) * 255 / 31;
    }

    private static byte[] EncodeDxt5Mip(Bitmap bmp) {
        int w = bmp.Width, h = bmp.Height;
        var bd = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] px = new byte[Math.Abs(bd.Stride) * h];
        Marshal.Copy(bd.Scan0, px, 0, px.Length);
        int stride = bd.Stride;
        bmp.UnlockBits(bd);

        int bxCount = Math.Max(1, (w + 3) / 4);
        int byCount = Math.Max(1, (h + 3) / 4);
        byte[] outBytes = new byte[bxCount * byCount * 16];
        int outPos = 0;

        byte[] br = new byte[16], bg = new byte[16], bb = new byte[16], ba = new byte[16];
        for (int by = 0; by < byCount; by++) {
            for (int bx = 0; bx < bxCount; bx++) {
                byte minA = 255, maxA = 0;
                int minL = int.MaxValue, maxL = int.MinValue;
                int minIdx = 0, maxIdx = 0;

                for (int py = 0; py < 4; py++) {
                    int sy = Math.Min(h - 1, by * 4 + py);
                    for (int pxX = 0; pxX < 4; pxX++) {
                        int sx = Math.Min(w - 1, bx * 4 + pxX);
                        int off = sy * stride + sx * 4;
                        int k = py * 4 + pxX;
                        bb[k] = px[off]; bg[k] = px[off + 1]; br[k] = px[off + 2]; ba[k] = px[off + 3];
                        if (ba[k] < minA) minA = ba[k];
                        if (ba[k] > maxA) maxA = ba[k];
                        int lum = br[k] * 30 + bg[k] * 59 + bb[k] * 11;
                        if (ba[k] > 8) {
                            if (lum < minL) { minL = lum; minIdx = k; }
                            if (lum > maxL) { maxL = lum; maxIdx = k; }
                        }
                    }
                }

                // --- Alpha block (8 bytes): 8-level interpolation (a0 > a1) ---
                byte a0 = maxA, a1 = minA;
                if (a0 == a1) {
                    outBytes[outPos++] = a0;
                    outBytes[outPos++] = a1;
                    for (int i = 0; i < 6; i++) outBytes[outPos++] = 0;
                } else {
                    int[] palA = new int[8];
                    palA[0] = a0; palA[1] = a1;
                    for (int i = 1; i <= 6; i++) palA[i + 1] = ((7 - i) * a0 + i * a1) / 7;
                    ulong aBits = 0;
                    for (int k = 0; k < 16; k++) {
                        int best = 0, bestD = int.MaxValue;
                        for (int p = 0; p < 8; p++) {
                            int d = Math.Abs(ba[k] - palA[p]);
                            if (d < bestD) { bestD = d; best = p; }
                        }
                        aBits |= ((ulong)best) << (k * 3);
                    }
                    outBytes[outPos++] = a0;
                    outBytes[outPos++] = a1;
                    for (int i = 0; i < 6; i++) outBytes[outPos++] = (byte)((aBits >> (i * 8)) & 0xFF);
                }

                // --- Color block (8 bytes): 4-color DXT1 interpolation (c0 >= c1) ---
                if (minL == int.MaxValue) { minIdx = 0; maxIdx = 0; }
                ushort c0 = ToRgb565(br[maxIdx], bg[maxIdx], bb[maxIdx]);
                ushort c1 = ToRgb565(br[minIdx], bg[minIdx], bb[minIdx]);
                if (c0 < c1) { ushort tmp = c0; c0 = c1; c1 = tmp; }
                if (c0 == c1) {
                    outBytes[outPos++] = (byte)(c0 & 0xFF); outBytes[outPos++] = (byte)(c0 >> 8);
                    outBytes[outPos++] = (byte)(c1 & 0xFF); outBytes[outPos++] = (byte)(c1 >> 8);
                    for (int i = 0; i < 4; i++) outBytes[outPos++] = 0;
                } else {
                    int r0, g0, b0, r1, g1, b1;
                    DecodeRgb565(c0, out r0, out g0, out b0);
                    DecodeRgb565(c1, out r1, out g1, out b1);
                    int[] pr = { r0, r1, (2 * r0 + r1) / 3, (r0 + 2 * r1) / 3 };
                    int[] pg = { g0, g1, (2 * g0 + g1) / 3, (g0 + 2 * g1) / 3 };
                    int[] pb = { b0, b1, (2 * b0 + b1) / 3, (b0 + 2 * b1) / 3 };
                    uint cBits = 0;
                    for (int k = 0; k < 16; k++) {
                        int best = 0, bestD = int.MaxValue;
                        for (int p = 0; p < 4; p++) {
                            int dr = br[k] - pr[p], dg = bg[k] - pg[p], db = bb[k] - pb[p];
                            int d = dr * dr + dg * dg + db * db;
                            if (d < bestD) { bestD = d; best = p; }
                        }
                        cBits |= ((uint)best) << (k * 2);
                    }
                    outBytes[outPos++] = (byte)(c0 & 0xFF); outBytes[outPos++] = (byte)(c0 >> 8);
                    outBytes[outPos++] = (byte)(c1 & 0xFF); outBytes[outPos++] = (byte)(c1 >> 8);
                    outBytes[outPos++] = (byte)(cBits & 0xFF);
                    outBytes[outPos++] = (byte)((cBits >> 8) & 0xFF);
                    outBytes[outPos++] = (byte)((cBits >> 16) & 0xFF);
                    outBytes[outPos++] = (byte)((cBits >> 24) & 0xFF);
                }
            }
        }
        return outBytes;
    }

    private static Bitmap ResizeHighQuality(Bitmap src, int w, int h) {
        var dst = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        using (var g = Graphics.FromImage(dst)) {
            g.CompositingMode = CompositingMode.SourceCopy;
            g.CompositingQuality = CompositingQuality.HighQuality;
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.SmoothingMode = SmoothingMode.HighQuality;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            using (var ia = new ImageAttributes()) {
                ia.SetWrapMode(WrapMode.TileFlipXY);
                g.DrawImage(src, new Rectangle(0, 0, w, h), 0, 0, src.Width, src.Height, GraphicsUnit.Pixel, ia);
            }
        }
        return dst;
    }

    public static void WriteDxt5Dds(Bitmap src, string outPath, int mipCount) {
        using (var fs = File.Create(outPath))
        using (var bw = new BinaryWriter(fs)) {
            bw.Write(System.Text.Encoding.ASCII.GetBytes("DDS "));
            bw.Write(124); // dwSize
            bw.Write(0x000A1007); // CAPS | HEIGHT | WIDTH | PIXELFORMAT | MIPMAPCOUNT | LINEARSIZE
            bw.Write(src.Height);
            bw.Write(src.Width);
            bw.Write(Math.Max(1, (src.Width + 3) / 4) * Math.Max(1, (src.Height + 3) / 4) * 16);
            bw.Write(0); // depth
            bw.Write(mipCount);
            for (int i = 0; i < 11; i++) bw.Write(0);
            // DDS_PIXELFORMAT (32 bytes)
            bw.Write(32);
            bw.Write(0x00000004); // DDPF_FOURCC
            bw.Write(System.Text.Encoding.ASCII.GetBytes("DXT5"));
            bw.Write(0); bw.Write(0); bw.Write(0); bw.Write(0); bw.Write(0);
            // Caps
            bw.Write(0x00401008); // COMPLEX | MIPMAP | TEXTURE
            bw.Write(0); bw.Write(0); bw.Write(0); bw.Write(0);

            int mw = src.Width, mh = src.Height;
            for (int m = 0; m < mipCount; m++) {
                using (var mipBmp = (m == 0) ? (Bitmap)src.Clone() : ResizeHighQuality(src, mw, mh)) {
                    byte[] enc = EncodeDxt5Mip(mipBmp);
                    bw.Write(enc);
                }
                mw = Math.Max(1, mw / 2);
                mh = Math.Max(1, mh / 2);
            }
        }
    }

    // -------------------------------------------------------------------------
    // 2. Gupta Circular Medallion Flag Generator (mon_256, mon_64, mon_24)
    // -------------------------------------------------------------------------
    public static void BuildFlags(string rawFlagPath, string outFlagDir) {
        Directory.CreateDirectory(outFlagDir);
        using (var raw = (Bitmap)Image.FromFile(rawFlagPath)) {
            // Find circular bounding box of non-black medallion pixels
            int w = raw.Width, h = raw.Height;
            int minX = w, minY = h, maxX = 0, maxY = 0;
            for (int y = 0; y < h; y += 2) {
                for (int x = 0; x < w; x += 2) {
                    var c = raw.GetPixel(x, y);
                    if (c.R + c.G + c.B > 36) {
                        if (x < minX) minX = x; if (x > maxX) maxX = x;
                        if (y < minY) minY = y; if (y > maxY) maxY = y;
                    }
                }
            }
            int cw = Math.Max(16, maxX - minX + 1);
            int ch = Math.Max(16, maxY - minY + 1);
            int side = Math.Max(cw, ch);
            int cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
            var cropRect = new Rectangle(Math.Max(0, cx - side / 2), Math.Max(0, cy - side / 2),
                                         Math.Min(w, side), Math.Min(h, side));

            using (var cropped = new Bitmap(512, 512, PixelFormat.Format32bppArgb)) {
                using (var g = Graphics.FromImage(cropped)) {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.SmoothingMode = SmoothingMode.HighQuality;
                    g.DrawImage(raw, new Rectangle(0, 0, 512, 512), cropRect, GraphicsUnit.Pixel);
                }
                // Apply crisp anti-aliased circular alpha mask (radius = 254.0, feather = 2.0)
                float mid = 255.5f, rMax = 253.5f;
                for (int y = 0; y < 512; y++) {
                    for (int x = 0; x < 512; x++) {
                        float dx = x - mid, dy = y - mid;
                        float dist = (float)Math.Sqrt(dx * dx + dy * dy);
                        var c = cropped.GetPixel(x, y);
                        int a = 255;
                        if (dist > rMax) a = 0;
                        else if (dist > rMax - 2.5f) a = (int)Math.Max(0, Math.Min(255, (rMax - dist) / 2.5f * 255f));
                        // Also cut pure black outer specks right outside rim
                        if (dist > rMax - 8f && (c.R + c.G + c.B) < 28) a = 0;
                        cropped.SetPixel(x, y, Color.FromArgb(a, c.R, c.G, c.B));
                    }
                }

                int[][] specs = new int[][] { new[] {256, 9}, new[] {64, 7}, new[] {24, 5} };
                foreach (var sp in specs) {
                    int sz = sp[0], mips = sp[1];
                    using (var resized = ResizeHighQuality(cropped, sz, sz)) {
                        resized.Save(Path.Combine(outFlagDir, "mon_" + sz + ".png"), ImageFormat.Png);
                        WriteDxt5Dds(resized, Path.Combine(outFlagDir, "mon_" + sz + ".dds"), mips);
                    }
                }
            }
        }
    }

    // -------------------------------------------------------------------------
    // 3. Hinduism Religion Icon (24x24 RGBA on transparent background)
    // -------------------------------------------------------------------------
    public static void BuildReligionIcon(string rawPath, string outPath1, string outPath2) {
        Directory.CreateDirectory(Path.GetDirectoryName(outPath1));
        Directory.CreateDirectory(Path.GetDirectoryName(outPath2));
        using (var raw = (Bitmap)Image.FromFile(rawPath)) {
            int w = raw.Width, h = raw.Height;
            int minX = w, minY = h, maxX = 0, maxY = 0;
            for (int y = 0; y < h; y += 2) {
                for (int x = 0; x < w; x += 2) {
                    var c = raw.GetPixel(x, y);
                    if (c.R + c.G + c.B > 60) {
                        if (x < minX) minX = x; if (x > maxX) maxX = x;
                        if (y < minY) minY = y; if (y > maxY) maxY = y;
                    }
                }
            }
            int side = Math.Max(maxX - minX + 1, maxY - minY + 1);
            int pad = (int)(side * 0.04);
            int cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
            int half = side / 2 + pad;
            var rect = new Rectangle(Math.Max(0, cx - half), Math.Max(0, cy - half),
                                     Math.Min(w, half * 2), Math.Min(h, half * 2));

            using (var hi = new Bitmap(192, 192, PixelFormat.Format32bppArgb)) {
                using (var g = Graphics.FromImage(hi)) {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.DrawImage(raw, new Rectangle(0, 0, 192, 192), rect, GraphicsUnit.Pixel);
                }
                for (int y = 0; y < 192; y++) {
                    for (int x = 0; x < 192; x++) {
                        var c = hi.GetPixel(x, y);
                        float lum = (c.R * 0.30f + c.G * 0.59f + c.B * 0.11f) / 255f;
                        // Boost contrast so thin Om strokes stay crisp at 24x24
                        float a = Math.Min(1f, Math.Max(0f, (lum - 0.10f) * 1.45f));
                        hi.SetPixel(x, y, Color.FromArgb((int)(a * 255), 232, 224, 210));
                    }
                }
                using (var icon24 = ResizeHighQuality(hi, 24, 24)) {
                    icon24.Save(outPath1, ImageFormat.Png);
                    icon24.Save(outPath2, ImageFormat.Png);
                }
            }
        }
    }

    // -------------------------------------------------------------------------
    // 4. Temple Building Icon Resizer (108x76 & 220x155 RGBA + Attila vignette)
    // -------------------------------------------------------------------------
    public static void BuildTempleIcon(string rawPath, string outSmall, string outLarge) {
        Directory.CreateDirectory(Path.GetDirectoryName(outSmall));
        using (var raw = (Bitmap)Image.FromFile(rawPath)) {
            // Center-crop to exact 220:155 (~1.419) aspect ratio
            float targetAsp = 220f / 155f;
            float srcAsp = raw.Width / (float)raw.Height;
            Rectangle crop;
            if (srcAsp > targetAsp) {
                int nw = (int)(raw.Height * targetAsp);
                crop = new Rectangle((raw.Width - nw) / 2, 0, nw, raw.Height);
            } else {
                int nh = (int)(raw.Width / targetAsp);
                crop = new Rectangle(0, (raw.Height - nh) / 2, raw.Width, nh);
            }

            using (var lg = new Bitmap(220, 155, PixelFormat.Format32bppArgb)) {
                using (var g = Graphics.FromImage(lg)) {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.SmoothingMode = SmoothingMode.HighQuality;
                    g.DrawImage(raw, new Rectangle(0, 0, 220, 155), crop, GraphicsUnit.Pixel);
                }
                // Subtle Attila dark corner vignette
                for (int y = 0; y < 155; y++) {
                    float ny = (y / 154f - 0.5f) * 2f;
                    for (int x = 0; x < 220; x++) {
                        float nx = (x / 219f - 0.5f) * 2f;
                        float r2 = nx * nx + ny * ny;
                        float vig = Math.Max(0.45f, 1f - Math.Max(0f, r2 - 0.65f) * 0.38f);
                        var c = lg.GetPixel(x, y);
                        lg.SetPixel(x, y, Color.FromArgb(255, (int)(c.R * vig), (int)(c.G * vig), (int)(c.B * vig)));
                    }
                }
                lg.Save(outLarge, ImageFormat.Png);
                using (var sm = ResizeHighQuality(lg, 108, 76)) {
                    sm.Save(outSmall, ImageFormat.Png);
                }
            }
        }
    }

    // -------------------------------------------------------------------------
    // 5. Campaign Parchment Map & Minimap ("GUPTA HEARTLAND" Saffron Wash)
    // -------------------------------------------------------------------------
    private static float GetEastBorderX(float yFrac) {
        // Exact playable eastern border east of Aria/Phra/Pura measured on map_grid_east.png
        float[][] pts = new float[][] {
            new[] {0.50f, 0.910f},
            new[] {0.55f, 0.928f},
            new[] {0.60f, 0.925f},
            new[] {0.65f, 0.916f},
            new[] {0.70f, 0.909f},
            new[] {0.76f, 0.904f},
            new[] {0.85f, 0.904f}
        };
        if (yFrac <= pts[0][0]) return pts[0][1];
        for (int i = 0; i < pts.Length - 1; i++) {
            if (yFrac <= pts[i + 1][0]) {
                float t = (yFrac - pts[i][0]) / (pts[i + 1][0] - pts[i][0]);
                return pts[i][1] + t * (pts[i + 1][1] - pts[i][1]);
            }
        }
        return pts[pts.Length - 1][1];
    }

    private static Bitmap PaintGuptaHeartland(Bitmap src, bool isLargeMap) {
        int w = src.Width, h = src.Height;
        var dst = new Bitmap(w, h, isLargeMap ? PixelFormat.Format32bppArgb : PixelFormat.Format24bppRgb);
        using (var g = Graphics.FromImage(dst)) g.DrawImage(src, 0, 0, w, h);

        int yStart = (int)(h * 0.515f);
        int yEnd   = (int)(h * 0.845f);
        int xMin   = (int)(w * 0.900f);

        // Lock bits for super-fast pixel-accurate land-only multiply saffron wash
        var bd = dst.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
        byte[] buf = new byte[Math.Abs(bd.Stride) * h];
        Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
        int stride = bd.Stride;

        for (int y = yStart; y < yEnd; y++) {
            float yf = y / (float)h;
            float borderX = GetEastBorderX(yf) * w;
            // Soft northern fade between y=51.5%..55.5% so it blends organically into the steppe
            float northFade = Math.Min(1f, Math.Max(0f, (yf - 0.515f) / 0.045f));

            for (int x = xMin; x < w; x++) {
                float dist = x - borderX;
                if (dist < 0f) continue;

                int off = y * stride + x * 4;
                int b = buf[off], gCol = buf[off + 1], r = buf[off + 2];
                // Detect Arabian Sea water pixels (blue-grey: R - B < 14 and low warmth) -> skip sea!
                if ((r - b) < 16 && (gCol - b) < 14) continue;
                // Skip dark coastline ink border pixels so coasts remain razor sharp
                if (r < 95 && gCol < 85 && b < 75) continue;

                float edgeFade = Math.Min(1f, dist / (w * 0.008f));
                float alpha = 0.44f * northFade * edgeFade;

                // Multiply-blend warm antique Gupta burnt saffron (#D86814) over parchment
                float tr = r * 1.04f * (1f - alpha) + (r * 0.96f + 42f) * alpha;
                float tg = gCol * (1f - alpha) + (gCol * 0.62f + 8f) * alpha;
                float tb = b * (1f - alpha) + (b * 0.30f) * alpha;

                buf[off]     = (byte)Math.Min(255, Math.Max(0, (int)tb));
                buf[off + 1] = (byte)Math.Min(255, Math.Max(0, (int)tg));
                buf[off + 2] = (byte)Math.Min(255, Math.Max(0, (int)tr));
            }
        }
        Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
        dst.UnlockBits(bd);

        // Draw subtle antique-crimson cartographic label "GUPTA HEARTLAND" on the eastern parchment
        using (var g = Graphics.FromImage(dst)) {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;

            float scale = w / 524f;
            var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center };

            // Subtle antique dashed frontier line just inside the unplayable border
            var pts = new List<PointF>();
            for (float yf = 0.555f; yf <= 0.755f; yf += 0.025f) {
                pts.Add(new PointF((GetEastBorderX(yf) + 0.003f) * w, yf * h));
            }
            using (var pen = new Pen(Color.FromArgb(140, 125, 22, 22), Math.Max(1f, 1.3f * scale))) {
                pen.DashStyle = DashStyle.Dash;
                g.DrawLines(pen, pts.ToArray());
            }

            float lx = w * 0.953f;
            float ly = h * 0.678f;
            float mainFontSz = isLargeMap ? 20f : 5.2f;
            using (var fMain = new Font("Georgia", mainFontSz, FontStyle.Bold))
            using (var brGlow = new SolidBrush(Color.FromArgb(145, 245, 224, 185)))
            using (var brInk  = new SolidBrush(Color.FromArgb(230, 72, 18, 10))) {
                string label = "GUPTA\nHEARTLAND";
                float d = Math.Max(0.7f, 0.9f * scale);
                g.DrawString(label, fMain, brGlow, lx + d, ly + d, sf);
                g.DrawString(label, fMain, brGlow, lx - d, ly - d, sf);
                g.DrawString(label, fMain, brInk,  lx,     ly,     sf);
            }

            if (isLargeMap) {
                // Draw golden monsoon maritime trade route from Barygaza (Gupta Heartland) into Harmosia's harbor
                var routePts = new PointF[] {
                    new PointF(w * 0.964f, h * 0.795f), // Barygaza port (Gujarat)
                    new PointF(w * 0.922f, h * 0.794f), // Eastern Mare Indicum
                    new PointF(w * 0.875f, h * 0.788f), // Open sea off Makran
                    new PointF(w * 0.848f, h * 0.772f), // Mouth of Strait of Hormuz
                    new PointF(w * 0.839f, h * 0.751f)  // Harmosia harbor
                };
                using (var penOutline = new Pen(Color.FromArgb(145, 58, 22, 8), 5.0f))
                using (var penGold = new Pen(Color.FromArgb(225, 228, 174, 62), 2.6f)) {
                    penOutline.DashPattern = new float[] { 2.4f, 1.8f };
                    penGold.DashPattern = new float[] { 4.6f, 3.5f };
                    g.DrawCurve(penOutline, routePts, 0.45f);
                    g.DrawCurve(penGold, routePts, 0.45f);
                }
                // Subtle golden port markers at Barygaza & Harmosia
                using (var brPinOut = new SolidBrush(Color.FromArgb(210, 72, 24, 10)))
                using (var brPinIn  = new SolidBrush(Color.FromArgb(245, 242, 196, 82))) {
                    foreach (var pt in new[] { routePts[0], routePts[4] }) {
                        g.FillEllipse(brPinOut, pt.X - 4.5f, pt.Y - 4.5f, 9f, 9f);
                        g.FillEllipse(brPinIn,  pt.X - 2.6f, pt.Y - 2.6f, 5.2f, 5.2f);
                    }
                }
                using (var fSub = new Font("Georgia", 13.5f, FontStyle.Italic | FontStyle.Bold))
                using (var brSubGlow = new SolidBrush(Color.FromArgb(145, 245, 224, 185)))
                using (var brSub = new SolidBrush(Color.FromArgb(215, 76, 26, 12))) {
                    g.DrawString("Barygaza", fSub, brSubGlow, w * 0.967f + 1f, h * 0.774f + 1f, sf);
                    g.DrawString("Barygaza", fSub, brSub,     w * 0.967f,      h * 0.774f,      sf);
                }
                using (var fRoute = new Font("Georgia", 10.5f, FontStyle.Italic))
                using (var brRouteGlow = new SolidBrush(Color.FromArgb(140, 26, 36, 40)))
                using (var brRoute = new SolidBrush(Color.FromArgb(225, 236, 198, 110))) {
                    g.DrawString("Monsoon Trade Route", fRoute, brRouteGlow, w * 0.903f + 1f, h * 0.808f + 1f, sf);
                    g.DrawString("Monsoon Trade Route", fRoute, brRoute,     w * 0.903f,      h * 0.808f,      sf);
                }
            } else {
                // Subtle golden monsoon sea trade link on the minimap too
                var miniPts = new PointF[] {
                    new PointF(w * 0.964f, h * 0.795f),
                    new PointF(w * 0.905f, h * 0.790f),
                    new PointF(w * 0.839f, h * 0.751f)
                };
                using (var penMini = new Pen(Color.FromArgb(200, 228, 174, 62), 1.2f)) {
                    penMini.DashStyle = DashStyle.Dot;
                    g.DrawCurve(penMini, miniPts, 0.45f);
                }
            }
        }
        return dst;
    }

    public static void WriteUncompressedTga24(Bitmap bmp, string outPath) {
        int w = bmp.Width, h = bmp.Height;
        byte[] hdr = new byte[18];
        hdr[2] = 2; // uncompressed true-color
        hdr[12] = (byte)(w & 0xFF); hdr[13] = (byte)(w >> 8);
        hdr[14] = (byte)(h & 0xFF); hdr[15] = (byte)(h >> 8);
        hdr[16] = 24; // 24bpp BGR
        hdr[17] = 0x00; // bottom-up (matches vanilla minimap.tga!)

        byte[] body = new byte[w * h * 3];
        int p = 0;
        for (int y = h - 1; y >= 0; y--) {
            for (int x = 0; x < w; x++) {
                var c = bmp.GetPixel(x, y);
                body[p++] = c.B;
                body[p++] = c.G;
                body[p++] = c.R;
            }
        }
        byte[] tgaFooter = new byte[26];
        byte[] sig = System.Text.Encoding.ASCII.GetBytes("TRUEVISION-XFILE.\0");
        Array.Copy(sig, 0, tgaFooter, 8, sig.Length);
        using (var fs = File.Create(outPath)) {
            fs.Write(hdr, 0, hdr.Length);
            fs.Write(body, 0, body.Length);
            fs.Write(tgaFooter, 0, tgaFooter.Length);
        }
    }

    public static void BuildMaps(string refDir, string outMapDir) {
        Directory.CreateDirectory(outMapDir);
        using (var srcBig = (Bitmap)Image.FromFile(Path.Combine(refDir, "main_attila_map.png")))
        using (var big = PaintGuptaHeartland(srcBig, true)) {
            big.Save(Path.Combine(outMapDir, "main_attila_map.png"), ImageFormat.Png);
        }
        using (var srcMini = (Bitmap)Image.FromFile(Path.Combine(refDir, "main_attila_map_minimap.png")))
        using (var mini = PaintGuptaHeartland(srcMini, false)) {
            mini.Save(Path.Combine(outMapDir, "main_attila_map_minimap.png"), ImageFormat.Png);
            WriteUncompressedTga24(mini, Path.Combine(outMapDir, "main_attila_map_minimap.tga"));
        }
    }
}
'@

if (-not ("Phase4ArtProcessor" -as [type])) {
    Add-Type -TypeDefinition $csharp -Language CSharp -ReferencedAssemblies System.Drawing
}

function Find-Art([string]$pattern) {
    $f = Get-ChildItem -Path $ArtifactDir -Filter $pattern -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $f) { throw "Missing generated art file matching '$pattern' in $ArtifactDir" }
    return $f.FullName
}

Write-Host "=== 1. Processing Gupta Garuda Faction Flags (PNG + DXT5 DDS) ===" -ForegroundColor Cyan
$flagRaw = Find-Art "gupta_flag_raw*"
[Phase4ArtProcessor]::BuildFlags($flagRaw, (Join-Path $modRoot "ui\flags\makran"))
Write-Host "  [OK] ui\flags\makran\mon_{256,64,24}.{png,dds}" -ForegroundColor Green

Write-Host "`n=== 2. Processing Hinduism Religion Icon (24x24 RGBA) ===" -ForegroundColor Cyan
$relRaw = Find-Art "hinduism_icon_raw*"
[Phase4ArtProcessor]::BuildReligionIcon(
    $relRaw,
    (Join-Path $modRoot "ui\campaign ui\religion_icons\icon_religion_hinduism.png"),
    (Join-Path $modRoot "ui\skins\default\icon_religion_hinduism.png")
)
Write-Host "  [OK] icon_religion_hinduism.png (both UI paths)" -ForegroundColor Green

Write-Host "`n=== 3. Processing 5 Hindu Temple Building Icons (108x76 & 220x155) ===" -ForegroundColor Cyan
$templeMap = @(
    @("bld_shrine_1*", "gupta_bld_hindu_shrine_1"),
    @("bld_mandir_2*", "gupta_bld_hindu_mandir_2"),
    @("bld_vishnu_3*", "gupta_bld_hindu_vishnu_3"),
    @("bld_shiva_3*",  "gupta_bld_hindu_shiva_3"),
    @("bld_vihara_3*", "gupta_bld_hindu_vihara_3")
)
$bldOutDir = Join-Path $modRoot "ui\buildings\icons"
foreach ($tm in $templeMap) {
    $src = Find-Art $tm[0]
    [Phase4ArtProcessor]::BuildTempleIcon(
        $src,
        (Join-Path $bldOutDir "$($tm[1]).png"),
        (Join-Path $bldOutDir "$($tm[1])_large.png")
    )
    Write-Host "  [OK] $($tm[1]).png & $($tm[1])_large.png" -ForegroundColor Green
}

Write-Host "`n=== 4. Painting 'GUPTA HEARTLAND' onto Campaign Parchment Map & Minimap ===" -ForegroundColor Cyan
[Phase4ArtProcessor]::BuildMaps(
    (Join-Path $modRoot "vanilla_ref\ui_ref"),
    (Join-Path $modRoot "campaign_maps\main_attila_map")
)
Write-Host "  [OK] campaign_maps\main_attila_map\main_attila_map.png + minimap.{png,tga}" -ForegroundColor Green

Write-Host "`n=== 5. Building Phase 4 Visual QA Contact Sheet ===" -ForegroundColor Cyan
Add-Type -AssemblyName System.Drawing
$qa = New-Object System.Drawing.Bitmap 1440, 820, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($qa)
$g.Clear([System.Drawing.Color]::FromArgb(255, 34, 34, 38))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$fnt = New-Object System.Drawing.Font "Segoe UI", 11, ([System.Drawing.FontStyle]::Bold)
$br = [System.Drawing.Brushes]::White

# Top row: Flag 256, Flag 64, Flag 24, Religion Icon (zoomed 3x + 1x), Minimap East Crop
$g.DrawString("Garuda Flag (256 / 64 / 24) & Hinduism Om Icon", $fnt, $br, 16, 8)
$f256 = [System.Drawing.Image]::FromFile((Join-Path $modRoot "ui\flags\makran\mon_256.png"))
$f64  = [System.Drawing.Image]::FromFile((Join-Path $modRoot "ui\flags\makran\mon_64.png"))
$f24  = [System.Drawing.Image]::FromFile((Join-Path $modRoot "ui\flags\makran\mon_24.png"))
$ric  = [System.Drawing.Image]::FromFile((Join-Path $modRoot "ui\campaign ui\religion_icons\icon_religion_hinduism.png"))
$g.DrawImage($f256, 16, 32, 180, 180)
$g.DrawImage($f64, 210, 32, 64, 64)
$g.DrawImage($f24, 210, 110, 24, 24)
$g.DrawImage($ric, 210, 150, 72, 72)
$g.DrawImage($ric, 292, 174, 24, 24)
$f256.Dispose(); $f64.Dispose(); $f24.Dispose(); $ric.Dispose()

# Top-right: 5 Temple Icons (large)
$g.DrawString("5 Custom Hindu Temple Building Icons (220x155)", $fnt, $br, 340, 8)
$tx = 340
foreach ($tm in $templeMap) {
    $ti = [System.Drawing.Image]::FromFile((Join-Path $bldOutDir "$($tm[1])_large.png"))
    $g.DrawImage($ti, $tx, 32, 206, 145)
    $g.DrawString($tm[1].Replace("gupta_bld_hindu_",""), $fnt, $br, $tx + 4, 182)
    $ti.Dispose()
    $tx += 216
}

# Middle-left: Minimap & Large Map Eastern Crop
$g.DrawString("Minimap ('GUPTA HEARTLAND')", $fnt, $br, 16, 232)
$mm = [System.Drawing.Image]::FromFile((Join-Path $modRoot "campaign_maps\main_attila_map\main_attila_map_minimap.png"))
$g.DrawImage($mm, 16, 256, 460, 326)
$mm.Dispose()

$g.DrawString("Tactical Parchment Map (Eastern Zoom)", $fnt, $br, 494, 232)
$bm = [System.Drawing.Image]::FromFile((Join-Path $modRoot "campaign_maps\main_attila_map\main_attila_map.png"))
$g.DrawImage($bm, (New-Object System.Drawing.Rectangle 494, 256, 420, 326), (New-Object System.Drawing.Rectangle 1750, 780, 650, 505), [System.Drawing.GraphicsUnit]::Pixel)
$bm.Dispose()

# Bottom strip + right column: All 19 Unit Cards (64x152)
$g.DrawString("19 Custom 64x152 Gupta Unit Cards (12 Land + 7 Naval)", $fnt, $br, 16, 598)
$cards = Get-ChildItem (Join-Path $modRoot "ui\units\icons") -Filter "gupta_*.png" | Sort-Object Name
$cx = 16
foreach ($cf in $cards) {
    $ci = [System.Drawing.Image]::FromFile($cf.FullName)
    $g.FillRectangle((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 52, 48, 44))), $cx, 624, 68, 156)
    $g.DrawImage($ci, $cx + 2, 626, 64, 152)
    $ci.Dispose()
    $cx += 74
}

$qaPath = Join-Path $modRoot "work\previews\phase4_ui_qa.png"
$qa.Save($qaPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $qa.Dispose()
Write-Host "[QA] Saved $qaPath" -ForegroundColor Yellow
