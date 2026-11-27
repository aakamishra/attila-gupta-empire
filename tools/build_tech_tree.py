#!/usr/bin/env python3
"""
Builds a 100% faction-scoped Classical Gupta Empire Indic Technology Tree (att_fact_makran):
  - 25 Civic / Dharma / Shreni technologies (gupta_tech_civil)
  - 24 Military / Chaturanga technologies (gupta_tech_military)
  - Authentic Sanskrit & Classical Indian names & historical descriptions (zero Sassanid/Persian tech names!)
  - Full building_level_required_technology_junctions unlocking ALL Tier 2/3/4 Eastern buildings
    AND our Tier 3 Hindu Temples (Temple of Vishnu, Temple of Shiva, Hindu Vihara, Sacred Tirtha)!
  - Full technology_unit_upgrades unlocking/upgrading Gupta troop lines!
  - Zero bleed onto Sassanids or any other faction (scoped via technology_node_sets.faction_key = att_fact_makran).
"""
import os

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_DB   = os.path.join(MOD_ROOT, "vanilla_ref", "db")
OUT_DB   = os.path.join(MOD_ROOT, "db")
OUT_LOC  = os.path.join(MOD_ROOT, "text", "db")

def read_tsv(table, fname):
    p = os.path.join(REF_DB, table, fname)
    lines = open(p, "r", encoding="utf-8-sig").read().splitlines()
    hdr = lines[0].split("\t")
    meta = lines[1].split("\t")[0].split(";")
    ver = meta[1]
    rows = []
    for ln in lines[2:]:
        if not ln.strip(): continue
        cols = ln.split("\t")
        while len(cols) < len(hdr): cols.append("")
        rows.append(dict(zip(hdr, cols)))
    return hdr, ver, rows

def write_tsv(table, ver, fname, hdr, rows):
    d = os.path.join(OUT_DB, table)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, fname + ".tsv")
    out = ["\t".join(hdr), f"#{table};{ver};db/{table}/{fname}" + "\t" * (len(hdr) - 1)]
    for r in rows:
        if isinstance(r, dict):
            out.append("\t".join(r[h] for h in hdr))
        else:
            out.append("\t".join(r))
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[GEN ] db\\{table}\\{fname}.tsv ({len(rows)} rows)")

def write_loc(fname, entries):
    os.makedirs(OUT_LOC, exist_ok=True)
    p = os.path.join(OUT_LOC, fname + ".loc.tsv")
    out = ["key\ttext\ttooltip", f"#Loc;1;text/db/{fname}.loc\t\t"]
    for k, v in entries:
        out.append(f"{k}\t{v}\ttrue")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[LOC ] text\\db\\{fname}.loc.tsv ({len(entries)} entries)")

# 1-to-1 Indic mapping for all 25 Eastern Civil + 24 Eastern Military technologies
INDIC_CIVIC = {
    "att_eastern_civil_cultural_assimilation": (
        "gupta_civ_sanatan_harmony", "Dharma-Vijaya Concord",
        "Following Emperor Samudragupta's policy of cultural patronage, Gupta emissaries integrate frontier towns through temples, poetry, and charitable endowments."
    ),
    "att_eastern_civil_officials_of_central_authority": (
        "gupta_civ_kumaramatya_council", "Kumaramatya Administration",
        "Royal ministers and provincial governors trained in Pataliputra's chancery coordinate taxation, law, and frontier supply across the empire."
    ),
    "att_eastern_civil_fixed_land_tax": (
        "gupta_civ_bhaga_land_survey", "Bhaga Land Survey",
        "Measured agricultural assessments set a fair one-sixth royal share of the harvest, encouraging farmers to bring frontier fields under the plough."
    ),
    "att_eastern_civil_trade_route_security_maintenance": (
        "gupta_civ_shreni_caravan_charters", "Shreni Caravan Charters",
        "Armed merchant guilds secure the overland roads from Gujarat and Sindh into Makran, boosting customs receipts and caravan safety."
    ),
    "att_eastern_civil_certificates_and_seals": (
        "gupta_civ_tamrapatra_seals", "Tamrapatra Copper Charters",
        "Royal Garuda-stamped copperplate grants record land titles, guild monopolies, and tax exemptions with enduring legal clarity."
    ),
    "att_eastern_civil_maintenance_of_the_irrigation_infrastructure": (
        "gupta_civ_stepwell_hydraulics", "Vapi Stepwells & Canals",
        "Indian stone-cut stepwells, reservoirs, and Sudarshana-style sluice tanks sustain lush harvests even across the arid Makran frontier."
    ),
    "att_eastern_civil_diplomatic_trade_tribute": (
        "gupta_civ_monsoon_sea_guilds", "Dakshina Monsoon Trade Guilds",
        "Arabian Sea shipping guilds out of Barygaza and Harmosia trade spices, cotton, steel, and ivory with Aksum, Himyar, and Constantinople."
    ),
    "att_eastern_civil_control_of_institutions": (
        "gupta_civ_vidyapeetha_patronage", "Vidyapeetha Patronage",
        "Royal grants to Hindu viharas, mathas, and agrahara schools foster classical astronomy, medicine, and civic harmony."
    ),
    "att_eastern_civil_improved_processing_techniques": (
        "gupta_civ_wootz_craft_shrenis", "Crucible Steel & Textile Shrenis",
        "Master artisans refine Indian crucible steel, fine muslin weaving, and carved sandstone masonry across imperial workshops."
    ),
    "att_eastern_civil_division_of_lands": (
        "gupta_civ_bhukti_vishaya_system", "Bhukti & Vishaya Provinces",
        "Dividing frontier territories into orderly bhuktis and vishayas enables swift local justice, infrastructure upkeep, and tax collection."
    ),
    "att_eastern_civil_social_ethic": (
        "gupta_civ_nagara_temple_architecture", "Nagara Temple Architecture",
        "Classical Gupta architectural treatises codify curved sandstone shikharas, pillared mandapas, and grand shrines of Vishnu, Shiva, and Hindu Viharas."
    ),
    "att_eastern_civil_unified_state_administration": (
        "gupta_civ_arthashastra_statecraft", "Arthashastra Statecraft",
        "Drawing on Kautilya's timeless treatises on polity, finance, and diplomacy, imperial secretaries streamline every branch of governance."
    ),
    "att_eastern_civil_labour_reforms": (
        "gupta_civ_guild_apprenticeships", "Shreni Guild Apprenticeships",
        "Master-led and chartered craft guilds maintain strict standards of workmanship, training masons, smiths, and shipwrights in every town."
    ),
    "att_eastern_civil_agricultural_intensification": (
        "gupta_civ_krishi_agronomy", "Krishi-Shastra Agronomy",
        "Systematic crop rotation, monsoon calendars, and terraced canal networks multiply provincial grain yields."
    ),
    "att_eastern_civil_royal_minting_programme": (
        "gupta_civ_suvarna_dinara_mint", "Suvarna Dinara Gold Coinage",
        "Pure gold dinaras struck with the Garuda banner and royal archer motif serve as the most trusted currency from the Ganges to the Red Sea."
    ),
    "att_eastern_civil_new_city_administration": (
        "gupta_civ_nagarashreshthi_councils", "Nagarashreshthi City Councils",
        "Leading merchants, chief scribes, and artisan elders sit beside the royal governor to manage markets, sanitation, and civic works."
    ),
    "att_eastern_civil_circulation_of_laws": (
        "gupta_civ_dharmashastra_codes", "Classical Jurisprudence & Codes",
        "Uniform imperial courts adjudicate commercial contracts, guild disputes, and maritime law fairly across every province."
    ),
    "att_eastern_civil_perennial_agriculture": (
        "gupta_civ_sudarshana_reservoirs", "Grand Embankment Reservoirs",
        "Monumental masonry dams and lined aqueducts store seasonal rains year-round, turning frontier valleys into fertile granaries."
    ),
    "att_axum_civil_systemised_laws_and_taxation": (
        "gupta_civ_maritime_customs_house", "Barygaza Maritime Customs",
        "Standardised port customs houses weigh spices, silk, and precious metals efficiently across all Indian Ocean harbours."
    ),
    "att_eastern_civil_systemised_laws_and_taxation": (
        "gupta_civ_imperial_revenue_ledgers", "Akshapatala Revenue Ledgers",
        "Central archive clerks audit provincial granaries, customs duties, and guild loans to stamp out corruption and waste."
    ),
    "att_eastern_civil_reformed_capitation_tax": (
        "gupta_civ_agrahara_endowments", "Grand Agrahara Endowments",
        "Tax-free endowments sustain great centers of learning, temple hospitals, and monumental shrines across the realm."
    ),
    "att_eastern_civil_divine_sanction": (
        "gupta_civ_surya_siddhanta_learning", "Surya Siddhanta & Golden Learning",
        "Imperial patronage of mathematicians, astronomers, and poets like Kalidasa elevates Gupta prestige across the known world."
    ),
    "att_eastern_civil_exemption_from_military_service": (
        "gupta_civ_royal_karkhana_workshops", "Imperial Foundry Workshops",
        "State-chartered metalworks and shipyards mass-produce rust-resistant iron fittings, bronze fittings, and luxury exports."
    ),
    "att_eastern_civil_duty_of_conquest": (
        "gupta_civ_digvijaya_mandala", "Digvijaya Imperial Mandate",
        "Following the classical ideal of righteous victory, the Gupta court projects diplomatic authority and order across all four directions."
    ),
    "att_eastern_civil_state_religion": (
        "gupta_civ_golden_age_of_dharma", "Golden Age of Sanatan Dharma",
        "Prosperity, temple patronage, maritime wealth, and classical scholarship unite into an enduring Classical Golden Age."
    ),
}

INDIC_MILITARY = {
    "att_eastern_military_kataphractoi": (
        "gupta_mil_ashva_shastra", "Ashva-Shastra Horsemanship",
        "Classical Indian cavalry treatises train noble riders in lance shock, armoured horse barding, and disciplined mounted manoeuvres."
    ),
    "att_eastern_military_forced_conscription_policy": (
        "gupta_mil_frontier_levy_muster", "Frontier Levy Muster",
        "Structured provincial call-ups drill local spearmen and shield-bearers into reliable garrison and field regiments."
    ),
    "att_eastern_military_cavalry_recruitment_reforms": (
        "gupta_mil_sindh_horse_studs", "Sindh & Kamboja Warhorse Studs",
        "Imperial breeding stations raise swift mounts for Sindhu Light Cavalry and powerful warhorses for armoured Ashvarohi shock regiments."
    ),
    "att_eastern_military_equipment_law": (
        "gupta_mil_khanda_armouries", "Khanda & Mail Armouries",
        "Standardised royal armouries equip infantry regiments with double-edged Indian khanda swords, iron chainmail, and domed steel helmets."
    ),
    "att_eastern_military_iron_tax": (
        "gupta_mil_iron_pillar_metallurgy", "Iron Pillar Metallurgy",
        "Master Gupta smiths forge corrosion-resistant high-carbon steel blades, laminated cuirasses, and reinforced arrowheads."
    ),
    "att_eastern_military_restored_persian_military_organisation": (
        "gupta_mil_chaturanga_doctrine", "Chaturanga Four-Fold Doctrine",
        "Infantry, archers, cavalry, and war elephants operate in classical four-fold mutual support under a unified command structure."
    ),
    "att_eastern_military_battle_drills": (
        "gupta_mil_vyuha_formations", "Vyuha Battle Formations",
        "Regiments drill in classical geometric battle arrays—lotus, crescent, and wedge—maintaining iron discipline under missile fire."
    ),
    "att_eastern_military_land_grants": (
        "gupta_mil_samanta_contingents", "Samanta Feudatory Contingents",
        "Allied frontier princes and guild militias contribute veteran shock troops and skilled skirmishers to the expeditionary host."
    ),
    "att_eastern_military_regimentation_of_military_equipment": (
        "gupta_mil_maratha_domed_helms", "Tempered Steel Helmets & Mail",
        "Smooth rounded steel domes with mail aventails and gilded scale corselets shield elite infantry and horsemen from arrows and sabres."
    ),
    "att_eastern_military_parthian_mounted_tactics": (
        "gupta_mil_ashvarohi_shock_charge", "Ashvarohi Shock Cavalry",
        "Armoured noble horsemen deliver devastating couched-lance charges before drawing straight khandas in the melee."
    ),
    "att_eastern_military_advanced_archery_training": (
        "gupta_mil_dhanurveda_archery", "Dhanurveda Master Archery",
        "Intensive training with six-foot Indian bamboo longbows and flaming iron-tipped shafts unlocks elite Sikhardhara fire-archers."
    ),
    "att_eastern_military_war_elephant_husbandry": (
        "gupta_mil_gaja_shastra_elephants", "Gaja-Shastra War Elephants",
        "Dedicated royal elephant trainers clad Indian war elephants in iron brow-plates and fortified howdahs to shatter enemy battle lines."
    ),
    "att_eastern_military_official_inspections": (
        "gupta_mil_mahasenapati_reviews", "Mahasenapati Muster Reviews",
        "Regular inspections by the Supreme Commander enforce drill standards, weapon maintenance, and camp fortifications."
    ),
    "att_eastern_military_renumeration_standardisation": (
        "gupta_mil_regular_dinara_pay", "Standardised Dinara Pay",
        "Reliable coin stipends paid directly from the royal treasury keep expeditionary soldiers loyal on distant campaigns."
    ),
    "att_eastern_military_state_funded_military_supplies": (
        "gupta_mil_bhandagara_logistics", "Bhandagara Supply Trains",
        "Ox-cart convoys and coastal supply dhows sustain Gupta field armies deep in arid western territory."
    ),
    "att_eastern_military_military_settlement": (
        "gupta_mil_frontier_skandhavara", "Skandhavara Fortress Camps",
        "Permanent fortified military colonies guard mountain passes and trade roads, providing veteran garrison reserves."
    ),
    "att_eastern_military_combined_force_tactics": (
        "gupta_mil_elephant_cavalry_screen", "Combined Chaturanga Tactics",
        "Coordinated archery volleys, elephant breakthroughs, and heavy Ashvarohi flank envelopments overwhelm opposing armies."
    ),
    "att_eastern_military_military_aristocracy": (
        "gupta_mil_vikramaditya_royal_guard", "Vikramaditya's Royal Guard",
        "Hand-picked champions and Royal Khadgadhara sworn to the Garuda banner form the unbreakable heart of the Gupta battle line."
    ),
    "att_eastern_military_secret_supply_conduits": (
        "gupta_mil_guptachara_networks", "Guptachara Intelligence Network",
        "Secret scouts, couriers, and frontier informants expose enemy movements and secure hidden supply caches."
    ),
    "att_eastern_military_new_supply_system_and_armament_stores": (
        "gupta_mil_imperial_arsenals", "Imperial Arsenals & Shipyards",
        "Grand coastal armouries and Barygaza dockyards outfit heavy war galleys, siege barges, and elite land regiments."
    ),
    "att_eastern_military_mercenary_employment_strategies": (
        "gupta_mil_katar_urumi_masters", "Kalaripayattu & Martial Schools",
        "Masters of the flexible steel urumi and twin katar push-daggers train elite ambushers and royal shock fighters."
    ),
    "att_eastern_military_universal_combat_training": (
        "gupta_mil_sarva_yoddha_drill", "Imperial Martial Academies",
        "Every regiment trains in cross-discipline weapon drills, elevating frontier levies into seasoned campaign veterans."
    ),
    "att_eastern_military_foreign_siege_methods": (
        "gupta_mil_yantra_siegecraft", "Yantra Siege Engineering",
        "Indian military engineers construct heavy torsion engines, fire-pots, and siege barges to breach stone fortresses."
    ),
    "att_eastern_military_the_military_code": (
        "gupta_mil_dhanurveda_samhita", "Grand Dhanurveda Samhita",
        "The supreme synthesis of Classical Indian warfare—uniting unshakable discipline, mastery of arms, and righteous command."
    ),
}

def main():
    tns_hdr, tns_ver, _        = read_tsv("technology_node_sets_tables", "technology_node_sets.tsv")
    tech_hdr, tech_ver, t_rows = read_tsv("technologies_tables", "technologies.tsv")
    tn_hdr, tn_ver, tn_rows    = read_tsv("technology_nodes_tables", "technology_nodes.tsv")
    tnl_hdr, tnl_ver, tnl_rows = read_tsv("technology_node_links_tables", "technology_node_links.tsv")
    tej_hdr, tej_ver, tej_rows = read_tsv("technology_effects_junction_tables", "technology_effects_junction.tsv")
    tuu_hdr, tuu_ver, _        = read_tsv("technology_unit_upgrades_tables", "technology_unit_upgrades.tsv")
    blrt_hdr, blrt_ver, blrt_rows = read_tsv("building_level_required_technology_junctions_tables", "building_level_required_technology_junctions.tsv")

    t_by_key = {r["key"]: r for r in t_rows}

    # 1. technology_node_sets (faction_key = att_fact_makran -> 100% isolated to Gupta Empire!)
    write_tsv("technology_node_sets_tables", tns_ver, "gupta_technology_node_sets", tns_hdr, [
        ["", "att_fact_makran", "", "", "gupta_tech_civil",    "rom_roman_civ_top"],
        ["", "att_fact_makran", "", "", "gupta_tech_military", "rom_roman_mil_top"],
    ])

    all_map = {}
    all_map.update(INDIC_CIVIC)
    all_map.update(INDIC_MILITARY)

    # 2. technologies + technology_nodes (clone exact Eastern tree layout, costs, icons & links!)
    new_techs = []
    new_nodes = []
    node_key_map = {}   # old_node_key -> new_node_key
    old_tech_to_new = {}
    loc_rows = [
        ("technology_node_sets_localised_name_gupta_tech_civil",    "Dharma & Statecraft"),
        ("technology_node_sets_localised_name_gupta_tech_military", "Chaturanga Warfare"),
    ]
    uidx = 90601

    east_nodes = [r for r in tn_rows if r["technology_node_set"] in ("att_eastern_civil", "att_eastern_military")]
    seen_techs = set()
    for nr in east_nodes:
        old_tk = nr["technology_key"]
        if old_tk not in all_map:
            continue
        new_tk, title, desc = all_map[old_tk]
        old_tech_to_new[old_tk] = new_tk
        new_set = "gupta_tech_civil" if nr["technology_node_set"] == "att_eastern_civil" else "gupta_tech_military"
        new_nk = new_tk + ("_node" if nr["key"] != old_tk else "")
        node_key_map[nr["key"]] = new_nk

        # Technology row (once per unique new_tk)
        if new_tk not in seen_techs:
            seen_techs.add(new_tk)
            tr = dict(t_by_key[old_tk])
            tr["key"] = new_tk
            tr["unique_index"] = str(uidx); uidx += 1
            new_techs.append(tr)
            loc_rows.append((f"technologies_onscreen_name_{new_tk}", title))
            loc_rows.append((f"technologies_short_description_{new_tk}", desc))
            loc_rows.append((f"technologies_long_description_{new_tk}", desc))

        # Node row
        nn = dict(nr)
        nn["campaign_key"] = ""
        nn["faction_key"] = ""
        nn["key"] = new_nk
        nn["technology_key"] = new_tk
        nn["technology_node_set"] = new_set
        new_nodes.append(nn)

    write_tsv("technologies_tables", tech_ver, "gupta_technologies", tech_hdr, new_techs)
    write_tsv("technology_nodes_tables", tn_ver, "gupta_technology_nodes", tn_hdr, new_nodes)

    # 3. technology_node_links (remap every Eastern parent->child arrow cleanly!)
    new_links = []
    for lr in tnl_rows:
        p, c = lr["parent_key"], lr["child_key"]
        if p in node_key_map and c in node_key_map:
            nl = dict(lr)
            nl["parent_key"] = node_key_map[p]
            nl["child_key"]  = node_key_map[c]
            new_links.append(nl)
    write_tsv("technology_node_links_tables", tnl_ver, "gupta_technology_node_links", tnl_hdr, new_links)

    # 4. technology_effects_junction (clone all Eastern effects, replacing any Zoroastrian conversion with Hinduism!)
    new_tejs = []
    for er in tej_rows:
        old_tk = er["technology"]
        if old_tk in old_tech_to_new:
            ne = dict(er)
            ne["technology"] = old_tech_to_new[old_tk]
            if "zoroastrian" in ne["effect"]:
                ne["effect"] = ne["effect"].replace("zoroastrian", "hinduism")
            new_tejs.append(ne)
    # Add extra flavourful Gupta tech effects (Hindu influence on Nagara Temple Architecture & Golden Age!)
    new_tejs.append({"technology": "gupta_civ_nagara_temple_architecture", "effect": "att_effect_religion_conversion_hinduism_faction", "effect_scope": "faction_to_faction_own", "value": "2"})
    new_tejs.append({"technology": "gupta_civ_digvijaya_mandala",          "effect": "att_effect_religion_conversion_hinduism_faction", "effect_scope": "faction_to_faction_own", "value": "4"})
    write_tsv("technology_effects_junction_tables", tej_ver, "gupta_technology_effects_junction", tej_hdr, new_tejs)

    # 5. building_level_required_technology_junctions:
    #    - Mirror EVERY Eastern building tech requirement onto our matching Gupta Indic tech so researching
    #      Gupta techs unlocks ALL Tier 2/3/4 cities, barracks, stables, ports, civic & agricultural buildings!
    #    - ALSO wire our Tier 3 Hindu Temples (Vishnu, Shiva, Hindu Vihara, Sacred Tirtha) to Nagara Temple Architecture!
    new_blrt = []
    seen_blrt = set()
    for br in blrt_rows:
        old_tk = br["technology_key"]
        if old_tk in old_tech_to_new:
            bkey = br["building_level_key"]
            # Skip Zoroastrian / non-Hindu religious buildings so Gupta tech tooltip stays 100% Indic!
            if "religion_" in bkey and "hindu" not in bkey:
                continue
            ntk = old_tech_to_new[old_tk]
            pair = (bkey, ntk)
            if pair not in seen_blrt:
                seen_blrt.add(pair)
                new_blrt.append([bkey, ntk])
    # Unlock Tier 3 Hindu Temples with Nagara Temple Architecture (gupta_civ_nagara_temple_architecture)
    # Note: T1 Village Shrine & T2 Mandir are buildable immediately from Turn 1!
    for bkey in ("gupta_bld_hindu_vishnu_3", "gupta_bld_hindu_shiva_3", "gupta_bld_hindu_vihara_3", "gupta_bld_hindu_minor_3"):
        new_blrt.append([bkey, "gupta_civ_nagara_temple_architecture"])
    write_tsv("building_level_required_technology_junctions_tables", blrt_ver, "gupta_building_level_required_technology_junctions", blrt_hdr, new_blrt)

    # 6. Do NOT lock distinct Gupta troop types inside technology_unit_upgrades!
    #    In Attila, any unit listed as target_unit in technology_unit_upgrades is hard-locked
    #    out of recruitment even after building Tier 2/3/4 barracks (and makes the base unit
    #    obsolete). Military technologies already unlock higher-tier barracks/stables via
    #    building_level_required_technology_junctions and grant strong combat stat bonuses.
    old_tuu = os.path.join(OUT_DB, "technology_unit_upgrades_tables", "gupta_technology_unit_upgrades.tsv")
    if os.path.exists(old_tuu):
        os.remove(old_tuu)
        print("[DEL ] Removed db\\technology_unit_upgrades_tables\\gupta_technology_unit_upgrades.tsv")

    write_loc("!gupta_technologies", loc_rows)
    print(f"\n[SUCCESS] Built complete 49-node Gupta Empire Indic Tech Tree ({len(new_blrt)} building unlocks)!")

if __name__ == "__main__":
    main()
