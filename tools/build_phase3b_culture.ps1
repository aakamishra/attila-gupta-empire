<#
.SYNOPSIS
    Generates Phase 3B Complete Cultural & Political Overhaul DB TSVs & Localization:
      - Sanskrit Ministerial Offices (Maharajadhiraja, Kumaramatya, Bhandagaradhikrita,
        Mahabaladhikrita, Mahashvapati, Mahadandanayaka, Mahasenapati) scoped to att_fact_makran
      - Gupta Agent Titles (Purohita, Guptachara, Yoddha Champion) scoped to att_fact_makran
      - 4 Custom Hindu Provincial Edicts (Dharma-Vijaya, Shreni Guild Charter, Chaturanga Muster,
        Vidyapeetha Patronage) gated to att_rel_hinduism
      - 100% Gupta Settlement & Port Garrisons (armed_citizenry_units_to_unit_groups_junctions)
      - Imperial Trade Route from India (+3,000 trade wealth on Pura: gupta_bundle_india_trade_route)
      - Grand Campaign Faction Descriptions (start_pos_factions_description_2120156311)
      - Scripted Campaign Incident (Turn-1 Western Expedition) & Dilemma (Patronage of Dharma)
#>
$ErrorActionPreference = "Stop"
$modRoot = Split-Path -Parent $PSScriptRoot
$refDb   = Join-Path $modRoot "vanilla_ref\db"
$outDb   = Join-Path $modRoot "db"
$outLoc  = Join-Path $modRoot "text\db"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Read-VanillaTable([string]$tableName, [string]$fileName) {
    $path = Join-Path $refDb "$tableName\$fileName.tsv"
    if (-not (Test-Path $path)) { throw "Missing vanilla ref TSV: $path" }
    $lines = Get-Content -Path $path -Encoding UTF8
    $headers = [string[]]($lines[0] -split "`t")
    $metaParts = ($lines[1] -split "`t")[0] -split ";"
    return @{ Headers = $headers; Table = $tableName; Version = $metaParts[1]; Lines = $lines }
}

function Clone-VanillaRow($tbl, [string]$colName, [string]$matchValue) {
    $idx = [Array]::IndexOf($tbl.Headers, $colName)
    if ($idx -lt 0) { throw "Column '$colName' not found in $($tbl.Table)" }
    for ($i = 2; $i -lt $tbl.Lines.Count; $i++) {
        $cols = $tbl.Lines[$i] -split "`t"
        if ($cols[$idx] -eq $matchValue) {
            $rec = [ordered]@{}
            for ($c = 0; $c -lt $tbl.Headers.Count; $c++) { $rec[$tbl.Headers[$c]] = $cols[$c] }
            return $rec
        }
    }
    throw "Row with $colName='$matchValue' not found in $($tbl.Table)"
}

function Set-Field($rec, [string]$colName, [string]$val) {
    if (-not $rec.Contains($colName)) { throw "Column '$colName' does not exist in record!" }
    $rec[$colName] = $val
}

function Write-ModTsv($tbl, [string]$customTableFileName, [object[]]$rows) {
    $dir = Join-Path $outDb $tbl.Table
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    $outPath = Join-Path $dir "$customTableFileName.tsv"
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine(($tbl.Headers -join "`t"))
    $metaPrefix = "#$($tbl.Table);$($tbl.Version);db/$($tbl.Table)/$customTableFileName"
    $tabs = "`t" * ($tbl.Headers.Count - 1)
    [void]$sb.AppendLine("$metaPrefix$tabs")
    foreach ($r in $rows) {
        if ($r -is [System.Collections.IDictionary]) {
            $vals = foreach ($h in $tbl.Headers) { $r[$h] }
            [void]$sb.AppendLine(($vals -join "`t"))
        } else {
            [void]$sb.AppendLine(($r -join "`t"))
        }
    }
    [IO.File]::WriteAllText($outPath, $sb.ToString(), $utf8NoBom)
    Write-Host "[GEN] db\$($tbl.Table)\$customTableFileName.tsv ($($rows.Count) rows)" -ForegroundColor Green
}

function Write-LocTsv([string]$customLocName, [object[]]$entries) {
    New-Item -ItemType Directory -Path $outLoc -Force | Out-Null
    $outPath = Join-Path $outLoc "$customLocName.loc.tsv"
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine("key`ttext`ttooltip")
    [void]$sb.AppendLine("#Loc;1;text/db/$customLocName.loc`t`t")
    foreach ($e in $entries) { [void]$sb.AppendLine("$($e[0])`t$($e[1])`ttrue") }
    [IO.File]::WriteAllText($outPath, $sb.ToString(), $utf8NoBom)
    Write-Host "[LOC] text\db\$customLocName.loc.tsv ($($entries.Count) entries)" -ForegroundColor Cyan
}

$locRows = @()

# ==============================================================================
# 1. SANSKRIT MINISTERIAL OFFICES (faction_key = att_fact_makran — zero Sassanid bleed!)
# ==============================================================================
$mpcdTbl = Read-VanillaTable "ministerial_positions_culture_details_tables" "ministerial_positions_culture_details"
# Columns: culture_key, faction_key, localised_string_key, ministerial_position_key, subculture_key, unique_id, campaign
$officeRows = @(
    @("", "att_fact_makran", "gupta_minister_string_maharajadhiraja",      "faction_leader",                           "", "90001", ""),
    @("", "att_fact_makran", "gupta_minister_string_1_kumaramatya",        "att_minister_eastern_1_castellan",         "", "90002", ""),
    @("", "att_fact_makran", "gupta_minister_string_2_bhandagaradhikrita", "att_minister_eastern_2_master_supplies",   "", "90003", ""),
    @("", "att_fact_makran", "gupta_minister_string_3_mahabaladhikrita",   "att_minister_eastern_3_master_infantry",   "", "90004", ""),
    @("", "att_fact_makran", "gupta_minister_string_4_mahashvapati",       "att_minister_eastern_4_master_horse",      "", "90005", ""),
    @("", "att_fact_makran", "gupta_minister_string_5_mahadandanayaka",    "att_minister_eastern_5_master_guard",      "", "90006", ""),
    @("", "att_fact_makran", "gupta_minister_string_6_mahasenapati",       "att_minister_eastern_6_supreme_commander", "", "90007", "")
)
Write-ModTsv $mpcdTbl "gupta_ministerial_positions_culture_details" $officeRows

$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_maharajadhiraja",      "Maharajadhiraja"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_1_kumaramatya",        "Kumaramatya"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_2_bhandagaradhikrita", "Bhandagaradhikrita"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_3_mahabaladhikrita",   "Mahabaladhikrita"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_4_mahashvapati",       "Mahashvapati"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_5_mahadandanayaka",    "Mahadandanayaka"))
$locRows += ,(@("ministerial_positions_strings_on_screen_gupta_minister_string_6_mahasenapati",       "Mahasenapati"))

# ==============================================================================
# 2. GUPTA AGENT TITLES (faction-scoped overrides: Purohita, Guptachara, Yoddha Champion)
# ==============================================================================
$asfoTbl = Read-VanillaTable "agent_string_faction_overrides_tables" "agent_string_faction_overrides"
# Columns: agent, faction, gender, icon_path, id, religion
Write-ModTsv $asfoTbl "gupta_agent_string_faction_overrides" @(
    @("dignitary", "att_fact_makran", "b", "", "90001", ""),
    @("spy",       "att_fact_makran", "b", "", "90002", ""),
    @("champion",  "att_fact_makran", "b", "", "90003", "")
)
$locRows += ,(@("agent_string_faction_overrides_name_override_90001", "Acharya"))
$locRows += ,(@("agent_string_faction_overrides_name_override_90002", "Guptachara"))
$locRows += ,(@("agent_string_faction_overrides_name_override_90003", "Yoddha Champion"))

# ==============================================================================
# 3. 100% GUPTA SETTLEMENT & PORT GARRISONS (armed_citizenry_units_to_unit_groups_junctions)
#    Uses att_gupta permission isolation -> ZERO bleed onto Sassanids!
# ==============================================================================
$acTbl = Read-VanillaTable "armed_citizenry_units_to_unit_groups_junctions_tables" "armed_citizenry_units_to_unit_groups_junctions"
# Columns: id, priority, unit, unit_group
Write-ModTsv $acTbl "gupta_armed_citizenry_units_to_unit_groups_junctions" @(
    # Land settlement garrison groups
    @("90101", "10", "gupta_forest_levy_spearmen",   "att_est_persian_levy"),
    @("90102", "10", "gupta_khandadhara",            "att_est_paighan_band"),
    @("90103", "10", "gupta_gujarat_shield_bearers", "att_est_persian_brigade"),
    @("90104", "10", "gupta_dhanurdhara",            "att_est_persian_bows"),
    @("90105", "10", "gupta_royal_khadgadhara",      "att_est_royal_persian_archers"),
    @("90106", "10", "gupta_deccan_skirmishers",     "att_est_persian_scouts"),
    @("90107", "10", "gupta_ashvarohi",              "att_est_savaran_cavalry"),
    @("90108", "10", "gupta_ashvarohi",              "att_est_persian_cataphracts"),
    @("90109", "10", "gupta_indian_war_elephants",   "att_est_pushtighban_cataphracts"),
    @("90110", "10", "gupta_indian_war_elephants",   "att_est_zhayedan_immortal_cavalry"),
    # Naval port garrison groups (Nau-Bala)
    @("90111", "10", "gupta_shp_coastal_dhow",       "att_shp_eas_hurlers_dro_light"),
    @("90112", "10", "gupta_shp_dhanurdhara_dhow",   "att_shp_sas_light_marines_dro_light_fs"),
    @("90113", "10", "gupta_shp_gujarat_boarders",   "att_shp_eas_boatmen_dro_heavy"),
    @("90114", "10", "gupta_shp_barygaza_siege_barge","att_shp_eas_artillery_dro_heavy")
)

# ==============================================================================
# 4. EFFECT BUNDLES: INDIA TRADE ROUTE (+3,000) + 4 HINDU EDICTS + 3 DILEMMA PATRONAGES
# ==============================================================================
$ebTbl = Read-VanillaTable "effect_bundles_tables" "effect_bundles"
$newBundles = @(
    @{ Key="gupta_bundle_india_trade_route"; Base="att_bundle_eos_inspired_farmers"
       Title="Imperial Trade Route from India"
       Desc="Monsoon fleets from Barygaza and overland caravans from Pataliputra pour silk, spices, ivory, and gold directly into Pura, funding Chandragupta II's western expedition with 3,000 trade income." },
    @{ Key="gupta_bundle_edict_dharma_vijaya"; Base="att_bundle_edict_zoroastrian_pursuit_truth"
       Title="Dharma-Vijaya"
       Desc="Royal inscriptions, charitable donations, and Vedic recitations spread Sanatan Dharma and calm frontier unrest." },
    @{ Key="gupta_bundle_edict_shreni_charter"; Base="att_sands_bundle_edict_trade"
       Title="Shreni Guild Charter"
       Desc="Empowers Indian merchant shrenis to finance maritime shipping, markets, and civic building across the province." },
    @{ Key="gupta_bundle_edict_chaturanga_muster"; Base="att_bundle_edict_eastern_mass_conscription"
       Title="Chaturanga Muster"
       Desc="Calls up the four-fold Chaturanga levy - infantry, archers, cavalry, and elephants - at reduced muster cost." },
    @{ Key="gupta_bundle_edict_vidyapeetha"; Base="att_bundle_edict_eastern_enlightenment"
       Title="Vidyapeetha Patronage"
       Desc="Supports imperial astronomers, mathematicians, physicians, and stepwell engineers across the province." },
    @{ Key="gupta_bundle_patron_vishnu"; Base="att_bundle_rel_zoroastrian"
       Title="Vaishnava Shreni Patronage"
       Desc="Royal patronage of Vishnu's temples strengthens maritime trade guilds and imperial customs revenue." },
    @{ Key="gupta_bundle_patron_shiva"; Base="att_bundle_rel_zoroastrian"
       Title="Shaiva Martial Orders"
       Desc="Warrior devotees blessed in Shiva's name march with iron discipline and lower campaign upkeep." },
    @{ Key="gupta_bundle_patron_vihara"; Base="att_bundle_rel_zoroastrian"
       Title="Vidyapeetha Scholarship"
       Desc="Endowments to Hindu Viharas accelerate imperial philosophy, astronomy, and civic order." }
)
$ebRows = @()
foreach ($nb in $newBundles) {
    $r = Clone-VanillaRow $ebTbl "key" $nb.Base
    Set-Field $r "key" $nb.Key
    Set-Field $r "localised_title" $nb.Title
    Set-Field $r "localised_description" $nb.Desc
    if ($nb.Base -eq "att_bundle_rel_zoroastrian") { Set-Field $r "ui_icon" "religion_hinduism_positive.png" }
    $ebRows += $r
    $locRows += ,(@("effect_bundles_localised_title_$($nb.Key)",       $nb.Title))
    $locRows += ,(@("effect_bundles_localised_description_$($nb.Key)", $nb.Desc))
}
Write-ModTsv $ebTbl "gupta_phase3b_effect_bundles" $ebRows

# Verified (effect, effect_scope) pairs for every bundle!
$ebeTbl = Read-VanillaTable "effect_bundles_to_effects_junctions_tables" "effect_bundles_to_effects_junctions"
Write-ModTsv $ebeTbl "gupta_phase3b_effect_bundles_to_effects_junctions" @(
    # Imperial Trade Route from India (applied to att_reg_makran_pura; +3,000 gold/turn delivered via gupta_empire.lua while Pura is held!)
    @("gupta_bundle_india_trade_route", "att_effect_economy_gdp_mod_commerce_all",                  "region_to_region_own_provincewide","15",   "start_turn_completed"),
    @("gupta_bundle_india_trade_route", "att_effect_public_order_events",                           "province_to_province_own",         "2",    "start_turn_completed"),
    # Edict 1: Dharma-Vijaya
    @("gupta_bundle_edict_dharma_vijaya", "att_effect_religion_conversion_hinduism",                "province_to_region_own",           "4",    "start_turn_completed"),
    @("gupta_bundle_edict_dharma_vijaya", "att_effect_public_order_events",                         "province_to_province_own",         "4",    "start_turn_completed"),
    # Edict 2: Shreni Guild Charter
    @("gupta_bundle_edict_shreni_charter", "att_effect_economy_gdp_mod_commerce_all",               "region_to_region_own_provincewide","15",   "start_turn_completed"),
    @("gupta_bundle_edict_shreni_charter", "att_effect_edict_rome_east_urbanisation_construction_cost","province_to_region_own",        "-10",  "start_turn_completed"),
    # Edict 3: Chaturanga Muster
    @("gupta_bundle_edict_chaturanga_muster", "att_effect_edict_eastern_mass_conscription_recruitment_points", "province_to_province_own", "1",   "start_turn_completed"),
    @("gupta_bundle_edict_chaturanga_muster", "att_effect_edict_eastern_mass_conscription_non_mercenary_cost", "province_to_province_own", "-10", "start_turn_completed"),
    # Edict 4: Vidyapeetha Patronage
    @("gupta_bundle_edict_vidyapeetha", "att_effect_edict_eastern_enlightenment_civic_research",    "province_to_faction",              "4",    "start_turn_completed"),
    @("gupta_bundle_edict_vidyapeetha", "att_effect_edict_eastern_enlightenment_sanitation",        "province_to_region_own",           "3",    "start_turn_completed"),
    # Dilemma Patronage Bundles (10 turns)
    @("gupta_bundle_patron_vishnu", "att_effect_economy_gdp_mod_commerce_all",                      "faction_to_region_own",            "15",   "start_turn_completed"),
    @("gupta_bundle_patron_vishnu", "att_effect_economy_trade_tariff_mod",                          "faction_to_faction_own",           "10",   "start_turn_completed"),
    @("gupta_bundle_patron_shiva",  "att_effect_force_unit_stat_morale",                            "faction_to_force_own",             "10",   "start_turn_completed"),
    @("gupta_bundle_patron_shiva",  "att_effect_force_all_campaign_recruitment_cost_all",           "faction_to_force_own",             "-10",  "start_turn_completed"),
    @("gupta_bundle_patron_vihara", "att_effect_technology_research_points_mod_civil",              "faction_to_faction_own",           "15",   "start_turn_completed"),
    @("gupta_bundle_patron_vihara", "att_effect_public_order_events",                               "faction_to_province_own",          "3",    "start_turn_completed")
)

# Register the 4 Hindu Provincial Edicts (gated strictly to att_rel_hinduism!)
$pirTbl = Read-VanillaTable "provincial_initiative_records_tables" "provincial_initiative_records"
# Columns: effect_bundle, key, order, icon_path, campaign_vfx_id, religion_restriction
Write-ModTsv $pirTbl "gupta_provincial_initiative_records" @(
    @("gupta_bundle_edict_dharma_vijaya",     "gupta_edict_dharma_vijaya",     "1", "gupta_edict_dharma_vijaya",               "settlement_province_edict_religious",     "att_rel_hinduism"),
    @("gupta_bundle_edict_shreni_charter",    "gupta_edict_shreni_charter",    "2", "att_edict_barbarian_resettlement",        "settlement_province_edict_non_religious", "att_rel_hinduism"),
    @("gupta_bundle_edict_chaturanga_muster", "gupta_edict_chaturanga_muster", "3", "att_edict_eastern_mass_conscription",     "settlement_province_edict_non_religious", "att_rel_hinduism"),
    @("gupta_bundle_edict_vidyapeetha",       "gupta_edict_vidyapeetha",       "4", "att_edict_eastern_enlightenment",         "settlement_province_edict_non_religious", "att_rel_hinduism")
)
$pitsTbl = Read-VanillaTable "provincial_initiatives_to_subculture_junctions_tables" "provincial_initiatives_to_subculture_junctions"
Write-ModTsv $pitsTbl "gupta_provincial_initiatives_to_subculture_junctions" @(
    @("gupta_edict_dharma_vijaya",     "att_sub_cult_eastern_sassanid"),
    @("gupta_edict_shreni_charter",    "att_sub_cult_eastern_sassanid"),
    @("gupta_edict_chaturanga_muster", "att_sub_cult_eastern_sassanid"),
    @("gupta_edict_vidyapeetha",       "att_sub_cult_eastern_sassanid")
)
$locRows += ,(@("provincial_initiative_records_localised_name_gupta_edict_dharma_vijaya",     "Dharma-Vijaya"))
$locRows += ,(@("provincial_initiative_records_localised_name_gupta_edict_shreni_charter",    "Shreni Guild Charter"))
$locRows += ,(@("provincial_initiative_records_localised_name_gupta_edict_chaturanga_muster", "Chaturanga Muster"))
$locRows += ,(@("provincial_initiative_records_localised_name_gupta_edict_vidyapeetha",       "Vidyapeetha Patronage"))

# ==============================================================================
# 5. SCRIPTED INCIDENT (TURN 1) & POLITICAL/RELIGIOUS DILEMMA (TURN 2)
# ==============================================================================
$incTbl = Read-VanillaTable "incidents_tables" "incidents"
# Columns: generate, key, ui_icon, ui_image, prioritised, event_category
Write-ModTsv $incTbl "gupta_incidents" @(
    ,@("false", "gupta_incident_western_expedition", "message_generic_news.png", "gupta_evpic_western_expedition", "true", "Political")
)
$iojTbl = Read-VanillaTable "cdir_events_incident_option_junctions_tables" "cdir_events_incident_option_junctions"
Write-ModTsv $iojTbl "gupta_cdir_events_incident_option_junctions" @(
    @("90101", "gupta_incident_western_expedition", "CND_CAMPAIGN",    "main_attila"),
    @("90102", "gupta_incident_western_expedition", "GEN_TARGET_NONE", ""),
    @("90103", "gupta_incident_western_expedition", "VAR_CHANCE",      "100")
)
$ipTbl = Read-VanillaTable "cdir_events_incident_payloads_tables" "cdir_events_incident_payloads"
Write-ModTsv $ipTbl "gupta_cdir_events_incident_payloads" @(
    ,@("90101", "gupta_incident_western_expedition", "TEXT_DISPLAY", "LOOKUP[att_choice_issued_dummy]")
)
$locRows += ,(@("incidents_localised_title_gupta_incident_western_expedition", "Mahasenapati Amrakardava's Western Expedition"))
$locRows += ,(@("incidents_localised_description_gupta_incident_western_expedition", "Having crushed the Western Kshatrapas of Gujarat under Emperor Chandragupta II Vikramaditya, the victorious field general Mahasenapati Amrakardava and Minister Virasena have marched west to unify all of Makran under the Garuda banner. From Pura, overland caravans and monsoon fleets from Pataliputra and Barygaza sustain the expeditionary treasury, while friendly merchants in Aksum, Himyar, and Constantinople welcome Gupta trade. Yet Sassanid Persia broods to the west, and the White Huns raid the northern passes. Raise Hindu shrines, marshal the Chaturanga host, and carry the Golden Age of Dharma across the western seas!"))

$dilTbl = Read-VanillaTable "dilemmas_tables" "dilemmas"
# Columns: generate, key, localised_description, localised_title, ui_icon, ui_image, prioritized, event_category
Write-ModTsv $dilTbl "gupta_dilemmas" @(
    ,@("false", "gupta_dilemma_patronage_of_dharma",
       "With all of Makran secured for the Gupta Empire, emissaries from three great pillars of Indian society await Mahasenapati Amrakardava's endowment in Pura. Vaishnava merchant shrenis seek charters for Arabian Sea trade, Shaiva martial ascetics offer to temper our frontline legions, and learned acharyas petition to establish a grand Hindu Vihara. Whom shall the Western Expedition favour first?",
       "Royal Patronage of Sanatan Dharma",
       "message_generic_news.png", "gupta_evpic_patronage_dharma", "true", "Political")
)
$dojTbl = Read-VanillaTable "cdir_events_dilemma_option_junctions_tables" "cdir_events_dilemma_option_junctions"
Write-ModTsv $dojTbl "gupta_cdir_events_dilemma_option_junctions" @(
    @("gupta_dilemma_patronage_of_dharma", "90201", "CND_CAMPAIGN",    "main_attila"),
    @("gupta_dilemma_patronage_of_dharma", "90202", "GEN_TARGET_NONE", ""),
    @("gupta_dilemma_patronage_of_dharma", "90203", "VAR_CHANCE",      "100")
)
$dpTbl = Read-VanillaTable "cdir_events_dilemma_payloads_tables" "cdir_events_dilemma_payloads"
Write-ModTsv $dpTbl "gupta_cdir_events_dilemma_payloads" @(
    @("FIRST",  "gupta_dilemma_patronage_of_dharma", "90201", "TREASURY", "AMOUNT[500]"),
    @("SECOND", "gupta_dilemma_patronage_of_dharma", "90202", "TREASURY", "AMOUNT[-500]"),
    @("THIRD",  "gupta_dilemma_patronage_of_dharma", "90203", "TREASURY", "AMOUNT[-500]")
)
$locRows += ,(@("dilemmas_localised_title_gupta_dilemma_patronage_of_dharma", "Royal Patronage of Sanatan Dharma"))
$locRows += ,(@("dilemmas_localised_description_gupta_dilemma_patronage_of_dharma", "With all of Makran secured for the Gupta Empire, emissaries from three great pillars of Indian society await Mahasenapati Amrakardava's endowment in Pura. Vaishnava merchant shrenis seek charters for Arabian Sea trade, Shaiva martial ascetics offer to temper our frontline legions, and learned acharyas petition to establish a grand Hindu Vihara. Whom shall the Western Expedition favour first?"))

$dcdTbl = Read-VanillaTable "cdir_events_dilemma_choice_details_tables" "cdir_events_dilemma_choice_details"
Write-ModTsv $dcdTbl "gupta_cdir_events_dilemma_choice_details" @(
    @("FIRST",  "gupta_dilemma_patronage_of_dharma"),
    @("SECOND", "gupta_dilemma_patronage_of_dharma"),
    @("THIRD",  "gupta_dilemma_patronage_of_dharma")
)
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_label_gupta_dilemma_patronage_of_dharmaFIRST",  "Patronize Vaishnava Shrenis"))
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_title_gupta_dilemma_patronage_of_dharmaFIRST",  "Vaishnava Maritime Guilds (+15% Commerce, +10% Trade Tariffs for 10 turns)"))
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_label_gupta_dilemma_patronage_of_dharmaSECOND", "Sponsor Shaiva Martial Orders"))
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_title_gupta_dilemma_patronage_of_dharmaSECOND", "Shaiva Warrior Discipline (+10 Morale, -10% Recruitment Cost for 10 turns)"))
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_label_gupta_dilemma_patronage_of_dharmaTHIRD",  "Endow the Hindu Viharas"))
$locRows += ,(@("cdir_events_dilemma_choice_details_localised_choice_title_gupta_dilemma_patronage_of_dharmaTHIRD",  "Vidyapeetha Scholars (+15% Civil Research, +3 Public Order for 10 turns)"))

# ==============================================================================
# 6. GRAND CAMPAIGN FACTION SELECT DESCRIPTIONS
# ==============================================================================
$locRows += ,(@("start_pos_factions_description_2120156311",
    "At the zenith of India's Golden Age in 395 AD, Emperor Chandragupta II Vikramaditya has dispatched his victorious western general Mahasenapati Amrakardava and Minister Virasena to secure all of Makran under the Garuda banner. Backed by lucrative monsoon and caravan trade routes from Pataliputra and Barygaza, the Gupta Expedition commands fearsome bamboo longbowmen, armoured war elephants, and a seasoned Arabian Sea fleet - poised to challenge Sassanid Persia and the White Huns while expanding trade with Aksum, Himyar, and Constantinople."))
$locRows += ,(@("start_pos_factions_long_description_2120156311",
    "In 395 AD, while the Roman Empire fractures and nomadic hordes sweep across Eurasia, the Gupta Empire stands at the height of India's Classical Golden Age. From Pataliputra, Maharajadhiraja Chandragupta II Vikramaditya presides over an era of flourishing Sanskrit literature, astronomy, mathematics, metallurgy, and Indian Ocean commerce.\n\nFollowing the decisive campaign against the Western Kshatrapas of Gujarat and Saurashtra, Chandragupta II has appointed his storied field general Mahasenapati Amrakardava - celebrated in inscription as victor of many battles - alongside Minister of War Virasena to lead a bold western expedition across Makran from Harmosia to Pura. Freed from Sassanid hegemony and sustained by an imperial trade corridor back to India, Gupta merchants already sail alongside Aksumite, Himyarite, and Eastern Roman ships across the Arabian Sea.\n\nYet danger looms on every frontier. To the north, the Kidarite White Huns threaten the mountain passes; to the west, the Sassanid King of Kings watches Makran with jealous eyes. Command the four-fold Chaturanga army - Dhanurdhara bamboo longbowmen, Royal Khadgadhara, Ashvarohi heavy cavalry, and armoured Indian war elephants - and carry the Golden Age of Sanatan Dharma across the West!"))

Write-LocTsv "!gupta_phase3b_culture" $locRows
Write-Host "`nAll Phase 3B Cultural, Political, Garrison, Edict & Event TSVs generated!" -ForegroundColor Yellow
