#!/usr/bin/env python3
"""
Builds CLEAN-SHAVEN carved Clay & Mysore-Granite Vishnu + Garuda statue textures:
  1. `rigidmodels/buildings/textures/gupta_bt_statues_diffuse.dds` (2048x1024 DXT1 + mips)
  2. `rigidmodels/buildings/textures/gupta_bt_statues_normal.dds`  (2048x1024 DXT5nm + mips)
  3. Remaps all `gupta_statue_{large,medium,small}/*.rigid_model_v2` normal texture slots
     from `sassanid_statues_normal.dds` -> `gupta_bt_statues_normal.dds` (exact 27-byte length!).

Removes EVERY trace of the Sassanid Ahura Mazda / Lamassu Mesopotamian beard & moustache
from BOTH Face A (`gupta_statue_small`) AND Face B (`gupta_statue_large` & `gupta_statue_medium`),
in BOTH the diffuse colour map AND the DXT5nm normal map (flattening curly beard bump ridges
to smooth carved stone chin/cheeks and sculpted Vaishnava lotus-bead chest necklaces/Hara!).

Also renders a high-res BEFORE/AFTER texture + full-body AND close-up 3D head/bust QA sheet
(`work/previews/gupta_vishnu_statues_qa.png`) across all 3 statue RMV2 models!
"""
import os, glob, struct, subprocess

ROOT      = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
QA_DIR    = os.path.join(ROOT, "work", "previews")
os.makedirs(QA_DIR, exist_ok=True)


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


def extract_statue_mesh_for_qa(rmv2_path, out_v_bin, out_i_bin):
    def f16(h):
        s = (h >> 15) & 1; e = (h >> 10) & 31; m = h & 1023
        if e == 0: return (-1.0 if s else 1.0) * (2.0 ** -14) * (m / 1024.0)
        if e == 31: return 0.0
        return (-1.0 if s else 1.0) * (2.0 ** (e - 15)) * (1.0 + m / 1024.0)

    b = open(rmv2_path, "rb").read()
    gcnt, _, _, goff, _ = struct.unpack_from("<4If", b, 140)
    gtype, gsz, voff, vcnt, ioff, icnt = struct.unpack_from("<6I", b, goff)
    stride = (ioff - voff) // max(1, vcnt)
    with open(out_v_bin, "wb") as fv:
        for vi in range(vcnt):
            o = goff + voff + vi * stride
            x = f16(struct.unpack_from("<H", b, o + 0)[0])
            y = f16(struct.unpack_from("<H", b, o + 2)[0])
            z = f16(struct.unpack_from("<H", b, o + 4)[0])
            u = f16(struct.unpack_from("<H", b, o + 8)[0])
            v = f16(struct.unpack_from("<H", b, o + 10)[0])
            nx = (b[o + 16] / 127.5) - 1.0
            ny = (b[o + 17] / 127.5) - 1.0
            nz = (b[o + 18] / 127.5) - 1.0
            fv.write(struct.pack("<8f", x, y, z, u, v, nx, ny, nz))
    with open(out_i_bin, "wb") as fi:
        for ii in range(icnt):
            idx_val = struct.unpack_from("<H", b, goff + ioff + ii * 2)[0]
            fi.write(struct.pack("<I", idx_val))


def _f16_to_f32(h):
    s = (h >> 15) & 1; e = (h >> 10) & 31; m = h & 1023
    if e == 0: return (-1.0 if s else 1.0) * (2.0 ** -14) * (m / 1024.0)
    if e == 31: return 0.0
    return (-1.0 if s else 1.0) * (2.0 ** (e - 15)) * (1.0 + m / 1024.0)


def _f32_to_f16(val):
    raw = struct.unpack("<I", struct.pack("<f", float(val)))[0]
    sign = (raw >> 31) & 1
    exp = ((raw >> 23) & 0xFF) - 127
    mant = raw & 0x7FFFFF
    if exp <= -15:
        return (sign << 15)
    if exp >= 16:
        return (sign << 15) | (31 << 10)
    h_exp = exp + 15
    h_mant = mant >> 13
    return (sign << 15) | (h_exp << 10) | h_mant


def _smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def sculpt_clean_shaven_jaw_in_rmv2(raw_bytes: bytes, sname: str) -> bytes:
    """
    Smoothly slims & tucks in the bulky 3D Mesopotamian square-beard geometry on ALL LODs
    of gupta_statue_{large,medium,small} using a continuous spatial function f(x,y,z),
    giving Lord Vishnu & Garuda a graceful, tapered, clean-shaven classical Indian jawline
    and slender neck with 100% watertight geometry across every UV seam and LOD!
    """
    # Spatial head/beard jaw parameters (measured directly from LOD0 mesh coordinates!)
    params = {
        # (cx, cz, y_cheek_top, y_beard_peak, y_neck_bot, r_max, slim_x, tuck_z)
        "gupta_statue_large":  (-0.05, -0.14, 6.26, 5.92, 5.45, 0.62, 0.36, 0.42),
        "gupta_statue_medium": (-0.03, -0.80, 2.13, 1.92, 1.62, 0.34, 0.36, 0.42),
        "gupta_statue_small":  ( 0.01, -0.05, 2.46, 2.31, 2.10, 0.28, 0.24, 0.30),
    }
    if sname not in params:
        return raw_bytes
    cx, cz, y_top, y_peak, y_bot, r_max, slim_x, tuck_z = params[sname]
    buf = bytearray(raw_bytes)
    ver, lod_cnt = struct.unpack_from("<II", buf, 4)
    if ver != 6:
        return raw_bytes

    # Iterate EVERY LOD header (starting at offset 140, 20 bytes per LOD in RMV2 v6)
    for li in range(lod_cnt):
        gcnt, _, _, goff, _ = struct.unpack_from("<4If", buf, 140 + li * 20)
        cur = goff
        for _ in range(gcnt):
            gtype, gsz, voff, vcnt, ioff, icnt = struct.unpack_from("<6I", buf, cur)
            stride = (ioff - voff) // max(1, vcnt)
            if stride >= 24 and vcnt > 0:
                for vi in range(vcnt):
                    o = cur + voff + vi * stride
                    x = _f16_to_f32(struct.unpack_from("<H", buf, o + 0)[0])
                    y = _f16_to_f32(struct.unpack_from("<H", buf, o + 2)[0])
                    z = _f16_to_f32(struct.unpack_from("<H", buf, o + 4)[0])
                    if y_bot <= y <= y_top:
                        dx = x - cx
                        dz = z - cz
                        rad = (dx * dx + dz * dz) ** 0.5
                        if rad < r_max:
                            # Vertical bell: 0 at cheeks (y_top), 1 at square beard bulge (y_peak..y_bot+20%), 0 at chest (y_bot)
                            w_top = _smoothstep(y_top, y_peak, y)
                            w_bot = _smoothstep(y_bot, y_bot + (y_peak - y_bot) * 0.45, y)
                            w_rad = 1.0 - _smoothstep(r_max * 0.72, r_max, rad)
                            w = w_top * w_bot * w_rad
                            if w > 1e-4:
                                nx = cx + dx * (1.0 - slim_x * w)
                                # Pull protruding front-of-beard (-Z on large/medium, -Z on small) cleanly inward!
                                nz = cz + dz * (1.0 - (tuck_z if dz < 0 else slim_x * 0.45) * w)
                                struct.pack_into("<H", buf, o + 0, _f32_to_f16(nx))
                                struct.pack_into("<H", buf, o + 4, _f32_to_f16(nz))
            cur += gsz
    return bytes(buf)


def patch_statue_rmv2_normals(m2_pp, m2_idx):
    """Re-clones fresh vanilla statue RMV2s from models2.pack, remaps both diffuse & normal
    to gupta_bt_statues_{diffuse,normal}.dds (exact same byte lengths!), and sculpts the
    3D protruding beard slab into a graceful clean-shaven classical Indian jawline!"""
    diff_old, diff_new = b"sassanid_statues_diffuse.dds", b"gupta_bt_statues_diffuse.dds"
    norm_old, norm_new = b"sassanid_statues_normal.dds",  b"gupta_bt_statues_normal.dds"
    assert len(diff_old) == len(diff_new) and len(norm_old) == len(norm_new)
    patched = 0
    for sname in ("gupta_statue_large", "gupta_statue_medium", "gupta_statue_small"):
        van_name = sname.replace("gupta_", "sassanid_")
        sdir = os.path.join(ROOT, "rigidmodels", "buildings", sname)
        for rp in sorted(glob.glob(os.path.join(sdir, "*.rigid_model_v2"))):
            bn = os.path.basename(rp)
            van_bn = bn.replace(sname, van_name)
            van_key = f"rigidmodels/buildings/{van_name}/{van_bn}".lower()
            if van_key in m2_idx:
                with open(m2_pp, "rb") as f:
                    f.seek(m2_idx[van_key][0])
                    raw = f.read(m2_idx[van_key][1])
            else:
                raw = open(rp, "rb").read()
            raw = raw.replace(diff_old, diff_new).replace(norm_old, norm_new)
            # Apply clean-shaven 3D jawline sculpt to intact & anim meshes (not rubble destruct02)
            if "destruct02" not in bn.lower():
                raw = sculpt_clean_shaven_jaw_in_rmv2(raw, sname)
            open(rp, "wb").write(raw)
            patched += 1
    print(f"[STATUE] Sculpted clean-shaven 3D jawlines + remapped diffuse/normal in {patched} statue RMV2 files")


def build_vishnu_statue_texture():
    m2_pp = os.path.join(GAME_DATA, "models2.pack")
    m2_idx = iter_pack(m2_pp)

    src_diff_tmp = os.path.join(QA_DIR, "_tmp_sass_statues_diff.dds")
    src_norm_tmp = os.path.join(QA_DIR, "_tmp_sass_statues_norm.dds")
    dst_diff_dds = os.path.join(ROOT, "rigidmodels", "buildings", "textures", "gupta_bt_statues_diffuse.dds")
    dst_norm_dds = os.path.join(ROOT, "rigidmodels", "buildings", "textures", "gupta_bt_statues_normal.dds")
    qa_png       = os.path.join(QA_DIR, "gupta_vishnu_statues_qa.png")
    tex_png      = os.path.join(QA_DIR, "gupta_vishnu_statues_diffuse.png")

    with open(m2_pp, "rb") as f:
        k1 = "rigidmodels/buildings/textures/sassanid_statues_diffuse.dds"
        f.seek(m2_idx[k1][0]); open(src_diff_tmp, "wb").write(f.read(m2_idx[k1][1]))
        k2 = "rigidmodels/buildings/textures/sassanid_statues_normal.dds"
        f.seek(m2_idx[k2][0]); open(src_norm_tmp, "wb").write(f.read(m2_idx[k2][1]))

    patch_statue_rmv2_normals(m2_pp, m2_idx)

    mesh_bins = []
    for sname in ("gupta_statue_large", "gupta_statue_medium", "gupta_statue_small"):
        rp = os.path.join(ROOT, "rigidmodels", "buildings", sname, f"{sname}_piece01_destruct01.rigid_model_v2")
        vb = os.path.join(QA_DIR, f"_tmp_{sname}_v.bin")
        ib = os.path.join(QA_DIR, f"_tmp_{sname}_i.bin")
        extract_statue_mesh_for_qa(rp, vb, ib)
        mesh_bins.append((sname, vb, ib))

    cs = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;

public static class GuptaVishnuStatuePainter {
    static int Clamp(double v, int lo, int hi) {
        int iv = (int)Math.Round(v);
        return iv < lo ? lo : (iv > hi ? hi : iv);
    }
    static double ClampD(double v, double lo, double hi) {
        return v < lo ? lo : (v > hi ? hi : v);
    }
    static double Smoothstep(double e0, double e1, double x) {
        double t = ClampD((x - e0) / (e1 - e0), 0.0, 1.0);
        return t * t * (3.0 - 2.0 * t);
    }
    static void Rgb565To8(ushort c, out int r, out int g, out int b) {
        r = ((c >> 11) & 31) * 255 / 31;
        g = ((c >> 5) & 63) * 255 / 63;
        b = (c & 31) * 255 / 31;
    }
    static ushort Rgb8To565(int r, int g, int b) {
        int r5 = Clamp(r * 31.0 / 255.0, 0, 31);
        int g6 = Clamp(g * 63.0 / 255.0, 0, 63);
        int b5 = Clamp(b * 31.0 / 255.0, 0, 31);
        return (ushort)((r5 << 11) | (g6 << 5) | b5);
    }
    static double Hash2D(int x, int y) {
        unchecked {
            uint h = (uint)(x * 374761393 + y * 668265263);
            h = (h ^ (h >> 13)) * 1274126177u;
            h = h ^ (h >> 16);
            return (h & 0xFFFFu) / 65535.0;
        }
    }
    static double ValueNoise(double x, double y) {
        int ix = (int)Math.Floor(x), iy = (int)Math.Floor(y);
        double fx = x - ix, fy = y - iy;
        double ux = fx * fx * (3.0 - 2.0 * fx), uy = fy * fy * (3.0 - 2.0 * fy);
        double a = Hash2D(ix, iy), b = Hash2D(ix + 1, iy);
        double c = Hash2D(ix, iy + 1), d = Hash2D(ix + 1, iy + 1);
        return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy;
    }

    static Bitmap DecodeDxt1Mip0(byte[] dds) {
        int h = BitConverter.ToInt32(dds, 12), w = BitConverter.ToInt32(dds, 16);
        byte[] bgra = new byte[w * h * 4];
        int bxc = Math.Max(1, w / 4), byc = Math.Max(1, h / 4);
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

    static byte[] DecodeDxt5Mip0Bgra(byte[] dds, out int w, out int h) {
        h = BitConverter.ToInt32(dds, 12); w = BitConverter.ToInt32(dds, 16);
        byte[] bgra = new byte[w * h * 4];
        int bxc = Math.Max(1, w / 4), byc = Math.Max(1, h / 4);
        int pos = 128;
        int[] pa = new int[8], pr = new int[4], pg = new int[4], pb = new int[4];
        for (int by = 0; by < byc; by++) {
            for (int bx = 0; bx < bxc; bx++) {
                int a0 = dds[pos], a1 = dds[pos + 1];
                pa[0] = a0; pa[1] = a1;
                if (a0 > a1) { for (int k = 1; k <= 6; k++) pa[k + 1] = ((7 - k) * a0 + k * a1) / 7; }
                else { for (int k = 1; k <= 4; k++) pa[k + 1] = ((5 - k) * a0 + k * a1) / 5; pa[6] = 0; pa[7] = 255; }
                ulong abits = 0;
                for (int k = 0; k < 6; k++) abits |= ((ulong)dds[pos + 2 + k]) << (8 * k);
                pos += 8;
                ushort c0 = (ushort)(dds[pos] | (dds[pos + 1] << 8));
                ushort c1 = (ushort)(dds[pos + 2] | (dds[pos + 3] << 8));
                uint bits = BitConverter.ToUInt32(dds, pos + 4);
                pos += 8;
                Rgb565To8(c0, out pr[0], out pg[0], out pb[0]);
                Rgb565To8(c1, out pr[1], out pg[1], out pb[1]);
                pr[2] = (2 * pr[0] + pr[1]) / 3; pg[2] = (2 * pg[0] + pg[1]) / 3; pb[2] = (2 * pb[0] + pb[1]) / 3;
                pr[3] = (pr[0] + 2 * pr[1]) / 3; pg[3] = (pg[0] + 2 * pg[1]) / 3; pb[3] = (pb[0] + 2 * pb[1]) / 3;
                for (int py = 0; py < 4; py++) {
                    int yy = by * 4 + py; if (yy >= h) continue;
                    for (int px = 0; px < 4; px++) {
                        int xx = bx * 4 + px; if (xx >= w) continue;
                        int idx = py * 4 + px;
                        int ai = (int)((abits >> (3 * idx)) & 7ul);
                        int ci = (int)((bits >> (2 * idx)) & 3u);
                        int o = (yy * w + xx) * 4;
                        bgra[o]     = (byte)pb[ci];
                        bgra[o + 1] = (byte)pg[ci];
                        bgra[o + 2] = (byte)pr[ci];
                        bgra[o + 3] = (byte)pa[ai];
                    }
                }
            }
        }
        return bgra;
    }

    static byte[] EncodeDxt1Block(byte[] bgra, int w, int h, int bx, int by) {
        int[] rs = new int[16], gs = new int[16], bs = new int[16];
        int minR = 255, minG = 255, minB = 255, maxR = 0, maxG = 0, maxB = 0;
        for (int py = 0; py < 4; py++) {
            int yy = Math.Min(h - 1, by * 4 + py);
            for (int px = 0; px < 4; px++) {
                int xx = Math.Min(w - 1, bx * 4 + px);
                int o = (yy * w + xx) * 4;
                int b = bgra[o], g = bgra[o + 1], r = bgra[o + 2];
                int idx = py * 4 + px;
                rs[idx] = r; gs[idx] = g; bs[idx] = b;
                if (r < minR) minR = r; if (r > maxR) maxR = r;
                if (g < minG) minG = g; if (g > maxG) maxG = g;
                if (b < minB) minB = b; if (b > maxB) maxB = b;
            }
        }
        int insR = (maxR - minR) >> 4, insG = (maxG - minG) >> 4, insB = (maxB - minB) >> 4;
        ushort c0 = Rgb8To565(maxR - insR, maxG - insG, maxB - insB);
        ushort c1 = Rgb8To565(minR + insR, minG + insG, minB + insB);
        if (c0 < c1) { ushort t = c0; c0 = c1; c1 = t; }
        if (c0 == c1) { if (c0 < 0xFFFF) c0++; else if (c1 > 0) c1--; }
        int[] pr = new int[4], pg = new int[4], pb = new int[4];
        Rgb565To8(c0, out pr[0], out pg[0], out pb[0]);
        Rgb565To8(c1, out pr[1], out pg[1], out pb[1]);
        pr[2] = (2 * pr[0] + pr[1]) / 3; pg[2] = (2 * pg[0] + pg[1]) / 3; pb[2] = (2 * pb[0] + pb[1]) / 3;
        pr[3] = (pr[0] + 2 * pr[1]) / 3; pg[3] = (pg[0] + 2 * pg[1]) / 3; pb[3] = (pb[0] + 2 * pb[1]) / 3;

        uint bits = 0;
        for (int i = 0; i < 16; i++) {
            int best = 0, bestD = int.MaxValue;
            for (int k = 0; k < 4; k++) {
                int dr = rs[i] - pr[k], dg = gs[i] - pg[k], db = bs[i] - pb[k];
                int d = dr * dr * 2 + dg * dg * 4 + db * db;
                if (d < bestD) { bestD = d; best = k; }
            }
            bits |= ((uint)best << (i * 2));
        }
        return new byte[] {
            (byte)(c0 & 0xFF), (byte)(c0 >> 8),
            (byte)(c1 & 0xFF), (byte)(c1 >> 8),
            (byte)(bits & 0xFF), (byte)((bits >> 8) & 0xFF),
            (byte)((bits >> 16) & 0xFF), (byte)((bits >> 24) & 0xFF),
        };
    }

    static byte[] EncodeDxt5Block(byte[] bgra, int w, int h, int bx, int by) {
        int[] aa = new int[16];
        int minA = 255, maxA = 0;
        for (int py = 0; py < 4; py++) {
            int yy = Math.Min(h - 1, by * 4 + py);
            for (int px = 0; px < 4; px++) {
                int xx = Math.Min(w - 1, bx * 4 + px);
                int a = bgra[(yy * w + xx) * 4 + 3];
                aa[py * 4 + px] = a;
                if (a < minA) minA = a;
                if (a > maxA) maxA = a;
            }
        }
        int a0 = maxA, a1 = minA;
        if (a0 == a1) { if (a0 < 255) a0++; else if (a1 > 0) a1--; }
        int[] pal = new int[8];
        pal[0] = a0; pal[1] = a1;
        for (int k = 1; k <= 6; k++) pal[k + 1] = ((7 - k) * a0 + k * a1) / 7;
        ulong abits = 0;
        for (int i = 0; i < 16; i++) {
            int best = 0, bestD = 9999;
            for (int k = 0; k < 8; k++) {
                int d = Math.Abs(aa[i] - pal[k]);
                if (d < bestD) { bestD = d; best = k; }
            }
            abits |= ((ulong)best << (3 * i));
        }
        byte[] colorBlk = EncodeDxt1Block(bgra, w, h, bx, by);
        byte[] blk = new byte[16];
        blk[0] = (byte)a0; blk[1] = (byte)a1;
        for (int k = 0; k < 6; k++) blk[2 + k] = (byte)((abits >> (8 * k)) & 0xFFul);
        Buffer.BlockCopy(colorBlk, 0, blk, 8, 8);
        return blk;
    }

    static byte[] WriteDxt1DdsWithMips(Bitmap mip0) {
        int w0 = mip0.Width, h0 = mip0.Height;
        int mipCount = 0;
        { int tw = w0, th = h0; while (true) { mipCount++; if (tw == 1 && th == 1) break; tw = Math.Max(1, tw / 2); th = Math.Max(1, th / 2); } }
        using (MemoryStream ms = new MemoryStream())
        using (BinaryWriter bw = new BinaryWriter(ms)) {
            bw.Write(new byte[] { (byte)'D', (byte)'D', (byte)'S', (byte)' ' });
            bw.Write(124); bw.Write(0x000A1007); bw.Write(h0); bw.Write(w0);
            bw.Write(Math.Max(1, (w0 + 3) / 4) * Math.Max(1, (h0 + 3) / 4) * 8);
            bw.Write(0); bw.Write(mipCount);
            for (int i = 0; i < 11; i++) bw.Write(0);
            bw.Write(32); bw.Write(4); bw.Write(new byte[] { (byte)'D', (byte)'X', (byte)'T', (byte)'1' });
            for (int i = 0; i < 5; i++) bw.Write(0);
            bw.Write(0x401008);
            for (int i = 0; i < 4; i++) bw.Write(0);
            Bitmap cur = (Bitmap)mip0.Clone();
            int cw = w0, ch = h0;
            for (int m = 0; m < mipCount; m++) {
                BitmapData bd = cur.LockBits(new Rectangle(0, 0, cw, ch), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
                byte[] bgra = new byte[cw * ch * 4];
                Marshal.Copy(bd.Scan0, bgra, 0, bgra.Length);
                cur.UnlockBits(bd);
                int bxc = Math.Max(1, (cw + 3) / 4), byc = Math.Max(1, (ch + 3) / 4);
                for (int by = 0; by < byc; by++)
                    for (int bx = 0; bx < bxc; bx++)
                        bw.Write(EncodeDxt1Block(bgra, cw, ch, bx, by));
                if (cw == 1 && ch == 1) break;
                int nw = Math.Max(1, cw / 2), nh = Math.Max(1, ch / 2);
                Bitmap nxt = new Bitmap(nw, nh, PixelFormat.Format32bppArgb);
                using (Graphics g = Graphics.FromImage(nxt)) {
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.DrawImage(cur, 0, 0, nw, nh);
                }
                cur.Dispose(); cur = nxt; cw = nw; ch = nh;
            }
            cur.Dispose();
            return ms.ToArray();
        }
    }

    static byte[] WriteDxt5DdsWithMips(byte[] bgra0, int w0, int h0) {
        int mipCount = 0;
        { int tw = w0, th = h0; while (true) { mipCount++; if (tw == 1 && th == 1) break; tw = Math.Max(1, tw / 2); th = Math.Max(1, th / 2); } }
        using (MemoryStream ms = new MemoryStream())
        using (BinaryWriter bw = new BinaryWriter(ms)) {
            bw.Write(new byte[] { (byte)'D', (byte)'D', (byte)'S', (byte)' ' });
            bw.Write(124); bw.Write(0x000A1007); bw.Write(h0); bw.Write(w0);
            bw.Write(Math.Max(1, (w0 + 3) / 4) * Math.Max(1, (h0 + 3) / 4) * 16);
            bw.Write(0); bw.Write(mipCount);
            for (int i = 0; i < 11; i++) bw.Write(0);
            bw.Write(32); bw.Write(4); bw.Write(new byte[] { (byte)'D', (byte)'X', (byte)'T', (byte)'5' });
            for (int i = 0; i < 5; i++) bw.Write(0);
            bw.Write(0x401008);
            for (int i = 0; i < 4; i++) bw.Write(0);
            byte[] cur = bgra0;
            int cw = w0, ch = h0;
            for (int m = 0; m < mipCount; m++) {
                int bxc = Math.Max(1, (cw + 3) / 4), byc = Math.Max(1, (ch + 3) / 4);
                for (int by = 0; by < byc; by++)
                    for (int bx = 0; bx < bxc; bx++)
                        bw.Write(EncodeDxt5Block(cur, cw, ch, bx, by));
                if (cw == 1 && ch == 1) break;
                int nw = Math.Max(1, cw / 2), nh = Math.Max(1, ch / 2);
                byte[] nxt = new byte[nw * nh * 4];
                for (int y = 0; y < nh; y++) {
                    int sy0 = Math.Min(ch - 1, y * 2), sy1 = Math.Min(ch - 1, y * 2 + 1);
                    for (int x = 0; x < nw; x++) {
                        int sx0 = Math.Min(cw - 1, x * 2), sx1 = Math.Min(cw - 1, x * 2 + 1);
                        int o00 = (sy0 * cw + sx0) * 4, o10 = (sy0 * cw + sx1) * 4;
                        int o01 = (sy1 * cw + sx0) * 4, o11 = (sy1 * cw + sx1) * 4;
                        int od = (y * nw + x) * 4;
                        for (int c = 0; c < 4; c++)
                            nxt[od + c] = (byte)((cur[o00 + c] + cur[o10 + c] + cur[o01 + c] + cur[o11 + c] + 2) >> 2);
                    }
                }
                cur = nxt; cw = nw; ch = nh;
            }
            return ms.ToArray();
        }
    }

    // Helper: returns [0..1] beard-removal mask for BOTH Face A (gupta_statue_small) and Face B (gupta_statue_large + medium)
    // Also distinguishes clean-shaven skin (jaw/chin/moustache) vs lower jeweled chest necklace (Hara)!
    static void EvalBeardMasks(double u, double v, double blueness, out double skinShaveMask, out double haraCollarMask) {
        skinShaveMask = 0.0;
        haraCollarMask = 0.0;

        // --- FACE A (gupta_statue_small, tilted diagonally at u=0.355..0.440, v=0.00..0.138) ---
        // Eyes are at (0.400, 0.092) and (0.424, 0.056). Eyebrows/forehead are toward bottom-right; chin/beard toward top-left!
        if (u >= 0.350 && u <= 0.430 && v >= 0.00 && v <= 0.140) {
            // Project onto Face A local frame: origin = mid-eyes (0.412, 0.074)
            // Eye axis (rightward across face): ex = (0.555, -0.832) [from left eye to right eye]
            // Downward axis (from forehead toward chin/beard): dy = (-0.832, -0.555)
            double du = u - 0.412, dv = v - 0.074;
            double lx = du * 0.555 + dv * (-0.832); // across eyes [-0.05..+0.05]
            double ly = du * (-0.832) + dv * (-0.555); // + = down toward nose/mouth/chin/beard!
            // Keep ONLY the tiny eyeballs clean; shave ALL moustache & beard below eyes!
            double dEyeL = Math.Sqrt((u - 0.402) * (u - 0.402) + (v - 0.092) * (v - 0.092));
            double dEyeR = Math.Sqrt((u - 0.424) * (u - 0.424) + (v - 0.056) * (v - 0.056));
            double eyeKeep = Smoothstep(0.0055, 0.0095, Math.Min(dEyeL, dEyeR));
            if (ly > -0.002 && Math.Abs(lx) < 0.054) {
                double inX = 1.0 - Smoothstep(0.036, 0.052, Math.Abs(lx));
                double startY = Smoothstep(-0.002, 0.005, ly);
                double endJaw = 1.0 - Smoothstep(0.044, 0.054, ly);
                double jawM = inX * startY * endJaw * eyeKeep;
                if (blueness > -0.08 || ly > 0.008) {
                    skinShaveMask = Math.Max(skinShaveMask, jawM);
                }
                if (ly > 0.044 && blueness > 0.005) {
                    double hM = inX * Smoothstep(0.044, 0.052, ly) * (1.0 - Smoothstep(0.070, 0.080, ly));
                    haraCollarMask = Math.Max(haraCollarMask, hM);
                }
            }
        }

        // --- FACE B (gupta_statue_large Colossal Vishnu & gupta_statue_medium Garuda) ---
        // Upright, centered at u = 0.590! Eyes at v=0.135 (u=0.578 & 0.602).
        // Moustache: u=0.568..0.612, v=0.150..0.172
        // Jaw/Chin Beard: u=0.554..0.626, v=0.152..0.224
        if (u >= 0.548 && u <= 0.632 && v >= 0.146 && v <= 0.228) {
            double dx = (u - 0.590) / 0.036; // [-1..+1]
            double vJaw = 0.194 - 0.028 * dx * dx; // natural clean-shaven curved Indian jawline!
            double inFaceX = 1.0 - Smoothstep(0.78, 1.02, Math.Abs(dx));
            double belowNose = Smoothstep(0.148, 0.156, v);
            if (v <= vJaw + 0.008) {
                double aboveJaw = 1.0 - Smoothstep(vJaw - 0.006, vJaw + 0.006, v);
                // Smoothly erase BOTH moustache & jaw beard into clean-shaven granite-clay chin!
                if (blueness > -0.025 || v > 0.153) {
                    skinShaveMask = Math.Max(skinShaveMask, inFaceX * belowNose * aboveJaw);
                }
            }
            if (v >= vJaw - 0.006 && blueness > 0.00) {
                double belowJaw = Smoothstep(vJaw - 0.006, vJaw + 0.006, v);
                double aboveEnd = 1.0 - Smoothstep(0.214, 0.226, v);
                haraCollarMask = Math.Max(haraCollarMask, inFaceX * belowJaw * aboveEnd);
            }
        }
        // Lower Chest Beard Bib #1 (u=0.542..0.594, v=0.215..0.296) -> carved Vaishnava Hara necklace / chest medallion!
        if (u >= 0.540 && u <= 0.594 && v >= 0.214 && v <= 0.296 && blueness > 0.005) {
            double mx = (1.0 - Smoothstep(0.020, 0.027, Math.Abs(u - 0.567)));
            double my = Smoothstep(0.214, 0.224, v) * (1.0 - Smoothstep(0.282, 0.296, v));
            haraCollarMask = Math.Max(haraCollarMask, mx * my);
        }
        // Side Chest Beard Bib #2 (u=0.672..0.720, v=0.088..0.205) -> carved Vaishnava Hara shoulder collar!
        if (u >= 0.670 && u <= 0.722 && v >= 0.086 && v <= 0.206 && blueness > 0.005) {
            double mx = (1.0 - Smoothstep(0.020, 0.026, Math.Abs(u - 0.696)));
            double my = Smoothstep(0.086, 0.098, v) * (1.0 - Smoothstep(0.194, 0.206, v));
            haraCollarMask = Math.Max(haraCollarMask, mx * my);
        }
    }

    static Bitmap PaintVishnuAndGarudaTexture(Bitmap orig) {
        int W = orig.Width, H = orig.Height;
        Bitmap dst = new Bitmap(W, H, PixelFormat.Format32bppArgb);
        BitmapData bdSrc = orig.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        BitmapData bdDst = dst.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        byte[] src = new byte[W * H * 4];
        byte[] outb = new byte[W * H * 4];
        Marshal.Copy(bdSrc.Scan0, src, 0, src.Length);
        orig.UnlockBits(bdSrc);

        for (int y = 0; y < H; y++) {
            double v = y / (double)H;
            for (int x = 0; x < W; x++) {
                double u = x / (double)W;
                int o = (y * W + x) * 4;
                int b = src[o], g = src[o + 1], r = src[o + 2];

                double lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0;
                double blueness = (b - r) / 255.0;
                double redness  = (r - b) / 255.0;
                double yellowness = (0.5 * (r + g) - b) / 255.0;

                double nFine = ValueNoise(x * 0.18, y * 0.18) - 0.5;
                double nMed  = ValueNoise(x * 0.035, y * 0.035) - 0.5;
                double speck = (Hash2D(x, y) - 0.5) * 0.050;
                double stoneTex = nFine * 0.070 + nMed * 0.080 + speck;
                double sculpted = ClampD(Math.Pow(Math.Max(0.05, lum), 0.92) + stoneTex, 0.08, 0.95);

                double nr, ng, nb;

                if (u < 0.24 && v < 0.50) {
                    if (u > 0.105 && u < 0.130 && redness > 0.08) {
                        nr = 152 + sculpted * 56; ng = 84 + sculpted * 38; nb = 58 + sculpted * 28;
                    } else {
                        nr = 72 + sculpted * 114; ng = 54 + sculpted * 82; nb = 46 + sculpted * 64;
                    }
                }
                else if (u < 0.50) {
                    bool isBlueGarment = (blueness > 0.03);
                    bool isOrangeCap   = (u > 0.36 && v < 0.32 && redness > 0.24 && g > 95 && b < 95);
                    bool isGoldBead    = (!isOrangeCap && yellowness > 0.12 && lum > 0.48 && blueness < -0.02);
                    bool isFaceSkin    = (u > 0.35 && u < 0.45 && v < 0.15 && redness > 0.03 && !isOrangeCap);

                    if (isOrangeCap) {
                        nr = 82 + sculpted * 92; ng = 68 + sculpted * 78; nb = 56 + sculpted * 64;
                    } else if (isGoldBead) {
                        nr = 140 + sculpted * 70; ng = 108 + sculpted * 56; nb = 70 + sculpted * 36;
                    } else if (isFaceSkin) {
                        nr = 98 + sculpted * 102; ng = 80 + sculpted * 82; nb = 60 + sculpted * 60;
                    } else if (isBlueGarment) {
                        double gs = Math.Min(0.88, sculpted * 1.12 + 0.06);
                        nr = 64 + gs * 94; ng = 58 + gs * 84; nb = 53 + gs * 76;
                    } else if (redness > 0.05) {
                        nr = 88 + sculpted * 102; ng = 68 + sculpted * 80; nb = 56 + sculpted * 66;
                    } else {
                        nr = 76 + sculpted * 100; ng = 66 + sculpted * 88; nb = 58 + sculpted * 76;
                    }
                }
                else {
                    bool isBlueFeatherOrMane = (blueness > 0.025);
                    bool isRedBlanket        = (redness > 0.16 && r > 110 && g < 95 && b < 85);
                    bool isGoldOrnament      = (yellowness > 0.14 && lum > 0.40 && redness > 0.12);
                    bool isFaceBSkin         = (u > 0.555 && u < 0.625 && v > 0.105 && v < 0.165 && !isBlueFeatherOrMane);

                    if (isFaceBSkin) {
                        nr = 98 + sculpted * 102; ng = 80 + sculpted * 82; nb = 60 + sculpted * 60;
                    } else if (isBlueFeatherOrMane) {
                        double gs = Math.Min(0.88, sculpted * 1.14 + 0.05);
                        nr = 60 + gs * 98; ng = 54 + gs * 86; nb = 49 + gs * 76;
                    } else if (isRedBlanket) {
                        nr = 104 + sculpted * 94; ng = 56 + sculpted * 52; nb = 44 + sculpted * 40;
                    } else if (isGoldOrnament) {
                        nr = 134 + sculpted * 68; ng = 102 + sculpted * 54; nb = 66 + sculpted * 34;
                    } else {
                        nr = 78 + sculpted * 106; ng = 69 + sculpted * 94; nb = 61 + sculpted * 82;
                    }
                }

                // === CLEAN-SHAVEN VISHNU & GARUDA FACE + VAISHNAVA HARA COLLAR OVERRIDE ===
                double shaveM, haraM;
                EvalBeardMasks(u, v, blueness, out shaveM, out haraM);

                if (shaveM > 0.001) {
                    // Exact match to warm carved golden-sandstone/clay forehead & nose (ZERO cool-grey seam!)
                    double cleanTone = 0.66 + stoneTex * 0.65;
                    if (u > 0.50) {
                        double dx = (u - 0.590) / 0.036;
                        double dy = (v - 0.170) / 0.025;
                        cleanTone -= 0.07 * (dx * dx) + 0.04 * Math.Max(0.0, dy);
                    }
                    double t = ClampD(cleanTone, 0.45, 0.84);
                    double cr = 98 + t * 102;
                    double cg = 80 + t * 82;
                    double cb = 60 + t * 60;
                    nr = nr * (1.0 - shaveM) + cr * shaveM;
                    ng = ng * (1.0 - shaveM) + cg * shaveM;
                    nb = nb * (1.0 - shaveM) + cb * shaveM;
                }

                if (haraM > 0.001) {
                    // Convert lower chest beard bib into smooth carved granite-clay neck & golden Vaishnava Hara lotus necklaces!
                    double bandWave = 0.5 + 0.5 * Math.Sin((v * 210.0) + Math.Abs(u - 0.590) * 18.0);
                    double beadGold = Smoothstep(0.55, 0.88, bandWave);
                    double neckTone = 0.56 + stoneTex * 0.75;
                    // Base warm carved sandstone/clay neck + raised antique gold-ochre beaded necklace tiers
                    double hr = (86 + neckTone * 92) * (1.0 - beadGold * 0.65) + (168 + stoneTex * 45) * (beadGold * 0.65);
                    double hg = (72 + neckTone * 78) * (1.0 - beadGold * 0.65) + (128 + stoneTex * 35) * (beadGold * 0.65);
                    double hb = (60 + neckTone * 64) * (1.0 - beadGold * 0.65) + (78  + stoneTex * 25) * (beadGold * 0.65);
                    nr = nr * (1.0 - haraM) + hr * haraM;
                    ng = ng * (1.0 - haraM) + hg * haraM;
                    nb = nb * (1.0 - haraM) + hb * haraM;
                }

                outb[o]     = (byte)Clamp(nb, 0, 255);
                outb[o + 1] = (byte)Clamp(ng, 0, 255);
                outb[o + 2] = (byte)Clamp(nr, 0, 255);
                outb[o + 3] = 255;
            }
        }

        Marshal.Copy(outb, 0, bdDst.Scan0, outb.Length);
        dst.UnlockBits(bdDst);

        using (Graphics g = Graphics.FromImage(dst)) {
            g.SmoothingMode = SmoothingMode.AntiAlias;

            // 1. Face A (gupta_statue_small) subtle carved sandstone lips & forehead Urdhva Pundra Tilaka!
            using (Pen pLip = new Pen(Color.FromArgb(95, 118, 88, 60), 1.8f)) {
                g.DrawLine(pLip, W * 0.388f, H * 0.064f, W * 0.395f, H * 0.054f);
            }
            // Forehead center between Face A brows: (u=0.418, v=0.086)
            float ax = W * 0.419f, ay = H * 0.086f;
            using (Pen pW = new Pen(Color.FromArgb(200, 232, 220, 192), 2.6f))
            using (Pen pS = new Pen(Color.FromArgb(215, 198, 72, 36), 2.0f)) {
                // Oriented perpendicular to eye line: forehead->crown vector (+0.83, +0.55), side vector (+0.55, -0.83)
                g.DrawLine(pW, ax - 3, ay - 6, ax + 5, ay - 1);
                g.DrawLine(pW, ax - 7, ay + 1, ax + 1, ay + 6);
                g.DrawLine(pS, ax - 5, ay - 3, ax + 3, ay + 3);
            }

            // 2. Face B (gupta_statue_large Colossal Vishnu & gupta_statue_medium Garuda) serene carved mouth & Tilaka!
            // Subtle warm sandstone carved Gupta lips at (u=0.590, v=0.162)
            using (Pen pLip = new Pen(Color.FromArgb(115, 114, 84, 58), 2.2f))
            using (Pen pHi  = new Pen(Color.FromArgb(80,  196, 166, 128), 1.6f)) {
                g.DrawArc(pLip, W * 0.582f, H * 0.156f, W * 0.016f, H * 0.007f, 18, 144);
                g.DrawArc(pHi,  W * 0.584f, H * 0.161f, W * 0.012f, H * 0.005f, 20, 140);
            }
            // Centered Vaishnava Urdhva Pundra Tilaka on Face B true forehead (u=0.590, v=0.118)
            float bx = W * 0.590f, by = H * 0.118f;
            using (Pen pW = new Pen(Color.FromArgb(210, 236, 224, 196), 2.8f))
            using (Pen pS = new Pen(Color.FromArgb(220, 202, 74, 38), 2.2f)) {
                g.DrawLine(pW, bx - 6, by - 9, bx - 5, by + 4);
                g.DrawLine(pW, bx + 6, by - 9, bx + 5, by + 4);
                g.DrawLine(pW, bx - 5, by + 4, bx + 5, by + 4);
                g.DrawLine(pS, bx,     by - 8, bx,     by + 3);
            }

            // 3. Carved Kaustubha Jewel Medallion & Yajnopavita sacred garland across Vishnu's chest
            using (Pen pGarland = new Pen(Color.FromArgb(145, 204, 158, 92), 14f))
            using (Pen pTrim    = new Pen(Color.FromArgb(135, 128, 78, 44), 4f)) {
                g.DrawBezier(pGarland, W * 0.35f, H * 0.18f, W * 0.32f, H * 0.36f, W * 0.28f, H * 0.46f, W * 0.44f, H * 0.54f);
                g.DrawBezier(pTrim,    W * 0.35f, H * 0.18f, W * 0.32f, H * 0.36f, W * 0.28f, H * 0.46f, W * 0.44f, H * 0.54f);
            }
            float kx = W * 0.335f, ky = H * 0.275f;
            using (SolidBrush brGold = new SolidBrush(Color.FromArgb(170, 212, 162, 86)))
            using (SolidBrush brGem  = new SolidBrush(Color.FromArgb(185, 188, 72, 42))) {
                g.FillEllipse(brGold, kx - 22, ky - 22, 44, 44);
                g.FillEllipse(brGem,  kx - 11, ky - 11, 22, 22);
            }
        }
        return dst;
    }

    static byte[] FlattenBeardNormals(byte[] normDds, Bitmap origDiff, out int w, out int h) {
        byte[] bgra = DecodeDxt5Mip0Bgra(normDds, out w, out h);
        BitmapData bd = origDiff.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] dsrc = new byte[w * h * 4];
        Marshal.Copy(bd.Scan0, dsrc, 0, dsrc.Length);
        origDiff.UnlockBits(bd);

        for (int y = 0; y < h; y++) {
            double v = y / (double)h;
            for (int x = 0; x < w; x++) {
                double u = x / (double)w;
                int o = (y * w + x) * 4;
                double blueness = (dsrc[o] - dsrc[o + 2]) / 255.0;
                double shaveM, haraM;
                EvalBeardMasks(u, v, blueness, out shaveM, out haraM);
                double flatM = Math.Min(1.0, shaveM + haraM);
                if (flatM > 0.001) {
                    // DXT5nm in Attila stores X in Alpha (o+3) and Y in Green (o+1)!
                    // Flatten curly Assyrian beard bumps -> smooth neutral stone normal (128, 128)!
                    double gCur = bgra[o + 1], aCur = bgra[o + 3];
                    double targetG = 128.0, targetA = 128.0;
                    // Gentle horizontal ridge for carved Hara necklace rings so chest still looks sculpted
                    if (haraM > 0.3) {
                        targetG = 128.0 + 18.0 * Math.Cos((v * 210.0) + Math.Abs(u - 0.590) * 18.0);
                    }
                    bgra[o + 1] = (byte)Clamp(gCur * (1.0 - flatM) + targetG * flatM, 0, 255);
                    bgra[o + 3] = (byte)Clamp(aCur * (1.0 - flatM) + targetA * flatM, 0, 255);
                }
            }
        }
        return bgra;
    }

    static Bitmap RenderMeshPreview(string vPath, string iPath, Bitmap tex, int pw, int ph, float yawDeg, bool bustZoom) {
        byte[] vb = File.ReadAllBytes(vPath);
        byte[] ib = File.ReadAllBytes(iPath);
        int vcnt = vb.Length / 32, icnt = ib.Length / 4;
        float[] vx = new float[vcnt], vy = new float[vcnt], vz = new float[vcnt];
        float[] vu = new float[vcnt], vv = new float[vcnt];
        float[] nx = new float[vcnt], ny = new float[vcnt], nz = new float[vcnt];
        float minX = 1e9f, maxX = -1e9f, minY = 1e9f, maxY = -1e9f, minZ = 1e9f, maxZ = -1e9f;
        for (int i = 0; i < vcnt; i++) {
            int o = i * 32;
            vx[i] = BitConverter.ToSingle(vb, o); vy[i] = BitConverter.ToSingle(vb, o + 4); vz[i] = BitConverter.ToSingle(vb, o + 8);
            vu[i] = BitConverter.ToSingle(vb, o + 12); vv[i] = BitConverter.ToSingle(vb, o + 16);
            nx[i] = BitConverter.ToSingle(vb, o + 20); ny[i] = BitConverter.ToSingle(vb, o + 24); nz[i] = BitConverter.ToSingle(vb, o + 28);
            if (vx[i] < minX) minX = vx[i]; if (vx[i] > maxX) maxX = vx[i];
            if (vy[i] < minY) minY = vy[i]; if (vy[i] > maxY) maxY = vy[i];
            if (vz[i] < minZ) minZ = vz[i]; if (vz[i] > maxZ) maxZ = vz[i];
        }
        float cx = 0.5f * (minX + maxX), cy = 0.5f * (minY + maxY), cz = 0.5f * (minZ + maxZ);
        float span = Math.Max(maxX - minX, Math.Max(maxY - minY, maxZ - minZ));
        if (bustZoom) {
            // Zoom right onto upper bust & face!
            cy = minY + (maxY - minY) * 0.855f;
            span = (maxY - minY) * 0.24f;
        }
        float sc = Math.Min(pw, ph) * 0.84f / Math.Max(0.1f, span);
        float rad = yawDeg * (float)(Math.PI / 180.0);
        float ca = (float)Math.Cos(rad), sa = (float)Math.Sin(rad);
        float pit = bustZoom ? 0.08f : 0.20f, cp = (float)Math.Cos(pit), sp = (float)Math.Sin(pit);

        BitmapData tbd = tex.LockBits(new Rectangle(0, 0, tex.Width, tex.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        byte[] tbuf = new byte[tex.Width * tex.Height * 4];
        Marshal.Copy(tbd.Scan0, tbuf, 0, tbuf.Length);
        tex.UnlockBits(tbd);
        int tw = tex.Width, th = tex.Height;

        byte[] pbuf = new byte[pw * ph * 4];
        float[] zbuf = new float[pw * ph];
        for (int i = 0; i < pw * ph; i++) {
            zbuf[i] = -1e9f;
            pbuf[i * 4] = 36; pbuf[i * 4 + 1] = 30; pbuf[i * 4 + 2] = 26; pbuf[i * 4 + 3] = 255;
        }

        float[] sx = new float[vcnt], sy = new float[vcnt], sz = new float[vcnt], lit = new float[vcnt];
        for (int i = 0; i < vcnt; i++) {
            float rx = (vx[i] - cx) * ca - (vz[i] - cz) * sa;
            float rz0 = (vx[i] - cx) * sa + (vz[i] - cz) * ca;
            float ry = (vy[i] - cy) * cp - rz0 * sp;
            float rz = (vy[i] - cy) * sp + rz0 * cp;
            sx[i] = pw * 0.5f + rx * sc;
            sy[i] = ph * 0.52f - ry * sc;
            sz[i] = rz;
            float rnx = nx[i] * ca - nz[i] * sa;
            float rnz = nx[i] * sa + nz[i] * ca;
            float ndl = Math.Max(0f, rnx * 0.45f + ny[i] * 0.55f + rnz * 0.70f);
            lit[i] = 0.48f + 0.62f * ndl;
        }

        for (int t = 0; t + 2 < icnt; t += 3) {
            int i0 = BitConverter.ToInt32(ib, t * 4);
            int i1 = BitConverter.ToInt32(ib, (t + 1) * 4);
            int i2 = BitConverter.ToInt32(ib, (t + 2) * 4);
            if (i0 >= vcnt || i1 >= vcnt || i2 >= vcnt) continue;
            float x0 = sx[i0], y0 = sy[i0], x1 = sx[i1], y1 = sy[i1], x2 = sx[i2], y2 = sy[i2];
            int bx0 = Math.Max(0, (int)Math.Floor(Math.Min(x0, Math.Min(x1, x2))));
            int bx1 = Math.Min(pw - 1, (int)Math.Ceiling(Math.Max(x0, Math.Max(x1, x2))));
            int by0 = Math.Max(0, (int)Math.Floor(Math.Min(y0, Math.Min(y1, y2))));
            int by1 = Math.Min(ph - 1, (int)Math.Ceiling(Math.Max(y0, Math.Max(y1, y2))));
            float area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0);
            if (Math.Abs(area) < 1e-4f) continue;
            float invA = 1.0f / area;
            for (int py = by0; py <= by1; py++) {
                for (int px = bx0; px <= bx1; px++) {
                    float w0 = ((x1 - px) * (y2 - py) - (y1 - py) * (x2 - px)) * invA;
                    float w1 = ((x2 - px) * (y0 - py) - (y2 - py) * (x0 - px)) * invA;
                    float w2 = 1.0f - w0 - w1;
                    if (w0 < -0.001f || w1 < -0.001f || w2 < -0.001f) continue;
                    float z = w0 * sz[i0] + w1 * sz[i1] + w2 * sz[i2];
                    int pi = py * pw + px;
                    if (z > zbuf[pi]) {
                        zbuf[pi] = z;
                        float u = w0 * vu[i0] + w1 * vu[i1] + w2 * vu[i2];
                        float v = w0 * vv[i0] + w1 * vv[i1] + w2 * vv[i2];
                        u = u - (float)Math.Floor(u); v = v - (float)Math.Floor(v);
                        int tx = Math.Min(tw - 1, Math.Max(0, (int)(u * tw)));
                        int ty = Math.Min(th - 1, Math.Max(0, (int)(v * th)));
                        int to = (ty * tw + tx) * 4;
                        float L = w0 * lit[i0] + w1 * lit[i1] + w2 * lit[i2];
                        pbuf[pi * 4]     = (byte)Clamp(tbuf[to]     * L, 0, 255);
                        pbuf[pi * 4 + 1] = (byte)Clamp(tbuf[to + 1] * L, 0, 255);
                        pbuf[pi * 4 + 2] = (byte)Clamp(tbuf[to + 2] * L, 0, 255);
                        pbuf[pi * 4 + 3] = 255;
                    }
                }
            }
        }
        Bitmap res = new Bitmap(pw, ph, PixelFormat.Format32bppArgb);
        BitmapData rbd = res.LockBits(new Rectangle(0, 0, pw, ph), ImageLockMode.WriteOnly, res.PixelFormat);
        Marshal.Copy(pbuf, 0, rbd.Scan0, pbuf.Length);
        res.UnlockBits(rbd);
        return res;
    }

    public static void BuildAll(
        string srcDiffPath, string srcNormPath,
        string dstDiffPath, string dstNormPath,
        string texPngPath, string qaPngPath,
        string vL, string iL, string vM, string iM, string vS, string iS) {
        byte[] srcDiffDds = File.ReadAllBytes(srcDiffPath);
        byte[] srcNormDds = File.ReadAllBytes(srcNormPath);
        Bitmap orig = DecodeDxt1Mip0(srcDiffDds);
        Bitmap vishnu = PaintVishnuAndGarudaTexture(orig);
        vishnu.Save(texPngPath, ImageFormat.Png);

        Directory.CreateDirectory(Path.GetDirectoryName(dstDiffPath));
        File.WriteAllBytes(dstDiffPath, WriteDxt1DdsWithMips(vishnu));

        int nw, nh;
        byte[] cleanNormBgra = FlattenBeardNormals(srcNormDds, orig, out nw, out nh);
        File.WriteAllBytes(dstNormPath, WriteDxt5DdsWithMips(cleanNormBgra, nw, nh));

        // Build visual QA sheet with UV face close-up + Full 3D + Close-Up Bust 3D renders!
        Bitmap qa = new Bitmap(1520, 1240, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(qa)) {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.Clear(Color.FromArgb(255, 22, 24, 30));
            Font f = new Font("Segoe UI", 11, FontStyle.Bold);
            g.DrawString("BEFORE: Vanilla Sassanid Faces (Beard & Moustache)", f, Brushes.SkyBlue, 16, 10);
            g.DrawImage(orig, new Rectangle(16, 34, 720, 310), new Rectangle(680, 0, 790, 340), GraphicsUnit.Pixel);
            g.DrawString("AFTER: Clean-Shaven Carved Granite/Clay Vishnu & Garuda + Hara Collar", f, Brushes.Gold, 768, 10);
            g.DrawImage(vishnu, new Rectangle(768, 34, 720, 310), new Rectangle(680, 0, 790, 340), GraphicsUnit.Pixel);

            string[] labels = { "gupta_statue_large (Colossal Vishnu)", "gupta_statue_medium (Winged Garuda)", "gupta_statue_small (Standing Vishnu)" };
            string[,] meshes = { { vL, iL }, { vM, iM }, { vS, iS } };
            float[] yawsFull = { 172f, 150f, 175f };
            float[] yawsBust = { 180f, 170f, 180f };
            for (int k = 0; k < 3; k++) {
                int ox = 16 + k * 500;
                g.DrawString(labels[k] + " - CLOSE-UP FACE/BUST", f, Brushes.LimeGreen, ox, 360);
                using (Bitmap rBust = RenderMeshPreview(meshes[k, 0], meshes[k, 1], vishnu, 480, 410, yawsBust[k], true)) {
                    g.DrawImage(rBust, ox, 386, 480, 410);
                }
                g.DrawString(labels[k] + " - FULL STATUE", f, Brushes.Orange, ox, 804);
                using (Bitmap rFull = RenderMeshPreview(meshes[k, 0], meshes[k, 1], vishnu, 480, 400, yawsFull[k], false)) {
                    g.DrawImage(rFull, ox, 828, 480, 400);
                }
            }
        }
        qa.Save(qaPngPath, ImageFormat.Png);
        qa.Dispose(); orig.Dispose(); vishnu.Dispose();
    }
}
"""
    ps = f"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
[GuptaVishnuStatuePainter]::BuildAll(
    '{src_diff_tmp}', '{src_norm_tmp}',
    '{dst_diff_dds}', '{dst_norm_dds}',
    '{tex_png}', '{qa_png}',
    '{mesh_bins[0][1]}', '{mesh_bins[0][2]}',
    '{mesh_bins[1][1]}', '{mesh_bins[1][2]}',
    '{mesh_bins[2][1]}', '{mesh_bins[2][2]}'
)
"""
    ps_path = os.path.join(QA_DIR, "_tmp_vishnu_painter.ps1")
    open(ps_path, "w", encoding="utf-8").write(ps)
    try:
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path], check=True)
    finally:
        if os.path.exists(ps_path):
            os.remove(ps_path)

    for p in [src_diff_tmp, src_norm_tmp] + [x for _, vb, ib in mesh_bins for x in (vb, ib)]:
        if os.path.exists(p):
            os.remove(p)
    print(f"[STATUE] Built CLEAN-SHAVEN Vishnu/Garuda Diffuse -> {dst_diff_dds} ({os.path.getsize(dst_diff_dds):,} B)")
    print(f"[STATUE] Built CLEAN-SHAVEN Vishnu/Garuda Normal  -> {dst_norm_dds} ({os.path.getsize(dst_norm_dds):,} B)")
    print(f"[QA    ] Saved Clean-Shaven Vishnu/Garuda QA sheet -> {qa_png}")


if __name__ == "__main__":
    build_vishnu_statue_texture()
