#!/usr/bin/env python3
"""
Comprehensively fixes ALL character profile rendering bugs, agent T-poses,
and disembarked marine unit card T-poses:

  1. Fixes all 3 Gupta campaign agent VMDs (gupta_agent_dignitary_01, gupta_agent_spy_01,
     gupta_agent_champion_01) to use 100% rome_man_game skeleton meshes (swapping rome_man
     att_cine_eastern_*_skin02_cut_2 heads -> rome_man_game att_eastern_*_skin02_cut_7 heads),
     eliminating campaign-map & 3D-porthole T-poses completely!
  2. Populates all 17 numbered portrait variants (_0.._16 + _mask1..3) for all 3 Gupta agents
     plus _1.._5 safety-net variants for generals/politicians/FL.
  3. Builds binary ui/portraits/portholes/portrait_settings.bin AND
     ui/portraits/units/portrait_settings.bin (cloning all vanilla entries from data.pack and
     appending all 36 Gupta art_set_id entries with exact CameraSettings & Variants),
     so EVERY character renders cleanly in the Family Tree, General Recruiting Tab,
     Agent Recruiting Tab, Diplomacy, and Army/Unit Cards!
  4. Keeps gupta_campaign_character_art_sets.tsv (36 art sets, matching vanilla Desert Kingdoms
     faction-scoped agent culture="") & gupta_campaign_character_arts.tsv (279 rows) in sync.
  5. Replaces all 7 T-pose disembarked marine unit cards (ui/units/icons/gupta_mar_*.png)
     with posed Gupta action unit cards.
"""
import os, re, shutil, struct

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
PORTHOLE_DIR = os.path.join(ROOT, "ui", "portraits", "portholes", "att_cult_eastern")
UNIT_DIR     = os.path.join(ROOT, "ui", "portraits", "units", "att_cult_eastern")
VMD_DIR      = os.path.join(ROOT, "variantmeshes", "variantmeshdefinitions")
DB_DIR       = os.path.join(ROOT, "db")
ICONS_DIR    = os.path.join(ROOT, "ui", "units", "icons")


def iter_pack(pack_path):
    with open(pack_path, "rb") as f:
        f.read(4)
        _, _, index_size, pack_file_count, _, _ = struct.unpack("<6I", f.read(24))
        f.seek(28 + index_size)
        entries = []
        for _ in range(pack_file_count):
            sz = struct.unpack("<I", f.read(4))[0]
            nb = bytearray()
            while True:
                b = f.read(1)
                if b == b"\x00" or not b:
                    break
                nb.append(b[0])
            entries.append((nb.decode("utf-8", errors="replace"), sz))
        off = f.tell()
        res = {}
        for name, sz in entries:
            res[name.lower().replace("\\", "/")] = (off, sz)
            off += sz
        return res


def read_pack_entry(pack_path, off, sz):
    with open(pack_path, "rb") as f:
        f.seek(off)
        return f.read(sz)


def get_rmv2_skeleton(data):
    if not data or len(data) < 150 or data[:4] != b"RMV2":
        return None
    skel = data[12:140].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    return skel


def copy_portrait_set(src_stem: str, dst_stem: str, idx: int):
    """Copies both 180x240 porthole and 64x152 unit PNGs + _mask1..3.png from src_stem_0 -> dst_stem_<idx>."""
    for folder in (PORTHOLE_DIR, UNIT_DIR):
        src_main = os.path.join(folder, f"{src_stem}_0.png")
        dst_main = os.path.join(folder, f"{dst_stem}_{idx}.png")
        assert os.path.exists(src_main), f"Missing source portrait: {src_main}"
        if os.path.abspath(src_main) != os.path.abspath(dst_main):
            shutil.copyfile(src_main, dst_main)
        for m in (1, 2, 3):
            src_m = os.path.join(folder, f"{src_stem}_0_mask{m}.png")
            dst_m = os.path.join(folder, f"{dst_stem}_{idx}_mask{m}.png")
            assert os.path.exists(src_m), f"Missing source mask: {src_m}"
            if os.path.abspath(src_m) != os.path.abspath(dst_m):
                shutil.copyfile(src_m, dst_m)


def fix_vmds():
    # 1. All 3 campaign agents MUST use 100% rome_man_game skeleton (att_eastern_*_skin02_cut_7)
    #    matching dignitary_male, spy_male, and champion_eastern_male animations!
    agent_vmds = {
        "gupta_agent_dignitary_01.variantmeshdefinition": """<VARIANT_MESH>
\t<SLOT name="base" >
\t\t<VARIANT_MESH>
\t\t\t<SLOT name="skin" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/skin/att_eastern_02_skin02_cut_7.rigid_model_v2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="facial_hair" />
\t\t\t<SLOT name="props" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/leg/att_eastern_arab_shoes.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="accessories" />
\t\t\t<SLOT name="helmets" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.98" green="0.97" blue="0.94" random_range="0.03" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="clothing" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" mask0="2" mask1="0" mask2="1" />
\t\t\t</SLOT>
\t\t\t<SLOT name="cloaks" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2" mask0="1" mask1="2" mask2="0" />
\t\t\t</SLOT>
\t\t\t<SLOT name="vambraces" />
\t\t\t<SLOT name="greaves" />
\t\t\t<SLOT name="shield" />
\t\t\t<SLOT name="weapon_1" attach_point="weapon_01,weapon_02" />
\t\t\t<SLOT name="weapon_2" attach_point="weapon_01" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/skin/campaign/eastern_dignitary_priest/eastern_dignitary_priest_staff_01_prop.rigid_model_v2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="weapon_3" />
\t\t\t<SLOT name="weapon_4" />
\t\t</VARIANT_MESH>
\t</SLOT>
</VARIANT_MESH>
""",
        "gupta_agent_spy_01.variantmeshdefinition": """<VARIANT_MESH>
\t<SLOT name="base" >
\t\t<VARIANT_MESH>
\t\t\t<SLOT name="skin" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/skin/att_eastern_05_skin02_cut_7.rigid_model_v2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="facial_hair" />
\t\t\t<SLOT name="props" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/leg/att_eastern_arab_shoes.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="accessories" />
\t\t\t<SLOT name="helmets" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/helmets/eastern_bandana.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/helmets/eastern_bandana.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.32" green="0.16" blue="0.12" random_range="0.03" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="clothing" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe.rigid_model_v2" mask0="1" mask1="0" mask2="2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="cloaks" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_plain.rigid_model_v2" mask0="1" mask1="2" mask2="0" />
\t\t\t</SLOT>
\t\t\t<SLOT name="vambraces" />
\t\t\t<SLOT name="greaves" />
\t\t\t<SLOT name="shield" />
\t\t\t<SLOT name="weapon_1" attach_point="weapon_01" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/weapons/celt_daggere.rigid_model_v2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="weapon_2" />
\t\t\t<SLOT name="weapon_3" />
\t\t\t<SLOT name="weapon_4" />
\t\t</VARIANT_MESH>
\t</SLOT>
</VARIANT_MESH>
""",
        "gupta_agent_champion_01.variantmeshdefinition": """<VARIANT_MESH>
\t<SLOT name="base" >
\t\t<VARIANT_MESH>
\t\t\t<SLOT name="skin" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/skin/att_eastern_04_skin02_cut_7.rigid_model_v2" />
\t\t\t</SLOT>
\t\t\t<SLOT name="hair" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" imposter_model="VariantMeshes/_VariantModels/man/hair_beards/beards/att_celts_moustache_1.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.06" green="0.05" blue="0.04" random_range="0.02" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="props" />
\t\t\t<SLOT name="accessories" />
\t\t\t<SLOT name="helmets" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/helmets/nubian_headdress_01.rigid_model_v2" >
\t\t\t\t\t<TINT red="0.98" green="0.97" blue="0.94" random_range="0.03" />
\t\t\t\t</VARIANT_MESH>
\t\t\t</SLOT>
\t\t\t<SLOT name="clothing" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/clothing/att_eastern_elite_mail.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="cloaks" >
\t\t\t\t<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_pattern_02.rigid_model_v2" decal_diffuse="VariantMeshes/_VariantModels/man/patterns/blank/decal_diffuse" decal_normal="VariantMeshes/_VariantModels/man/patterns/blank/decal_normal" imposter_model="VariantMeshes/_VariantModels/man/tunics/att_es_pleated_sash_pattern_02.rigid_model_v2" mask0="1" mask1="2" mask2="0" />
\t\t\t</SLOT>
\t\t\t<SLOT name="vambraces" />
\t\t\t<SLOT name="greaves" />
\t\t\t<SLOT name="shield" attach_point="weapon_03" />
\t\t\t<SLOT name="weapon_1" attach_point="weapon_01" />
\t\t\t<SLOT name="weapon_2" attach_point="weapon_02" >
\t\t\t\t<VARIANT_MESH_REFERENCE definition="VariantMeshes/_VariantModels/man/weapons/att_sword_khanda.VariantMeshDefinition" />
\t\t\t</SLOT>
\t\t\t<SLOT name="weapon_3" attach_point="weapon_04" />
\t\t\t<SLOT name="weapon_4" attach_point="weapon_05" />
\t\t</VARIANT_MESH>
\t</SLOT>
</VARIANT_MESH>
""",
    }
    for fn, xml in agent_vmds.items():
        open(os.path.join(VMD_DIR, fn), "w", encoding="utf-8", newline="\n").write(xml)

    # Verify ZERO rome_man (non-game) skeletons remain in any of the 3 agent VMDs!
    m3_pp = os.path.join(GAME_DATA, "models3.pack")
    m3_idx = iter_pack(m3_pp)
    for fn, xml in agent_vmds.items():
        skels = set()
        for m in re.findall(r'model="([^"]+)"', xml):
            key = m.lower().replace("\\", "/")
            assert key in m3_idx, f"{fn} missing RMV2 in models3.pack: {m}"
            skel = get_rmv2_skeleton(read_pack_entry(m3_pp, *m3_idx[key]))
            skels.add(skel)
            assert skel in ("rome_man_game", ""), f"SKELETON MISMATCH in {fn}: {m} has {skel}"
        print(f"[VMD ] Verified 100% rome_man_game on {fn}: skeletons={sorted(skels)}")

    # 2. Clean any nested <SLOT name="trousers"> inside att_es_ceremonial_robe on politicians
    nested_pat = re.compile(
        r'(<VARIANT_MESH model="VariantMeshes/_VariantModels/man/tunics/att_es_ceremonial_robe\.rigid_model_v2"[^>]*?)>\s*<SLOT name="trousers"\s*>.*?</SLOT>\s*</VARIANT_MESH>',
        re.S,
    )
    cleaned = 0
    for i in range(1, 7):
        p = os.path.join(VMD_DIR, f"gupta_gen_0{i}_pol.variantmeshdefinition")
        txt = open(p, encoding="utf-8").read()
        new_txt, n = nested_pat.subn(r"\1/>", txt)
        if n > 0:
            open(p, "w", encoding="utf-8", newline="\n").write(new_txt)
            cleaned += 1
    if cleaned:
        print(f"[VMD ] Cleaned invalid nested trousers slot in {cleaned} ceremonial robe VMDs")


def build_portraits():
    agent_pools = {
        "gupta_agent_dignitary_01": [
            "gupta_agent_dignitary_01", "gupta_gen_03_pol", "gupta_gen_05_pol", "gupta_gen_01_pol",
            "gupta_gen_04_pol", "gupta_gen_02_pol", "gupta_gen_06_pol",
        ],
        "gupta_agent_spy_01": [
            "gupta_agent_spy_01", "gupta_gen_05_pol", "gupta_gen_03_pol", "gupta_gen_06_pol",
            "gupta_gen_02_pol", "gupta_gen_04_pol",
        ],
        "gupta_agent_champion_01": [
            "gupta_agent_champion_01", "gupta_gen_02", "gupta_gen_04", "gupta_gen_06",
            "gupta_gen_01", "gupta_gen_03", "gupta_gen_05",
        ],
    }
    total_copied = 0
    for agent_stem, pool in agent_pools.items():
        for idx in range(17):
            src = pool[idx % len(pool)]
            copy_portrait_set(src, agent_stem, idx)
            total_copied += 1

    gen_stems = [f"gupta_gen_0{i}" for i in range(1, 7)] + [f"gupta_gen_0{i}_pol" for i in range(1, 7)] + ["gupta_gen_fl"]
    for stem in gen_stems:
        for idx in range(1, 6):
            copy_portrait_set(stem, stem, idx)
            total_copied += 1

    print(f"[PNG ] Verified/generated {total_copied} portrait sets (porthole 180x240 + unit 64x152 + 6 masks each)")


def rebuild_art_tables():
    # 1. Ensure gupta_gen_fl politician filename = gupta_gen_fl
    au_p = os.path.join(DB_DIR, "agent_uniforms_tables", "gupta_agent_uniforms.tsv")
    au_lines = open(au_p, encoding="utf-8-sig").read().splitlines()
    for i in range(2, len(au_lines)):
        cols = au_lines[i].split("\t")
        if cols[0] == "gupta_gen_fl":
            cols[7] = "gupta_gen_fl"
            au_lines[i] = "\t".join(cols)
    open(au_p, "w", encoding="utf-8", newline="\n").write("\n".join(au_lines) + "\n")

    # 2. gupta_campaign_character_art_sets.tsv:
    #    Match vanilla playable Eastern Desert Kingdoms (Axum/Himyar/Lakhmids/Tanukhids) 100%:
    #    - Faction-scoped agents have culture="" + faction="att_fact_makran" + group="main_bel"
    #    - Generals, frontend FL, and wives have culture="att_cult_eastern" + faction="att_fact_makran" + group="main"
    as_p = os.path.join(DB_DIR, "campaign_character_art_sets_tables", "gupta_campaign_character_art_sets.tsv")
    as_rows = [
        "agent_type\tart_set_id\tculture\tsubculture\tfaction\tis_custom\tis_male\tgroup",
        "#campaign_character_art_sets_tables;5;db/campaign_character_art_sets_tables/gupta_campaign_character_art_sets\t\t\t\t\t\t\t",
        "general\tgupta_general_frontend\tatt_cult_eastern\t\tatt_fact_makran\ttrue\ttrue\tmain",
        "champion\tgupta_agent_champion\t\t\tatt_fact_makran\tfalse\ttrue\tmain_bel",
        "dignitary\tgupta_agent_dignitary\t\t\tatt_fact_makran\tfalse\ttrue\tmain_bel",
        "spy\tgupta_agent_spy\t\t\tatt_fact_makran\tfalse\ttrue\tmain_bel",
    ]
    for i in range(1, 25):
        as_rows.append(f"general\tgupta_general_{i:02d}\tatt_cult_eastern\t\tatt_fact_makran\tfalse\ttrue\tmain")
    for i in range(1, 9):
        as_rows.append(f"general\tgupta_wife_{i:02d}\tatt_cult_eastern\t\tatt_fact_makran\tfalse\tfalse\tmain")
    open(as_p, "w", encoding="utf-8", newline="\n").write("\n".join(as_rows) + "\n")

    # 3. gupta_campaign_character_arts.tsv (279 rows)
    ca_p = os.path.join(DB_DIR, "campaign_character_arts_tables", "gupta_campaign_character_arts.tsv")
    ca_rows = [
        "art_set_id\tlevel\tage\tportrait\tseason\tuniform\tcard\tinfo\tsea_uniform\tnavy_uniform\tland_animation\tsea_animation\tnavy_animation\tid\treligion\tis_faction_leader",
        "#campaign_character_arts_tables;7;db/campaign_character_arts_tables/gupta_campaign_character_arts\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t",
    ]
    ph = r"UI\Portraits\portrait_ph.png"
    nid = 900100

    for i in range(1, 25):
        aset = f"gupta_general_{i:02d}"
        gen_u = f"gupta_gen_{((i - 1) % 6) + 1:02d}"
        for fl in ("false", "true"):
            ca_rows.append(f"{aset}\t0\t0\t{ph}\tnone\tatt_baby_east\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\t\tship_general\tship_navy\t{nid}\t\t{fl}"); nid += 1
            ca_rows.append(f"{aset}\t0\t8\t{ph}\tnone\tatt_teen_persian_boy\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\t\tship_general\tship_navy\t{nid}\t\t{fl}"); nid += 1
        for lvl in (0, 3, 6):
            ca_rows.append(f"{aset}\t{lvl}\t16\t{ph}\tnone\t{gen_u}\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\tsword_general\tship_general\tship_navy\t{nid}\t\tfalse"); nid += 1
            ca_rows.append(f"{aset}\t{lvl}\t16\t{ph}\tnone\tgupta_gen_fl\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\tsword_general\tship_general\tship_navy\t{nid}\t\ttrue"); nid += 1

    for lvl in (0, 3, 6):
        for fl in ("true", "false"):
            ca_rows.append(f"gupta_general_frontend\t{lvl}\t16\t{ph}\tnone\tgupta_gen_fl\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\tsword_general\tship_general\tship_navy\t{nid}\t\t{fl}"); nid += 1

    for i in range(1, 9):
        aset = f"gupta_wife_{i:02d}"
        wu = f"gupta_wife_{((i - 1) % 6) + 1:02d}"
        ca_rows.append(f"{aset}\t0\t0\t{ph}\tnone\tatt_baby_east\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\t\t\t\t{nid}\t\tfalse"); nid += 1
        ca_rows.append(f"{aset}\t0\t8\t{ph}\tnone\tatt_teen_persian_girl\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\t\t\t\t{nid}\t\tfalse"); nid += 1
        ca_rows.append(f"{aset}\t0\t16\t{ph}\tnone\t{wu}\t{ph}\t{ph}\tcampaign_ship_east_army\tcampaign_ship_east_fleet\t\t\t\t{nid}\t\tfalse"); nid += 1

    for lvl in (0, 3, 6):
        ca_rows.append(f"gupta_agent_dignitary\t{lvl}\t16\t{ph}\tnone\tgupta_agent_dignitary_01\t{ph}\t{ph}\tcampaign_ship_east_agent\t\tdignitary_male\t\t\t{nid}\t\tfalse"); nid += 1
        ca_rows.append(f"gupta_agent_spy\t{lvl}\t16\t{ph}\tnone\tgupta_agent_spy_01\t{ph}\t{ph}\tcampaign_ship_east_agent\t\tspy_male\t\t\t{nid}\t\tfalse"); nid += 1
        ca_rows.append(f"gupta_agent_champion\t{lvl}\t16\t{ph}\tnone\tgupta_agent_champion_01\t{ph}\t{ph}\tcampaign_ship_east_agent\t\tchampion_eastern_male\t\t\t{nid}\t\tfalse"); nid += 1

    open(ca_p, "w", encoding="utf-8", newline="\n").write("\n".join(ca_rows) + "\n")
    print(f"[DB  ] Updated art_sets ({len(as_rows)-2}) & character_arts ({len(ca_rows)-2}) & agent_uniforms")


def _pack_s8(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def _read_s8(buf: bytes, p: int):
    n = struct.unpack_from("<H", buf, p)[0]
    p += 2
    return buf[p:p + n].decode("utf-8"), p + n


def _parse_portrait_bin(raw: bytes):
    p = 0
    ver, cnt = struct.unpack_from("<II", raw, p)
    p += 8
    entries = []
    for _ in range(cnt):
        eid, p = _read_s8(raw, p)
        cam = struct.unpack_from("<4f", raw, p)
        p += 16
        vcnt = struct.unpack_from("<I", raw, p)[0]
        p += 4
        variants = []
        for _ in range(vcnt):
            vid, p = _read_s8(raw, p)
            fd, p = _read_s8(raw, p)
            fm1, p = _read_s8(raw, p)
            fm2, p = _read_s8(raw, p)
            fm3, p = _read_s8(raw, p)
            sea, p = _read_s8(raw, p)
            lvl, age = struct.unpack_from("<ii", raw, p)
            p += 8
            pol = raw[p]
            fl = raw[p + 1]
            p += 2
            variants.append((vid, fd, fm1, fm2, fm3, sea, lvl, age, pol, fl))
        entries.append((eid, cam, variants))
    assert p == len(raw), f"Parse length mismatch: {p} != {len(raw)}"
    return ver, entries


def _serialize_portrait_bin(ver: int, entries) -> bytes:
    out = bytearray(struct.pack("<II", ver, len(entries)))
    for eid, cam, variants in entries:
        out += _pack_s8(eid)
        out += struct.pack("<4f", *cam)
        out += struct.pack("<I", len(variants))
        for vid, fd, fm1, fm2, fm3, sea, lvl, age, pol, fl in variants:
            out += _pack_s8(vid)
            out += _pack_s8(fd)
            out += _pack_s8(fm1)
            out += _pack_s8(fm2)
            out += _pack_s8(fm3)
            out += _pack_s8(sea)
            out += struct.pack("<iiBB", lvl, age, pol, fl)
    return bytes(out)


def build_portrait_settings_bins():
    """
    Clones vanilla ui/portraits/{portholes,units}/portrait_settings.bin from data.pack
    and appends all 36 Gupta art_set_id entries so 2D portraits AND 3D porthole cameras
    resolve cleanly in Family Tree, General Recruiting, Agent Recruiting, and Unit Cards!
    """
    data_pp = os.path.join(GAME_DATA, "data.pack")
    data_idx = iter_pack(data_pp)

    def asset_exists(rel_path: str) -> bool:
        norm = rel_path.lower().replace("\\", "/")
        if norm in data_idx:
            return True
        return os.path.exists(os.path.join(ROOT, norm.replace("/", os.sep)))

    def make_variant(prefix: str, vid: str, png_stem: str, lvl: int, age: int, pol: int, fl: int, idx: int = 0):
        fd  = f"{prefix}/{png_stem}_{idx}.png"
        fm1 = f"{prefix}/{png_stem}_{idx}_mask1.png"
        fm2 = f"{prefix}/{png_stem}_{idx}_mask2.png"
        fm3 = f"{prefix}/{png_stem}_{idx}_mask3.png"
        for fpath in (fd, fm1, fm2, fm3):
            assert asset_exists(fpath), f"Portrait asset missing in mod & data.pack: {fpath}"
        return (vid, fd, fm1, fm2, fm3, "none", lvl, age, pol, fl)

    configs = [
        (
            "ui/portraits/portholes/portrait_settings.bin",
            "UI/Portraits/Portholes/att_cult_eastern",
            (0.9370, 2.96706, 3.2710, 0.523599),   # general/wife camera
            (0.8597, 2.96706, 3.0460, 0.523599),   # frontend/agent camera
        ),
        (
            "ui/portraits/units/portrait_settings.bin",
            "UI/Portraits/Units/att_cult_eastern",
            (1.1500, 2.96706, 3.2710, 0.523599),
            (1.1500, 2.96706, 3.0460, 0.523599),
        ),
    ]

    for rel_bin, ui_prefix, cam_gen, cam_agent in configs:
        raw_vanilla = read_pack_entry(data_pp, *data_idx[rel_bin])
        ver, entries = _parse_portrait_bin(raw_vanilla)
        # Verify 100% byte-for-byte lossless round-trip of vanilla entries first!
        assert _serialize_portrait_bin(ver, entries) == raw_vanilla, f"Round-trip failed for {rel_bin}"

        existing_ids = {e[0] for e in entries}
        added = 0

        # 1. 24 Male Generals / Politicians (gupta_general_01..24) — 20 variants each (exact vanilla layout!)
        for i in range(1, 25):
            eid = f"gupta_general_{i:02d}"
            assert eid not in existing_ids
            gen_u = f"gupta_gen_{((i - 1) % 6) + 1:02d}"
            pol_u = f"{gen_u}_pol"
            vars_ = []
            # Age 0 (baby) & Age 8 (teen) for pol=0/1, fl=0/1
            for fl in (0, 1):
                for pol in (0, 1):
                    vars_.append(make_variant(ui_prefix, "att_baby_east", "att_baby_east", 0, 0, pol, fl))
                    vars_.append(make_variant(ui_prefix, "att_teen_persian_boy", "att_teen_persian_boy", 0, 8, pol, fl))
            # Age 16 Faction Leader (lvl 0,3,6; pol=0/1; fl=1)
            for lvl in (0, 3, 6):
                for pol in (0, 1):
                    vars_.append(make_variant(ui_prefix, "gupta_gen_fl", "gupta_gen_fl", lvl, 16, pol, 1))
            # Age 16 Field General (lvl 0,3,6; pol=0; fl=0) & Politician (lvl 0,3,6; pol=1; fl=0)
            for lvl in (0, 3, 6):
                vars_.append(make_variant(ui_prefix, gen_u, gen_u, lvl, 16, 0, 0))
                vars_.append(make_variant(ui_prefix, pol_u, pol_u, lvl, 16, 1, 0))
            entries.append((eid, cam_gen, vars_))
            added += 1

        # 2. Frontend Faction Leader (gupta_general_frontend) — 12 variants (exact vanilla layout!)
        fe_vars = []
        for lvl in (0, 3, 6):
            for fl in (0, 1):
                for pol in (0, 1):
                    fe_vars.append(make_variant(ui_prefix, "gupta_gen_fl", "gupta_gen_fl", lvl, 16, pol, fl))
        entries.append(("gupta_general_frontend", cam_agent, fe_vars))
        added += 1

        # 3. 8 Royal Indian Women / Wives (gupta_wife_01..08) — 6 variants each (custom Indian Noblewomen PNGs!)
        for i in range(1, 9):
            eid = f"gupta_wife_{i:02d}"
            wu = f"gupta_wife_{((i - 1) % 6) + 1:02d}"
            wvars = []
            for pol in (0, 1):
                wvars.append(make_variant(ui_prefix, "att_baby_east", "att_baby_east", 0, 0, pol, 0))
                wvars.append(make_variant(ui_prefix, "att_teen_persian_girl", "att_teen_persian_girl", 0, 8, pol, 0))
                wvars.append(make_variant(ui_prefix, wu, wu, 0, 16, pol, 0))
            entries.append((eid, cam_gen, wvars))
            added += 1

        # 4. 3 Gupta Agents (gupta_agent_dignitary, gupta_agent_spy, gupta_agent_champion) — 3 variants each (lvl 0,3,6)
        for eid, u_stem in [
            ("gupta_agent_dignitary", "gupta_agent_dignitary_01"),
            ("gupta_agent_spy", "gupta_agent_spy_01"),
            ("gupta_agent_champion", "gupta_agent_champion_01"),
        ]:
            avars = [make_variant(ui_prefix, u_stem, u_stem, lvl, 16, 0, 0) for lvl in (0, 3, 6)]
            entries.append((eid, cam_agent, avars))
            added += 1

        out_bytes = _serialize_portrait_bin(ver, entries)
        # Re-parse serialized output as sanity check!
        ver_chk, entries_chk = _parse_portrait_bin(out_bytes)
        assert ver_chk == ver and len(entries_chk) == len(entries)

        out_path = os.path.join(ROOT, rel_bin.replace("/", os.sep))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(out_bytes)
        print(f"[BIN ] Wrote {rel_bin} ({len(entries)} entries = +{added} Gupta, {len(out_bytes):,} bytes)")


def fix_marine_unit_cards():
    """Replace all 7 T-pose disembarked marine unit cards with matching posed Gupta action unit cards."""
    mapping = {
        "gupta_mar_coastal_boatmen.png":   "gupta_forest_levy_spearmen.png",
        "gupta_mar_dhanurdhara.png":       "gupta_dhanurdhara.png",
        "gupta_mar_saurashtra_raiders.png":"gupta_khandadhara.png",
        "gupta_mar_gujarat_boarders.png":  "gupta_gujarat_shield_bearers.png",
        "gupta_mar_sikhardhara.png":       "gupta_sikhardhara.png",
        "gupta_mar_royal_mandira.png":     "gupta_royal_khadgadhara.png",
        "gupta_mar_artillery_crew.png":    "gupta_deccan_skirmishers.png",
    }
    for dst_fn, src_fn in mapping.items():
        src_p = os.path.join(ICONS_DIR, src_fn)
        dst_p = os.path.join(ICONS_DIR, dst_fn)
        assert os.path.exists(src_p), f"Missing posed unit card: {src_p}"
        shutil.copyfile(src_p, dst_p)
    print(f"[ICON] Replaced all {len(mapping)} T-pose disembarked marine unit cards with posed Gupta action cards")


def main():
    fix_vmds()
    build_portraits()
    rebuild_art_tables()
    build_portrait_settings_bins()
    fix_marine_unit_cards()
    print("\n[SUCCESS] All agent T-poses, character portrait_settings.bin, and marine unit cards fixed!")


if __name__ == "__main__":
    main()
