<#
.SYNOPSIS
    Renders 19 bespoke 64x152 transparent-background Total War: Attila unit cards
    (ui/units/icons/gupta_*.png) directly from our kitbashed 3D .variantmeshdefinition
    models (4x supersampled 256x608 -> 64x152 RGBA) plus Gupta-tinted War Elephants.
#>
$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$attData = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
$outDir  = Join-Path $modRoot "ui\units\icons"
New-Item -ItemType Directory -Path $outDir -Force | Out-Null

# Reuse AttilaVmdRenderer from render_vmd.ps1 by adding a transparent unit-card method
$renderSrc = Get-Content (Join-Path $PSScriptRoot "render_vmd.ps1") -Raw
$startIdx  = $renderSrc.IndexOf('$csharp = @''') + 12
$endIdx    = $renderSrc.IndexOf("'@", $startIdx)
$baseCsharp = $renderSrc.Substring($startIdx, $endIdx - $startIdx)

# Inject RenderUnitCardsBatch into AttilaVmdRenderer -> new class AttilaCardRenderer
$cardMethod = @'
    public static void RenderUnitCardBatch(
        string[] unitKeys, string[] vmdPaths, float[] yawDegs, string outDir,
        string modRoot, string attDataDir, string primHex, string secHex, string tertHex
    ) {
        var vfs = new VfsIndex { LocalModRoot = modRoot };
        vfs.AddPack(Path.Combine(attDataDir, "models3.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models2.pack"));
        vfs.AddPack(Path.Combine(attDataDir, "models.pack"));
        float[][] facCols = new float[][] { ParseHexColor(primHex), ParseHexColor(secHex), ParseHexColor(tertHex) };

        int ssW = 256, ssH = 608;
        int outW = 64, outH = 152;
        byte[] fb = new byte[ssW * ssH * 4];
        float[] zb = new float[ssW * ssH];

        for (int u = 0; u < unitKeys.Length; u++) {
            var doc = new XmlDocument();
            doc.Load(vmdPaths[u]);
            var rng = new Random(101 + u * 17);
            var items = new List<MeshItem>();
            CollectMeshes(doc.DocumentElement, vfs, rng, "root", items);
            var groups = new List<LoadedGroup>();
            foreach (var it in items) groups.AddRange(LoadRmv2(vfs, it));

            // Clear to fully transparent RGBA (0,0,0,0)
            Array.Clear(fb, 0, fb.Length);
            for (int i = 0; i < zb.Length; i++) zb[i] = float.MaxValue;

            double rad = yawDegs[u] * Math.PI / 180.0;
            float cosY = (float)Math.Cos(rad), sinY = (float)Math.Sin(rad);
            float camY = 0.94f, camDist = 2.48f;
            float focal = ssH * 1.18f;
            float cx = ssW * 0.50f, cy = ssH * 0.54f;
            float lx = 0.42f, ly = 0.62f, lz = 0.66f;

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
                                    float tr, tg, tb;
                                    if (g.Meta.HasTint) { tr = g.Meta.TintR; tg = g.Meta.TintG; tb = g.Meta.TintB; }
                                    else {
                                        float norm = (mr + mg + mb > 1f) ? (mr + mg + mb) : 1f;
                                        tr = (mr * mappedCols[0][0] + mg * mappedCols[1][0] + mb * mappedCols[2][0]) / norm;
                                        tg = (mr * mappedCols[0][1] + mg * mappedCols[1][1] + mb * mappedCols[2][1]) / norm;
                                        tb = (mr * mappedCols[0][2] + mg * mappedCols[1][2] + mb * mappedCols[2][2]) / norm;
                                    }
                                    float lum = Math.Min(1.38f, (cr * 0.3f + cg * 0.59f + cb * 0.11f) * 1.48f);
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
                            float rim = Math.Max(0f, -nz) * 0.22f;
                            float shade = 0.48f + 0.68f * ndl + rim;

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

            // 4x4 box-filter downsample to 64x152 RGBA (premultiplied-safe, crisp anti-aliased alpha!)
            byte[] outBuf = new byte[outW * outH * 4];
            for (int oy = 0; oy < outH; oy++) {
                for (int ox = 0; ox < outW; ox++) {
                    float sr = 0, sg = 0, sb = 0, sa = 0;
                    for (int dy = 0; dy < 4; dy++) {
                        int sy = oy * 4 + dy;
                        for (int dx = 0; dx < 4; dx++) {
                            int sx = ox * 4 + dx;
                            int idx = (sy * ssW + sx) * 4;
                            float a = fb[idx + 3] / 255f;
                            sb += fb[idx] * a;
                            sg += fb[idx + 1] * a;
                            sr += fb[idx + 2] * a;
                            sa += a;
                        }
                    }
                    int oi = (oy * outW + ox) * 4;
                    if (sa > 0.001f) {
                        outBuf[oi]     = (byte)Math.Min(255, (int)(sb / sa));
                        outBuf[oi + 1] = (byte)Math.Min(255, (int)(sg / sa));
                        outBuf[oi + 2] = (byte)Math.Min(255, (int)(sr / sa));
                        outBuf[oi + 3] = (byte)Math.Min(255, (int)((sa / 16f) * 255f));
                    }
                }
            }

            using (var bmp = new Bitmap(outW, outH, PixelFormat.Format32bppArgb)) {
                var bd = bmp.LockBits(new Rectangle(0, 0, outW, outH), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
                System.Runtime.InteropServices.Marshal.Copy(outBuf, 0, bd.Scan0, outBuf.Length);
                bmp.UnlockBits(bd);
                string dst = Path.Combine(outDir, unitKeys[u] + ".png");
                bmp.Save(dst, ImageFormat.Png);
            }
            Console.WriteLine("[CARD] " + unitKeys[u] + ".png (64x152 RGBA)");
        }
    }
'@

$lastBrace = $baseCsharp.LastIndexOf('}')
$cardCsharp = ($baseCsharp.Substring(0, $lastBrace) + $cardMethod + "`n}") -replace "public static class AttilaVmdRenderer", "public static class AttilaCardRenderer"

if (-not ("AttilaCardRenderer" -as [type])) {
    Add-Type -TypeDefinition $cardCsharp -Language CSharp -ReferencedAssemblies System.Drawing, System.Xml
}

$vmdDir = Join-Path $modRoot "variantmeshes\variantmeshdefinitions"
$cardSpecs = @(
    @("gupta_dhanurdhara",            "gupta_dhanurdhara.variantmeshdefinition",            24),
    @("gupta_forest_levy_spearmen",   "gupta_forest_levy_spearmen.variantmeshdefinition",   18),
    @("gupta_deccan_skirmishers",     "gupta_deccan_skirmishers.variantmeshdefinition",     26),
    @("gupta_gujarat_shield_bearers", "gupta_gujarat_shield_bearers.variantmeshdefinition", 20),
    @("gupta_royal_khadgadhara",      "gupta_royal_khadgadhara.variantmeshdefinition",      22),
    @("gupta_ashvarohi",              "gupta_ashvarohi.variantmeshdefinition",              25),
    @("gupta_sikhardhara",            "gupta_sikhardhara.variantmeshdefinition",            20),
    @("gupta_urumi_skirmishers",      "gupta_urumi_skirmishers.variantmeshdefinition",      28),
    @("gupta_khandadhara",            "gupta_khandadhara.variantmeshdefinition",            22),
    @("gupta_katar_infiltrators",     "gupta_katar_infiltrators.variantmeshdefinition",     26),
    @("gupta_vira_champions",         "gupta_vira_champions.variantmeshdefinition",         20),
    # 7 Naval Marine Cards (distinct angles & marine meshes)
    @("gupta_mar_coastal_boatmen",    "gupta_forest_levy_spearmen.variantmeshdefinition",  -22),
    @("gupta_mar_dhanurdhara",        "gupta_dhanurdhara.variantmeshdefinition",           -26),
    @("gupta_mar_saurashtra_raiders", "gupta_khandadhara.variantmeshdefinition",           -24),
    @("gupta_mar_gujarat_boarders",   "gupta_gujarat_shield_bearers.variantmeshdefinition",-20),
    @("gupta_mar_sikhardhara",        "gupta_sikhardhara.variantmeshdefinition",           -22),
    @("gupta_mar_royal_mandira",      "gupta_mar_royal_mandira.variantmeshdefinition",      20),
    @("gupta_mar_artillery_crew",     "gupta_mar_artillery_crew.variantmeshdefinition",    -18)
)

$keys  = [string[]]($cardSpecs | ForEach-Object { $_[0] })
$vmds  = [string[]]($cardSpecs | ForEach-Object { Join-Path $vmdDir $_[1] })
$yaws  = [float[]]($cardSpecs | ForEach-Object { [float]$_[2] })

[AttilaCardRenderer]::RenderUnitCardBatch($keys, $vmds, $yaws, $outDir, $modRoot, $attData, "B8520E", "7D1616", "F2E8D5")

# War Elephants card: tint vanilla armoured Indian elephant cloth trim toward Gupta burnt saffron/gold
Add-Type -AssemblyName System.Drawing
$eleSrc = [System.Drawing.Bitmap]::FromFile((Join-Path $modRoot "vanilla_ref\ui_ref\att_est_armoured_indian_elephants.png"))
$eleOut = New-Object System.Drawing.Bitmap $eleSrc.Width, $eleSrc.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
for ($y = 0; $y -lt $eleSrc.Height; $y++) {
    for ($x = 0; $x -lt $eleSrc.Width; $x++) {
        $c = $eleSrc.GetPixel($x, $y)
        if ($c.A -gt 10) {
            # Warm saffron/gold boost on light/neutral caparison & howdah cloth
            $r = [Math]::Min(255, [int]($c.R * 1.12 + 8))
            $g = [Math]::Min(255, [int]($c.G * 0.98))
            $b = [Math]::Max(0,   [int]($c.B * 0.80))
            $eleOut.SetPixel($x, $y, [System.Drawing.Color]::FromArgb($c.A, $r, $g, $b))
        }
    }
}
$eleOut.Save((Join-Path $outDir "gupta_indian_war_elephants.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$eleOut.Dispose(); $eleSrc.Dispose()
Write-Host "[CARD] gupta_indian_war_elephants.png (64x152 RGBA)" -ForegroundColor Green
