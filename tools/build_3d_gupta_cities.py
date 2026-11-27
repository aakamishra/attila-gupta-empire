#!/usr/bin/env python3
"""
Procedural 3D Indian Gupta Campaign Map City Builder (RMV2 v6)
=============================================================
Replaces the Persian/Sassanid dome architecture (Group 0) inside Gupta's faction-scoped
campaign settlement RMV2s with custom 3D Indian Gupta Golden Age architecture:
  - Red-sandstone stepped Nagara Shikhara spires with golden Amalaka & Kalasha finials
  - Pillared Mandapa assembly halls with stepped burnt-saffron Phamsana roofs
  - Fortified red-sandstone battlements with Indian Torana arched gateways & chhatri towers
  - Sunken Vapi stepwell & lotus reflecting tanks, Ashokan-style Garuda victory pillars,
    Shreni bazaar colonnades with striped saffron/crimson awnings, and fluttering saffron Dhvaja pennants!

Preserves ALL non-architecture groups from each vanilla Eastern RMV2:
  - G1/trees (campaign_tree_atlas_diffuse.dds)
  - terrain ground shadow pad (type=87)
  - fluttering faction banner (type=60) & torch/smoke emitters (type=62)

Outputs:
  - rigidmodels/campaign/settlements/textures/gupta_city_atlas.dds   (512x512 DXT5, 10 mips)
  - rigidmodels/campaign/settlements/textures/gupta_city_atlas_n.dds (512x512 DXT5_NM, 10 mips)
  - 17 custom 3D Indian Gupta RMV2s in rigidmodels/campaign/settlements/gupta/
  - work/previews/gupta_city_atlas_qa.png   (texture atlas QA preview)
  - work/previews/gupta_3d_cities_qa.png    (3D software-rendered multi-city QA sheet!)
"""
import os, math, struct, subprocess, re

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GUPTA_RMV2_DIR = os.path.join(ROOT, "rigidmodels", "campaign", "settlements", "gupta")
TEX_DIR = os.path.join(ROOT, "rigidmodels", "campaign", "settlements", "textures")
QA_DIR = os.path.join(ROOT, "work", "previews")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)


# ==============================================================================
# 1. UV ATLAS GRID (4x4 tiles in 512x512 -> 128x128 per tile with safe padding)
# ==============================================================================
def tile_uv(col, row, pad=0.015):
    u0 = col * 0.25 + pad
    v0 = row * 0.25 + pad
    u1 = (col + 1) * 0.25 - pad
    v1 = (row + 1) * 0.25 - pad
    return (u0, v0, u1, v1)

UV_RED_STONE    = tile_uv(0, 0)  # Agra/Mathura red-sandstone ashlar masonry
UV_SHIKHARA     = tile_uv(1, 0)  # Ornate carved Nagara temple wall with bhumi tiers & gavaksa niches
UV_COLONNADE    = tile_uv(2, 0)  # Indian pillared arcade / recessed arched veranda
UV_HOUSE_WALL   = tile_uv(3, 0)  # Warm cream-ochre urban townhouse wall w/ jali windows
UV_SAFFRON_ROOF = tile_uv(0, 1)  # Burnt reddish-saffron & terracotta ribbed tiles
UV_DARK_TRIM    = tile_uv(1, 1)  # Deep maroon-terracotta carved sandstone trim/plinth
UV_GOLD         = tile_uv(2, 1)  # Burnished gilded bronze (Amalaka, Kalasha, Chhatri finials)
UV_FLAG         = tile_uv(3, 1)  # Saffron-crimson Gupta royal Dhvaja banner
UV_COURTYARD    = tile_uv(0, 2)  # Paved warm sandstone plaza flagstones
UV_WATER        = tile_uv(1, 2)  # Shimmering stepwell / lotus tank turquoise water
UV_AWNING       = tile_uv(2, 2)  # Striped saffron, crimson & ivory Indian bazaar awning
UV_TIMBER       = tile_uv(3, 2)  # Carved dark teakwood & brass studs
UV_MARBLE       = tile_uv(0, 3)  # Makrana ivory-cream marble & lotus balustrade
UV_BATTLEMENT   = tile_uv(1, 3)  # Red-sandstone fort parapet with rounded kangura merlons
UV_GATE         = tile_uv(2, 3)  # Carved Indian Torana / arched city gate with teak doors
UV_SPICES       = tile_uv(3, 3)  # Spice sacks, terracotta amphorae, bazaar wares


# ==============================================================================
# 2. PROCEDURAL 512x512 TEXTURE ATLAS + SOBEL NORMAL MAP + DXT5 ENCODER (C#)
# ==============================================================================
def build_textures_and_atlas():
    atlas_png = os.path.join(QA_DIR, "gupta_city_atlas_qa.png")
    atlas_dds = os.path.join(TEX_DIR, "gupta_city_atlas.dds")
    norm_dds  = os.path.join(TEX_DIR, "gupta_city_atlas_n.dds")

    cs_src = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

public static class GuptaCityAtlasGen {
    static int Clamp(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }
    static uint Hash(int x, int y, int s) {
        uint h = (uint)(x * 374761393 + y * 668265263 + s * 1442695041);
        h = (h ^ (h >> 13)) * 1274126177u;
        return h ^ (h >> 16);
    }
    static float Noise(int x, int y, int s) { return (Hash(x, y, s) & 0xFFFF) / 65535.0f; }

    public static Bitmap CreateAtlas() {
        Bitmap bmp = new Bitmap(512, 512, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(bmp)) {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Color.FromArgb(255, 168, 92, 54));

            // (0,0) RED_STONE: Mathura/Agra red-sandstone ashlar courses
            {
                int ox = 0, oy = 0;
                for (int row = 0; row < 8; row++) {
                    int y = oy + row * 16;
                    int off = (row % 2) * 16;
                    for (int col = -1; col < 5; col++) {
                        int x = ox + col * 32 + off;
                        float n = Noise(col + 10, row + 10, 1);
                        int r = Clamp((int)(182 + (n - 0.5f) * 34), 130, 220);
                        int gr = Clamp((int)(96 + (n - 0.5f) * 24), 65, 130);
                        int b = Clamp((int)(62 + (n - 0.5f) * 18), 40, 90);
                        int rx = Math.Max(ox, x + 1);
                        int rx2 = Math.Min(ox + 128, x + 31);
                        if (rx2 > rx) {
                            using (SolidBrush br = new SolidBrush(Color.FromArgb(255, r, gr, b)))
                                g.FillRectangle(br, rx, y + 1, rx2 - rx, 14);
                            using (Pen hi = new Pen(Color.FromArgb(80, 235, 168, 118), 1))
                                g.DrawLine(hi, rx, y + 1, rx2 - 1, y + 1);
                            using (Pen sh = new Pen(Color.FromArgb(130, 64, 28, 16), 1))
                                g.DrawLine(sh, rx, y + 15, rx2 - 1, y + 15);
                        }
                    }
                }
            }

            // (1,0) SHIKHARA: Ornate Gupta carved sandstone bhumi tiers + horseshoe gavaksa niches
            {
                int ox = 128, oy = 0;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 198, 128, 72)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                for (int row = 0; row < 4; row++) {
                    int y = oy + row * 32;
                    // Deep horizontal bhumi recess
                    using (SolidBrush sh = new SolidBrush(Color.FromArgb(255, 112, 54, 28)))
                        g.FillRectangle(sh, ox, y, 128, 5);
                    using (SolidBrush hi = new SolidBrush(Color.FromArgb(255, 224, 164, 102)))
                        g.FillRectangle(hi, ox, y + 5, 128, 4);
                    // Carved vertical ratha pilasters + horseshoe gavaksa niches
                    for (int col = 0; col < 4; col++) {
                        int x = ox + col * 32;
                        using (SolidBrush pil = new SolidBrush(Color.FromArgb(255, 212, 144, 84)))
                            g.FillRectangle(pil, x + 2, y + 9, 6, 22);
                        using (SolidBrush niche = new SolidBrush(Color.FromArgb(255, 134, 66, 34)))
                            g.FillEllipse(niche, x + 11, y + 12, 14, 16);
                        using (Pen arch = new Pen(Color.FromArgb(255, 236, 182, 118), 2))
                            g.DrawArc(arch, x + 10, y + 11, 16, 16, 180, 180);
                    }
                }
            }

            // (2,0) COLONNADE: Red-sandstone pillared mandapa arcade with shaded bays
            {
                int ox = 256, oy = 0;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 178, 98, 58)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                // Upper carved frieze & cornice
                using (SolidBrush top = new SolidBrush(Color.FromArgb(255, 142, 62, 34)))
                    g.FillRectangle(top, ox, oy, 128, 22);
                using (SolidBrush trim = new SolidBrush(Color.FromArgb(255, 228, 164, 104)))
                    g.FillRectangle(trim, ox, oy + 22, 128, 6);
                // Lower plinth
                using (SolidBrush bot = new SolidBrush(Color.FromArgb(255, 136, 62, 36)))
                    g.FillRectangle(bot, ox, oy + 108, 128, 20);
                // 3 Arched colonnade bays
                for (int i = 0; i < 3; i++) {
                    int bx = ox + 8 + i * 40;
                    using (SolidBrush dark = new SolidBrush(Color.FromArgb(255, 42, 22, 16))) {
                        g.FillRectangle(dark, bx + 6, oy + 46, 24, 62);
                        g.FillEllipse(dark, bx + 6, oy + 34, 24, 24);
                    }
                    using (Pen arch = new Pen(Color.FromArgb(255, 226, 154, 96), 3))
                        g.DrawArc(arch, bx + 5, oy + 33, 26, 26, 180, 180);
                    // Carved pillar + lotus capital
                    using (SolidBrush col = new SolidBrush(Color.FromArgb(255, 214, 140, 86)))
                        g.FillRectangle(col, bx - 4, oy + 34, 10, 74);
                    using (SolidBrush cap = new SolidBrush(Color.FromArgb(255, 236, 176, 114)))
                        g.FillRectangle(cap, bx - 6, oy + 28, 14, 8);
                }
            }

            // (3,0) HOUSE_WALL: Cream-ochre Gupta townhouse stucco + dark jali windows + red plinth
            {
                int ox = 384, oy = 0;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 224, 186, 138)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                // Red sandstone dado & terracotta roofline frieze
                using (SolidBrush dado = new SolidBrush(Color.FromArgb(255, 168, 84, 52)))
                    g.FillRectangle(dado, ox, oy + 96, 128, 32);
                using (SolidBrush eave = new SolidBrush(Color.FromArgb(255, 148, 62, 34)))
                    g.FillRectangle(eave, ox, oy, 128, 14);
                // 2 rows of dark teak-framed Indian jali windows
                for (int r = 0; r < 2; r++) {
                    int wy = oy + 24 + r * 36;
                    for (int c = 0; c < 3; c++) {
                        int wx = ox + 12 + c * 38;
                        using (SolidBrush fr = new SolidBrush(Color.FromArgb(255, 112, 48, 26)))
                            g.FillRectangle(fr, wx - 2, wy - 2, 24, 24);
                        using (SolidBrush win = new SolidBrush(Color.FromArgb(255, 48, 26, 18)))
                            g.FillRectangle(win, wx + 1, wy + 1, 18, 18);
                        using (Pen lat = new Pen(Color.FromArgb(255, 186, 128, 82), 1)) {
                            g.DrawLine(lat, wx + 10, wy + 1, wx + 10, wy + 19);
                            g.DrawLine(lat, wx + 1, wy + 10, wx + 19, wy + 10);
                        }
                    }
                }
            }

            // (0,1) SAFFRON_ROOF: Burnt reddish-saffron & terracotta Indian ribbed roof tiles
            {
                int ox = 0, oy = 128;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 196, 86, 36)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                for (int row = 0; row < 8; row++) {
                    int y = oy + row * 16;
                    for (int col = 0; col < 16; col++) {
                        int x = ox + col * 8;
                        float n = Noise(col + 30, row + 30, 2);
                        int r = Clamp((int)(208 + (n - 0.5f) * 34), 160, 242);
                        int gr = Clamp((int)(92 + (n - 0.5f) * 26), 58, 132);
                        int b = Clamp((int)(34 + (n - 0.5f) * 16), 18, 60);
                        using (SolidBrush tb = new SolidBrush(Color.FromArgb(255, r, gr, b)))
                            g.FillRectangle(tb, x + 1, y + 1, 6, 14);
                        using (Pen rib = new Pen(Color.FromArgb(120, 96, 34, 14), 1))
                            g.DrawLine(rib, x, y, x, y + 16);
                    }
                    using (Pen sh = new Pen(Color.FromArgb(140, 88, 30, 12), 2))
                        g.DrawLine(sh, ox, y + 15, ox + 128, y + 15);
                }
            }

            // (1,1) DARK_TRIM: Deep maroon-terracotta carved sandstone cornice & plinth
            {
                int ox = 128, oy = 128;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 132, 54, 34)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                for (int y = oy; y < oy + 128; y += 16) {
                    using (Pen hi = new Pen(Color.FromArgb(255, 184, 92, 56), 2))
                        g.DrawLine(hi, ox, y + 2, ox + 128, y + 2);
                    using (Pen sh = new Pen(Color.FromArgb(255, 74, 28, 16), 2))
                        g.DrawLine(sh, ox, y + 14, ox + 128, y + 14);
                    for (int x = ox; x < ox + 128; x += 16) {
                        using (SolidBrush d = new SolidBrush(Color.FromArgb(255, 162, 74, 44)))
                            g.FillRectangle(d, x + 3, y + 5, 10, 7);
                    }
                }
            }

            // (2,1) GOLD: Burnished temple gold / gilded bronze with vertical Amalaka fluting
            {
                int ox = 256, oy = 128;
                for (int x = 0; x < 128; x++) {
                    double wave = 0.5 + 0.5 * Math.Sin(x * Math.PI * 2.0 / 12.0);
                    int r = Clamp((int)(195 + wave * 56), 160, 255);
                    int gr = Clamp((int)(148 + wave * 64), 115, 224);
                    int b = Clamp((int)(52 + wave * 42), 30, 110);
                    using (Pen p = new Pen(Color.FromArgb(255, r, gr, b), 1))
                        g.DrawLine(p, ox + x, oy, ox + x, oy + 128);
                }
            }

            // (3,1) FLAG: Vibrant saffron-orange & deep crimson Gupta royal Dhvaja banner
            {
                int ox = 384, oy = 128;
                using (LinearGradientBrush lg = new LinearGradientBrush(
                    new Rectangle(ox, oy, 128, 128),
                    Color.FromArgb(255, 238, 116, 22),
                    Color.FromArgb(255, 188, 42, 18),
                    LinearGradientMode.Horizontal)) {
                    g.FillRectangle(lg, ox, oy, 128, 128);
                }
                using (Pen gold = new Pen(Color.FromArgb(255, 246, 206, 98), 6))
                    g.DrawRectangle(gold, ox + 6, oy + 6, 116, 116);
                // Golden sun/chakra emblem in center
                using (SolidBrush sun = new SolidBrush(Color.FromArgb(255, 248, 208, 96)))
                    g.FillEllipse(sun, ox + 42, oy + 42, 44, 44);
                using (SolidBrush core = new SolidBrush(Color.FromArgb(255, 212, 72, 18)))
                    g.FillEllipse(core, ox + 52, oy + 52, 24, 24);
            }

            // (0,2) COURTYARD: Paved warm sandstone plaza flagstones
            {
                int ox = 0, oy = 256;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 198, 146, 102)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                for (int r = 0; r < 8; r++) {
                    for (int c = 0; c < 8; c++) {
                        float n = Noise(c + 60, r + 60, 3);
                        int cr = Clamp((int)(202 + (n - 0.5f) * 26), 165, 230);
                        int cg = Clamp((int)(148 + (n - 0.5f) * 22), 118, 178);
                        int cb = Clamp((int)(104 + (n - 0.5f) * 18), 80, 130);
                        using (SolidBrush br = new SolidBrush(Color.FromArgb(255, cr, cg, cb)))
                            g.FillRectangle(br, ox + c * 16 + 1, oy + r * 16 + 1, 14, 14);
                    }
                }
                using (Pen border = new Pen(Color.FromArgb(140, 154, 72, 40), 2))
                    g.DrawRectangle(border, ox + 8, oy + 8, 112, 112);
            }

            // (1,2) WATER: Shimmering stepwell / lotus tank turquoise water with pink lotuses
            {
                int ox = 128, oy = 256;
                using (LinearGradientBrush wb = new LinearGradientBrush(
                    new Rectangle(ox, oy, 128, 128),
                    Color.FromArgb(255, 32, 134, 148),
                    Color.FromArgb(255, 22, 92, 112),
                    LinearGradientMode.ForwardDiagonal)) {
                    g.FillRectangle(wb, ox, oy, 128, 128);
                }
                for (int i = 0; i < 18; i++) {
                    int rx = ox + (int)(Noise(i, 1, 4) * 96);
                    int ry = oy + (int)(Noise(i, 2, 4) * 116);
                    using (Pen rip = new Pen(Color.FromArgb(95, 140, 224, 232), 2))
                        g.DrawLine(rip, rx, ry, rx + 26, ry);
                }
                // Subtle lotus lily pads + pink/gold blossoms
                int[,] pts = new int[,] { {28,32}, {84,42}, {52,88}, {96,94} };
                for (int i = 0; i < 4; i++) {
                    int lx = ox + pts[i,0], ly = oy + pts[i,1];
                    using (SolidBrush pad = new SolidBrush(Color.FromArgb(220, 44, 116, 62)))
                        g.FillEllipse(pad, lx - 8, ly - 8, 16, 16);
                    using (SolidBrush fl = new SolidBrush(Color.FromArgb(255, 242, 152, 168)))
                        g.FillEllipse(fl, lx - 4, ly - 4, 8, 8);
                }
            }

            // (2,2) AWNING: Striped saffron, deep crimson, and ivory bazaar awning cloth
            {
                int ox = 256, oy = 256;
                Color[] stripes = new Color[] {
                    Color.FromArgb(255, 224, 108, 28),
                    Color.FromArgb(255, 238, 214, 174),
                    Color.FromArgb(255, 164, 38, 28),
                    Color.FromArgb(255, 238, 214, 174)
                };
                for (int i = 0; i < 8; i++) {
                    using (SolidBrush sb = new SolidBrush(stripes[i % 4]))
                        g.FillRectangle(sb, ox + i * 16, oy, 16, 128);
                }
            }

            // (3,2) TIMBER: Carved dark teakwood planks with brass studs
            {
                int ox = 384, oy = 256;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 96, 54, 30)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                for (int i = 0; i < 8; i++) {
                    int x = ox + i * 16;
                    using (Pen p = new Pen(Color.FromArgb(255, 58, 30, 16), 2))
                        g.DrawLine(p, x, oy, x, oy + 128);
                    for (int y = oy + 16; y < oy + 128; y += 32) {
                        using (SolidBrush stud = new SolidBrush(Color.FromArgb(255, 218, 172, 74)))
                            g.FillEllipse(stud, x + 6, y, 4, 4);
                    }
                }
            }

            // (0,3) MARBLE: Makrana ivory-cream marble pillared royal arcade & gilded lotus frieze
            {
                int ox = 0, oy = 384;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 238, 224, 198)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                // Top carved sandstone/gold frieze & lower red-sandstone plinth
                using (SolidBrush top = new SolidBrush(Color.FromArgb(255, 196, 126, 74)))
                    g.FillRectangle(top, ox, oy, 128, 20);
                using (SolidBrush goldBand = new SolidBrush(Color.FromArgb(255, 232, 186, 98)))
                    g.FillRectangle(goldBand, ox, oy + 20, 128, 6);
                using (SolidBrush bot = new SolidBrush(Color.FromArgb(255, 176, 96, 58)))
                    g.FillRectangle(bot, ox, oy + 108, 128, 20);
                // 3 recessed Makrana marble arched bays with dark interiors
                for (int i = 0; i < 3; i++) {
                    int bx = ox + 8 + i * 40;
                    using (SolidBrush dark = new SolidBrush(Color.FromArgb(255, 58, 36, 26))) {
                        g.FillRectangle(dark, bx + 6, oy + 48, 24, 60);
                        g.FillEllipse(dark, bx + 6, oy + 36, 24, 24);
                    }
                    using (Pen arch = new Pen(Color.FromArgb(255, 214, 168, 94), 3))
                        g.DrawArc(arch, bx + 5, oy + 35, 26, 26, 180, 180);
                    using (SolidBrush cap = new SolidBrush(Color.FromArgb(255, 218, 178, 114)))
                        g.FillRectangle(cap, bx - 5, oy + 28, 12, 7);
                }
            }

            // (1,3) BATTLEMENTS: Red-sandstone Indian fort parapet with rounded kangura merlons
            {
                int ox = 128, oy = 384;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 178, 88, 54)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                // Top kangura rounded merlon band
                using (SolidBrush skySh = new SolidBrush(Color.FromArgb(255, 118, 46, 28)))
                    g.FillRectangle(skySh, ox, oy, 128, 26);
                for (int i = 0; i < 6; i++) {
                    int mx = ox + 3 + i * 21;
                    using (SolidBrush mer = new SolidBrush(Color.FromArgb(255, 210, 114, 68))) {
                        g.FillEllipse(mer, mx, oy + 2, 16, 18);
                        g.FillRectangle(mer, mx, oy + 10, 16, 18);
                    }
                    // Arrow slit
                    using (SolidBrush slit = new SolidBrush(Color.FromArgb(255, 52, 22, 14)))
                        g.FillRectangle(slit, mx + 6, oy + 44, 4, 24);
                }
                using (SolidBrush band = new SolidBrush(Color.FromArgb(255, 224, 156, 98)))
                    g.FillRectangle(band, ox, oy + 28, 128, 5);
                using (SolidBrush bot = new SolidBrush(Color.FromArgb(255, 142, 62, 36)))
                    g.FillRectangle(bot, ox, oy + 94, 128, 34);
            }

            // (2,3) GATE: Monumental carved red-sandstone Torana / arched city gateway
            {
                int ox = 256, oy = 384;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 184, 92, 54)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                // Ornate carved frame
                using (SolidBrush trim = new SolidBrush(Color.FromArgb(255, 224, 154, 94)))
                    g.FillRectangle(trim, ox + 10, oy + 10, 108, 12);
                // Deep dark teak double doors inside pointed Indian arch
                using (SolidBrush door = new SolidBrush(Color.FromArgb(255, 62, 32, 18))) {
                    g.FillEllipse(door, ox + 26, oy + 32, 76, 56);
                    g.FillRectangle(door, ox + 26, oy + 58, 76, 70);
                }
                using (Pen arch = new Pen(Color.FromArgb(255, 236, 174, 112), 4))
                    g.DrawArc(arch, ox + 24, oy + 30, 80, 60, 180, 180);
                using (Pen split = new Pen(Color.FromArgb(255, 32, 16, 10), 3))
                    g.DrawLine(split, ox + 64, oy + 34, ox + 64, oy + 128);
                // Brass door bosses
                for (int r = 0; r < 4; r++) {
                    for (int c = 0; c < 4; c++) {
                        using (SolidBrush st = new SolidBrush(Color.FromArgb(255, 218, 168, 72)))
                            g.FillEllipse(st, ox + 34 + c * 18, oy + 58 + r * 16, 4, 4);
                    }
                }
            }

            // (3,3) SPICES: Spice sacks, terracotta jars & market baskets
            {
                int ox = 384, oy = 384;
                using (SolidBrush bg = new SolidBrush(Color.FromArgb(255, 192, 146, 102)))
                    g.FillRectangle(bg, ox, oy, 128, 128);
                Color[] wares = new Color[] {
                    Color.FromArgb(255, 232, 162, 34), // turmeric
                    Color.FromArgb(255, 186, 52, 28),  // saffron/chilli
                    Color.FromArgb(255, 58, 78, 136),  // indigo
                    Color.FromArgb(255, 164, 96, 52)   // burlap/cinnamon
                };
                for (int r = 0; r < 4; r++) {
                    for (int c = 0; c < 4; c++) {
                        int x = ox + 6 + c * 30;
                        int y = oy + 6 + r * 30;
                        using (SolidBrush rim = new SolidBrush(Color.FromArgb(255, 128, 72, 38)))
                            g.FillEllipse(rim, x, y, 24, 24);
                        using (SolidBrush fill = new SolidBrush(wares[(r * 4 + c) % 4]))
                            g.FillEllipse(fill, x + 3, y + 3, 18, 18);
                    }
                }
            }
        }

        // Add subtle organic sandstone grain across the entire atlas so nothing looks plastic!
        for (int y = 0; y < 512; y++) {
            for (int x = 0; x < 512; x++) {
                Color c = bmp.GetPixel(x, y);
                int j = (int)((Noise(x, y, 99) - 0.5f) * 14.0f);
                bmp.SetPixel(x, y, Color.FromArgb(255,
                    Clamp(c.R + j, 0, 255),
                    Clamp(c.G + j, 0, 255),
                    Clamp(c.B + j, 0, 255)));
            }
        }
        return bmp;
    }

    public static Bitmap CreateNormalMap(Bitmap diff) {
        int w = diff.Width, h = diff.Height;
        float[,] lum = new float[w, h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) {
                Color c = diff.GetPixel(x, y);
                lum[x, y] = (0.299f * c.R + 0.587f * c.G + 0.114f * c.B) / 255.0f;
            }
        Bitmap nrm = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        float strength = 2.4f;
        for (int y = 0; y < h; y++) {
            int ym = (y - 1 + h) % h, yp = (y + 1) % h;
            for (int x = 0; x < w; x++) {
                int xm = (x - 1 + w) % w, xp = (x + 1) % w;
                float dx = (lum[xp, y] - lum[xm, y]) * strength;
                float dy = (lum[x, yp] - lum[x, ym]) * strength;
                float nx = -dx, ny = -dy, nz = 1.0f;
                float inv = 1.0f / (float)Math.Sqrt(nx * nx + ny * ny + nz * nz);
                nx *= inv; ny *= inv;
                int bx = Clamp((int)(nx * 127.0f + 128.0f), 0, 255);
                int by = Clamp((int)(ny * 127.0f + 128.0f), 0, 255);
                // Attila DXT5_NM swizzle: A = nx, G = ny, R = 255, B = 0!
                nrm.SetPixel(x, y, Color.FromArgb(bx, 255, by, 0));
            }
        }
        return nrm;
    }

    private static byte[] EncodeDxt5Mip(Bitmap bmp) {
        int w = bmp.Width, h = bmp.Height;
        int bw = Math.Max(1, w / 4), bh = Math.Max(1, h / 4);
        byte[] outBuf = new byte[bw * bh * 16];
        int pos = 0;
        int[] pr = new int[16], pg = new int[16], pb = new int[16], pa = new int[16];
        for (int by = 0; by < bh; by++) {
            for (int bx = 0; bx < bw; bx++) {
                int minA = 255, maxA = 0;
                int minR = 255, minG = 255, minB = 255, maxR = 0, maxG = 0, maxB = 0;
                for (int py = 0; py < 4; py++) {
                    int yy = Math.Min(h - 1, by * 4 + py);
                    for (int px = 0; px < 4; px++) {
                        int xx = Math.Min(w - 1, bx * 4 + px);
                        Color c = bmp.GetPixel(xx, yy);
                        int i = py * 4 + px;
                        pr[i] = c.R; pg[i] = c.G; pb[i] = c.B; pa[i] = c.A;
                        if (c.A < minA) minA = c.A; if (c.A > maxA) maxA = c.A;
                        if (c.R < minR) minR = c.R; if (c.R > maxR) maxR = c.R;
                        if (c.G < minG) minG = c.G; if (c.G > maxG) maxG = c.G;
                        if (c.B < minB) minB = c.B; if (c.B > maxB) maxB = c.B;
                    }
                }
                // Alpha block (8 bytes)
                byte a0 = (byte)maxA, a1 = (byte)minA;
                if (a0 == a1) { if (a0 < 255) a0++; else a1--; }
                outBuf[pos++] = a0; outBuf[pos++] = a1;
                int[] apal = new int[8];
                apal[0] = a0; apal[1] = a1;
                for (int k = 1; k <= 6; k++) apal[k + 1] = ((7 - k) * a0 + k * a1) / 7;
                ulong abits = 0;
                for (int i = 0; i < 16; i++) {
                    int best = 0, bestD = 999999;
                    for (int k = 0; k < 8; k++) {
                        int d = Math.Abs(pa[i] - apal[k]);
                        if (d < bestD) { bestD = d; best = k; }
                    }
                    abits |= ((ulong)best << (3 * i));
                }
                for (int k = 0; k < 6; k++) outBuf[pos++] = (byte)((abits >> (8 * k)) & 0xFF);

                // Color block (8 bytes, 4-color mode c0 >= c1)
                ushort c0 = (ushort)(((maxR >> 3) << 11) | ((maxG >> 2) << 5) | (maxB >> 3));
                ushort c1 = (ushort)(((minR >> 3) << 11) | ((minG >> 2) << 5) | (minB >> 3));
                if (c0 < c1) { ushort t = c0; c0 = c1; c1 = t; }
                if (c0 == c1 && c0 < 0xFFFF) c0++;
                outBuf[pos++] = (byte)(c0 & 0xFF); outBuf[pos++] = (byte)(c0 >> 8);
                outBuf[pos++] = (byte)(c1 & 0xFF); outBuf[pos++] = (byte)(c1 >> 8);
                int r0 = ((c0 >> 11) & 31) * 255 / 31, g0 = ((c0 >> 5) & 63) * 255 / 63, b0 = (c0 & 31) * 255 / 31;
                int r1 = ((c1 >> 11) & 31) * 255 / 31, g1 = ((c1 >> 5) & 63) * 255 / 63, b1 = (c1 & 31) * 255 / 31;
                int[] cr = { r0, r1, (2*r0+r1)/3, (r0+2*r1)/3 };
                int[] cg = { g0, g1, (2*g0+g1)/3, (g0+2*g1)/3 };
                int[] cb = { b0, b1, (2*b0+b1)/3, (b0+2*b1)/3 };
                uint cbits = 0;
                for (int i = 0; i < 16; i++) {
                    int best = 0, bestD = int.MaxValue;
                    for (int k = 0; k < 4; k++) {
                        int dr = pr[i] - cr[k], dg = pg[i] - cg[k], db = pb[i] - cb[k];
                        int d = dr*dr + dg*dg + db*db;
                        if (d < bestD) { bestD = d; best = k; }
                    }
                    cbits |= ((uint)best << (2 * i));
                }
                outBuf[pos++] = (byte)(cbits & 0xFF);
                outBuf[pos++] = (byte)((cbits >> 8) & 0xFF);
                outBuf[pos++] = (byte)((cbits >> 16) & 0xFF);
                outBuf[pos++] = (byte)((cbits >> 24) & 0xFF);
            }
        }
        return outBuf;
    }

    public static void WriteDxt5Dds(Bitmap src, string outPath, int mipCount) {
        using (BinaryWriter bw = new BinaryWriter(File.Open(outPath, FileMode.Create))) {
            bw.Write(System.Text.Encoding.ASCII.GetBytes("DDS "));
            bw.Write((uint)124);
            bw.Write((uint)0x000A1007); // CAPS|HEIGHT|WIDTH|PIXELFORMAT|MIPMAPCOUNT|LINEARSIZE
            bw.Write((uint)src.Height);
            bw.Write((uint)src.Width);
            bw.Write((uint)(Math.Max(1, src.Width / 4) * Math.Max(1, src.Height / 4) * 16));
            bw.Write((uint)0);
            bw.Write((uint)mipCount);
            for (int i = 0; i < 11; i++) bw.Write((uint)0);
            bw.Write((uint)32);
            bw.Write((uint)0x4); // DDPF_FOURCC
            bw.Write(System.Text.Encoding.ASCII.GetBytes("DXT5"));
            for (int i = 0; i < 5; i++) bw.Write((uint)0);
            bw.Write((uint)0x401008); // COMPLEX|TEXTURE|MIPMAP
            for (int i = 0; i < 4; i++) bw.Write((uint)0);

            int mw = src.Width, mh = src.Height;
            for (int m = 0; m < mipCount; m++) {
                using (Bitmap mb = new Bitmap(mw, mh, PixelFormat.Format32bppArgb)) {
                    using (Graphics g = Graphics.FromImage(mb)) {
                        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                        g.DrawImage(src, 0, 0, mw, mh);
                    }
                    bw.Write(EncodeDxt5Mip(mb));
                }
                mw = Math.Max(1, mw / 2);
                mh = Math.Max(1, mh / 2);
            }
        }
    }

    public static void GenerateAll(string qaPng, string diffDds, string normDds) {
        using (Bitmap diff = CreateAtlas()) {
            diff.Save(qaPng, ImageFormat.Png);
            WriteDxt5Dds(diff, diffDds, 10);
            using (Bitmap norm = CreateNormalMap(diff)) {
                WriteDxt5Dds(norm, normDds, 10);
            }
        }
    }
}
"""
    ps = f"""
Add-Type -TypeDefinition @'
{cs_src}
'@ -ReferencedAssemblies System.Drawing
[GuptaCityAtlasGen]::GenerateAll('{atlas_png}', '{atlas_dds}', '{norm_dds}')
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    print(f"[TEX ] Built {os.path.relpath(atlas_dds, ROOT)} & {os.path.relpath(norm_dds, ROOT)} (512x512 DXT5, 10 mips)")


# ==============================================================================
# 3. 3D MESH BUILDER WITH AUTHENTIC INDIAN GUPTA ARCHITECTURAL PRIMITIVES
# ==============================================================================
def float_to_f16(val: float) -> int:
    f = struct.unpack("<I", struct.pack("<f", float(val)))[0]
    sign = (f >> 16) & 0x8000
    exp = ((f >> 23) & 0xFF) - 127 + 15
    mant = f & 0x007FFFFF
    if exp <= 0:
        if exp < -10:
            return sign
        mant = (mant | 0x00800000) >> (1 - exp)
        return sign | ((mant + 0x00001000) >> 13)
    elif exp >= 31:
        return sign | 0x7C00
    return sign | (exp << 10) | ((mant + 0x00001000) >> 13)

def pack_norm_u8(nx, ny, nz):
    l = math.sqrt(nx*nx + ny*ny + nz*nz)
    if l < 1e-6: nx, ny, nz = 0.0, 1.0, 0.0
    else: nx, ny, nz = nx/l, ny/l, nz/l
    def c(v): return max(0, min(255, int(round(v * 127.0 + 127.0))))
    return bytes([c(nx), c(ny), c(nz), 0])


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.indices = []

    def add_quad(self, p0, p1, p2, p3, uv_rect):
        u0, v0, u1, v1 = uv_rect
        ex, ey, ez = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
        fx, fy, fz = p3[0]-p0[0], p3[1]-p0[1], p3[2]-p0[2]
        nx = ey*fz - ez*fy
        ny = ez*fx - ex*fz
        nz = ex*fy - ey*fx
        base = len(self.verts)
        for p, (u, v) in zip((p0, p1, p2, p3), ((u0, v1), (u1, v1), (u1, v0), (u0, v0))):
            self.verts.append((p[0], p[1], p[2], u, v, nx, ny, nz, ex, ey, ez, fx, fy, fz))
        self.indices.extend([base, base+1, base+2, base, base+2, base+3])

    def add_tri(self, p0, p1, p2, uv0, uv1, uv2):
        ex, ey, ez = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
        fx, fy, fz = p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2]
        nx = ey*fz - ez*fy
        ny = ez*fx - ex*fz
        nz = ex*fy - ey*fx
        base = len(self.verts)
        for p, (u, v) in ((p0, uv0), (p1, uv1), (p2, uv2)):
            self.verts.append((p[0], p[1], p[2], u, v, nx, ny, nz, ex, ey, ez, fx, fy, fz))
        self.indices.extend([base, base+1, base+2])

    def add_box(self, cx, y0, cz, wx, hy, wz, uv_side, uv_top=None, uv_front=None):
        if uv_top is None: uv_top = uv_side
        if uv_front is None: uv_front = uv_side
        x0, x1 = cx - wx*0.5, cx + wx*0.5
        z0, z1 = cz - wz*0.5, cz + wz*0.5
        y1 = y0 + hy
        self.add_quad((x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1), uv_front) # +Z front
        self.add_quad((x1,y0,z0), (x0,y0,z0), (x0,y1,z0), (x1,y1,z0), uv_side)  # -Z back
        self.add_quad((x1,y0,z1), (x1,y0,z0), (x1,y1,z0), (x1,y1,z1), uv_side)  # +X right
        self.add_quad((x0,y0,z0), (x0,y0,z1), (x0,y1,z1), (x0,y1,z0), uv_side)  # -X left
        self.add_quad((x0,y1,z1), (x1,y1,z1), (x1,y1,z0), (x0,y1,z0), uv_top)   # +Y top

    def add_frustum(self, cx, y0, cz, w_bot, d_bot, w_top, d_top, hy, uv_side, uv_top=None):
        if uv_top is None: uv_top = uv_side
        hb_x, hb_z = w_bot*0.5, d_bot*0.5
        ht_x, ht_z = w_top*0.5, d_top*0.5
        y1 = y0 + hy
        b0, b1, b2, b3 = (cx-hb_x,y0,cz+hb_z), (cx+hb_x,y0,cz+hb_z), (cx+hb_x,y0,cz-hb_z), (cx-hb_x,y0,cz-hb_z)
        t0, t1, t2, t3 = (cx-ht_x,y1,cz+ht_z), (cx+ht_x,y1,cz+ht_z), (cx+ht_x,y1,cz-ht_z), (cx-ht_x,y1,cz-ht_z)
        self.add_quad(b0, b1, t1, t0, uv_side)
        self.add_quad(b1, b2, t2, t1, uv_side)
        self.add_quad(b2, b3, t3, t2, uv_side)
        self.add_quad(b3, b0, t0, t3, uv_side)
        if w_top > 0.01 and d_top > 0.01:
            self.add_quad(t0, t1, t2, t3, uv_top)

    def add_cyl(self, cx, y0, cz, r_bot, r_top, hy, segs, uv_rect):
        y1 = y0 + hy
        u0, v0, u1, v1 = uv_rect
        for i in range(segs):
            a0 = 2.0 * math.pi * i / segs
            a1 = 2.0 * math.pi * (i + 1) / segs
            p0 = (cx + r_bot*math.cos(a0), y0, cz + r_bot*math.sin(a0))
            p1 = (cx + r_bot*math.cos(a1), y0, cz + r_bot*math.sin(a1))
            p2 = (cx + r_top*math.cos(a1), y1, cz + r_top*math.sin(a1))
            p3 = (cx + r_top*math.cos(a0), y1, cz + r_top*math.sin(a0))
            self.add_quad(p0, p1, p2, p3, uv_rect)
        if r_top > 0.006:
            tc = (cx, y1, cz)
            um, vm = (u0+u1)*0.5, (v0+v1)*0.5
            for i in range(segs):
                a0 = 2.0 * math.pi * i / segs
                a1 = 2.0 * math.pi * (i + 1) / segs
                p0 = (cx + r_top*math.cos(a0), y1, cz + r_top*math.sin(a0))
                p1 = (cx + r_top*math.cos(a1), y1, cz + r_top*math.sin(a1))
                self.add_tri(tc, p1, p0, (um, vm), (u1, v0), (u0, v0))

    def add_flag(self, cx, y0, cz, pole_h, flag_w):
        """Double-sided fluttering saffron Gupta Dhvaja pennant."""
        self.add_cyl(cx, y0, cz, 0.016, 0.011, pole_h, 6, UV_GOLD)
        fx0, fx1, fx2 = cx + 0.012, cx + flag_w * 0.52, cx + flag_w
        fy_top = y0 + pole_h - 0.01
        fy_bot = y0 + pole_h * 0.42
        fy_mid = (fy_top + fy_bot) * 0.5
        pA = (fx0, fy_top, cz)
        pB = (fx0, fy_bot, cz)
        pC = (fx1, fy_top - 0.02, cz + 0.035)
        pD = (fx1, fy_bot + 0.04, cz + 0.035)
        pTip = (fx2, fy_mid + 0.015, cz - 0.025)
        u0, v0, u1, v1 = UV_FLAG
        um = (u0 + u1) * 0.5
        vm = (v0 + v1) * 0.5
        self.add_quad(pB, pD, pC, pA, UV_FLAG)
        self.add_tri(pD, pTip, pC, (um, v1), (u1, vm), (um, v0))
        self.add_quad(pA, pC, pD, pB, UV_FLAG)
        self.add_tri(pC, pTip, pD, (um, v0), (u1, vm), (um, v1))

    def add_nagara_shikhara(self, cx, y0, cz, base_w, height, tiers=5, with_flag=True):
        """Signature curved parabolic Gupta Rekha-Prasada Nagara Shikhara + Amalaka + Kalasha."""
        cur_y = y0
        for i in range(tiers):
            t0 = i / float(tiers)
            t1 = (i + 1) / float(tiers)
            w0 = base_w * (1.0 - 0.66 * (t0 ** 1.45))
            w1 = base_w * (1.0 - 0.66 * (t1 ** 1.45))
            dh = height / float(tiers)
            self.add_frustum(cx, cur_y, cz, w0, w0, w1, w1, dh * 0.80, UV_SHIKHARA, UV_DARK_TRIM)
            self.add_box(cx, cur_y + dh * 0.76, cz, w1 * 1.09, dh * 0.24, w1 * 1.09, UV_DARK_TRIM, UV_DARK_TRIM)
            # Central vertical ratha projection strips
            rw = w0 * 0.36
            self.add_box(cx, cur_y, cz, rw, dh * 0.90, w0 * 1.07, UV_SHIKHARA, UV_DARK_TRIM)
            self.add_box(cx, cur_y, cz, w0 * 1.07, dh * 0.90, rw, UV_SHIKHARA, UV_DARK_TRIM)
            cur_y += dh
        top_w = base_w * 0.34
        neck_h = height * 0.08
        self.add_cyl(cx, cur_y, cz, top_w * 0.42, top_w * 0.42, neck_h, 8, UV_DARK_TRIM)
        cur_y += neck_h
        # Fluted gilded Amalaka disc
        am_h = height * 0.12
        am_r = top_w * 0.66
        self.add_cyl(cx, cur_y, cz, am_r * 0.72, am_r, am_h * 0.5, 10, UV_GOLD)
        self.add_cyl(cx, cur_y + am_h * 0.5, cz, am_r, am_r * 0.60, am_h * 0.5, 10, UV_GOLD)
        cur_y += am_h
        # Kalasha pinnacle
        kal_h = height * 0.15
        self.add_cyl(cx, cur_y, cz, am_r * 0.32, am_r * 0.40, kal_h * 0.45, 8, UV_GOLD)
        self.add_cyl(cx, cur_y + kal_h * 0.45, cz, am_r * 0.40, 0.012, kal_h * 0.55, 8, UV_GOLD)
        cur_y += kal_h
        if with_flag:
            self.add_flag(cx, cur_y - 0.03, cz, height * 0.36, base_w * 0.42)

    def add_chhatri_tower(self, cx, y0, cz, w, body_h, with_flag=False):
        """Indian fort corner bastion tower topped by a 4-pillar marble/sandstone Chhatri cupola + golden finial."""
        self.add_box(cx, y0, cz, w, body_h, w, UV_RED_STONE, UV_COURTYARD)
        self.add_box(cx, y0 + body_h - 0.08, cz, w * 1.08, 0.10, w * 1.08, UV_BATTLEMENT, UV_COURTYARD)
        top_y = y0 + body_h + 0.02
        # 4 corner chhatri pillars
        cw = w * 0.64
        ph = w * 0.46
        off = cw * 0.38
        for dx in (-off, off):
            for dz in (-off, off):
                self.add_box(cx + dx, top_y, cz + dz, w * 0.12, ph, w * 0.12, UV_MARBLE, UV_DARK_TRIM)
        # Stepped terracotta-saffron chhatri roof + golden kalasha
        self.add_box(cx, top_y + ph, cz, cw * 1.16, 0.05, cw * 1.16, UV_DARK_TRIM, UV_SAFFRON_ROOF)
        self.add_frustum(cx, top_y + ph + 0.05, cz, cw * 1.05, cw * 1.05, cw * 0.35, cw * 0.35, w * 0.36, UV_SAFFRON_ROOF, UV_GOLD)
        self.add_cyl(cx, top_y + ph + 0.05 + w * 0.36, cz, w * 0.10, 0.012, w * 0.22, 8, UV_GOLD)
        if with_flag:
            self.add_flag(cx, top_y + ph + 0.05 + w * 0.52, cz, 0.32, 0.24)

    def add_mandapa_hall(self, cx, y0, cz, wx, wz, wall_h, roof_steps=3, wall_uv=UV_COLONNADE):
        """Pillared Indian Mandapa / Rajabhavana hall with stepped burnt-saffron Phamsana pyramidal roof."""
        # Plinth
        self.add_box(cx, y0, cz, wx * 1.08, 0.10, wz * 1.08, UV_DARK_TRIM, UV_COURTYARD)
        y = y0 + 0.10
        # Colonnaded main body
        self.add_box(cx, y, cz, wx, wall_h, wz, wall_uv, UV_DARK_TRIM)
        y += wall_h
        # Overhanging chhajja sandstone eaves
        self.add_box(cx, y, cz, wx * 1.12, 0.05, wz * 1.12, UV_DARK_TRIM, UV_SAFFRON_ROOF)
        y += 0.05
        # Stepped Phamsana pyramidal terracotta-saffron roof
        for s in range(roof_steps):
            f0 = 1.04 - 0.28 * s
            f1 = max(0.18, 1.04 - 0.28 * (s + 1))
            sh = 0.13
            self.add_frustum(cx, y, cz, wx * f0, wz * f0, wx * f1, wz * f1, sh, UV_SAFFRON_ROOF, UV_DARK_TRIM)
            y += sh
        # Ridge golden finials
        self.add_cyl(cx, y, cz, 0.07, 0.012, 0.14, 8, UV_GOLD)
        if wx > wz * 1.25:
            self.add_cyl(cx - wx * 0.18, y, cz, 0.05, 0.010, 0.10, 6, UV_GOLD)
            self.add_cyl(cx + wx * 0.18, y, cz, 0.05, 0.010, 0.10, 6, UV_GOLD)

    def add_indian_house(self, cx, y0, cz, wx, wz, h, style=0):
        """Gupta urban courtyard house with red-sandstone plinth, cream-ochre walls, and terracotta pitched/stepped roof."""
        uv_w = UV_HOUSE_WALL if style % 2 == 0 else UV_COLONNADE
        self.add_box(cx, y0, cz, wx, h, wz, uv_w, UV_DARK_TRIM)
        self.add_box(cx, y0 + h, cz, wx * 1.08, 0.04, wz * 1.08, UV_DARK_TRIM, UV_SAFFRON_ROOF)
        self.add_frustum(cx, y0 + h + 0.04, cz, wx * 1.02, wz * 1.02, wx * 0.42, wz * 0.42, 0.14 + (style % 3) * 0.03, UV_SAFFRON_ROOF, UV_DARK_TRIM)

    def add_torana_gate(self, cx, y0, cz, w, h):
        """Monumental red-sandstone Indian arched city gatehouse + Sanchi-style Torana lintel beams!"""
        self.add_box(cx, y0, cz, w, h, 0.46, UV_RED_STONE, UV_COURTYARD, uv_front=UV_GATE)
        # Twin flanking gate piers + battlements
        self.add_box(cx - w * 0.46, y0, cz + 0.06, 0.28, h + 0.16, 0.56, UV_BATTLEMENT, UV_COURTYARD)
        self.add_box(cx + w * 0.46, y0, cz + 0.06, 0.28, h + 0.16, 0.56, UV_BATTLEMENT, UV_COURTYARD)
        # Double curved Torana architrave lintels above gate
        self.add_box(cx, y0 + h + 0.02, cz + 0.14, w * 1.24, 0.07, 0.18, UV_DARK_TRIM, UV_SAFFRON_ROOF)
        self.add_box(cx, y0 + h + 0.14, cz + 0.14, w * 1.10, 0.07, 0.16, UV_SHIKHARA, UV_GOLD)
        # Golden kalasha & central chakra crest
        self.add_cyl(cx, y0 + h + 0.21, cz + 0.14, 0.07, 0.015, 0.14, 8, UV_GOLD)

    def add_garuda_pillar(self, cx, y0, cz, h=0.72):
        """Ashokan / Gupta Iron & Sandstone Garuda Victory Pillar."""
        self.add_box(cx, y0, cz, 0.22, 0.10, 0.22, UV_DARK_TRIM, UV_MARBLE)
        self.add_cyl(cx, y0 + 0.10, cz, 0.065, 0.052, h, 8, UV_MARBLE)
        self.add_cyl(cx, y0 + 0.10 + h, cz, 0.09, 0.06, 0.08, 8, UV_GOLD)
        self.add_cyl(cx, y0 + 0.18 + h, cz, 0.05, 0.015, 0.10, 8, UV_GOLD)

    def add_stepwell_tank(self, cx, y0, cz, wx, wz):
        """Sunken Vapi stepwell / lotus tank with stepped sandstone rim and turquoise water."""
        self.add_box(cx, y0, cz, wx, 0.12, wz, UV_DARK_TRIM, UV_COURTYARD)
        self.add_box(cx, y0 + 0.06, cz, wx * 0.84, 0.07, wz * 0.84, UV_RED_STONE, UV_WATER)
        # 4 corner stone lamp-posts / lotus bollards
        for dx in (-wx * 0.44, wx * 0.44):
            for dz in (-wz * 0.44, wz * 0.44):
                self.add_box(cx + dx, y0 + 0.12, cz + dz, 0.10, 0.14, 0.10, UV_MARBLE, UV_GOLD)

    def add_fort_walls(self, y0, half_x, half_z, wall_h, gate_front=True, towers=True, tower_h=0.64):
        """Red-sandstone Indian perimeter curtain wall with rounded kangura battlements & corner chhatri towers."""
        t = 0.24
        # Back wall (-Z)
        self.add_box(0.0, y0, -half_z, half_x * 2.0, wall_h, t, UV_BATTLEMENT, UV_COURTYARD)
        # Left & Right walls
        self.add_box(-half_x, y0, 0.0, t, wall_h, half_z * 2.0, UV_BATTLEMENT, UV_COURTYARD)
        self.add_box( half_x, y0, 0.0, t, wall_h, half_z * 2.0, UV_BATTLEMENT, UV_COURTYARD)
        # Front wall (+Z) with central Torana gateway opening
        if gate_front:
            gw = 0.92
            seg_w = (half_x * 2.0 - gw) * 0.5
            self.add_box(-half_x + seg_w * 0.5, y0, half_z, seg_w, wall_h, t, UV_BATTLEMENT, UV_COURTYARD)
            self.add_box( half_x - seg_w * 0.5, y0, half_z, seg_w, wall_h, t, UV_BATTLEMENT, UV_COURTYARD)
            self.add_torana_gate(0.0, y0, half_z, gw, wall_h + 0.16)
        else:
            self.add_box(0.0, y0, half_z, half_x * 2.0, wall_h, t, UV_BATTLEMENT, UV_COURTYARD)
        if towers:
            for sx in (-half_x, half_x):
                for sz in (-half_z, half_z):
                    self.add_chhatri_tower(sx, y0, sz, 0.52, tower_h, with_flag=(sz > 0 and sx > 0))


# ==============================================================================
# 4. DESIGN EACH INDIAN GUPTA CITY & LANDMARK SETTLEMENT BLOCK
#    Exact vanilla footprint: X:[-2.65,+2.65], Z:[-2.40,+2.65], foundation Y=-0.26
# ==============================================================================
def build_city_major(tier: int) -> MeshBuilder:
    """Major Provincial Capital (Tier 0..3: Small Nagara -> Nagara -> Large Nagara -> Imperial Mahanagara)."""
    m = MeshBuilder()
    # Ground-sunk red-sandstone citadel platform (Y=-0.26..0.10)
    pw = 4.95 + tier * 0.14
    pd = 4.75 + tier * 0.12
    m.add_box(0.0, -0.26, 0.10, pw, 0.36, pd, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.10

    # Fortified red-sandstone walls scaling with tier!
    wall_h = 0.36 + tier * 0.08
    tower_h = 0.54 + tier * 0.10
    m.add_fort_walls(y0, pw * 0.46, pd * 0.45, wall_h, gate_front=True, towers=(tier >= 1), tower_h=tower_h)
    if tier == 0:
        # Tier 0: compact corner sandstone bastions (no tall towers yet)
        for sx in (-pw * 0.46, pw * 0.46):
            for sz in (-pd * 0.45, pd * 0.45):
                m.add_box(sx, y0, sz, 0.42, 0.48, 0.42, UV_BATTLEMENT, UV_COURTYARD)

    # Raised inner royal acropolis terrace
    m.add_box(0.0, y0, -0.28, 2.75 + tier * 0.18, 0.14, 2.25 + tier * 0.10, UV_DARK_TRIM, UV_COURTYARD)
    yt = y0 + 0.14

    if tier == 0:
        # Small Nagara (Pura at Turn 1!): Central Mandapa Hall + iconic Nagara Shikhara + courtyard houses
        m.add_mandapa_hall(-0.52, yt, -0.22, 1.32, 1.05, 0.34, roof_steps=3)
        m.add_box(0.76, yt, -0.35, 0.78, 0.30, 0.78, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara(0.76, yt + 0.30, -0.35, 0.72, 0.82, tiers=5, with_flag=True)
        # Flanking Gupta courtyard townhouses
        for (hx, hz, hw, hd, hh, st) in [
            (-1.55, 0.95, 0.85, 0.68, 0.30, 0),
            ( 1.55, 0.95, 0.82, 0.68, 0.32, 1),
            (-1.68, -0.45, 0.72, 0.82, 0.28, 2),
            ( 1.68, -0.45, 0.72, 0.82, 0.30, 0),
            (-1.25, -1.48, 0.82, 0.58, 0.28, 1),
            ( 1.15, -1.48, 0.82, 0.58, 0.26, 2),
        ]:
            m.add_indian_house(hx, y0, hz, hw, hd, hh, st)
        # Small stepped well in front plaza
        m.add_stepwell_tank(0.0, y0, 1.08, 0.82, 0.64)

    elif tier == 1:
        # Nagara (Tier 2): Two-storey Rajabhavana + tall 6-tier Shikhara + larger stepwell + denser streets
        m.add_mandapa_hall(-0.62, yt, -0.28, 1.48, 1.16, 0.42, roof_steps=3)
        m.add_box(0.84, yt, -0.38, 0.88, 0.34, 0.88, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara(0.84, yt + 0.34, -0.38, 0.82, 0.98, tiers=6, with_flag=True)
        m.add_stepwell_tank(0.0, y0, 1.08, 1.10, 0.78)
        m.add_garuda_pillar(-0.78, y0, 1.25, 0.58)
        for (hx, hz, hw, hd, hh, st) in [
            (-1.62, 1.05, 0.88, 0.74, 0.36, 0),
            ( 1.62, 1.05, 0.88, 0.74, 0.36, 1),
            (-1.74, -0.25, 0.76, 0.90, 0.34, 2),
            ( 1.74, -0.25, 0.76, 0.90, 0.34, 0),
            (-1.45, -1.45, 0.92, 0.62, 0.34, 1),
            ( 1.45, -1.45, 0.92, 0.62, 0.34, 2),
            ( 0.00, -1.55, 0.95, 0.56, 0.32, 0),
        ]:
            m.add_indian_house(hx, y0, hz, hw, hd, hh, st)

    elif tier == 2:
        # Large Nagara (Tier 3): Twin flanking Nagara Shikharas + Grand Mahamandapa Palace + lotus tank
        m.add_mandapa_hall(0.0, yt, -0.10, 1.62, 1.15, 0.46, roof_steps=3, wall_uv=UV_MARBLE)
        # Main Shikhara behind palace + secondary eastern spire
        m.add_box(-0.72, yt, -0.88, 0.88, 0.36, 0.88, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara(-0.72, yt + 0.36, -0.88, 0.84, 1.08, tiers=6, with_flag=True)
        m.add_box( 0.88, yt, -0.84, 0.72, 0.30, 0.72, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara( 0.88, yt + 0.30, -0.84, 0.68, 0.86, tiers=5, with_flag=True)
        m.add_stepwell_tank(0.0, y0, 1.12, 1.24, 0.84)
        m.add_garuda_pillar(-0.84, y0, 1.38, 0.68)
        m.add_garuda_pillar( 0.84, y0, 1.38, 0.68)
        for (hx, hz, hw, hd, hh, st) in [
            (-1.72, 1.12, 0.92, 0.76, 0.40, 0),
            ( 1.72, 1.12, 0.92, 0.76, 0.40, 1),
            (-1.82, -0.10, 0.78, 0.96, 0.38, 2),
            ( 1.82, -0.10, 0.78, 0.96, 0.38, 0),
            (-1.68, -1.35, 0.96, 0.72, 0.38, 1),
            ( 1.68, -1.35, 0.96, 0.72, 0.38, 2),
        ]:
            m.add_indian_house(hx, y0, hz, hw, hd, hh, st)

    else:
        # Imperial Mahanagara (Tier 4): Pataliputra-scale monumental citadel!
        # Double raised marble-and-sandstone acropolis
        m.add_box(0.0, yt, -0.35, 2.55, 0.14, 2.05, UV_MARBLE, UV_COURTYARD)
        y2 = yt + 0.14
        # Central monumental 7-tier Nagara Shikhara + 4 Urushringa mini-spires
        m.add_box(0.0, y2, -0.68, 1.06, 0.40, 1.06, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara(0.0, y2 + 0.40, -0.68, 1.02, 1.24, tiers=7, with_flag=True)
        for sx in (-0.86, 0.86):
            m.add_box(sx, y2, -0.78, 0.56, 0.26, 0.56, UV_SHIKHARA, UV_DARK_TRIM)
            m.add_nagara_shikhara(sx, y2 + 0.26, -0.78, 0.52, 0.72, tiers=4, with_flag=False)
        # Grand colonnaded Imperial Durbar Hall in front
        m.add_mandapa_hall(0.0, y2, 0.28, 1.78, 0.88, 0.44, roof_steps=3, wall_uv=UV_MARBLE)
        # Sunken lotus reflecting pool + twin Ashokan Garuda Victory Pillars
        m.add_stepwell_tank(0.0, y0, 1.28, 1.38, 0.78)
        m.add_garuda_pillar(-0.94, y0, 1.48, 0.80)
        m.add_garuda_pillar( 0.94, y0, 1.48, 0.80)
        # Bustling sandstone guild avenues flanking the citadel
        for (hx, hz, hw, hd, hh, st) in [
            (-1.82, 1.18, 0.96, 0.82, 0.44, 0),
            ( 1.82, 1.18, 0.96, 0.82, 0.44, 1),
            (-1.90, -0.05, 0.80, 1.04, 0.42, 2),
            ( 1.90, -0.05, 0.80, 1.04, 0.42, 0),
            (-1.78, -1.35, 0.96, 0.76, 0.42, 1),
            ( 1.78, -1.35, 0.96, 0.76, 0.42, 2),
        ]:
            m.add_indian_house(hx, y0, hz, hw, hd, hh, st)
    return m


def build_city_minor(tier: int) -> MeshBuilder:
    """Minor Settlement (Tier 0..3: Grama -> Village -> Market Town -> Fortified Town — Harmosia & Phra!)."""
    m = MeshBuilder()
    pw = 4.65 + tier * 0.16
    pd = 4.55 + tier * 0.14
    m.add_box(0.0, -0.26, 0.08, pw, 0.34, pd, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.08

    # Perimeter low sandstone wall (Tier 0-1) -> full fortified walls w/ chhatris (Tier 2-3)
    wall_h = 0.24 + tier * 0.09
    m.add_fort_walls(y0, pw * 0.45, pd * 0.44, wall_h, gate_front=True, towers=(tier >= 2), tower_h=0.52 + tier * 0.08)

    # Central village Mandapa hall + Nagara Shrine spire (scales cleanly with tier!)
    m.add_mandapa_hall(-0.56, y0, -0.25, 1.16 + tier * 0.10, 0.92 + tier * 0.08, 0.30 + tier * 0.05, roof_steps=3)
    sh_w = 0.62 + tier * 0.08
    sh_h = 0.72 + tier * 0.12
    m.add_box(0.76, y0, -0.40, sh_w + 0.08, 0.26 + tier * 0.04, sh_w + 0.08, UV_SHIKHARA, UV_DARK_TRIM)
    m.add_nagara_shikhara(0.76, y0 + 0.26 + tier * 0.04, -0.40, sh_w, sh_h, tiers=4 + min(2, tier), with_flag=True)

    # Communal stepped well / market plaza
    m.add_stepwell_tank(0.0, y0, 0.96, 0.84 + tier * 0.08, 0.66)
    if tier >= 2:
        # Striped saffron bazaar stall awnings in Market/Fortified Town!
        for sx in (-1.30, 1.30):
            m.add_box(sx, y0, 0.92, 0.78, 0.22, 0.56, UV_SPICES, UV_AWNING)
            m.add_frustum(sx, y0 + 0.22, 0.92, 0.88, 0.64, 0.42, 0.28, 0.12, UV_AWNING, UV_DARK_TRIM)

    # Surrounding Indian terracotta-roofed courtyard homes
    houses = [
        (-1.46, 0.98, 0.78, 0.64, 0.28, 0),
        ( 1.46, 0.98, 0.78, 0.64, 0.28, 1),
        (-1.58, -0.35, 0.68, 0.78, 0.26, 2),
        ( 1.58, -0.35, 0.68, 0.78, 0.28, 0),
        (-1.18, -1.36, 0.80, 0.56, 0.28, 1),
        ( 1.18, -1.36, 0.80, 0.56, 0.28, 2),
    ]
    for (hx, hz, hw, hd, hh, st) in houses:
        if tier >= 2 and abs(hz - 0.98) < 0.1:
            continue  # replaced by bazaar stalls above
        m.add_indian_house(hx, y0, hz, hw, hd, hh + tier * 0.04, st)
    return m


def build_shreni_bazaar() -> MeshBuilder:
    """Gupta Shreni Bazaar (starts built in Pura on Turn 1!)."""
    m = MeshBuilder()
    m.add_box(0.0, -0.24, 0.0, 5.10, 0.34, 5.00, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.10
    # Central arched Guild Pavilion with stepped saffron Phamsana roof & pennant
    m.add_mandapa_hall(0.0, y0, -0.15, 1.50, 1.32, 0.42, roof_steps=3, wall_uv=UV_COLONNADE)
    m.add_flag(0.0, y0 + 1.04, -0.15, 0.42, 0.34)
    # 2 flanking rows of Indian bazaar colonnades with vibrant saffron/crimson striped awnings & spice crates!
    for side in (-1.62, 1.62):
        for z in (-1.40, 0.0, 1.40):
            m.add_box(side, y0, z, 1.06, 0.26, 0.92, UV_SPICES, UV_COURTYARD)
            m.add_frustum(side, y0 + 0.26, z, 1.18, 1.02, 0.52, 0.44, 0.16, UV_AWNING, UV_DARK_TRIM)
    # Front arched gateway & rear warehouse arcade
    m.add_torana_gate(0.0, y0, 2.08, 1.06, 0.46)
    m.add_indian_house(-1.25, y0, -1.85, 1.10, 0.72, 0.36, 0)
    m.add_indian_house( 1.25, y0, -1.85, 1.10, 0.72, 0.36, 1)
    return m


def build_sabhamandapa(is_courthouse=False) -> MeshBuilder:
    """Sabhamandapa Plaza / Courthouse."""
    m = MeshBuilder()
    m.add_box(0.0, -0.24, 0.0, 5.10, 0.36, 4.95, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.12
    m.add_box(0.0, y0, -0.20, 3.10, 0.14, 2.60, UV_MARBLE, UV_COURTYARD)
    yt = y0 + 0.14
    m.add_mandapa_hall(0.0, yt, -0.20, 2.20, 1.65, 0.50, roof_steps=4, wall_uv=UV_MARBLE if is_courthouse else UV_COLONNADE)
    m.add_flag(0.0, yt + 1.24, -0.20, 0.46, 0.38)
    m.add_garuda_pillar(-1.35, y0, 1.42, 0.74)
    m.add_garuda_pillar( 1.35, y0, 1.42, 0.74)
    m.add_stepwell_tank(0.0, y0, 1.48, 1.32, 0.82)
    for sx in (-1.95, 1.95):
        m.add_chhatri_tower(sx, y0, -1.75, 0.56, 0.54)
        m.add_indian_house(sx, y0, 0.10, 0.74, 1.40, 0.34, 0)
    return m


def build_udayana_gardens(tier=1) -> MeshBuilder:
    """Lotus Gardens / Imperial Udyana / Rajabhavana Palace — sunken Vapi lotus tank & chhatri pavilions."""
    m = MeshBuilder()
    m.add_box(0.0, -0.24, 0.0, 5.15, 0.34, 5.00, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.10
    # Grand central sunken lotus reflecting pool
    m.add_stepwell_tank(0.0, y0, 0.35, 2.60, 1.90)
    # 4 corner marble chhatri garden pavilions
    for sx in (-1.85, 1.85):
        for sz in (-1.70, 1.70):
            m.add_chhatri_tower(sx, y0, sz, 0.62, 0.44 + tier * 0.08, with_flag=(sz < 0 and sx > 0))
    # Rear pillared Rajabhavana garden palace overlooking the lotus tank
    m.add_mandapa_hall(0.0, y0, -1.42, 2.30, 1.10, 0.42 + tier * 0.08, roof_steps=3, wall_uv=UV_MARBLE)
    if tier >= 2:
        m.add_nagara_shikhara(0.0, y0 + 0.92, -1.52, 0.64, 0.78, tiers=5, with_flag=True)
    return m


def build_military_cantonment(tier: int) -> MeshBuilder:
    """Chaturanga Cavalry / Infantry Barracks (Tier 1..4 — military_cavalry_1 starts built in Pura at Turn 1!)."""
    m = MeshBuilder()
    m.add_box(0.0, -0.24, 0.0, 5.05, 0.34, 5.00, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.10
    # Fortified cantonment walls & watchtowers
    m.add_fort_walls(y0, 2.26, 2.22, 0.36 + tier * 0.05, gate_front=True, towers=True, tower_h=0.52 + tier * 0.08)
    # Rear commander's Mandapa headquarters + saffron war banner
    m.add_mandapa_hall(0.0, y0, -1.24, 1.72 + tier * 0.12, 0.96, 0.36 + tier * 0.05, roof_steps=3, wall_uv=UV_RED_STONE)
    m.add_flag(0.0, y0 + 0.94 + tier * 0.05, -1.24, 0.48, 0.40)
    # Left & Right terracotta-roofed barracks / stable wings framing a central parade yard!
    for sx in (-1.44, 1.44):
        m.add_indian_house(sx, y0, 0.30, 0.92, 1.95, 0.32 + tier * 0.04, 1)
    if tier >= 3:
        # Elite training shrine / triumphal pillar in parade ground
        m.add_garuda_pillar(0.0, y0, 0.45, 0.74)
    return m


def build_imperial_rajagriha() -> MeshBuilder:
    """Tier 5 Legendary Imperial Rajagriha Palace (replaces sassanid_imperial_palace)."""
    m = MeshBuilder()
    m.add_box(0.0, -0.28, -0.35, 5.40, 0.40, 5.20, UV_RED_STONE, UV_COURTYARD)
    y0 = 0.12
    m.add_fort_walls(y0, 2.45, 2.32, 0.48, gate_front=True, towers=True, tower_h=0.80)
    # Raised Makrana marble royal terrace
    m.add_box(0.0, y0, -0.45, 3.30, 0.18, 2.50, UV_MARBLE, UV_COURTYARD)
    yt = y0 + 0.18
    # Grand Durbar Hall + soaring 7-tier gilded Nagara Shikhara + twin Urushringa spires!
    m.add_mandapa_hall(0.0, yt, 0.15, 2.30, 1.15, 0.54, roof_steps=4, wall_uv=UV_MARBLE)
    m.add_box(0.0, yt, -0.92, 1.12, 0.42, 1.12, UV_SHIKHARA, UV_DARK_TRIM)
    m.add_nagara_shikhara(0.0, yt + 0.42, -0.92, 1.06, 1.34, tiers=7, with_flag=True)
    for sx in (-1.10, 1.10):
        m.add_box(sx, yt, -0.92, 0.64, 0.30, 0.64, UV_SHIKHARA, UV_DARK_TRIM)
        m.add_nagara_shikhara(sx, yt + 0.30, -0.92, 0.60, 0.86, tiers=5, with_flag=True)
    m.add_stepwell_tank(0.0, y0, 1.28, 1.64, 0.82)
    m.add_garuda_pillar(-1.12, y0, 1.52, 0.88)
    m.add_garuda_pillar( 1.12, y0, 1.52, 0.88)
    return m


# ==============================================================================
# 5. MULTI-GROUP RMV2 v6 IN-PLACE ARCHITECTURE REPLACER
# ==============================================================================
def patch_rmv2_building_group(rmv2_path: str, mesh: MeshBuilder, model_tag: str):
    """Replaces all type=68 building architecture groups inside a cloned Eastern RMV2 with our
    custom 3D Indian Gupta mesh while 100% preserving vanilla trees, terrain decals, faction flags,
    and lighting/smoke emitter groups!"""
    raw = open(rmv2_path, "rb").read()
    assert raw[:4] == b"RMV2", f"Bad RMV2: {rmv2_path}"
    ver, lod_cnt = struct.unpack_from("<II", raw, 4)
    assert ver == 6 and lod_cnt == 1
    groups, _, _, lod_off, dist = struct.unpack_from("<IIIIf", raw, 140)
    assert lod_off == 160

    # Parse existing groups
    parsed_groups = []
    cur = lod_off
    for g in range(groups):
        gtype, sec_sz, v_off, v_cnt, i_off, i_cnt = struct.unpack_from("<IIIIII", raw, cur)
        gbytes = raw[cur : cur + sec_sz]
        hdr = gbytes[:v_off]
        is_tree = b"campaign_tree_atlas" in hdr.lower()
        is_building_mesh = (gtype == 68 and not is_tree)
        parsed_groups.append((gtype, v_off, i_off, sec_sz, gbytes, is_building_mesh))
        cur += sec_sz
    assert cur == len(raw)

    # Grab Group 0's exact 2,248-byte material header as our shader-compatible template!
    bldg_tpl = None
    for (gtype, v_off, i_off, sec_sz, gbytes, is_bldg) in parsed_groups:
        if is_bldg and v_off == 2248:
            bldg_tpl = bytearray(gbytes[:2248])
            break
    assert bldg_tpl is not None, f"No 2248-byte type=68 building header in {rmv2_path}"

    # Replace diffuse & normal texture paths inside fixed null-padded 128-byte slots
    def swap_dds_slot(buf, old_sub_list, new_path_bytes):
        low = bytes(buf).lower()
        for old_sub in old_sub_list:
            idx = low.find(old_sub)
            if idx != -1:
                # Rewind to start of 'rigidmodels' path
                start = low.rfind(b"rigidmodels", max(0, idx - 80), idx + 1)
                if start == -1:
                    start = idx
                # Zero through null terminator + write new path cleanly inside the fixed 128-byte slot
                end_slot = start + 128
                buf[start:end_slot] = new_path_bytes + b"\x00" * (128 - len(new_path_bytes))
                return True
        return False

    ok_diff = swap_dds_slot(bldg_tpl,
        [b"gupta_city_atlas.dds", b"gupta_ct_diffuse.dds", b"sassanid_diffuse.dds", b"byzantine_diffuse.dds"],
        b"rigidmodels/campaign/settlements/textures/gupta_city_atlas.dds")
    assert ok_diff, f"Could not swap diffuse slot in {rmv2_path}"

    swap_dds_slot(bldg_tpl,
        [b"gupta_city_atlas_n.dds", b"sassanid_normal.dds", b"byzantine_normal.dds"],
        b"rigidmodels/campaign/settlements/textures/gupta_city_atlas_n.dds")

    # Pack custom 32-byte vertices + 16-bit indices
    vbuf = bytearray()
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    for (x, y, z, u, v, nx, ny, nz, tx, ty, tz, bx, by, bz) in mesh.verts:
        if x < minx: minx = x
        if y < miny: miny = y
        if z < minz: minz = z
        if x > maxx: maxx = x
        if y > maxy: maxy = y
        if z > maxz: maxz = z
        vbuf += struct.pack("<8H",
            float_to_f16(x), float_to_f16(y), float_to_f16(z), float_to_f16(1.0),
            float_to_f16(u), float_to_f16(v), float_to_f16(u), float_to_f16(v),
        )
        vbuf += pack_norm_u8(nx, ny, nz)
        vbuf += pack_norm_u8(tx, ty, tz)
        vbuf += pack_norm_u8(bx, by, bz)
        vbuf += b"\x00\x00\x00\x00"
    assert len(mesh.verts) < 65535, f"Too many verts ({len(mesh.verts)}) for uint16 indices!"
    ibuf = struct.pack(f"<{len(mesh.indices)}H", *mesh.indices)

    v_off = len(bldg_tpl)  # 2248
    v_cnt = len(mesh.verts)
    i_off = v_off + len(vbuf)
    i_cnt = len(mesh.indices)
    sec_sz = i_off + len(ibuf)
    struct.pack_into("<IIIIII", bldg_tpl, 0, 68, sec_sz, v_off, v_cnt, i_off, i_cnt)
    struct.pack_into("<6f", bldg_tpl, 24, minx, miny, minz, maxx, maxy, maxz)
    new_g0 = bytes(bldg_tpl) + bytes(vbuf) + ibuf

    # Reassemble: our new custom Indian Gupta G0 + ALL preserved vanilla non-building groups!
    out_groups = [(new_g0, len(vbuf), len(ibuf))]
    for (gtype, gv_off, gi_off, gsec_sz, gbytes, is_bldg) in parsed_groups:
        if not is_bldg:
            out_groups.append((gbytes, gi_off - gv_off, gsec_sz - gi_off))

    tot_vlen = sum(x[1] for x in out_groups)
    tot_ilen = sum(x[2] for x in out_groups)
    file_hdr = bytearray(raw[:160])
    struct.pack_into("<IIIIf", file_hdr, 140, len(out_groups), tot_vlen, tot_ilen, 160, dist)

    out_bytes = bytes(file_hdr) + b"".join(x[0] for x in out_groups)
    open(rmv2_path, "wb").write(out_bytes)
    print(f"[3D  ] {os.path.basename(rmv2_path):45s} | {v_cnt:5d}v {i_cnt//3:5d}t | grps={len(out_groups)} | bbox=({minx:.2f},{miny:.2f},{minz:.2f})..({maxx:.2f},{maxy:.2f},{maxz:.2f})")


# ==============================================================================
# 6. 3D SOFTWARE-RENDERED TEXTURED Z-BUFFERED QA PREVIEW SHEET (C#)
# ==============================================================================
def render_3d_qa_sheet(models_for_qa):
    """Renders a 3x3 textured isometric 3D campaign-camera QA preview sheet of our custom Gupta cities!"""
    tmp_bin = os.path.join(QA_DIR, "_tmp_qa_meshes.bin")
    atlas_png = os.path.join(QA_DIR, "gupta_city_atlas_qa.png")
    out_png = os.path.join(QA_DIR, "gupta_3d_cities_qa.png")

    with open(tmp_bin, "wb") as f:
        f.write(struct.pack("<I", len(models_for_qa)))
        for label, mesh in models_for_qa:
            lb = label.encode("utf-8")
            f.write(struct.pack("<I", len(lb)))
            f.write(lb)
            f.write(struct.pack("<II", len(mesh.verts), len(mesh.indices)))
            for (x, y, z, u, v, nx, ny, nz, *_) in mesh.verts:
                l = math.sqrt(nx*nx + ny*ny + nz*nz) or 1.0
                f.write(struct.pack("<8f", x, y, z, u, v, nx/l, ny/l, nz/l))
            f.write(struct.pack(f"<{len(mesh.indices)}I", *mesh.indices))

    cs_ren = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;

public static class GuptaCity3DRenderer {
    static int Clamp(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }

    public static void RenderSheet(string binPath, string atlasPath, string outPng) {
        Bitmap atlas = new Bitmap(atlasPath);
        int aw = atlas.Width, ah = atlas.Height;
        int[] atPx = new int[aw * ah];
        for (int y = 0; y < ah; y++)
            for (int x = 0; x < aw; x++)
                atPx[y * aw + x] = atlas.GetPixel(x, y).ToArgb();
        atlas.Dispose();

        int cols = 3, rows = 3, cw = 420, ch = 340;
        Bitmap sheet = new Bitmap(cols * cw, rows * ch, PixelFormat.Format32bppArgb);
        using (Graphics sg = Graphics.FromImage(sheet)) {
            sg.Clear(Color.FromArgb(255, 24, 26, 32));
            Font font = new Font("Segoe UI", 11, FontStyle.Bold);

            using (BinaryReader br = new BinaryReader(File.OpenRead(binPath))) {
                int count = (int)br.ReadUInt32();
                // Isometric campaign camera: yaw=36 deg, pitch=34 deg
                double yaw = 36.0 * Math.PI / 180.0, pitch = 33.0 * Math.PI / 180.0;
                double cy = Math.Cos(yaw), sy = Math.Sin(yaw);
                double cp = Math.Cos(pitch), sp = Math.Sin(pitch);
                // Warm afternoon sunlight vector
                double lx = 0.48, ly = 0.76, lz = 0.44;
                double ll = Math.Sqrt(lx*lx + ly*ly + lz*lz); lx /= ll; ly /= ll; lz /= ll;

                for (int m = 0; m < count && m < 9; m++) {
                    int llen = (int)br.ReadUInt32();
                    string label = System.Text.Encoding.UTF8.GetString(br.ReadBytes(llen));
                    int vcnt = (int)br.ReadUInt32();
                    int icnt = (int)br.ReadUInt32();
                    float[] vx = new float[vcnt], vy = new float[vcnt], vz = new float[vcnt];
                    float[] vu = new float[vcnt], vv = new float[vcnt];
                    float[] vnx = new float[vcnt], vny = new float[vcnt], vnz = new float[vcnt];
                    for (int i = 0; i < vcnt; i++) {
                        vx[i] = br.ReadSingle(); vy[i] = br.ReadSingle(); vz[i] = br.ReadSingle();
                        vu[i] = br.ReadSingle(); vv[i] = br.ReadSingle();
                        vnx[i] = br.ReadSingle(); vny[i] = br.ReadSingle(); vnz[i] = br.ReadSingle();
                    }
                    int[] idx = new int[icnt];
                    for (int i = 0; i < icnt; i++) idx[i] = (int)br.ReadUInt32();

                    Bitmap cell = new Bitmap(cw, ch, PixelFormat.Format32bppArgb);
                    // Desert Makran terrain background gradient
                    for (int y = 0; y < ch; y++) {
                        int bgR = Clamp(148 - y / 7, 70, 165);
                        int bgG = Clamp(124 - y / 8, 58, 142);
                        int bgB = Clamp(92 - y / 9, 44, 110);
                        for (int x = 0; x < cw; x++) cell.SetPixel(x, y, Color.FromArgb(255, bgR, bgG, bgB));
                    }
                    float[] zbuf = new float[cw * ch];
                    for (int i = 0; i < zbuf.Length; i++) zbuf[i] = -1e9f;

                    float scale = 52.0f;
                    float ox = cw * 0.50f, oy = ch * 0.62f;

                    // Project all verts
                    float[] sx = new float[vcnt], sy_p = new float[vcnt], sz_p = new float[vcnt], lit = new float[vcnt];
                    for (int i = 0; i < vcnt; i++) {
                        double rx = vx[i] * cy + vz[i] * sy;
                        double rz = -vx[i] * sy + vz[i] * cy;
                        double ry = vy[i] * cp - rz * sp;
                        double depth = vy[i] * sp + rz * cp;
                        sx[i] = ox + (float)(rx * scale);
                        sy_p[i] = oy - (float)(ry * scale);
                        sz_p[i] = (float)depth;
                        double ndl = Math.Max(0.0, vnx[i]*lx + vny[i]*ly + vnz[i]*lz);
                        double sky = 0.34 + 0.14 * Math.Max(0.0, vny[i]);
                        lit[i] = (float)Math.Min(1.22, sky + 0.72 * ndl);
                    }

                    // Rasterize triangles with Z-buffer & UV sampling
                    for (int t = 0; t < icnt; t += 3) {
                        int i0 = idx[t], i1 = idx[t+1], i2 = idx[t+2];
                        float x0 = sx[i0], y0 = sy_p[i0], z0 = sz_p[i0];
                        float x1 = sx[i1], y1 = sy_p[i1], z1 = sz_p[i1];
                        float x2 = sx[i2], y2 = sy_p[i2], z2 = sz_p[i2];
                        float area = (x1 - x0)*(y2 - y0) - (x2 - x0)*(y1 - y0);
                        if (Math.Abs(area) < 0.05f) continue;
                        int minX = Clamp((int)Math.Floor(Math.Min(x0, Math.Min(x1, x2))), 0, cw - 1);
                        int maxX = Clamp((int)Math.Ceiling(Math.Max(x0, Math.Max(x1, x2))), 0, cw - 1);
                        int minY = Clamp((int)Math.Floor(Math.Min(y0, Math.Min(y1, y2))), 0, ch - 1);
                        int maxY = Clamp((int)Math.Ceiling(Math.Max(y0, Math.Max(y1, y2))), 0, ch - 1);
                        float invA = 1.0f / area;
                        for (int py = minY; py <= maxY; py++) {
                            float fpy = py + 0.5f;
                            for (int px = minX; px <= maxX; px++) {
                                float fpx = px + 0.5f;
                                float w0 = ((x1 - fpx)*(y2 - fpy) - (x2 - fpx)*(y1 - fpy)) * invA;
                                float w1 = ((x2 - fpx)*(y0 - fpy) - (x0 - fpx)*(y2 - fpy)) * invA;
                                float w2 = 1.0f - w0 - w1;
                                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                                float z = w0*z0 + w1*z1 + w2*z2;
                                int zi = py * cw + px;
                                if (z > zbuf[zi]) {
                                    zbuf[zi] = z;
                                    float u = w0*vu[i0] + w1*vu[i1] + w2*vu[i2];
                                    float v = w0*vv[i0] + w1*vv[i1] + w2*vv[i2];
                                    int tx = Clamp((int)(u * aw), 0, aw - 1);
                                    int ty = Clamp((int)(v * ah), 0, ah - 1);
                                    int argb = atPx[ty * aw + tx];
                                    float shade = w0*lit[i0] + w1*lit[i1] + w2*lit[i2];
                                    int r = Clamp((int)(((argb >> 16) & 0xFF) * shade), 0, 255);
                                    int g = Clamp((int)(((argb >> 8) & 0xFF) * shade), 0, 255);
                                    int b = Clamp((int)((argb & 0xFF) * shade), 0, 255);
                                    cell.SetPixel(px, py, Color.FromArgb(255, r, g, b));
                                }
                            }
                        }
                    }

                    int col = m % cols, row = m / cols;
                    sg.DrawImage(cell, col * cw, row * ch);
                    cell.Dispose();
                    using (SolidBrush bar = new SolidBrush(Color.FromArgb(190, 22, 16, 12)))
                        sg.FillRectangle(bar, col * cw, row * ch, cw, 26);
                    sg.DrawString(label, font, Brushes.Orange, col * cw + 8, row * ch + 4);
                    sg.DrawRectangle(Pens.DimGray, col * cw, row * ch, cw - 1, ch - 1);
                }
            }
        }
        sheet.Save(outPng, ImageFormat.Png);
        sheet.Dispose();
    }
}
"""
    ps = f"""
Add-Type -TypeDefinition @'
{cs_ren}
'@ -ReferencedAssemblies System.Drawing
[GuptaCity3DRenderer]::RenderSheet('{tmp_bin}', '{atlas_png}', '{out_png}')
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    if os.path.exists(tmp_bin):
        os.remove(tmp_bin)
    print(f"[QA  ] Rendered 3x3 3D isometric QA sheet -> {os.path.relpath(out_png, ROOT)}")


def main():
    # 1. Build 512x512 Indian Gupta Carved Red-Sandstone Texture Atlas & Matching Normal Map
    build_textures_and_atlas()

    # 2. Generate all 17 custom 3D Indian Gupta city/landmark meshes & patch cloned RMV2s in-place!
    plan = [
        ("gupta_eastern_city_major_0.rigid_model_v2",   "Tier 1 Major: Small Nagara (Pura Turn 1)",  build_city_major(0), True),
        ("gupta_eastern_city_major_1.rigid_model_v2",   "Tier 2 Major: Nagara",                      build_city_major(1), False),
        ("gupta_eastern_city_major_2.rigid_model_v2",   "Tier 3 Major: Large Nagara",                build_city_major(2), True),
        ("gupta_eastern_city_major_3.rigid_model_v2",   "Tier 4 Major: Imperial Mahanagara",         build_city_major(3), True),
        ("gupta_eastern_city_minor_0.rigid_model_v2",   "Tier 1 Minor: Grama (Harmosia/Phra T1)",    build_city_minor(0), True),
        ("gupta_eastern_city_minor_1.rigid_model_v2",   "Tier 2 Minor: Village",                     build_city_minor(1), False),
        ("gupta_eastern_city_minor_2.rigid_model_v2",   "Tier 3 Minor: Market Town",                 build_city_minor(2), False),
        ("gupta_eastern_city_minor_3.rigid_model_v2",   "Tier 4 Minor: Fortified Town",              build_city_minor(3), True),
        ("gupta_eastern_bazaar_1.rigid_model_v2",       "Shreni Bazaar (Pura Turn 1)",               build_shreni_bazaar(), True),
        ("gupta_eastern_civic_center.rigid_model_v2",   "Sabhamandapa Plaza",                        build_sabhamandapa(False), False),
        ("gupta_eastern_courthouse.rigid_model_v2",     "Sabhamandapa Courthouse",                   build_sabhamandapa(True), False),
        ("gupta_eastern_garden_1.rigid_model_v2",       "Lotus Gardens & Stepwell",                  build_udayana_gardens(1), False),
        ("gupta_eastern_garden_2.rigid_model_v2",       "Imperial Udyana & Palace",                  build_udayana_gardens(2), True),
        ("gupta_eastern_military_1.rigid_model_v2",     "Chaturanga Cantonment T1 (Pura T1)",        build_military_cantonment(1), True),
        ("gupta_eastern_military_2.rigid_model_v2",     "Chaturanga Cantonment T2",                  build_military_cantonment(2), False),
        ("gupta_eastern_military_3.rigid_model_v2",     "Chaturanga Cantonment T3",                  build_military_cantonment(3), False),
        ("gupta_eastern_military_4.rigid_model_v2",     "Royal Khadgadhara Barracks T4",             build_military_cantonment(4), False),
        ("gupta_sassanid_imperial_palace.rigid_model_v2","Legendary Imperial Rajagriha",             build_imperial_rajagriha(), True),
    ]

    qa_models = []
    for fn, label, mesh, in_qa in plan:
        p = os.path.join(GUPTA_RMV2_DIR, fn)
        if not os.path.exists(p):
            raise FileNotFoundError(f"Expected base cloned RMV2 missing: {p} (run build_gupta_saffron_cities.py first!)")
        patch_rmv2_building_group(p, mesh, fn.replace(".rigid_model_v2", ""))
        if in_qa:
            qa_models.append((label, mesh))

    # 3. Render 3x3 textured 3D isometric QA sheet so we can visually inspect every tier & landmark!
    render_3d_qa_sheet(qa_models)
    print("\n[SUCCESS] All 18 custom 3D Indian Gupta campaign settlement models built and QA-rendered!")


if __name__ == "__main__":
    main()
