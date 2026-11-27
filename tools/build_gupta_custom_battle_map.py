#!/usr/bin/env python3
"""
Fixes Custom Battle presets so selecting ANY Gupta Empire city or port preset in
Total War: Attila's Custom Battle UI immediately previews and loads our fortified
Gupta temple cities & ports (for BOTH Small='level1' and Large='level2' sizes!)
WITHOUT affecting any vanilla Sassanid Custom Battle presets or Grand Campaign cities!

How Total War: Attila Custom Battle resolves settlement presets:
  1. Custom Battle UI looks up (coord_x, coord_y) in `terrain/battles/main_attila_map/tile_map.tiles`
     to get the base battle tile at that coordinate.
  2. Custom Battle's Settlement Size dropdown ('Small' / 'Large') then applies the plain
     <UPGRADE_GROUP name='level1'> or <UPGRADE_GROUP name='level2'> from `tile_upgrades.xml`,
     overriding `campaign_battle_presets.tile_upgrade`.

Therefore this script:
  1. Extracts vanilla `terrain/battles/main_attila_map/tile_map.tiles` from `terrain.pack`,
     appends our 5 base Gupta tile paths to its string table, and remaps ONLY the 5 origin cells
     corresponding to Makran's settlements (Pura, Phra, Harmosia) + 2 non-preset coastal/river
     battle sites (Barygaza/Siraf & Sindhu River) — leaving ALL 11 vanilla Sassanid presets
     (Abarshahr, Kath, Zafar, Ctesiphon, Anacopia, Omana, Hira, Harev, Payttakaran, Meshan,
     Eudaemon) 100% untouched!
  2. Updates `terrain/tiles/battle/tile_upgrades.xml`:
     - Adds all 12 Gupta tile rules into <UPGRADE_GROUP name='level1'> & <UPGRADE_GROUP name='level2'>
       so Custom Battle Small -> gupta_*/small and Custom Battle Large -> gupta_*/medium!
     - Adds `gupta_* -> gupta_*` inside `att_sub_cult_eastern_gupta`, `level1_att_sub_cult_eastern_gupta`,
       and `level2_att_sub_cult_eastern_gupta` so Grand Campaign Gupta cities upgrade cleanly!
     - Adds `gupta_* -> <faction culture>` rules inside every non-Gupta campaign upgrade group so
       non-Gupta factions (Sassanids, Romans, Barbarians) still render their own architecture in
       Grand Campaign if they own or conquer those tiles!
"""
import os, re, struct

ROOT      = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"

W, H = 2032, 1437
GRID_BYTES = 2 * W * H * 20  # 116,799,360 bytes (2 planes x 2032 x 1437 x 20B)

# Exact origin cells verified in terrain.pack :: tile_map.tiles & locations.blm (ZERO overlap with vanilla presets!)
TILE_REMAPPINGS = [
    # (px, py, expected_old_suffix, new_gupta_tile_path, label)
    (1792, 1075, r"settlement_sassanid_cities\sassanid_city_c\small",  r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a\small", "Pura (Gupta Citadel)"),
    (1824,  958, r"settlement_sassanid_cities\sassanid_city_a\minor",  r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a\minor", "Phra (Gupta Temple Town)"),
    (1706, 1079, r"settlement_sassanid_ports\sassanid_port_a\minor",   r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_a\minor",  "Harmosia (Gupta Port A)"),
    (1613, 1081, r"settlement_sassanid_ports\sassanid_port_b\minor",   r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_b\minor",  "Barygaza Coast (Gupta Port B)"),
    (1409,  837, r"settlement_sassanid_cities\sassanid_city_b\minor",  r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_b\minor", "Sindhu River City (Gupta City B)"),
]


def extract_pack_file(pack_path, target_rel):
    target_l = target_rel.lower().replace("\\", "/")
    with open(pack_path, "rb") as f:
        assert f.read(4) == b"PFH4"
        _, _, idx_sz, fcnt, _, _ = struct.unpack("<6I", f.read(24))
        f.seek(28 + idx_sz)
        ents = []
        for _ in range(fcnt):
            sz = struct.unpack("<I", f.read(4))[0]
            nb = bytearray()
            while True:
                b = f.read(1)
                if b == b"\x00" or not b:
                    break
                nb.append(b[0])
            ents.append((nb.decode("utf-8", errors="replace"), sz))
        off = f.tell()
        for nm, sz in ents:
            if nm.lower().replace("\\", "/") == target_l:
                f.seek(off)
                return f.read(sz)
            off += sz
    raise KeyError(f"Not found in {pack_path}: {target_rel}")


def patch_tile_map_tiles():
    tp = os.path.join(GAME_DATA, "terrain.pack")
    raw = extract_pack_file(tp, "terrain/battles/main_attila_map/tile_map.tiles")
    scnt = struct.unpack_from("<I", raw, GRID_BYTES)[0]
    q = GRID_BYTES + 4
    strings = []
    for _ in range(scnt):
        ln = struct.unpack_from("<H", raw, q)[0]
        q += 2
        strings.append(raw[q:q + ln].decode("ascii"))
        q += ln
    assert q == len(raw), f"String table parse mismatch: {q} != {len(raw)}"

    buf = bytearray(raw[:GRID_BYTES])
    str_to_1idx = {s.lower(): i + 1 for i, s in enumerate(strings)}

    for px, py, exp_old, new_path, lbl in TILE_REMAPPINGS:
        cell_off = (py * W + px) * 20
        old_val = struct.unpack_from("<i", buf, cell_off)[0]
        assert 1 <= old_val <= len(strings), f"{lbl}: unexpected old tile ID {old_val}"
        old_str = strings[old_val - 1]
        assert old_str.lower().endswith(exp_old.lower()), f"{lbl}: expected '{exp_old}', got '{old_str}'"

        nl = new_path.lower()
        if nl not in str_to_1idx:
            strings.append(new_path)
            str_to_1idx[nl] = len(strings)
        new_val = str_to_1idx[nl]
        struct.pack_into("<i", buf, cell_off, new_val)
        print(f"[TMAP] ({px:4d},{py:4d}) {lbl:32s}: [{old_val}] {exp_old} -> [{new_val}] {new_path}")

    # Rebuild tail string table
    tail = bytearray(struct.pack("<I", len(strings)))
    for s in strings:
        b = s.encode("ascii")
        tail += struct.pack("<H", len(b)) + b

    out_path = os.path.join(ROOT, "terrain", "battles", "main_attila_map", "tile_map.tiles")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(buf)
        f.write(tail)
    print(f"[TMAP] Wrote {out_path} ({len(buf) + len(tail):,} B, {len(strings)} tile strings)")


def patch_tile_upgrades_xml():
    """Ensures ALL <UPGRADE_GROUP> blocks (Custom Battle level1/level2, Gupta campaign groups,
    AND non-Gupta campaign groups) cleanly recognize our 12 gupta_city_*/gupta_port_* source tiles!"""
    tu_path = os.path.join(ROOT, "terrain", "tiles", "battle", "tile_upgrades.xml")
    xml = open(tu_path, encoding="utf-8").read()

    # Strip any previously injected auto-generated Gupta src rules so this is 100% idempotent!
    xml = re.sub(r"\n\t*<!-- AUTO-GUPTA-SRC-START -->.*?<!-- AUTO-GUPTA-SRC-END -->\r?", "", xml, flags=re.S)

    def make_block(lines):
        return "\n\t\t<!-- AUTO-GUPTA-SRC-START -->\n" + "\n".join(lines) + "\n\t\t<!-- AUTO-GUPTA-SRC-END -->\n"

    # For every <UPGRADE_GROUP name='...'>...</UPGRADE_GROUP>, inspect its sassanid_city_a/b & port_a/b src rules
    # and mirror them for gupta_city_a/b & gupta_port_a/b!
    # Special case: in Custom Battle 'level1' & 'level2', keep gupta_* -> gupta_*/{small,medium}!
    # Special case: in Gupta groups, keep gupta_* -> gupta_*/{minor,small,medium}!
    def process_group(m):
        full = m.group(0)
        gname = m.group(1)
        body = m.group(2)

        if gname == "level1":
            lines = []
            for base in (
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a",
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_b",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_a",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_b",
            ):
                for sz in ("minor", "small", "medium"):
                    lines.append(f"\t\t<UPGRADE src='{base}\\{sz}' dst='{base}\\small' />")
            return full[:-len("</UPGRADE_GROUP>")] + make_block(lines) + "\t</UPGRADE_GROUP>"

        if gname == "level2":
            lines = []
            for base in (
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a",
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_b",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_a",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_b",
            ):
                for sz in ("minor", "small", "medium"):
                    lines.append(f"\t\t<UPGRADE src='{base}\\{sz}' dst='{base}\\medium' />")
            return full[:-len("</UPGRADE_GROUP>")] + make_block(lines) + "\t</UPGRADE_GROUP>"

        if gname in (
            "att_sub_cult_eastern_gupta",
            "level0_att_sub_cult_eastern_gupta",
            "level1_att_sub_cult_eastern_gupta",
            "level2_att_sub_cult_eastern_gupta",
            "level3_att_sub_cult_eastern_gupta",
            "level4_att_sub_cult_eastern_gupta",
        ):
            lines = []
            for base in (
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_a",
                r"terrain\tiles\battle\settlement_sassanid_cities\gupta_city_b",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_a",
                r"terrain\tiles\battle\settlement_sassanid_ports\gupta_port_b",
            ):
                if gname in ("att_sub_cult_eastern_gupta", "level0_att_sub_cult_eastern_gupta"):
                    lines.append(f"\t\t<UPGRADE src='{base}\\minor' dst='{base}\\minor' />")
                    lines.append(f"\t\t<UPGRADE src='{base}\\small' dst='{base}\\small' />")
                    lines.append(f"\t\t<UPGRADE src='{base}\\medium' dst='{base}\\small' />")
                elif gname == "level1_att_sub_cult_eastern_gupta":
                    # Match vanilla level1_att_cult_eastern & level1_att_sub_cult_roman_east:
                    # NO minor -> small rules here! Unwalled minor towns (T1-T3) must fall through
                    # to att_sub_cult_eastern_gupta (minor -> minor), and only get walls at T4 (level2_*).
                    lines.append(f"\t\t<UPGRADE src='{base}\\small' dst='{base}\\small' />")
                    lines.append(f"\t\t<UPGRADE src='{base}\\medium' dst='{base}\\small' />")
                else:
                    lines.append(f"\t\t<UPGRADE src='{base}\\minor' dst='{base}\\small' />")
                    lines.append(f"\t\t<UPGRADE src='{base}\\small' dst='{base}\\medium' />")
                    lines.append(f"\t\t<UPGRADE src='{base}\\medium' dst='{base}\\medium' />")
            return full[:-len("</UPGRADE_GROUP>")] + make_block(lines) + "\t</UPGRADE_GROUP>"

        # All OTHER settlement campaign upgrade groups (Sassanid/Eastern, Barbarian, Roman, East Roman, etc.):
        # Duplicate every sassanid_city_a/b and sassanid_port_a/b src rule as gupta_city_a/b and gupta_port_a/b -> same dst!
        extra = []
        for um in re.finditer(r"<UPGRADE\s+src='([^']+)'\s+dst='([^']+)'\s*/>", body):
            src, dst = um.group(1), um.group(2)
            nsrc = None
            if r"settlement_sassanid_cities\sassanid_city_a\\"[:-1] in src:
                nsrc = src.replace(r"sassanid_city_a", r"gupta_city_a")
            elif r"settlement_sassanid_cities\sassanid_city_b\\"[:-1] in src:
                nsrc = src.replace(r"sassanid_city_b", r"gupta_city_b")
            elif r"settlement_sassanid_ports\sassanid_port_a\\"[:-1] in src:
                nsrc = src.replace(r"sassanid_port_a", r"gupta_port_a")
            elif r"settlement_sassanid_ports\sassanid_port_b\\"[:-1] in src:
                nsrc = src.replace(r"sassanid_port_b", r"gupta_port_b")
            if nsrc:
                extra.append(f"\t\t<UPGRADE src='{nsrc}' dst='{dst}' />")
        if extra:
            return full[:-len("</UPGRADE_GROUP>")] + make_block(extra) + "\t</UPGRADE_GROUP>"
        return full

    new_xml, n_groups = re.subn(
        r"<UPGRADE_GROUP\s+name='([^']+)'[^>]*>(.*?)</UPGRADE_GROUP>",
        process_group,
        xml,
        flags=re.S,
    )
    open(tu_path, "w", encoding="utf-8", newline="\r\n").write(new_xml)
    print(f"[UPGR] Updated {tu_path} across {n_groups} UPGRADE_GROUP blocks (Custom Battle level1/level2 + all campaign cultures!)")


if __name__ == "__main__":
    patch_tile_map_tiles()
    patch_tile_upgrades_xml()
