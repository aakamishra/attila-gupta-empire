#!/usr/bin/env python3
"""
Phase 2: Gupta-Only Battle-Map Building Kit & Monumental 3D Inner Temple Sanctum
================================================================================
Generates 100% Gupta-scoped battle-map architecture (zero impact on Sassanid maps!):
  1. Extracts & DXT1-block-regrades all 29 Sassanid/Persian/Eastern battle-map diffuse
     textures from models2.pack into rich reddish-saffron terracotta, Agra red-sandstone,
     cream Makrana marble trim, and gilded bronze (rigidmodels/buildings/textures/gupta_bt_*.dds).
  2. Clones all 100 Sassanid/Persian/Eastern building folders used across our 12 city & port
     tiles (plus tower_eastern -> gupta_sanctum_tower) into rigidmodels/buildings/gupta_*/,
     swapping embedded diffuse DDS paths inside RMV2 v6's fixed 256-byte texture slots while
     keeping vanilla .cs2.parsed collisions, wall docking, ladders, and destruction intact.
  3. Builds a monumental 24m-tall custom 3D Battle-Scale Gupta Nagara Shikhara Hindu Temple
     (rigidmodels/buildings/gupta_temple_sanctum/) with 19.6m x 19.6m stepped red-sandstone
     plinth, 10-tier Shikhara spire + 4 Urushringa mini-spires + Amalaka/Kalasha/Dhvaja flag,
     Makrana marble pillared Mandapa + Torana archway, and 4 corner Chhatri pavilions,
     paired with 19.8m x 19.8m square stone .cs2.parsed collision!
  4. Writes binary db/models_building_tables/gupta_models_building.bin (v3, preserving 100%
     EFLines & DockingLines!) and db/battlefield_buildings_tables/gupta_battlefield_buildings.tsv
     (with +25% wall/gate/tower HP & higher fire resistance for Gupta Durga fortifications).
  5. Renders BEFORE/AFTER texture QA (work/previews/gupta_battle_textures_qa.png) AND
     multi-angle 3D temple QA (work/previews/gupta_battle_temple_qa.png)!
"""
import os, sys, re, math, struct, uuid, subprocess

ROOT        = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA   = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
SCHEMA_PATH = r"C:\Users\aakam\AppData\Roaming\FrodoWazEre\rpfm\config\schemas\schema_att.ron"
QA_DIR      = os.path.join(ROOT, "work", "previews")
os.makedirs(QA_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(ROOT, "tools"))
import esf_tool as E
import build_3d_gupta_cities as C3D


# ==============================================================================
# 0. PACK & DB UTILITIES
# ==============================================================================
def iter_pack(pack_path):
    with open(pack_path, "rb") as f:
        f.read(4)
        _, _, index_size, pack_file_count, _, _ = struct.unpack("<6I", f.read(24))
        f.seek(28 + index_size)
        entries = []
        for _ in range(pack_file_count):
            sz = struct.unpack("<I", f.read(4))[0]
            nb = bytearray()
            while True:
                b = f.read(1)
                if b == b"\x00" or not b:
                    break
                nb.append(b[0])
            entries.append((nb.decode("utf-8", errors="replace"), sz))
        off = f.tell()
        res = {}
        for name, sz in entries:
            res[name.lower().replace("\\", "/")] = (off, sz)
            off += sz
        return res


def read_pack_entry(pack_path, off, sz):
    with open(pack_path, "rb") as f:
        f.seek(off)
        return f.read(sz)


def read_u16str(buf, pos):
    ln = struct.unpack_from("<H", buf, pos)[0]
    pos += 2
    return buf[pos:pos + ln * 2].decode("utf-16-le"), pos + ln * 2


def read_u8str(buf, pos):
    ln = struct.unpack_from("<H", buf, pos)[0]
    pos += 2
    return buf[pos:pos + ln].decode("utf-8", errors="replace"), pos + ln


def read_opt_u8str(buf, pos):
    if not buf[pos]:
        return "", pos + 1
    return read_u8str(buf, pos + 1)


def pack_u8str(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def pack_opt_u8str(s: str) -> bytes:
    if not s:
        return b"\x00"
    return b"\x01" + pack_u8str(s)


def parse_models_building_v3(raw: bytes):
    p = 0
    if raw[p:p + 4] == b"\xfd\xfe\xfc\xff":
        p += 4
        _, p = read_u16str(raw, p)
    ver = 0
    if raw[p:p + 4] == b"\xfc\xfd\xfe\xff":
        p += 4
        ver = struct.unpack_from("<I", raw, p)[0]
        p += 4
    p += 1
    cnt = struct.unpack_from("<I", raw, p)[0]
    p += 4
    rows = []
    for _ in range(cnt):
        disp, p = read_opt_u8str(raw, p)
        key, p = read_u8str(raw, p)
        logic, p = read_u8str(raw, p)
        unk_i = struct.unpack_from("<i", raw, p)[0]
        p += 4
        tail_start = p
        ef_cnt = struct.unpack_from("<I", raw, p)[0]
        p += 4
        for _e in range(ef_cnt):
            _, p = read_u16str(raw, p)
            p += 4 + 9 * 4
        dl_cnt = struct.unpack_from("<I", raw, p)[0]
        p += 4
        for _d in range(dl_cnt):
            _, p = read_u16str(raw, p)
            p += 6 * 4
        rows.append({
            "display_path": disp,
            "key": key,
            "logic_file": logic,
            "unk_i": unk_i,
            "raw_tail": raw[tail_start:p],
        })
    assert p == len(raw), f"models_building parse overrun {p} != {len(raw)}"
    return ver, rows


def serialize_models_building_v3(ver: int, rows) -> bytes:
    out = bytearray()
    guid = str(uuid.uuid4())
    out += struct.pack("<I", 0xFFFCFEFD)
    out += struct.pack("<H", len(guid)) + guid.encode("utf-16-le")
    out += struct.pack("<II", 0xFFFEFDFC, ver)
    out += bytes([1])
    out += struct.pack("<I", len(rows))
    for r in rows:
        out += pack_opt_u8str(r["display_path"])
        out += pack_u8str(r["key"])
        out += pack_u8str(r["logic_file"])
        out += struct.pack("<i", r["unk_i"])
        out += r["raw_tail"]
    return bytes(out)


schema_txt = open(SCHEMA_PATH, encoding="utf-8").read()


def parse_flat_db(raw, tbl_name):
    p = 0
    if raw[p:p + 4] == b"\xfd\xfe\xfc\xff":
        p += 4
        _, p = read_u16str(raw, p)
    ver = 0
    if raw[p:p + 4] == b"\xfc\xfd\xfe\xff":
        p += 4
        ver = struct.unpack_from("<I", raw, p)[0]
        p += 4
    p += 1
    cnt = struct.unpack_from("<I", raw, p)[0]
    p += 4
    idx = schema_txt.find(f'"{tbl_name}":')
    m = re.search(rf"version:\s*{ver},\s*fields:\s*\[(.*?)\],\s*localised_fields", schema_txt[idx:idx + 80000], re.S)
    fields = re.findall(r'name:\s*"([^"]+)",\s*field_type:\s*([A-Za-z0-9_]+)', m.group(1))
    rows = []
    for _ in range(cnt):
        row = {}
        for fn, ft in fields:
            if ft == "StringU16":
                row[fn], p = read_u16str(raw, p)
            elif ft == "OptionalStringU16":
                if not raw[p]:
                    row[fn] = ""
                    p += 1
                else:
                    row[fn], p = read_u16str(raw, p + 1)
            elif ft == "StringU8":
                row[fn], p = read_u8str(raw, p)
            elif ft == "OptionalStringU8":
                row[fn], p = read_opt_u8str(raw, p)
            elif ft == "Boolean":
                row[fn] = raw[p] != 0
                p += 1
            elif ft == "I32":
                row[fn] = struct.unpack_from("<i", raw, p)[0]
                p += 4
            elif ft == "I64":
                row[fn] = struct.unpack_from("<q", raw, p)[0]
                p += 8
            elif ft == "F32":
                row[fn] = struct.unpack_from("<f", raw, p)[0]
                p += 4
            elif ft == "I16":
                row[fn] = struct.unpack_from("<h", raw, p)[0]
                p += 2
            else:
                raise ValueError(ft)
        rows.append(row)
    assert p == len(raw)
    return ver, fields, rows


def fmt_val(v, ft):
    if ft == "Boolean":
        return "true" if v else "false"
    if ft == "F32":
        s = f"{v:.6f}".rstrip("0").rstrip(".")
        return s if s else "0"
    if isinstance(v, str):
        return v.replace("\t", "\\t").replace("\n", "\\n")
    return str(v)


# ==============================================================================
# 1. FAST DXT1 BATTLE TEXTURE COLOR GRADING (C# IN-MEMORY FOR ALL 29 TEXTURES!)
# ==============================================================================
def regrade_battle_textures_batch(tex_pairs):
    """Uses compiled C# (runs in <2s for all 35 MB of DXT1 textures!) to re-grade every
    DXT1 RGB565 block across all mipmaps from Persian turquoise/beige -> Gupta reddish-saffron
    terracotta, Agra red-sandstone, and cream Makrana marble trim, plus generates QA PNG."""
    manifest_p = os.path.join(QA_DIR, "_tmp_btl_tex_manifest.txt")
    lines = []
    for src_tmp, dst_out, mode in tex_pairs:
        lines.append(f"{src_tmp}|{dst_out}|{mode}")
    open(manifest_p, "w", encoding="utf-8").write("\n".join(lines))

    cs = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class GuptaBattleTexGrader {
    static int Clamp(double v, int lo, int hi) {
        int iv = (int)Math.Round(v);
        return iv < lo ? lo : (iv > hi ? hi : iv);
    }
    static void Rgb565To8(ushort c, out int r, out int g, out int b) {
        r = ((c >> 11) & 31) * 255 / 31;
        g = ((c >> 5) & 63) * 255 / 63;
        b = (c & 31) * 255 / 31;
    }
    static ushort Rgb8To565(double r, double g, double b) {
        int r5 = Clamp(r * 31.0 / 255.0, 0, 31);
        int g6 = Clamp(g * 63.0 / 255.0, 0, 63);
        int b5 = Clamp(b * 31.0 / 255.0, 0, 31);
        return (ushort)((r5 << 11) | (g6 << 5) | b5);
    }

    static void GradePixel(int r, int g, int b, string mode, out double nr, out double ng, out double nb) {
        double lum = 0.299 * r + 0.587 * g + 0.114 * b;
        double blueness = b - r;
        double tealness = 0.5 * (g + b) - r;
        double greenness = g - r;

        if (blueness > 3 || (tealness > 6 && b > 36) || (greenness > 8 && b > 42)) {
            // Persian cobalt-blue / turquoise / teal tiles, domes & gate panels -> rich Agra red-sandstone & deep vermilion-terracotta!
            double strength = Math.Min(1.0, Math.Max(Math.Max(blueness / 26.0, tealness / 28.0), greenness / 32.0));
            double tr, tg, tb;
            if (mode == "dome") {
                // Domes: rich royal vermilion-terracotta & burnt saffron (natural under Attila desert sunlight!)
                tr = Math.Min(228.0, lum * 1.28 + 26.0);
                tg = Math.Min(132.0, lum * 0.56 + 6.0);
                tb = Math.Max(14.0,  lum * 0.30 + 4.0);
            } else if (mode == "statue") {
                // Statues: burnished antique Indian bronze / carved sandstone
                tr = Math.Min(215.0, lum * 1.22 + 18.0);
                tg = Math.Min(158.0, lum * 0.88 + 8.0);
                tb = Math.Max(16.0,  lum * 0.44);
            } else {
                // Gatehouses, towers & glazed city accents -> deep Agra red-sandstone & terracotta
                tr = Math.Min(222.0, lum * 1.24 + 22.0);
                tg = Math.Min(134.0, lum * 0.58 + 6.0);
                tb = Math.Max(16.0,  lum * 0.34 + 5.0);
            }
            nr = r * (1.0 - strength) + tr * strength;
            ng = g * (1.0 - strength) + tg * strength;
            nb = b * (1.0 - strength) + tb * strength;
            return;
        }

        if (mode == "fort") {
            // Fortification stone walls & ramparts: earthy Agra / Red Fort rose-red sandstone (NOT neon orange!)
            if (lum > 186) {
                nr = Math.Min(252.0, r * 1.02 + 2.0);
                ng = Math.Min(244.0, g * 0.96);
                nb = Math.Max(0.0,   b * 0.89);
            } else {
                nr = Math.Min(235.0, r * 1.11 + 6.0);
                ng = Math.Min(210.0, g * 0.80);
                nb = Math.Max(0.0,   b * 0.71);
            }
        } else if (mode == "dome") {
            // Non-blue dome stone/trim -> warm rose-sandstone & subtle antique ochre
            nr = Math.Min(238.0, r * 1.12 + 8.0);
            ng = Math.Min(215.0, g * 0.88 + 2.0);
            nb = Math.Max(0.0,   b * 0.74);
        } else if (mode == "wood") {
            // Teakwood & timber: dark aged Indian teak
            nr = Math.Min(240.0, r * 1.03 + 2.0);
            ng = Math.Min(228.0, g * 0.89);
            nb = Math.Max(0.0,   b * 0.78);
        } else {
            // City & domestic plaster/masonry: photorealistic Makrana cream limestone & subtle Jaipur pale rose-sandstone!
            // Leaves Attila's warm desert sunlight looking natural instead of over-saturated neon orange!
            if (lum > 162) {
                nr = Math.Min(252.0, r * 1.01 + 2.0);
                ng = Math.Min(248.0, g * 0.99);
                nb = Math.Max(0.0,   b * 0.94);
            } else {
                nr = Math.Min(240.0, r * 1.06 + 4.0);
                ng = Math.Min(226.0, g * 0.91);
                nb = Math.Max(0.0,   b * 0.84);
            }
        }
    }

    public static byte[] RegradeDxt1(byte[] src, string mode) {
        if (src[0] != 'D' || src[1] != 'D' || src[2] != 'S' || src[3] != ' ')
            throw new Exception("Not DDS");
        if (src[84] != 'D' || src[85] != 'X' || src[86] != 'T' || src[87] != '1')
            throw new Exception("Not DXT1");
        byte[] dst = (byte[])src.Clone();
        int n = dst.Length;
        for (int pos = 128; pos + 8 <= n; pos += 8) {
            ushort c0 = (ushort)(dst[pos] | (dst[pos + 1] << 8));
            ushort c1 = (ushort)(dst[pos + 2] | (dst[pos + 3] << 8));
            bool wasGt = c0 > c1;
            int r0, g0, b0, r1, g1, b1;
            Rgb565To8(c0, out r0, out g0, out b0);
            Rgb565To8(c1, out r1, out g1, out b1);
            double nr0, ng0, nb0, nr1, ng1, nb1;
            GradePixel(r0, g0, b0, mode, out nr0, out ng0, out nb0);
            GradePixel(r1, g1, b1, mode, out nr1, out ng1, out nb1);
            ushort nc0 = Rgb8To565(nr0, ng0, nb0);
            ushort nc1 = Rgb8To565(nr1, ng1, nb1);

            if (wasGt && nc0 <= nc1) {
                if (nc0 < nc1) {
                    ushort tmp = nc0; nc0 = nc1; nc1 = tmp;
                    uint idx = BitConverter.ToUInt32(dst, pos + 4) ^ 0x55555555u;
                    dst[pos + 4] = (byte)(idx & 0xFF);
                    dst[pos + 5] = (byte)((idx >> 8) & 0xFF);
                    dst[pos + 6] = (byte)((idx >> 16) & 0xFF);
                    dst[pos + 7] = (byte)((idx >> 24) & 0xFF);
                } else if (nc0 < 0xFFFF) {
                    nc0++;
                }
            } else if (!wasGt && nc0 > nc1) {
                ushort tmp = nc0; nc0 = nc1; nc1 = tmp;
                uint idx = BitConverter.ToUInt32(dst, pos + 4);
                uint sw = 0;
                for (int sh = 0; sh < 32; sh += 2) {
                    uint v = (idx >> sh) & 3u;
                    if (v == 0) v = 1; else if (v == 1) v = 0;
                    sw |= (v << sh);
                }
                dst[pos + 4] = (byte)(sw & 0xFF);
                dst[pos + 5] = (byte)((sw >> 8) & 0xFF);
                dst[pos + 6] = (byte)((sw >> 16) & 0xFF);
                dst[pos + 7] = (byte)((sw >> 24) & 0xFF);
            }
            dst[pos]     = (byte)(nc0 & 0xFF);
            dst[pos + 1] = (byte)((nc0 >> 8) & 0xFF);
            dst[pos + 2] = (byte)(nc1 & 0xFF);
            dst[pos + 3] = (byte)((nc1 >> 8) & 0xFF);
        }
        return dst;
    }

    public static Bitmap DecodeDxt1Mip0(byte[] dds) {
        int h = BitConverter.ToInt32(dds, 12);
        int w = BitConverter.ToInt32(dds, 16);
        byte[] bgra = new byte[w * h * 4];
        int bxc = Math.Max(1, w / 4);
        int byc = Math.Max(1, h / 4);
        int pos = 128;
        int[] pr = new int[4], pg = new int[4], pb = new int[4];
        for (int by = 0; by < byc; by++) {
            for (int bx = 0; bx < bxc; bx++) {
                ushort c0 = (ushort)(dds[pos] | (dds[pos + 1] << 8));
                ushort c1 = (ushort)(dds[pos + 2] | (dds[pos + 3] << 8));
                uint bits = BitConverter.ToUInt32(dds, pos + 4);
                pos += 8;
                Rgb565To8(c0, out pr[0], out pg[0], out pb[0]);
                Rgb565To8(c1, out pr[1], out pg[1], out pb[1]);
                if (c0 > c1) {
                    pr[2] = (2 * pr[0] + pr[1]) / 3; pg[2] = (2 * pg[0] + pg[1]) / 3; pb[2] = (2 * pb[0] + pb[1]) / 3;
                    pr[3] = (pr[0] + 2 * pr[1]) / 3; pg[3] = (pg[0] + 2 * pg[1]) / 3; pb[3] = (pb[0] + 2 * pb[1]) / 3;
                } else {
                    pr[2] = (pr[0] + pr[1]) / 2; pg[2] = (pg[0] + pg[1]) / 2; pb[2] = (pb[0] + pb[1]) / 2;
                    pr[3] = 0; pg[3] = 0; pb[3] = 0;
                }
                for (int py = 0; py < 4; py++) {
                    int yy = by * 4 + py; if (yy >= h) continue;
                    for (int px = 0; px < 4; px++) {
                        int xx = bx * 4 + px; if (xx >= w) continue;
                        int ci = (int)((bits >> (2 * (py * 4 + px))) & 3u);
                        int o = (yy * w + xx) * 4;
                        bgra[o] = (byte)pb[ci]; bgra[o + 1] = (byte)pg[ci]; bgra[o + 2] = (byte)pr[ci]; bgra[o + 3] = 255;
                    }
                }
            }
        }
        Bitmap bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
        BitmapData bd = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, bmp.PixelFormat);
        Marshal.Copy(bgra, 0, bd.Scan0, bgra.Length);
        bmp.UnlockBits(bd);
        return bmp;
    }

    public static void ProcessAll(string manifestPath, string qaOutPath) {
        string[] rows = File.ReadAllLines(manifestPath);
        Bitmap qa = new Bitmap(1400, 760, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(qa)) {
            g.Clear(Color.FromArgb(255, 24, 26, 32));
            Font font = new Font("Consolas", 10, FontStyle.Bold);
            int qaCol = 0;
            foreach (string line in rows) {
                if (string.IsNullOrWhiteSpace(line)) continue;
                string[] parts = line.Split('|');
                byte[] src = File.ReadAllBytes(parts[0]);
                byte[] dst = RegradeDxt1(src, parts[2]);
                Directory.CreateDirectory(Path.GetDirectoryName(parts[1]));
                File.WriteAllBytes(parts[1], dst);
                string fn = Path.GetFileName(parts[1]);
                if (fn.Contains("dome_diffuse") || fn.Contains("city_diffuse") || fn.Contains("fort_small_walls") || fn.Contains("domestic_atlas_diffuse") || fn.Contains("statues_diffuse")) {
                    using (Bitmap bOrig = DecodeDxt1Mip0(src))
                    using (Bitmap bNew  = DecodeDxt1Mip0(dst)) {
                        int x = 16 + qaCol * 272;
                        g.DrawString("BEFORE: " + fn.Replace("gupta_bt_", ""), font, Brushes.SkyBlue, x, 10);
                        g.DrawImage(bOrig, x, 30, 256, 330);
                        g.DrawString("AFTER:  " + fn, font, Brushes.Orange, x, 376);
                        g.DrawImage(bNew,  x, 396, 256, 330);
                        qaCol++;
                    }
                }
            }
        }
        qa.Save(qaOutPath, ImageFormat.Png);
        qa.Dispose();
    }
}
"""
    ps = f"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
[GuptaBattleTexGrader]::ProcessAll('{manifest_p}', '{os.path.join(QA_DIR, "gupta_battle_textures_qa.png")}')
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    os.remove(manifest_p)
    print(f"[DDS ] Re-graded all {len(tex_pairs)} battle-map diffuse textures + saved QA sheet!")


# ==============================================================================
# 2. CUSTOM 3D BATTLE-SCALE GUPTA NAGARA SHIKHARA INNER TEMPLE SANCTUM (24m TALL!)
# ==============================================================================
def build_battle_temple_sanctum(m2_pp, m2_idx):
    """
    Creates rigidmodels/buildings/gupta_temple_sanctum/:
      - Monumental 19.6m x 19.6m x 24.0m tall 3D Indian Nagara Shikhara Hindu Temple!
      - Uses our battle-scale 512x512/1024x1024 Gupta sandstone/shikhara/marble/gold atlas
        (copied to rigidmodels/buildings/textures/gupta_temple_sanctum_diffuse.dds & _normal.dds).
      - Encodes into vanilla sassanid_statue_large's exact 1-group mat=68 default_dry RMV2 v6 header
        (preserving exact 4-LOD structure so the temple renders cleanly at all camera distances!).
      - Clones sassanid_civic_building_1_tech.cs2.parsed (19.8m x 19.8m exact square stone collision!)
        + .meta files so units walk cleanly around the stepped plinth without ever clipping through!
    """
    # 1. Copy/prepare crisp battle-scale temple textures (diffuse, normal, specular, mask, gloss)
    btl_tex_dir = os.path.join(ROOT, "rigidmodels", "buildings", "textures")
    os.makedirs(btl_tex_dir, exist_ok=True)
    camp_tex_dir = os.path.join(ROOT, "rigidmodels", "campaign", "settlements", "textures")

    diff_dst = os.path.join(btl_tex_dir, "gupta_temple_sanctum_diffuse.dds")
    norm_dst = os.path.join(btl_tex_dir, "gupta_temple_sanctum_normal.dds")
    # Reuse our crisp procedural 4x4 Gupta Indian architecture atlas (red sandstone, carved shikhara bhumi tiers,
    # Makrana marble colonnades, saffron phamsana roof, burnished gold amalaka/kalasha, saffron dhvaja flag)!
    open(diff_dst, "wb").write(open(os.path.join(camp_tex_dir, "gupta_city_atlas.dds"), "rb").read())
    open(norm_dst, "wb").write(open(os.path.join(camp_tex_dir, "gupta_city_atlas_n.dds"), "rb").read())

    # 2. Construct the monumental 3D Battle-Scale Gupta Nagara Shikhara Temple!
    # Coordinate convention in Attila battle buildings (verified from sassanid_civic_building_1):
    #   X in [-9.8, +9.8] (19.6m wide), Z in [-9.8, +9.8] (19.6m deep), Y = height (-4.0m skirt .. +24.2m Kalasha/Flag!)
    m = C3D.MeshBuilder()

    # A. Deep foundation skirt + 3-stepped red-sandstone Jagati plinth (19.6m -> 17.6m -> 15.6m)
    m.add_box(0.0, -4.0, 0.0, 19.6, 5.1, 19.6, C3D.UV_RED_STONE, C3D.UV_COURTYARD)    # Y: -4.0 .. +1.1
    m.add_box(0.0,  1.1, 0.0, 17.8, 1.0, 17.8, C3D.UV_DARK_TRIM, C3D.UV_COURTYARD)    # Y: +1.1 .. +2.1
    m.add_box(0.0,  2.1, 0.0, 15.8, 0.9, 15.8, C3D.UV_MARBLE,    C3D.UV_COURTYARD)    # Y: +2.1 .. +3.0
    yp = 3.0  # Main sanctuary terrace floor (+3.0m above plaza!)

    # Wide carved sandstone axial ceremonial staircases on all 4 faces (rising from Y=0 to Y=3.0m)
    for step_i in range(6):
        sy = step_i * 0.50
        sh = 0.52
        dist = 10.0 - step_i * 0.36
        # Front (+Z) & Rear (-Z) grand stairs
        m.add_box(0.0, sy,  dist, 5.4, sh, 0.72, C3D.UV_RED_STONE, C3D.UV_COURTYARD)
        m.add_box(0.0, sy, -dist, 4.4, sh, 0.72, C3D.UV_RED_STONE, C3D.UV_COURTYARD)
        # Left (-X) & Right (+X) stairs
        m.add_box( dist, sy, 0.0, 0.72, sh, 4.4, C3D.UV_RED_STONE, C3D.UV_COURTYARD)
        m.add_box(-dist, sy, 0.0, 0.72, sh, 4.4, C3D.UV_RED_STONE, C3D.UV_COURTYARD)
    # Flanking stair balustrades
    for sx in (-2.9, 2.9):
        m.add_box(sx, 0.0, 9.2, 0.55, 2.6, 2.6, C3D.UV_DARK_TRIM, C3D.UV_MARBLE)

    # B. Carved Makrana marble parapet wall ringing the terrace (with openings at the 4 stairs)
    for sx in (-5.6, 5.6):
        m.add_box(sx, yp,  7.55, 4.2, 1.15, 0.55, C3D.UV_BATTLEMENT, C3D.UV_MARBLE)
        m.add_box(sx, yp, -7.55, 4.2, 1.15, 0.55, C3D.UV_BATTLEMENT, C3D.UV_MARBLE)
    for sz in (-5.6, 5.6):
        m.add_box( 7.55, yp, sz, 0.55, 1.15, 4.2, C3D.UV_BATTLEMENT, C3D.UV_MARBLE)
        m.add_box(-7.55, yp, sz, 0.55, 1.15, 4.2, C3D.UV_BATTLEMENT, C3D.UV_MARBLE)

    # C. Four Corner Sandstone Chhatri Kiosk Pavilions (marking the 4 sacred cardinal corners!)
    for cx in (-6.5, 6.5):
        for cz in (-6.5, 6.5):
            m.add_chhatri_tower(cx, yp, cz, 2.35, 4.4, with_flag=(cz > 0))

    # D. Grand Pillared Front Mandapa Assembly Hall (+Z side, centered at z=+2.8m)
    m.add_mandapa_hall(0.0, yp, 2.9, 8.6, 5.6, 4.2, roof_steps=4, wall_uv=C3D.UV_MARBLE)
    # Iconic Indian Carved Torana Ceremonial Gateway Arch at the front entrance (+Z = +7.3m)!
    m.add_torana_gate(0.0, yp, 7.25, 5.2, 4.6)
    # Twin Ashokan/Gupta Garuda Victory Pillars flanking the front approach!
    m.add_garuda_pillar(-4.2, yp, 6.8, 5.8)
    m.add_garuda_pillar( 4.2, yp, 6.8, 5.8)

    # E. Monumental Central Garbhagriha Sanctum Base + Soaring 10-Tier Nagara Shikhara Spire!
    # Centered at (0, yp, -1.8), rising from Y=3.0m all the way to Y=24.2m!
    # Cruciform Pancharatha stepped sanctuary walls (authentic Gupta temple plan!)
    m.add_box(0.0, yp, -1.8, 8.2, 4.6, 8.2, C3D.UV_SHIKHARA, C3D.UV_DARK_TRIM)
    m.add_box(0.0, yp, -1.8, 9.2, 4.4, 5.0, C3D.UV_SHIKHARA, C3D.UV_DARK_TRIM)
    m.add_box(0.0, yp, -1.8, 5.0, 4.4, 9.2, C3D.UV_SHIKHARA, C3D.UV_DARK_TRIM)
    # Ornate dark red-sandstone cornice ledge
    m.add_box(0.0, yp + 4.6, -1.8, 8.8, 0.55, 8.8, C3D.UV_DARK_TRIM, C3D.UV_SAFFRON_ROOF)
    ys = yp + 5.15  # 8.15m base of soaring curvilinear Shikhara

    # Main 10-tier curvilinear Nagara Shikhara spire (height = 13.8m -> top at Y=22.0m + Amalaka/Kalasha/Flag to ~25m!)
    m.add_nagara_shikhara(0.0, ys, -1.8, 7.6, 13.4, tiers=10, with_flag=True)

    # Four sculpted Urushringa (subsidiary clinging mini-spires) on the 4 faces of the main Shikhara!
    for ux, uz in [(-4.1, -1.8), (4.1, -1.8), (0.0, -5.9), (0.0, 2.3)]:
        m.add_box(ux, yp + 2.4, uz, 2.7, 2.8, 2.7, C3D.UV_SHIKHARA, C3D.UV_DARK_TRIM)
        m.add_nagara_shikhara(ux, yp + 5.2, uz, 2.5, 6.2, tiers=5, with_flag=False)

    # Rear & Side pillared pradakshina (circumambulation) cloister galleries
    for sx in (-5.6, 5.6):
        m.add_box(sx, yp, -1.8, 2.2, 3.3, 6.4, C3D.UV_COLONNADE, C3D.UV_SAFFRON_ROOF)
        m.add_frustum(sx, yp + 3.3, -1.8, 2.5, 6.7, 1.5, 5.7, 0.9, C3D.UV_SAFFRON_ROOF, C3D.UV_DARK_TRIM)

    print(f"[3D  ] Built Battle-Scale Gupta Temple Sanctum mesh: {len(m.verts):,} verts, {len(m.indices)//3:,} tris")

    # 3. Encode into 4-LOD RMV2 v6 using sassanid_statue_large's exact mat=68 default_dry template!
    tpl_key = "rigidmodels/buildings/sassanid_statue_large/sassanid_statue_large_piece01_destruct01.rigid_model_v2"
    tpl_raw = read_pack_entry(m2_pp, *m2_idx[tpl_key])
    ver, lod_cnt = struct.unpack_from("<II", tpl_raw, 4)
    assert ver == 6 and lod_cnt == 4
    lod_hdrs_orig = [struct.unpack_from("<4If", tpl_raw, 140 + li * 20) for li in range(lod_cnt)]
    g0_off = lod_hdrs_orig[0][3]
    gtype, _, v_off, _, _, _ = struct.unpack_from("<6I", tpl_raw, g0_off)
    assert gtype == 68 and v_off == 2248
    g_hdr_tpl = bytearray(tpl_raw[g0_off : g0_off + 2248])

    # Swap diffuse & normal texture paths cleanly inside the fixed 256-byte slots (@944, @1204)
    def set_tex_slot(buf, off_pos, new_rel_str):
        nb = new_rel_str.encode("ascii")
        assert len(nb) < 256
        buf[off_pos : off_pos + 256] = nb + b"\x00" * (256 - len(nb))

    set_tex_slot(g_hdr_tpl, 944,  "rigidmodels/buildings/textures/gupta_temple_sanctum_diffuse.dds")
    set_tex_slot(g_hdr_tpl, 1204, "rigidmodels/buildings/textures/gupta_temple_sanctum_normal.dds")
    # Keep vanilla specular (@1464), test_mask (@1724), gloss (@1984) as clean stone/bronze response!

    # Pack 32-byte RMV2 v6 vertices (4xhalf pos + 2xhalf uv0 + 2xhalf uv1 + 4xB norm/tang/bitang/col)
    vbuf = bytearray()
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    for (x, y, z, u, v, nx, ny, nz, tx, ty, tz, bx, by, bz) in m.verts:
        if x < minx: minx = x
        if y < miny: miny = y
        if z < minz: minz = z
        if x > maxx: maxx = x
        if y > maxy: maxy = y
        if z > maxz: maxz = z
        vbuf += struct.pack(
            "<8H",
            C3D.float_to_f16(x), C3D.float_to_f16(y), C3D.float_to_f16(z), C3D.float_to_f16(1.0),
            C3D.float_to_f16(u), C3D.float_to_f16(v), C3D.float_to_f16(u), C3D.float_to_f16(v),
        )
        vbuf += C3D.pack_norm_u8(nx, ny, nz)
        vbuf += C3D.pack_norm_u8(tx, ty, tz)
        vbuf += C3D.pack_norm_u8(bx, by, bz)
        vbuf += b"\x00\x00\x00\x00"
    assert len(m.verts) < 65535
    vbytes = bytes(vbuf)
    ibytes = struct.pack(f"<{len(m.indices)}H", *m.indices)
    bbox = (minx, miny, minz, maxx, maxy, maxz)
    vcnt = len(m.verts)
    icnt = len(m.indices)
    sec_sz = 2248 + len(vbytes) + len(ibytes)
    struct.pack_into("<IIIIII", g_hdr_tpl, 0, 68, sec_sz, 2248, vcnt, 2248 + len(vbytes), icnt)
    struct.pack_into("<6f", g_hdr_tpl, 24, *bbox)
    g_blob = bytes(g_hdr_tpl) + vbytes + ibytes

    # Assemble clean 4-LOD RMV2 v6 (same crisp mesh across LOD0..3; total ~240 KB!)
    file_hdr = bytearray(tpl_raw[:140])
    new_lod_hdrs = bytearray()
    cur_off = 140 + lod_cnt * 20
    lod_dists = [150.0, 350.0, 700.0, 1500.0]
    for li in range(lod_cnt):
        new_lod_hdrs += struct.pack("<4If", 1, len(vbytes), len(ibytes), cur_off, lod_dists[li])
        cur_off += len(g_blob)
    rmv2_bytes = bytes(file_hdr) + bytes(new_lod_hdrs) + g_blob * lod_cnt

    # 4. Write rigidmodels/buildings/gupta_temple_sanctum/ (RMV2 x3 destruct states + .meta x3 + _tech.cs2.parsed!)
    out_dir = os.path.join(ROOT, "rigidmodels", "buildings", "gupta_temple_sanctum")
    os.makedirs(out_dir, exist_ok=True)
    col_src_dir = "rigidmodels/buildings/sassanid_civic_building_1/"
    # Clone exact 19.8m x 19.8m square stone collision & meta files
    for k in sorted(m2_idx):
        if k.startswith(col_src_dir):
            bn = os.path.basename(k)
            new_bn = bn.replace("sassanid_civic_building_1", "gupta_temple_sanctum")
            if bn.endswith(".rigid_model_v2"):
                open(os.path.join(out_dir, new_bn), "wb").write(rmv2_bytes)
            else:
                open(os.path.join(out_dir, new_bn), "wb").write(read_pack_entry(m2_pp, *m2_idx[k]))
    print(f"[RMV2] Wrote gupta_temple_sanctum ({len(rmv2_bytes):,} B RMV2 + 19.8m square .cs2.parsed collision!)")

    # 5. Software-render multi-angle 3D QA preview of the battle-scale temple!
    render_temple_qa(m, os.path.join(QA_DIR, "gupta_city_atlas_qa.png"), os.path.join(QA_DIR, "gupta_battle_temple_qa.png"))
    return m


def render_temple_qa(mesh, atlas_png, out_png):
    """Renders 3 camera views (Hero Front-3/4, Rear-3/4, Top-Down Orthographic) of our 24m Temple Sanctum."""
    import tempfile
    v_tmp = os.path.join(QA_DIR, "_tmp_temple_v.bin")
    i_tmp = os.path.join(QA_DIR, "_tmp_temple_i.bin")
    with open(v_tmp, "wb") as f:
        for (x, y, z, u, v, nx, ny, nz, *_) in mesh.verts:
            f.write(struct.pack("<8f", x, y, z, u, v, nx, ny, nz))
    with open(i_tmp, "wb") as f:
        for idx in mesh.indices:
            f.write(struct.pack("<I", idx))

    cs = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class TemplePreviewRenderer {
    public static void Render(string vPath, string iPath, string atlasPath, string outPath) {
        byte[] vb = File.ReadAllBytes(vPath);
        byte[] ib = File.ReadAllBytes(iPath);
        int vcnt = vb.Length / 32;
        int icnt = ib.Length / 4;
        float[] V = new float[vcnt * 8];
        Buffer.BlockCopy(vb, 0, V, 0, vb.Length);
        int[] I = new int[icnt];
        Buffer.BlockCopy(ib, 0, I, 0, ib.Length);

        Bitmap atlas = new Bitmap(atlasPath);
        int aw = atlas.Width, ah = atlas.Height;
        BitmapData abd = atlas.LockBits(new Rectangle(0, 0, aw, ah), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] apix = new byte[aw * ah * 4];
        Marshal.Copy(abd.Scan0, apix, 0, apix.Length);
        atlas.UnlockBits(abd);
        atlas.Dispose();

        int W = 1260, H = 440;
        byte[] fb = new byte[W * H * 4];
        for (int p = 0; p < W * H; p++) { fb[p*4]=36; fb[p*4+1]=30; fb[p*4+2]=26; fb[p*4+3]=255; }

        double[,] cams = new double[,] {
            { 28.0, 20.0, 32.0,  0.0, 9.0, -0.5 },  // Hero Front-3/4
            {-28.0, 18.0,-28.0,  0.0, 9.0, -0.5 },  // Rear-3/4
            {  0.1, 46.0, 10.0,  0.0, 4.0, -0.5 },  // Elevated Top-Down
        };
        double lx = 0.55, ly = 0.72, lz = 0.42;

        for (int ci = 0; ci < 3; ci++) {
            int ox = ci * 420, vw = 420, vh = 440;
            float[] zb = new float[vw * vh];
            for (int k = 0; k < zb.Length; k++) zb[k] = 1e9f;

            double cx = cams[ci,0], cy = cams[ci,1], cz = cams[ci,2];
            double tx = cams[ci,3], ty = cams[ci,4], tz = cams[ci,5];
            double fx = tx - cx, fy = ty - cy, fz = tz - cz;
            double fl = Math.Sqrt(fx*fx + fy*fy + fz*fz); fx /= fl; fy /= fl; fz /= fl;
            double rx = -fz, ry = 0, rz = fx;
            double rl = Math.Sqrt(rx*rx + rz*rz); rx /= rl; rz /= rl;
            double ux = ry*fz - rz*fy, uy = rz*fx - rx*fz, uz = rx*fy - ry*fx;

            double focal = 480.0;
            double[] sx = new double[vcnt], sy = new double[vcnt], sz = new double[vcnt];
            for (int vi = 0; vi < vcnt; vi++) {
                double dx = V[vi*8] - cx, dy = V[vi*8+1] - cy, dz = V[vi*8+2] - cz;
                double px = dx*rx + dy*ry + dz*rz;
                double py = dx*ux + dy*uy + dz*uz;
                double pz = dx*fx + dy*fy + dz*fz;
                sz[vi] = pz;
                if (pz > 0.2) {
                    sx[vi] = vw * 0.5 + (px / pz) * focal;
                    sy[vi] = vh * 0.54 - (py / pz) * focal;
                }
            }

            for (int t = 0; t < icnt; t += 3) {
                int a = I[t], b = I[t+1], c = I[t+2];
                if (sz[a] <= 0.3 || sz[b] <= 0.3 || sz[c] <= 0.3) continue;
                double x0 = sx[a], y0 = sy[a], x1 = sx[b], y1 = sy[b], x2 = sx[c], y2 = sy[c];
                double area = (x1 - x0)*(y2 - y0) - (y1 - y0)*(x2 - x0);
                if (Math.Abs(area) < 0.01) continue;
                int minX = Math.Max(0, (int)Math.Floor(Math.Min(x0, Math.Min(x1, x2))));
                int maxX = Math.Min(vw - 1, (int)Math.Ceiling(Math.Max(x0, Math.Max(x1, x2))));
                int minY = Math.Max(0, (int)Math.Floor(Math.Min(y0, Math.Min(y1, y2))));
                int maxY = Math.Min(vh - 1, (int)Math.Ceiling(Math.Max(y0, Math.Max(y1, y2))));
                double nx = V[a*8+5], ny = V[a*8+6], nz = V[a*8+7];
                double ndl = Math.Max(0.28, Math.Min(1.15, 0.34 + 0.78 * Math.Abs(nx*lx + ny*ly + nz*lz)));
                double invA = 1.0 / area;

                for (int py = minY; py <= maxY; py++) {
                    for (int px = minX; px <= maxX; px++) {
                        double w0 = ((x1 - px)*(y2 - py) - (y1 - py)*(x2 - px)) * invA;
                        double w1 = ((x2 - px)*(y0 - py) - (y2 - py)*(x0 - px)) * invA;
                        double w2 = 1.0 - w0 - w1;
                        if (w0 < -1e-4 || w1 < -1e-4 || w2 < -1e-4) continue;
                        float z = (float)(w0*sz[a] + w1*sz[b] + w2*sz[c]);
                        int zi = py * vw + px;
                        if (z < zb[zi]) {
                            zb[zi] = z;
                            double u = w0*V[a*8+3] + w1*V[b*8+3] + w2*V[c*8+3];
                            double v = w0*V[a*8+4] + w1*V[b*8+4] + w2*V[c*8+4];
                            int tx_i = ((int)(u * aw) % aw + aw) % aw;
                            int ty_i = ((int)(v * ah) % ah + ah) % ah;
                            int ao = (ty_i * aw + tx_i) * 4;
                            int fo = (py * W + (ox + px)) * 4;
                            fb[fo]   = (byte)Math.Min(255, (int)(apix[ao]   * ndl));
                            fb[fo+1] = (byte)Math.Min(255, (int)(apix[ao+1] * ndl));
                            fb[fo+2] = (byte)Math.Min(255, (int)(apix[ao+2] * ndl));
                            fb[fo+3] = 255;
                        }
                    }
                }
            }
        }

        Bitmap bmp = new Bitmap(W, H, PixelFormat.Format32bppArgb);
        BitmapData bd = bmp.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, bmp.PixelFormat);
        Marshal.Copy(fb, 0, bd.Scan0, fb.Length);
        bmp.UnlockBits(bd);
        using (Graphics g = Graphics.FromImage(bmp)) {
            Font f = new Font("Consolas", 11, FontStyle.Bold);
            g.DrawString("GUPTA BATTLE TEMPLE SANCTUM - Front 3/4 (24m tall)", f, Brushes.Gold, 14, 10);
            g.DrawString("Rear 3/4 (Nagara Shikhara + Urushringas)", f, Brushes.Gold, 434, 10);
            g.DrawString("Elevated Plan (19.6m x 19.6m Pancharatha)", f, Brushes.Gold, 854, 10);
        }
        bmp.Save(outPath, ImageFormat.Png);
        bmp.Dispose();
    }
}
"""
    ps = f"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
[TemplePreviewRenderer]::Render('{v_tmp}', '{i_tmp}', '{atlas_png}', '{out_png}')
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    os.remove(v_tmp)
    os.remove(i_tmp)
    print(f"[QA  ] Saved 3D battle temple preview -> {out_png}")


# ==============================================================================
# 3. MAIN PHASE 2 BUILDER
# ==============================================================================
def main():
    d_pp  = os.path.join(GAME_DATA, "data.pack");    d_idx  = iter_pack(d_pp)
    t4_pp = os.path.join(GAME_DATA, "tiles4.pack");  t4_idx = iter_pack(t4_pp)
    m2_pp = os.path.join(GAME_DATA, "models2.pack"); m2_idx = iter_pack(m2_pp)

    # 1. Load vanilla battlefield_buildings & models_building (v3)
    ver_bb, fields_bb, bb_rows = parse_flat_db(
        read_pack_entry(d_pp, *d_idx["db/battlefield_buildings_tables/battlefield_buildings"]),
        "battlefield_buildings_tables",
    )
    ver_mb, mb_rows = parse_models_building_v3(
        read_pack_entry(d_pp, *d_idx["db/models_building_tables/models_building"])
    )
    bb_map = {r["key"]: r for r in bb_rows}
    mb_map = {r["key"]: r for r in mb_rows}

    # 2. Scan all 12 source chassis tiles to find every Sassanid/Persian/Eastern building key
    chassis_tiles = [
        "settlement_sassanid_cities/sassanid_city_a/minor",
        "settlement_sassanid_cities/sassanid_city_c/small",
        "settlement_sassanid_cities/sassanid_city_c/medium",
        "settlement_sassanid_cities/sassanid_city_b/minor",
        "settlement_sassanid_cities/sassanid_city_b/small",
        "settlement_sassanid_cities/sassanid_city_b/medium",
        "settlement_sassanid_ports/sassanid_port_a/minor",
        "settlement_sassanid_ports/sassanid_port_a/small",
        "settlement_sassanid_ports/sassanid_port_a/medium",
        "settlement_sassanid_ports/sassanid_port_b/minor",
        "settlement_sassanid_ports/sassanid_port_b/small",
        "settlement_sassanid_ports/sassanid_port_b/medium",
    ]
    used_bkeys = set()
    for tile in chassis_tiles:
        raw = read_pack_entry(t4_pp, *t4_idx[f"terrain/tiles/battle/{tile}/building_list"])
        esf = E.EsfFile.from_bytes(raw)
        for it in esf.root.children[0].items:
            used_bkeys.add(it[0].get_str(esf))
        # ALSO scan bmd_data_escalation{1,2,3}.xml so outer gatehouses (sassanid_fort_small_wall_gateway_a) & arrow towers are included!
        for esc in (1, 2, 3):
            ek = f"terrain/tiles/battle/{tile}/bmd_data_escalation{esc}.xml"
            if ek in t4_idx:
                etxt = read_pack_entry(t4_pp, *t4_idx[ek]).decode("utf-8", errors="replace")
                for bm_m in re.finditer(r"building_key='([^']+)'", etxt):
                    used_bkeys.add(bm_m.group(1))
    used_bkeys.add("tower_eastern")  # Ensure sanctum tower base is always included!

    # Identify all building keys whose RMV2s reference sassanid/persian/eastern diffuse textures
    recolor_keys = {}  # old_bk -> (new_bk, old_mdir, new_mname)
    used_dds = set()
    for bk in sorted(used_bkeys):
        bb = bb_map.get(bk)
        if not bb:
            continue
        mb = mb_map.get(bb["model"])
        if not mb:
            continue
        mpath = "rigidmodels/" + mb["logic_file"].lower().replace("\\", "/")
        mdir = os.path.dirname(mpath)
        rmvs = [k for k in m2_idx if k.startswith(mdir + "/") and k.endswith(".rigid_model_v2")]
        found = set()
        for r in rmvs:
            blob = read_pack_entry(m2_pp, *m2_idx[r])
            for d in re.findall(rb"[A-Za-z0-9_/\\\-]+\.dds", blob):
                ds = d.decode("ascii", errors="ignore").lower().replace("\\", "/")
                if "diffuse" in ds and any(w in ds for w in ("sassanid", "persian", "eastern")):
                    found.add(ds)
        if found:
            used_dds.update(found)
            if bk == "tower_eastern":
                new_bk = "gupta_sanctum_tower"
            elif bk.startswith("sassanid_"):
                new_bk = "gupta_" + bk[len("sassanid_"):]
            elif bk.startswith("persian_"):
                new_bk = "gupta_" + bk[len("persian_"):]
            elif bk.startswith("eastern_"):
                new_bk = "gupta_" + bk[len("eastern_"):]
            else:
                new_bk = "gupta_" + bk
            old_mname = os.path.basename(mdir)
            new_mname = new_bk
            recolor_keys[bk] = (new_bk, mdir, old_mname, new_mname)

    print(f"[PLAN] Cloning {len(recolor_keys)} Gupta battle buildings & re-grading {len(used_dds)} DXT1 diffuse DDS...")

    # 3. Extract & batch color-grade all 29 DXT1 diffuse DDS textures!
    dds_swap_map = {}  # old_rel_lower -> new_rel_ascii
    tmp_dir = os.path.join(QA_DIR, "_tmp_dds_src")
    os.makedirs(tmp_dir, exist_ok=True)
    btl_tex_dir = os.path.join(ROOT, "rigidmodels", "buildings", "textures")
    os.makedirs(btl_tex_dir, exist_ok=True)
    tex_pairs = []
    for old_ds in sorted(used_dds):
        bn = os.path.basename(old_ds)
        clean_bn = bn
        for pref in ("sassanid_", "persian_", "eastern_"):
            if clean_bn.startswith(pref):
                clean_bn = clean_bn[len(pref):]
                break
        new_bn = "gupta_bt_" + clean_bn
        new_ds = f"rigidmodels/buildings/textures/{new_bn}"
        assert len(new_ds) < 250
        dds_swap_map[old_ds] = new_ds
        src_tmp = os.path.join(tmp_dir, bn)
        open(src_tmp, "wb").write(read_pack_entry(m2_pp, *m2_idx[old_ds]))
        dst_out = os.path.join(btl_tex_dir, new_bn)
        mode = "city"
        if "dome" in bn:
            mode = "dome"
        elif "fort" in bn or "wall" in bn or "gate" in bn:
            mode = "fort"
        elif "statue" in bn:
            mode = "statue"
        elif "wood" in bn:
            mode = "wood"
        tex_pairs.append((src_tmp, dst_out, mode))
    regrade_battle_textures_batch(tex_pairs)
    # Override gupta_bt_statues_diffuse.dds with our custom carved Clay & Granite Vishnu + Garuda sculpture map!
    import build_gupta_vishnu_statues as VS
    VS.build_vishnu_statue_texture()
    for src_tmp, _, _ in tex_pairs:
        if os.path.exists(src_tmp):
            os.remove(src_tmp)
    try:
        os.rmdir(tmp_dir)
    except OSError:
        pass

    # 4. Clone all 100 building folders from models2.pack -> rigidmodels/buildings/gupta_*/
    #    Swap DDS strings cleanly inside RMV2 v6's fixed 256-byte null-padded texture slots!
    def patch_rmv2_dds_slots(blob: bytes) -> bytes:
        out = bytearray(blob)
        low = blob.lower()
        # Find every .dds path occurrence inside fixed 256-byte null-padded RMV2 texture slots
        for m in re.finditer(rb"rigidmodels[/\\]buildings[/\\]textures[/\\][a-z0-9_\-]+\.dds", low):
            old_path = m.group(0).decode("ascii").replace("\\", "/")
            if old_path in dds_swap_map:
                new_b = dds_swap_map[old_path].encode("ascii")
                start = m.start()
                # Verify 256-byte slot has null padding past current string
                end_old = m.end()
                assert out[end_old] == 0, f"Unexpected non-null byte after DDS at {start}"
                slot_end = start + 256
                assert slot_end <= len(out) and len(new_b) < 256
                # Clear existing string + pad with nulls up to max(end_old, start+len(new_b)+1)
                # (Never touch bytes past the existing null terminator unless new string is longer,
                #  and check slot bytes are zero before overwriting!)
                if len(new_b) > (end_old - start):
                    assert all(b == 0 for b in out[end_old : start + len(new_b) + 1]), f"Slot overflow for {old_path} -> {new_b}"
                out[start : start + len(new_b)] = new_b
                if len(new_b) < (end_old - start):
                    out[start + len(new_b) : end_old] = b"\x00" * ((end_old - start) - len(new_b))
        return bytes(out)

    new_mb_rows = []
    new_bb_rows = []
    cloned_mkeys = set()
    key_remap_manifest = {}  # old_bk -> new_bk (saved for Phase 3!)

    for old_bk, (new_bk, old_mdir, old_mname, new_mname) in sorted(recolor_keys.items()):
        bb = dict(bb_map[old_bk])
        mb = dict(mb_map[bb["model"]])
        key_remap_manifest[old_bk] = new_bk

        # Clone model folder once per new_mname
        if new_mname not in cloned_mkeys:
            cloned_mkeys.add(new_mname)
            dst_dir = os.path.join(ROOT, "rigidmodels", "buildings", new_mname)
            os.makedirs(dst_dir, exist_ok=True)
            for k in sorted(m2_idx):
                if k.startswith(old_mdir + "/"):
                    bn = os.path.basename(k)
                    # Replace model prefix in filename (cs2.parsed, meta, rigid_model_v2)
                    if bn.startswith(old_mname):
                        new_bn = new_mname + bn[len(old_mname):]
                    else:
                        new_bn = bn
                    data = read_pack_entry(m2_pp, *m2_idx[k])
                    if bn.endswith(".rigid_model_v2"):
                        data = patch_rmv2_dds_slots(data)
                    open(os.path.join(dst_dir, new_bn), "wb").write(data)
            # Register in models_building_tables v3
            old_logic_bn = os.path.basename(mb["logic_file"].replace("\\", "/"))
            new_logic_bn = new_mname + old_logic_bn[len(old_mname):] if old_logic_bn.startswith(old_mname) else old_logic_bn
            new_mb_rows.append({
                "display_path": "gupta/cities",
                "key": new_mname,
                "logic_file": f"buildings\\{new_mname}\\{new_logic_bn}",
                "unk_i": mb["unk_i"],
                "raw_tail": mb["raw_tail"],
            })

        # Tune Gupta Durga fortifications (+25% HP + stronger fire/ignition resistance!)
        bb["key"] = new_bk
        bb["model"] = new_mname
        cat = bb["category"]
        if new_bk == "gupta_sanctum_tower":
            bb["hit_points"] = 650          # Tough freestanding sanctum arrow tower (vanilla tower_eastern=350)
            bb["ignition_threshold"] = 2100 # Strong fire resistance vs White Hun fire-arrows!
            bb["burn_rate"] = 0.50
            bb["gun_type"] = "att_tower_stone"
        elif cat in ("fort_wall", "unbreachable_fort_wall"):
            bb["hit_points"] = int(round(bb["hit_points"] * 1.25))          # 1250 -> 1562
            bb["ignition_threshold"] = int(round(bb["ignition_threshold"] * 1.45))  # 1250 -> 1812
            bb["burn_rate"] = round(bb["burn_rate"] * 0.60, 2)
        elif cat == "gate":
            bb["hit_points"] = int(round(bb["hit_points"] * 1.25))          # 1250 -> 1562
            bb["ignition_threshold"] = int(round(bb["ignition_threshold"] * 1.45))
            bb["burn_rate"] = round(bb["burn_rate"] * 0.55, 2)
        elif cat == "fort_tower":
            bb["hit_points"] = int(round(bb["hit_points"] * 1.25))          # 1250 -> 1562
            bb["ignition_threshold"] = int(round(bb["ignition_threshold"] * 1.38))  # 1750 -> 2415
            bb["burn_rate"] = round(bb["burn_rate"] * 0.55, 2)
        new_bb_rows.append(bb)

    # 5. Build custom 3D Battle-Scale Gupta Inner Temple Sanctum + register in BOTH DB tables!
    build_battle_temple_sanctum(m2_pp, m2_idx)
    ref_mb_temple = mb_map["sassanid_civic_building_1"]
    new_mb_rows.append({
        "display_path": "gupta/temples",
        "key": "gupta_temple_sanctum",
        "logic_file": "buildings\\gupta_temple_sanctum\\gupta_temple_sanctum_tech.cs2.parsed",
        "unk_i": ref_mb_temple["unk_i"],
        "raw_tail": ref_mb_temple["raw_tail"],
    })
    ref_bb_temple = dict(bb_map["sassanid_civic_building_1"])
    ref_bb_temple["key"] = "gupta_temple_sanctum"
    ref_bb_temple["model"] = "gupta_temple_sanctum"
    ref_bb_temple["hit_points"] = 5000
    ref_bb_temple["ignition_threshold"] = 5000
    ref_bb_temple["burn_rate"] = 0.0
    ref_bb_temple["can_burn"] = False
    new_bb_rows.append(ref_bb_temple)

    # 6. Write binary db/models_building_tables/gupta_models_building.bin (and round-trip verify!)
    mb_bin = serialize_models_building_v3(ver_mb, new_mb_rows)
    chk_v, chk_r = parse_models_building_v3(mb_bin)
    assert chk_v == ver_mb and len(chk_r) == len(new_mb_rows), "models_building binary round-trip failed!"
    mb_out = os.path.join(ROOT, "db", "models_building_tables", "gupta_models_building.bin")
    os.makedirs(os.path.dirname(mb_out), exist_ok=True)
    open(mb_out, "wb").write(mb_bin)
    print(f"[DBB ] Wrote db\\models_building_tables\\gupta_models_building.bin (v{ver_mb}, {len(new_mb_rows)} rows, {len(mb_bin):,} B, round-trip OK!)")

    # 7. Write db/battlefield_buildings_tables/gupta_battlefield_buildings.tsv
    hdr = [fn for fn, _ in fields_bb]
    meta = f"#battlefield_buildings_tables;{ver_bb};db/battlefield_buildings_tables/gupta_battlefield_buildings" + "\t" * (len(hdr) - 1)
    bb_lines = ["\t".join(hdr), meta]
    for r in new_bb_rows:
        bb_lines.append("\t".join(fmt_val(r[fn], ft) for fn, ft in fields_bb))
    bb_out = os.path.join(ROOT, "db", "battlefield_buildings_tables", "gupta_battlefield_buildings.tsv")
    os.makedirs(os.path.dirname(bb_out), exist_ok=True)
    open(bb_out, "w", encoding="utf-8", newline="\n").write("\n".join(bb_lines) + "\n")
    print(f"[DB  ] Wrote db\\battlefield_buildings_tables\\gupta_battlefield_buildings.tsv (v{ver_bb}, {len(new_bb_rows)} rows)")

    # Save remap JSON for Phase 3 tile builder
    import json
    map_out = os.path.join(ROOT, "work", "gupta_battle_building_remap.json")
    os.makedirs(os.path.dirname(map_out), exist_ok=True)
    json.dump(key_remap_manifest, open(map_out, "w", encoding="utf-8"), indent=2, sort_keys=True)
    print(f"[MAP ] Saved {len(key_remap_manifest)} building key remappings -> {map_out}")
    print("\n[SUCCESS] Phase 2 Gupta Battle Building Kit + 3D Inner Temple Sanctum complete!")


if __name__ == "__main__":
    main()
