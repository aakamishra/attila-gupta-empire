#!/usr/bin/env python3
"""
Builds a complete, clean, unblocked db/building_units_allowed_tables/gupta_building_units_allowed.tsv
covering ALL Gupta land units (13) and naval vessels (7) across EVERY military, city, and port tier:
  - City Major (T1-T4) & City Minor (T1-T4)
  - Major Infantry Barracks (T1-T4)
  - Major Cavalry & Elephant Stables (T1-T4)
  - Minor Settlement Military Camp / Garrison / Fortress (T1-T4 — Harmosia & Phra!)
  - All 24 Eastern & Resource Ports (Spice, Trade, Fishing, Generic, Military T1-T4)

Also removes obsolete db/technology_unit_upgrades_tables/gupta_technology_unit_upgrades.tsv
(which previously hard-locked 7 of our 13 Gupta land units out of military buildings until late-game
techs were researched AND deleted lower-tier units like Sindhu Light Cavalry & Dhanurdhara!).
"""
import os

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
OUT_BUA = os.path.join(ROOT, "db", "building_units_allowed_tables", "gupta_building_units_allowed.tsv")
OLD_TUU = os.path.join(ROOT, "db", "technology_unit_upgrades_tables", "gupta_technology_unit_upgrades.tsv")
VAN_BLD = os.path.join(ROOT, "vanilla_ref", "db", "building_levels_tables", "building_levels.tsv")
MOD_MU  = os.path.join(ROOT, "db", "main_units_tables", "gupta_main_units.tsv")

# Complete tiered Gupta recruitment progression (cumulative per tier so upgrading NEVER loses units!)
BLD_UNITS = {
    # --- Major City Centers (Pura & provincial capitals) ---
    "att_bld_eastern_sassanid_city_major_1": [
        "gupta_forest_levy_spearmen", "gupta_sindhu_light_cavalry",
    ],
    "att_bld_eastern_sassanid_city_major_2": [
        "gupta_forest_levy_spearmen", "gupta_sindhu_light_cavalry", "gupta_deccan_skirmishers",
    ],
    "att_bld_eastern_sassanid_city_major_3": [
        "gupta_forest_levy_spearmen", "gupta_sindhu_light_cavalry", "gupta_deccan_skirmishers",
    ],
    "att_bld_eastern_sassanid_city_major_4": [
        "gupta_forest_levy_spearmen", "gupta_sindhu_light_cavalry", "gupta_deccan_skirmishers",
    ],

    # --- Minor Settlement Centers (Harmosia, Phra & minor towns) ---
    "att_bld_eastern_sassanid_city_minor_generic_1": [
        "gupta_forest_levy_spearmen",
    ],
    "att_bld_eastern_sassanid_city_minor_generic_2": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers",
    ],
    "att_bld_eastern_sassanid_city_minor_generic_3": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers",
    ],
    "att_bld_eastern_sassanid_city_minor_generic_4": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers",
    ],

    # --- Major Infantry Chain (Training Grounds -> Padati Quarters -> Padati Barracks -> Royal Khadgadhara) ---
    "att_bld_eastern_sassanid_military_infantry_1": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
    ],
    "att_bld_eastern_sassanid_military_infantry_2": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_gujarat_shield_bearers", "gupta_urumi_skirmishers",
    ],
    "att_bld_eastern_sassanid_military_infantry_3": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_gujarat_shield_bearers", "gupta_urumi_skirmishers",
        "gupta_sikhardhara", "gupta_katar_infiltrators", "gupta_royal_khadgadhara",
    ],
    "att_bld_eastern_sassanid_military_infantry_4": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_gujarat_shield_bearers", "gupta_urumi_skirmishers",
        "gupta_sikhardhara", "gupta_katar_infiltrators", "gupta_royal_khadgadhara",
        "gupta_vira_champions",
    ],

    # --- Major Cavalry & Elephant Chain (Ashva Corral -> Ashvarohi Stables -> Compound -> Royal Stables) ---
    "att_bld_eastern_sassanid_military_cavalry_1": [
        "gupta_sindhu_light_cavalry",
    ],
    "att_bld_eastern_sassanid_military_cavalry_2": [
        "gupta_sindhu_light_cavalry", "gupta_ashvarohi",
    ],
    "att_bld_eastern_sassanid_military_cavalry_3": [
        "gupta_sindhu_light_cavalry", "gupta_ashvarohi", "gupta_indian_war_elephants",
    ],
    "att_bld_eastern_sassanid_military_cavalry_4": [
        "gupta_sindhu_light_cavalry", "gupta_ashvarohi", "gupta_indian_war_elephants",
        "gupta_royal_khadgadhara",
    ],

    # --- Minor Settlement Military Chain (Harmosia & Phra: Levy Camp -> Muster -> Garrison -> Fortress) ---
    "att_bld_eastern_sassanid_military_minor_1": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
    ],
    "att_bld_eastern_sassanid_military_minor_2": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_sindhu_light_cavalry", "gupta_urumi_skirmishers",
    ],
    "att_bld_eastern_sassanid_military_minor_3": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_sindhu_light_cavalry", "gupta_urumi_skirmishers",
        "gupta_gujarat_shield_bearers", "gupta_katar_infiltrators",
    ],
    "att_bld_eastern_sassanid_military_minor_4": [
        "gupta_forest_levy_spearmen", "gupta_deccan_skirmishers", "gupta_dhanurdhara",
        "gupta_khandadhara", "gupta_sindhu_light_cavalry", "gupta_urumi_skirmishers",
        "gupta_gujarat_shield_bearers", "gupta_katar_infiltrators",
        "gupta_sikhardhara", "gupta_royal_khadgadhara",
    ],
}

# --- All 24 Grand Campaign Eastern & Resource Ports (Nau-Bala Naval Fleet!) ---
TIER1_SHIPS = ["gupta_shp_coastal_dhow", "gupta_shp_dhanurdhara_dhow"]
TIER2_TRADE_SHIPS = TIER1_SHIPS + ["gupta_shp_saurashtra_raider"]
MIL2_SHIPS = ["gupta_shp_coastal_dhow", "gupta_shp_dhanurdhara_dhow", "gupta_shp_saurashtra_raider"]
MIL3_SHIPS = MIL2_SHIPS + ["gupta_shp_gujarat_boarders", "gupta_shp_sikhardhara_fireship", "gupta_shp_barygaza_siege_barge"]
MIL4_SHIPS = MIL3_SHIPS + ["gupta_shp_royal_mandira"]

for b in [
    "att_bld_all_resources_port_generic_1",
    "att_bld_all_resources_port_spice_1",
    "att_bld_all_resources_port_fish_2",
    "att_bld_all_resources_port_fish_3",
    "att_bld_all_resources_port_fish_4",
    "att_bld_eastern_sassanid_port_1",
    "att_bld_eastern_sassanid_port_fish_2",
    "att_bld_eastern_sassanid_port_fish_3",
    "att_bld_eastern_sassanid_port_fish_4",
]:
    BLD_UNITS[b] = TIER1_SHIPS

for b in [
    "att_bld_all_resources_port_spice_2",
    "att_bld_all_resources_port_spice_3",
    "att_bld_all_resources_port_spice_4",
    "att_bld_all_resources_port_trade_2",
    "att_bld_all_resources_port_trade_3",
    "att_bld_all_resources_port_trade_4",
    "att_bld_eastern_sassanid_port_trade_2",
    "att_bld_eastern_sassanid_port_trade_3",
    "att_bld_eastern_sassanid_port_trade_4",
]:
    BLD_UNITS[b] = TIER2_TRADE_SHIPS

for prefix in ("att_bld_eastern_sassanid_", "att_bld_all_resources_"):
    BLD_UNITS[prefix + "port_military_2"] = MIL2_SHIPS
    BLD_UNITS[prefix + "port_military_3"] = MIL3_SHIPS
    BLD_UNITS[prefix + "port_military_4"] = MIL4_SHIPS


def main():
    valid_blds = set()
    with open(VAN_BLD, encoding="utf-8-sig") as f:
        f.readline(); f.readline()
        for ln in f:
            if ln.strip(): valid_blds.add(ln.split("\t")[0])

    valid_units = set()
    with open(MOD_MU, encoding="utf-8-sig") as f:
        hdr = f.readline().strip().split("\t"); f.readline()
        ui = hdr.index("unit")
        for ln in f:
            if ln.strip(): valid_units.add(ln.split("\t")[ui])

    out = [
        "building\tunit\tXP\tconditions\tkey\tfaction\tenabled",
        "#building_units_allowed_tables;3;db/building_units_allowed_tables/gupta_building_units_allowed\t\t\t\t\t\t",
    ]
    k = 900001
    seen = set()
    for b, units in BLD_UNITS.items():
        assert b in valid_blds, f"Invalid building FK: {b}"
        for u in units:
            assert u in valid_units, f"Invalid unit FK: {u}"
            assert (b, u) not in seen, f"Duplicate pair: {(b, u)}"
            seen.add((b, u))
            out.append(f"{b}\t{u}\t0\t\t{k}\t\tfalse")
            k += 1

    os.makedirs(os.path.dirname(OUT_BUA), exist_ok=True)
    open(OUT_BUA, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[GEN ] db\\building_units_allowed_tables\\gupta_building_units_allowed.tsv ({len(out)-2} rows across {len(BLD_UNITS)} buildings)")

    if os.path.exists(OLD_TUU):
        os.remove(OLD_TUU)
        print(f"[DEL ] Removed unit-locking {os.path.relpath(OLD_TUU, ROOT)}")


if __name__ == "__main__":
    main()
