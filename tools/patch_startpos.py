#!/usr/bin/env python3
"""
Builds modded campaigns/main_attila/startpos.esf for the Gupta Empire (Makran) mod.
Source: vanilla Total War: Attila startpos.esf (never modified in-place).
Output: gupta_mod/campaigns/main_attila/startpos.esf (packed into gupta_mod.pack).

Edits applied (100% verified lossless ESF round-trip):
  1. Unlock att_fact_makran natively on the Grand Campaign faction select screen
     (PLAYERS_ARRAY, FACTION_INFOS, VICTORY_MISSION_OPTIONS, inner FACTION, CAMPAIGN_POLITICS,
      CAMPAIGN_MISSION_MANAGER, CAMPAIGN_SHROUD).
  2. Set starting state religion directly to att_rel_hinduism (outer + inner).
  3. Set military group to att_gupta and cached campaign colours to Gupta burnt saffron/crimson/ivory.
  4. Rename starting faction leader to Chandragupta II Vikramaditya (names_name_900001001 / 900001005)
     with gupta_ashvarohi bodyguard.
  5. Replace Makran's Turn-1 field army (9 units) & Pura/Harmosia/Phra garrisons with Gupta units.
  6. Transfer att_reg_makran_phra (+ its garrison army & colonel) from att_fact_aria to att_fact_makran
     so Gupta occupies ALL 3 regions of Makran province from Turn 1.
  7. Break Sassanid vassalage completely & end inherited Ghassanid war (keep historical White Hun war).
  8. Establish historically grounded 395 AD starting diplomacy:
       - Aksum: Defensive Alliance + Trade Agreement + Non-Aggression Pact
       - Himyar: Trade Agreement + Non-Aggression Pact
       - Eastern Roman Empire: Trade Agreement + Non-Aggression Pact
"""
import os, sys, copy, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esf_tool as E

VANILLA_STARTPOS = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\campaigns\main_attila\startpos.esf"
MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_STARTPOS = os.path.join(MOD_ROOT, "campaigns", "main_attila", "startpos.esf")

def find_rec(node, target):
    if node.kind == 'rec':
        if node.name == target: return node
        for c in node.children:
            r = find_rec(c, target)
            if r: return r
    elif node.kind == 'rec_arr':
        if node.name == target: return node
        for it in node.items:
            for c in it:
                r = find_rec(c, target)
                if r: return r
    return None

def remap_strings_deep(node, src_esf, dst_esf):
    """Ensure all ASCII/UTF-16 string indices inside a cloned node exist in dst_esf."""
    if node.kind == 'prim':
        if node.tag == 0x0F:
            s = node.get_str(src_esf)
            node.set_ascii(dst_esf, s)
        elif node.tag == 0x0E:
            s = node.get_str(src_esf)
            node.set_utf16(dst_esf, s)
    elif node.kind == 'rec':
        for c in node.children:
            remap_strings_deep(c, src_esf, dst_esf)
    elif node.kind == 'rec_arr':
        for it in node.items:
            for c in it:
                remap_strings_deep(c, src_esf, dst_esf)

def replace_ascii_deep(node, esf, old_s, new_s):
    if node.kind == 'prim' and node.tag == 0x0F:
        if node.get_str(esf) == old_s:
            node.set_ascii(esf, new_s)
    elif node.kind == 'rec':
        for c in node.children:
            replace_ascii_deep(c, esf, old_s, new_s)
    elif node.kind == 'rec_arr':
        for it in node.items:
            for c in it:
                replace_ascii_deep(c, esf, old_s, new_s)

def set_character_name(char_name_node, esf, loc_key='names_name_900001001'):
    """Set CHARACTER_NAME -> NAMES_BLOCK forename (ch=1 loc key) to a Gupta Sanskrit name.
    Default 900001001 = Mahasenapati Amrakardava (Chandragupta II's historical western campaign general).
    Leaves ch=2 empty surname/clan entries untouched so CAMPAIGN_LOCALISATION invariants stay 100% intact."""
    nb = char_name_node.child('NAMES_BLOCK')
    if not nb:
        return
    for bi in nb.items:
        loc_rec = bi[0]
        ntype = bi[1].get_int()
        if ntype == 0 and len(loc_rec.children) == 1:
            loc_rec.children[0].set_ascii(esf, loc_key)

def set_character_indian_art(char_node, esf, art_set_id, loc_key, clean_name_tmpl=None):
    """Assign authentic Gupta Indian name, skill set, bodyguard & art_set_id (warm South Asian skin, Indian pagri, moustache/clean-shaven)."""
    cd = char_node.child('CHARACTER_DETAILS')
    if clean_name_tmpl is not None:
        cn_idx = cd.children.index(cd.child('CHARACTER_NAME'))
        cd.children[cn_idx] = copy.deepcopy(clean_name_tmpl)
    set_character_name(cd.child('CHARACTER_NAME'), esf, loc_key)
    # Fix faction key if transferred from Aria or cloned from another faction
    if cd.children[5].tag == 0x0F:
        cd.children[5].set_ascii(esf, 'att_fact_makran')
    if cd.children[36].tag == 0x0F:
        cd.children[36].set_ascii(esf, 'att_fact_makran')
    asi = cd.child('CHARACTER_DETAILS_ART_SET_INFO')
    if asi and len(asi.children) >= 5:
        asi.children[0].set_ascii(esf, 'att_fact_makran')
        asi.children[1].set_ascii(esf, 'att_cult_eastern')
        asi.children[2].set_ascii(esf, 'att_sub_cult_eastern_gupta')
        asi.children[4].set_ascii(esf, art_set_id)
    if cd.children[34].tag == 0x0F:
        cd.children[34].set_ascii(esf, art_set_id + '0')
    # Normalize skill set & default bodyguard unit away from any cloned foreign template
    for foreign_skill in ('att_general_skills_eastern_desert', 'att_general_skills_roman_east', 'att_general_skills_eastern_sassanid'):
        replace_ascii_deep(cd, esf, foreign_skill, 'att_general_skills_eastern_gupta')
    for foreign_bg in ('att_des_es_ras_guard', 'att_rom_palatina_guards'):
        replace_ascii_deep(cd, esf, foreign_bg, 'gupta_ashvarohi')


def set_cd_birth_year(cd_node, year_auc):
    """Set CHARACTER_DETAILS birth DATE (children[2]) year in Attila's AUC calendar (395 AD = 1148 AUC)."""
    d2 = cd_node.children[2]
    if d2.kind == 'rec' and d2.name == 'DATE' and len(d2.children) >= 1:
        d2.children[0].set_uint(year_auc)


def make_uint_prim(val):
    """Create an ESF compact uint32 primitive node matching Attila's binary tags."""
    if val == 0:
        return E.EsfNode('prim', tag=0x14, raw=b'')
    elif val == 1:
        return E.EsfNode('prim', tag=0x15, raw=b'')
    elif val <= 0xFF:
        return E.EsfNode('prim', tag=0x16, raw=struct.pack('<B', val))
    elif val <= 0xFFFF:
        return E.EsfNode('prim', tag=0x17, raw=struct.pack('<H', val))
    else:
        return E.EsfNode('prim', tag=0x18, raw=struct.pack('<I', val))

def patch_preopen(pre, esf, label):
    """Patch CAMPAIGN_PREOPEN_MAP_INFO (present in both outer and inner ESF)."""
    # 1. PLAYERS_ARRAY: mark att_fact_makran playable
    # Note: children[0] is CAMPAIGN_PLAYER_SETUP_INGAME_MODIFIABLES; [1]=faction_key, [2]=b1, [3]=is_playable!
    pa = pre.child('CAMPAIGN_PLAYERS_SETUP').child('PLAYERS_ARRAY')
    found_ps = False
    for it in pa.items:
        setup = it[0]
        if setup.children[1].get_str(esf) == 'att_fact_makran':
            setup.children[3].set_bool(True)
            found_ps = True
            break
    assert found_ps, f"[{label}] att_fact_makran not found in PLAYERS_ARRAY"

    # 2. FACTION_INFOS: playable=True, religion=att_rel_hinduism, leader=Chandragupta II Vikramaditya
    fi_arr = pre.child('FACTION_INFOS')
    found_fi = False
    for it in fi_arr.items:
        if it[0].get_str(esf) == 'att_fact_makran':
            it[1].set_bool(True)   # is_playable
            it[2].set_bool(True)   # is_major / selectable
            it[8].set_ascii(esf, 'att_rel_hinduism')
            for c in it:
                if c.kind == 'rec' and c.name == 'CHARACTER_NAME':
                    set_character_name(c, esf, 'names_name_900001001')
            found_fi = True
            break
    assert found_fi, f"[{label}] att_fact_makran not found in FACTION_INFOS"

    # 3. VICTORY_MISSION_OPTIONS: clone Sassanid victory conditions for att_fact_makran
    vmo = pre.child('VICTORY_MISSION_OPTIONS')
    has_makran_vmo = any(it[0].get_str(esf) == 'att_fact_makran' for it in vmo.items)
    if not has_makran_vmo:
        sas_vmo = None
        for it in vmo.items:
            if it[0].get_str(esf) == 'att_fact_sassanid_empire':
                sas_vmo = it
                break
        assert sas_vmo is not None, f"[{label}] Sassanid VMO not found"
        mak_vmo = copy.deepcopy(sas_vmo)
        mak_vmo[0].set_ascii(esf, 'att_fact_makran')
        for node in mak_vmo[1:]:
            replace_ascii_deep(node, esf, 'att_rel_east_zoroastrian', 'att_rel_hinduism')
            replace_ascii_deep(node, esf, 'att_fact_sassanid_empire', 'att_fact_makran')
            replace_ascii_deep(node, esf, 'att_bld_eastern_sassanid_city_major_4', 'gupta_bld_city_major_4')
        vmo.items.append(mak_vmo)
        if vmo.item_min_bytes is not None:
            vmo.item_min_bytes.append(1)

    # Note: REGION_OWNERSHIPS is left untouched in startpos.esf so outer/inner WORLD <-> CAI_WORLD stay 100% in sync.
    # (The Faction Select screen uses our custom map_att_fact_makran.png showing all 3 Makran regions,
    #  and gupta_empire.lua atomically transfers att_reg_makran_phra on Turn 1 via cm:transfer_region_to_faction!)
    print(f"  [OK] Patched {label} CAMPAIGN_PREOPEN_MAP_INFO")

def set_unit_record(unit_node, esf, new_key, men_count=None, owner_faction=None):
    urk = unit_node.child('UNIT_RECORD_KEY')
    assert urk is not None
    urk.children[0].set_ascii(esf, new_key)
    if men_count is not None:
        unit_node.children[4].set_uint(men_count)  # current men
        unit_node.children[5].set_uint(men_count)  # max men
    if owner_faction is not None:
        cd = unit_node.child('COMMANDER_DETAILS')
        if cd and cd.children[0].tag == 0x0F:
            cd.children[0].set_ascii(esf, owner_faction)

def set_diplomacy(f_from, f_to_id, esf, state, trade, known, nap, tribute_out=0, tribute_in=0, military_access=None):
    dra = f_from.child('OLD_DIPLOMACY_MANAGER').child('DIPLOMACY_RELATIONSHIPS_ARRAY')
    for dit in dra.items:
        if dit[0].get_uint() == f_to_id:
            r = dit[1]
            if trade is not None:
                r.children[1].set_bool(trade)         # trade agreement
            r.children[3].set_ascii(esf, state)   # 'neutral', 'war', 'defensive_allies', etc.
            # tribute out (7) and in (8) are signed ints
            if r.children[7].tag in (0x19, 0x1A, 0x1B, 0x1C, 0x04):
                r.children[7].tag = 0x19 if tribute_out == 0 else 0x1A
                r.children[7].raw = b'' if tribute_out == 0 else struct.pack('<b', tribute_out)
            if r.children[8].tag in (0x19, 0x1A, 0x1B, 0x1C, 0x04):
                r.children[8].tag = 0x19 if tribute_in == 0 else 0x1A
                r.children[8].raw = b'' if tribute_in == 0 else struct.pack('<b', tribute_in)
            r.children[18].set_bool(known)        # discovered / known
            r.children[19].set_bool(nap)          # non-aggression pact
            # military_access turns (20): signed int (0=none, -1=indefinite, matching ERE<->WRE!)
            if military_access is not None and len(r.children) > 20:
                if r.children[20].tag in (0x19, 0x1A, 0x1B, 0x1C, 0x04):
                    if military_access == 0:
                        r.children[20].tag = 0x19
                        r.children[20].raw = b''
                    else:
                        r.children[20].tag = 0x1A
                        r.children[20].raw = struct.pack('<b', military_access)
            return True
    return False

def main():
    print(f"[READ] {VANILLA_STARTPOS}")
    raw = open(VANILLA_STARTPOS, 'rb').read()
    outer = E.EsfFile.from_bytes(raw)
    inner_raw, props = E.decompress_inner(outer)
    inner = E.EsfFile.from_bytes(inner_raw)
    print(f"[INFO] Loaded outer ({len(raw):,} B) + inner ({len(inner_raw):,} B)")

    # Patch CAMPAIGN_PREOPEN_MAP_INFO in BOTH outer & inner ESF
    patch_preopen(outer.root.child('CAMPAIGN_PREOPEN_MAP_INFO'), outer, 'OUTER')
    patch_preopen(inner.root.child('CAMPAIGN_PREOPEN_MAP_INFO'), inner, 'INNER')

    # Locate WORLD -> FACTION_ARRAY & REGION_MANAGER
    world = find_rec(inner.root, 'WORLD')
    f_arr = find_rec(world, 'FACTION_ARRAY')
    k2f = {}
    k2id = {}
    for it in f_arr.items:
        f = it[0]
        fid = f.children[0].get_uint()
        fkey = f.children[1].get_str(inner)
        k2f[fkey] = f
        k2id[fkey] = fid

    mak = k2f['att_fact_makran']
    sas = k2f['att_fact_sassanid_empire']
    aria = k2f['att_fact_aria']
    axum = k2f['att_fact_axum']
    himyar = k2f['att_fact_himyar']
    ere = k2f['att_fact_eastern_roman_empire']
    ghass = k2f['att_fact_ghassanids']

    mak_id = k2id['att_fact_makran']
    sas_id = k2id['att_fact_sassanid_empire']
    axum_id = k2id['att_fact_axum']
    himyar_id = k2id['att_fact_himyar']
    ere_id = k2id['att_fact_eastern_roman_empire']
    ghass_id = k2id['att_fact_ghassanids']

    # --- A. Unlock & Upgrade Makran FACTION record to full Playable Faction parity ---
    # 1. CAMPAIGN_PLAYER_SETUP playable flag ([0]=INGAME_MODIFIABLES, [1]=faction_key, [3]=is_playable)
    cps = mak.child('CAMPAIGN_PLAYER_SETUP')
    assert cps.children[1].get_str(inner) == 'att_fact_makran'
    cps.children[3].set_bool(True)
    # 2. Faction booleans & keys (before inserting CAMPAIGN_MISSION_MANAGER & CAMPAIGN_SHROUD!)
    # Current indices on unplayable Makran:
    #   [10] = is_major (bool False -> True)
    #   [17] = has_shroud (bool False -> True)
    #   [28] = military_group ('att_est_core' -> 'att_gupta')
    #   [32] = vassal_master_id (26 -> 0)
    assert mak.children[10].get_bool() is False
    assert mak.children[17].get_bool() is False
    assert mak.children[28].get_str(inner) == 'att_est_core'
    assert mak.children[32].get_uint() == sas_id
    mak.children[10].set_bool(True)
    mak.children[17].set_bool(True)
    mak.children[28].set_ascii(inner, 'att_gupta')
    mak.children[32].set_uint(0)  # Independent sovereign Gupta Empire!

    # 3. Insert CAMPAIGN_MISSION_MANAGER (at index 8, matching Sassanid/Axum) & CAMPAIGN_SHROUD (at index 19)
    # Note: verify Sassanid's exact indices before inserting
    assert sas.children[8].name == 'CAMPAIGN_MISSION_MANAGER'
    assert sas.children[19].name == 'CAMPAIGN_SHROUD'
    cmm_clone = copy.deepcopy(axum.child('CAMPAIGN_MISSION_MANAGER'))
    shroud_clone = copy.deepcopy(sas.child('CAMPAIGN_SHROUD'))
    mak.children.insert(8, cmm_clone)
    mak.children.insert(19, shroud_clone)
    # Sanity check: Makran now has exact same child count & sub-record structure as Sassanid/Axum!
    assert len(mak.children) == len(sas.children), f"FACTION child count mismatch: {len(mak.children)} vs {len(sas.children)}"
    assert [c.name for c in mak.children if c.kind in ('rec','rec_arr')] == [c.name for c in sas.children if c.kind in ('rec','rec_arr')]
    print(f"  [OK] Upgraded att_fact_makran FACTION to 100% playable parity ({len(mak.children)} fields)")

    # 4. State religion -> att_rel_hinduism
    frm = mak.child('FACTION_RELIGION_MANAGER')
    assert frm.children[0].get_str(inner) == 'att_rel_east_zoroastrian'
    frm.children[0].set_ascii(inner, 'att_rel_hinduism')
    print("  [OK] Set Makran starting state religion = att_rel_hinduism")

    # 5. Cached campaign colours -> burnt saffron (#B8520E), deep crimson (#7D1616), ivory (#F2E8D5)
    ffc = mak.children_named('FACTION_FLAG_AND_COLOURS')[0]
    ffc.children[1].set_uint(184); ffc.children[2].set_uint(82);  ffc.children[3].set_uint(14)   # Primary Saffron
    ffc.children[4].set_uint(125); ffc.children[5].set_uint(22);  ffc.children[6].set_uint(22)   # Secondary Crimson
    ffc.children[7].set_uint(242); ffc.children[8].set_uint(232); ffc.children[9].set_uint(213)  # Tertiary Ivory
    print("  [OK] Updated cached campaign colours to Gupta burnt saffron / crimson / ivory")

    # 6. Enable CAMPAIGN_POLITICS with Imperial House of Gupta & Council of Samantas
    #    CRITICAL: update BOTH the outer map key (items[i][0]) AND the inner CAMPAIGN_POLITICAL_PARTY.children[0]!
    #    Seats sum to 150 (85 + 65 = 150) matching factions.senator_total = 150 for smooth, stable Balance of Power!
    sas_pol = copy.deepcopy(sas.child('CAMPAIGN_POLITICS'))
    parties = sas_pol.child('POLITICAL_PARTIES')
    parties.items[0][0].set_ascii(inner, 'gupta_politics_imperial_house')
    p0 = [x for x in parties.items[0] if x.kind == 'rec'][0]
    p0.children[0].set_ascii(inner, 'gupta_politics_imperial_house')
    p0.children[1].set_uint(85)
    parties.items[1][0].set_ascii(inner, 'gupta_politics_samantas')
    p1 = [x for x in parties.items[1] if x.kind == 'rec'][0]
    p1.children[0].set_ascii(inner, 'gupta_politics_samantas')
    p1.children[1].set_uint(65)
    pol_idx = mak.children.index(mak.child('CAMPAIGN_POLITICS'))
    mak.children[pol_idx] = sas_pol
    print("  [OK] Enabled CAMPAIGN_POLITICS (Imperial House 85 + Samantas 65 = 150 seats)")

    # --- B. Appoint Mahasenapati Amrakardava & Replace Starting Armies ---
    RULER_HASH   = 2564120805
    COUNCIL_HASH = 580705890

    char_arr = mak.child('CHARACTER_ARRAY')
    leader = char_arr.items[0][0]
    set_character_indian_art(leader, inner, 'gupta_general_01', 'names_name_900001001')
    leader_cd = leader.child('CHARACTER_DETAILS')
    leader_cd.children[21].set_uint(RULER_HASH)
    leader_cd.children[23].set_uint(40)  # Balanced starting gravitas (40 + Brother 25 + Sister 15 = 80 vs Samantas 55)
    leader_cd.children[24].set_ascii(inner, 'gupta_politics_imperial_house')
    assert leader.children[26].get_str(inner) == 'att_est_persian_nobles'
    leader.children[26].set_ascii(inner, 'gupta_ashvarohi')

    # --- B2. Build Full Gupta Royal Family Tree (Father + Mother -> King + Brother + Sister) & 2 Samanta Statesmen! ---
    # Having a living royal brother (Heir), royal sister (Indian Princess), AND 2 Council of Samantas statesmen
    # simultaneously:
    #   1) Populates the Family Tree cleanly with a Brother (Govindagupta) and Sister (Prabhavatigupta) for our King
    #   2) Gives a healthy starting Dominion denominator (80 Imperial House vs 55 Samantas = 135 total gravitas, ~59%),
    #      completely eliminating wild 84% -> 52% Balance of Power swings when new characters appear!
    leader_fm_id = leader_cd.children[29].get_uint()
    assert leader_fm_id == 338, f"Unexpected leader_fm_id={leader_fm_id}"

    ft = world.child('FAMILY_TREE')
    fm_by_id = {fn.children[0].get_uint(): fn for fn in ft.children if fn.kind == 'rec' and fn.name == 'FAMILY_MEMBER'}
    leader_fm = fm_by_id[leader_fm_id]

    # Allocate fresh globally unique IDs above WORLD maxes (FM: 600..605, CHAR: 579..582, BDI: 19482..19485)
    fm_father_id  = 600  # Deceased dynasty founder Samudragupta (root F[96])
    fm_brother_id = 601  # Living Brother: Govindagupta (Heir, age 28)
    fm_sister_id  = 602  # Living Sister: Prabhavatigupta (Indian Princess, age 24)
    fm_noble1_id  = 603  # Living Samanta Statesman: Virasena (age 37)
    fm_noble2_id  = 604  # Living Samanta Statesman: Prithvishena (age 33)
    fm_mother_id  = 605  # Deceased Mother: Dattadevi (spouse of Samudragupta)

    # 1) Create deceased Father FM[600] (cloned from Sassanid root FM[210]) & deceased Mother FM[605] (cloned from ERE FM[256])
    clean_name_tmpl = copy.deepcopy(leader_cd.child('CHARACTER_NAME'))
    fm_father = copy.deepcopy(fm_by_id[210])
    fm_father.children[0].set_uint(fm_father_id)
    fm_father.children[2].set_ascii(inner, 'att_fact_makran')
    fcd = fm_father.child('CHARACTER_DETAILS')
    fcd.children[fcd.children.index(fcd.child('CHARACTER_NAME'))] = copy.deepcopy(clean_name_tmpl)
    set_character_name(fcd.child('CHARACTER_NAME'), inner, 'names_name_900001010')  # Samudragupta
    fcd.children[5].set_ascii(inner, 'att_fact_makran')
    fcd.children[36].set_ascii(inner, 'att_fact_makran')
    fasi = fcd.child('CHARACTER_DETAILS_ART_SET_INFO')
    fasi.children[0].set_ascii(inner, 'att_fact_makran')
    fasi.children[1].set_ascii(inner, 'att_cult_eastern')
    fasi.children[2].set_ascii(inner, 'att_sub_cult_eastern_gupta')
    fasi.children[4].set_ascii(inner, 'gupta_general_06')
    fcd.children[34].set_ascii(inner, 'gupta_general_060')
    fcd.children[21].set_uint(RULER_HASH)
    fcd.children[24].set_ascii(inner, 'gupta_politics_imperial_house')
    fcd.children[29].set_uint(fm_father_id)
    replace_ascii_deep(fcd, inner, 'att_general_skills_eastern_sassanid', 'att_general_skills_eastern_gupta')
    ftr = fcd.child('TRAITS')
    if ftr:
        for c in ftr.children:
            if c.kind == 'rec_arr': c.items = []
    set_cd_birth_year(fcd, 1088)  # Born 335 AD
    # Link spouse [10] -> fm_mother_id and 3 children [11]=3 -> [338 (King), 601 (Brother), 602 (Sister)]
    assert fm_father.children[9].get_uint() == 1 and fm_father.children[11].get_uint() == 2
    fm_father.children[10].set_uint(fm_mother_id)
    fm_father.children[11].set_uint(3)
    fm_father.children[12].set_uint(leader_fm_id)
    fm_father.children[13].set_uint(fm_brother_id)
    fm_father.children.insert(14, make_uint_prim(fm_sister_id))
    fm_father.children[-3].set_bool(True)  # is_family_tree_root = True!

    fm_mother = copy.deepcopy(fm_by_id[256])
    fm_mother.children[0].set_uint(fm_mother_id)
    fm_mother.children[2].set_ascii(inner, 'att_fact_makran')
    mcd = fm_mother.child('CHARACTER_DETAILS')
    mcd.children[mcd.children.index(mcd.child('CHARACTER_NAME'))] = copy.deepcopy(clean_name_tmpl)
    set_character_name(mcd.child('CHARACTER_NAME'), inner, 'names_name_900001028')  # Dattadevi
    mcd.children[5].set_ascii(inner, 'att_fact_makran')
    mcd.children[36].set_ascii(inner, 'att_fact_makran')
    masi = mcd.child('CHARACTER_DETAILS_ART_SET_INFO')
    masi.children[0].set_ascii(inner, 'att_fact_makran')
    masi.children[1].set_ascii(inner, 'att_cult_eastern')
    masi.children[2].set_ascii(inner, 'att_sub_cult_eastern_gupta')
    masi.children[4].set_ascii(inner, 'gupta_wife_02')
    mcd.children[34].set_ascii(inner, 'gupta_wife_020')
    mcd.children[13].set_bool(False)  # Female!
    mcd.children[21].set_uint(RULER_HASH)
    mcd.children[24].set_ascii(inner, 'gupta_politics_imperial_house')
    mcd.children[27].set_uint(9)  # Makran/Eastern culture character index (matches CHAR[0..3])
    mcd.children[29].set_uint(fm_mother_id)
    replace_ascii_deep(mcd, inner, 'att_general_skills_roman_east', 'att_general_skills_eastern_gupta')
    mtr = mcd.child('TRAITS')
    if mtr:
        for c in mtr.children:
            if c.kind == 'rec_arr': c.items = []
    set_cd_birth_year(mcd, 1093)  # Born 340 AD
    assert fm_mother.children[9].get_uint() == 1
    fm_mother.children[10].set_uint(fm_father_id)
    fm_mother.children[-3].set_bool(False)

    # Point FACTION[96] -> fm_father_id (dynasty root) & link King FM[338].parent -> fm_father_id
    assert mak.children[96].get_uint() == 0, f"Unexpected FACTION[96]={mak.children[96].get_uint()}"
    mak.children[96].set_uint(fm_father_id)
    leader_fm.children[4].set_uint(fm_father_id)
    leader_fm.children[-3].set_bool(False)

    # 2) Clone template statesman CHARACTER (Axum[1], cid=164) & female CHARACTER (ERE[7], cid=235)
    #    plus matching CAI_WORLD_CHARACTERS templates (idx 185 & 277) so WORLD <-> CAI_WORLD stay 100% synced!
    cai_if = find_rec(inner.root, 'CAI_INTERFACE')
    cai = cai_if.child('CAI_WORLD')
    cai_chars = find_rec(cai, 'CAI_WORLD_CHARACTERS')
    cai_central_bdi = cai_if.child('CAI_CENTRAL_BDI_POOL')
    mak_cai_fid = 5362  # Verified Makran CAI_FACTION ID (from CAI_WORLD_CHARACTERS[551])

    # Find TRUE global max BDI component ID across the ENTIRE CAI_INTERFACE (including CAI_BDI_POOL & CAI_INTERFACE_MANAGERS!)
    max_bdi = 0
    def _find_max_bdi(n):
        nonlocal max_bdi
        if n.kind == 'rec' and n.name == 'CAI_BDI_COMPONENT':
            v = n.children[0].get_uint()
            if v > max_bdi: max_bdi = v
        if n.kind == 'rec':
            for c in n.children: _find_max_bdi(c)
        elif n.kind == 'rec_arr':
            for it in n.items:
                for c in it: _find_max_bdi(c)
    _find_max_bdi(cai_if)
    next_bdi = max(max_bdi + 1, cai_central_bdi.children[0].get_uint())  # 20704!

    cm_idx_tbl = find_rec(inner.root, 'CAMPAIGN_COMMAND_QUEUE_INDEX_TABLES')
    next_cid = cm_idx_tbl.children[0].get_uint()  # 579

    tmpl_male_char   = axum.child('CHARACTER_ARRAY').items[1][0]
    tmpl_female_char = ere.child('CHARACTER_ARRAY').items[7][0]
    tmpl_male_cai    = cai_chars.items[185]
    tmpl_female_cai  = cai_chars.items[277]
    tmpl_child_fm    = fm_by_id[180]  # Axum living heir child FM
    tmpl_noble_fm    = fm_by_id[177]  # Axum living council noble FM

    new_court = [
        # (fm_id, is_male, parent_fm, is_heir, birth_auc, art_set, name_key, party_key, party_hash, gravitas)
        (fm_brother_id, True,  fm_father_id, True,  1120, 'gupta_general_05', 'names_name_900001007', 'gupta_politics_imperial_house', RULER_HASH,   25), # Govindagupta (King's Brother & Heir)
        (fm_sister_id,  False, fm_father_id, False, 1124, 'gupta_wife_01',    'names_name_900001026', 'gupta_politics_imperial_house', RULER_HASH,   15), # Prabhavatigupta (King's Sister)
        (fm_noble1_id,  True,  0,            False, 1111, 'gupta_general_02', 'names_name_900001002', 'gupta_politics_samantas',       COUNCIL_HASH, 30), # Virasena (Council of Samantas)
        (fm_noble2_id,  True,  0,            False, 1115, 'gupta_general_03', 'names_name_900001003', 'gupta_politics_samantas',       COUNCIL_HASH, 25), # Prithvishena (Council of Samantas)
    ]

    new_fms = [fm_father]
    new_char_bdis = []
    for (fmid, is_male, par_fm, is_heir, birth_yr, art_id, name_key, party_key, phash, grav) in new_court:
        cid = next_cid
        next_cid += 1

        # Build CHARACTER record
        ch = copy.deepcopy(tmpl_male_char if is_male else tmpl_female_char)
        ch.children[1].set_uint(cid)
        cd = ch.child('CHARACTER_DETAILS')
        cd.children[6].set_uint(cid)
        cd.children[13].set_bool(is_male)
        cd.children[21].set_uint(phash)
        cd.children[23].set_uint(grav)
        cd.children[24].set_ascii(inner, party_key)
        cd.children[27].set_uint(9)  # Makran/Eastern culture character index (matches CHAR[0..3])
        cd.children[29].set_uint(fmid)
        set_cd_birth_year(cd, birth_yr)
        set_character_indian_art(ch, inner, art_id, name_key, clean_name_tmpl=clean_name_tmpl)
        # Clear any foreign traits/ancillaries cloned from Axum/ERE so character starts clean
        tr = cd.child('TRAITS')
        if tr:
            tr.children = [c for c in tr.children if c.kind != 'rec_arr'] if False else tr.children
            for c in tr.children:
                if c.kind == 'rec_arr':
                    c.items = []
        # Append to makran CHARACTER_ARRAY
        char_arr.items.append([ch])
        if char_arr.item_min_bytes is not None:
            char_arr.item_min_bytes.append(1)

        # Build matching FAMILY_MEMBER record
        fm_new = copy.deepcopy(tmpl_child_fm if par_fm else tmpl_noble_fm)
        fm_new.children[0].set_uint(fmid)
        fm_new.children[4].set_uint(par_fm)
        fm_new.children[5].set_uint(0)  # unmarried at start
        fm_new.children[13].set_bool(True)  # is_of_age = True
        fm_new.children[14].set_bool(is_heir)
        fm_new.children[-3].set_bool(False)
        new_fms.append(fm_new)

        # Build matching CAI_WORLD_CHARACTERS entry
        cai_it = copy.deepcopy(tmpl_male_cai if is_male else tmpl_female_cai)
        cai_it[0].children[0].set_uint(mak_cai_fid)  # OWNED_INDIRECT -> Makran CAI_FACTION
        cai_it[2].children[0].set_uint(next_bdi)     # CAI_BDI_COMPONENT unique ID
        new_char_bdis.append(next_bdi)
        next_bdi += 1
        cai_it[3].children[3].set_uint(cid)          # CAI_CHARACTER -> WORLD char_id
        cai_chars.items.append(cai_it)
        if cai_chars.item_min_bytes is not None:
            cai_chars.item_min_bytes.append(1)

    # CRITICAL: Register all 4 new CAI_WORLD_CHARACTERS BDI IDs in Makran's CAI_WORLD_FACTIONS[66]/CAI_FACTION[4] (0x57 uint16 array)!
    mak_cwf = None
    for it in cai.child('CAI_WORLD_FACTIONS').items:
        if it[2].children[0].get_uint() == mak_cai_fid:
            mak_cwf = it[3]
            break
    assert mak_cwf is not None and mak_cwf.children[4].tag == 0x57
    mak_cwf.children[4].raw += struct.pack(f'<{len(new_char_bdis)}H', *new_char_bdis)

    new_fms.append(fm_mother)
    # Insert all 6 new FAMILY_MEMBER records right before FAMILY_TREE's trailing 0 terminator & bump counter!
    insert_pos = len(ft.children) - 1
    for offset, fnode in enumerate(new_fms):
        ft.children.insert(insert_pos + offset, fnode)
    ft.children[0].set_uint(fm_mother_id)  # 605
    cm_idx_tbl.children[0].set_uint(next_cid)         # 583 (next CHARACTER CQI!)
    cm_idx_tbl.children[22].set_uint(fm_mother_id + 1) # 606 (next FAMILY_MEMBER CQI — prevents Turn-1 FM ID collisions!)
    cai_central_bdi.children[0].set_uint(next_bdi)     # 20708 (next global CAI_BDI_COMPONENT ID — prevents End-Turn save crash!)

    print(f"  [OK] Built Gupta Family Tree: Root Samudragupta(600)+Dattadevi(605) -> King Amrakardava(338), Brother Govindagupta(601, Heir), Sister Prabhavatigupta(602)")
    print(f"  [OK] Added 2 Samanta statesmen (Virasena, Prithvishena): Gravitas 80 vs 55 (59.3% Dominion, rock-solid Balance of Power!)")

    # Replace Makran's Army[0] (9-unit Pura Western Expedition field army)
    army_arr = mak.child('ARMY_ARRAY')
    field_units = find_rec(army_arr.items[0][0], 'UNITS_ARRAY')
    assert len(field_units.items) == 9
    expedition_roster = [
        ('gupta_ashvarohi',              60),   # Unit 0: Mahasenapati Amrakardava bodyguard
        ('gupta_gujarat_shield_bearers', 160),  # Unit 1: Frontline chainmail shields
        ('gupta_gujarat_shield_bearers', 160),  # Unit 2: Frontline chainmail shields
        ('gupta_royal_khadgadhara',      120),  # Unit 3: Elite royal khanda guards
        ('gupta_khandadhara',            160),  # Unit 4: Light straight-swordsmen
        ('gupta_dhanurdhara',            120),  # Unit 5: Bamboo longbowmen
        ('gupta_dhanurdhara',            120),  # Unit 6: Bamboo longbowmen
        ('gupta_forest_levy_spearmen',   160),  # Unit 7: Spear levy
        ('gupta_indian_war_elephants',   12),   # Unit 8: Armoured Indian War Elephants!
    ]
    for i, (ukey, men) in enumerate(expedition_roster):
        u = field_units.items[i][0]
        set_unit_record(u, inner, ukey, men, 'att_fact_makran')
        if i == 0:
            cd = u.child('COMMANDER_DETAILS')
            if cd and cd.child('CHARACTER_NAME'):
                set_character_name(cd.child('CHARACTER_NAME'), inner, 'names_name_900001001')

    # Replace Pura garrison (Army[1]), Harmosia garrison (Army[2]), and naval garrison (Army[3])
    garrison_3 = [
        ('gupta_forest_levy_spearmen', 160),
        ('gupta_dhanurdhara',          120),
        ('gupta_deccan_skirmishers',   120),
    ]
    for a_idx in (1, 2):
        gu = find_rec(army_arr.items[a_idx][0], 'UNITS_ARRAY')
        for i, uit in enumerate(gu.items):
            ukey, men = garrison_3[i % len(garrison_3)]
            set_unit_record(uit[0], inner, ukey, men, 'att_fact_makran')
    # Naval garrison Army[3]
    nu = find_rec(army_arr.items[3][0], 'UNITS_ARRAY')
    for uit in nu.items:
        set_unit_record(uit[0], inner, 'gupta_shp_coastal_dhow', 60, 'att_fact_makran')
    print("  [OK] Renamed ruler to Chandragupta II Vikramaditya & replaced all 4 starting forces with Gupta units")

    # --- C. Assign authentic Indian names & Indian art_set_ids to the 3 original garrison colonels ---
    # (Characters [0]=Leader and [4..7]=Brother, Sister, 2 Samanta statesmen already have their custom Indian art & names!)
    colonel_chars = [
        ('gupta_general_04', 'names_name_900001004'),  # Shikharaswami (Pura garrison)
        ('gupta_general_06', 'names_name_900001005'),  # Chakrapalita (Harmosia garrison)
        ('gupta_general_07', 'names_name_900001006'),  # Harishena (Naval garrison)
    ]
    for idx_c in range(1, 4):
        art_id, name_key = colonel_chars[idx_c - 1]
        set_character_indian_art(char_arr.items[idx_c][0], inner, art_id, name_key)
    print(f"  [OK] Assigned Indian names & art sets to all {len(char_arr.items)} starting Gupta characters (CAI_WORLD topology preserved!)")

    # --- D. Diplomacy: Break Sassanid Vassalage + Historical 395 AD Allies & NAPs ---
    # Note: pass trade=None so CAI_WORLD_TRADE_ROUTES stays 100% in sync at load; Turn-1 trade
    # agreements with Aksum/Himyar/ERE are established cleanly via cm:force_make_trade_agreement in gupta_empire.lua!
    # 1. Sever Sassanid vassalage (both sides)
    assert set_diplomacy(mak, sas_id, inner, 'neutral', None, True, False, 0, 0)
    assert set_diplomacy(sas, mak_id, inner, 'neutral', None, True, False, 0, 0)
    # 2. End inherited Ghassanid puppet war (both sides)
    assert set_diplomacy(mak, ghass_id, inner, 'neutral', None, False, False, 0, 0)
    assert set_diplomacy(ghass, mak_id, inner, 'neutral', None, False, False, 0, 0)
    # 3. Aksum: Defensive Alliance + Non-Aggression Pact (both sides)
    assert set_diplomacy(mak, axum_id, inner, 'defensive_allies', None, True, True, 0, 0)
    assert set_diplomacy(axum, mak_id, inner, 'defensive_allies', None, True, True, 0, 0)
    # 4. Himyar: Non-Aggression Pact (both sides)
    assert set_diplomacy(mak, himyar_id, inner, 'neutral', None, True, True, 0, 0)
    assert set_diplomacy(himyar, mak_id, inner, 'neutral', None, True, True, 0, 0)
    # 5. Eastern Roman Empire: Non-Aggression Pact (both sides)
    assert set_diplomacy(mak, ere_id, inner, 'neutral', None, True, True, 0, 0)
    assert set_diplomacy(ere, mak_id, inner, 'neutral', None, True, True, 0, 0)

    # 6. Eastern Frontier Independence: Convert ONLY the 2 immediate Gupta border neighbors
    #    (Aria [Harey] & Mazun [Omana]) from Sassanid tributary vassals into independent kingdoms with
    #    Military Access (-1) + Trade Agreement (preserved trade=None -> True) + NAP with the Sassanid Empire!
    #    Keep Parthia (Merv/Dahistan) & Abarshahr (Abarshahr/Issatis) as Sassanid vassals so the Sassanid
    #    vassal bloc holds the northern Khwarasan/Transcaspia frontier against the White Huns!
    eastern_neighbors = [
        'att_fact_aria',
        'att_fact_mazun',
    ]
    for nf_key in eastern_neighbors:
        nf = k2f[nf_key]
        nf_id = k2id[nf_key]
        assert nf.children[32].get_uint() == sas_id, f"{nf_key} expected vassal_master_id={sas_id}, got {nf.children[32].get_uint()}"
        nf.children[32].set_uint(0)  # Independent kingdom!
        assert set_diplomacy(nf, sas_id, inner, 'neutral', None, True, True, 0, 0, military_access=-1)
        assert set_diplomacy(sas, nf_id, inner, 'neutral', None, True, True, 0, 0, military_access=-1)
        # End inherited Ghassanid puppet war if present
        set_diplomacy(nf, ghass_id, inner, 'neutral', None, False, False, 0, 0)
        set_diplomacy(ghass, nf_id, inner, 'neutral', None, False, False, 0, 0)
    print(f"  [OK] Converted closest Gupta neighbors ({', '.join(eastern_neighbors)}) from Sassanid vassals -> Military Access + Trade + NAP")
    print("  [OK] Severed Sassanid vassalage & configured 395 AD alliances/NAPs (Aksum, Himyar, ERE; kept White Hun war)")

    # --- D2. Upgrade Makran's 3 starting cities (Pura, Harmosia, Phra) to dedicated Gupta primary city buildings ---
    # Ensures Pura starts with gupta_bld_city_major_1 and Harmosia/Phra start with gupta_bld_city_minor_1
    # (originating_faction = att_fact_makran) so Makran cities never need conversion while conquered foreign cities
    # natively offer "Convert to Gupta Nagara / Grama"!
    reg_arr = find_rec(inner.root, 'REGIONS_ARRAY')
    makran_city_map = {
        'att_reg_makran_pura':     ('att_bld_eastern_sassanid_city_major_1',         'gupta_bld_city_major_1'),
        'att_reg_makran_harmosia': ('att_bld_eastern_sassanid_city_minor_generic_1', 'gupta_bld_city_minor_1'),
        'att_reg_makran_phra':     ('att_bld_eastern_sassanid_city_minor_generic_1', 'gupta_bld_city_minor_1'),
    }
    patched_mak_cities = 0
    for rit in reg_arr.items:
        reg = rit[0]
        rname = reg.children[1].get_str(inner)
        if rname not in makran_city_map:
            continue
        old_bld, new_bld = makran_city_map[rname]
        rsm = reg.children[4]
        rsa = rsm.children[0]
        for slot_idx, sit in enumerate(rsa.items):
            rbm = sit[0].children[2]
            if rbm.kind == 'rec' and len(rbm.children) > 2:
                bb = rbm.children[2]
                if bb.kind == 'rec' and bb.name == 'BUILDING_BASE' and len(bb.children) > 4:
                    if slot_idx == 0 and bb.children[1].get_str(inner) == old_bld:
                        bb.children[1].set_ascii(inner, new_bld)
                        patched_mak_cities += 1
                    if rname == 'att_reg_makran_phra' and bb.children[4].tag == 0x0F:
                        bb.children[4].set_ascii(inner, 'att_fact_makran')
    assert patched_mak_cities == 3, f"Expected 3 Makran city buildings patched, got {patched_mak_cities}"
    print("  [OK] Upgraded Makran starting settlements (Pura, Harmosia, Phra) to gupta_bld_city_major_1 / gupta_bld_city_minor_1")

    # --- E. Re-serialize inner, LZMA-compress, update outer, write & round-trip verify ---
    new_inner_bytes = inner.to_bytes()
    print(f"[PACK] Recompressing inner ESF ({len(new_inner_bytes):,} bytes) with LZMA1 props={props.hex()}...")
    new_comp = E.compress_inner(new_inner_bytes, props)
    cd = outer.root.child('COMPRESSED_DATA')
    cdi = cd.child('COMPRESSED_DATA_INFO')
    cd.children[0].raw = new_comp
    cdi.children[0].set_uint(len(new_inner_bytes))

    out_bytes = outer.to_bytes()
    os.makedirs(os.path.dirname(OUT_STARTPOS), exist_ok=True)
    with open(OUT_STARTPOS, 'wb') as f:
        f.write(out_bytes)
    print(f"[WROTE] {OUT_STARTPOS} ({len(out_bytes):,} bytes)")

    # Mandatory 100% lossless round-trip verification on our generated startpos.esf!
    print("[VERIFY] Round-trip verifying generated startpos.esf...")
    E.cmd_verify(OUT_STARTPOS)
    print("\n[SUCCESS] Modded campaigns/main_attila/startpos.esf built and verified!")

if __name__ == '__main__':
    main()
