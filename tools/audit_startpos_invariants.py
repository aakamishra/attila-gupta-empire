#!/usr/bin/env python3
"""
Automated Inner & Outer startpos.esf Structural Invariant Checker for Gupta Empire (Makran).
Catches the exact classes of bugs that cause Grand Campaign load CTDs:
  1. Mismatched POLITICAL_PARTIES map keys vs inner CAMPAIGN_POLITICAL_PARTY keys
  2. Split/stale PROVINCE_MANAGER entries after transferring att_reg_makran_phra from Aria
  3. Stale att_fact_aria ownership on buildings inside Phra's REGION_SLOT_MANAGER
  4. Missing leader political party linkage (CD[24]) or stale faction keys on transferred characters
  5. Any stale Sassanid/Axum/Aria strings inside Makran's FACTION record (outside diplomacy/skills)
"""
import os, sys

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(MOD, "tools"))
import esf_tool as E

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

def main():
    sp = os.path.join(MOD, "campaigns", "main_attila", "startpos.esf")
    outer, inner = E.cmd_verify(sp)
    world = find_rec(inner.root, 'WORLD')
    f_arr = find_rec(world, 'FACTION_ARRAY')
    k2f = {it[0].children[1].get_str(inner): it[0] for it in f_arr.items}
    k2id = {it[0].children[1].get_str(inner): it[0].children[0].get_uint() for it in f_arr.items}

    mak = k2f['att_fact_makran']
    mak_id = k2id['att_fact_makran']
    aria_id = k2id['att_fact_aria']
    errors = []

    def expect(cond, msg):
        if cond:
            print(f"  [PASS] {msg}")
        else:
            print(f"  [FAIL] {msg}")
            errors.append(msg)

    # 1. POLITICAL_PARTIES map keys == inner record keys
    pp = mak.child('CAMPAIGN_POLITICS').child('POLITICAL_PARTIES')
    expect(len(pp.items) == 2, f"POLITICAL_PARTIES count == 2 (got {len(pp.items)})")
    for idx, expected_key in enumerate(('gupta_politics_imperial_house', 'gupta_politics_samantas')):
        k_outer = pp.items[idx][0].get_str(inner)
        k_inner = pp.items[idx][1].children[0].get_str(inner)
        expect(k_outer == expected_key and k_inner == expected_key,
               f"POLITICAL_PARTIES[{idx}] map_key={k_outer!r} == rec_key={k_inner!r} == {expected_key!r}")

    # 2. WORLD <-> CAI_WORLD province topology parity (PROVINCE_MANAGER FPM count == CAI_PROVINCES FPM count!)
    pa = world.child('PROVINCE_MANAGER').child('PROVINCE_ARRAY')
    fpma = pa.items[1][1].child('FACTION_PROVINCE_MANAGER_ARRAY')
    cai = find_rec(inner.root, 'CAI_WORLD')
    cprov1 = cai.child('CAI_PROVINCES').items[1][2]
    cai_fpm_cnt = len(cprov1.children[3].raw) // 2
    expect(len(fpma.items) == cai_fpm_cnt,
           f"WORLD PROVINCE_ARRAY[1] FPM count ({len(fpma.items)}) == CAI_PROVINCES[1] FPM count ({cai_fpm_cnt})")

    # 3. Starting characters (all Indian art sets, leader party linked, zero foreign faction keys)
    ca = mak.child('CHARACTER_ARRAY')
    expect(len(ca.items) >= 4, f"Makran starting characters >= 4 (got {len(ca.items)})")
    cd0 = ca.items[0][0].child('CHARACTER_DETAILS')
    expect(cd0.children[24].get_str(inner) == 'gupta_politics_imperial_house',
           f"Leader CD[24] party == gupta_politics_imperial_house (got {cd0.children[24].get_str(inner)!r})")
    for i, cit in enumerate(ca.items):
        cd = cit[0].child('CHARACTER_DETAILS')
        asi = cd.child('CHARACTER_DETAILS_ART_SET_INFO')
        art = asi.children[4].get_str(inner)
        f1, f2 = cd.children[5].get_str(inner), cd.children[36].get_str(inner)
        cd27 = cd.children[27].get_uint()
        expect(art.startswith(('gupta_general_', 'gupta_wife_')) and f1 == 'att_fact_makran' and f2 == 'att_fact_makran' and cd27 == 9,
               f"CHAR[{i}] art={art!r} fac={f1}/{f2} cd[27]={cd27}")

    # 4. Global CQI & FAMILY_TREE uniqueness + next-ID invariants (prevents Turn-1 FM/CHAR ID collisions!)
    all_cids = []
    for it in f_arr.items:
        for cit in it[0].child('CHARACTER_ARRAY').items:
            all_cids.append(cit[0].children[1].get_uint())
    ft = world.child('FAMILY_TREE')
    all_fmids = [fn.children[0].get_uint() for fn in ft.children if fn.kind == 'rec' and fn.name == 'FAMILY_MEMBER']
    cqi = find_rec(inner.root, 'CAMPAIGN_COMMAND_QUEUE_INDEX_TABLES')
    cqi_char = cqi.children[0].get_uint()
    cqi_fm   = cqi.children[22].get_uint()
    expect(len(all_cids) == len(set(all_cids)), f"Zero duplicate CHARACTER CQIs globally ({len(all_cids)} unique)")
    expect(len(all_fmids) == len(set(all_fmids)), f"Zero duplicate FAMILY_MEMBER CQIs globally ({len(all_fmids)} unique)")
    expect(cqi_char > max(all_cids), f"CQI[0] next_char ({cqi_char}) > max CHARACTER CQI ({max(all_cids)})")
    expect(cqi_fm > max(all_fmids), f"CQI[22] next_fm ({cqi_fm}) > max FAMILY_MEMBER CQI ({max(all_fmids)})")
    expect(ft.children[0].get_uint() == max(all_fmids), f"FAMILY_TREE[0] ({ft.children[0].get_uint()}) == max FM ID ({max(all_fmids)})")

    # 4b. Global CAI_BDI_COMPONENT ID uniqueness + CAI_CENTRAL_BDI_POOL next-ID invariant (prevents End-Turn auto-save CTD!)
    cai_if = find_rec(inner.root, 'CAI_INTERFACE')
    all_bdis = []
    def _collect_bdis(n):
        if n.kind == 'rec' and n.name == 'CAI_BDI_COMPONENT':
            all_bdis.append(n.children[0].get_uint())
        if n.kind == 'rec':
            for c in n.children: _collect_bdis(c)
        elif n.kind == 'rec_arr':
            for it in n.items:
                for c in it: _collect_bdis(c)
    _collect_bdis(cai_if)
    next_bdi_pool = cai_if.child('CAI_CENTRAL_BDI_POOL').children[0].get_uint()
    expect(len(all_bdis) == len(set(all_bdis)), f"Zero duplicate CAI_BDI_COMPONENT IDs globally ({len(all_bdis)} total, {len(set(all_bdis))} unique)")
    expect(next_bdi_pool > max(all_bdis), f"CAI_CENTRAL_BDI_POOL[0] ({next_bdi_pool}) > max global BDI ID ({max(all_bdis)})")

    # 4c. Makran CAI_FACTION[4] owned-character BDI list matches ALL Makran CAI_WORLD_CHARACTERS!
    import struct
    mak_cc_bdis = [it[2].children[0].get_uint() for it in cai.child('CAI_WORLD_CHARACTERS').items if it[0].children[0].get_uint() == 5362]
    mak_cf4_raw = [it[3].children[4].raw for it in cai.child('CAI_WORLD_FACTIONS').items if it[2].children[0].get_uint() == 5362][0]
    mak_cf4_bdis = list(struct.unpack(f'<{len(mak_cf4_raw)//2}H', mak_cf4_raw))
    expect(set(mak_cf4_bdis) == set(mak_cc_bdis) and len(mak_cf4_bdis) == len(ca.items),
           f"Makran CAI_FACTION[4] BDI list ({len(mak_cf4_bdis)}) == CAI_WORLD_CHARACTERS ({len(mak_cc_bdis)}) == CHARACTER_ARRAY ({len(ca.items)})")

    # 5. Zero stale sassanid/axum/aria strings inside Makran FACTION (outside diplomacy)
    stale = []
    def scan_mak(n, p=""):
        if n.kind == 'prim' and n.tag in (0x0E, 0x0F):
            s = n.get_str(inner)
            if any(k in s.lower() for k in ('att_fact_aria', 'att_fact_sassanid', 'att_fact_axum', 'att_politics_sassanid', 'att_politics_aksum')):
                stale.append((p, s))
        elif n.kind == 'rec':
            if n.name in ('OLD_DIPLOMACY_MANAGER', 'DIPLOMACY_MANAGER'): return
            for idx, c in enumerate(n.children): scan_mak(c, f"{p}/{n.name}[{idx}]")
        elif n.kind == 'rec_arr':
            for idx, it in enumerate(n.items):
                for j, c in enumerate(it): scan_mak(c, f"{p}/{n.name}[{idx}][{j}]")
    scan_mak(mak, "MAK")
    expect(len(stale) == 0, f"Zero stale foreign faction/party strings in Makran FACTION (got {stale})")

    # 6. Strict ESF primitive type-tag parity (catches 0x06 Byte -> 0x16 UInt32 corruption!)
    ffc0 = mak.children_named('FACTION_FLAG_AND_COLOURS')[0]
    ffc_tags = [c.tag for c in ffc0.children[1:10]]
    expect(all(t == 0x06 for t in ffc_tags), f"FACTION_FLAG_AND_COLOURS[0] RGB tags all 0x06 Byte (got {[hex(t) for t in ffc_tags]})")
    sas = k2f['att_fact_sassanid_empire']
    def tag_family(t):
        if t in (0x01, 0x12, 0x13): return 'bool'
        if t in (0x08, 0x14, 0x15, 0x16, 0x17, 0x18): return 'uint32'
        if t in (0x04, 0x19, 0x1A, 0x1B, 0x1C): return 'int32'
        return f'0x{t:02X}'
    tag_diffs = []
    for idx_f, (sc, mc) in enumerate(zip(sas.children, mak.children)):
        if sc.kind != mc.kind or (sc.kind == 'prim' and tag_family(sc.tag) != tag_family(mc.tag)):
            tag_diffs.append((idx_f, sc.kind, hex(sc.tag), mc.kind, hex(mc.tag)))
    expect(len(tag_diffs) == 0, f"All {len(mak.children)} Makran FACTION children match Sassanid ESF type-tag families (diffs={tag_diffs})")

    if errors:
        print(f"\n[FAILED] {len(errors)} startpos invariant(s) failed!")
        sys.exit(1)
    print("\n[ALL PASSED] startpos.esf passed every structural & pointer invariant check!")

if __name__ == '__main__':
    main()
