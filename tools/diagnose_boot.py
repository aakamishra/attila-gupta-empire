#!/usr/bin/env python3
"""Deep boot-crash diagnostics for gupta_mod: checks DB keys, vanilla collisions, types, and startpos.esf."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esf_tool as E

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = open(os.path.expandvars(r"%APPDATA%\FrodoWazEre\rpfm\config\schemas\schema_att.ron"), encoding="utf-8").read()

print("=== 1. Check exact duplicate rows & composite keys across ALL 56 DB tables ===")
for p in sorted(glob.glob(os.path.join(MOD_ROOT, "db", "*", "*.tsv"))):
    lines = open(p, encoding="utf-8").read().splitlines()
    rel = os.path.relpath(p, MOD_ROOT)
    seen = set(); dups = 0
    for l in lines[2:]:
        if l in seen: dups += 1
        seen.add(l)
    if dups:
        print(f"  [EXACT DUP ROW!!] {rel}: {dups}")

comp_checks = [
    ("db/campaign_religious_relations_tables/gupta_campaign_religious_relations.tsv", (4, 5)),
    ("db/diplomatic_relations_religion_tables/gupta_diplomatic_relations_religion.tsv", (0, 2, 3)),
    ("db/effect_bonus_value_religion_junction_tables/gupta_effect_bonus_value_religion_junction.tsv", (0, 1, 2)),
    ("db/subculture_religion_voiceover_junctions_tables/gupta_subculture_religion_voiceover_junctions.tsv", (0, 1)),
    ("db/building_effects_junction_tables/gupta_building_effects_junction.tsv", (0, 1, 2)),
    ("db/effect_bundles_to_effects_junctions_tables/gupta_effect_bundles_to_effects_junctions.tsv", (0, 1, 2)),
    ("db/effect_bundles_to_effects_junctions_tables/gupta_phase3b_effect_bundles_to_effects_junctions.tsv", (0, 1, 2)),
    ("db/building_culture_variants_tables/gupta_building_culture_variants.tsv", (0, 1, 7, 8)),
    ("db/building_levels_tables/gupta_building_levels.tsv", (0,)),
    ("db/building_levels_tables/gupta_building_levels.tsv", (26,)), # unique_index? let's check by header
    ("db/ministerial_positions_culture_details_tables/gupta_ministerial_positions_culture_details.tsv", (5,)),
    ("db/agent_string_faction_overrides_tables/gupta_agent_string_faction_overrides.tsv", (4,)),
    ("db/armed_citizenry_units_to_unit_groups_junctions_tables/gupta_armed_citizenry_units_to_unit_groups_junctions.tsv", (0,)),
    ("db/cdir_events_incident_option_junctions_tables/gupta_cdir_events_incident_option_junctions.tsv", (0,)),
    ("db/cdir_events_incident_payloads_tables/gupta_cdir_events_incident_payloads.tsv", (0,)),
    ("db/cdir_events_dilemma_option_junctions_tables/gupta_cdir_events_dilemma_option_junctions.tsv", (1,)),
    ("db/cdir_events_dilemma_payloads_tables/gupta_cdir_events_dilemma_payloads.tsv", (2,)),
]
for rel, cols in comp_checks:
    p = os.path.join(MOD_ROOT, rel)
    lines = open(p, encoding="utf-8").read().splitlines()
    seen = set(); dups = []
    for l in lines[2:]:
        parts = l.split("\t")
        k = tuple(parts[c] for c in cols)
        if k in seen: dups.append(k)
        seen.add(k)
    if dups:
        print(f"  [DUP COMPOSITE KEY!!] {rel} cols={cols}: {dups[:5]} (total {len(dups)})")

print("\n=== 2. Check ALL vanilla_ref ID collisions & integer field types for Phase 3/3B tables ===")
id_checks = [
    ("building_levels_tables", "gupta_building_levels.tsv", "unique_index"),
    ("building_chain_availabilities_tables", "gupta_building_chain_availabilities.tsv", "id"),
    ("ministerial_positions_culture_details_tables", "gupta_ministerial_positions_culture_details.tsv", "unique_id"),
    ("agent_string_faction_overrides_tables", "gupta_agent_string_faction_overrides.tsv", "id"),
    ("armed_citizenry_units_to_unit_groups_junctions_tables", "gupta_armed_citizenry_units_to_unit_groups_junctions.tsv", "id"),
    ("cdir_events_incident_option_junctions_tables", "gupta_cdir_events_incident_option_junctions.tsv", "id"),
    ("cdir_events_incident_payloads_tables", "gupta_cdir_events_incident_payloads.tsv", "id"),
    ("cdir_events_dilemma_option_junctions_tables", "gupta_cdir_events_dilemma_option_junctions.tsv", "id"),
    ("cdir_events_dilemma_payloads_tables", "gupta_cdir_events_dilemma_payloads.tsv", "id"),
    ("names_tables", "gupta_names.tsv", "id"),
    ("religions_tables", "gupta_religions.tsv", "sort_order"),
    ("building_units_allowed_tables", "gupta_building_units_allowed.tsv", "key"),
]
for tbl, fn, col in id_checks:
    mp = os.path.join(MOD_ROOT, "db", tbl, fn)
    vp = glob.glob(os.path.join(MOD_ROOT, "vanilla_ref", "db", tbl, "*.tsv"))[0]
    ml = open(mp, encoding="utf-8").read().splitlines()
    vl = open(vp, encoding="utf-8").read().splitlines()
    mci = ml[0].split("\t").index(col)
    vci = vl[0].split("\t").index(col)
    vset = set(l.split("\t")[vci] for l in vl[2:] if l.strip())
    mvals = [l.split("\t")[mci] for l in ml[2:] if l.strip()]
    overlap = [v for v in mvals if v in vset]
    vmax = max((int(x) for x in vset if x.lstrip('-').isdigit()), default=0)
    print(f"  {tbl}.{col}: mod={mvals[:3]}.. van_max={vmax} overlap={overlap}")

print("\n=== 3. Check ALL columns of gupta_religions, gupta_effects, gupta_building_chains, gupta_building_levels ===")
for rel in [
    "db/religions_tables/gupta_religions.tsv",
    "db/effects_tables/gupta_effects.tsv",
    "db/effect_bundles_tables/gupta_effect_bundles.tsv",
    "db/effect_bundles_tables/gupta_phase3b_effect_bundles.tsv",
    "db/building_chains_tables/gupta_building_chains.tsv",
    "db/campaign_faction_religion_effects_tables/gupta_campaign_faction_religion_effects.tsv",
    "db/subculture_religion_voiceover_junctions_tables/gupta_subculture_religion_voiceover_junctions.tsv",
    "db/names_groups_tables/gupta_names_groups.tsv",
]:
    print(f"--- {rel} ---")
    for l in open(os.path.join(MOD_ROOT, rel), encoding="utf-8").read().splitlines():
        print(" ", l[:160])

print("\n=== 4. Check startpos.esf ascii_strings indices (vanilla vs modded) ===")
vraw = open(r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\campaigns\main_attila\startpos.esf","rb").read()
vo = E.EsfFile.from_bytes(vraw)
print("  Vanilla outer ascii: count=", len(vo.ascii_order), "min=", min(vo.ascii_order), "max=", max(vo.ascii_order), "is_seq=", sorted(vo.ascii_order) == list(range(len(vo.ascii_order))))
mraw = open(os.path.join(MOD_ROOT, "campaigns", "main_attila", "startpos.esf"), "rb").read()
mo = E.EsfFile.from_bytes(mraw)
print("  Modded  outer ascii: count=", len(mo.ascii_order), "min=", min(mo.ascii_order), "max=", max(mo.ascii_order), "new_strs=", [mo.ascii_strings[i] for i in mo.ascii_order[len(vo.ascii_order):]])
vi_raw, _ = E.decompress_inner(vo)
vi = E.EsfFile.from_bytes(vi_raw)
mi_raw, _ = E.decompress_inner(mo)
mi = E.EsfFile.from_bytes(mi_raw)
print("  Vanilla inner ascii: count=", len(vi.ascii_order), "min=", min(vi.ascii_order), "max=", max(vi.ascii_order), "is_seq=", sorted(vi.ascii_order) == list(range(len(vi.ascii_order))))
print("  Modded  inner ascii: count=", len(mi.ascii_order), "min=", min(mi.ascii_order), "max=", max(mi.ascii_order), "new_strs=", [mi.ascii_strings[i] for i in mi.ascii_order[len(vi.ascii_order):]])
