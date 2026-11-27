<#
.SYNOPSIS
    Generates authentic Indian (Gupta Empire) character VMDs, DB tables, and a 3D QA preview sheet:
      - Faction Select Hero: Mahasenapati Amrakardava (gupta_frontend_faction_leader_0)
      - In-game Faction Leader (gupta_gen_fl)
      - 6 Indian Generals (gupta_gen_01..06) + 6 matching Indian Politicians/Statesmen (gupta_gen_01..06_pol)
      - 3 Indian Agents: Purohita (dignitary), Guptachara (spy), Yoddha Champion (champion)
      - 4 Indian Royal Court Women (gupta_wife_01..04)
      - DB tables: agent_uniforms, campaign_character_art_sets, campaign_character_arts, frontend_faction_leaders
      - All male characters: warm South Asian brown skin (skin02), Indian moustaches or clean-shaven (ZERO beards),
        and white/ivory/saffron Indian pagri turbans!
#>
$ErrorActionPreference = "Stop"
$modRoot   = Split-Path -Parent $PSScriptRoot
$refDb     = Join-Path $modRoot "vanilla_ref\db"
$outDb     = Join-Path $modRoot "db"
$vmdDir    = Join-Path $modRoot "variantmeshes\variantmeshdefinitions"
$attData   = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
New-Item -ItemType Directory -Path $vmdDir -Force | Out-Null

# Ensure vanilla_ref has agent_uniforms, campaign_character_art_sets, campaign_character_arts
foreach ($t in @("agent_uniforms_tables", "campaign_character_art_sets_tables", "campaign_character_arts_tables")) {
    $dst = Join-Path $refDb $t
    $src = Join-Path $modRoot "work\_char_art_van\$t"
    if (-not (Test-Path $dst) -and (Test-Path $src)) {
        New-Item -ItemType Directory -Path $dst -Force | Out-Null
        Copy-Item "$src\*.tsv" $dst -Force
    }
}

function Read-VanillaTable([string]$tableName, [string]$fileName) {
    $path = Join-Path $refDb "$tableName\$fileName.tsv"
    if (-not (Test-Path $path)) { throw "Missing vanilla ref TSV: $path" }
    $lines = Get-Content -Path $path -Encoding UTF8
    $headers = [string[]]($lines[0] -split "`t")
    $metaParts = ($lines[1] -split "`t")[0] -split ";"
    return @{ Headers = $headers; Table = $tableName; Version = $metaParts[1]; Lines = $lines }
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
    foreach ($r in $rows) { [void]$sb.AppendLine(($r -join "`t")) }
    [IO.File]::WriteAllText($outPath, $sb.ToString(), $utf8NoBom)
    Write-Host "[GEN] db\$($tbl.Table)\$customTableFileName.tsv ($($rows.Count) rows)" -ForegroundColor Green
}

function Write-Vmd([string]$name, [string]$xml) {
    $p = Join-Path $vmdDir "$name.variantmeshdefinition"
    [IO.File]::WriteAllText($p, $xml, $utf8NoBom)
    Write-Host "[VMD] $name.variantmeshdefinition" -ForegroundColor Cyan
}

# Helper to build a clean Indian character VMD
function New-IndianVmdXml {
    param(
        [string]$SkinModel,
        [bool]$HasMoustache,
        [string]$HairSlotName = "hair", # "hair" for frontend/generals, "facial_hair" for politicians
        [string]$HelmetModel,
        [string]$HelmetTint = 'red="0.97" green="0.95" blue="0.90"',
        [string]$Role = "general",      # frontend, general, politician, dignitary, spy, champion
        [string]$SashModel = "VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_pattern_01.rigid_model_v2",
        [string]$CloakTint = ""
    )

    $hairBlock = if ($HasMoustache) {
@"
			<SLOT name="$HairSlotName" >
				<VARIANT_MESH model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" >
					<TINT red="0.06" green="0.05" blue="0.04" random_range="0.02" />
				</VARIANT_MESH>
			</SLOT>
"@
    } else {
        "`t`t`t<SLOT name=`"$HairSlotName`" />"
    }

    $helmBlock = @"
			<SLOT name="helmets" >
				<VARIANT_MESH model="$HelmetModel" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="$HelmetModel" >
					<TINT $HelmetTint random_range="0.03" />
				</VARIANT_MESH>
			</SLOT>
"@

    $clothingBlock = switch ($Role) {
        "frontend" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH>
					<SLOT name="tunics" >
						<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/eastern_noble_tunic_01_cut01.rigid_model_v2" mask0="1" mask1="0" >
							<SLOT name="armour" >
								<VARIANT_MESH model="VariantMeshes/_VariantModels/man/armour/att_es_himyar_leaf_scale_armour.rigid_model_v2" />
							</SLOT>
							<SLOT name="belts" >
								<VARIANT_MESH model="VariantMeshes/_VariantModels/man/accessories/att_es_sash.rigid_model_v2" />
							</SLOT>
							<SLOT name="trousers" >
								<VARIANT_MESH>
									<SLOT name="trousers" >
										<VARIANT_MESH model="VariantMeshes/_VariantModels/man/trousers/eastern_noble_trousers_01_cut.rigid_model_v2" mask1="2" mask2="1" />
									</SLOT>
								</VARIANT_MESH>
							</SLOT>
						</VARIANT_MESH>
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
"@
        }
        "general" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH>
					<SLOT name="tunics" >
						<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/eastern_noble_tunic_01_cut01.rigid_model_v2" mask0="1" mask1="0" >
							<SLOT name="armour" >
								<VARIANT_MESH model="VariantMeshes/_VariantModels/man/armour/att_es_himyar_leaf_scale_armour.rigid_model_v2" />
							</SLOT>
							<SLOT name="belts" >
								<VARIANT_MESH model="VariantMeshes/_VariantModels/man/accessories/att_es_sash.rigid_model_v2" />
							</SLOT>
							<SLOT name="trousers" >
								<VARIANT_MESH>
									<SLOT name="trousers" >
										<VARIANT_MESH model="VariantMeshes/_VariantModels/man/trousers/eastern_noble_trousers_01_cut.rigid_model_v2" mask1="2" mask2="1" />
									</SLOT>
								</VARIANT_MESH>
							</SLOT>
						</VARIANT_MESH>
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
"@
        }
        "politician" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" mask0="1" mask1="2" mask2="0" >
					<SLOT name="trousers" >
						<VARIANT_MESH model="VariantMeshes/_VariantModels/man/trousers/eastern_noble_trousers_01_cut.rigid_model_v2" mask1="2" mask2="1" />
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
"@
        }
        "dignitary" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" mask0="2" mask1="0" mask2="1" >
					<SLOT name="trousers" >
						<VARIANT_MESH model="VariantMeshes/_VariantModels/man/trousers/eastern_noble_trousers_01_cut.rigid_model_v2" mask1="2" mask2="0" />
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
"@
        }
        "spy" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH>
					<SLOT name="tunics" >
						<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/eastern_noble_tunic_01_cut01.rigid_model_v2" mask0="1" mask1="0" >
							<SLOT name="armour" />
							<SLOT name="belts" >
								<VARIANT_MESH model="VariantMeshes/_VariantModels/man/accessories/att_es_sash.rigid_model_v2" />
							</SLOT>
							<SLOT name="trousers" >
								<VARIANT_MESH>
									<SLOT name="trousers" >
										<VARIANT_MESH model="VariantMeshes/_VariantModels/man/trousers/eastern_noble_trousers_01_cut.rigid_model_v2" mask1="1" mask2="0" />
									</SLOT>
								</VARIANT_MESH>
							</SLOT>
						</VARIANT_MESH>
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
"@
        }
        "champion" {
@"
			<SLOT name="clothing" >
				<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/clothing/att_eastern_elite_mail.VariantMeshDefinition" />
			</SLOT>
"@
        }
    }

    $cloakInner = if ($CloakTint) {
@"
				<VARIANT_MESH model="$SashModel" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="$SashModel" mask0="1" mask1="2" mask2="0" >
					<TINT $CloakTint random_range="0.03" />
				</VARIANT_MESH>
"@
    } else {
@"
				<VARIANT_MESH model="$SashModel" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="$SashModel" mask0="1" mask1="2" mask2="0" />
"@
    }

    $weaponsBlock = switch ($Role) {
        "frontend" {
@"
			<SLOT name="shield" attach_point="weapon_03" >
				<VARIANT_MESH>
					<SLOT name="shields" >
						<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/shield/att_leather_ornate_shield.VariantMeshDefinition" />
					</SLOT>
					<SLOT name="boss" >
						<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/bosses/att_medium_curved_eastern.VariantMeshDefinition" />
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
			<SLOT name="boss" attach_point="weapon_03" />
			<SLOT name="weapon_1" attach_point="weapon_01" />
			<SLOT name="weapon_2" attach_point="weapon_02" >
				<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/weapons/att_sword_khanda.VariantMeshDefinition" />
			</SLOT>
			<SLOT name="weapon_3" attach_point="weapon_04" />
			<SLOT name="weapon_4" attach_point="weapon_05" />
"@
        }
        "general" {
@"
			<SLOT name="shield" attach_point="weapon_03" >
				<VARIANT_MESH>
					<SLOT name="shields" >
						<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/shield/att_leather_ornate_shield.VariantMeshDefinition" />
					</SLOT>
					<SLOT name="boss" >
						<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/bosses/att_medium_curved_eastern.VariantMeshDefinition" />
					</SLOT>
				</VARIANT_MESH>
			</SLOT>
			<SLOT name="boss" attach_point="weapon_03" />
			<SLOT name="weapon_1" attach_point="weapon_01" />
			<SLOT name="weapon_2" attach_point="weapon_02" >
				<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/weapons/att_sword_khanda.VariantMeshDefinition" />
			</SLOT>
			<SLOT name="weapon_3" attach_point="weapon_04" />
			<SLOT name="weapon_4" attach_point="weapon_05" />
"@
        }
        "dignitary" {
@"
			<SLOT name="shield" />
			<SLOT name="weapon_1" attach_point="weapon_01,weapon_02" />
			<SLOT name="weapon_2" attach_point="weapon_01" >
				<VARIANT_MESH model="VariantMeshes/_VariantModels/man/skin/campaign/eastern_dignitary_priest/eastern_dignitary_priest_staff_01_prop.rigid_model_v2" />
			</SLOT>
			<SLOT name="weapon_3" />
			<SLOT name="weapon_4" />
"@
        }
        "champion" {
@"
			<SLOT name="shield" attach_point="weapon_03" />
			<SLOT name="weapon_1" attach_point="weapon_01" />
			<SLOT name="weapon_2" attach_point="weapon_02" >
				<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/weapons/att_sword_khanda.VariantMeshDefinition" />
			</SLOT>
			<SLOT name="weapon_3" attach_point="weapon_04" />
			<SLOT name="weapon_4" attach_point="weapon_05" />
"@
        }
        default {
@"
			<SLOT name="shield" />
			<SLOT name="weapon_1" />
			<SLOT name="weapon_2" />
			<SLOT name="weapon_3" />
			<SLOT name="weapon_4" />
"@
        }
    }

    $propsBlock = if ($Role -eq "politician" -or $Role -eq "dignitary") {
@"
			<SLOT name="props" >
				<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/leg/att_eastern_arab_shoes.VariantMeshDefinition" />
			</SLOT>
"@
    } else {
        "`t`t`t<SLOT name=`"props`" />"
    }

    return @"
<VARIANT_MESH>
	<SLOT name="base" >
		<VARIANT_MESH>
			<SLOT name="skin" >
				<VARIANT_MESH model="$SkinModel" />
			</SLOT>
$hairBlock
$propsBlock
			<SLOT name="accessories" />
$helmBlock
$clothingBlock
			<SLOT name="cloaks" >
$cloakInner
			</SLOT>
			<SLOT name="vambraces" />
			<SLOT name="greaves" />
$weaponsBlock
		</VARIANT_MESH>
	</SLOT>
</VARIANT_MESH>
"@
}

# ==============================================================================
# 1. GENERATE ALL INDIAN CHARACTER VMDs
#    Warm South Asian brown skins (att_cine_eastern_01..06_skin02_cut_2)
#    Clean-shaven or crisp black Indian moustache (ZERO beards!)
#    Authentic Indian pagri turbans (nubian_headdress_01 / 02 / elite)
# ==============================================================================

# Faction Select Screen Leader: Mahasenapati Amrakardava
# Warm South Asian brown skin (04_skin02), crisp black Indian moustache (NO beard),
# full royal ivory-white Indian pagri (nubian_headdress_01 - NO desert chin-wrap!),
# gilded royal scale armour, crimson pleated Indian uttariya sash, khanda & ornate round shield!
$amraXml = New-IndianVmdXml `
    -SkinModel "VariantMeshes/_VariantModels/man/skin/att_cine_eastern_04_skin02_cut_2.rigid_model_v2" `
    -HasMoustache $true `
    -HairSlotName "hair" `
    -HelmetModel "VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" `
    -HelmetTint 'red="0.98" green="0.97" blue="0.93"' `
    -Role "frontend" `
    -SashModel "VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2"
Write-Vmd "gupta_frontend_faction_leader_0" $amraXml

# In-game Faction Leader uniform (matching Amrakardava!)
Write-Vmd "gupta_gen_fl" $amraXml

# 6 Distinct Indian Generals + 6 Matching Indian Politicians / Statesmen
# ALL use pure Indian pagris (nubian_headdress_01 / 02 - ZERO desert chin-wraps, ZERO beards!)
$charSpecs = @(
    @{ Id="01"; Skin="att_cine_eastern_04_skin02_cut_2"; Moust=$true;  GenHelm="nubian_headdress_01"; PolHelm="nubian_headdress_01"; Tint='red="0.98" green="0.97" blue="0.93"'; Sash="att_es_pleated_sash_plain" },
    @{ Id="02"; Skin="att_cine_eastern_01_skin02_cut_2"; Moust=$true;  GenHelm="nubian_headdress_01"; PolHelm="nubian_headdress_01"; Tint='red="0.95" green="0.92" blue="0.84"'; Sash="att_es_pleated_sash_pattern_01" },
    @{ Id="03"; Skin="att_cine_eastern_02_skin02_cut_2"; Moust=$false; GenHelm="nubian_headdress_02"; PolHelm="nubian_headdress_01"; Tint='red="0.98" green="0.97" blue="0.94"'; Sash="att_es_pleated_sash_pattern_02" },
    @{ Id="04"; Skin="att_cine_eastern_03_skin02_cut_2"; Moust=$true;  GenHelm="nubian_headdress_01"; PolHelm="nubian_headdress_01"; Tint='red="0.90" green="0.54" blue="0.18"'; Sash="att_es_pleated_sash_pattern_01" },
    @{ Id="05"; Skin="att_cine_eastern_05_skin02_cut_2"; Moust=$false; GenHelm="nubian_headdress_01"; PolHelm="nubian_headdress_02"; Tint='red="0.98" green="0.96" blue="0.91"'; Sash="att_es_pleated_sash_plain" },
    @{ Id="06"; Skin="att_cine_eastern_06_skin02_cut_2"; Moust=$true;  GenHelm="nubian_headdress_02"; PolHelm="nubian_headdress_01"; Tint='red="0.96" green="0.94" blue="0.88"'; Sash="att_es_pleated_sash_pattern_02" }
)

foreach ($cs in $charSpecs) {
    $genXml = New-IndianVmdXml `
        -SkinModel "VariantMeshes/_VariantModels/man/skin/$($cs.Skin).rigid_model_v2" `
        -HasMoustache $cs.Moust `
        -HairSlotName "hair" `
        -HelmetModel "VariantMeshes/_VariantModels/man/helmets/$($cs.GenHelm).rigid_model_v2" `
        -HelmetTint $cs.Tint `
        -Role "general" `
        -SashModel "VariantMeshes/_VariantModels/man/tunics/$($cs.Sash).rigid_model_v2"
    Write-Vmd "gupta_gen_$($cs.Id)" $genXml

    $polXml = New-IndianVmdXml `
        -SkinModel "VariantMeshes/_VariantModels/man/skin/$($cs.Skin).rigid_model_v2" `
        -HasMoustache $cs.Moust `
        -HairSlotName "hair" `
        -HelmetModel "VariantMeshes/_VariantModels/man/helmets/$($cs.PolHelm).rigid_model_v2" `
        -HelmetTint $cs.Tint `
        -Role "politician" `
        -SashModel "VariantMeshes/_VariantModels/man/tunics/$($cs.Sash).rigid_model_v2"
    Write-Vmd "gupta_gen_$($cs.Id)_pol" $polXml
}

# 3 Indian Agents: Purohita (Dignitary), Guptachara (Spy), Yoddha (Champion)
Write-Vmd "gupta_agent_dignitary_01" (New-IndianVmdXml `
    -SkinModel "VariantMeshes/_VariantModels/man/skin/att_cine_eastern_02_skin02_cut_2.rigid_model_v2" `
    -HasMoustache $false -HairSlotName "facial_hair" `
    -HelmetModel "VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" `
    -HelmetTint 'red="0.98" green="0.97" blue="0.94"' -Role "dignitary" `
    -SashModel "VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2")

Write-Vmd "gupta_agent_spy_01" (New-IndianVmdXml `
    -SkinModel "VariantMeshes/_VariantModels/man/skin/att_cine_eastern_05_skin02_cut_2.rigid_model_v2" `
    -HasMoustache $false -HairSlotName "facial_hair" `
    -HelmetModel "VariantMeshes/_VariantModels/man/helmets/eastern_bandana.rigid_model_v2" `
    -HelmetTint 'red="0.32" green="0.16" blue="0.12"' -Role "spy" `
    -SashModel "VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2")

Write-Vmd "gupta_agent_champion_01" (New-IndianVmdXml `
    -SkinModel "VariantMeshes/_VariantModels/man/skin/att_cine_eastern_04_skin02_cut_2.rigid_model_v2" `
    -HasMoustache $true -HairSlotName "hair" `
    -HelmetModel "VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" `
    -HelmetTint 'red="0.98" green="0.97" blue="0.94"' -Role "champion" `
    -SashModel "VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_pattern_02.rigid_model_v2")

# ==============================================================================
# 2. DB TABLES: agent_uniforms, campaign_character_art_sets, campaign_character_arts, frontend_faction_leaders
# ==============================================================================

# 2A. agent_uniforms_tables (include dedicated rows for BOTH generals AND _pol politicians, matching vanilla!)
$auTbl = Read-VanillaTable "agent_uniforms_tables" "agent_uniforms"
# Columns: filename, uniform_name, battle_filename, campaign_porthole_filename, audio_armour_type, audio_weapon_type, audio_shield_type, campaign_politician_filename
$auRows = @(
    ,@("gupta_gen_fl", "gupta_gen_fl", "gupta_gen_fl", "gupta_gen_fl", "metal", "sword", "metal", "gupta_gen_01_pol")
)
foreach ($cs in $charSpecs) {
    $id = $cs.Id
    $auRows += ,(@("gupta_gen_$id",     "gupta_gen_$id",     "gupta_gen_$id",     "gupta_gen_$id",     "chainmail", "sword", "wood", "gupta_gen_${id}_pol"))
    $auRows += ,(@("gupta_gen_${id}_pol","gupta_gen_${id}_pol","gupta_gen_${id}_pol","gupta_gen_${id}_pol","cloth",     "sword", "wood", "gupta_gen_${id}_pol"))
}
$auRows += ,(@("gupta_agent_dignitary_01", "gupta_agent_dignitary_01", "", "gupta_agent_dignitary_01", "cloth", "sword", "body", ""))
$auRows += ,(@("gupta_agent_spy_01",       "gupta_agent_spy_01",       "", "gupta_agent_spy_01",       "cloth", "sword", "body", ""))
$auRows += ,(@("gupta_agent_champion_01",  "gupta_agent_champion_01",  "", "gupta_agent_champion_01",  "segmented", "sword", "wood", ""))
Write-ModTsv $auTbl "gupta_agent_uniforms" $auRows

# 2A-bis. CRITICAL: Register ALL 17 custom character VMDs in variants_tables!
# Without variants_tables entries, Attila cannot resolve agent_uniforms VMDs on the campaign map or
# in the Family Tree 3D porthole, causing T-posing placeholder mannequins & blank portraits!
$varTbl = Read-VanillaTable "variants_tables" "variants"
$charVarRows = @()
foreach ($vName in @(
    "gupta_frontend_faction_leader_0",
    "gupta_gen_fl",
    "gupta_agent_dignitary_01",
    "gupta_agent_spy_01",
    "gupta_agent_champion_01"
)) {
    $charVarRows += ,(@($vName))
}
foreach ($cs in $charSpecs) {
    $charVarRows += ,(@("gupta_gen_$($cs.Id)"))
    $charVarRows += ,(@("gupta_gen_$($cs.Id)_pol"))
}
Write-ModTsv $varTbl "gupta_char_variants" $charVarRows

# 2B. campaign_character_art_sets_tables (faction = att_fact_makran!)
$ccasTbl = Read-VanillaTable "campaign_character_art_sets_tables" "campaign_character_art_sets"
# Columns: agent_type, art_set_id, culture, subculture, faction, is_custom, is_male, group
$ccasRows = @(
    @("general",   "gupta_general_frontend", "att_cult_eastern", "", "att_fact_makran", "true",  "true",  "main"),
    @("champion",  "gupta_agent_champion",   "",                 "", "att_fact_makran", "false", "true",  "main_bel"),
    @("dignitary", "gupta_agent_dignitary",  "",                 "", "att_fact_makran", "false", "true",  "main_bel"),
    @("spy",       "gupta_agent_spy",        "",                 "", "att_fact_makran", "false", "true",  "main_bel")
)
foreach ($cs in $charSpecs) {
    $ccasRows += ,(@("general", "gupta_general_$($cs.Id)", "att_cult_eastern", "", "att_fact_makran", "false", "true", "main"))
}
for ($m = 7; $m -le 12; $m++) {
    $mStr = $m.ToString("00")
    $ccasRows += ,(@("general", "gupta_general_$mStr", "att_cult_eastern", "", "att_fact_makran", "false", "true", "main"))
}
for ($w = 1; $w -le 6; $w++) {
    $ccasRows += ,(@("general", "gupta_wife_0$w", "att_cult_eastern", "", "att_fact_makran", "false", "false", "main"))
}
Write-ModTsv $ccasTbl "gupta_campaign_character_art_sets" $ccasRows

# 2C. campaign_character_arts_tables
$ccaTbl = Read-VanillaTable "campaign_character_arts_tables" "campaign_character_arts"
# Columns: art_set_id, level, age, portrait, season, uniform, card, info, sea_uniform, navy_uniform, land_animation, sea_animation, navy_animation, id, religion, is_faction_leader
$ccaRows = @()
$nextId = 900100
$ph = "UI\Portraits\portrait_ph.png"

foreach ($cs in $charSpecs) {
    $as = "gupta_general_$($cs.Id)"
    $u  = "gupta_gen_$($cs.Id)"
    # Babies & teens (both fl=false and fl=true, matching vanilla att_general_eastern_01_himyar)
    foreach ($fl in @("false", "true")) {
        $ccaRows += ,(@($as, "0", "0", $ph, "none", "att_baby_east",        $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "ship_general", "ship_navy", "$nextId", "", $fl)); $nextId++
        $ccaRows += ,(@($as, "0", "8", $ph, "none", "att_teen_persian_boy", $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "ship_general", "ship_navy", "$nextId", "", $fl)); $nextId++
    }
    # Adult levels 0, 3, 6 (normal general + faction leader)
    foreach ($lvl in @("0", "3", "6")) {
        $ccaRows += ,(@($as, $lvl, "16", $ph, "none", $u,            $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "false")); $nextId++
        $ccaRows += ,(@($as, $lvl, "16", $ph, "none", "gupta_gen_fl",$ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "true"));  $nextId++
    }
}

# Extended pool (gupta_general_07..12 -> reuse Indian uniforms 01..06 so Family Tree & candidate pool never run dry)
for ($m = 7; $m -le 12; $m++) {
    $mStr = $m.ToString("00")
    $uIdx = (($m - 1) % 6) + 1
    $uStr = $uIdx.ToString("00")
    $as = "gupta_general_$mStr"
    $u  = "gupta_gen_$uStr"
    foreach ($fl in @("false", "true")) {
        $ccaRows += ,(@($as, "0", "0", $ph, "none", "att_baby_east",        $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "ship_general", "ship_navy", "$nextId", "", $fl)); $nextId++
        $ccaRows += ,(@($as, "0", "8", $ph, "none", "att_teen_persian_boy", $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "ship_general", "ship_navy", "$nextId", "", $fl)); $nextId++
    }
    foreach ($lvl in @("0", "3", "6")) {
        $ccaRows += ,(@($as, $lvl, "16", $ph, "none", $u,            $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "false")); $nextId++
        $ccaRows += ,(@($as, $lvl, "16", $ph, "none", "gupta_gen_fl",$ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "true"));  $nextId++
    }
}

# Frontend leader art_set
foreach ($lvl in @("0", "3", "6")) {
    $ccaRows += ,(@("gupta_general_frontend", $lvl, "16", $ph, "none", "gupta_gen_fl", $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "true"));  $nextId++
    $ccaRows += ,(@("gupta_general_frontend", $lvl, "16", $ph, "none", "gupta_gen_fl", $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "sword_general", "ship_general", "ship_navy", "$nextId", "", "false")); $nextId++
}

# Royal women (use VALID vanilla att_general_axum_wife_01..06 — full 6-wife pool matching vanilla Axum!)
for ($w = 1; $w -le 6; $w++) {
    $as = "gupta_wife_0$w"
    $ccaRows += ,(@($as, "0", "0",  $ph, "none", "att_baby_west",            $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "", "", "$nextId", "", "false")); $nextId++
    $ccaRows += ,(@($as, "0", "8",  $ph, "none", "att_teen_persian_girl",    $ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "", "", "$nextId", "", "false")); $nextId++
    $ccaRows += ,(@($as, "0", "16", $ph, "none", "att_general_axum_wife_0$w",$ph, $ph, "campaign_ship_east_army", "campaign_ship_east_fleet", "", "", "", "$nextId", "", "false")); $nextId++
}

# Agents (Purohita, Guptachara, Yoddha)
foreach ($lvl in @("0", "3", "6")) {
    $ccaRows += ,(@("gupta_agent_dignitary", $lvl, "16", $ph, "none", "gupta_agent_dignitary_01", $ph, $ph, "campaign_ship_east_agent", "", "dignitary_male",        "", "", "$nextId", "", "false")); $nextId++
    $ccaRows += ,(@("gupta_agent_spy",       $lvl, "16", $ph, "none", "gupta_agent_spy_01",       $ph, $ph, "campaign_ship_east_agent", "", "spy_male",              "", "", "$nextId", "", "false")); $nextId++
    $ccaRows += ,(@("gupta_agent_champion",  $lvl, "16", $ph, "none", "gupta_agent_champion_01",  $ph, $ph, "campaign_ship_east_agent", "", "champion_eastern_male", "", "", "$nextId", "", "false")); $nextId++
}
Write-ModTsv $ccaTbl "gupta_campaign_character_arts" $ccaRows

# 2D. Update frontend_faction_leaders_tables to use gupta_frontend_faction_leader_0 + himyar sword/shield pose!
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

# ==============================================================================
# 3. RENDER 3D QA PREVIEW SHEET OF OUR INDIAN LEADER, GENERALS, POLITICIANS & PUROHITA
# ==============================================================================
$previewDir = Join-Path $modRoot "work\previews\chars"
New-Item -ItemType Directory -Path $previewDir -Force | Out-Null

$renderList = @(
    @{ Key="01_Amrakardava_Frontend"; Vmd="$vmdDir\gupta_frontend_faction_leader_0.variantmeshdefinition"; Yaw=16 },
    @{ Key="02_General_02";           Vmd="$vmdDir\gupta_gen_02.variantmeshdefinition"; Yaw=-14 },
    @{ Key="03_General_03_Clean";     Vmd="$vmdDir\gupta_gen_03.variantmeshdefinition"; Yaw=12 },
    @{ Key="04_Politician_01";        Vmd="$vmdDir\gupta_gen_01_pol.variantmeshdefinition"; Yaw=10 },
    @{ Key="05_Politician_03_Clean";  Vmd="$vmdDir\gupta_gen_03_pol.variantmeshdefinition"; Yaw=-10 },
    @{ Key="06_Purohita_Agent";       Vmd="$vmdDir\gupta_agent_dignitary_01.variantmeshdefinition"; Yaw=12 }
)

$renderSrc = Get-Content (Join-Path $PSScriptRoot "render_vmd.ps1") -Raw
$startIdx  = $renderSrc.IndexOf('$csharp = @''') + 12
$endIdx    = $renderSrc.IndexOf("'@", $startIdx)
$baseCsharp = $renderSrc.Substring($startIdx, $endIdx - $startIdx)
if (-not ("AttilaVmdRenderer" -as [type])) {
    Add-Type -TypeDefinition $baseCsharp -ReferencedAssemblies System.Drawing, System.Xml
}

foreach ($item in $renderList) {
    $outPng = Join-Path $previewDir "$($item.Key).png"
    [AttilaVmdRenderer]::RenderTurnaround($item.Vmd, $outPng, $modRoot, $attData, "B8520E", "7D1616", "F2E8D5", 42) | Out-Null
}

# Stitch Front + 3/4 panels into a 3x2 QA sheet
$stitchCs = @'
using System;
using System.Drawing;
using System.Drawing.Imaging;
public static class CharSheetStitcher {
    public static void Stitch(string[] paths, string[] labels, string outPath) {
        int cw = 360, ch = 500;
        int cols = 3, rows = 2;
        using (var bmp = new Bitmap(cw * cols, ch * rows, PixelFormat.Format32bppArgb)) {
            using (var g = Graphics.FromImage(bmp)) {
                g.Clear(Color.FromArgb(255, 22, 22, 26));
                using (var f = new Font("Segoe UI", 11.5f, FontStyle.Bold))
                using (var wb = new SolidBrush(Color.White)) {
                    for (int i = 0; i < paths.Length; i++) {
                        int c = i % cols, r = i / cols;
                        using (var img = new Bitmap(paths[i])) {
                            // Crop Front panel (0..360, 40..580) from turnaround sheet
                            g.DrawImage(img, new Rectangle(c * cw, r * ch + 26, cw, ch - 26), new Rectangle(0, 35, 360, 490), GraphicsUnit.Pixel);
                        }
                        g.DrawString(labels[i], f, wb, c * cw + 8, r * ch + 4);
                    }
                }
            }
            bmp.Save(outPath, ImageFormat.Png);
        }
    }
}
'@
if (-not ("CharSheetStitcher" -as [type])) { Add-Type -TypeDefinition $stitchCs -ReferencedAssemblies System.Drawing }
$pArr = $renderList | ForEach-Object { Join-Path $previewDir "$($_.Key).png" }
$lArr = $renderList | ForEach-Object { $_.Key }
[CharSheetStitcher]::Stitch($pArr, $lArr, (Join-Path $modRoot "work\previews\gupta_chars_qa.png"))
Write-Host "[QA ] Saved work\previews\gupta_chars_qa.png!" -ForegroundColor Yellow
