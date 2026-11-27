#!/usr/bin/env python3
"""
Overrides all 59 Eastern-Sassanid subculture military force legacy names (36 armies + 23 fleets)
in text/db/!gupta_force_names.loc.tsv with authentic Classical Indian Gupta Army (Chaturanga)
and Naval Fleet (Nau-Bala) names — zero Persian/Zoroastrian/Darius/Xerxes/Shah/Ctesiphon names,
and zero caste references!
"""
import os

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
OUT_LOC = os.path.join(ROOT, "text", "db", "!gupta_force_names.loc.tsv")

# Exact vanilla keys for att_sub_cult_eastern_sassanid in text\db\military_force_legacy_names.loc
FORCE_NAMES = {
    # --- 23 NAVAL FLEET LEGACY NAMES (Nau-Bala) ---
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_caucasian_guardians_pontosatt_sub_cult_eastern_sassanid": "Garuda Fleet of Barygaza",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_avan_deliverersatt_sub_cult_eastern_sassanid": "The Monsoon Armada",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_nerieds_friendsatt_sub_cult_eastern_sassanid": "Varuna's Trident",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_prows_righteousatt_sub_cult_eastern_sassanid": "Saffron Sails of Gujarat",
    "military_force_legacy_names_localised_name_att_legacy_navy_eastern_sassanid_sea_dragonsatt_sub_cult_eastern_sassanid": "Sea-Hawks of Makran",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_sea_chosenatt_sub_cult_eastern_sassanid": "Lords of the Western Sea",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_dagon_willatt_sub_cult_eastern_sassanid": "Waves of Vikramaditya",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_caucasian_argonaut_childrenatt_sub_cult_eastern_sassanid": "The Tides of Dawn",
    "military_force_legacy_names_localised_name_att_legacy_navy_eastern_sassanid_dagon_willatt_sub_cult_eastern_sassanid": "Sindhu Sea-Guard",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_zoroaster_faithfulatt_sub_cult_eastern_sassanid": "Saurashtra Raiders",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_terror_charybdisatt_sub_cult_eastern_sassanid": "Storm-Riders of the Arabian Sea",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_waves_furyatt_sub_cult_eastern_sassanid": "Gilded Prows of Pataliputra",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_tides_crimsonatt_sub_cult_eastern_sassanid": "Trident of the South",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_tide_scourgeatt_sub_cult_eastern_sassanid": "Sails of the Golden Age",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_serpents_seaatt_sub_cult_eastern_sassanid": "Pearl-Coast Squadron",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_champions_amphitriteatt_sub_cult_eastern_sassanid": "Watchers of Harmosia",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_caucasian_dagon_willatt_sub_cult_eastern_sassanid": "Vanguard of the Monsoon",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_waves_faithfulatt_sub_cult_eastern_sassanid": "Crimson-Sailed Dhows",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_darius_prideatt_sub_cult_eastern_sassanid": "Serpents of the Sindhu",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_terror_scyllaatt_sub_cult_eastern_sassanid": "Shield of the Sea-Lanes",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_storm_lordsatt_sub_cult_eastern_sassanid": "Tempest of Dwarka",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_heralds_tritonatt_sub_cult_eastern_sassanid": "Star-Navigators of Bharuch",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_salamis_grudgeatt_sub_cult_eastern_sassanid": "Conquerors of the Tides",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_burning_watersatt_sub_cult_eastern_sassanid": "Fire-Ships of Gujarat",
    "military_force_legacy_names_localised_name_att_legacy_navy_barbarian_eastern_sassanid_sails_flameatt_sub_cult_eastern_sassanid": "Saffron Fleet of Dharma",

    # --- 34 ARMY LEGACY NAMES (Chaturanga) ---
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_verethragna_furyatt_sub_cult_eastern_sassanid": "Vanguard of Vikramaditya",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_rostam_companionsatt_sub_cult_eastern_sassanid": "Lions of Pataliputra",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_army_immortalsatt_sub_cult_eastern_sassanid": "The Chaturanga Expedition",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_immortalsatt_sub_cult_eastern_sassanid": "The Saffron Banner Host",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_first_menatt_sub_cult_eastern_sassanid": "Garuda's Wrath",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_ctesiphon_prideatt_sub_cult_eastern_sassanid": "Shield of Sanatan Dharma",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_shah_menatt_sub_cult_eastern_sassanid": "The Khanda Phalanx",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_executors_fireatt_sub_cult_eastern_sassanid": "Thunder of Ashvarohi",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_manticore_clawsatt_sub_cult_eastern_sassanid": "Tusked Host of Magadha",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_champions_fireatt_sub_cult_eastern_sassanid": "Defenders of Pura",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_xerxes_vengeanceatt_sub_cult_eastern_sassanid": "Blades of Ujjain",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_watchmenatt_sub_cult_eastern_sassanid": "Watchers of the Western Pass",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_champions_fire_victoryatt_sub_cult_eastern_sassanid": "Banners of the Golden Age",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_executors_fire_purposeatt_sub_cult_eastern_sassanid": "Iron Guard of Gujarat",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_ishtar_championsatt_sub_cult_eastern_sassanid": "Fury of the Monsoon",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_zoroaster_flamesatt_sub_cult_eastern_sassanid": "Arrows of Dhanurveda",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_light_bringersatt_sub_cult_eastern_sassanid": "The Heralds of Dawn",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_flames_pruifyingatt_sub_cult_eastern_sassanid": "Emperor's Right Hand",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_brothers_armsatt_sub_cult_eastern_sassanid": "Brothers of the Garuda",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_warriors_fireatt_sub_cult_eastern_sassanid": "Riders of Sindhu",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_warriors_fire_firesatt_sub_cult_eastern_sassanid": "Stalwarts of the Deccan",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_heralds_fire_celerityatt_sub_cult_eastern_sassanid": "Lancers of Kamboja",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_fire_chargeatt_sub_cult_eastern_sassanid": "Unbroken Wall of Mathura",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_forgotten_warriorsatt_sub_cult_eastern_sassanid": "Sentinels of the Frontier",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_noble_conflagrationatt_sub_cult_eastern_sassanid": "War-Elephants of Prayaga",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_fire_steelatt_sub_cult_eastern_sassanid": "Wootz Steel of the Ganges",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_truth_bearersatt_sub_cult_eastern_sassanid": "Heralds of Dharma-Vijaya",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_heroes_menatt_sub_cult_eastern_sassanid": "Champions of the Western March",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_xerxes_scionsatt_sub_cult_eastern_sassanid": "Vengeance of Samudragupta",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_all_consumingatt_sub_cult_eastern_sassanid": "Swords of Avanti",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_stone_cuttersatt_sub_cult_eastern_sassanid": "Storm of the Indus",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_watchatt_sub_cult_eastern_sassanid": "Guardians of the Royal Standard",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_heralds_fireatt_sub_cult_eastern_sassanid": "Lions of the Frontier",
    "military_force_legacy_names_localised_name_att_legacy_eastern_sassanid_serpent_eyesatt_sub_cult_eastern_sassanid": "The Unyielding Host",
}

def main():
    os.makedirs(os.path.dirname(OUT_LOC), exist_ok=True)
    lines = [
        "key\ttext\ttooltip",
        "#Loc;1;text/db/!gupta_force_names.loc\t\t",
    ]
    for k, v in FORCE_NAMES.items():
        gk = k.replace("att_sub_cult_eastern_sassanid", "att_sub_cult_eastern_gupta")
        lines.append(f"{gk}\t{v}\ttrue")
    open(OUT_LOC, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"[LOC ] Generated text\\db\\!gupta_force_names.loc.tsv ({len(FORCE_NAMES)} Gupta army & fleet legacy names)")

if __name__ == "__main__":
    main()
