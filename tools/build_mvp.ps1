<#
.SYNOPSIS
    Generates all Phase 1 (Makran -> Gupta Empire Rebrand), Phase 2A (Gupta Dhanurdhara),
    and Phase 2B (Core Gupta Roster — 7 additional kitbashed units) RPFM-compatible TSV files
    directly from verified vanilla_ref/ schemas.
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
    return @{
        Headers = $headers
        Table   = $tableName
        Version = $metaParts[1]
        Lines   = $lines
    }
}

function Clone-VanillaRow($tbl, [string]$colName, [string]$matchValue) {
    $idx = [Array]::IndexOf($tbl.Headers, $colName)
    if ($idx -lt 0) { throw "Column '$colName' not found in $($tbl.Table)" }
    for ($i = 2; $i -lt $tbl.Lines.Count; $i++) {
        $cols = $tbl.Lines[$i] -split "`t"
        if ($cols[$idx] -eq $matchValue) {
            $rec = [ordered]@{}
            for ($c = 0; $c -lt $tbl.Headers.Count; $c++) {
                $rec[$tbl.Headers[$c]] = $cols[$c]
            }
            return $rec
        }
    }
    throw "Row with $colName='$matchValue' not found in $($tbl.Table)"
}

function Set-Field($rec, [string]$colName, [string]$val) {
    if (-not $rec.Contains($colName)) {
        throw "Column '$colName' does not exist in record! Available: $($rec.Keys -join ', ')"
    }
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
    foreach ($e in $entries) {
        [void]$sb.AppendLine("$($e[0])`t$($e[1])`ttrue")
    }
    [IO.File]::WriteAllText($outPath, $sb.ToString(), $utf8NoBom)
    Write-Host "[LOC] text\db\$customLocName.loc.tsv ($($entries.Count) entries)" -ForegroundColor Cyan
}

# ==============================================================================
# PHASE 1: MAKRAN -> GUPTA EMPIRE REBRAND & CUSTOM BATTLE UNLOCK
# Rich Burnt Saffron (#B8520E), Deep Crimson (#7D1616), Warm Ivory (#F2E8D5)
# ==============================================================================

$factionsTbl = Read-VanillaTable "factions_tables" "factions"
$makran = Clone-VanillaRow $factionsTbl "key" "att_fact_makran"
Set-Field $makran "screen_name"           "Gupta Empire"
Set-Field $makran "screen_adjective"      "Gupta"
Set-Field $makran "attack_desc"           "You are attacking the Gupta Empire!"
Set-Field $makran "defend_desc"           "You are defending against the Gupta Empire!"
Set-Field $makran "mp_available"          "true"
Set-Field $makran "mp_available_naval"    "true"
Set-Field $makran "mp_force_gen_template" "att_mp_force_gen_sassanid"
Set-Field $makran "win_movie"             "att_eastern_win"
Set-Field $makran "military_group"        "att_gupta"
Set-Field $makran "name_group"            "900"
Set-Field $makran "unit_regiment_name_group" "900"
Set-Field $makran "ship_name_group"       "900"
Set-Field $makran "same_gov_type_revolution_flag_path" "data\ui\flags\MakranSeparatists"
Set-Field $makran "primary_colour_hex"    "B8520E"
Set-Field $makran "secondary_colour_hex"  "7D1616"
Set-Field $makran "card_colour_hex"       "7D1616"
Write-ModTsv $factionsTbl "!gupta_factions" @(,$makran)

$bannersTbl = Read-VanillaTable "faction_banners_tables" "faction_banners"
$makranBanner = Clone-VanillaRow $bannersTbl "key" "att_fact_makran"
Set-Field $makranBanner "primary_hex"   "B8520E"
Set-Field $makranBanner "secondary_hex" "7D1616"
Set-Field $makranBanner "tertiary_hex"  "F2E8D5"
Write-ModTsv $bannersTbl "!gupta_faction_banners" @(,$makranBanner)

$uniformsTbl = Read-VanillaTable "faction_uniform_colours_tables" "faction_uniform_colours"
$makranUniform = Clone-VanillaRow $uniformsTbl "faction_name" "att_fact_makran"
Set-Field $makranUniform "primary_colour_hex"   "B8520E"
Set-Field $makranUniform "secondary_colour_hex" "7D1616"
Set-Field $makranUniform "tertiary_colour_hex"  "F2E8D5"
Write-ModTsv $uniformsTbl "!gupta_faction_uniform_colours" @(,$makranUniform)

$groupingsTbl = Read-VanillaTable "groupings_military_tables" "groupings_military"
Write-ModTsv $groupingsTbl "gupta_groupings_military" @(,@("att_gupta"))

Write-LocTsv "!gupta_factions" @(
    @("factions_screen_name_att_fact_makran",              "Gupta Empire"),
    @("factions_screen_adjective_att_fact_makran",         "Gupta"),
    @("factions_attack_desc_att_fact_makran",              "You are attacking the Gupta Empire!"),
    @("factions_defend_desc_att_fact_makran",              "You are defending against the Gupta Empire!"),
    @("factions_screen_name_when_rebels_att_fact_makran",  "Gupta Rebels"),
    @("factions_senator_text_gain_n_att_fact_makran",      "Support: +%n  Samantas"),
    @("factions_senator_text_gain_1_att_fact_makran",      "Support: +%n  Samanta"),
    @("factions_senator_text_lose_n_att_fact_makran",      "Support: -%n Samantas"),
    @("factions_senator_text_lose_1_att_fact_makran",      "Support: -%n Samanta"),
    @("factions_senator_text_n_out_of_n_att_fact_makran",  "%n of %n Samantas")
)

# ==============================================================================
# CUSTOM PROJECTILES & WEAPONS (BAMBOO LONGBOW)
# ==============================================================================

$projTbl = Read-VanillaTable "projectiles_tables" "projectiles"

$bambooNormal = Clone-VanillaRow $projTbl "key" "att_arrow_long_normal"
Set-Field $bambooNormal "key"              "gupta_bamboo_arrow_normal"
Set-Field $bambooNormal "effective_range"  "190"
Set-Field $bambooNormal "damage"           "34"
Set-Field $bambooNormal "ap_damage"        "20"
Set-Field $bambooNormal "base_reload_time" "24"

$bambooHeavy = Clone-VanillaRow $projTbl "key" "att_arrow_long_heavy"
Set-Field $bambooHeavy "key"               "gupta_bamboo_arrow_heavy"
Set-Field $bambooHeavy "effective_range"   "165"
Set-Field $bambooHeavy "damage"            "28"
Set-Field $bambooHeavy "ap_damage"         "26"
Set-Field $bambooHeavy "bonus_v_infantry"  "10"
Set-Field $bambooHeavy "base_reload_time"  "38"

Write-ModTsv $projTbl "gupta_projectiles" @($bambooNormal, $bambooHeavy)

$mwTbl = Read-VanillaTable "missile_weapons_tables" "missile_weapons"
$bambooBow = Clone-VanillaRow $mwTbl "key" "att_bow_long"
Set-Field $bambooBow "key"                "gupta_bamboo_longbow"
Set-Field $bambooBow "default_projectile" "gupta_bamboo_arrow_normal"
Write-ModTsv $mwTbl "gupta_missile_weapons" @(,$bambooBow)

$mwpTbl = Read-VanillaTable "missile_weapons_to_projectiles_tables" "missile_weapons_to_projectiles"
Write-ModTsv $mwpTbl "gupta_missile_weapons_to_projectiles" @(
    @("gupta_bamboo_longbow", "gupta_bamboo_arrow_heavy"),
    @("gupta_bamboo_longbow", "att_arrow_long_flaming"),
    @("gupta_bamboo_longbow", "att_arrow_long_whistling")
)

# Custom Phase 2C melee weapons (Urumi whip-sword & Katar armor-piercing punch-dagger)
$meleeTbl = Read-VanillaTable "melee_weapons_tables" "melee_weapons"
$urumiWep = Clone-VanillaRow $meleeTbl "key" "att_shotelai"
Set-Field $urumiWep "key"              "gupta_urumi"
Set-Field $urumiWep "damage"           "32"
Set-Field $urumiWep "ap_damage"        "10"
Set-Field $urumiWep "bonus_v_infantry" "18"

$katarWep = Clone-VanillaRow $meleeTbl "key" "att_shotelai"
Set-Field $katarWep "key"              "gupta_katar"
Set-Field $katarWep "damage"           "16"
Set-Field $katarWep "ap_damage"        "26"
Set-Field $katarWep "bonus_v_infantry" "8"
Write-ModTsv $meleeTbl "gupta_melee_weapons" @($urumiWep, $katarWep)

# ==============================================================================
# PHASE 2A + PHASE 2B: FULL CORE GUPTA UNIT ROSTER (8 UNITS)
# ==============================================================================

$luTbl    = Read-VanillaTable "land_units_tables" "land_units"
$muTbl    = Read-VanillaTable "main_units_tables" "main_units"
$uvTbl    = Read-VanillaTable "unit_variants_tables" "unit_variants"
$varTbl   = Read-VanillaTable "variants_tables" "variants"
$histTbl  = Read-VanillaTable "unit_description_historical_texts_tables" "unit_description_historical_texts"
$shortTbl = Read-VanillaTable "unit_description_short_texts_tables" "unit_description_short_texts"
$abilTbl  = Read-VanillaTable "land_units_to_unit_abilites_junctions_tables" "land_units_to_unit_abilites_junctions"
$ugpTbl   = Read-VanillaTable "units_to_groupings_military_permissions_tables" "units_to_groupings_military_permissions"
$cbTbl    = Read-VanillaTable "units_custom_battle_permissions_tables" "units_custom_battle_permissions"
$buaTbl   = Read-VanillaTable "building_units_allowed_tables" "building_units_allowed"

$unitSpecs = @(
    @{
        Key = "gupta_dhanurdhara"; Name = "Gupta Dhanurdhara"
        Base = "att_est_persian_bowmen"; Card = "att_des_elite_nubian_archers"; UniqueIdx = "90001"; CanGeneral = $false
        Short = "Master bamboo longbowmen whose iron-tipped shafts punch cleanly through mail and lamellar."
        Long  = "The Dhanurdhara form the backbone of Gupta infantry archery. Wielding towering bamboo longbows nearly as tall as a man, they draw heavy iron-tipped arrows capable of piercing Sassanid lamellar and steppe armour at long range."
        Land = @{
            ammo="18"; armour="att_cloth"; charge_bonus="6"; dismounted_charge_bonus="6"
            melee_attack="12"; dismounted_melee_attack="12"; melee_defence="8"; dismounted_melee_defence="8"
            morale="40"; bonus_hit_points="8"; man_animation="rome_man_sword_bow_long_foot"; man_entity="att_infantry_light"
            primary_melee_weapon="att_dagger"; primary_missile_weapon="gupta_bamboo_longbow"; shield="att_none"
            training_level="well_trained"; officers="att_sas_officer_light_infantry"; reload="50"; loose_spacing="true"
        }
        Main = @{ num_men="160"; caste="light"; weight="light"; create_time="1"; recruitment_cost="550"; multiplayer_cost="550"; upkeep_cost="275"; tier="2"; voiceover="eastern" }
        Abilities = @("precision_shot")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_1","att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_forest_levy_spearmen"; Name = "Forest Levy Spearmen"
        Base = "att_est_persian_levy"; Card = "att_est_persian_levy"; UniqueIdx = "90002"; CanGeneral = $false
        Short = "Inexpensive levy spearmen drawn from rural villages and frontier forests to anchor the line against cavalry."
        Long  = "Raised swiftly from the forested borderlands and agrarian districts of the empire, Forest Levy Spearmen fight in light cotton dhotis with hide bucklers and ash spears. Though lightly armoured, their numbers and braced spears blunt enemy horse charges."
        Land = @{
            armour="att_cloth"; shield="att_round_small"; primary_melee_weapon="att_spear"; primary_missile_weapon=""
            melee_attack="22"; dismounted_melee_attack="22"; melee_defence="26"; dismounted_melee_defence="26"
            charge_bonus="18"; dismounted_charge_bonus="18"; morale="30"; bonus_hit_points="4"
            training_level="poorly_trained"; officers="att_sas_officer_light_infantry"; attribute_group="att_heavy_charge_reflect"
        }
        Main = @{ num_men="160"; caste="light"; weight="light"; create_time="1"; recruitment_cost="240"; multiplayer_cost="240"; upkeep_cost="120"; tier="1"; voiceover="eastern" }
        Abilities = @()
        Buildings = @("att_bld_eastern_sassanid_military_infantry_1","att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4","att_bld_eastern_sassanid_city_major_1","att_bld_eastern_sassanid_city_major_2")
    },
    @{
        Key = "gupta_deccan_skirmishers"; Name = "Deccan Highland Skirmishers"
        Base = "att_est_kurdish_javelinmen"; Card = "att_est_kurdish_javelinmen"; UniqueIdx = "90003"; CanGeneral = $false
        Short = "Fleet-footed highland javelinmen who ambush from woodland cover and shred armoured foes with close-range volleys."
        Long  = "Recruited from the rugged hills and woodland frontiers of the Deccan, these agile skirmishers excel in broken terrain. Moving unseen through scrub and trees, they unleash rapid javelin barrages into enemy flanks before melting back out of reach."
        Land = @{
            ammo="12"; armour="att_cloth"; shield="att_round_small"; primary_melee_weapon="att_dagger"; primary_missile_weapon="att_javelin"
            man_animation="rome_man_sword_shield_javelin_horse"; melee_attack="16"; dismounted_melee_attack="16"
            melee_defence="12"; dismounted_melee_defence="12"; charge_bonus="10"; dismounted_charge_bonus="10"
            morale="40"; bonus_hit_points="6"; training_level="trained"; officers="att_sas_officer_light_infantry"
            attribute_group="att_light_deploy_snipe_ignore_terrain"; reload="48"; loose_spacing="true"
        }
        Main = @{ num_men="120"; caste="light"; weight="very_light"; create_time="1"; recruitment_cost="375"; multiplayer_cost="375"; upkeep_cost="190"; tier="1"; voiceover="eastern" }
        Abilities = @("rapid_advance")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_1","att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_gujarat_shield_bearers"; Name = "Gujarat Shield Bearers"
        Base = "att_est_immortals"; Card = "att_est_armenian_spears"; UniqueIdx = "90004"; CanGeneral = $false
        Short = "Disciplined medium infantry clad in loha-jalika chainmail shirts and silk sashes, trained to lock shields and hold the line."
        Long  = "Funded by the prosperous coastal cities of western India after Chandragupta II's campaigns in Gujarat, these professional spearmen wear basic loha-jalika chainmail shirts over patterned kanchuka tunics and carry reinforced curved shields."
        Land = @{
            ammo="0"; armour="att_mail"; shield="att_round"; primary_melee_weapon="att_spear_heavy"; primary_missile_weapon=""
            man_animation="rome_man_spear_shield_javelin_precursor_horse"; man_entity="att_infantry_medium"
            melee_attack="28"; dismounted_melee_attack="28"; melee_defence="36"; dismounted_melee_defence="36"
            charge_bonus="20"; dismounted_charge_bonus="20"; morale="44"; bonus_hit_points="12"
            training_level="well_trained"; officers="att_sas_officer_infantry"; attribute_group="att_heavy_charge_reflect_disciplined"
        }
        Main = @{ num_men="160"; caste="medium"; weight="medium"; create_time="1"; recruitment_cost="575"; multiplayer_cost="575"; upkeep_cost="290"; tier="2"; voiceover="eastern" }
        Abilities = @("form_shield_wall")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_royal_khadgadhara"; Name = "Royal Khadgadhara"
        Base = "att_est_dailamite_warriors"; Card = "att_est_immortals"; UniqueIdx = "90005"; CanGeneral = $false
        Short = "Elite heavy swordsmen armed with broad double-edged khanda blades and gilded scale-and-mail armour."
        Long  = "Sworn retainers of the Gupta court, the Royal Khadgadhara march to war in heavy iron lamellar and leaf-scale cuirasses. After hurling a precursor volley of javelins, they close with devastating heavy khanda swords to carve through elite enemy infantry."
        Land = @{
            ammo="2"; armour="att_mail_heavy"; shield="att_round"; primary_melee_weapon="att_spatha_heavy"; primary_missile_weapon="att_javelin_precursor"
            man_animation="rome_man_sword_shield_javelin_precursor_horse"; man_entity="att_infantry_heavy"
            melee_attack="52"; dismounted_melee_attack="52"; melee_defence="34"; dismounted_melee_defence="34"
            charge_bonus="34"; dismounted_charge_bonus="34"; morale="52"; bonus_hit_points="18"
            training_level="elite"; officers="att_sas_officer_infantry"; attribute_group="att_heavy_disciplined_encourages"
        }
        Main = @{ num_men="160"; caste="heavy"; weight="heavy"; create_time="2"; recruitment_cost="925"; multiplayer_cost="925"; upkeep_cost="465"; tier="3"; voiceover="eastern" }
        Abilities = @("form_shield_wall","headhunt")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_ashvarohi"; Name = "Ashvarohi"
        Base = "att_est_savaran_cataphracts"; Card = "att_est_grivpanvar_cataphracts"; UniqueIdx = "90006"; CanGeneral = $true
        Short = "Heavily armoured Gupta noble shock cavalry blending Saka-Kushan lamellar barding with devastating lance charges."
        Long  = "Inspired by centuries of warfare against Saka and Kushan horsemen on India's northwestern frontier, Gupta Ashvarohi ride fully barded warhorses clad in iron lamellar and mail. Their thunderous couched-lance charge shatters enemy formations before they draw khanda swords."
        Land = @{
            armour="att_cataphract"; shield="att_none"; primary_melee_weapon="att_lance_elite"; primary_missile_weapon=""
            mount="att_est_savaran_cataphracts_horse"; num_mounts="80"
            melee_attack="28"; dismounted_melee_attack="24"; melee_defence="10"; dismounted_melee_defence="12"
            charge_bonus="235"; dismounted_charge_bonus="15"; morale="48"; bonus_hit_points="16"
            training_level="elite"; officers="att_sas_officer_cavalry"; attribute_group="att_heavy_disciplined"
        }
        Main = @{ num_men="80"; caste="heavy"; weight="very_heavy"; create_time="2"; recruitment_cost="1050"; multiplayer_cost="1050"; upkeep_cost="525"; tier="3"; voiceover="eastern" }
        Abilities = @("form_wedge")
        Buildings = @("att_bld_eastern_sassanid_military_cavalry_3","att_bld_eastern_sassanid_military_cavalry_4")
    },
    @{
        Key = "gupta_sikhardhara"; Name = "Sikhardhara"
        Base = "att_est_naft_throwers"; Card = "att_est_naft_throwers"; UniqueIdx = "90007"; CanGeneral = $false
        Short = "Specialist siege grenadiers who hurl volatile incendiary pots to break shield walls and terrorize defenders."
        Long  = "Drawing on ancient Indian alchemical fire-mixtures and frontier siegecraft, the Sikhardhara carry earthenware fire-pots filled with burning pitch and oil. Their scorching volleys sow panic in dense enemy ranks and weaken fortifications before closing with maces."
        Land = @{
            ammo="3"; armour="att_mail"; shield="att_round"; primary_melee_weapon="att_mace"; primary_missile_weapon="att_grenade_precursor"
            man_animation="rome_man_axe_shield_throwing_axe_horse"; man_entity="att_infantry_medium"
            melee_attack="54"; dismounted_melee_attack="54"; melee_defence="24"; dismounted_melee_defence="24"
            charge_bonus="34"; dismounted_charge_bonus="34"; morale="48"; bonus_hit_points="12"
            training_level="well_trained"; officers="att_sas_officer_infantry"; attribute_group="att_heavy_disciplined_encourages"
        }
        Main = @{ num_men="120"; caste="medium"; weight="medium"; create_time="2"; recruitment_cost="875"; multiplayer_cost="875"; upkeep_cost="440"; tier="3"; voiceover="eastern" }
        Abilities = @("rapid_advance","draco")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_indian_war_elephants"; Name = "Mahout & Indian War Elephants"
        Base = "att_est_armoured_indian_elephants"; Card = "att_est_armoured_indian_elephants"; UniqueIdx = "90008"; CanGeneral = $true
        Short = "Armoured royal war elephants guided by veteran Indian mahouts, smashing enemy lines and terrifying cavalry."
        Long  = "The pride of the four-fold Chaturanga army, Gupta royal war elephants are bred and trained in imperial stables across the Gangetic plains. Guided by fearless mahouts and carrying bowmen atop armoured howdahs, they trample infantry and panic hostile horsemen."
        Land = @{
            ammo="16"; armour="att_cataphract"; shield="att_none"; primary_melee_weapon="att_tusk"; primary_missile_weapon="att_bow_composite_horse"
            mount="att_est_armoured_indian_elephants_elephant"; num_mounts="12"
            melee_attack="16"; dismounted_melee_attack="14"; melee_defence="12"; dismounted_melee_defence="10"
            charge_bonus="110"; dismounted_charge_bonus="10"; morale="52"; bonus_hit_points="20"
            training_level="elite"; officers="att_sas_officer_cavalry"; attribute_group="att_elephant"
        }
        Main = @{ num_men="36"; caste="heavy"; weight="very_heavy"; create_time="2"; recruitment_cost="1350"; multiplayer_cost="1350"; upkeep_cost="675"; tier="3"; voiceover="eastern" }
        Abilities = @("kill_elephants")
        Buildings = @("att_bld_eastern_sassanid_military_cavalry_3","att_bld_eastern_sassanid_military_cavalry_4")
    },
    # --- PHASE 2C: LIGHT SWORD EXPANSION (4 SPECIALIST INFANTRY UNITS) ---
    @{
        Key = "gupta_urumi_skirmishers"; Name = "Gupta Urumi Skirmishers"
        Base = "att_est_persian_brigade"; Card = "att_est_persian_brigade"; UniqueIdx = "90009"; CanGeneral = $false
        Short = "Unarmoured vanguard flankers wielding flexible steel urumi whip-swords that shred infantry formations."
        Long  = "Trained in southern Indian martial arts, Gupta Urumi Skirmishers wield coiled ribbon-like steel blades wrapped around the waist until battle. Unencumbered by heavy armour, they sweep rapidly onto enemy flanks in dazzling arcs that cut through crowded ranks."
        Land = @{
            ammo="0"; armour="att_cloth"; shield="att_none"; primary_melee_weapon="gupta_urumi"; primary_missile_weapon=""
            man_animation="rome_man_sword_javelin_precursor_horse"; man_entity="att_infantry_very_light"
            melee_attack="46"; dismounted_melee_attack="46"; melee_defence="14"; dismounted_melee_defence="14"
            charge_bonus="44"; dismounted_charge_bonus="44"; morale="42"; bonus_hit_points="8"
            training_level="well_trained"; officers="att_sas_officer_light_infantry"; attribute_group="att_light_deploy_raider"
        }
        Main = @{ num_men="120"; caste="light"; weight="very_light"; create_time="1"; recruitment_cost="525"; multiplayer_cost="525"; upkeep_cost="265"; tier="2"; voiceover="eastern" }
        Abilities = @("frenzied_charge_inf","rapid_advance")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_khandadhara"; Name = "Khandadhara"
        Base = "att_est_persian_brigade"; Card = "att_est_dailamite_warriors"; UniqueIdx = "90010"; CanGeneral = $false
        Short = "Agile light straight-swordsmen with small bucklers who excel at woodland ambushes and flanking strikes."
        Long  = "Armed with crisp straight-edged khanda swords and compact hide bucklers, the Khandadhara operate ahead of the main Gupta line. Lightly clad in kanchuka tunics and sashes, they stalk through forest cover to ambush isolated enemy formations."
        Land = @{
            ammo="0"; armour="att_cloth"; shield="att_round_small"; primary_melee_weapon="att_spatha_heavy"; primary_missile_weapon=""
            man_animation="rome_man_sword_shield_javelin_precursor_horse"; man_entity="att_infantry_light"
            melee_attack="40"; dismounted_melee_attack="40"; melee_defence="28"; dismounted_melee_defence="28"
            charge_bonus="28"; dismounted_charge_bonus="28"; morale="42"; bonus_hit_points="10"
            training_level="well_trained"; officers="att_sas_officer_light_infantry"; attribute_group="att_light_deploy_snipe_ignore_terrain"
        }
        Main = @{ num_men="160"; caste="light"; weight="light"; create_time="1"; recruitment_cost="575"; multiplayer_cost="575"; upkeep_cost="290"; tier="2"; voiceover="eastern" }
        Abilities = @("headhunt","rapid_advance")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_2","att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_katar_infiltrators"; Name = "Katar Dual-Wielders"
        Base = "att_est_persian_brigade"; Card = "att_est_sogdian_warriors"; UniqueIdx = "90011"; CanGeneral = $false
        Short = "Stealthy infiltrators armed with armour-piercing katar punch-daggers built to split chainmail and lamellar."
        Long  = "Master practitioners of close-quarters ambush, Katar infiltrators creep unseen through terrain before lunging directly into heavy enemy lines. Their reinforced H-handled katar punch-daggers drive straight through mail rings and plate seams."
        Land = @{
            ammo="0"; armour="att_leather"; shield="att_none"; primary_melee_weapon="gupta_katar"; primary_missile_weapon=""
            man_animation="rome_man_sword_javelin_precursor_horse"; man_entity="att_infantry_very_light"
            melee_attack="50"; dismounted_melee_attack="50"; melee_defence="20"; dismounted_melee_defence="20"
            charge_bonus="36"; dismounted_charge_bonus="36"; morale="46"; bonus_hit_points="10"
            training_level="elite"; officers="att_sas_officer_light_infantry"; attribute_group="att_light_deploy_snipe_ignore_terrain"
        }
        Main = @{ num_men="100"; caste="light"; weight="very_light"; create_time="2"; recruitment_cost="725"; multiplayer_cost="725"; upkeep_cost="365"; tier="3"; voiceover="eastern" }
        Abilities = @("killing_spree","rapid_advance")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    },
    @{
        Key = "gupta_vira_champions"; Name = "Vira Champions"
        Base = "att_est_dailamite_warriors"; Card = "att_est_elite_dailamite_infantry"; UniqueIdx = "90012"; CanGeneral = $false
        Short = "Lightly armoured master duelist swordsmen boasting extraordinary melee defence and inspiring presence."
        Long  = "Celebrated in courtly Sanskrit epics as Vira—heroes of unshakeable martial poise—these elite swordsmen disdain bulky plate in favour of quilted silk-and-leather coats, nimble footwork, and razor-sharp parries that exhaust heavier opponents."
        Land = @{
            ammo="0"; armour="att_leather_heavy"; shield="att_round_small"; primary_melee_weapon="att_sword_himyar"; primary_missile_weapon=""
            man_animation="rome_man_sword_shield_javelin_precursor_horse"; man_entity="att_infantry_light"
            melee_attack="46"; dismounted_melee_attack="46"; melee_defence="52"; dismounted_melee_defence="52"
            charge_bonus="26"; dismounted_charge_bonus="26"; morale="54"; bonus_hit_points="18"
            training_level="elite"; officers="att_sas_officer_infantry"; attribute_group="att_light_deploy_encourage_terrain"
        }
        Main = @{ num_men="120"; caste="medium"; weight="light"; create_time="2"; recruitment_cost="850"; multiplayer_cost="850"; upkeep_cost="425"; tier="3"; voiceover="eastern" }
        Abilities = @("frenzy","chant")
        Buildings = @("att_bld_eastern_sassanid_military_infantry_3","att_bld_eastern_sassanid_military_infantry_4")
    }
)

$landRows  = @()
$mainRows  = @()
$uvRows    = @()
$varRows   = @()
$histRows  = @()
$shortRows = @()
$abilRows  = @()
$ugpRows   = @()
$cbRows    = @()
$buaRows   = @()
$locRows   = @()
$buaId     = 900001

foreach ($s in $unitSpecs) {
    $k = $s.Key

    # variants, historical/short text keys
    $varRows   += ,(@($k))
    $histRows  += ,(@("${k}_long"))
    $shortRows += ,(@("${k}_short"))

    # land_units
    $lu = Clone-VanillaRow $luTbl "key" $s.Base
    Set-Field $lu "key"                         $k
    Set-Field $lu "historical_description_text" "${k}_long"
    Set-Field $lu "short_description_text"      "${k}_short"
    foreach ($kv in $s.Land.GetEnumerator()) { Set-Field $lu $kv.Key $kv.Value }
    $landRows += $lu

    # main_units
    $mu = Clone-VanillaRow $muTbl "unit" $s.Base
    Set-Field $mu "unit"         $k
    Set-Field $mu "land_unit"    $k
    Set-Field $mu "unique_index" $s.UniqueIdx
    foreach ($kv in $s.Main.GetEnumerator()) { Set-Field $mu $kv.Key $kv.Value }
    $mainRows += $mu

    # unit_variants
    $uv = Clone-VanillaRow $uvTbl "name" $s.Base
    Set-Field $uv "faction"   ""
    Set-Field $uv "name"      $k
    Set-Field $uv "unit"      $k
    Set-Field $uv "variant"   $k
    Set-Field $uv "unit_card" $k
    $uvRows += $uv

    # abilities
    foreach ($ab in $s.Abilities) {
        $abilRows += ,(@($ab, $k))
    }

    # military permissions + custom battle permissions
    $ugpRows += ,(@($k, "att_gupta"))
    $cbRows  += ,(@("att_fact_makran", "false", $k, "true", "true"))
    if ($s.CanGeneral) {
        $cbRows += ,(@("att_fact_makran", "true", $k, "true", "true"))
    }

    # building_units_allowed (faction blank like 100% of vanilla Attila; gated by att_gupta!)
    foreach ($bld in $s.Buildings) {
        $buaRows += ,(@($bld, $k, "0", "", "$buaId", "", "false"))
        $buaId++
    }

    # loc entries
    $locRows += ,(@("land_units_onscreen_name_$k", $s.Name))
    $locRows += ,(@("unit_description_short_texts_text_${k}_short", $s.Short))
    $locRows += ,(@("unit_description_historical_texts_text_${k}_long", $s.Long))
}

# Keep baseline vanilla general & siege artillery available to att_gupta
foreach ($extra in @("att_est_spahbed","att_est_persian_nobles","att_est_onager","att_est_onager_large")) {
    $ugpRows += ,(@($extra, "att_gupta"))
    if ($extra -eq "att_est_spahbed" -or $extra -eq "att_est_persian_nobles") {
        $cbRows += ,(@("att_fact_makran", "true", $extra, "true", "true"))
    } else {
        $cbRows += ,(@("att_fact_makran", "false", $extra, "true", "true"))
    }
}

# ==============================================================================
# PHASE 2D: GUPTA EMPIRE NAVAL ROSTER (NAU-BALA — 7 SHIPS + INDIAN MARINE CREWS)
# ==============================================================================

$navalSpecs = @(
    @{
        ShipKey = "gupta_shp_coastal_dhow"; LandKey = "gupta_mar_coastal_boatmen"
        BaseShip = "att_shp_eas_light_boatmen_dro_light"; BaseLand = "att_mar_est_eastern_light_boatmen"
        VariantRef = "gupta_forest_levy_spearmen"; Card = "att_mar_est_eastern_light_boatmen"
        UniqueIdx = "90101"; CanAdmiral = $false; Name = "Coastal Levy Dhow"
        Short = "Swift Samanya coastal patrol vessel manned by Gupta spear-boatmen to guard merchant lanes from pirates."
        Long  = "Constructed in the bustling shipyards of Gujarat and Makran along traditional stitched-plank lines, these light patrol vessels carry spear-armed coastal levies who protect Gupta trade lanes and board hostile skiffs."
        Land = @{ armour="att_cloth"; shield="att_round_small"; primary_melee_weapon="att_spear"; primary_missile_weapon=""; melee_attack="24"; melee_defence="26"; morale="34" }
        Main = @{ recruitment_cost="325"; multiplayer_cost="325"; upkeep_cost="165"; tier="1"; voiceover="eastern" }
        Abilities = @("douse_fire","use_the_whip")
        Buildings = @("att_bld_eastern_sassanid_port_1","att_bld_eastern_sassanid_port_military_2","att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_dhanurdhara_dhow"; LandKey = "gupta_mar_dhanurdhara"
        BaseShip = "att_shp_sas_archer_dro_light"; BaseLand = "att_mar_est_sassanid_archer_marines"
        VariantRef = "gupta_dhanurdhara"; Card = "att_mar_est_sassanid_archer_marines"
        UniqueIdx = "90102"; CanAdmiral = $false; Name = "Dhanurdhara War-Dhow"
        Short = "Fast lateen-sailed archer dhow manned by bamboo longbowmen who riddle enemy decks from long range."
        Long  = "Combining Indian Ocean sail agility with the dreaded power of the Gupta bamboo longbow, Dhanurdhara War-Dhows rain high-penetration and flaming arrows across enemy decks before rival marines can close to board."
        Land = @{ armour="att_cloth"; shield="att_none"; man_animation="rome_man_sword_bow_long_foot"; primary_melee_weapon="att_dagger"; primary_missile_weapon="gupta_bamboo_longbow"; ammo="20"; reload="50"; morale="40" }
        Main = @{ recruitment_cost="425"; multiplayer_cost="425"; upkeep_cost="215"; tier="2"; voiceover="eastern" }
        Abilities = @("douse_fire","refill_ammo","precision_shot")
        Buildings = @("att_bld_eastern_sassanid_port_1","att_bld_eastern_sassanid_port_military_2","att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_saurashtra_raider"; LandKey = "gupta_mar_saurashtra_raiders"
        BaseShip = "att_shp_des_assault_corsairs_lib_light_ram"; BaseLand = "att_mar_des_desert_assault_corsairs"
        VariantRef = "gupta_khandadhara"; Card = "att_mar_des_desert_assault_corsairs"
        UniqueIdx = "90103"; CanAdmiral = $false; Name = "Saurashtra Raider"
        Short = "Nimble ramming warship crewed by agile khanda-armed mariners built to intercept and shatter enemy hulls."
        Long  = "Named for the seafaring coast of Saurashtra, these sleek ram-prowed interceptors sprint across open water to smash into the flanks of lumbering transports and artillery barges before unleashing light swordsmen."
        Land = @{ armour="att_cloth"; shield="att_round_small"; man_animation="rome_man_sword_shield_javelin_precursor_horse"; primary_melee_weapon="att_spatha_heavy"; primary_missile_weapon=""; melee_attack="40"; melee_defence="26"; morale="42" }
        Main = @{ recruitment_cost="350"; multiplayer_cost="350"; upkeep_cost="175"; tier="2"; voiceover="eastern" }
        Abilities = @("att_ramming_speed","douse_fire")
        Buildings = @("att_bld_eastern_sassanid_port_military_2","att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_gujarat_boarders"; LandKey = "gupta_mar_gujarat_boarders"
        BaseShip = "att_shp_eas_boatmen_dro_heavy"; BaseLand = "att_mar_est_eastern_boatmen"
        VariantRef = "gupta_gujarat_shield_bearers"; Card = "att_mar_est_eastern_boatmen"
        UniqueIdx = "90104"; CanAdmiral = $true; Name = "Gujarat Heavy Boarding Galley"
        Short = "Sturdy Vishesha ocean-going warship carrying chainmail-clad Gujarat marines for decisive boarding actions."
        Long  = "Outfitted by the wealthy merchant guilds of Bharukaccha, these heavy war-galleys carry loha-jalika chainmail marines armed with heavy spears and curved shields capable of winning brutal deck-to-deck melee engagements."
        Land = @{ armour="att_mail"; shield="att_round"; man_animation="rome_man_spear_shield_javelin_precursor_horse"; primary_melee_weapon="att_spear_heavy"; primary_missile_weapon=""; melee_attack="30"; melee_defence="36"; morale="46" }
        Main = @{ recruitment_cost="675"; multiplayer_cost="675"; upkeep_cost="340"; tier="2"; voiceover="eastern" }
        Abilities = @("douse_fire","use_the_whip")
        Buildings = @("att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_sikhardhara_fireship"; LandKey = "gupta_mar_sikhardhara"
        BaseShip = "att_shp_sas_naft_marines_dro_light"; BaseLand = "att_mar_est_sassanid_naft_marines"
        VariantRef = "gupta_sikhardhara"; Card = "att_mar_est_sassanid_naft_marines"
        UniqueIdx = "90105"; CanAdmiral = $false; Name = "Sikhardhara Fire-Ship"
        Short = "Incendiary assault craft whose Sikhardhara grenadiers hurl explosive fire-pots to set enemy fleets ablaze."
        Long  = "Feared across the Arabian Sea, Sikhardhara Fire-Ships dart close to enemy flagships so their marine grenadiers can lob pitch-filled fire-pots directly onto dry rigging and crowded decks, igniting catastrophic shipboard blazes."
        Land = @{ armour="att_mail"; shield="att_round"; primary_melee_weapon="att_mace"; primary_missile_weapon="att_grenade_precursor"; ammo="3"; melee_attack="50"; melee_defence="24"; morale="48" }
        Main = @{ recruitment_cost="550"; multiplayer_cost="550"; upkeep_cost="285"; tier="3"; voiceover="eastern" }
        Abilities = @("douse_fire","draco")
        Buildings = @("att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_royal_mandira"; LandKey = "gupta_mar_royal_mandira"
        BaseShip = "att_shp_sas_elite_archer_dro_heavy_dbl_sco"; BaseLand = "att_mar_est_elite_sassanid_archer_marines"
        VariantRef = "gupta_mar_royal_mandira"; Card = "att_mar_est_elite_sassanid_archer_marines"
        UniqueIdx = "90106"; CanAdmiral = $true; Name = "Royal Mandira Flagship"
        Short = "Imperial Vishesha flagship mounting twin hull scorpions and gilded Royal Khadgadhara archer-marines."
        Long  = "Command vessels of the Gupta Navadhyaksha, Royal Mandira Flagships tower above coastal raiders with ornate cabins, twin bolt-throwers, and elite royal marines clad in gilded mail who excel with both bamboo longbows and khanda swords."
        Land = @{ armour="att_mail_heavy"; shield="att_none"; man_animation="rome_man_sword_bow_long_foot"; primary_melee_weapon="att_spatha_heavy"; primary_missile_weapon="gupta_bamboo_longbow"; ammo="22"; reload="60"; melee_attack="40"; melee_defence="28"; morale="54" }
        Main = @{ recruitment_cost="1100"; multiplayer_cost="1100"; upkeep_cost="560"; tier="3"; voiceover="eastern" }
        Abilities = @("douse_fire","refill_ammo","precision_shot")
        Buildings = @("att_bld_eastern_sassanid_port_military_4")
    },
    @{
        ShipKey = "gupta_shp_barygaza_siege_barge"; LandKey = "gupta_mar_artillery_crew"
        BaseShip = "att_shp_eas_artillery_dro_heavy"; BaseLand = "att_mar_est_eastern_artillery_crew"
        VariantRef = "gupta_mar_artillery_crew"; Card = "att_mar_est_eastern_artillery_crew"
        UniqueIdx = "90107"; CanAdmiral = $false; Name = "Barygaza Siege-Barge"
        Short = "Heavy broad-beamed artillery galley mounting a deck onager to sink warships and batter coastal garrisons."
        Long  = "Constructed in the great western emporium of Barygaza, these stable, heavy-timbered barges serve as floating siege platforms capable of hurling incendiary stones into enemy ports and smashing opposing war-galleys from afar."
        Land = @{ armour="att_cloth"; shield="att_none"; morale="38" }
        Main = @{ recruitment_cost="550"; multiplayer_cost="550"; upkeep_cost="275"; tier="2"; voiceover="eastern" }
        Abilities = @("douse_fire","quick_reload")
        Buildings = @("att_bld_eastern_sassanid_port_military_3","att_bld_eastern_sassanid_port_military_4")
    }
)

# Register only the 2 brand-new marine variant names in variants_tables (the other 5 reuse existing Gupta variants!)
$varRows += ,(@("gupta_mar_royal_mandira"))
$varRows += ,(@("gupta_mar_artillery_crew"))

foreach ($ns in $navalSpecs) {
    $sk = $ns.ShipKey
    $lk = $ns.LandKey

    $histRows  += ,(@("${lk}_long"))
    $shortRows += ,(@("${lk}_short"))

    # land_units (marine crew)
    $lu = Clone-VanillaRow $luTbl "key" $ns.BaseLand
    Set-Field $lu "key"                         $lk
    Set-Field $lu "historical_description_text" "${lk}_long"
    Set-Field $lu "short_description_text"      "${lk}_short"
    foreach ($kv in $ns.Land.GetEnumerator()) { Set-Field $lu $kv.Key $kv.Value }
    $landRows += $lu

    # main_units (ship)
    $mu = Clone-VanillaRow $muTbl "unit" $ns.BaseShip
    Set-Field $mu "unit"         $sk
    Set-Field $mu "land_unit"    $lk
    Set-Field $mu "unique_index" $ns.UniqueIdx
    foreach ($kv in $ns.Main.GetEnumerator()) { Set-Field $mu $kv.Key $kv.Value }
    $mainRows += $mu

    # unit_variants (marine crew -> variantmesh)
    $uv = Clone-VanillaRow $uvTbl "name" $ns.BaseLand
    Set-Field $uv "faction"   ""
    Set-Field $uv "name"      $lk
    Set-Field $uv "unit"      $lk
    Set-Field $uv "variant"   $ns.VariantRef
    Set-Field $uv "unit_card" $ns.LandKey
    $uvRows += $uv

    foreach ($ab in $ns.Abilities) { $abilRows += ,(@($ab, $lk)) }

    # permissions (att_gupta + Custom Battle naval!)
    $ugpRows += ,(@($sk, "att_gupta"))
    $cbRows  += ,(@("att_fact_makran", "false", $sk, "true", "true"))
    if ($ns.CanAdmiral) {
        $cbRows += ,(@("att_fact_makran", "true", $sk, "true", "true"))
    }

    foreach ($bld in $ns.Buildings) {
        $buaRows += ,(@($bld, $sk, "0", "", "$buaId", "", "false"))
        $buaId++
    }

    # loc entries
    $locRows += ,(@("land_units_onscreen_name_$lk", $ns.Name))
    $locRows += ,(@("unit_description_short_texts_text_${lk}_short", $ns.Short))
    $locRows += ,(@("unit_description_historical_texts_text_${lk}_long", $ns.Long))
}

Write-ModTsv $histTbl  "gupta_unit_description_historical_texts"       $histRows
Write-ModTsv $shortTbl "gupta_unit_description_short_texts"            $shortRows
Write-ModTsv $varTbl   "gupta_variants"                                $varRows
Write-ModTsv $luTbl    "gupta_land_units"                              $landRows
Write-ModTsv $muTbl    "gupta_main_units"                              $mainRows
Write-ModTsv $uvTbl    "gupta_unit_variants"                           $uvRows
Write-ModTsv $abilTbl  "gupta_land_units_to_unit_abilites_junctions"   $abilRows
Write-ModTsv $ugpTbl   "gupta_units_to_groupings_military_permissions" $ugpRows
Write-ModTsv $cbTbl    "gupta_units_custom_battle_permissions"         $cbRows
Write-ModTsv $buaTbl   "gupta_building_units_allowed"                  $buaRows
Write-LocTsv "!gupta_land_units" $locRows

# ==============================================================================
# POST-BUILD ASSERTIONS
# ==============================================================================
function Assert-Contains([string]$relFile, [string]$expected, [string]$forbidden = "") {
    $text = Get-Content (Join-Path $modRoot $relFile) -Raw -Encoding UTF8
    if ($text -notmatch [regex]::Escape($expected)) {
        throw "ASSERTION FAILED in $relFile : expected '$expected' not found!"
    }
    if ($forbidden -ne "" -and $text -match [regex]::Escape($forbidden)) {
        throw "ASSERTION FAILED in $relFile : forbidden vanilla key '$forbidden' still present!"
    }
}

Assert-Contains "db\factions_tables\!gupta_factions.tsv"                               "Gupta Empire" "Makranian"
Assert-Contains "db\factions_tables\!gupta_factions.tsv"                               "B8520E"
Assert-Contains "db\faction_banners_tables\!gupta_faction_banners.tsv"                 "B8520E"       "E69F00"
Assert-Contains "db\faction_uniform_colours_tables\!gupta_faction_uniform_colours.tsv" "B8520E"       "E69F00"
foreach ($s in $unitSpecs) {
    Assert-Contains "db\variants_tables\gupta_variants.tsv"           $s.Key
    Assert-Contains "db\land_units_tables\gupta_land_units.tsv"       "`t$($s.Key)`t" "`t$($s.Base)`t"
    Assert-Contains "db\main_units_tables\gupta_main_units.tsv"       "`t$($s.Key)`t" "`t$($s.Base)`t"
    Assert-Contains "db\unit_variants_tables\gupta_unit_variants.tsv" "`t$($s.Key)`t"
}
foreach ($ns in $navalSpecs) {
    Assert-Contains "db\land_units_tables\gupta_land_units.tsv"       "`t$($ns.LandKey)`t" "`t$($ns.BaseLand)`t"
    Assert-Contains "db\main_units_tables\gupta_main_units.tsv"       "`t$($ns.ShipKey)`t" "`t$($ns.BaseShip)`t"
    Assert-Contains "db\unit_variants_tables\gupta_unit_variants.tsv" "`t$($ns.LandKey)`t"
}
Write-Host "[ASSERT] All Phase 1 + 2A + 2B + 2C + 2D assertions PASSED (12 land + 7 naval = 19 Gupta units)!" -ForegroundColor Green

# Stage flat copy in work\tsv_import\
$stageDir = Join-Path $modRoot "work\tsv_import"
New-Item -ItemType Directory -Path $stageDir -Force | Out-Null
Get-ChildItem -Path $stageDir -Filter "*.tsv" -File | Remove-Item -Force
Get-ChildItem -Path $outDb, $outLoc -Filter "*.tsv" -Recurse -File | ForEach-Object {
    Copy-Item -Path $_.FullName -Destination (Join-Path $stageDir $_.Name) -Force
}

Write-Host "`nAll Phase 1 + Phase 2A + Phase 2B TSVs built and verified!" -ForegroundColor Yellow
