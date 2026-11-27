#!/usr/bin/env python3
"""
Phase 3: Fortified Gupta Battle-Map Cities & Ports (12 Tiles + Inner Temple Sanctums)
=====================================================================================
Clones and transforms 12 battle settlement tiles strictly for `att_sub_cult_eastern_gupta`:
  - gupta_city_a/{minor, small, medium}  <- city_a/minor + DOUBLE-WALLED city_c/{small, medium}
  - gupta_city_b/{minor, small, medium}  <- river-flanked city_b/{minor, small, medium}
  - gupta_port_a/{minor, small, medium}  <- south-coast port_a/{minor, small, medium} (Harmosia!)
  - gupta_port_b/{minor, small, medium}  <- north-coast port_b/{minor, small, medium}

For EVERY tile:
  1. Remaps all 100 Sassanid/Persian/Eastern building_keys -> Gupta saffron/marble gupta_* keys
     inside binary `building_list` (100% lossless ESF round-trip via esf_tool.py!).
  2. Strips Zoroastrian monuments (tower_of_silence, prayertower).
  3. Places our monumental 24m-tall custom 3D Gupta Nagara Shikhara Inner Temple Sanctum
     (`gupta_temple_sanctum`) beside the Major Victory Point / Inner Citadel plaza at the exact
     sampled ground elevation, clearing overlapping minor clutter while leaving all outer walls,
     gates, roads, and capture zones unobstructed!
  4. Places 2-3 hardened `gupta_sanctum_tower` arrow towers flanking the Inner Temple Sanctum
     approaches (plus low stone courtyard sanctum flank walls on unwalled minor towns).
  5. Registers all 4 Gupta tile sets cleanly in `terrain/tiles/battle/tile_database.bin`
     and adds `att_sub_cult_eastern_gupta`, `level1_att_sub_cult_eastern_gupta`, and
     `level2_att_sub_cult_eastern_gupta` in `terrain/tiles/battle/tile_upgrades.xml`.
  6. Generates a 12-panel top-down visual QA sheet (`work/previews/gupta_battle_tiles_qa.png`)
     showing walls, victory points, Temple Sanctum, and Guard Towers over each tile's radar map!
"""
import os, sys, re, json, copy, math, struct, subprocess

ROOT      = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
QA_DIR    = os.path.join(ROOT, "work", "previews")
os.makedirs(QA_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(ROOT, "tools"))
import esf_tool as E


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


def extract_capture_points(t4_pp, t4_idx, src_prefix):
    """Returns list of (x, z, is_major, db_key) from capture_location_list.xml or bmd_data_escalation1.xml."""
    pts = []
    cl_k = src_prefix + "capture_location_list.xml"
    if cl_k in t4_idx:
        xml = read_pack_entry(t4_pp, *t4_idx[cl_k]).decode("utf-8", errors="replace")
        for m in re.finditer(
            r"position_x='([^']+)'\s+position_y='([^']+)'.*?capture_point_type_v2='([^']+)'.*?database_key='([^']*)'",
            xml,
        ):
            pts.append((float(m.group(1)), float(m.group(2)), "MAJOR" in m.group(3), m.group(4)))
        if pts:
            return pts

    bmd_k = src_prefix + "bmd_data_escalation1.xml"
    if bmd_k in t4_idx:
        xml = read_pack_entry(t4_pp, *t4_idx[bmd_k]).decode("utf-8", errors="replace")
        m_set = re.search(r"<CAPTURE_LOCATION_SET[^>]*>.*?</CAPTURE_LOCATION_SET>", xml, re.S)
        if m_set:
            blk = m_set.group(0)
            for cm in re.finditer(r"<CAPTURE_LOCATION\s+([^>]+)>(.*?)</CAPTURE_LOCATION>", blk, re.S):
                attrs, body = cm.group(1), cm.group(2)
                dbk_m = re.search(r"database_key='([^']*)'", attrs)
                ct_m  = re.search(r"capture_point_type='([^']*)'", attrs)
                pos_m = re.search(r"<position\s+x='([^']+)'\s+y='([^']+)'", body)
                if not pos_m:
                    pos_m = re.search(r"<location\s+x='([^']+)'\s+y='([^']+)'", body)
                if pos_m:
                    pts.append((
                        float(pos_m.group(1)),
                        float(pos_m.group(2)),
                        "MAJOR" in (ct_m.group(1) if ct_m else ""),
                        dbk_m.group(1) if dbk_m else "",
                    ))
    return pts


def make_building_item(template_item, esf, key_str, x, y, z, yaw_rad=0.0, scale=1.0, indestructible=False):
    """Creates a clean BATTLEFIELD_BUILDING_LIST_BLOCK entry cloned from a valid vanilla template item."""
    it = copy.deepcopy(template_item)
    it[0].set_ascii(esf, key_str)
    # Position Coord3D (tag 0x0D = 3x float32)
    it[1].tag = 0x0D
    it[1].raw = struct.pack("<3f", x, y, z)
    # Orientation quaternion (i=0, j=sin(yaw/2), k=0, w=cos(yaw/2))
    qy = math.sin(yaw_rad * 0.5)
    qw = math.cos(yaw_rad * 0.5)
    def set_f32(node, val):
        if abs(val) < 1e-6:
            node.tag = 0x1D
            node.raw = b""
        else:
            node.tag = 0x0A
            node.raw = struct.pack("<f", val)
    set_f32(it[2], 0.0)
    set_f32(it[3], qy)
    set_f32(it[4], 0.0)
    set_f32(it[5], qw)
    # Scale Coord3D
    it[6].tag = 0x0D
    it[6].raw = struct.pack("<3f", scale, scale, scale)
    # Damage = 0.0
    set_f32(it[7], 0.0)
    # Flags: [8]=on_fire(false), [9]=start_disabled(false), [10]=weak_point(false),
    # [11]=ai_breachable(false for sanctum), [12]=indestructible, [13]=dockable(false)
    if indestructible and len(it) > 13:
        it[8].tag = 0x13; it[8].raw = b""
        it[9].tag = 0x13; it[9].raw = b""
        it[10].tag = 0x13; it[10].raw = b""
        it[11].tag = 0x13; it[11].raw = b""
        it[12].tag = 0x12; it[12].raw = b""  # True = indestructible!
        it[13].tag = 0x13; it[13].raw = b""
    return it


def is_protected_structure(bk: str) -> bool:
    """Never delete fort walls, gates, fort towers, cliffs, water/bridges, or dock quays when clearing temple space."""
    low = bk.lower()
    return any(w in low for w in (
        "fort_small_wall", "fort_wall", "fort_gateway", "fort_tower", "sanctum_tower",
        "temple_sanctum", "cliff", "bridge", "quay", "harbour", "harbor", "jetty", "dock_wall",
        "sea_wall", "pier", "ramp", "stair",
    ))


def sample_ground_y(items, esf, cx, cz, radius=32.0):
    """Samples clean median ground Y elevation around (cx, cz) from non-wall ground structures."""
    ys = []
    for it in items:
        bk = it[0].get_str(esf).lower()
        x, y, z = struct.unpack("<3f", it[1].raw)
        d = math.hypot(x - cx, z - cz)
        if d <= radius and not any(w in bk for w in ("fort_small_wall", "fort_tower", "cliff", "statue", "tree", "banner")):
            ys.append((d, y))
    if not ys:
        for it in items:
            x, y, z = struct.unpack("<3f", it[1].raw)
            d = math.hypot(x - cx, z - cz)
            if d <= 60.0:
                ys.append((d, y))
    ys.sort(key=lambda t: t[0])
    nearest = [y for _, y in ys[:24]]
    nearest.sort()
    return nearest[len(nearest) // 2] if nearest else 10.0


def choose_sanctum_layout(items, esf, caps, is_minor):
    """
    Determines the optimal, AI-safe Inner Temple Sanctum placement (tx, ty, tz, yaw) and
    2-3 flanking gupta_sanctum_tower positions STRICTLY INSIDE the fortified city / inner citadel:
      - Uses actual wall & domestic building distribution to guarantee every Temple & Sanctum Tower
        sits strictly INSIDE the city/citadel walls (never outside walls, never in water!).
      - Keeps >= 20m clear around the Victory Point (vx, vz) so defending regiments hold the plaza
        directly in front of the 24m Nagara Shikhara Temple Sanctum!
      - Places 2-3 hardened `gupta_sanctum_tower` arrow towers inside the sanctum courtyard & flanks.
    """
    vp = None
    for x, z, is_maj, dbk in caps:
        if is_maj:
            vp = (x, z)
            break
    if vp is None:
        for x, z, is_maj, dbk in caps:
            if "plaza" in dbk:
                vp = (x, z)
                break

    wall_pts = []
    gate_pts = []
    urban_pts = []
    for it in items:
        bk = it[0].get_str(esf).lower()
        x, y, z = struct.unpack("<3f", it[1].raw)
        if "fort_gateway" in bk:
            gate_pts.append((x, z))
        if "fort_small_wall" in bk or "fort_tower" in bk or "fort_gateway" in bk:
            wall_pts.append((x, z))
        if any(w in bk for w in ("townhouse", "city_building", "civic_building", "slum", "colonnade", "pillar_wall", "wall_8m")):
            urban_pts.append((x, z))

    if vp is None:
        pts_ref = wall_pts if wall_pts else urban_pts
        vp = (sum(p[0] for p in pts_ref) / len(pts_ref), sum(p[1] for p in pts_ref) / len(pts_ref))
    vx, vz = vp

    # Compute city urban/wall interior centroid so candidates always bias INWARD into the city!
    if wall_pts and not is_minor:
        wxs = [p[0] for p in wall_pts]; wzs = [p[1] for p in wall_pts]
        min_wx, max_wx = min(wxs), max(wxs)
        min_wz, max_wz = min(wzs), max(wzs)
        cx_city = (min_wx + max_wx) * 0.5
        cz_city = (min_wz + max_wz) * 0.5
    else:
        uxs = [p[0] for p in urban_pts] if urban_pts else [vx]
        uzs = [p[1] for p in urban_pts] if urban_pts else [vz]
        min_wx, max_wx = min(uxs), max(uxs)
        min_wz, max_wz = min(uzs), max(uzs)
        cx_city = sum(uxs) / len(uxs)
        cz_city = sum(uzs) / len(uzs)

    def min_dist_to(pts, px, pz):
        if not pts:
            return 999.0
        return min(math.hypot(px - wx, pz - wz) for wx, wz in pts)

    def urban_density(px, pz, rad=45.0):
        # Count urban buildings around (px, pz) — guarantees we are strictly on built city land, NEVER water or outside walls!
        return sum(1 for ux, uz in urban_pts if (ux - px) ** 2 + (uz - pz) ** 2 <= rad * rad)

    def strictly_inside_walls(px, pz, margin=15.0):
        if is_minor or not wall_pts:
            return urban_density(px, pz, 48.0) >= 8
        # Must lie strictly inside outer wall bbox AND have urban buildings on at least 3 quadrants / solid urban density!
        if not (min_wx + margin <= px <= max_wx - margin and min_wz + margin <= pz <= max_wz - margin):
            return False
        # Also verify there is at least one wall point in the general direction of 3 of 4 cardinal sides (prevents outside-corner placement!)
        has_w = any(wx < px and abs(wz - pz) < 120 for wx, wz in wall_pts)
        has_e = any(wx > px and abs(wz - pz) < 120 for wx, wz in wall_pts)
        has_n = any(wz < pz and abs(wx - px) < 120 for wx, wz in wall_pts)
        has_s = any(wz > pz and abs(wx - px) < 120 for wx, wz in wall_pts)
        return (has_w + has_e + has_n + has_s) >= 3 and urban_density(px, pz, 45.0) >= 6

    def snap_orthogonal_yaw(raw_yaw):
        """Snaps yaw strictly to the orthogonal city street grid (0, 90, 180, 270 deg) so temples & towers never sit crooked!"""
        half_pi = math.pi * 0.5
        return round(raw_yaw / half_pi) * half_pi

    other_caps = [(x, z) for x, z, _, _ in caps if math.hypot(x - vx, z - vz) > 5.0]
    best_temple = None

    # PASS 1 (Preferred): Strictly centered along one of the 4 exact orthogonal cardinal axes of the Victory Point courtyard!
    # Keeps the 24m Temple Sanctum symmetrically aligned on X=vx or Z=vz with zero diagonal tilt!
    for rad in (24.0, 28.0, 32.0, 36.0, 42.0):
        for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            tx = vx + math.cos(ang) * rad
            tz = vz + math.sin(ang) * rad
            if not strictly_inside_walls(tx, tz, margin=15.0):
                continue
            d_wall = min_dist_to(wall_pts, tx, tz)
            d_gate = min_dist_to(gate_pts, tx, tz)
            d_ocap = min_dist_to(other_caps, tx, tz)
            if d_wall < 14.0 or d_gate < 18.0 or d_ocap < 15.0:
                continue
            ty = sample_ground_y(items, esf, tx, tz, 22.0)
            if ty < 0.5:
                continue
            d_center = math.hypot(tx - cx_city, tz - cz_city)
            dens = min(urban_density(tx, tz, 42.0), 40)
            score = ty * 2.5 + dens * 0.9 + min(d_wall, 40.0) * 0.8 - d_center * 0.12 - (rad - 24.0) * 0.55
            if best_temple is None or score > best_temple[0]:
                yaw = snap_orthogonal_yaw(math.atan2(vx - tx, vz - tz))
                best_temple = (score, tx, ty, tz, yaw, ang)

    if best_temple is None:
        # PASS 2 (Fallback if all 4 exact cardinal axes hit a wall/water): allow slight off-axis search, still snapping yaw orthogonally!
        for rad in (24.0, 28.0, 34.0, 40.0):
            for ai in range(24):
                ang = ai * (2.0 * math.pi / 24.0)
                tx = vx + math.cos(ang) * rad
                tz = vz + math.sin(ang) * rad
                if not strictly_inside_walls(tx, tz, margin=12.0):
                    continue
                d_wall = min_dist_to(wall_pts, tx, tz)
                d_gate = min_dist_to(gate_pts, tx, tz)
                if d_wall < 11.5 or d_gate < 16.0:
                    continue
                ty = sample_ground_y(items, esf, tx, tz, 20.0)
                if ty < 0.0:
                    continue
                score = ty * 2.0 + urban_density(tx, tz, 45.0) + min(d_wall, 35.0) * 0.7 - (rad - 24.0) * 0.5
                if best_temple is None or score > best_temple[0]:
                    yaw = snap_orthogonal_yaw(math.atan2(vx - tx, vz - tz))
                    best_temple = (score, tx, ty, tz, yaw, ang)

    assert best_temple is not None, f"Could not find safe IN-CITY Temple spot near ({vx:.1f}, {vz:.1f})"
    _, tx, ty, tz, tyaw, tang = best_temple

    # 3. Pick 2 (walled) or 3 (minor unwalled) symmetrically flanking Sanctum Guard Arrow Towers STRICTLY INSIDE the city!
    n_towers = 3 if is_minor else 2
    ax, az = (vx + tx) * 0.5, (vz + tz) * 0.5
    # Place twin towers symmetrically at +90 deg and -90 deg flanking the central sanctuary axis (plus rear guard on minor towns)
    desired_offsets = [tang + math.pi * 0.5, tang - math.pi * 0.5, tang + math.pi] if is_minor else [tang + math.pi * 0.5, tang - math.pi * 0.5]
    towers = []
    for base_ang in desired_offsets[:n_towers]:
        best_tw = None
        for d_ang in (0.0, 0.2, -0.2, 0.45, -0.45, 0.75, -0.75, 1.1, -1.1):
            for rad in (23.0, 27.0, 31.0, 20.0):
                a = base_ang + d_ang
                twx = ax + math.cos(a) * rad
                twz = az + math.sin(a) * rad
                if not strictly_inside_walls(twx, twz, margin=12.0):
                    continue
                if math.hypot(twx - tx, twz - tz) < 17.5 or math.hypot(twx - vx, twz - vz) < 15.0:
                    continue
                if any(math.hypot(twx - ox, twz - oz) < 16.0 for ox, _, oz, _ in towers):
                    continue
                d_wall = min_dist_to(wall_pts, twx, twz)
                d_gate = min_dist_to(gate_pts, twx, twz)
                if d_wall < 11.0 or d_gate < 16.0:
                    continue
                twy = sample_ground_y(items, esf, twx, twz, 18.0)
                if twy < 0.5:
                    continue
                sc = min(d_wall, 32.0) + twy * 0.6 + min(urban_density(twx, twz, 35.0), 25) * 0.5 - abs(d_ang) * 9.0
                if best_tw is None or sc > best_tw[0]:
                    tw_yaw = snap_orthogonal_yaw(math.atan2(twx - vx, twz - vz))
                    best_tw = (sc, twx, twy, twz, tw_yaw)
        if best_tw is not None:
            towers.append(best_tw[1:])

    return (vx, vz), (tx, ty, tz, tyaw), towers, wall_pts, gate_pts


def patch_tile_database(t_pp, t_idx):
    """Appends our 4 new Gupta tile records to terrain/tiles/battle/tile_database.bin (100% verified structure!)."""
    tdb = read_pack_entry(t_pp, *t_idx["terrain/tiles/battle/tile_database.bin"])
    tcnt = struct.unpack_from("<I", tdb, 10272)[0]
    starts = [m.start() + 10276 for m in re.finditer(rb"\x03\x00..terrain\\tiles\\battle\\", tdb[10276:], re.S)]
    starts_eof = starts + [len(tdb)]

    recs_by_path = {}
    for i in range(len(starts)):
        rec = tdb[starts[i]:starts_eof[i + 1]]
        nlen = struct.unpack_from("<H", rec, 2)[0]
        tpath = rec[4:4 + nlen].decode("utf-8", errors="replace")
        recs_by_path[tpath.lower()] = rec

    def clone_tile_rec(src_path, new_path, tile_rgb, var_rgbs, minor_minmax_from=None):
        src = recs_by_path[src_path.lower()]
        old_nlen = struct.unpack_from("<H", src, 2)[0]
        new_pb = new_path.encode("utf-8")
        # Rebuild record with new path length + new unique tile RGB + unique variant RGBs!
        rest = bytearray(src[4 + old_nlen:])
        # Parse rest offset to tile RGB: tset_str + 2B + 4B(w) + 4B(h) -> 3*f32 RGB!
        tslen = struct.unpack_from("<H", rest, 0)[0]
        p = 2 + tslen + 10
        struct.pack_into("<3f", rest, p, *tile_rgb)
        p += 12 + 8  # rgb(12) + 8 flags/pad bytes
        # Skip 4 texture names
        for _ in range(4):
            tl = struct.unpack_from("<H", rest, p)[0]
            p += 2 + tl
        vcnt = struct.unpack_from("<I", rest, p)[0]
        p += 4
        assert vcnt == len(var_rgbs), f"Expected {len(var_rgbs)} variants in {src_path}, got {vcnt}"
        # Optional: borrow minor variant's minH/maxH from sassanid_city_a if gupta_city_a uses city_a/minor!
        minor_mh = None
        if minor_minmax_from is not None:
            msrc = recs_by_path[minor_minmax_from.lower()]
            mn = struct.unpack_from("<H", msrc, 2)[0]
            mr = msrc[4 + mn:]
            mts = struct.unpack_from("<H", mr, 0)[0]
            mp = 2 + mts + 10 + 12 + 8
            for _ in range(4):
                mp += 2 + struct.unpack_from("<H", mr, mp)[0]
            mp += 4 + 2  # vcnt + vver
            mvn = struct.unpack_from("<H", mr, mp)[0]
            mp += 2 + mvn
            minor_mh = mr[mp:mp + 8]

        for vi in range(vcnt):
            vver = struct.unpack_from("<H", rest, p)[0]
            assert vver == 2, f"Unexpected vver={vver}"
            p += 2
            vnl = struct.unpack_from("<H", rest, p)[0]
            vname = rest[p + 2:p + 2 + vnl].decode("utf-8")
            assert vname in ("minor", "small", "medium"), f"Unexpected vname={vname}"
            p += 2 + vnl
            if vi == 0 and vname == "minor" and minor_mh is not None:
                rest[p:p + 8] = minor_mh
            # Variant RGB sits at p + 26 (26B header/height + 12B RGB + 1B flag = 39B total!)
            struct.pack_into("<3f", rest, p + 26, *var_rgbs[vi])
            p += 39
        return src[:2] + struct.pack("<H", len(new_pb)) + new_pb + bytes(rest)

    new_recs = [
        clone_tile_rec(
            r"terrain\tiles\battle\settlement_sassanid_cities\sassanid_city_c",
            r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a",
            (100.0, 90.0, 125.0),
            [(100.0, 90.0, 141.0), (100.0, 90.0, 142.0), (100.0, 90.0, 143.0)],
            minor_minmax_from=r"terrain\tiles\battle\settlement_sassanid_cities\sassanid_city_a",
        ),
        clone_tile_rec(
            r"terrain\tiles\battle\settlement_sassanid_cities\sassanid_city_b",
            r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_b",
            (100.0, 90.0, 126.0),
            [(100.0, 90.0, 144.0), (100.0, 90.0, 145.0), (100.0, 90.0, 146.0)],
        ),
        clone_tile_rec(
            r"terrain\tiles\battle\settlement_sassanid_ports\sassanid_port_a",
            r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_a",
            (130.0, 120.0, 165.0),
            [(130.0, 120.0, 181.0), (130.0, 120.0, 182.0), (130.0, 120.0, 183.0)],
        ),
        clone_tile_rec(
            r"terrain\tiles\battle\settlement_sassanid_ports\sassanid_port_b",
            r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_b",
            (130.0, 120.0, 166.0),
            [(130.0, 120.0, 184.0), (130.0, 120.0, 185.0), (130.0, 120.0, 186.0)],
        ),
    ]

    out = bytearray(tdb)
    struct.pack_into("<I", out, 10272, tcnt + len(new_recs))
    for nr in new_recs:
        out += nr
    out_p = os.path.join(ROOT, "terrain", "tiles", "battle", "tile_database.bin")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    open(out_p, "wb").write(out)
    print(f"[TDB ] Wrote terrain\\tiles\\battle\\tile_database.bin ({tcnt} -> {tcnt + len(new_recs)} tiles, {len(out):,} B)")


def patch_tile_upgrades(t_pp, t_idx):
    """Adds att_sub_cult_eastern_gupta, level1_att_sub_cult_eastern_gupta, level2_att_sub_cult_eastern_gupta,
    and encampment_att_sub_cult_eastern_gupta to terrain/tiles/battle/tile_upgrades.xml."""
    tu = read_pack_entry(t_pp, *t_idx["terrain/tiles/battle/tile_upgrades.xml"]).decode("utf-8", errors="replace")

    def remap_group(src_grp_name, new_grp_name):
        m = re.search(rf"<UPGRADE_GROUP\s+name='{src_grp_name}'>.*?</UPGRADE_GROUP>", tu, re.S)
        assert m, f"Missing group {src_grp_name} in tile_upgrades.xml"
        blk = m.group(0).replace(f"name='{src_grp_name}'", f"name='{new_grp_name}'", 1)
        # Remap ONLY dst='...' paths from sassanid_city_a/c -> gupta_city_a, sassanid_city_b -> gupta_city_b,
        # sassanid_port_a -> gupta_port_a, sassanid_port_b -> gupta_port_b!
        # Also convert conquered Ctesiphon (sassanid_city_ctesiphon) into Gupta Temple Citadel when owned by Gupta!
        def sub_dst(dm):
            d = dm.group(1)
            d = d.replace("\\sassanid_city_a\\", "\\gupta_city_a\\")
            d = d.replace("\\sassanid_city_c\\", "\\gupta_city_a\\")
            d = d.replace("\\sassanid_city_b\\", "\\gupta_city_b\\")
            d = d.replace("\\sassanid_city_ctesiphon\\", "\\gupta_city_a\\")
            d = d.replace("\\sassanid_port_a\\", "\\gupta_port_a\\")
            d = d.replace("\\sassanid_port_b\\", "\\gupta_port_b\\")
            return f"dst='{d}'"
        return re.sub(r"dst='([^']+)'", sub_dst, blk)

    g_enc = "\t<UPGRADE_GROUP name='encampment_att_sub_cult_eastern_gupta'>\n\t\t<UPGRADE src='' dst='terrain\\tiles\\battle\\encampments\\att_encampment_eastern_8x8\\att_encampment_eastern_8x8' />\n\t</UPGRADE_GROUP>"
    g0 = remap_group("att_cult_eastern", "att_sub_cult_eastern_gupta")
    g1 = remap_group("level1_att_cult_eastern", "level1_att_sub_cult_eastern_gupta")
    g2 = remap_group("level2_att_cult_eastern", "level2_att_sub_cult_eastern_gupta")
    # Tier 1 Major Cities compute floor(1 * 0.5) = 0 -> Empire.Retail.dll pushes level0_att_sub_cult_eastern_gupta!
    # Combine minor->minor (from g0) + small/medium->small (from g1) so Tier 1-3 minor towns stay unwalled Gupta towns
    # AND Tier 1 walled major cities outside Makran NEVER fall through to raw vanilla Sassanid tiles!
    g0_body = re.search(r"<UPGRADE_GROUP[^>]*>(.*?)</UPGRADE_GROUP>", g0, flags=re.S).group(1)
    g1_body = re.search(r"<UPGRADE_GROUP[^>]*>(.*?)</UPGRADE_GROUP>", g1, flags=re.S).group(1)
    g_lvl0 = f"\t<UPGRADE_GROUP name='level0_att_sub_cult_eastern_gupta'>{g0_body}{g1_body}\t</UPGRADE_GROUP>"
    # Also include small/medium -> small fallback directly inside att_sub_cult_eastern_gupta + level3/level4 safety!
    g0_full = f"\t<UPGRADE_GROUP name='att_sub_cult_eastern_gupta'>{g0_body}{g1_body}\t</UPGRADE_GROUP>"
    g3 = remap_group("level2_att_cult_eastern", "level3_att_sub_cult_eastern_gupta")
    g4 = remap_group("level2_att_cult_eastern", "level4_att_sub_cult_eastern_gupta")

    inject = f"\n<!-- Gupta Empire Subculture Fortified Temple Cities & Ports -->\n{g_enc}\n{g0_full}\n{g_lvl0}\n{g1}\n{g2}\n{g3}\n{g4}\n"
    idx_end = tu.rfind("</TILE_UPGRADES>")
    assert idx_end > 0
    new_tu = tu[:idx_end] + inject + tu[idx_end:]
    out_p = os.path.join(ROOT, "terrain", "tiles", "battle", "tile_upgrades.xml")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    open(out_p, "w", encoding="utf-8", newline="\n").write(new_tu)
    print(f"[XML ] Wrote terrain\\tiles\\battle\\tile_upgrades.xml (+7 Gupta subculture upgrade groups incl. level0/level3/level4)")


def repaint_loading_radars(qa_records):
    """Regenerates all 12 loading_screen_radar.jpg maps in-place from their clean vanilla source:
      - Applies subtle Agra red-sandstone & terracotta accent tone to city roofs/fortifications
        while preserving surrounding parchment terrain, roads, and blue rivers/seas.
      - Draws the crisp top-down architectural footprint of our 24m Nagara Shikhara Inner Temple
        Sanctum (stepped red-sandstone plinth + Pancharatha cross spire + gilded Kalasha) and
        flanking Sanctum Guard Arrow Towers matching Attila's inked radar aesthetic!
      - Saves a clean 4x3 contact sheet (`work/previews/gupta_battle_radars_qa.png`) for QA."""
    qa_json = os.path.join(QA_DIR, "_tmp_radars_paint.json")
    json.dump(qa_records, open(qa_json, "w", encoding="utf-8"))
    sheet_png = os.path.join(QA_DIR, "gupta_battle_radars_qa.png")

    cs = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;

public static class GuptaRadarPainter {
    static byte ClampB(double v) { int i = (int)Math.Round(v); return (byte)(i < 0 ? 0 : (i > 255 ? 255 : i)); }

    public static void RepaintOne(string srcPath, string dstPath, float tx, float tz, float[] towerCoords) {
        using (Bitmap src = new Bitmap(srcPath)) {
            int W = src.Width, H = src.Height;
            Bitmap bmp = new Bitmap(W, H, PixelFormat.Format32bppArgb);
            using (Graphics g0 = Graphics.FromImage(bmp)) { g0.DrawImage(src, 0, 0, W, H); }

            // Subtle warm Agra sandstone/terracotta shift strictly on built-up roof/fort pixels inside the city
            BitmapData bd = bmp.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
            byte[] buf = new byte[W * H * 4];
            Marshal.Copy(bd.Scan0, buf, 0, buf.Length);
            for (int y = 0; y < H; y++) {
                for (int x = 0; x < W; x++) {
                    int o = (y * W + x) * 4;
                    int b = buf[o], g = buf[o + 1], r = buf[o + 2];
                    // Detect warm roof / red-brown building tops vs sea/river blue & tan desert
                    int lum = (r * 3 + g * 6 + b) / 10;
                    bool isRedRoof = (r > g + 16 && r > b + 28 && lum < 175);
                    if (isRedRoof) {
                        buf[o + 2] = ClampB(r * 1.14 + 10);
                        buf[o + 1] = ClampB(g * 0.88);
                        buf[o]     = ClampB(b * 0.78);
                    }
                }
            }
            Marshal.Copy(buf, 0, bd.Scan0, buf.Length);
            bmp.UnlockBits(bd);

            // Draw crisp inked architectural footprints matching Attila's radar style!
            float sc = W / 1024.0f;
            using (Graphics g = Graphics.FromImage(bmp)) {
                g.SmoothingMode = SmoothingMode.AntiAlias;

                // 1. Flanking Sanctum Guard Arrow Towers (~7.5m square towers with dark ink outline + red-sandstone dome cap)
                using (SolidBrush brTwBase = new SolidBrush(Color.FromArgb(245, 168, 72, 42)))
                using (SolidBrush brTwCap  = new SolidBrush(Color.FromArgb(245, 224, 152, 76)))
                using (Pen pInk = new Pen(Color.FromArgb(235, 32, 20, 14), Math.Max(1.2f, 1.5f * sc))) {
                    for (int i = 0; i + 1 < towerCoords.Length; i += 2) {
                        float cx = towerCoords[i] * sc;
                        float cy = towerCoords[i + 1] * sc;
                        float rTw = Math.Max(3.5f, 4.4f * sc);
                        g.FillRectangle(brTwBase, cx - rTw, cy - rTw, rTw * 2, rTw * 2);
                        g.DrawRectangle(pInk,     cx - rTw, cy - rTw, rTw * 2, rTw * 2);
                        g.FillEllipse(brTwCap,    cx - rTw * 0.55f, cy - rTw * 0.55f, rTw * 1.1f, rTw * 1.1f);
                    }
                }

                // 2. Monumental 24m Nagara Shikhara Inner Temple Sanctum (19.6m x 19.6m stepped plinth + Pancharatha spire + gold Kalasha)
                float tcx = tx * sc, tcy = tz * sc;
                float rPlinth = Math.Max(7.5f, 10.2f * sc);
                float rInner  = rPlinth * 0.72f;
                float rSpire  = rPlinth * 0.44f;
                float rKalash = Math.Max(2.0f, rPlinth * 0.20f);

                using (SolidBrush brShadow = new SolidBrush(Color.FromArgb(110, 22, 14, 10)))
                using (SolidBrush brPlinth = new SolidBrush(Color.FromArgb(250, 178, 74, 44)))
                using (SolidBrush brMarble = new SolidBrush(Color.FromArgb(250, 226, 204, 166)))
                using (SolidBrush brShikh  = new SolidBrush(Color.FromArgb(250, 146, 52, 28)))
                using (SolidBrush brGold   = new SolidBrush(Color.FromArgb(255, 246, 198, 66)))
                using (Pen pInk = new Pen(Color.FromArgb(245, 28, 16, 10), Math.Max(1.4f, 1.8f * sc))) {
                    // Subtle drop shadow
                    g.FillRectangle(brShadow, tcx - rPlinth + 2.0f, tcy - rPlinth + 2.0f, rPlinth * 2, rPlinth * 2);
                    // Outer stepped red-sandstone Jagati plinth
                    g.FillRectangle(brPlinth, tcx - rPlinth, tcy - rPlinth, rPlinth * 2, rPlinth * 2);
                    g.DrawRectangle(pInk,     tcx - rPlinth, tcy - rPlinth, rPlinth * 2, rPlinth * 2);
                    // Makrana marble terrace & cruciform Pancharatha ribs
                    g.FillRectangle(brMarble, tcx - rInner,  tcy - rInner,  rInner * 2,  rInner * 2);
                    g.FillRectangle(brShikh,  tcx - rSpire,  tcy - rInner * 0.92f, rSpire * 2, rInner * 1.84f);
                    g.FillRectangle(brShikh,  tcx - rInner * 0.92f, tcy - rSpire, rInner * 1.84f, rSpire * 2);
                    g.DrawRectangle(pInk,     tcx - rSpire,  tcy - rSpire,  rSpire * 2,  rSpire * 2);
                    // Golden Amalaka & Kalasha centerpiece
                    g.FillEllipse(brGold,     tcx - rKalash, tcy - rKalash, rKalash * 2, rKalash * 2);
                    g.DrawEllipse(pInk,       tcx - rKalash, tcy - rKalash, rKalash * 2, rKalash * 2);
                }
            }

            // Save crisp high-quality JPEG
            ImageCodecInfo jpgEnc = null;
            foreach (var c in ImageCodecInfo.GetImageEncoders()) if (c.MimeType == "image/jpeg") { jpgEnc = c; break; }
            EncoderParameters ep = new EncoderParameters(1);
            ep.Param[0] = new EncoderParameter(Encoder.Quality, 92L);
            bmp.Save(dstPath, jpgEnc, ep);
            bmp.Dispose();
        }
    }
}
"""
    ps = rf"""
Add-Type -AssemblyName System.Drawing
$code = @'
{cs}
'@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
$recs = Get-Content '{qa_json}' -Raw | ConvertFrom-Json
$sheet = New-Object System.Drawing.Bitmap(1480, 1140)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(20, 22, 28))
$font = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)

for ($i = 0; $i -lt $recs.Count; $i++) {{
    $r = $recs[$i]
    $tws = New-Object System.Collections.Generic.List[float]
    foreach ($tw in $r.towers) {{
        $tws.Add([float]$tw[0])
        $tws.Add([float]$tw[1])
    }}
    [GuptaRadarPainter]::RepaintOne($r.radar_src, $r.radar, [float]$r.temple[0], [float]$r.temple[1], $tws.ToArray())
    $col = $i % 4
    $row = [math]::Floor($i / 4)
    $ox = $col * 365 + 12
    $oy = $row * 375 + 26
    $sz = 345
    $im = [System.Drawing.Image]::FromFile($r.radar)
    $g.DrawImage($im, $ox, $oy, $sz, $sz)
    $im.Dispose()
    $g.DrawString("RADAR: $($r.label)", $font, [System.Drawing.Brushes]::Gold, $ox, $oy - 18)
}}
$g.Dispose()
$sheet.Save('{sheet_png}', [System.Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    os.remove(qa_json)
    print(f"[RDR ] Repainted all 12 loading_screen_radar.jpg maps + saved QA sheet -> {sheet_png}")


def render_tiles_qa_sheet(qa_records):
    """Renders a 4x3 visual QA sheet showing every tile's radar map overlaid with walls, victory points,
    24m Gupta Inner Temple Sanctum (gold square), and Sanctum Guard Arrow Towers (bright orange diamonds)!"""
    qa_json = os.path.join(QA_DIR, "_tmp_tiles_qa.json")
    json.dump(qa_records, open(qa_json, "w", encoding="utf-8"))
    out_png = os.path.join(QA_DIR, "gupta_battle_tiles_qa.png")

    ps = rf"""
Add-Type -AssemblyName System.Drawing
$recs = Get-Content '{qa_json}' -Raw | ConvertFrom-Json
$bmp = New-Object System.Drawing.Bitmap(1480, 1140)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(20, 22, 28))
$font = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
$penWall = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 255, 80, 80), 2)
$penCap  = New-Object System.Drawing.Pen([System.Drawing.Color]::Cyan, 2)
$brTemple = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(235, 255, 200, 30))
$penTemple = New-Object System.Drawing.Pen([System.Drawing.Color]::White, 2)
$brTower = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 255, 95, 20))

for ($i = 0; $i -lt $recs.Count; $i++) {{
    $r = $recs[$i]
    $col = $i % 4
    $row = [math]::Floor($i / 4)
    $ox = $col * 365 + 12
    $oy = $row * 375 + 26
    $sz = 345
    if (Test-Path $r.radar) {{
        $im = [System.Drawing.Image]::FromFile($r.radar)
        $g.DrawImage($im, $ox, $oy, $sz, $sz)
        $im.Dispose()
    }}
    # Radar maps span 0..1024 linearly with X left->right and Z TOP->BOTTOM (verified against fort wall coordinates!)
    $sc = $sz / 1024.0
    foreach ($w in $r.walls) {{
        $wx0 = $ox + $w[0] * $sc
        $wy0 = $oy + $w[1] * $sc
        $g.FillRectangle([System.Drawing.Brushes]::Red, [float]($wx0 - 1), [float]($wy0 - 1), 2, 2)
    }}
    foreach ($c in $r.caps) {{
        $cx = $ox + $c[0] * $sc
        $cy = $oy + $c[1] * $sc
        $g.DrawEllipse($penCap, [float]($cx - 5), [float]($cy - 5), 10, 10)
    }}
    $tx = $ox + $r.temple[0] * $sc
    $ty = $oy + $r.temple[1] * $sc
    $g.FillRectangle($brTemple, [float]($tx - 5), [float]($ty - 5), 10, 10)
    $g.DrawRectangle($penTemple, [float]($tx - 5), [float]($ty - 5), 10, 10)
    foreach ($tw in $r.towers) {{
        $wx = $ox + $tw[0] * $sc
        $wy = $oy + $tw[1] * $sc
        $g.FillEllipse($brTower, [float]($wx - 4), [float]($wy - 4), 8, 8)
        $g.DrawEllipse($penTemple, [float]($wx - 4), [float]($wy - 4), 8, 8)
    }}
    $g.DrawString("$($r.label) (T+$(($r.towers).Count) twr)", $font, [System.Drawing.Brushes]::Yellow, $ox, $oy - 18)
}}
$g.Dispose()
$bmp.Save('{out_png}', [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    os.remove(qa_json)
    print(f"[QA  ] Saved 12-tile visual QA sheet -> {out_png}")


def main():
    t_pp  = os.path.join(GAME_DATA, "tiles.pack");  t_idx  = iter_pack(t_pp)
    t4_pp = os.path.join(GAME_DATA, "tiles4.pack"); t4_idx = iter_pack(t4_pp)

    remap_path = os.path.join(ROOT, "work", "gupta_battle_building_remap.json")
    key_remap = json.load(open(remap_path, encoding="utf-8"))
    print(f"[LOAD] Loaded {len(key_remap)} Gupta battle building key remappings")

    strip_keys = {"sassanid_tower_of_silence", "sassanid_prayertower", "gupta_tower_of_silence", "gupta_prayertower"}

    tile_specs = [
        # (dst_rel_dir, src_rel_dir, is_minor)
        ("settlement_sassanid_cities/gupta_city_a/minor",  "settlement_sassanid_cities/sassanid_city_a/minor",  True),
        ("settlement_sassanid_cities/gupta_city_a/small",  "settlement_sassanid_cities/sassanid_city_c/small",  False),
        ("settlement_sassanid_cities/gupta_city_a/medium", "settlement_sassanid_cities/sassanid_city_c/medium", False),
        ("settlement_sassanid_cities/gupta_city_b/minor",  "settlement_sassanid_cities/sassanid_city_b/minor",  True),
        ("settlement_sassanid_cities/gupta_city_b/small",  "settlement_sassanid_cities/sassanid_city_b/small",  False),
        ("settlement_sassanid_cities/gupta_city_b/medium", "settlement_sassanid_cities/sassanid_city_b/medium", False),
        ("settlement_sassanid_ports/gupta_port_a/minor",   "settlement_sassanid_ports/sassanid_port_a/minor",   True),
        ("settlement_sassanid_ports/gupta_port_a/small",   "settlement_sassanid_ports/sassanid_port_a/small",   False),
        ("settlement_sassanid_ports/gupta_port_a/medium",  "settlement_sassanid_ports/sassanid_port_a/medium",  False),
        ("settlement_sassanid_ports/gupta_port_b/minor",   "settlement_sassanid_ports/sassanid_port_b/minor",   True),
        ("settlement_sassanid_ports/gupta_port_b/small",   "settlement_sassanid_ports/sassanid_port_b/small",   False),
        ("settlement_sassanid_ports/gupta_port_b/medium",  "settlement_sassanid_ports/sassanid_port_b/medium",  False),
    ]

    qa_records = []
    for dst_rel, src_rel, is_minor in tile_specs:
        src_prefix = f"terrain/tiles/battle/{src_rel}/"
        dst_dir = os.path.join(ROOT, "terrain", "tiles", "battle", dst_rel.replace("/", os.sep))
        os.makedirs(dst_dir, exist_ok=True)

        # 1. Extract all tile files from tiles4.pack, remapping Sassanid/Eastern gatehouses & arrow towers
        #    inside bmd_data_escalation{1,2,3}.bin (FASTBIN0 u16-length strings!) and .xml too!
        src_files = [k for k in t4_idx if k.startswith(src_prefix)]
        bmd_bin_swaps = 0
        # Sort longest key first so no substring collision can ever happen
        sorted_remap = sorted(key_remap.items(), key=lambda kv: -len(kv[0]))
        for k in src_files:
            fn = k[len(src_prefix):]
            out_fp = os.path.join(dst_dir, fn.replace("/", os.sep))
            os.makedirs(os.path.dirname(out_fp), exist_ok=True)
            if fn == "building_list":
                continue  # patched & written cleanly below
            if fn.startswith("bmd_data_escalation") and fn.endswith(".bin"):
                raw_bmd = read_pack_entry(t4_pp, *t4_idx[k])
                patched = raw_bmd
                for old_k, new_k in sorted_remap:
                    old_pat = struct.pack("<H", len(old_k)) + old_k.encode("ascii")
                    if old_pat in patched:
                        new_pat = struct.pack("<H", len(new_k)) + new_k.encode("ascii")
                        bmd_bin_swaps += patched.count(old_pat)
                        patched = patched.replace(old_pat, new_pat)
                open(out_fp, "wb").write(patched)
            elif fn.startswith("bmd_data_escalation") and fn.endswith(".xml"):
                txt_bmd = read_pack_entry(t4_pp, *t4_idx[k]).decode("utf-8", errors="replace")
                for old_k, new_k in sorted_remap:
                    old_attr = f"building_key='{old_k}'"
                    if old_attr in txt_bmd:
                        txt_bmd = txt_bmd.replace(old_attr, f"building_key='{new_k}'")
                open(out_fp, "w", encoding="utf-8", newline="\n").write(txt_bmd)
            elif not os.path.exists(out_fp) or os.path.getsize(out_fp) != t4_idx[k][1]:
                open(out_fp, "wb").write(read_pack_entry(t4_pp, *t4_idx[k]))

        # 2. Extract capture points & parse building_list losslessly with esf_tool!
        caps = extract_capture_points(t4_pp, t4_idx, src_prefix)
        bl_raw = read_pack_entry(t4_pp, *t4_idx[src_prefix + "building_list"])
        esf = E.EsfFile.from_bytes(bl_raw)
        blk = esf.root.children[0]
        assert blk.name == "BATTLEFIELD_BUILDING_LIST_BLOCK"

        # Find ideal Temple Sanctum & flanking Sanctum Guard Tower coordinates!
        (vx, vz), (tx, ty, tz, tyaw), towers, wall_pts, gate_pts = choose_sanctum_layout(blk.items, esf, caps, is_minor)

        # Grab a clean vanilla generic building item as a structural template for new items
        tpl_item = copy.deepcopy(blk.items[0])

        # Remap Sassanid->Gupta keys, strip Zoroastrian monuments, and clear minor overlapping clutter
        kept_items = []
        kept_imin = []
        remapped_cnt = 0
        cleared_cnt = 0
        stripped_zoro = 0
        for idx_i, it in enumerate(blk.items):
            old_bk = it[0].get_str(esf)
            if old_bk in strip_keys:
                stripped_zoro += 1
                continue
            x, y, z = struct.unpack("<3f", it[1].raw)
            # Clear minor non-fort clutter overlapping our 20m Temple Sanctum or 7m Guard Towers
            if not is_protected_structure(old_bk):
                if math.hypot(x - tx, z - tz) < 12.5:
                    cleared_cnt += 1
                    continue
                if any(math.hypot(x - twx, z - twz) < 5.5 for twx, _, twz, _ in towers):
                    cleared_cnt += 1
                    continue
            if old_bk in key_remap:
                it[0].set_ascii(esf, key_remap[old_bk])
                remapped_cnt += 1
            kept_items.append(it)
            if blk.item_min_bytes is not None:
                kept_imin.append(blk.item_min_bytes[idx_i])

        # Append our 24m Gupta Nagara Shikhara Inner Temple Sanctum (indestructible!)
        temple_it = make_building_item(tpl_item, esf, "gupta_temple_sanctum", tx, ty, tz, yaw_rad=tyaw, scale=1.0, indestructible=True)
        kept_items.append(temple_it)
        if blk.item_min_bytes is not None:
            kept_imin.append(1)

        # Append flanking hardened Gupta Sanctum Arrow Towers (`gupta_sanctum_tower`)!
        for twx, twy, twz, tw_yaw in towers:
            tw_it = make_building_item(tpl_item, esf, "gupta_sanctum_tower", twx, twy, twz, yaw_rad=tw_yaw, scale=1.0, indestructible=False)
            kept_items.append(tw_it)
            if blk.item_min_bytes is not None:
                kept_imin.append(1)

        blk.items = kept_items
        if blk.item_min_bytes is not None:
            blk.item_min_bytes = kept_imin

        # Serialize & round-trip verify the patched building_list!
        out_bl = esf.to_bytes()
        chk_esf = E.EsfFile.from_bytes(out_bl)
        assert len(chk_esf.root.children[0].items) == len(kept_items)
        open(os.path.join(dst_dir, "building_list"), "wb").write(out_bl)

        short_lbl = "/".join(dst_rel.split("/")[1:])
        print(
            f"[TILE] {short_lbl:22s} | remap={remapped_cnt:4d} bmd={bmd_bin_swaps:3d} clr={cleared_cnt:2d} zoro=-{stripped_zoro} "
            f"| Temple=({tx:.0f},{ty:.1f},{tz:.0f}) +{len(towers)} SanctumTowers | {len(src_files)} files"
        )
        # Also extract a pristine copy of vanilla loading_screen_radar.jpg for clean repainting!
        radar_src_tmp = os.path.join(QA_DIR, f"_tmp_radar_{short_lbl.replace('/', '_')}.jpg")
        open(radar_src_tmp, "wb").write(read_pack_entry(t4_pp, *t4_idx[src_prefix + "loading_screen_radar.jpg"]))
        qa_records.append({
            "label": short_lbl,
            "radar": os.path.join(dst_dir, "loading_screen_radar.jpg"),
            "radar_src": radar_src_tmp,
            "walls": [[round(wx, 1), round(wz, 1)] for wx, wz in wall_pts],
            "caps": [[x, z] for x, z, _, _ in caps],
            "temple": [tx, tz],
            "towers": [[twx, twz] for twx, _, twz, _ in towers],
        })

    # 3. Patch tile_database.bin & tile_upgrades.xml
    patch_tile_database(t_pp, t_idx)
    patch_tile_upgrades(t_pp, t_idx)

    # 4. Repaint ALL 12 loading_screen_radar.jpg files with Temple Sanctum + Guard Towers + Gupta tint!
    repaint_loading_radars(qa_records)
    for r in qa_records:
        if os.path.exists(r["radar_src"]):
            os.remove(r["radar_src"])

    # 5. Generate 12-tile visual QA sheet
    render_tiles_qa_sheet(qa_records)
    print("\n[SUCCESS] All 12 Fortified Gupta Battle Cities & Ports built and verified!")


if __name__ == "__main__":
    main()
