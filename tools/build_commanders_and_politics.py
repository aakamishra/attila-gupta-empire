#!/usr/bin/env python3
"""
Fixes:
  1. Removes att_est_persian_nobles & att_est_spahbed from att_gupta military group so raising an army
     NEVER auto-selects Persian Nobles.
  2. Creates db/commander_unit_permissions_tables/gupta_commander_unit_permissions.tsv granting
     att_fact_makran authentic Gupta land general bodyguards (gupta_ashvarohi, gupta_royal_khadgadhara,
     gupta_indian_war_elephants) AND Gupta naval admiral flagships (gupta_shp_coastal_dhow,
     gupta_shp_gujarat_boarders, gupta_shp_royal_mandira) so raising naval fleets works from Turn 1!
  3. Creates db/political_parties_power_effect_bundles_tables/gupta_political_parties_power_effect_bundles.tsv
     giving gupta_politics_imperial_house all 9 vanilla power tiers (0..88) for the Politics/Family Tree UI!
"""
import os

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"


def write_tsv(rel_path, lines):
    out_path = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[WROTE] {rel_path} ({len(lines) - 2} rows)")


def main():
    # 1. Remove Persian Nobles & Spahbed from gupta_units_to_groupings_military_permissions.tsv
    perm_path = os.path.join(
        ROOT,
        r"db\units_to_groupings_military_permissions_tables\gupta_units_to_groupings_military_permissions.tsv",
    )
    with open(perm_path, encoding="utf-8") as f:
        plines = f.read().splitlines()
    new_plines = [
        ln
        for ln in plines
        if not ln.startswith("att_est_persian_nobles\t")
        and not ln.startswith("att_est_spahbed\t")
    ]
    write_tsv(
        r"db\units_to_groupings_military_permissions_tables\gupta_units_to_groupings_military_permissions.tsv",
        new_plines,
    )

    # 2. db/commander_unit_permissions_tables/gupta_commander_unit_permissions.tsv
    # Columns: culture_key, faction_key, subculture_key, unit_key (version 0)
    cmd_units = [
        # Land General Bodyguards
        "gupta_ashvarohi",
        "gupta_royal_khadgadhara",
        "gupta_indian_war_elephants",
        # Naval Admiral Flagships (Tier 1 starting coastal dhow + heavy boarding + Royal Mandira)
        "gupta_shp_coastal_dhow",
        "gupta_shp_gujarat_boarders",
        "gupta_shp_royal_mandira",
    ]
    cmd_lines = [
        "culture_key\tfaction_key\tsubculture_key\tunit_key",
        "#commander_unit_permissions_tables;0;db/commander_unit_permissions_tables/gupta_commander_unit_permissions\t\t\t",
    ]
    for u in cmd_units:
        cmd_lines.append(f"\tatt_fact_makran\t\t{u}")
    write_tsv(
        r"db\commander_unit_permissions_tables\gupta_commander_unit_permissions.tsv",
        cmd_lines,
    )

    # 3. db/political_parties_power_effect_bundles_tables/gupta_political_parties_power_effect_bundles.tsv
    # Columns: effect_bundle, political_party_key, power_level (version 0)
    pow_lines = [
        "effect_bundle\tpolitical_party_key\tpower_level",
        "#political_parties_power_effect_bundles_tables;0;db/political_parties_power_effect_bundles_tables/gupta_political_parties_power_effect_bundles\t\t",
    ]
    for i in range(1, 10):
        lvl = (i - 1) * 11
        pow_lines.append(f"att_bundle_political_power_0{i}\tgupta_politics_imperial_house\t{lvl}")
    write_tsv(
        r"db\political_parties_power_effect_bundles_tables\gupta_political_parties_power_effect_bundles.tsv",
        pow_lines,
    )


if __name__ == "__main__":
    main()
