#!/usr/bin/env python3
"""
Adds Gupta Light Cavalry ("Sindhu Light Cavalry" / gupta_sindhu_light_cavalry) cleanly across all
required Attila DB, LOC, VMD, and posed unit-card files (idempotent: safe to re-run without duplicates!):
  - db/land_units_tables/gupta_land_units.tsv
  - db/main_units_tables/gupta_main_units.tsv
  - db/land_units_to_unit_abilites_junctions_tables/gupta_land_units_to_unit_abilites_junctions.tsv
  - db/variants_tables/gupta_variants.tsv
  - db/unit_variants_tables/gupta_unit_variants.tsv
  - db/units_to_groupings_military_permissions_tables/gupta_units_to_groupings_military_permissions.tsv
  - db/units_custom_battle_permissions_tables/gupta_units_custom_battle_permissions.tsv
  - db/building_units_allowed_tables/gupta_building_units_allowed.tsv
  - db/unit_description_short_texts_tables/gupta_unit_description_short_texts.tsv
  - db/unit_description_historical_texts_tables/gupta_unit_description_historical_texts.tsv
  - text/db/!gupta_land_units.loc.tsv
  - variantmeshes/variantmeshdefinitions/gupta_sindhu_light_cavalry.variantmeshdefinition
  - ui/units/icons/gupta_sindhu_light_cavalry.png (posed mounted horseman card!)
"""
import os, subprocess

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
REF_DB = os.path.join(ROOT, "vanilla_ref", "db")
OUT_DB = os.path.join(ROOT, "db")

UNIT_KEY = "gupta_sindhu_light_cavalry"
TEMPLATE_KEY = "att_est_lakhmid_scouts"


def read_tsv(path):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    hdr = lines[0].split("\t")
    meta = lines[1]
    rows = []
    for ln in lines[2:]:
        if not ln.strip():
            continue
        cols = ln.split("\t")
        while len(cols) < len(hdr):
            cols.append("")
        rows.append(cols)
    return hdr, meta, rows


def write_tsv(path, hdr, meta, rows):
    out = ["\t".join(hdr), meta]
    for r in rows:
        out.append("\t".join(r))
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"[UPD ] {os.path.relpath(path, ROOT)} ({len(rows)} rows)")


def upsert_row(path, key_col_idx, new_row):
    hdr, meta, rows = read_tsv(path)
    key_val = new_row[key_col_idx]
    rows = [r for r in rows if r[key_col_idx] != key_val]
    rows.append(new_row)
    write_tsv(path, hdr, meta, rows)


def main():
    # 1. land_units_tables (clone att_est_lakhmid_scouts for 100% valid horse/anim/stats schema!)
    v_lhdr, _, v_lrows = read_tsv(os.path.join(REF_DB, "land_units_tables", "land_units.tsv"))
    tmpl_l = dict(zip(v_lhdr, [r for r in v_lrows if r[v_lhdr.index("key")] == TEMPLATE_KEY][0]))
    tmpl_l["key"] = UNIT_KEY
    tmpl_l["historical_description_text"] = f"{UNIT_KEY}_long"
    tmpl_l["short_description_text"] = f"{UNIT_KEY}_short"
    tmpl_l["primary_melee_weapon"] = "att_sword_himyar"
    tmpl_l["shield"] = "att_round_small"
    # Tuned nimble Gupta light cavalry stats (fast, agile flankers & pursuers with precursor javelins)
    tmpl_l["charge_bonus"] = "40"
    tmpl_l["melee_attack"] = "26"
    tmpl_l["melee_defence"] = "34"
    tmpl_l["morale"] = "46"
    tmpl_l["armour"] = "att_leather"
    tmpl_l["ammo"] = "2"

    g_lu_path = os.path.join(OUT_DB, "land_units_tables", "gupta_land_units.tsv")
    g_lhdr, _, _ = read_tsv(g_lu_path)
    upsert_row(g_lu_path, g_lhdr.index("key"), [tmpl_l[h] for h in g_lhdr])

    # 2. main_units_tables (clone att_est_lakhmid_scouts, unique_index=90013, tier=1, light cavalry)
    v_mhdr, _, v_mrows = read_tsv(os.path.join(REF_DB, "main_units_tables", "main_units.tsv"))
    tmpl_m = dict(zip(v_mhdr, [r for r in v_mrows if r[v_mhdr.index("unit")] == TEMPLATE_KEY][0]))
    tmpl_m["unit"] = UNIT_KEY
    tmpl_m["land_unit"] = UNIT_KEY
    tmpl_m["unique_index"] = "90013"
    tmpl_m["caste"] = "light"
    tmpl_m["weight"] = "light"
    tmpl_m["tier"] = "1"
    tmpl_m["create_time"] = "1"
    tmpl_m["num_men"] = "80"
    tmpl_m["recruitment_cost"] = "420"
    tmpl_m["upkeep_cost"] = "190"
    tmpl_m["multiplayer_cost"] = "420"
    tmpl_m["religion_requirement"] = ""

    g_mu_path = os.path.join(OUT_DB, "main_units_tables", "gupta_main_units.tsv")
    g_mhdr, _, _ = read_tsv(g_mu_path)
    upsert_row(g_mu_path, g_mhdr.index("unit"), [tmpl_m[h] for h in g_mhdr])

    # 3. land_units_to_unit_abilites_junctions_tables (rapid_advance + wedge)
    ab_path = os.path.join(
        OUT_DB, "land_units_to_unit_abilites_junctions_tables", "gupta_land_units_to_unit_abilites_junctions.tsv"
    )
    ab_hdr, ab_meta, ab_rows = read_tsv(ab_path)
    ab_rows = [r for r in ab_rows if r[1] != UNIT_KEY]
    ab_rows.append(["rapid_advance", UNIT_KEY])
    ab_rows.append(["wedge_formation", UNIT_KEY])
    # Verify wedge_formation exists in vanilla abilities; fallback to rapid_advance only if not
    van_ab_path = os.path.join(
        REF_DB, "land_units_to_unit_abilites_junctions_tables", "land_units_to_unit_abilites_junctions.tsv"
    )
    if os.path.exists(van_ab_path):
        van_abs = {ln.split("\t")[0] for ln in open(van_ab_path, encoding="utf-8").read().splitlines()[2:]}
        ab_rows = [r for r in ab_rows if r[1] != UNIT_KEY or r[0] in van_abs]
    write_tsv(ab_path, ab_hdr, ab_meta, ab_rows)

    # 4. variants_tables & unit_variants_tables
    upsert_row(os.path.join(OUT_DB, "variants_tables", "gupta_variants.tsv"), 0, [UNIT_KEY])
    uv_path = os.path.join(OUT_DB, "unit_variants_tables", "gupta_unit_variants.tsv")
    uv_hdr, _, _ = read_tsv(uv_path)
    # Copy exact column order from gupta_ashvarohi
    _, _, uv_rows = read_tsv(uv_path)
    ash_uv = dict(zip(uv_hdr, [r for r in uv_rows if r[uv_hdr.index("unit")] == "gupta_ashvarohi"][0]))
    ash_uv["name"] = UNIT_KEY
    ash_uv["unit"] = UNIT_KEY
    ash_uv["variant"] = UNIT_KEY
    ash_uv["unit_card"] = UNIT_KEY
    upsert_row(uv_path, uv_hdr.index("unit"), [ash_uv[h] for h in uv_hdr])

    # 5. units_to_groupings_military_permissions_tables (att_gupta)
    ug_path = os.path.join(
        OUT_DB,
        "units_to_groupings_military_permissions_tables",
        "gupta_units_to_groupings_military_permissions.tsv",
    )
    ug_hdr, ug_meta, ug_rows = read_tsv(ug_path)
    ug_rows = [r for r in ug_rows if not (r[0] == UNIT_KEY and r[1] == "att_gupta")]
    ug_rows.append([UNIT_KEY, "att_gupta"])
    write_tsv(ug_path, ug_hdr, ug_meta, ug_rows)

    # 6. units_custom_battle_permissions_tables (att_fact_makran)
    cb_path = os.path.join(
        OUT_DB, "units_custom_battle_permissions_tables", "gupta_units_custom_battle_permissions.tsv"
    )
    cb_hdr, cb_meta, cb_rows = read_tsv(cb_path)
    cb_rows = [r for r in cb_rows if r[cb_hdr.index("unit")] != UNIT_KEY]
    # Columns: faction, general_unit, unit, siege_unit, land_unit (match gupta_khandadhara)
    kh_cb = dict(zip(cb_hdr, [r for r in cb_rows if r[cb_hdr.index("unit")] == "gupta_khandadhara"][0]))
    kh_cb["unit"] = UNIT_KEY
    cb_rows.append([kh_cb[h] for h in cb_hdr])
    write_tsv(cb_path, cb_hdr, cb_meta, cb_rows)

    # 7. building_units_allowed_tables: verify exact vanilla Eastern building keys!
    bl_path = os.path.join(REF_DB, "building_levels_tables", "building_levels.tsv")
    valid_blds = set()
    if os.path.exists(bl_path):
        bl_hdr, _, bl_rows = read_tsv(bl_path)
        valid_blds = {r[bl_hdr.index("level_name")] for r in bl_rows}

    candidate_blds = [
        "att_bld_eastern_sassanid_city_major_1",
        "att_bld_eastern_sassanid_city_major_2",
        "att_bld_eastern_sassanid_city_major_3",
        "att_bld_eastern_sassanid_city_major_4",
        "att_bld_eastern_sassanid_military_cavalry_1",
        "att_bld_eastern_sassanid_military_cavalry_2",
        "att_bld_eastern_sassanid_military_cavalry_3",
        "att_bld_eastern_sassanid_military_cavalry_4",
        "att_bld_eastern_sassanid_military_minor_2",
        "att_bld_eastern_sassanid_military_minor_3",
        "att_bld_eastern_sassanid_military_minor_4",
    ]
    used_blds = [b for b in candidate_blds if (not valid_blds or b in valid_blds)]
    print(f"[INFO] Assigning {UNIT_KEY} to {len(used_blds)} verified buildings: {used_blds}")

    bua_path = os.path.join(OUT_DB, "building_units_allowed_tables", "gupta_building_units_allowed.tsv")
    bua_hdr, bua_meta, bua_rows = read_tsv(bua_path)
    bua_rows = [r for r in bua_rows if r[1] != UNIT_KEY]
    next_k = 900060
    for b in used_blds:
        bua_rows.append([b, UNIT_KEY, "0", "", str(next_k), "", "false"])
        next_k += 1
    write_tsv(bua_path, bua_hdr, bua_meta, bua_rows)

    # 8. Unit descriptions (DB tables + !gupta_land_units.loc.tsv)
    upsert_row(
        os.path.join(OUT_DB, "unit_description_short_texts_tables", "gupta_unit_description_short_texts.tsv"),
        0,
        [f"{UNIT_KEY}_short"],
    )
    upsert_row(
        os.path.join(
            OUT_DB, "unit_description_historical_texts_tables", "gupta_unit_description_historical_texts.tsv"
        ),
        0,
        [f"{UNIT_KEY}_long"],
    )

    loc_path = os.path.join(ROOT, "text", "db", "!gupta_land_units.loc.tsv")
    loc_hdr, loc_meta, loc_rows = read_tsv(loc_path)
    loc_keys_new = {
        f"land_units_onscreen_name_{UNIT_KEY}": "Sindhu Light Cavalry",
        f"unit_description_short_texts_text_{UNIT_KEY}_short": "Swift frontier light cavalry from the Indus borderlands, excelling at scouting, skirmishing, and rapid pursuit.",
        f"unit_description_historical_texts_text_{UNIT_KEY}_long": "Mounted on fleet steeds from the celebrated pastures of Sindh and the western marches, Sindhu Light Cavalry ride in light cotton kurtas and white pagri turbans. After loosing a volley of light javelins, they draw straight khanda swords to scatter enemy archers and pursue broken foes.",
    }
    loc_rows = [r for r in loc_rows if r[0] not in loc_keys_new]
    for k, v in loc_keys_new.items():
        loc_rows.append([k, v, "true"])
    write_tsv(loc_path, loc_hdr, loc_meta, loc_rows)

    # 9. 3D VMD: Authentic Indian Light Cavalry (warm brown skin, Indian moustache/clean-shaven,
    #    white/saffron pagri turbans, light desert kurta + crimson uttariya sash, round buckler, khanda sword!)
    vmd_xml = """<VARIANT_MESH>
\t<SLOT name="base" >
\t\t<VARIANT_MESH>
\t\t\t<SLOT name="skin" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/skin/att_est_light_cut_02a.VariantMeshDefinition" />
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/skin/att_est_light_cut_02b.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="hair" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.08" green="0.07" blue="0.06" random_range="0.03" />
\t\t\t\t</VARIANT_MESH>
\t\t\t\t<VARIANT_MESH />
\t\t\t</SLOT>
\t\t\t<SLOT name="props" />
\t\t\t<SLOT name="accessories" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/accessories/att_eastern_sash_belt.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="helmets" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.96" green="0.95" blue="0.91" random_range="0.04" />
\t\t\t\t\t<TINT red="0.90" green="0.54" blue="0.18" random_range="0.04" />
\t\t\t\t</VARIANT_MESH>
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_02.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_02.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.96" green="0.95" blue="0.91" random_range="0.04" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="clothing" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/clothing/att_eastern_basic_desert.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="cloaks" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/cloak/att_eastern_long_sash.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="vambraces" />
\t\t\t<SLOT name="greaves" />
\t\t\t<SLOT name="shield" attach_point="weapon_03" >
\t\t\t\t<VARIANT_MESH>
\t\t\t\t\t<SLOT name="shields" >
\t\t\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/shield/att_es_tanukhid_small_round.VariantMeshDefinition" />
\t\t\t\t\t</SLOT>
\t\t\t\t\t<SLOT name="boss" attach_point="weapon_03" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="weapon_1" attach_point="weapon_01" />
\t\t\t<SLOT name="weapon_2" attach_point="weapon_02" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/weapons/att_sword_khanda.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="weapon_3" attach_point="weapon_04" />
\t\t\t<SLOT name="weapon_4" attach_point="weapon_05" />
\t\t</VARIANT_MESH>
\t</SLOT>
</VARIANT_MESH>
"""
    vmd_path = os.path.join(ROOT, "variantmeshes", "variantmeshdefinitions", f"{UNIT_KEY}.variantmeshdefinition")
    open(vmd_path, "w", encoding="utf-8", newline="\n").write(vmd_xml)
    print(f"[VMD ] {os.path.relpath(vmd_path, ROOT)}")

    # 10. Posed Mounted Unit Card (warm saffron-crimson Gupta graded from vanilla posed scout horseman!)
    ps_card = rf"""
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Bitmap]::FromFile('{ROOT}\work\previews\light_cav_refs\att_est_persian_scouts.png')
$dst = New-Object System.Drawing.Bitmap($src.Width, $src.Height, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
for ($y = 0; $y -lt $src.Height; $y++) {{
    for ($x = 0; $x -lt $src.Width; $x++) {{
        $p = $src.GetPixel($x, $y)
        if ($p.A -eq 0) {{ $dst.SetPixel($x, $y, $p); continue }}
        $r = [double]$p.R; $g = [double]$p.G; $b = [double]$p.B
        # Warm-grade dark rider tunic (y in 26..64) into rich Gupta burnt saffron-crimson,
        # brighten headband/pagri (y in 18..29) to ivory-white, and slightly warm the Sindhu steed!
        if ($y -ge 20 -and $y -le 30 -and $x -ge 14 -and $x -le 32 -and $r -lt 85 -and $g -lt 85 -and $b -lt 85) {{
            # Ivory-white pagri wrap!
            $lum = ($r + $g + $b) / 3.0
            $r = [Math]::Min(245, $lum * 2.1 + 145)
            $g = [Math]::Min(238, $lum * 2.0 + 138)
            $b = [Math]::Min(220, $lum * 1.85 + 122)
        }} elseif ($y -ge 31 -and $y -le 64 -and $x -le 35 -and $r -lt 70 -and $g -lt 70 -and $b -lt 70) {{
            # Rich saffron-crimson kurta tunic (strictly clipped to rider x <= 35 so horse bridle/eye stay untouched!)
            $lum = ($r + $g + $b) / 3.0
            $r = [Math]::Min(220, $lum * 2.5 + 95)
            $g = [Math]::Min(140, $lum * 1.45 + 32)
            $b = [Math]::Min(65,  $lum * 0.70 + 12)
        }} else {{
            # Subtle golden-warm harmony matching our other Gupta unit cards
            $r = [Math]::Min(255, $r * 1.05 + 4)
            $g = [Math]::Min(255, $g * 1.01 + 1)
            $b = [Math]::Max(0,   $b * 0.94)
        }}
        $dst.SetPixel($x, $y, [System.Drawing.Color]::FromArgb($p.A, [int]$r, [int]$g, [int]$b))
    }}
}}
$dst.Save('{ROOT}\ui\units\icons\{UNIT_KEY}.png', [System.Drawing.Imaging.ImageFormat]::Png)
$dst.Dispose(); $src.Dispose()
Write-Host "[CARD] Saved ui\units\icons\{UNIT_KEY}.png"
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_card], check=True)
    print(f"[DONE] Added {UNIT_KEY} (Sindhu Light Cavalry) cleanly across all DB/LOC/VMD/UI assets!")


if __name__ == "__main__":
    main()
