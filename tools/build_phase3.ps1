<#
.SYNOPSIS
    Generates all Phase 3 Grand Campaign DB TSVs & Localization:
      - Hinduism religion (att_rel_hinduism) + Golden Age passive buffs + conversion/osmosis + diplomacy matrix
      - Branching Hindu Temple Chain (Village Shrine -> Mandir -> Temple of Vishnu / Temple of Shiva / Hindu Vihara)
      - Authentic Sanskrit/Gupta Character Name Pool (name_group 900)
      - Gupta Political Parties (Imperial House of Gupta & Council of Samantas) + Frontend Leader + Rebel Units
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
# 1. HINDUISM RELIGION (att_rel_hinduism) + GOLDEN AGE PASSIVE EFFECTS
# ==============================================================================

$relTbl = Read-VanillaTable "religions_tables" "religions"
$hindu = Clone-VanillaRow $relTbl "religion_key" "att_rel_east_zoroastrian"
Set-Field $hindu "religion_key"   "att_rel_hinduism"
Set-Field $hindu "convertibility" "3"
Set-Field $hindu "ui_icon_path"   "icon_religion_hinduism.png"
Set-Field $hindu "sort_order"     "14"
Set-Field $hindu "col_hex"        "D46A1A"
Write-ModTsv $relTbl "gupta_religions" @(,$hindu)
$locRows += ,(@("religions_onscreen_att_rel_hinduism", "Hinduism"))

# Effects for Hindu religious conversion & osmosis (using custom Hinduism Om-Lotus icons!)
$effTbl = Read-VanillaTable "effects_tables" "effects"
$eConv  = Clone-VanillaRow $effTbl "effect" "att_effect_religion_conversion_zoroastrian"
Set-Field $eConv "effect" "att_effect_religion_conversion_hinduism"
Set-Field $eConv "icon" "religion_hinduism_positive.png"
Set-Field $eConv "icon_negative" "religion_hinduism_negative.png"
$eConvF = Clone-VanillaRow $effTbl "effect" "att_effect_religion_conversion_zoroastrian_faction"
Set-Field $eConvF "effect" "att_effect_religion_conversion_hinduism_faction"
Set-Field $eConvF "icon" "religion_hinduism_positive.png"
Set-Field $eConvF "icon_negative" "religion_hinduism_negative.png"
$eOsm   = Clone-VanillaRow $effTbl "effect" "att_effect_religion_osmosis_zoroastrian"
Set-Field $eOsm "effect" "att_effect_religion_osmosis_hinduism"
Set-Field $eOsm "icon" "religion_hinduism_positive.png"
Set-Field $eOsm "icon_negative" "religion_hinduism_negative.png"
Write-ModTsv $effTbl "gupta_effects" @($eConv, $eConvF, $eOsm)

$locRows += ,(@("effects_description_att_effect_religion_conversion_hinduism",         "Religious influence: %+n Hinduism"))
$locRows += ,(@("effects_description_att_effect_religion_conversion_hinduism_faction", "Religious influence: %+n Hinduism"))
$locRows += ,(@("effects_description_att_effect_religion_osmosis_hinduism",            "Religious osmosis: %+n Hinduism"))

# Wire religion bonus values (clone Zoroastrianism mappings to Hinduism!)
$ebvrTbl = Read-VanillaTable "effect_bonus_value_religion_junction_tables" "effect_bonus_value_religion_junction"
$ebvrRows = @()
for ($i = 2; $i -lt $ebvrTbl.Lines.Count; $i++) {
    $c = $ebvrTbl.Lines[$i] -split "`t"
    if ($c[2] -eq "att_rel_east_zoroastrian") {
        $effName = $c[0]
        if ($effName -eq "att_effect_religion_conversion_zoroastrian") { $effName = "att_effect_religion_conversion_hinduism" }
        elseif ($effName -eq "att_effect_religion_conversion_zoroastrian_faction") { $effName = "att_effect_religion_conversion_hinduism_faction" }
        elseif ($effName -eq "att_effect_religion_osmosis_zoroastrian") { $effName = "att_effect_religion_osmosis_hinduism" }
        elseif ($effName -match "zoroastrian") { continue }
        $ebvrRows += ,(@($effName, $c[1], "att_rel_hinduism"))
    }
}
Write-ModTsv $ebvrTbl "gupta_effect_bonus_value_religion_junction" $ebvrRows

# Effect Bundles: State Religion (att_bundle_rel_hinduism) + Turn-1 Western Expedition Golden Age (gupta_bundle_golden_age)
$ebTbl = Read-VanillaTable "effect_bundles_tables" "effect_bundles"
$bRel = Clone-VanillaRow $ebTbl "key" "att_bundle_rel_zoroastrian"
Set-Field $bRel "key"                   "att_bundle_rel_hinduism"
Set-Field $bRel "ui_icon"               "religion_hinduism_positive.png"
Set-Field $bRel "localised_title"       "Hinduism - Golden Age of Dharma"
Set-Field $bRel "localised_description" "The Gupta Empire's patronage of trade, learning, and Sanatan Dharma ushers in a Golden Age of prosperity."

$bExp = Clone-VanillaRow $ebTbl "key" "att_bundle_rel_zoroastrian"
Set-Field $bExp "key"                   "gupta_bundle_golden_age"
Set-Field $bExp "ui_icon"               "trait_gupta.png"
Set-Field $bExp "localised_title"       "Mahasenapati Amrakardava's Western Expedition"
Set-Field $bExp "localised_description" "Gupta administrators, merchants, and scholars bring the Golden Age of Dharma and Hindu devotion to Pura."

$bPol = Clone-VanillaRow $ebTbl "key" "att_bundle_rel_zoroastrian"
Set-Field $bPol "key"                   "gupta_faction_trait_golden_age"
Set-Field $bPol "ui_icon"               "trait_gupta.png"
Set-Field $bPol "localised_title"       "Imperial House of Gupta"
Set-Field $bPol "localised_description" "Heirs of Samudragupta and Chandragupta Vikramaditya, patrons of commerce, temples, and the four-fold Chaturanga army."

Write-ModTsv $ebTbl "gupta_effect_bundles" @($bRel, $bExp, $bPol)

$locRows += ,(@("effect_bundles_localised_title_att_bundle_rel_hinduism",              "Hinduism — Golden Age of Dharma"))
$locRows += ,(@("effect_bundles_localised_description_att_bundle_rel_hinduism",        "The Gupta Empire's patronage of trade, learning, and Sanatan Dharma ushers in a Golden Age of prosperity."))
$locRows += ,(@("effect_bundles_localised_title_gupta_bundle_golden_age",              "Chandragupta II's Western Expedition"))
$locRows += ,(@("effect_bundles_localised_description_gupta_bundle_golden_age",        "Gupta administrators, merchants, and scholars bring the Golden Age of Dharma and Hindu devotion to Pura."))
$locRows += ,(@("effect_bundles_localised_title_gupta_faction_trait_golden_age",       "Imperial House of Gupta"))
$locRows += ,(@("effect_bundles_localised_description_gupta_faction_trait_golden_age", "Heirs of Samudragupta and Chandragupta Vikramaditya, patrons of commerce, temples, and the four-fold Chaturanga army."))

# Bundle -> Effects: +10% commercial/maritime trade wealth, +2 public order, -10% construction cost, +Hindu influence
# Every (effect, effect_scope) pair below is verified against vanilla effect_bundles_to_effects_junctions.tsv!
$ebeTbl = Read-VanillaTable "effect_bundles_to_effects_junctions_tables" "effect_bundles_to_effects_junctions"
$ebeRows = @(
    # State religion bundle (att_bundle_rel_hinduism)
    @("att_bundle_rel_hinduism", "att_effect_economy_gdp_mod_commerce_all",         "faction_to_region_own",   "10",  "start_turn_completed"),
    @("att_bundle_rel_hinduism", "att_effect_public_order_events",                  "faction_to_province_own", "2",   "start_turn_completed"),
    @("att_bundle_rel_hinduism", "att_effect_building_construction_cost_mod",       "faction_to_region_own",   "-10", "start_turn_completed"),
    @("att_bundle_rel_hinduism", "att_effect_religion_conversion_hinduism_faction", "faction_to_faction_own",  "3",   "start_turn_completed"),
    @("att_bundle_rel_hinduism", "att_effect_character_loyalty_mod",                "faction_to_character_own","1",   "start_turn_completed"),
    # Turn-1 Expedition bundle (removed by Lua once state religion flips to att_rel_hinduism so no double-dipping!)
    @("gupta_bundle_golden_age", "att_effect_economy_gdp_mod_commerce_all",         "faction_to_region_own",   "10",  "start_turn_completed"),
    @("gupta_bundle_golden_age", "att_effect_public_order_events",                  "faction_to_province_own", "2",   "start_turn_completed"),
    @("gupta_bundle_golden_age", "att_effect_building_construction_cost_mod",       "faction_to_region_own",   "-10", "start_turn_completed"),
    @("gupta_bundle_golden_age", "att_effect_religion_conversion_hinduism_faction", "faction_to_faction_own",  "5",   "start_turn_completed"),
    # Political ruling family trait (Imperial House of Gupta — keeps Western Expedition officers solidly loyal!)
    @("gupta_faction_trait_golden_age", "att_effect_economy_trade_tariff_mod",             "faction_to_faction_own",   "10", "start_turn_completed"),
    @("gupta_faction_trait_golden_age", "att_effect_technology_research_points_mod_civil", "faction_to_faction_own",   "5",  "start_turn_completed"),
    @("gupta_faction_trait_golden_age", "att_effect_character_loyalty_mod",                "faction_to_character_own", "3",  "start_turn_completed")
)
Write-ModTsv $ebeTbl "gupta_effect_bundles_to_effects_junctions" $ebeRows

# Link att_rel_hinduism -> att_bundle_rel_hinduism in campaign_faction_religion_effects
$cfreTbl = Read-VanillaTable "campaign_faction_religion_effects_tables" "campaign_faction_religion_effects"
Write-ModTsv $cfreTbl "gupta_campaign_faction_religion_effects" @(
    ,@("att_bundle_rel_hinduism", "90", "100", "att_rel_hinduism")
)

# Clone Zoroastrianism religious & diplomatic relations + voiceovers for att_rel_hinduism
$crrTbl = Read-VanillaTable "campaign_religious_relations_tables" "campaign_religious_relations"
$crrRows = @()
for ($i = 2; $i -lt $crrTbl.Lines.Count; $i++) {
    $c = $crrTbl.Lines[$i] -split "`t"
    if ($c[4] -eq "att_rel_east_zoroastrian" -and $c[5] -eq "att_rel_east_zoroastrian") {
        $crrRows += ,(@($c[0], $c[1], $c[2], $c[3], "att_rel_hinduism", "att_rel_hinduism"))
        $crrRows += ,(@("-5",  $c[1], $c[2], $c[3], "att_rel_hinduism", "att_rel_east_zoroastrian"))
        $crrRows += ,(@("-5",  $c[1], $c[2], $c[3], "att_rel_east_zoroastrian", "att_rel_hinduism"))
    } elseif ($c[4] -eq "att_rel_east_zoroastrian") {
        $crrRows += ,(@($c[0], $c[1], $c[2], $c[3], "att_rel_hinduism", $c[5]))
    } elseif ($c[5] -eq "att_rel_east_zoroastrian") {
        $crrRows += ,(@($c[0], $c[1], $c[2], $c[3], $c[4], "att_rel_hinduism"))
    }
}
Write-ModTsv $crrTbl "gupta_campaign_religious_relations" $crrRows

$drrTbl = Read-VanillaTable "diplomatic_relations_religion_tables" "diplomatic_relations_religion"
$drrRows = @()
for ($i = 2; $i -lt $drrTbl.Lines.Count; $i++) {
    $c = $drrTbl.Lines[$i] -split "`t"
    if ($c[2] -eq "att_rel_east_zoroastrian" -and $c[3] -eq "att_rel_east_zoroastrian") {
        $drrRows += ,(@($c[0], $c[1], "att_rel_hinduism", "att_rel_hinduism", $c[4]))
        $drrRows += ,(@($c[0], "-10", "att_rel_hinduism", "att_rel_east_zoroastrian", "-2"))
        $drrRows += ,(@($c[0], "-10", "att_rel_east_zoroastrian", "att_rel_hinduism", "-2"))
    } elseif ($c[2] -eq "att_rel_east_zoroastrian") {
        $drrRows += ,(@($c[0], $c[1], "att_rel_hinduism", $c[3], $c[4]))
    } elseif ($c[3] -eq "att_rel_east_zoroastrian") {
        $drrRows += ,(@($c[0], $c[1], $c[2], "att_rel_hinduism", $c[4]))
    }
}
Write-ModTsv $drrTbl "gupta_diplomatic_relations_religion" $drrRows

$srvTbl = Read-VanillaTable "subculture_religion_voiceover_junctions_tables" "subculture_religion_voiceover_junctions"
$srvRows = @()
for ($i = 2; $i -lt $srvTbl.Lines.Count; $i++) {
    $c = $srvTbl.Lines[$i] -split "`t"
    if ($c[0] -eq "att_rel_east_zoroastrian") {
        $srvRows += ,(@("att_rel_hinduism", $c[1], $c[2]))
    }
}
Write-ModTsv $srvTbl "gupta_subculture_religion_voiceover_junctions" $srvRows

# ==============================================================================
# 2. HINDU TEMPLE CHAINS — BOTH MAJOR (Pura / Province Capitals) & MINOR (Harmosia / Phra)
#    Registered directly in vanilla att_bas_religion + att_building_set_religion with
#    religion_requirement = att_rel_hinduism (exact vanilla Attila religion schema!) so the
#    full temple ladder appears cleanly in the Building Browser & Build Menu with zero bleed!
# ==============================================================================

# Clean up any legacy broken custom availability override files from earlier iterations
foreach ($oldRel in @(
    "building_chain_availabilities_tables\gupta_building_chain_availabilities.tsv",
    "building_chain_availability_set_ids_tables\gupta_building_chain_availability_set_ids.tsv"
)) {
    $op = Join-Path $outDb $oldRel
    if (Test-Path $op) { Remove-Item $op -Force }
}

$bcTbl = Read-VanillaTable "building_chains_tables" "building_chains"
$bcRows = @(
    @("gupta_bch_religion_hinduism",       "", "", "happiness", "true", "att_sch_religion_major"),
    @("gupta_bch_religion_hinduism_minor", "", "", "happiness", "true", "att_sch_religion_minor")
)
Write-ModTsv $bcTbl "gupta_building_chains" $bcRows

$locRows += ,(@("building_chains_chain_tooltip_gupta_bch_religion_hinduism",             "Hinduism (Major Temple)"))
$locRows += ,(@("building_chains_encyclopedia_name_gupta_bch_religion_hinduism",         "Hindu Temple (Provincial Capital)"))
$locRows += ,(@("building_chains_encyclopedia_description_gupta_bch_religion_hinduism",  "Hindu shrines, mandirs, and great Nagara temples of Vishnu, Shiva, and Hindu Viharas spread Sanatan Dharma across the province while fostering commerce, sanitation, martial resolve, and learning."))
$locRows += ,(@("building_chains_chain_tooltip_gupta_bch_religion_hinduism_minor",       "Hinduism (Frontier Shrine)"))
$locRows += ,(@("building_chains_encyclopedia_name_gupta_bch_religion_hinduism_minor",   "Hindu Shrine (Minor Settlement)"))
$locRows += ,(@("building_chains_encyclopedia_description_gupta_bch_religion_hinduism_minor", "Frontier Hindu shrines, town mandirs, and sacred tirthas anchor Sanatan Dharma in minor settlements like Harmosia and Phra."))

# Register BOTH major & minor Hindu temple chains directly into vanilla att_bas_religion (just like Zoroastrianism, Judaism, Semitic, Slavic!)
$basTbl = Read-VanillaTable "building_chain_availability_sets_tables" "building_chain_availability_sets"
Write-ModTsv $basTbl "gupta_building_chain_availability_sets" @(
    @("gupta_bch_religion_hinduism",       "att_bas_religion"),
    @("gupta_bch_religion_hinduism_minor", "att_bas_religion")
)

# Register in building_set_to_building_junctions (att_building_set_religion)
$bstbTbl = Read-VanillaTable "building_set_to_building_junctions_tables" "building_set_to_building_junctions"
Write-ModTsv $bstbTbl "gupta_building_set_to_building_junctions" @(
    @("gupta_bch_religion_hinduism",       "", "att_building_set_religion", "false"),
    @("gupta_bch_religion_hinduism_minor", "", "att_building_set_religion", "false")
)

# Map BOTH chains to generic settlement slots
$bcsTbl = Read-VanillaTable "building_chain_to_slots_tables" "building_chain_to_slots"
Write-ModTsv $bcsTbl "gupta_building_chain_to_slots" @(
    @("gupta_bch_religion_hinduism",       "settlement_sho_generic"),
    @("gupta_bch_religion_hinduism_minor", "settlement_sho_generic")
)

$blTbl = Read-VanillaTable "building_levels_tables" "building_levels"
$templeSpecs = @(
    @{
        Key="gupta_bld_hindu_shrine_1"; Chain="gupta_bch_religion_hinduism"; Level="0"; Time="2"; Cost="1600"; Idx="90501"; Base="att_bld_religion_zoroastrian_major_fire_1"; Icon="gupta_bld_hindu_shrine_1"
        Name="Village Shrine"
        Short="A humble sacred shrine of flowers, lamps, and carved stone bringing Dharma to the frontier."
        Flavour="Even on the arid western fringes of Makran, Gupta settlers raise open-air stone shrines dedicated to the Devas. Incense, oil lamps, and daily Vedic recitations anchor the community and draw local townsfolk toward Hinduism."
        Effects = @(
            @("att_effect_public_order_base",                "province_to_province_own", "2", "1", "0"),
            @("att_effect_religion_conversion_hinduism",     "region_to_region_own",     "4", "2", "0"),
            @("att_effect_religion_osmosis_hinduism",        "province_to_province_own", "1", "0", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_mandir_2"; Chain="gupta_bch_religion_hinduism"; Level="1"; Time="3"; Cost="3200"; Idx="90502"; Base="att_bld_religion_zoroastrian_major_fire_2"; Icon="gupta_bld_hindu_mandir_2"
        Name="Mandir"
        Short="A sculpted stone Gupta mandir with a rising shikhara tower, enabling priests and spreading Dharma."
        Flavour="Modeled after the classic sandstone temples of Mathura and Deogarh, the Mandir houses a pillared mandapa hall and sanctum sanctorum. Learned acharyas and temple priests organize festivals, charity, and conversion across the province."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary", "province_to_province_own", "1", "1", "0"),
            @("att_effect_public_order_base",                  "province_to_province_own", "4", "2", "0"),
            @("att_effect_religion_conversion_hinduism",       "region_to_region_own",     "6", "3", "0"),
            @("att_effect_religion_osmosis_hinduism",          "province_to_province_own", "2", "1", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_vishnu_3"; Chain="gupta_bch_religion_hinduism"; Level="2"; Time="4"; Cost="6000"; Idx="90503"; Base="att_bld_religion_zoroastrian_major_fire_3"; Icon="gupta_bld_hindu_vishnu_3"
        Name="Temple of Vishnu"
        Short="A grand Vaishnava temple honoring Vishnu the Preserver, richly endowed by maritime merchant guilds."
        Flavour="Devout Vaishnavas like Emperor Chandragupta II-styled Paramabhagavata-lavishly patronized temples of Vishnu. Merchant shrenis gather in its colonnaded courtyards, funding sea voyages and boosting imperial trade and commercial wealth."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary", "province_to_province_own", "1",   "1",   "0"),
            @("att_effect_public_order_base",                  "province_to_province_own", "6",   "3",   "0"),
            @("att_effect_religion_conversion_hinduism",       "region_to_region_own",     "8",   "4",   "0"),
            @("att_effect_religion_osmosis_hinduism",          "province_to_province_own", "3",   "1",   "0"),
            @("att_effect_economy_gdp_mod_commerce_all",       "province_to_region_own",   "15",  "8",   "0"),
            @("att_effect_economy_gdp_trade_local",            "building_to_building_own", "350", "175", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_shiva_3"; Chain="gupta_bch_religion_hinduism"; Level="2"; Time="4"; Cost="6000"; Idx="90504"; Base="att_bld_religion_zoroastrian_major_fire_3"; Icon="gupta_bld_hindu_shiva_3"
        Name="Temple of Shiva"
        Short="A monumental Shaiva temple with sacred bathing tanks that purify the city and temper warrior armour & discipline."
        Flavour="Built around terraced stone stepwells and purifying temple tanks, the Temple of Shiva brings clean water and sanitation to crowded quarters while warrior devotees bless their mail and train in steadfast defensive discipline."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary",          "province_to_province_own", "1",  "1", "0"),
            @("att_effect_public_order_base",                           "province_to_province_own", "6",  "3", "0"),
            @("att_effect_religion_conversion_hinduism",                "region_to_region_own",     "8",  "4", "0"),
            @("att_effect_religion_osmosis_hinduism",                   "province_to_province_own", "3",  "1", "0"),
            @("att_effect_sanitation_buildings",                        "region_to_region_own",     "5",  "3", "0"),
            @("att_effect_sanitation_buildings_region",                 "province_to_region_own",   "3",  "1", "0"),
            @("att_effect_unit_equipment_armour_silver",                "province_to_province_own", "10", "5", "0"),
            @("att_effect_force_army_campaign_experience_base_infantry","province_to_province_own", "2",  "1", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_vihara_3"; Chain="gupta_bch_religion_hinduism"; Level="2"; Time="4"; Cost="6000"; Idx="90505"; Base="att_bld_religion_zoroastrian_major_fire_3"; Icon="gupta_bld_hindu_vihara_3"
        Name="Hindu Vihara"
        Short="A grand Hindu monastic hall and vidyapeetha under Gupta royal patronage, accelerating scholarship and research."
        Flavour="Modelled on the great Hindu viharas, mathas, and agraharas endowed by Gupta emperors, this pillared complex of shrines, libraries, and lecture halls gathers Indian scholars, astronomers, mathematicians, and physicians to advance imperial learning."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary", "province_to_province_own", "1",  "1", "0"),
            @("att_effect_public_order_base",                  "province_to_province_own", "6",  "3", "0"),
            @("att_effect_religion_conversion_hinduism",       "region_to_region_own",     "8",  "4", "0"),
            @("att_effect_religion_osmosis_hinduism",          "province_to_province_own", "3",  "1", "0"),
            @("att_effect_technology_research_points",         "faction_to_faction_own",   "15", "8", "0")
        )
    },
    # MINOR SETTLEMENT HINDU TEMPLE LADDER (buildable in Harmosia, Phra, and all minor towns!)
    @{
        Key="gupta_bld_hindu_minor_1"; Chain="gupta_bch_religion_hinduism_minor"; Level="0"; Time="2"; Cost="1400"; Idx="90506"; Base="att_bld_religion_zoroastrian_minor_1"; Icon="gupta_bld_hindu_shrine_1"
        Name="Frontier Shrine"
        Short="A local roadside shrine of carved sandstone bringing Sanatan Dharma to minor frontier settlements."
        Flavour="Small sandstone shrines along caravan roads and coastal quays gather farmers, sailors, and garrison soldiers for evening lamps and Vedic hymns."
        Effects = @(
            @("att_effect_public_order_base",            "province_to_province_own", "2", "1", "0"),
            @("att_effect_religion_conversion_hinduism", "region_to_region_own",     "3", "1", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_minor_2"; Chain="gupta_bch_religion_hinduism_minor"; Level="1"; Time="3"; Cost="2800"; Idx="90507"; Base="att_bld_religion_zoroastrian_minor_2"; Icon="gupta_bld_hindu_mandir_2"
        Name="Town Mandir"
        Short="A pillared sandstone mandir with a rising shikhara tower serving minor towns and trading ports."
        Flavour="Built by local merchant guilds and garrison commanders, the Town Mandir raises a distinct Nagara spire above the rooftops, reinforcing civic order and Hindu devotion."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary", "province_to_province_own", "1", "1", "0"),
            @("att_effect_public_order_base",                  "province_to_province_own", "4", "2", "0"),
            @("att_effect_religion_conversion_hinduism",       "region_to_region_own",     "5", "2", "0"),
            @("att_effect_religion_osmosis_hinduism",          "province_to_province_own", "1", "0", "0")
        )
    },
    @{
        Key="gupta_bld_hindu_minor_3"; Chain="gupta_bch_religion_hinduism_minor"; Level="2"; Time="4"; Cost="5000"; Idx="90508"; Base="att_bld_religion_zoroastrian_minor_3"; Icon="gupta_bld_hindu_vishnu_3"
        Name="Sacred Tirtha"
        Short="A celebrated pilgrimage sanctuary with stepped bathing tanks drawing merchants and devotees across the frontier."
        Flavour="Sacred tirthas combine stepped water tanks, shaded dharamshalas, and richly carved shikhara shrines, purifying the town while enriching local commerce."
        Effects = @(
            @("att_effect_agent_enable_recruitment_dignitary", "province_to_province_own", "1",  "1", "0"),
            @("att_effect_public_order_base",                  "province_to_province_own", "6",  "3", "0"),
            @("att_effect_religion_conversion_hinduism",       "region_to_region_own",     "7",  "3", "0"),
            @("att_effect_religion_osmosis_hinduism",          "province_to_province_own", "2",  "1", "0"),
            @("att_effect_sanitation_buildings",               "region_to_region_own",     "3",  "1", "0"),
            @("att_effect_economy_gdp_mod_commerce_all",       "province_to_region_own",   "10", "5", "0")
        )
    }
)

$blRows  = @()
$bejRows = @()
$bcvRows = @()
$bcvTbl  = Read-VanillaTable "building_culture_variants_tables" "building_culture_variants"
$bejTbl  = Read-VanillaTable "building_effects_junction_tables" "building_effects_junction"

foreach ($ts in $templeSpecs) {
    $bl = Clone-VanillaRow $blTbl "level_name" $ts.Base
    Set-Field $bl "level_name"           $ts.Key
    Set-Field $bl "chain"                $ts.Chain
    Set-Field $bl "level"                $ts.Level
    Set-Field $bl "create_time"          $ts.Time
    Set-Field $bl "create_cost"          $ts.Cost
    Set-Field $bl "religion_requirement" "att_rel_hinduism"
    Set-Field $bl "resource_requirement" ""
    Set-Field $bl "unique_index"         $ts.Idx
    $blRows += $bl

    $bcv = Clone-VanillaRow $bcvTbl "building" $ts.Base
    Set-Field $bcv "building"          $ts.Key
    Set-Field $bcv "icon"              $ts.Icon
    Set-Field $bcv "short_description" $ts.Key
    Set-Field $bcv "flavour"           $ts.Key
    $bcvRows += $bcv

    foreach ($ef in $ts.Effects) {
        $bejRows += ,(@($ts.Key, $ef[0], $ef[1], $ef[2], $ef[3], $ef[4]))
    }

    $locRows += ,(@("building_culture_variants_name_$($ts.Key)", $ts.Name))
    $locRows += ,(@("building_short_description_texts_short_description_$($ts.Key)", $ts.Short))
    $locRows += ,(@("building_flavour_texts_flavour_$($ts.Key)", $ts.Flavour))
}

Write-ModTsv $blTbl  "gupta_building_levels"           $blRows
Write-ModTsv $bcvTbl "gupta_building_culture_variants" $bcvRows
Write-ModTsv $bejTbl "gupta_building_effects_junction" $bejRows

# Branching major upgrades (Shrine -> Mandir -> Vishnu | Shiva | Hindu Vihara) + Minor upgrades (Minor 1 -> 2 -> 3)
$bujTbl = Read-VanillaTable "building_upgrades_junction_tables" "building_upgrades_junction"
Write-ModTsv $bujTbl "gupta_building_upgrades_junction" @(
    @("gupta_bld_hindu_shrine_1", "gupta_bld_hindu_mandir_2"),
    @("gupta_bld_hindu_mandir_2", "gupta_bld_hindu_vishnu_3"),
    @("gupta_bld_hindu_mandir_2", "gupta_bld_hindu_shiva_3"),
    @("gupta_bld_hindu_mandir_2", "gupta_bld_hindu_vihara_3"),
    @("gupta_bld_hindu_minor_1",  "gupta_bld_hindu_minor_2"),
    @("gupta_bld_hindu_minor_2",  "gupta_bld_hindu_minor_3")
)

# ==============================================================================
# 3. CULTURAL & POLITICAL COMPLETENESS:
#    - Authentic Sanskrit/Gupta Character Name Pool (names_group = 900)
#    - Gupta Political Parties (Imperial House of Gupta & Council of Samantas)
#    - Frontend Leader Registration & Gupta Rebel Army Units
# ==============================================================================

$ngTbl = Read-VanillaTable "names_groups_tables" "names_groups"
Write-ModTsv $ngTbl "gupta_names_groups" @(,@("900"))

$noTbl = Read-VanillaTable "name_orders_tables" "name_orders"
Write-ModTsv $noTbl "gupta_name_orders" @(
    @("900", "0", "forename"),
    @("900", "1", "other"),
    @("900", "2", "clan_name"),
    @("900", "3", "family_name")
)

$nTbl = Read-VanillaTable "names_tables" "names"
$maleNames = @(
    "Amrakardava","Virasena","Prithvishena","Shikharaswami","Chakrapalita","Harishena",
    "Govindagupta","Kumaragupta","Skandagupta","Samudragupta","Vishnugupta","Budhagupta",
    "Narasimhagupta","Ghatotkacha","Kalidasa","Aryabhata","Varahamihira","Vishakhadatta",
    "Amarasimha","Devagupta","Ramagupta","Parnadatta","Bhaskaravarman","Yashodharman"
)
$femaleNames = @(
    "Dhruvadevi","Prabhavatigupta","Kumaradevi","Dattadevi","Anantadevi",
    "Kuberanaga","Devaki","Arundhati","Vasavadatta","Shakuntala"
)
$nameRows = @()
$nid = 900001001
foreach ($mn in $maleNames) {
    $nameRows += ,(@("900", "0", "0", "1", "$nid"))
    $locRows  += ,(@("names_name_$nid", $mn))
    $nid++
}
foreach ($fn in $femaleNames) {
    $nameRows += ,(@("900", "0", "1", "1", "$nid"))
    $locRows  += ,(@("names_name_$nid", $fn))
    $nid++
}
Write-ModTsv $nTbl "gupta_names" $nameRows

# Political Parties for att_fact_makran
$ppTbl = Read-VanillaTable "political_parties_tables" "political_parties"
Write-ModTsv $ppTbl "gupta_political_parties" @(
    @("gupta_politics_imperial_house", "true",  "x", "gupta_faction_trait_golden_age", "45"),
    @("gupta_politics_samantas",       "false", "x", "att_bundle_dummy",               "55")
)
$locRows += ,(@("political_parties_name_localised_gupta_politics_imperial_house",        "Imperial House of Gupta"))
$locRows += ,(@("political_parties_description_localised_gupta_politics_imperial_house", "Dispatched west by Maharajadhiraja Chandragupta II Vikramaditya of Pataliputra and led in the field by Mahasenapati Amrakardava, the Imperial House commands the Gupta Western Expedition from Pura in the name of Sanatan Dharma."))
$locRows += ,(@("political_parties_name_localised_gupta_politics_samantas",              "Council of Samantas"))
$locRows += ,(@("political_parties_description_localised_gupta_politics_samantas",       "Feudatory princes, guild-masters, and frontier mahadandanayakas who supply troops and tribute to the Gupta throne—and watch closely for any sign of imperial weakness."))

$fppTbl = Read-VanillaTable "faction_political_parties_junctions_tables" "faction_political_parties_junctions"
Write-ModTsv $fppTbl "gupta_faction_political_parties_junctions" @(
    @("att_fact_makran", "gupta_politics_imperial_house"),
    @("att_fact_makran", "gupta_politics_samantas")
)

# Frontend faction leader entry (points to custom Indian Mahasenapati Amrakardava VMD!)
$fflTbl = Read-VanillaTable "frontend_faction_leaders_tables" "frontend_faction_leaders"
Write-ModTsv $fflTbl "gupta_frontend_faction_leaders" @(
    ,@(
        "animations\ROME2\human\front_end\dlc_sands\wip_att_front_end_poses_sands_himyar_01.anim",
        "gupta_politics_imperial_house",
        "VariantMeshes/VariantMeshDefinitions/gupta_frontend_faction_leader_0.VariantMeshDefinition",
        "0", "0",
        "animations\ROME2\human\front_end\dlc_sands\wip_att_front_end_poses_sands_himyar_01.anim"
    )
)

# Rebel units for att_fact_makran (adds Gupta units so rebellions in Pura field Gupta troops!)
$fruTbl = Read-VanillaTable "faction_rebellion_units_junctions_tables" "faction_rebellion_units_junctions"
Write-ModTsv $fruTbl "gupta_faction_rebellion_units_junctions" @(
    @("att_fact_makran", "gupta_forest_levy_spearmen"),
    @("att_fact_makran", "gupta_dhanurdhara"),
    @("att_fact_makran", "gupta_deccan_skirmishers"),
    @("att_fact_makran", "gupta_gujarat_shield_bearers"),
    @("att_fact_makran", "gupta_khandadhara"),
    @("att_fact_makran", "gupta_royal_khadgadhara"),
    @("att_fact_makran", "gupta_ashvarohi"),
    @("att_fact_makran", "gupta_indian_war_elephants")
)

# Write consolidated Phase 3 localization
Write-LocTsv "!gupta_phase3" $locRows

Write-Host "`nAll Phase 3 Grand Campaign religion, temple, political, and naming TSVs generated!" -ForegroundColor Yellow
