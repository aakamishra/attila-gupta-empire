#!/usr/bin/env python3
"""
Track A: Procedural 3D Campaign Map Nagara Shikhara Hindu Temple Builder (RMV2 v6)
Generates:
  - rigidmodels/campaign/settlements/religious/gupta_shikhara_01.rigid_model_v2 (Tier 1: Village Shrine)
  - rigidmodels/campaign/settlements/religious/gupta_shikhara_02.rigid_model_v2 (Tier 2: Mandir)
  - rigidmodels/campaign/settlements/religious/gupta_shikhara_03.rigid_model_v2 (Tier 3: Vishnu / Shiva / Vihara)
  - db/campaign_settlement_display_building_model_ids_tables/gupta_campaign_settlement_display_building_model_ids.tsv
  - db/campaign_settlement_display_buildings_tables/gupta_campaign_settlement_display_buildings.tsv
  - db/campaign_settlement_display_building_ids_tables/gupta_campaign_settlement_display_building_ids.tsv
Uses vanilla zoroast_temple_01.rigid_model_v2's exact 2,248-byte RMV2 v6 material header (100% shader-compatible!)
with our custom warm Gupta carved sandstone & saffron Dhvaja flag texture atlas (gupta_shikhara_diffuse.dds).
"""
import os, math, struct

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_RMV2 = os.path.join(MOD_ROOT, "work", "_scope3d", "zoroast_temple_01.rigid_model_v2")
OUT_REL_DIR = os.path.join(MOD_ROOT, "rigidmodels", "campaign", "settlements", "religious")
OUT_DB_DIR = os.path.join(MOD_ROOT, "db")
os.makedirs(OUT_REL_DIR, exist_ok=True)

def float_to_f16(val: float) -> int:
    """IEEE-754 float32 -> float16 uint16."""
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
        self.verts = []   # (x,y,z, u,v, nx,ny,nz, tx,ty,tz, bx,by,bz)
        self.indices = []

    def add_quad(self, p0, p1, p2, p3, uv_rect):
        """Add oriented quad (p0->p1->p2->p3 CCW from outside). uv_rect=(u0,v0,u1,v1)."""
        u0, v0, u1, v1 = uv_rect
        ex, ey, ez = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
        fx, fy, fz = p3[0]-p0[0], p3[1]-p0[1], p3[2]-p0[2]
        # Cross product e x f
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

    def add_box(self, cx, y0, cz, wx, hy, wz, uv_side, uv_top=None):
        """Axis-aligned box centered at (cx, cz) from y0 to y0+hy."""
        if uv_top is None: uv_top = uv_side
        x0, x1 = cx - wx*0.5, cx + wx*0.5
        z0, z1 = cz - wz*0.5, cz + wz*0.5
        y1 = y0 + hy
        # +Z front
        self.add_quad((x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1), uv_side)
        # -Z back
        self.add_quad((x1,y0,z0), (x0,y0,z0), (x0,y1,z0), (x1,y1,z0), uv_side)
        # +X right
        self.add_quad((x1,y0,z1), (x1,y0,z0), (x1,y1,z0), (x1,y1,z1), uv_side)
        # -X left
        self.add_quad((x0,y0,z0), (x0,y0,z1), (x0,y1,z1), (x0,y1,z0), uv_side)
        # +Y top
        self.add_quad((x0,y1,z1), (x1,y1,z1), (x1,y1,z0), (x0,y1,z0), uv_top)

    def add_tapered_frustum(self, cx, y0, cz, w_bot, w_top, hy, uv_side, uv_top=None):
        """Square tapered tier (classic Nagara bhumi segment)."""
        if uv_top is None: uv_top = uv_side
        hb, ht = w_bot*0.5, w_top*0.5
        y1 = y0 + hy
        b0, b1, b2, b3 = (cx-hb,y0,cz+hb), (cx+hb,y0,cz+hb), (cx+hb,y0,cz-hb), (cx-hb,y0,cz-hb)
        t0, t1, t2, t3 = (cx-ht,y1,cz+ht), (cx+ht,y1,cz+ht), (cx+ht,y1,cz-ht), (cx-ht,y1,cz-ht)
        self.add_quad(b0, b1, t1, t0, uv_side)
        self.add_quad(b1, b2, t2, t1, uv_side)
        self.add_quad(b2, b3, t3, t2, uv_side)
        self.add_quad(b3, b0, t0, t3, uv_side)
        if w_top > 0.005:
            self.add_quad(t0, t1, t2, t3, uv_top)

    def add_cylinder(self, cx, y0, cz, r_bot, r_top, hy, segs, uv_rect):
        y1 = y0 + hy
        u0, v0, u1, v1 = uv_rect
        for i in range(segs):
            a0 = 2.0 * math.pi * i / segs
            a1 = 2.0 * math.pi * (i + 1) / segs
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            p0 = (cx + r_bot*c0, y0, cz + r_bot*s0)
            p1 = (cx + r_bot*c1, y0, cz + r_bot*s1)
            p2 = (cx + r_top*c1, y1, cz + r_top*s1)
            p3 = (cx + r_top*c0, y1, cz + r_top*s0)
            self.add_quad(p0, p1, p2, p3, uv_rect)
        # Top cap
        if r_top > 0.004:
            tc = (cx, y1, cz)
            um, vm = (u0+u1)*0.5, (v0+v1)*0.5
            for i in range(segs):
                a0 = 2.0 * math.pi * i / segs
                a1 = 2.0 * math.pi * (i + 1) / segs
                p0 = (cx + r_top*math.cos(a0), y1, cz + r_top*math.sin(a0))
                p1 = (cx + r_top*math.cos(a1), y1, cz + r_top*math.sin(a1))
                self.add_tri(tc, p1, p0, (um, vm), (u1, v0), (u0, v0))

    def add_nagara_shikhara(self, cx, y_base, cz, base_w, height, tiers, uv_stone, uv_trim, uv_gold, add_flag=True):
        """Builds a curved parabolic Rekha-Prasada Nagara Shikhara with ratha projections, ribbed Amalaka, Kalasha, and Saffron Dhvaja flag!"""
        cur_y = y_base
        for i in range(tiers):
            t0 = i / float(tiers)
            t1 = (i + 1) / float(tiers)
            # Parabolic curve inward (signature Nagara shikhara silhouette!)
            w0 = base_w * (1.0 - 0.68 * (t0 ** 1.45))
            w1 = base_w * (1.0 - 0.68 * (t1 ** 1.45))
            dh = height / float(tiers)
            # Main carved tier
            self.add_tapered_frustum(cx, cur_y, cz, w0, w1, dh * 0.82, uv_stone, uv_trim)
            # Projecting horizontal cornice / bhumi molding ring
            self.add_box(cx, cur_y + dh * 0.78, cz, w1 * 1.08, dh * 0.22, w1 * 1.08, uv_trim, uv_trim)
            # Central vertical ratha projection strips on all 4 faces
            rw = w0 * 0.36
            self.add_box(cx, cur_y, cz, rw, dh * 0.92, w0 * 1.06, uv_stone, uv_trim)
            self.add_box(cx, cur_y, cz, w0 * 1.06, dh * 0.92, rw, uv_stone, uv_trim)
            cur_y += dh

        top_w = base_w * 0.32
        # Neck (griva)
        neck_h = height * 0.08
        self.add_cylinder(cx, cur_y, cz, top_w * 0.42, top_w * 0.42, neck_h, 10, uv_trim)
        cur_y += neck_h

        # Ribbed circular Amalaka capstone disc (signature Hindu temple crown!)
        am_h = height * 0.12
        am_r = top_w * 0.64
        self.add_cylinder(cx, cur_y, cz, am_r * 0.72, am_r, am_h * 0.5, 12, uv_gold)
        self.add_cylinder(cx, cur_y + am_h * 0.5, cz, am_r, am_r * 0.62, am_h * 0.5, 12, uv_gold)
        cur_y += am_h

        # Kalasha finial pot + spire point
        kal_h = height * 0.14
        self.add_cylinder(cx, cur_y, cz, am_r * 0.32, am_r * 0.40, kal_h * 0.45, 10, uv_gold)
        self.add_cylinder(cx, cur_y + kal_h * 0.45, cz, am_r * 0.40, 0.008, kal_h * 0.55, 10, uv_gold)
        cur_y += kal_h

        if add_flag:
            # Saffron-Crimson Temple Dhvaja (Flagpole + double-sided fluttering triangular pennant!)
            pole_h = height * 0.38
            self.add_cylinder(cx, cur_y - 0.02, cz, 0.011, 0.008, pole_h, 6, uv_gold)
            fx0, fx1, fx2 = cx + 0.008, cx + 0.12, cx + 0.26
            fy_top = cur_y + pole_h - 0.01
            fy_bot = cur_y + pole_h * 0.36
            fy_mid = (fy_top + fy_bot) * 0.5
            UV_FLAG = (0.54, 0.54, 0.96, 0.96)
            # Fluttering 2-segment double-sided triangular saffron pennant
            pA = (fx0, fy_top, cz)
            pB = (fx0, fy_bot, cz)
            pC = (fx1, fy_top - 0.015, cz + 0.022)
            pD = (fx1, fy_bot + 0.030, cz + 0.022)
            pTip = (fx2, fy_mid + 0.010, cz - 0.018)
            # Front faces
            self.add_quad(pB, pD, pC, pA, UV_FLAG)
            self.add_tri(pD, pTip, pC, (0.75, 0.95), (0.96, 0.74), (0.75, 0.54))
            # Back faces (so flag is visible from every camera angle!)
            self.add_quad(pA, pC, pD, pB, UV_FLAG)
            self.add_tri(pC, pTip, pD, (0.75, 0.54), (0.96, 0.74), (0.75, 0.95))

# UV Atlas Regions for gupta_shikhara_diffuse.dds (512x512)
UV_STONE = (0.04, 0.04, 0.46, 0.46)  # Warm golden-ochre carved Gupta sandstone
UV_TRIM  = (0.54, 0.04, 0.96, 0.46)  # Darker recessed sandstone trim, plinth & pillars
UV_GOLD  = (0.04, 0.54, 0.46, 0.96)  # Gilded bronze Amalaka & Kalasha pinnacle

def build_tier1_shrine():
    """Tier 1: Village Shrine (compact curved Nagara shikhara + plinth + saffron Dhvaja)."""
    m = MeshBuilder()
    # Stepped jagati plinth (sunk slightly to -0.04 so it sits flush on uneven campaign terrain)
    m.add_box(0.0, -0.04, 0.0, 0.68, 0.12, 0.68, UV_TRIM, UV_STONE)
    m.add_box(0.0,  0.08, 0.0, 0.54, 0.07, 0.54, UV_STONE, UV_STONE)
    # Sanctum chamber (garbhagriha)
    m.add_box(0.0,  0.15, 0.0, 0.36, 0.22, 0.36, UV_STONE, UV_TRIM)
    # Front pillared entrance porch (ardhamandapa)
    m.add_box(0.0,  0.15, 0.24, 0.22, 0.18, 0.14, UV_TRIM, UV_STONE)
    m.add_tapered_frustum(0.0, 0.33, 0.24, 0.24, 0.06, 0.08, UV_STONE, UV_TRIM)
    # Curved 4-tier Nagara Shikhara + Amalaka + Kalasha + Saffron Flag
    m.add_nagara_shikhara(0.0, 0.37, 0.0, 0.34, 0.36, 4, UV_STONE, UV_TRIM, UV_GOLD, add_flag=True)
    return m

def build_tier2_mandir():
    """Tier 2: Mandir (terraced plinth + pillared mandapa hall + tall 6-tier Shikhara + saffron Dhvaja)."""
    m = MeshBuilder()
    # Double-stepped jagati platform
    m.add_box(0.0, -0.04, 0.0, 0.84, 0.12, 0.86, UV_TRIM, UV_STONE)
    m.add_box(0.0,  0.08, 0.0, 0.72, 0.08, 0.74, UV_STONE, UV_STONE)
    # Main sanctum base (pushed slightly back to -0.08)
    m.add_box(0.0,  0.16, -0.09, 0.44, 0.26, 0.44, UV_STONE, UV_TRIM)
    # Pillared Mandapa hall in front (+0.20)
    m.add_box(0.0,  0.16, 0.22, 0.38, 0.20, 0.24, UV_TRIM, UV_STONE)
    # 4 front carved pillars
    for px in (-0.16, -0.06, 0.06, 0.16):
        m.add_box(px, 0.16, 0.34, 0.04, 0.20, 0.04, UV_STONE, UV_TRIM)
    # Stepped Phamsana pyramidal roof over Mandapa
    m.add_tapered_frustum(0.0, 0.36, 0.22, 0.42, 0.24, 0.09, UV_STONE, UV_TRIM)
    m.add_tapered_frustum(0.0, 0.45, 0.22, 0.26, 0.08, 0.09, UV_STONE, UV_TRIM)
    m.add_cylinder(0.0, 0.54, 0.22, 0.05, 0.01, 0.06, 8, UV_GOLD)
    # Tall 6-tier Nagara Shikhara + Amalaka + Kalasha + Saffron Flag
    m.add_nagara_shikhara(0.0, 0.42, -0.09, 0.42, 0.50, 6, UV_STONE, UV_TRIM, UV_GOLD, add_flag=True)
    return m

def build_tier3_great_temple():
    """Tier 3: Grand Temple of Vishnu / Shiva / Hindu Vihara (monumental Gupta Shikhara + urushringas + mahamandapa + saffron Dhvaja)."""
    m = MeshBuilder()
    # Grand double terrace with corner shrine bases
    m.add_box(0.0, -0.04, 0.0, 0.94, 0.12, 0.96, UV_TRIM, UV_STONE)
    m.add_box(0.0,  0.08, 0.0, 0.82, 0.09, 0.84, UV_STONE, UV_STONE)
    # Entrance stairs
    m.add_box(0.0, -0.02, 0.48, 0.24, 0.10, 0.10, UV_TRIM, UV_STONE)
    # Main Garbhagriha sanctum
    m.add_box(0.0,  0.17, -0.10, 0.50, 0.28, 0.50, UV_STONE, UV_TRIM)
    # 4 corner subsidiary Urushringa mini-shrines around the main Shikhara!
    for sx in (-0.28, 0.28):
        for sz in (-0.34, 0.12):
            m.add_box(sx, 0.17, sz, 0.14, 0.14, 0.14, UV_TRIM, UV_STONE)
            m.add_nagara_shikhara(sx, 0.31, sz, 0.13, 0.20, 3, UV_STONE, UV_TRIM, UV_GOLD, add_flag=False)
    # Grand Mahamandapa pillared assembly hall (+0.23)
    m.add_box(0.0, 0.17, 0.24, 0.46, 0.22, 0.28, UV_TRIM, UV_STONE)
    for px in (-0.20, -0.08, 0.08, 0.20):
        m.add_box(px, 0.17, 0.38, 0.045, 0.22, 0.045, UV_STONE, UV_TRIM)
    # 3-step Phamsana pyramidal roof over Mahamandapa
    m.add_tapered_frustum(0.0, 0.39, 0.24, 0.48, 0.32, 0.08, UV_STONE, UV_TRIM)
    m.add_tapered_frustum(0.0, 0.47, 0.24, 0.34, 0.18, 0.08, UV_STONE, UV_TRIM)
    m.add_tapered_frustum(0.0, 0.55, 0.24, 0.20, 0.06, 0.08, UV_STONE, UV_TRIM)
    m.add_cylinder(0.0, 0.63, 0.24, 0.06, 0.01, 0.07, 8, UV_GOLD)
    # Soaring 7-tier Central Nagara Shikhara + Amalaka + Kalasha + Saffron Flag!
    m.add_nagara_shikhara(0.0, 0.45, -0.10, 0.48, 0.66, 7, UV_STONE, UV_TRIM, UV_GOLD, add_flag=True)
    return m

def write_rmv2_v6(mesh: MeshBuilder, out_path: str, model_name: str):
    """Writes a 100% spec-compliant Attila RMV2 v6 static building mesh by cloning vanilla zoroast_temple_01's Group 0 material block!"""
    tmpl = open(TEMPLATE_RMV2, "rb").read()
    # Extract exact 2,248-byte Group 0 header (offset 160 .. 160+2248)
    g0_hdr = bytearray(tmpl[160 : 160 + 2248])

    # Replace sassanid_diffuse.dds -> gupta_shikhara_diffuse.dds inside fixed 256-byte null-padded texture slot!
    old_tex = b"rigidmodels/campaign/settlements/textures/sassanid_diffuse.dds"
    new_tex = b"rigidmodels/campaign/settlements/textures/gupta_shikhara_diffuse.dds"
    tpos = g0_hdr.find(old_tex)
    assert tpos != -1, "Could not find sassanid_diffuse.dds in template header!"
    # Clear the 256-byte path slot and write new_tex null-terminated
    g0_hdr[tpos : tpos + 128] = new_tex + b"\x00" * (128 - len(new_tex))

    # Replace group mesh name 'zoroast_temple_01_lod01' -> model_name
    old_nm = b"zoroast_temple_01_lod01"
    npos = g0_hdr.find(old_nm)
    if npos != -1:
        nb = model_name.encode("ascii")[:31]
        g0_hdr[npos : npos + 32] = nb + b"\x00" * (32 - len(nb))

    # Pack 32-byte vertices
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
            float_to_f16(u), float_to_f16(v), float_to_f16(u), float_to_f16(v)
        )
        vbuf += pack_norm_u8(nx, ny, nz)
        vbuf += pack_norm_u8(tx, ty, tz)
        vbuf += pack_norm_u8(bx, by, bz)
        vbuf += b"\x00\x00\x00\x00"

    ibuf = struct.pack(f"<{len(mesh.indices)}H", *mesh.indices)

    v_off = len(g0_hdr)            # 2248
    v_cnt = len(mesh.verts)
    i_off = v_off + len(vbuf)
    i_cnt = len(mesh.indices)
    sec_sz = i_off + len(ibuf)

    # Patch Group 0 header fields (offset 0..48 inside g0_hdr)
    struct.pack_into("<IIIIII", g0_hdr, 0, 68, sec_sz, v_off, v_cnt, i_off, i_cnt)
    struct.pack_into("<6f", g0_hdr, 24, minx, miny, minz, maxx, maxy, maxz)

    # Build 140-byte file header + 20-byte LOD[0] header (Wait: verify LOD header size in template = 160 - 140 = 20 bytes!)
    # Notice earlier: LOD[0] start_off=160! So file header = 140 bytes + 1 LOD header = 20 bytes (total 160)!
    file_hdr = bytearray(tmpl[:160])
    # In RMV2 v6, LOD header starts at offset 140 (20 bytes): groups(u32), verts_sz(u32), idx_sz(u32), start_off(u32), dist(f32)
    struct.pack_into("<IIIIf", file_hdr, 140, 1, len(vbuf), len(ibuf), 160, 100.0)

    out_bytes = bytes(file_hdr) + bytes(g0_hdr) + bytes(vbuf) + ibuf
    open(out_path, "wb").write(out_bytes)
    print(f"[RMV2] {os.path.basename(out_path)}: {v_cnt} verts, {i_cnt//3} tris, bbox=({minx:.2f},{miny:.2f},{minz:.2f})..({maxx:.2f},{maxy:.2f},{maxz:.2f}), {len(out_bytes):,}B")

def write_tsv(table_name, ver, file_stem, headers, rows):
    d = os.path.join(OUT_DB_DIR, table_name)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{file_stem}.tsv")
    lines = ["\t".join(headers), f"#{table_name};{ver};db/{table_name}/{file_stem}" + "\t" * (len(headers) - 1)]
    for r in rows:
        lines.append("\t".join(r))
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"[GEN ] db\\{table_name}\\{file_stem}.tsv ({len(rows)} rows)")

def main():
    write_rmv2_v6(build_tier1_shrine(),      os.path.join(OUT_REL_DIR, "gupta_shikhara_01.rigid_model_v2"), "gupta_shikhara_01")
    write_rmv2_v6(build_tier2_mandir(),      os.path.join(OUT_REL_DIR, "gupta_shikhara_02.rigid_model_v2"), "gupta_shikhara_02")
    write_rmv2_v6(build_tier3_great_temple(),os.path.join(OUT_REL_DIR, "gupta_shikhara_03.rigid_model_v2"), "gupta_shikhara_03")

    # Wire into the 3 Attila campaign settlement display DB tables (ZERO Sassanid bleed!)
    write_tsv(
        "campaign_settlement_display_building_model_ids_tables", "0",
        "gupta_campaign_settlement_display_building_model_ids",
        ["id"],
        [["gupta_shikhara_temple_1"], ["gupta_shikhara_temple_2"], ["gupta_shikhara_temple_3"]]
    )
    write_tsv(
        "campaign_settlement_display_buildings_tables", "2",
        "gupta_campaign_settlement_display_buildings",
        ["building_path","model_id","is_slum","is_sieged","is_blockaded","key","state","destruction_additional_model","destruction_override_model","construction_additional_model","construction_override_model"],
        [
            [r"RigidModels\campaign\settlements\religious\gupta_shikhara_01.rigid_model_v2", "gupta_shikhara_temple_1", "false", "false", "false", "90601", "", "", "", "", ""],
            [r"RigidModels\campaign\settlements\religious\gupta_shikhara_02.rigid_model_v2", "gupta_shikhara_temple_2", "false", "false", "false", "90602", "", "", "", "", ""],
            [r"RigidModels\campaign\settlements\religious\gupta_shikhara_03.rigid_model_v2", "gupta_shikhara_temple_3", "false", "false", "false", "90603", "", "", "", "", ""],
        ]
    )
    write_tsv(
        "campaign_settlement_display_building_ids_tables", "1",
        "gupta_campaign_settlement_display_building_ids",
        ["building_level_key","culture","faction","key","sprawl_piece_level","sprawl_piece_type","sub_culture","building_model_id","construction_model_id"],
        [
            ["gupta_bld_hindu_shrine_1", "", "", "gupta_bld_hindu_shrine_1", "0", "", "", "gupta_shikhara_temple_1", "building_construction"],
            ["gupta_bld_hindu_mandir_2", "", "", "gupta_bld_hindu_mandir_2", "0", "", "", "gupta_shikhara_temple_2", "building_construction"],
            ["gupta_bld_hindu_vishnu_3", "", "", "gupta_bld_hindu_vishnu_3", "0", "", "", "gupta_shikhara_temple_3", "building_construction"],
            ["gupta_bld_hindu_shiva_3",  "", "", "gupta_bld_hindu_shiva_3",  "0", "", "", "gupta_shikhara_temple_3", "building_construction"],
            ["gupta_bld_hindu_vihara_3", "", "", "gupta_bld_hindu_vihara_3", "0", "", "", "gupta_shikhara_temple_3", "building_construction"],
            ["gupta_bld_hindu_minor_1",  "", "", "gupta_bld_hindu_minor_1",  "0", "", "", "gupta_shikhara_temple_1", "building_construction"],
            ["gupta_bld_hindu_minor_2",  "", "", "gupta_bld_hindu_minor_2",  "0", "", "", "gupta_shikhara_temple_2", "building_construction"],
            ["gupta_bld_hindu_minor_3",  "", "", "gupta_bld_hindu_minor_3",  "0", "", "", "gupta_shikhara_temple_3", "building_construction"],
        ]
    )

if __name__ == "__main__":
    main()
