<#
.SYNOPSIS
    Phase 4C Polish Asset Generator:
      1. 2D Character Porthole Portraits (180x240 RGBA) + Character Unit Cards (64x152 RGBA)
         for all 17 custom Indian VMDs in ui\portraits\portholes\att_cult_eastern\ & ui\portraits\units\att_cult_eastern\
      2. Custom 24x24 Faction Trait Icon: ui\campaign ui\effect_bundles\trait_gupta.png
      3. Custom 24x24 Hinduism Religious Effect Icons:
         ui\campaign ui\effect_bundles\religion_hinduism_positive.png & religion_hinduism_negative.png
      4. Custom Gupta Separatist / Civil War Banner:
         ui\flags\makranseparatists\mon_{256,64,24}.{png,dds} (DXT5 mipmapped DDS matching vanilla headers)
      5. QA preview contact sheet: work\previews\phase4c_polish_qa.png
#>
$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$attData = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
$vmdDir  = Join-Path $modRoot "variantmeshes\variantmeshdefinitions"

$portholeDir = Join-Path $modRoot "ui\portraits\portholes\att_cult_eastern"
$unitPortDir = Join-Path $modRoot "ui\portraits\units\att_cult_eastern"
$ebDir       = Join-Path $modRoot "ui\campaign ui\effect_bundles"
$sepFlagDir  = Join-Path $modRoot "ui\flags\makranseparatists"
foreach ($d in @($portholeDir, $unitPortDir, $ebDir, $sepFlagDir)) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
}

# Reuse AttilaVmdRenderer base C# from render_vmd.ps1 + inject 2D Porthole & Card batch renderer
$renderSrc  = Get-Content (Join-Path $PSScriptRoot "render_vmd.ps1") -Raw
$startIdx   = $renderSrc.IndexOf('$csharp = @''') + 12
$endIdx     = $renderSrc.IndexOf("'@", $startIdx)
$baseCsharp = $renderSrc.Substring($startIdx, $endIdx - $startIdx)

$extraMethod = @'
    public static void RenderCharacterPortraitsBatch(
        string[] names, string[] vmdPaths, string portholeDir, string unitDir,
        string modRoot, string attDataDir, string primHex, string secHex, string tertHex
    ) {
        var vfs = new VfsIndex { LocalModRoot = modRoot };
        vfs.AddPack(Path.Combine(attDataDir, "models3.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models2.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models.pack"));
        float[][] facCols = new float[][] { ParseHexColor(primHex), ParseHexColor(secHex), ParseHexColor(tertHex) };

        for (int u = 0; u < names.Length; u++) {
            var doc = new XmlDocument();
            doc.Load(vmdPaths[u]);
            var rng = new Random(202 + u * 13);
            var items = new List<MeshItem>();
            CollectMeshes(doc.DocumentElement, vfs, rng, "root", items);
            var groups = new List<LoadedGroup>();
            foreach (var it in items) groups.AddRange(LoadRmv2(vfs, it));

            // 1. 180x240 Head-and-Shoulders 2D Porthole (2x supersampled 360x480 -> 180x240 RGBA) + required _mask1..3.png!
            string pBase = Path.Combine(portholeDir, names[u] + "_0");
            RenderTransparentView(groups, facCols, 360, 480, 180, 240, 6f, 1.59f, 0.78f, 1.85f, 0.50f, 0.55f, pBase + ".png");
            WriteEmptyRgbaMask(180, 240, pBase + "_mask1.png");
            WriteEmptyRgbaMask(180, 240, pBase + "_mask2.png");
            WriteEmptyRgbaMask(180, 240, pBase + "_mask3.png");

            // 2. 64x152 Full-Body Character Unit Card (4x supersampled 256x608 -> 64x152 RGBA) + required _mask1..3.png!
            string uBase = Path.Combine(unitDir, names[u] + "_0");
            RenderTransparentView(groups, facCols, 256, 608, 64, 152, 12f, 0.96f, 2.45f, 1.18f, 0.50f, 0.54f, uBase + ".png");
            WriteEmptyRgbaMask(64, 152, uBase + "_mask1.png");
            WriteEmptyRgbaMask(64, 152, uBase + "_mask2.png");
            WriteEmptyRgbaMask(64, 152, uBase + "_mask3.png");
        }
    }

    private static void WriteEmptyRgbaMask(int w, int h, string outPath) {
        using (var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(bmp)) { g.Clear(Color.FromArgb(0, 0, 0, 0)); }
            bmp.Save(outPath, ImageFormat.Png);
        }
    }

    private static void RenderTransparentView(
        List<LoadedGroup> groups, float[][] facCols,
        int ssW, int ssH, int outW, int outH,
        float yawDeg, float camY, float camDist, float focalMul, float cxMul, float cyMul,
        string outPngPath
    ) {
        byte[] fb = new byte[ssW * ssH * 4];
        float[] zb = new float[ssW * ssH];
        for (int i = 0; i < zb.Length; i++) zb[i] = float.MaxValue;

        double rad = yawDeg * Math.PI / 180.0;
        float cosY = (float)Math.Cos(rad), sinY = (float)Math.Sin(rad);
        float focal = ssH * focalMul;
        float cx = ssW * cxMul, cy = ssH * cyMul;
        float lx = 0.35f, ly = 0.55f, lz = 0.76f;

        foreach (var g in groups) {
            int vc = g.Vx.Length;
            float[] sx = new float[vc], sy = new float[vc], sz = new float[vc];
            float[] rnx = new float[vc], rny = new float[vc], rnz = new float[vc];
            for (int i = 0; i < vc; i++) {
                float x = g.Vx[i], y = g.Vy[i], z = g.Vz[i];
                float rx = x * cosY + z * sinY;
                float rz = -x * sinY + z * cosY;
                float dz = camDist - rz;
                if (dz < 0.08f) dz = 0.08f;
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
                int minX = Math.Max(0, (int)Math.Floor(Math.Min(x0, Math.Min(x1, x2))));
                int maxX = Math.Min(ssW - 1, (int)Math.Ceiling(Math.Max(x0, Math.Max(x1, x2))));
                int minY = Math.Max(0, (int)Math.Floor(Math.Min(y0, Math.Min(y1, y2))));
                int maxY = Math.Min(ssH - 1, (int)Math.Ceiling(Math.Max(y0, Math.Max(y1, y2))));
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
                        int zIdx = py * ssW + px;
                        if (depth >= zb[zIdx]) continue;

                        float uu = w0 * g.U[i0] + w1 * g.U[i1] + w2 * g.U[i2];
                        float vv = w0 * g.V[i0] + w1 * g.V[i1] + w2 * g.V[i2];
                        uu -= (float)Math.Floor(uu);
                        vv -= (float)Math.Floor(vv);
                        float cr = 0.72f, cg = 0.68f, cb = 0.64f, alpha = 1f;
                        if (g.Diffuse != null) {
                            int tx = Math.Min(g.Diffuse.W - 1, Math.Max(0, (int)(uu * g.Diffuse.W)));
                            int ty = Math.Min(g.Diffuse.H - 1, Math.Max(0, (int)(vv * g.Diffuse.H)));
                            int to = (ty * g.Diffuse.W + tx) * 4;
                            cr = g.Diffuse.Pixels[to] / 255f;
                            cg = g.Diffuse.Pixels[to + 1] / 255f;
                            cb = g.Diffuse.Pixels[to + 2] / 255f;
                            alpha = g.Diffuse.Pixels[to + 3] / 255f;
                            if (alpha < 0.35f) continue;
                        }
                        string slotLow = (g.Meta.SlotName ?? "").ToLowerInvariant();
                        bool isSkin = (slotLow == "skin");
                        if (!isSkin && g.Mask != null) {
                            int mx = Math.Min(g.Mask.W - 1, Math.Max(0, (int)(uu * g.Mask.W)));
                            int my = Math.Min(g.Mask.H - 1, Math.Max(0, (int)(vv * g.Mask.H)));
                            int mo = (my * g.Mask.W + mx) * 4;
                            float mr = g.Mask.Pixels[mo] / 255f;
                            float mg = g.Mask.Pixels[mo + 1] / 255f;
                            float mb = g.Mask.Pixels[mo + 2] / 255f;
                            float mSum = Math.Min(1f, mr + mg + mb);
                            if (mSum > 0.02f) {
                                float norm = mr + mg + mb;
                                float tr, tg, tb;
                                if (g.Meta.HasTint) {
                                    tr = g.Meta.TintR; tg = g.Meta.TintG; tb = g.Meta.TintB;
                                } else {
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

                        float nx = w0 * rnx[i0] + w1 * rnx[i1] + w2 * rnx[i2];
                        float ny = w0 * rny[i0] + w1 * rny[i1] + w2 * rny[i2];
                        float nz = w0 * rnz[i0] + w1 * rnz[i1] + w2 * rnz[i2];
                        float nLen = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz);
                        if (nLen > 0.0001f) { nx /= nLen; ny /= nLen; nz /= nLen; }
                        float ndl = Math.Max(0f, nx * lx + ny * ly + nz * lz);
                        float shade = 0.48f + 0.64f * ndl;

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

        using (var ssBmp = new Bitmap(ssW, ssH, PixelFormat.Format32bppArgb)) {
            var bd = ssBmp.LockBits(new Rectangle(0, 0, ssW, ssH), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            System.Runtime.InteropServices.Marshal.Copy(fb, 0, bd.Scan0, fb.Length);
            ssBmp.UnlockBits(bd);

            using (var outBmp = new Bitmap(outW, outH, PixelFormat.Format32bppArgb)) {
                using (var gr = Graphics.FromImage(outBmp)) {
                    gr.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
                    gr.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.HighQuality;
                    gr.DrawImage(ssBmp, 0, 0, outW, outH);
                }
                outBmp.Save(outPngPath, ImageFormat.Png);
            }
        }
    }
'@

$lastBrace = $baseCsharp.LastIndexOf("}")
$portCs = $baseCsharp.Substring(0, $lastBrace) + $extraMethod + "`n}"
$portCs = $portCs -replace "public static class AttilaVmdRenderer", "public static class AttilaPortraitRenderer"
if (-not ("AttilaPortraitRenderer" -as [type])) {
    Add-Type -TypeDefinition $portCs -ReferencedAssemblies System.Drawing, System.Xml
}

$charNames = @(
    "gupta_frontend_faction_leader_0", "gupta_gen_fl",
    "gupta_gen_01", "gupta_gen_01_pol",
    "gupta_gen_02", "gupta_gen_02_pol",
    "gupta_gen_03", "gupta_gen_03_pol",
    "gupta_gen_04", "gupta_gen_04_pol",
    "gupta_gen_05", "gupta_gen_05_pol",
    "gupta_gen_06", "gupta_gen_06_pol",
    "gupta_agent_dignitary_01", "gupta_agent_spy_01", "gupta_agent_champion_01"
)
$vmdPaths = $charNames | ForEach-Object { Join-Path $vmdDir "$_.variantmeshdefinition" }
Write-Host "Rendering 34 2D character portholes & cards (180x240 + 64x152)..." -ForegroundColor Cyan
[AttilaPortraitRenderer]::RenderCharacterPortraitsBatch(
    $charNames, $vmdPaths, $portholeDir, $unitPortDir, $modRoot, $attData, "B8520E", "7D1616", "F2E8D5"
)
Write-Host "[OK] Rendered 17 portholes (180x240) + 17 character cards (64x152)!" -ForegroundColor Green

# ==============================================================================
# 2. 24x24 TRAIT ICON + HINDUISM POSITIVE/NEGATIVE EFFECT ICONS + SEPARATIST FLAGS
# ==============================================================================
$artSrc = Get-Content (Join-Path $PSScriptRoot "build_phase4_art.ps1") -Raw
# Reuse exact DXT5 mipmap DDS encoder + build icons & separatist banner cleanly
$iconCs = @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public static class Phase4CPolishIcons {
    public static void BuildTraitAndRelIcons(string flagPng256, string hinduIcon24, string outTrait, string outRelPos, string outRelNeg) {
        // 1. trait_gupta.png (24x24): golden circular medallion featuring our Gupta Garuda emblem!
        using (var src = new Bitmap(flagPng256))
        using (var hi = new Bitmap(96, 96, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(hi)) {
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.Clear(Color.Transparent);
                // Dark gold-rimmed badge matching vanilla trait_himyar.png
                using (var bg = new SolidBrush(Color.FromArgb(255, 22, 16, 12)))
                    g.FillEllipse(bg, 4, 4, 88, 88);
                // Clip & draw Garuda emblem slightly zoomed inside badge
                using (var clip = new GraphicsPath()) {
                    clip.AddEllipse(10, 10, 76, 76);
                    g.SetClip(clip);
                    g.DrawImage(src, 4, 4, 88, 88);
                    g.ResetClip();
                }
                using (var goldPen = new Pen(Color.FromArgb(255, 232, 184, 52), 6f))
                    g.DrawEllipse(goldPen, 6, 6, 84, 84);
                using (var darkPen = new Pen(Color.FromArgb(255, 16, 12, 8), 3f))
                    g.DrawEllipse(darkPen, 2, 2, 92, 92);
            }
            SaveResized(hi, 24, 24, outTrait);
        }

        // 2. religion_hinduism_positive.png & negative.png (24x24):
        //    Green ring (positive) / Crimson-Red ring (negative) framing our Om-Lotus icon!
        BuildRelBadge(hinduIcon24, Color.FromArgb(255, 102, 162, 64), Color.FromArgb(255, 22, 34, 16), outRelPos);
        BuildRelBadge(hinduIcon24, Color.FromArgb(255, 188, 48, 40),  Color.FromArgb(255, 38, 12, 12), outRelNeg);
    }

    private static void BuildRelBadge(string hinduIconPath, Color ringCol, Color innerBg, string outPath) {
        using (var src = new Bitmap(hinduIconPath))
        using (var hi = new Bitmap(96, 96, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(hi)) {
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.Clear(Color.Transparent);
                using (var outerDark = new SolidBrush(Color.FromArgb(255, 14, 14, 14)))
                    g.FillEllipse(outerDark, 1, 1, 94, 94);
                using (var ringPen = new Pen(ringCol, 10f))
                    g.DrawEllipse(ringPen, 8, 8, 80, 80);
                using (var innerDark = new SolidBrush(innerBg))
                    g.FillEllipse(innerDark, 14, 14, 68, 68);
                using (var clip = new GraphicsPath()) {
                    clip.AddEllipse(15, 15, 66, 66);
                    g.SetClip(clip);
                    g.DrawImage(src, 13, 13, 70, 70);
                    g.ResetClip();
                }
            }
            SaveResized(hi, 24, 24, outPath);
        }
    }

    public static void BuildSeparatistFlagPngs(string flag256Path, string sepDir) {
        // Create inverted civil-war Garuda flag: deep obsidian-charcoal & blood-crimson shift!
        using (var src = new Bitmap(flag256Path))
        using (var sep = new Bitmap(256, 256, PixelFormat.Format32bppArgb)) {
            var r = new Rectangle(0, 0, 256, 256);
            var sbd = src.LockBits(r, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
            var dbd = sep.LockBits(r, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            byte[] sb = new byte[Math.Abs(sbd.Stride) * 256];
            byte[] db = new byte[Math.Abs(dbd.Stride) * 256];
            Marshal.Copy(sbd.Scan0, sb, 0, sb.Length);
            for (int i = 0; i < sb.Length; i += 4) {
                byte b = sb[i], g = sb[i + 1], cr = sb[i + 2], a = sb[i + 3];
                float lum = (cr * 0.3f + g * 0.59f + b * 0.11f) / 255f;
                // Keep golden Garuda emblem bright crimson-gold, shift saffron background to deep charcoal-maroon!
                if (cr > 160 && g > 120 && b < 120) {
                    // Gold Garuda -> pale silver-gold / scarlet accent
                    db[i + 2] = (byte)Math.Min(255, (int)(cr * 0.96f));
                    db[i + 1] = (byte)Math.Min(255, (int)(g * 0.72f));
                    db[i + 0] = (byte)Math.Min(255, (int)(b * 0.55f + 22));
                } else {
                    // Saffron/crimson background -> dark obsidian & deep blood-crimson rebel colours
                    db[i + 2] = (byte)Math.Min(255, (int)(cr * 0.42f + 16));
                    db[i + 1] = (byte)Math.Min(255, (int)(g * 0.18f + 6));
                    db[i + 0] = (byte)Math.Min(255, (int)(b * 0.20f + 8));
                }
                db[i + 3] = a;
            }
            Marshal.Copy(db, 0, dbd.Scan0, db.Length);
            src.UnlockBits(sbd);
            sep.UnlockBits(dbd);

            sep.Save(Path.Combine(sepDir, "mon_256.png"), ImageFormat.Png);
            SaveResized(sep, 64, 64, Path.Combine(sepDir, "mon_64.png"));
            SaveResized(sep, 24, 24, Path.Combine(sepDir, "mon_24.png"));
        }
    }

    public static void BuildEventPic(string srcPath, string outPath) {
        using (var src = new Bitmap(srcPath))
        using (var dst = new Bitmap(380, 214, PixelFormat.Format24bppRgb)) {
            using (var g = Graphics.FromImage(dst)) {
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                // Center-crop to exact 380:214 aspect ratio
                float srcAspect = src.Width / (float)src.Height;
                float dstAspect = 380f / 214f;
                int sx = 0, sy = 0, sw = src.Width, sh = src.Height;
                if (srcAspect > dstAspect) {
                    sw = (int)Math.Round(src.Height * dstAspect);
                    sx = (src.Width - sw) / 2;
                } else {
                    sh = (int)Math.Round(src.Width / dstAspect);
                    sy = (src.Height - sh) / 2;
                }
                g.DrawImage(src, new Rectangle(0, 0, 380, 214), new Rectangle(sx, sy, sw, sh), GraphicsUnit.Pixel);
            }
            dst.Save(outPath, ImageFormat.Png);
        }
    }

    public static void BuildQaSheet(string modRoot, string outPath) {
        using (var qa = new Bitmap(1180, 560, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(qa)) {
                g.Clear(Color.FromArgb(255, 22, 22, 28));
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                using (var f = new Font("Segoe UI", 10.5f, FontStyle.Bold))
                using (var wb = new SolidBrush(Color.White)) {
                    // Row 1: Both 380x214 Event Pictures + Separatist Flag + 24x24 Icons (3x zoomed for QA)
                    using (var ev1 = new Bitmap(Path.Combine(modRoot, @"ui\eventpics\gupta_evpic_western_expedition.png")))
                        g.DrawImage(ev1, 12, 28, 380, 214);
                    g.DrawString("Event Pic 1: Western Expedition (380x214)", f, wb, 12, 6);

                    using (var ev2 = new Bitmap(Path.Combine(modRoot, @"ui\eventpics\gupta_evpic_patronage_dharma.png")))
                        g.DrawImage(ev2, 404, 28, 380, 214);
                    g.DrawString("Event Pic 2: Patronage of Dharma (380x214)", f, wb, 404, 6);

                    using (var sep = new Bitmap(Path.Combine(modRoot, @"ui\flags\makranseparatists\mon_256.png")))
                        g.DrawImage(sep, 804, 28, 180, 180);
                    g.DrawString("Separatist Flag", f, wb, 804, 6);

                    // 24x24 icons shown at 3x (72x72) + 1x (24x24)
                    g.InterpolationMode = InterpolationMode.NearestNeighbor;
                    using (var tr = new Bitmap(Path.Combine(modRoot, @"ui\campaign ui\effect_bundles\trait_gupta.png"))) {
                        g.DrawImage(tr, 1004, 28, 60, 60); g.DrawImage(tr, 1072, 46, 24, 24);
                    }
                    g.DrawString("Trait (24px)", f, wb, 1004, 6);
                    using (var rp = new Bitmap(Path.Combine(modRoot, @"ui\campaign ui\effect_bundles\religion_hinduism_positive.png"))) {
                        g.DrawImage(rp, 1004, 104, 60, 60); g.DrawImage(rp, 1072, 122, 24, 24);
                    }
                    using (var rn = new Bitmap(Path.Combine(modRoot, @"ui\campaign ui\effect_bundles\religion_hinduism_negative.png"))) {
                        g.DrawImage(rn, 1004, 174, 60, 60); g.DrawImage(rn, 1072, 192, 24, 24);
                    }
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;

                    // Row 2: 6 sample 2D Character Portholes (180x240)
                    string[] pNames = new[] {
                        "gupta_frontend_faction_leader_0_0", "gupta_gen_02_0", "gupta_gen_03_0",
                        "gupta_gen_01_pol_0", "gupta_gen_03_pol_0", "gupta_agent_dignitary_01_0"
                    };
                    string[] pLabs = new[] { "Amrakardava", "Virasena", "Prithvishena", "Politician 1", "Politician 3", "Purohita" };
                    for (int i = 0; i < pNames.Length; i++) {
                        int x = 12 + i * 194;
                        using (var p = new Bitmap(Path.Combine(modRoot, @"ui\portraits\portholes\att_cult_eastern\" + pNames[i] + ".png")))
                            g.DrawImage(p, x, 290, 180, 240);
                        g.DrawString(pLabs[i], f, wb, x + 4, 266);
                    }
                }
            }
            qa.Save(outPath, ImageFormat.Png);
        }
    }

    private static void SaveResized(Bitmap src, int w, int h, string outPath) {
        using (var dst = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(dst)) {
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                g.DrawImage(src, 0, 0, w, h);
            }
            dst.Save(outPath, ImageFormat.Png);
        }
    }
}
'@
if (-not ("Phase4CPolishIcons" -as [type])) {
    Add-Type -TypeDefinition $iconCs -ReferencedAssemblies System.Drawing
}

[Phase4CPolishIcons]::BuildTraitAndRelIcons(
    (Join-Path $modRoot "ui\flags\makran\mon_256.png"),
    (Join-Path $modRoot "ui\campaign ui\religion_icons\icon_religion_hinduism.png"),
    (Join-Path $ebDir "trait_gupta.png"),
    (Join-Path $ebDir "religion_hinduism_positive.png"),
    (Join-Path $ebDir "religion_hinduism_negative.png")
)
[Phase4CPolishIcons]::BuildSeparatistFlagPngs(
    (Join-Path $modRoot "ui\flags\makran\mon_256.png"),
    $sepFlagDir
)

# Build bespoke 380x214 Event Pictures
$evDir = Join-Path $modRoot "ui\eventpics"
New-Item -ItemType Directory -Path $evDir -Force | Out-Null
$artDir = "C:\Users\aakam\.gemini\antigravity-cli\brain\27c6578d-2456-4b90-a86e-c23af3bb21d2"
[Phase4CPolishIcons]::BuildEventPic(
    (Join-Path $artDir "gupta_evpic_western_expedition_raw_1795601799848.jpg"),
    (Join-Path $evDir "gupta_evpic_western_expedition.png")
)
[Phase4CPolishIcons]::BuildEventPic(
    (Join-Path $artDir "gupta_evpic_patronage_dharma_raw_1795601806669.jpg"),
    (Join-Path $evDir "gupta_evpic_patronage_dharma.png")
)

# Encode separatist mon_256/64/24.dds using exact DXT5 mipmap encoder from build_phase4_art.ps1
$p4Start = $artSrc.IndexOf('$csharp = @''') + 12
$p4End   = $artSrc.IndexOf("'@", $p4Start)
$p4Cs    = $artSrc.Substring($p4Start, $p4End - $p4Start)
if (-not ("Phase4ArtProcessor" -as [type])) {
    Add-Type -TypeDefinition $p4Cs -ReferencedAssemblies System.Drawing
}
$mipMap = @{ 256 = 9; 64 = 7; 24 = 5 }
foreach ($sz in @(256, 64, 24)) {
    $bmp = [System.Drawing.Bitmap]::new((Join-Path $sepFlagDir "mon_$sz.png"))
    try {
        [Phase4ArtProcessor]::WriteDxt5Dds($bmp, (Join-Path $sepFlagDir "mon_$sz.dds"), $mipMap[$sz])
    } finally {
        $bmp.Dispose()
    }
}
[Phase4CPolishIcons]::BuildQaSheet($modRoot, (Join-Path $modRoot "work\previews\phase4c_polish_qa.png"))
Write-Host "[OK] Built all Phase 4C polish assets + work\previews\phase4c_polish_qa.png!" -ForegroundColor Green
