#!/usr/bin/env python3
"""
Builds reddish-saffron sandstone / terracotta Gupta Empire campaign city buildings (100% faction-scoped
to att_fact_makran so Sassanid cities remain Persian turquoise-blue!):
  1. Extracts vanilla rigidmodels/campaign/settlements/textures/sassanid_diffuse.dds (128x1024 DXT1)
     and sassanid_walls_diffuse.dds (1024x1024 DXT1) from models.pack.
  2. Color-grades every DXT1 RGB565 block across ALL 11 mip levels directly (lossless sharpness,
     exact DDS header & mip chain preserved!):
       - Shifts Persian turquoise/blue glazed domes & tiles cleanly into rich burnt reddish-saffron terracotta
       - Gently warms sandstone walls into a reddish-saffron Indian red-sandstone hue
     Saves as:
       - rigidmodels/campaign/settlements/textures/gupta_ct_diffuse.dds       (20 chars == sassanid_diffuse.dds)
       - rigidmodels/campaign/settlements/textures/gupta_ct_walls_diffuse.dds (26 chars == sassanid_walls_diffuse.dds)
  3. Clones every Eastern campaign settlement .rigid_model_v2 referenced by att_bld_eastern_sassanid_*
     into rigidmodels/campaign/settlements/gupta/gupta_<name>.rigid_model_v2, replacing the embedded
     diffuse texture strings in-place (exact same byte length -> zero binary layout drift!).
  4. Writes faction-scoped (faction = att_fact_makran) display DB tables:
       - db/campaign_settlement_display_building_model_ids_tables/gupta_city_model_ids.tsv
       - db/campaign_settlement_display_buildings_tables/gupta_city_display_buildings.tsv
       - db/campaign_settlement_display_building_ids_tables/gupta_city_display_building_ids.tsv
  5. Renders BEFORE vs AFTER texture QA preview: work/previews/gupta_city_textures_qa.png
"""
import os, sys, math, struct, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_3d_shikhara_temples as SHIKHARA

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
REF_DB = os.path.join(ROOT, "vanilla_ref", "db")
OUT_DB = os.path.join(ROOT, "db")

OLD_DIFF = b"sassanid_diffuse.dds"
NEW_DIFF = b"gupta_ct_diffuse.dds"
assert len(OLD_DIFF) == len(NEW_DIFF) == 20

OLD_WALL = b"sassanid_walls_diffuse.dds"
NEW_WALL = b"gupta_ct_walls_diffuse.dds"
assert len(OLD_WALL) == len(NEW_WALL) == 26


def rgb565_to_rgb8(c):
    r = ((c >> 11) & 31) * 255 // 31
    g = ((c >> 5) & 63) * 255 // 63
    b = (c & 31) * 255 // 31
    return r, g, b


def rgb8_to_rgb565(r, g, b):
    r5 = max(0, min(31, int(round(r * 31.0 / 255.0))))
    g6 = max(0, min(63, int(round(g * 63.0 / 255.0))))
    b5 = max(0, min(31, int(round(b * 31.0 / 255.0))))
    return (r5 << 11) | (g6 << 5) | b5


def grade_to_reddish_saffron(r, g, b):
    """Shifts Persian blue/turquoise roofs to warm reddish-saffron terracotta, and softly warms beige walls
    toward subtle reddish-saffron Indian sandstone (preserving dark mortar & shadows cleanly)."""
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    # Detect cool bluish / turquoise / cyan Persian tiles & domes!
    blueness = b - r
    tealness = ((g + b) * 0.5) - r
    if blueness > 6 or (tealness > 10 and b > 45):
        # Strong blue/turquoise dome or tile -> rich reddish-saffron / burnt terracotta!
        strength = min(1.0, max(blueness / 40.0, tealness / 42.0))
        target_r = min(240.0, lum * 1.48 + 38.0)
        target_g = min(168.0, lum * 0.78 + 14.0)
        target_b = max(10.0,  lum * 0.34)
        nr = r * (1.0 - strength) + target_r * strength
        ng = g * (1.0 - strength) + target_g * strength
        nb = b * (1.0 - strength) + target_b * strength
        return nr, ng, nb
    else:
        # Neutral sandstone / plaster walls -> tasteful slight reddish-saffron warmth!
        nr = min(255.0, r * 1.14 + 10.0)
        ng = min(245.0, g * 0.96 + 2.0)
        nb = max(0.0,   b * 0.78)
        return nr, ng, nb


def regrade_dxt1_dds(dds_bytes):
    """Re-grades every DXT1 4x4 block's color0 & color1 across ALL mipmaps in-place."""
    assert dds_bytes[:4] == b"DDS "
    fourcc = dds_bytes[84:88]
    assert fourcc == b"DXT1", f"Expected DXT1, got {fourcc!r}"
    out = bytearray(dds_bytes)
    pos = 128
    n = len(out)
    while pos + 8 <= n:
        c0, c1 = struct.unpack_from("<HH", out, pos)
        was_gt = c0 > c1
        r0, g0, b0 = grade_to_reddish_saffron(*rgb565_to_rgb8(c0))
        r1, g1, b1 = grade_to_reddish_saffron(*rgb565_to_rgb8(c1))
        nc0 = rgb8_to_rgb565(r0, g0, b0)
        nc1 = rgb8_to_rgb565(r1, g1, b1)
        # Preserve DXT1 4-color vs 3-color+alpha ordering invariant (c0 > c1)!
        if was_gt and nc0 <= nc1:
            if nc0 < nc1:
                nc0, nc1 = nc1, nc0
                # Also swap 2-bit palette indices 0<->1 and 2<->3 in the 4-byte lookup table!
                idx_word = struct.unpack_from("<I", out, pos + 4)[0]
                struct.pack_into("<I", out, pos + 4, idx_word ^ 0x55555555)
            elif nc0 < 0xFFFF:
                nc0 += 1
        elif (not was_gt) and nc0 > nc1:
            nc0, nc1 = nc1, nc0
            idx_word = struct.unpack_from("<I", out, pos + 4)[0]
            # Swap 0<->1 (leaving 2 & 3 intact)
            swapped = 0
            for sh in range(0, 32, 2):
                v = (idx_word >> sh) & 3
                if v == 0: v = 1
                elif v == 1: v = 0
                swapped |= (v << sh)
            struct.pack_into("<I", out, pos + 4, swapped)
        struct.pack_into("<HH", out, pos, nc0, nc1)
        pos += 8
    return bytes(out)


def decode_dxt1_mip0_to_rgba(dds_bytes):
    h, w = struct.unpack_from("<II", dds_bytes, 12)
    rgba = bytearray(w * h * 4)
    bx_cnt = max(1, w // 4)
    by_cnt = max(1, h // 4)
    pos = 128
    for by in range(by_cnt):
        for bx in range(bx_cnt):
            c0, c1, bits = struct.unpack_from("<HHI", dds_bytes, pos)
            pos += 8
            p0 = rgb565_to_rgb8(c0)
            p1 = rgb565_to_rgb8(c1)
            if c0 > c1:
                p2 = ((2 * p0[0] + p1[0]) // 3, (2 * p0[1] + p1[1]) // 3, (2 * p0[2] + p1[2]) // 3)
                p3 = ((p0[0] + 2 * p1[0]) // 3, (p0[1] + 2 * p1[1]) // 3, (p0[2] + 2 * p1[2]) // 3)
            else:
                p2 = ((p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2, (p0[2] + p1[2]) // 2)
                p3 = (0, 0, 0)
            pal = (p0, p1, p2, p3)
            for py in range(4):
                yy = by * 4 + py
                if yy >= h: continue
                for px in range(4):
                    xx = bx * 4 + px
                    if xx >= w: continue
                    ci = (bits >> (2 * (py * 4 + px))) & 3
                    r, g, b = pal[ci]
                    o = (yy * w + xx) * 4
                    rgba[o] = b; rgba[o + 1] = g; rgba[o + 2] = r; rgba[o + 3] = 255
    return w, h, bytes(rgba)


def read_pack_map(pack_path):
    entries = {}
    with open(pack_path, "rb") as f:
        assert f.read(4) == b"PFH4"
        _, _, mod_size, file_count, _, _ = struct.unpack("<6I", f.read(24))
        f.seek(28 + mod_size)
        raw_list = []
        for _ in range(file_count):
            sz = struct.unpack("<I", f.read(4))[0]
            nm = bytearray()
            while True:
                b = f.read(1)
                if b == b"\x00": break
                nm.extend(b)
            raw_list.append((nm.decode("utf-8", errors="replace"), sz))
        off = f.tell()
        for nm, sz in raw_list:
            entries[nm.lower()] = (nm, off, sz)
            off += sz
    return entries


def read_tsv(path):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    hdr = lines[0].split("\t")
    meta = lines[1]
    rows = []
    for ln in lines[2:]:
        if not ln.strip(): continue
        cols = ln.split("\t")
        while len(cols) < len(hdr): cols.append("")
        rows.append(cols)
    return hdr, meta, rows


def write_tsv(rel_path, hdr, meta, rows):
    p = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    out = ["\t".join(hdr), meta] + ["\t".join(r) for r in rows]
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[GEN ] {rel_path} ({len(rows)} rows)")


def main():
    models_pack = os.path.join(GAME_DATA, "models.pack")
    pmap = read_pack_map(models_pack)

    # 1. Extract & re-grade sassanid_diffuse.dds & sassanid_walls_diffuse.dds -> reddish-saffron!
    tex_out_dir = os.path.join(ROOT, "rigidmodels", "campaign", "settlements", "textures")
    os.makedirs(tex_out_dir, exist_ok=True)
    qa_blobs = {}
    with open(models_pack, "rb") as f:
        for van_rel, out_name in [
            (r"rigidmodels\campaign\settlements\textures\sassanid_diffuse.dds", "gupta_ct_diffuse.dds"),
            (r"rigidmodels\campaign\settlements\textures\sassanid_walls_diffuse.dds", "gupta_ct_walls_diffuse.dds"),
        ]:
            _, off, sz = pmap[van_rel.lower()]
            f.seek(off)
            raw_dds = f.read(sz)
            saffron_dds = regrade_dxt1_dds(raw_dds)
            outp = os.path.join(tex_out_dir, out_name)
            open(outp, "wb").write(saffron_dds)
            print(f"[DDS ] {out_name} ({len(saffron_dds):,} bytes, DXT1 reddish-saffron)")
            qa_blobs[out_name] = (raw_dds, saffron_dds)

    # 2. Read vanilla campaign_settlement_display_building_ids & campaign_settlement_display_buildings
    ids_hdr, ids_meta, ids_rows = read_tsv(
        os.path.join(REF_DB, "campaign_settlement_display_building_ids_tables", "campaign_settlement_display_building_ids.tsv")
    )
    bld_hdr, bld_meta, bld_rows = read_tsv(
        os.path.join(REF_DB, "campaign_settlement_display_buildings_tables", "campaign_settlement_display_buildings.tsv")
    )
    mid_hdr, mid_meta, _ = read_tsv(
        os.path.join(REF_DB, "campaign_settlement_display_building_model_ids_tables", "campaign_settlement_display_building_model_ids.tsv")
    )

    # Collect ALL vanilla rows used by Eastern/Gupta cities:
    #   - att_bld_eastern_sassanid_* (cities, civic, military, water, ports)
    #   - att_bld_all_* with culture == att_cult_eastern OR generic resource ports (spice/trade/fish/military/generic)
    #   - Eastern sprawl pieces (building_level_key == '' and culture == att_cult_eastern)
    es_id_rows = [
        r for r in ids_rows
        if (
            r[0].startswith("att_bld_eastern_sassanid_")
            or (r[0].startswith("att_bld_all_") and r[1] == "att_cult_eastern" and r[2] == "" and r[6] == "")
            or (r[0].startswith("att_bld_all_resources_port_") and r[1] == "" and r[2] == "" and r[6] == "" and r[7].startswith("att_eastern_"))
        )
        and "ruin" not in r[0]
        and "religion_" not in r[0]
        and r[7] != "att_byzantine_library_1"
    ]
    needed_model_ids = sorted(set(r[7] for r in es_id_rows))

    # Map each needed model_id -> all its rows in campaign_settlement_display_buildings
    bld_by_mid = {}
    for r in bld_rows:
        bld_by_mid.setdefault(r[1], []).append(r)

    # Also check sprawl / generic eastern buildings (e.g. eastern sprawl pieces!)
    sprawl_id_rows = [
        r for r in ids_rows
        if r[0] == "" and r[1] == "att_cult_eastern" and r[2] == "" and r[5] != ""
    ]
    for r in sprawl_id_rows:
        if r[7] not in needed_model_ids:
            needed_model_ids.append(r[7])

    # 3. Clone every referenced Eastern RMV2 that uses sassanid_diffuse.dds or sassanid_walls_diffuse.dds!
    gupta_rmv2_dir = os.path.join(ROOT, "rigidmodels", "campaign", "settlements", "gupta")
    os.makedirs(gupta_rmv2_dir, exist_ok=True)

    remapped_mids = {}   # old_mid -> new_mid
    new_mid_rows = []
    new_bld_rows = []
    next_bld_key = 950001
    cloned_files = {}

    with open(models_pack, "rb") as f:
        for old_mid in needed_model_ids:
            van_rows = bld_by_mid.get(old_mid, [])
            if not van_rows:
                continue
            # Check if at least one RMV2 in this model_id actually uses sassanid_diffuse or sassanid_walls_diffuse
            uses_sas_tex = False
            for vr in van_rows:
                rpath = vr[0].replace("/", "\\").lower()
                if rpath in pmap:
                    _, off, sz = pmap[rpath]
                    f.seek(off)
                    blob = f.read(sz)
                    if OLD_DIFF in blob.lower() or OLD_WALL in blob.lower():
                        uses_sas_tex = True
                        break
            if not uses_sas_tex:
                continue

            new_mid = "gupta_city_" + old_mid.replace("att_eastern_", "").replace("att_", "")
            remapped_mids[old_mid] = new_mid
            new_mid_rows.append([new_mid])

            for vr in van_rows:
                rpath_orig = vr[0].replace("/", "\\")
                rkey = rpath_orig.lower()
                if rkey not in pmap:
                    continue
                if rkey not in cloned_files:
                    _, off, sz = pmap[rkey]
                    f.seek(off)
                    blob = f.read(sz)
                    # Case-preserving exact-length replacement!
                    def replace_ci(data, old_b, new_b):
                        out_b = bytearray(data)
                        low = data.lower()
                        start = 0
                        while True:
                            idx = low.find(old_b, start)
                            if idx == -1: break
                            out_b[idx:idx + len(old_b)] = new_b
                            start = idx + len(old_b)
                        return bytes(out_b)
                    patched = replace_ci(replace_ci(blob, OLD_DIFF, NEW_DIFF), OLD_WALL, NEW_WALL)
                    base_fn = "gupta_" + os.path.basename(rpath_orig)
                    out_rmv2 = os.path.join(gupta_rmv2_dir, base_fn)
                    open(out_rmv2, "wb").write(patched)
                    cloned_files[rkey] = f"RigidModels\\campaign\\settlements\\gupta\\{base_fn}"

                nr = list(vr)
                nr[0] = cloned_files[rkey]
                nr[1] = new_mid
                nr[5] = str(next_bld_key); next_bld_key += 1
                # Also remap construction/destruction override models if unused leave as-is
                new_bld_rows.append(nr)

    # 3b. Composite a prominent 3D Nagara Shikhara Temple + Saffron Dhvaja Flag directly into every
    #     Gupta campaign city center model (gupta_eastern_city_major_0..3 & gupta_eastern_city_minor_0..3)
    #     so EVERY Gupta city on the campaign map (Makran + ALL conquered cities!) boasts an unmistakable
    #     Gupta Shikhara Temple spire rising above its red-sandstone walls!
    def build_scaled_shikhara_group(builder_fn, scale, y_base, model_name):
        mesh = builder_fn()
        tmpl = open(SHIKHARA.TEMPLATE_RMV2, "rb").read()
        g_hdr = bytearray(tmpl[160 : 160 + 2248])
        old_tex = b"rigidmodels/campaign/settlements/textures/sassanid_diffuse.dds"
        new_tex = b"rigidmodels/campaign/settlements/textures/gupta_shikhara_diffuse.dds"
        tpos = g_hdr.find(old_tex)
        assert tpos != -1
        g_hdr[tpos : tpos + 128] = new_tex + b"\x00" * (128 - len(new_tex))
        old_nm = b"zoroast_temple_01_lod01"
        npos = g_hdr.find(old_nm)
        if npos != -1:
            nb = model_name.encode("ascii")[:31]
            g_hdr[npos : npos + 32] = nb + b"\x00" * (32 - len(nb))

        vbuf = bytearray()
        minx = miny = minz = 1e9
        maxx = maxy = maxz = -1e9
        for (x, y, z, u, v, nx, ny, nz, tx, ty, tz, bx, by, bz) in mesh.verts:
            sx = x * scale
            sy = y * scale + y_base
            sz = z * scale
            if sx < minx: minx = sx
            if sy < miny: miny = sy
            if sz < minz: minz = sz
            if sx > maxx: maxx = sx
            if sy > maxy: maxy = sy
            if sz > maxz: maxz = sz
            vbuf += struct.pack("<8H",
                SHIKHARA.float_to_f16(sx), SHIKHARA.float_to_f16(sy), SHIKHARA.float_to_f16(sz), SHIKHARA.float_to_f16(1.0),
                SHIKHARA.float_to_f16(u), SHIKHARA.float_to_f16(v), SHIKHARA.float_to_f16(u), SHIKHARA.float_to_f16(v)
            )
            vbuf += SHIKHARA.pack_norm_u8(nx, ny, nz)
            vbuf += SHIKHARA.pack_norm_u8(tx, ty, tz)
            vbuf += SHIKHARA.pack_norm_u8(bx, by, bz)
            vbuf += b"\x00\x00\x00\x00"
        ibuf = struct.pack(f"<{len(mesh.indices)}H", *mesh.indices)
        v_off = len(g_hdr)
        i_off = v_off + len(vbuf)
        sec_sz = i_off + len(ibuf)
        struct.pack_into("<IIIIII", g_hdr, 0, 68, sec_sz, v_off, len(mesh.verts), i_off, len(mesh.indices))
        struct.pack_into("<6f", g_hdr, 24, minx, miny, minz, maxx, maxy, maxz)
        return bytes(g_hdr) + bytes(vbuf) + ibuf, len(vbuf), len(ibuf), maxy

    city_shikhara_specs = {
        "gupta_eastern_city_minor_0.rigid_model_v2": (SHIKHARA.build_tier1_shrine,       2.15, 0.20),
        "gupta_eastern_city_minor_1.rigid_model_v2": (SHIKHARA.build_tier1_shrine,       2.35, 0.24),
        "gupta_eastern_city_minor_2.rigid_model_v2": (SHIKHARA.build_tier2_mandir,       2.20, 0.26),
        "gupta_eastern_city_minor_3.rigid_model_v2": (SHIKHARA.build_tier2_mandir,       2.40, 0.30),
        "gupta_eastern_city_major_0.rigid_model_v2": (SHIKHARA.build_tier2_mandir,       2.40, 0.25),
        "gupta_eastern_city_major_1.rigid_model_v2": (SHIKHARA.build_tier2_mandir,       2.60, 0.30),
        "gupta_eastern_city_major_2.rigid_model_v2": (SHIKHARA.build_tier3_great_temple, 2.35, 0.35),
        "gupta_eastern_city_major_3.rigid_model_v2": (SHIKHARA.build_tier3_great_temple, 2.65, 0.42),
    }
    for fn, (bfn, sc, yb) in city_shikhara_specs.items():
        rmv_p = os.path.join(gupta_rmv2_dir, fn)
        if os.path.isfile(rmv_p):
            raw_rmv = bytearray(open(rmv_p, "rb").read())
            ver, lod_cnt = struct.unpack_from("<II", raw_rmv, 4)
            assert ver == 6 and lod_cnt == 1
            gcnt, vsz, isz, loff, dist = struct.unpack_from("<IIIIf", raw_rmv, 140)
            grp_bytes, gvsz, gisz, top_y = build_scaled_shikhara_group(bfn, sc, yb, fn.replace(".rigid_model_v2", "_shikh"))
            struct.pack_into("<IIIIf", raw_rmv, 140, gcnt + 1, vsz + gvsz, isz + gisz, loff, dist)
            raw_rmv.extend(grp_bytes)
            open(rmv_p, "wb").write(raw_rmv)
            print(f"[SHKH] Composited 3D Nagara Shikhara into {fn} (groups={gcnt+1}, spire top Y={top_y:.2f})")

    # 4. Write Gupta campaign_settlement_display_building_ids rows:
    #    a) Universal rows (empty culture/faction/sub_culture) for dedicated gupta_bld_city_major_1..4 & minor_1..4
    #    b) Subculture-scoped rows (sub_culture = att_sub_cult_eastern_gupta, matching vanilla att_sub_cult_roman_east!)
    #       for ALL walls, gatehouses, towers, sprawl pieces, and att_bld_all_* buildings!
    #    c) Faction-scoped rows (faction = att_fact_makran) for all shared att_bld_eastern_sassanid_* & att_bld_all_*!
    new_id_rows = []
    idx_k = 1
    for bld_key, mid in [
        ("gupta_bld_city_major_1", "gupta_city_city_major_0"),
        ("gupta_bld_city_major_2", "gupta_city_city_major_1"),
        ("gupta_bld_city_major_3", "gupta_city_city_major_2"),
        ("gupta_bld_city_major_4", "gupta_city_city_major_3"),
        ("gupta_bld_city_minor_1", "gupta_city_city_minor_0"),
        ("gupta_bld_city_minor_2", "gupta_city_city_minor_1"),
        ("gupta_bld_city_minor_3", "gupta_city_city_minor_2"),
        ("gupta_bld_city_minor_4", "gupta_city_city_minor_3"),
    ]:
        new_id_rows.append([bld_key, "", "", f"gupta_city_disp_{idx_k:03d}", "0", "", "", mid, "building_construction"])
        idx_k += 1

    # Subculture-scoped sprawl/wall/gatehouse/tower rows (exact vanilla att_sub_cult_roman_east pattern!)
    for r in sprawl_id_rows:
        old_mid = r[7]
        if old_mid not in remapped_mids:
            continue
        nr = list(r)
        nr[1] = "att_cult_eastern"
        nr[2] = ""
        nr[3] = f"gupta_city_disp_{idx_k:03d}"
        nr[6] = "att_sub_cult_eastern_gupta"
        nr[7] = remapped_mids[old_mid]
        new_id_rows.append(nr)
        idx_k += 1

    # Faction-scoped rows for shared Eastern & generic buildings + sprawl fallback
    for r in es_id_rows + sprawl_id_rows:
        old_mid = r[7]
        if old_mid not in remapped_mids:
            continue
        nr = list(r)
        nr[2] = "att_fact_makran"           # FACTION-SCOPED ONLY TO GUPTA EMPIRE!
        nr[3] = f"gupta_city_disp_{idx_k:03d}"
        nr[7] = remapped_mids[old_mid]
        new_id_rows.append(nr)
        idx_k += 1

    print(f"[RMV2] Cloned {len(cloned_files)} reddish-saffron Gupta city settlement models ({len(remapped_mids)} model IDs)")

    write_tsv(
        r"db\campaign_settlement_display_building_model_ids_tables\gupta_city_model_ids.tsv",
        mid_hdr,
        "#campaign_settlement_display_building_model_ids_tables;0;db/campaign_settlement_display_building_model_ids_tables/gupta_city_model_ids",
        new_mid_rows,
    )
    write_tsv(
        r"db\campaign_settlement_display_buildings_tables\gupta_city_display_buildings.tsv",
        bld_hdr,
        "#campaign_settlement_display_buildings_tables;2;db/campaign_settlement_display_buildings_tables/gupta_city_display_buildings" + "\t" * (len(bld_hdr) - 1),
        new_bld_rows,
    )
    write_tsv(
        r"db\campaign_settlement_display_building_ids_tables\gupta_city_display_building_ids.tsv",
        ids_hdr,
        "#campaign_settlement_display_building_ids_tables;1;db/campaign_settlement_display_building_ids_tables/gupta_city_display_building_ids" + "\t" * (len(ids_hdr) - 1),
        new_id_rows,
    )

    # 5. Render BEFORE vs AFTER visual QA PNG of sassanid_diffuse vs gupta_ct_diffuse & walls!
    qa_dir = os.path.join(ROOT, "work", "previews")
    os.makedirs(qa_dir, exist_ok=True)
    raw_tmp = []
    for key, (orig_b, new_b) in qa_blobs.items():
        for tag, blob in [("orig", orig_b), ("new", new_b)]:
            w, h, bgra = decode_dxt1_mip0_to_rgba(blob)
            tp = os.path.join(qa_dir, f"_tmp_{tag}_{key}.bgra")
            open(tp, "wb").write(bgra)
            raw_tmp.append((f"{tag}_{key}", tp, w, h))

    ps_qa = rf"""
Add-Type -AssemblyName System.Drawing
$sheet = New-Object System.Drawing.Bitmap(920, 560, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(255, 28, 30, 36))
$font = New-Object System.Drawing.Font("Segoe UI", 11, [System.Drawing.FontStyle]::Bold)
function Load-Bgra($p, $w, $h) {{
    $bytes = [IO.File]::ReadAllBytes($p)
    $b = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $rect = New-Object System.Drawing.Rectangle(0, 0, $w, $h)
    $bd = $b.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::WriteOnly, $b.PixelFormat)
    [Runtime.InteropServices.Marshal]::Copy($bytes, 0, $bd.Scan0, $bytes.Length)
    $b.UnlockBits($bd)
    return $b
}}
$b1 = Load-Bgra '{qa_dir}\_tmp_orig_gupta_ct_diffuse.dds.bgra' 128 1024
$b2 = Load-Bgra '{qa_dir}\_tmp_new_gupta_ct_diffuse.dds.bgra' 128 1024
$b3 = Load-Bgra '{qa_dir}\_tmp_orig_gupta_ct_walls_diffuse.dds.bgra' 1024 1024
$b4 = Load-Bgra '{qa_dir}\_tmp_new_gupta_ct_walls_diffuse.dds.bgra' 1024 1024
$g.DrawString("BEFORE: Sassanid Roof/City", $font, [System.Drawing.Brushes]::SkyBlue, 12, 8)
$g.DrawImage($b1, 12, 34, 96, 512)
$g.DrawString("AFTER: Gupta Saffron", $font, [System.Drawing.Brushes]::Orange, 126, 8)
$g.DrawImage($b2, 126, 34, 96, 512)
$g.DrawString("BEFORE: Sassanid Walls", $font, [System.Drawing.Brushes]::SkyBlue, 250, 8)
$g.DrawImage($b3, 250, 34, 320, 320)
$g.DrawString("AFTER: Gupta Saffron Walls", $font, [System.Drawing.Brushes]::Orange, 586, 8)
$g.DrawImage($b4, 586, 34, 320, 320)
$g.Dispose()
$sheet.Save('{qa_dir}\gupta_city_textures_qa.png', [System.Drawing.Imaging.ImageFormat]::Png)
$b1.Dispose(); $b2.Dispose(); $b3.Dispose(); $b4.Dispose(); $sheet.Dispose()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_qa], check=True)
    for _, tp, _, _ in raw_tmp:
        if os.path.exists(tp): os.remove(tp)
    print(f"[QA  ] Saved work\\previews\\gupta_city_textures_qa.png!")


if __name__ == "__main__":
    main()
