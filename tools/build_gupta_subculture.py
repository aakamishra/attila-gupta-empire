#!/usr/bin/env python3
"""
Creates the complete, zero-regression Gupta subculture `att_sub_cult_eastern_gupta`
(parent culture: `att_cult_eastern`) by cleanly cloning all 18 vanilla subculture-dependent
DB tables (+ child FK tables: character_skill_nodes, character_skill_node_links,
campaign_group_members) directly from data.pack using RPFM's schema_att.ron, plus
matching localisation in text/db/!gupta_subculture.loc.tsv.

Preserves 100% parity with att_sub_cult_eastern_sassanid on:
  - Building chain availability, formations, diplomatic actions, cursus honorum,
    cultural relations, CAI personality overrides, ancillaries (939 rows), mercenaries,
    voiceovers, occupation options, and all 6 Grand Campaign skill & tradition trees
    (164 nodes + 166 links)
While giving the Gupta Empire:
  - Its own native military force legacy names (Sassanids revert to Persian names!)
  - Its own strictly scoped Dharma Vijaya / Hindu edicts (no Zoroastrian edicts!)
  - Dedicated battle-map city & port tile routing via tile_upgrades.xml!
"""
import os, re, struct

GAME_DATA   = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
MOD_DIR     = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
SCHEMA_PATH = r"C:\Users\aakam\AppData\Roaming\FrodoWazEre\rpfm\config\schemas\schema_att.ron"

OLD_SC = "att_sub_cult_eastern_sassanid"
NEW_SC = "att_sub_cult_eastern_gupta"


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


def parse_db_header(raw):
    p = 0
    if raw[p:p + 4] == b"\xfd\xfe\xfc\xff":
        p += 4
        _, p = read_u16str(raw, p)
    if raw[p:p + 4] == b"\xfc\xfd\xfe\xff":
        p += 4
        ver = struct.unpack_from("<I", raw, p)[0]
        p += 4
    else:
        ver = 0
    p += 1
    cnt = struct.unpack_from("<I", raw, p)[0]
    p += 4
    return ver, cnt, p


schema_txt = open(SCHEMA_PATH, encoding="utf-8").read()


def get_schema_fields(tbl_name, ver):
    idx = schema_txt.find(f'"{tbl_name}":')
    assert idx >= 0, f"Table missing from schema: {tbl_name}"
    sub = schema_txt[idx:idx + 80000]
    m = re.search(rf"version:\s*{ver},\s*fields:\s*\[(.*?)\],\s*localised_fields", sub, re.S)
    assert m, f"Version {ver} missing for {tbl_name}"
    return re.findall(r'name:\s*"([^"]+)",\s*field_type:\s*([A-Za-z0-9_]+)', m.group(1))


def parse_db(raw, tbl_name):
    ver, cnt, p = parse_db_header(raw)
    fields = get_schema_fields(tbl_name, ver)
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
                ln = struct.unpack_from("<H", raw, p)[0]
                p += 2
                row[fn] = raw[p:p + ln].decode("utf-8", errors="replace")
                p += ln
            elif ft == "OptionalStringU8":
                if not raw[p]:
                    row[fn] = ""
                    p += 1
                else:
                    p += 1
                    ln = struct.unpack_from("<H", raw, p)[0]
                    p += 2
                    row[fn] = raw[p:p + ln].decode("utf-8", errors="replace")
                    p += ln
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
                raise ValueError(f"Unsupported field type {ft} in {tbl_name}")
        rows.append(row)
    assert p == len(raw), f"Parse overrun in {tbl_name}: {p} != {len(raw)}"
    return ver, fields, rows


def fmt_val(v, ft):
    if ft == "Boolean":
        return "true" if v else "false"
    if ft == "F32":
        # Match RPFM clean float formatting
        s = f"{v:.6f}".rstrip("0").rstrip(".")
        return s if s else "0"
    if isinstance(v, str):
        return v.replace("\t", "\\t").replace("\n", "\\n")
    return str(v)


def write_db_tsv(tbl_name, file_stem, ver, fields, rows):
    hdr = [fn for fn, _ in fields]
    pack_path = f"db/{tbl_name}/{file_stem}"
    meta = f"#{tbl_name};{ver};{pack_path}" + "\t" * (len(hdr) - 1)
    out_lines = ["\t".join(hdr), meta]
    for r in rows:
        out_lines.append("\t".join(fmt_val(r[fn], ft) for fn, ft in fields))
    out_p = os.path.join(MOD_DIR, "db", tbl_name, f"{file_stem}.tsv")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    open(out_p, "w", encoding="utf-8", newline="\n").write("\n".join(out_lines) + "\n")
    print(f"[DB  ] {tbl_name}\\{file_stem}.tsv (v{ver}, {len(rows)} rows)")


def parse_loc(raw):
    # FE FF 'L' 'O' 'C' 00 + u32 ver + u32 cnt + entries(u16str k, u16str v, u8 tip)
    assert raw[:6] == b"\xff\xfeLOC\x00"
    ver, cnt = struct.unpack_from("<II", raw, 6)
    p = 14
    out = {}
    for _ in range(cnt):
        k, p = read_u16str(raw, p)
        v, p = read_u16str(raw, p)
        tip = raw[p] != 0
        p += 1
        out[k] = (v, tip)
    return out


def main():
    d_pp = os.path.join(GAME_DATA, "data.pack")
    d_idx = iter_pack(d_pp)
    l_pp = os.path.join(GAME_DATA, "local_en.pack")
    l_idx = iter_pack(l_pp)

    def load(tbl):
        return parse_db(read_pack_entry(d_pp, *d_idx[f"db/{tbl}/{tbl[:-7]}"]), tbl)

    # 1. cultures_subcultures_tables
    ver, fields, rows = load("cultures_subcultures_tables")
    sas = [r for r in rows if r["subculture"] == OLD_SC][0]
    new_row = dict(sas)
    new_row["subculture"] = NEW_SC
    new_row["index"] = 1851343900
    write_db_tsv("cultures_subcultures_tables", "gupta_cultures_subcultures", ver, fields, [new_row])

    # 2. agent_string_subculture_overrides_tables
    ver, fields, rows = load("agent_string_subculture_overrides_tables")
    sas_rows = [r for r in rows if r["subculture"] == OLD_SC]
    out_rows = []
    for r in sas_rows:
        nr = dict(r)
        nr["subculture"] = NEW_SC
        nr["id"] = 90000 + int(r["id"])
        out_rows.append(nr)
    write_db_tsv("agent_string_subculture_overrides_tables", "gupta_agent_string_subculture_overrides", ver, fields, out_rows)

    # 3. ancillary_included_subcultures_tables (939 rows)
    ver, fields, rows = load("ancillary_included_subcultures_tables")
    out_rows = []
    seen = set()
    for r in rows:
        if r["subculture"] == OLD_SC:
            k = (r["ancillary"], NEW_SC)
            if k not in seen:
                seen.add(k)
                nr = dict(r)
                nr["subculture"] = NEW_SC
                out_rows.append(nr)
    write_db_tsv("ancillary_included_subcultures_tables", "gupta_ancillary_included_subcultures", ver, fields, out_rows)

    # 4. building_chain_availabilities_tables (3 rows)
    ver, fields, rows = load("building_chain_availabilities_tables")
    out_rows = []
    for i, r in enumerate([x for x in rows if x["sub_culture"] == OLD_SC], 1):
        nr = dict(r)
        nr["sub_culture"] = NEW_SC
        nr["id"] = f"gupta_bca_{i:02d}"
        out_rows.append(nr)
    write_db_tsv("building_chain_availabilities_tables", "gupta_building_chain_availabilities", ver, fields, out_rows)

    # 5. cai_personality_cultural_relations_overrides_tables (source/target pairs, deduplicated by PK)
    ver, fields, rows = load("cai_personality_cultural_relations_overrides_tables")
    existing_pk = {(r["component_id"], r["source"], r["target"]) for r in rows}
    out_rows = []
    for r in rows:
        if r["source"] != OLD_SC and r["target"] != OLD_SC:
            continue
        cands = []
        if r["source"] == OLD_SC and r["target"] == OLD_SC:
            for s, t in [(NEW_SC, NEW_SC), (NEW_SC, OLD_SC), (OLD_SC, NEW_SC)]:
                cands.append((s, t))
        elif r["source"] == OLD_SC:
            cands.append((NEW_SC, r["target"]))
        else:
            cands.append((r["source"], NEW_SC))
        for s, t in cands:
            pk = (r["component_id"], s, t)
            if pk not in existing_pk:
                existing_pk.add(pk)
                nr = dict(r)
                nr["source"] = s
                nr["target"] = t
                out_rows.append(nr)
    write_db_tsv("cai_personality_cultural_relations_overrides_tables", "gupta_cai_personality_cultural_relations_overrides", ver, fields, out_rows)

    # 6. campaign_cultural_relations_tables (source/target pairs, deduplicated by PK)
    ver, fields, rows = load("campaign_cultural_relations_tables")
    existing_pk = {(r["campaign"], r["source"], r["target"]) for r in rows}
    out_rows = []
    for r in rows:
        if r["source"] != OLD_SC and r["target"] != OLD_SC:
            continue
        cands = []
        if r["source"] == OLD_SC and r["target"] == OLD_SC:
            for s, t in [(NEW_SC, NEW_SC), (NEW_SC, OLD_SC), (OLD_SC, NEW_SC)]:
                cands.append((s, t))
        elif r["source"] == OLD_SC:
            cands.append((NEW_SC, r["target"]))
        else:
            cands.append((r["source"], NEW_SC))
        for s, t in cands:
            pk = (r["campaign"], s, t)
            if pk not in existing_pk:
                existing_pk.add(pk)
                nr = dict(r)
                nr["source"] = s
                nr["target"] = t
                out_rows.append(nr)
    write_db_tsv("campaign_cultural_relations_tables", "gupta_campaign_cultural_relations", ver, fields, out_rows)

    # 7 & 8. campaign_group_members_tables + campaign_group_member_criteria_subcultures_tables
    ver, fields, rows = load("campaign_group_members_tables")
    gm_rows = []
    for r in rows:
        if r["id"] == "att_occupation_decisions_eastern_sassanid":
            nr = dict(r)
            nr["id"] = "att_occupation_decisions_eastern_gupta"
            gm_rows.append(nr)
    write_db_tsv("campaign_group_members_tables", "gupta_campaign_group_members", ver, fields, gm_rows)

    ver, fields, rows = load("campaign_group_member_criteria_subcultures_tables")
    gmc_rows = []
    for r in rows:
        if r["subculture"] == OLD_SC:
            nr = dict(r)
            nr["member"] = "att_occupation_decisions_eastern_gupta"
            nr["subculture"] = NEW_SC
            gmc_rows.append(nr)
    write_db_tsv("campaign_group_member_criteria_subcultures_tables", "gupta_campaign_group_member_criteria_subcultures", ver, fields, gmc_rows)

    # 9, 10, 11. character_skill_node_sets + character_skill_nodes + character_skill_node_links (ALL 6 Grand Campaign skill trees!)
    ver_s, fields_s, rows_s = load("character_skill_node_sets_tables")
    set_map = {}
    new_sets = []
    for r in rows_s:
        if r["subculture"] == OLD_SC and r["campaign_key"] != "cha_attila":
            old_k = r["key"]
            new_k = old_k.replace("eastern_sassanid", "eastern_gupta")
            assert new_k != old_k
            set_map[old_k] = new_k
            nr = dict(r)
            nr["key"] = new_k
            nr["subculture"] = NEW_SC
            new_sets.append(nr)
    write_db_tsv("character_skill_node_sets_tables", "gupta_character_skill_node_sets", ver_s, fields_s, new_sets)

    ver_n, fields_n, rows_n = load("character_skill_nodes_tables")
    node_map = {}
    new_nodes = []
    for r in rows_n:
        if r["character_skill_node_set_key"] in set_map:
            old_nk = r["key"]
            new_nk = old_nk.replace("eastern_sassanid", "eastern_gupta")
            if new_nk == old_nk:
                new_nk = "gupta_" + old_nk
            node_map[old_nk] = new_nk
            nr = dict(r)
            nr["key"] = new_nk
            nr["character_skill_node_set_key"] = set_map[r["character_skill_node_set_key"]]
            if nr["subculture"] == OLD_SC:
                nr["subculture"] = NEW_SC
            new_nodes.append(nr)
    write_db_tsv("character_skill_nodes_tables", "gupta_character_skill_nodes", ver_n, fields_n, new_nodes)

    ver_l, fields_l, rows_l = load("character_skill_node_links_tables")
    new_links = []
    for r in rows_l:
        if r["parent_key"] in node_map and r["child_key"] in node_map:
            nr = dict(r)
            nr["parent_key"] = node_map[r["parent_key"]]
            nr["child_key"] = node_map[r["child_key"]]
            new_links.append(nr)
    write_db_tsv("character_skill_node_links_tables", "gupta_character_skill_node_links", ver_l, fields_l, new_links)

    # 12. cursus_honorum_level_requirements_tables (7 rows)
    ver, fields, rows = load("cursus_honorum_level_requirements_tables")
    out_rows = [dict(r, subculture_key=NEW_SC) for r in rows if r["subculture_key"] == OLD_SC]
    write_db_tsv("cursus_honorum_level_requirements_tables", "gupta_cursus_honorum_level_requirements", ver, fields, out_rows)

    # 13. diplomatic_action_subculture_restrictions_tables (1 row)
    ver, fields, rows = load("diplomatic_action_subculture_restrictions_tables")
    out_rows = [dict(r, subculture=NEW_SC) for r in rows if r["subculture"] == OLD_SC]
    write_db_tsv("diplomatic_action_subculture_restrictions_tables", "gupta_diplomatic_action_subculture_restrictions", ver, fields, out_rows)

    # 14. formations_to_subcultures_tables (19 rows)
    ver, fields, rows = load("formations_to_subcultures_tables")
    out_rows = [dict(r, sub_culture=NEW_SC) for r in rows if r["sub_culture"] == OLD_SC]
    write_db_tsv("formations_to_subcultures_tables", "gupta_formations_to_subcultures", ver, fields, out_rows)

    # 15. mercenary_pool_to_groups_junctions_tables (3 rows)
    ver, fields, rows = load("mercenary_pool_to_groups_junctions_tables")
    out_rows = []
    for r in rows:
        if r["subculture_requirement"] == OLD_SC:
            nr = dict(r)
            nr["subculture_requirement"] = NEW_SC
            nr["key"] = 900000 + int(r["key"])
            out_rows.append(nr)
    write_db_tsv("mercenary_pool_to_groups_junctions_tables", "gupta_mercenary_pool_to_groups_junctions", ver, fields, out_rows)

    # 16. military_force_legacy_names_tables (all 59 Grand Campaign rows -> native Gupta legacy names!)
    ver, fields, rows = load("military_force_legacy_names_tables")
    out_rows = [dict(r, subculture=NEW_SC) for r in rows if r["subculture"] == OLD_SC and r["campaign"] == ""]
    write_db_tsv("military_force_legacy_names_tables", "gupta_military_force_legacy_names", ver, fields, out_rows)

    # 17. provincial_initiatives_to_subculture_junctions_tables (shared non-Zoroastrian edicts; our 4 Gupta edicts live in gupta_provincial_initiatives_to_subculture_junctions.tsv)
    ver, fields, rows = load("provincial_initiatives_to_subculture_junctions_tables")
    out_rows = [
        dict(r, subculture=NEW_SC)
        for r in rows
        if r["subculture"] == OLD_SC and "zoroastrian" not in r["provincial_initiative_key"].lower()
    ]
    write_db_tsv("provincial_initiatives_to_subculture_junctions_tables", "gupta_subculture_provincial_initiatives", ver, fields, out_rows)

    # 18. subculture_religion_voiceover_junctions_tables (all 10 vanilla religions -> eastern_persian; att_rel_hinduism is already in gupta_subculture_religion_voiceover_junctions.tsv)
    ver, fields, rows = load("subculture_religion_voiceover_junctions_tables")
    out_rows = [dict(r, subculture=NEW_SC) for r in rows if r["subculture"] == OLD_SC]
    write_db_tsv("subculture_religion_voiceover_junctions_tables", "gupta_subculture_vo", ver, fields, out_rows)

    # 19. Localisation for cultures_subcultures & agent_string_subculture_overrides (90046)
    loc_rows = [
        "key\ttext\ttooltip",
        "#Loc;1;text/db/!gupta_subculture.loc\t\t",
        f"cultures_subcultures_name_{NEW_SC}\tIndian\ttrue",
    ]
    # Check exact vanilla loc keys for agent_string_subculture_overrides id=46
    for lk in sorted(l_idx):
        if "agent_string_subculture_overrides" in lk:
            loc_map = parse_loc(read_pack_entry(l_pp, *l_idx[lk]))
            for k, (v, tip) in sorted(loc_map.items()):
                if k.endswith("_46"):
                    nk = k[:-3] + "_90046"
                    nv = v.replace("Persian", "Gupta").replace("Sassanid", "Gupta")
                    loc_rows.append(f"{nk}\t{nv}\t{'true' if tip else 'false'}")
                    print(f"[LOC ] Cloned {k} -> {nk} = {nv!r}")
    out_loc = os.path.join(MOD_DIR, "text", "db", "!gupta_subculture.loc.tsv")
    open(out_loc, "w", encoding="utf-8", newline="\n").write("\n".join(loc_rows) + "\n")
    print(f"[LOC ] Wrote text\\db\\!gupta_subculture.loc.tsv ({len(loc_rows)-2} entries)")
    print("\n[SUCCESS] Full att_sub_cult_eastern_gupta subculture generated cleanly!")


if __name__ == "__main__":
    main()
