#!/usr/bin/env python3
"""
Creates dedicated Gupta Empire primary settlement buildings:
  - gupta_bld_city_major_1..4  (chain: att_bch_all_city_major, can_convert = true)
  - gupta_bld_city_minor_1..4  (chain: att_bch_all_city_minor, can_convert = true)
And disables vanilla att_bld_eastern_sassanid_city_major_1..4 & city_minor_generic_1..4
strictly for subculture = att_sub_cult_eastern_gupta (leaving Sassanids, Desert, and
Caucasian factions 100% untouched!).

Why this fixes BOTH Campaign Map AND Battle Map on conquered cities outside Makran:
  Total War: Attila (Empire.Retail.dll 0x108643C0 -> 0x10842110) determines a
  settlement's battle-map subculture AND campaign-map wall/sprawl architecture from
  the PRIMARY SLOT BUILDING's originating_faction. Previously, because Gupta shared
  att_bld_eastern_sassanid_city_* with Sassanids, conquered Persian/Eastern cities
  never offered a Convert button and kept originating_faction = Sassanid forever.
  With dedicated gupta_bld_city_major/minor_1..4 inside att_bch_all_city_major/minor,
  conquering ANY city on the map (Sassanid, Desert, Roman, Barbarian) natively offers
  "Convert to Gupta Nagara / Grama", flipping originating_faction to att_fact_makran
  (att_sub_cult_eastern_gupta) for BOTH the 3D campaign Shikhara city AND battle maps!
"""
import os

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
VREF = os.path.join(ROOT, "vanilla_ref", "db")
DB   = os.path.join(ROOT, "db")
LOC  = os.path.join(ROOT, "text", "db")

SRC_TO_DST = {
    "att_bld_eastern_sassanid_city_major_1": "gupta_bld_city_major_1",
    "att_bld_eastern_sassanid_city_major_2": "gupta_bld_city_major_2",
    "att_bld_eastern_sassanid_city_major_3": "gupta_bld_city_major_3",
    "att_bld_eastern_sassanid_city_major_4": "gupta_bld_city_major_4",
    "att_bld_eastern_sassanid_city_minor_generic_1": "gupta_bld_city_minor_1",
    "att_bld_eastern_sassanid_city_minor_generic_2": "gupta_bld_city_minor_2",
    "att_bld_eastern_sassanid_city_minor_generic_3": "gupta_bld_city_minor_3",
    "att_bld_eastern_sassanid_city_minor_generic_4": "gupta_bld_city_minor_4",
}

UNIQUE_INDICES = {
    "gupta_bld_city_major_1": "90511",
    "gupta_bld_city_major_2": "90512",
    "gupta_bld_city_major_3": "90513",
    "gupta_bld_city_major_4": "90514",
    "gupta_bld_city_minor_1": "90515",
    "gupta_bld_city_minor_2": "90516",
    "gupta_bld_city_minor_3": "90517",
    "gupta_bld_city_minor_4": "90518",
}

CITY_LOC_META = {
    "gupta_bld_city_major_1": ("Small Nagara",         "att_bld_sassanid_city_major_1",         "gupta_cb_att_bld_eastern_sassanid_city_major_1"),
    "gupta_bld_city_major_2": ("Nagara",               "att_bld_sassanid_city_major_2",         "gupta_cb_att_bld_eastern_sassanid_city_major_2"),
    "gupta_bld_city_major_3": ("Large Nagara",         "att_bld_sassanid_city_major_3",         "gupta_cb_att_bld_eastern_sassanid_city_major_3"),
    "gupta_bld_city_major_4": ("Imperial Mahanagara",  "att_bld_sassanid_city_major_4",         "gupta_cb_att_bld_eastern_sassanid_city_major_4"),
    "gupta_bld_city_minor_1": ("Grama",                "att_bld_sassanid_city_minor_generic_1", "gupta_cb_att_bld_eastern_sassanid_city_minor_generic_1"),
    "gupta_bld_city_minor_2": ("Village",              "att_bld_sassanid_city_minor_generic_2", "gupta_cb_att_bld_eastern_sassanid_city_minor_generic_2"),
    "gupta_bld_city_minor_3": ("Market Town",          "att_bld_sassanid_city_minor_generic_3", "gupta_cb_att_bld_eastern_sassanid_city_minor_generic_3"),
    "gupta_bld_city_minor_4": ("Fortified Town",       "att_bld_sassanid_city_minor_generic_4", "gupta_cb_att_bld_eastern_sassanid_city_minor_generic_4"),
}


def read_tsv(path):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    hdr = lines[0].split("\t")
    meta = lines[1]
    rows = [l.split("\t") for l in lines[2:] if l.strip()]
    return hdr, meta, rows


def write_tsv(path, hdr, meta, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Ensure meta line has exact tab count matching hdr
    meta_clean = meta.split("\t")[0] + ("\t" * (len(hdr) - 1))
    out = ["\t".join(hdr), meta_clean] + ["\t".join(r) for r in rows]
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[GEN ] {os.path.relpath(path, ROOT)} ({len(rows)} rows)")


def main():
    # 1. building_levels_tables/gupta_building_levels.tsv (preserve existing 8 Hindu temples + add 8 Gupta city levels)
    vh_bl, _, vr_bl = read_tsv(os.path.join(VREF, "building_levels_tables", "building_levels.tsv"))
    mh_bl, mm_bl, mr_bl = read_tsv(os.path.join(DB, "building_levels_tables", "gupta_building_levels.tsv"))
    keep_bl = [r for r in mr_bl if not r[0].startswith("gupta_bld_city_")]
    vbl_map = {r[0]: r for r in vr_bl if r[0] in SRC_TO_DST}
    for src, dst in SRC_TO_DST.items():
        r = list(vbl_map[src])
        r[0] = dst
        r[18] = UNIQUE_INDICES[dst]  # unique_index
        r[19] = "true"               # can_convert
        keep_bl.append(r)
    write_tsv(os.path.join(DB, "building_levels_tables", "gupta_building_levels.tsv"), mh_bl, mm_bl, keep_bl)

    # 2. building_effects_junction_tables/gupta_building_effects_junction.tsv (preserve existing + add 54 city effects)
    _, _, vr_be = read_tsv(os.path.join(VREF, "building_effects_junction_tables", "building_effects_junction.tsv"))
    mh_be, mm_be, mr_be = read_tsv(os.path.join(DB, "building_effects_junction_tables", "gupta_building_effects_junction.tsv"))
    keep_be = [r for r in mr_be if not r[0].startswith("gupta_bld_city_")]
    for r in vr_be:
        if r[0] in SRC_TO_DST:
            nr = list(r)
            nr[0] = SRC_TO_DST[r[0]]
            keep_be.append(nr)
    write_tsv(os.path.join(DB, "building_effects_junction_tables", "gupta_building_effects_junction.tsv"), mh_be, mm_be, keep_be)

    # 3. building_upgrades_junction_tables/gupta_building_upgrades_junction.tsv
    mh_bu, mm_bu, mr_bu = read_tsv(os.path.join(DB, "building_upgrades_junction_tables", "gupta_building_upgrades_junction.tsv"))
    keep_bu = [r for r in mr_bu if not r[1].startswith("gupta_bld_city_") and not r[0].startswith("gupta_bld_city_")]
    keep_bu.extend([
        ["att_bld_all_city_major_ruins", "gupta_bld_city_major_1"],
        ["att_bld_all_city_minor_ruins", "gupta_bld_city_minor_1"],
        ["gupta_bld_city_major_1", "gupta_bld_city_major_2"],
        ["gupta_bld_city_major_2", "gupta_bld_city_major_3"],
        ["gupta_bld_city_major_3", "gupta_bld_city_major_4"],
        ["gupta_bld_city_minor_1", "gupta_bld_city_minor_2"],
        ["gupta_bld_city_minor_2", "gupta_bld_city_minor_3"],
        ["gupta_bld_city_minor_3", "gupta_bld_city_minor_4"],
    ])
    write_tsv(os.path.join(DB, "building_upgrades_junction_tables", "gupta_building_upgrades_junction.tsv"), mh_bu, mm_bu, keep_bu)

    # 4. building_downgrade_junctions_tables/gupta_building_downgrade_junctions.tsv
    write_tsv(
        os.path.join(DB, "building_downgrade_junctions_tables", "gupta_building_downgrade_junctions.tsv"),
        ["from", "to"],
        "#building_downgrade_junctions_tables;0;db/building_downgrade_junctions_tables/gupta_building_downgrade_junctions",
        [
            ["gupta_bld_city_major_1", "gupta_bld_city_major_1"],
            ["gupta_bld_city_major_2", "gupta_bld_city_major_1"],
            ["gupta_bld_city_major_3", "gupta_bld_city_major_2"],
            ["gupta_bld_city_major_4", "gupta_bld_city_major_3"],
            ["gupta_bld_city_minor_1", "gupta_bld_city_minor_1"],
            ["gupta_bld_city_minor_2", "gupta_bld_city_minor_1"],
            ["gupta_bld_city_minor_3", "gupta_bld_city_minor_2"],
            ["gupta_bld_city_minor_4", "gupta_bld_city_minor_3"],
        ],
    )

    # 5. building_level_armed_citizenry_junctions_tables/gupta_building_level_armed_citizenry_junctions.tsv
    vh_ac, _, vr_ac = read_tsv(os.path.join(VREF, "building_level_armed_citizenry_junctions_tables", "building_level_armed_citizenry_junctions.tsv"))
    ac_rows = []
    next_ac_id = 905001
    for r in vr_ac:
        if r[0] in SRC_TO_DST and r[2].startswith("att_est_"):
            ac_rows.append([SRC_TO_DST[r[0]], str(next_ac_id), r[2]])
            next_ac_id += 1
    write_tsv(
        os.path.join(DB, "building_level_armed_citizenry_junctions_tables", "gupta_building_level_armed_citizenry_junctions.tsv"),
        vh_ac,
        "#building_level_armed_citizenry_junctions_tables;1;db/building_level_armed_citizenry_junctions_tables/gupta_building_level_armed_citizenry_junctions",
        ac_rows,
    )

    # 6. building_units_allowed_tables/gupta_building_units_allowed.tsv (keep old rows for pre-conversion saves + mirror onto gupta_bld_city_*)
    mh_ua, mm_ua, mr_ua = read_tsv(os.path.join(DB, "building_units_allowed_tables", "gupta_building_units_allowed.tsv"))
    keep_ua = [r for r in mr_ua if not r[0].startswith("gupta_bld_city_")]
    next_ua_key = 900301
    for r in list(keep_ua):
        if r[0] in SRC_TO_DST:
            nr = list(r)
            nr[0] = SRC_TO_DST[r[0]]
            nr[4] = str(next_ua_key)
            next_ua_key += 1
            keep_ua.append(nr)
    write_tsv(os.path.join(DB, "building_units_allowed_tables", "gupta_building_units_allowed.tsv"), mh_ua, mm_ua, keep_ua)

    # 7. building_level_required_technology_junctions_tables/gupta_building_level_required_technology_junctions.tsv
    mh_rt, mm_rt, mr_rt = read_tsv(os.path.join(DB, "building_level_required_technology_junctions_tables", "gupta_building_level_required_technology_junctions.tsv"))
    keep_rt = [r for r in mr_rt if not r[0].startswith("gupta_bld_city_")]
    keep_rt.extend([
        ["gupta_bld_city_major_2", "gupta_civ_sanatan_harmony"],
        ["gupta_bld_city_major_3", "gupta_civ_bhukti_vishaya_system"],
        ["gupta_bld_city_major_4", "gupta_civ_nagarashreshthi_councils"],
        ["gupta_bld_city_minor_2", "gupta_civ_sanatan_harmony"],
        ["gupta_bld_city_minor_3", "gupta_civ_bhukti_vishaya_system"],
        ["gupta_bld_city_minor_4", "gupta_civ_nagarashreshthi_councils"],
    ])
    if ["att_bld_eastern_sassanid_civic_court_palace_5_legendary", "gupta_civ_digvijaya_mandala"] not in keep_rt:
        keep_rt.append(["att_bld_eastern_sassanid_civic_court_palace_5_legendary", "gupta_civ_digvijaya_mandala"])
    write_tsv(os.path.join(DB, "building_level_required_technology_junctions_tables", "gupta_building_level_required_technology_junctions.tsv"), mh_rt, mm_rt, keep_rt)

    # 8. building_culture_variants_tables/gupta_city_building_variants.tsv
    #    - Add gupta_bld_city_major_1..4 & gupta_bld_city_minor_1..4 (subculture = att_sub_cult_eastern_gupta, disables = false)
    #    - Set disables = true on att_bld_eastern_sassanid_city_major_1..4 & city_minor_generic_1..4 for att_sub_cult_eastern_gupta
    #      (and att_fact_makran) so Attila natively offers "Convert to Small Nagara / Grama" on conquered Sassanid cities!
    mh_cv, mm_cv, mr_cv = read_tsv(os.path.join(DB, "building_culture_variants_tables", "gupta_city_building_variants.tsv"))
    keep_cv = [r for r in mr_cv if not r[0].startswith("gupta_bld_city_") and r[0] not in SRC_TO_DST]
    new_city_cv = []
    for src, dst in SRC_TO_DST.items():
        _, icon, desc_key = CITY_LOC_META[dst]
        # Enable dedicated Gupta city building ONLY for att_sub_cult_eastern_gupta
        new_city_cv.append([
            dst, "att_cult_eastern", "", "campaign_sho_castle_1_fort", "", "PLACEHOLDER",
            icon, "att_sub_cult_eastern_gupta", "", "false", desc_key, desc_key, "true"
        ])
        # Disable vanilla Sassanid city building for att_sub_cult_eastern_gupta so conquered Sassanid cities convert!
        new_city_cv.append([
            src, "att_cult_eastern", "", "campaign_sho_castle_1_fort", "", "PLACEHOLDER",
            icon, "att_sub_cult_eastern_gupta", "", "true", desc_key, desc_key, "true"
        ])
    write_tsv(
        os.path.join(DB, "building_culture_variants_tables", "gupta_city_building_variants.tsv"),
        mh_cv, mm_cv, new_city_cv + keep_cv,
    )

    # 9. text/db/!gupta_city_buildings.loc.tsv (add loc keys for gupta_bld_city_major_1..4 & minor_1..4)
    loc_path = os.path.join(LOC, "!gupta_city_buildings.loc.tsv")
    loc_lines = open(loc_path, encoding="utf-8-sig").read().splitlines()
    loc_hdr, loc_meta = loc_lines[0], loc_lines[1]
    loc_rows = [l.split("\t") for l in loc_lines[2:] if l.strip()]
    loc_rows = [r for r in loc_rows if not r[0].startswith("building_culture_variants_name_gupta_bld_city_") and not r[0].endswith("att_sub_cult_eastern_gupta")]
    extra_loc = []
    for src, dst in SRC_TO_DST.items():
        disp_name, _, _ = CITY_LOC_META[dst]
        # Exact Attila building_culture_variants loc key format: building + culture + subculture + faction
        extra_loc.append([f"building_culture_variants_name_{dst}att_cult_easternatt_sub_cult_eastern_gupta", disp_name, "true"])
        # Keep a clean name on the disabled sassanid city row for att_sub_cult_eastern_gupta (shown before converting)
        sas_disp = {
            "att_bld_eastern_sassanid_city_major_1": "Sassanid Small City",
            "att_bld_eastern_sassanid_city_major_2": "Sassanid City",
            "att_bld_eastern_sassanid_city_major_3": "Sassanid Large City",
            "att_bld_eastern_sassanid_city_major_4": "Sassanid Metropolis",
            "att_bld_eastern_sassanid_city_minor_generic_1": "Sassanid Town",
            "att_bld_eastern_sassanid_city_minor_generic_2": "Sassanid Village",
            "att_bld_eastern_sassanid_city_minor_generic_3": "Sassanid Market Town",
            "att_bld_eastern_sassanid_city_minor_generic_4": "Sassanid Fortified Town",
        }[src]
        extra_loc.append([f"building_culture_variants_name_{src}att_cult_easternatt_sub_cult_eastern_gupta", sas_disp, "true"])
    out_loc = [loc_hdr, loc_meta] + ["\t".join(r) for r in extra_loc + loc_rows]
    open(loc_path, "w", encoding="utf-8", newline="\n").write("\n".join(out_loc) + "\n")
    print(f"[LOC ] text\\db\\!gupta_city_buildings.loc.tsv (+{len(extra_loc)} Gupta city keys)")


if __name__ == "__main__":
    main()
