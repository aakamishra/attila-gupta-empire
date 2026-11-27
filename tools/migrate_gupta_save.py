#!/usr/bin/env python3
"""
Lossless ESF Save-Game Migrator for Gupta Empire (att_fact_makran)
==================================================================
Upgrades primary settlement buildings in an existing Total War: Attila `.save`
file from `att_bld_eastern_sassanid_city_{major|minor_generic}_1..4` to the
dedicated Gupta chain `gupta_bld_city_{major|minor}_1..4` STRICTLY for
settlements that:
  1. Are currently owned by `att_fact_makran`, AND
  2. Have `BUILDING_BASE[4]` (`originating_faction`) == `att_fact_makran`
     (i.e. starting Makran cities AND any razed settlement rebuilt from scratch
     by the Gupta Empire before this update).

Settlements conquered intact from foreign factions (e.g. Sassanids, Western
Rome, Mazun, Abarshahr) keep their original foreign `originating_faction` and
primary building so they continue to offer Attila's native "Convert" button.

Always writes an untouched backup into `work/save_backups/` before modifying
the target save, then runs a full LZMA + ESF re-parse round-trip check.
"""
import os, sys, shutil, struct, lzma, datetime

MOD_ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
SAVE_DIR = os.path.expandvars(r"%APPDATA%\The Creative Assembly\Attila\save_games")
BAK_DIR  = os.path.join(MOD_ROOT, "work", "save_backups")
sys.path.insert(0, os.path.join(MOD_ROOT, "tools"))
import esf_tool as E

SRC_TO_DST = {
    "att_bld_eastern_sassanid_city_major_1":         "gupta_bld_city_major_1",
    "att_bld_eastern_sassanid_city_major_2":         "gupta_bld_city_major_2",
    "att_bld_eastern_sassanid_city_major_3":         "gupta_bld_city_major_3",
    "att_bld_eastern_sassanid_city_major_4":         "gupta_bld_city_major_4",
    "att_bld_eastern_sassanid_city_minor_generic_1": "gupta_bld_city_minor_1",
    "att_bld_eastern_sassanid_city_minor_generic_2": "gupta_bld_city_minor_2",
    "att_bld_eastern_sassanid_city_minor_generic_3": "gupta_bld_city_minor_3",
    "att_bld_eastern_sassanid_city_minor_generic_4": "gupta_bld_city_minor_4",
}


def find_all(n, target):
    if getattr(n, "name", "") == target:
        yield n
    for c in getattr(n, "children", []) or []:
        yield from find_all(c, target)
    for it in getattr(n, "items", []) or []:
        for c in it:
            yield from find_all(c, target)


def safe_uint(c):
    try:
        return c.get_uint()
    except Exception:
        try:
            return c.get_int()
        except Exception:
            return None


def patch_queued_strings(node, inner):
    """Also remaps any queued city upgrade strings inside the same slot if present."""
    count = 0
    if node.kind == "prim" and node.tag in (0x0E, 0x0F):
        s = node.get_str(inner)
        if s in SRC_TO_DST:
            node.set_ascii(inner, SRC_TO_DST[s])
            count += 1
    for c in getattr(node, "children", []) or []:
        count += patch_queued_strings(c, inner)
    for it in getattr(node, "items", []) or []:
        for c in it:
            count += patch_queued_strings(c, inner)
    return count


def migrate_save(save_path):
    assert os.path.exists(save_path), f"Save not found: {save_path}"
    os.makedirs(BAK_DIR, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_name = f"{os.path.basename(save_path)}.{ts}.bak"
    bak_path = os.path.join(BAK_DIR, bak_name)
    shutil.copy2(save_path, bak_path)
    print(f"[BAK ] Backed up original save -> {bak_path}")

    raw = open(save_path, "rb").read()
    outer = E.EsfFile.from_bytes(raw)
    cd = outer.root.child("COMPRESSED_DATA")
    cdi = cd.child("COMPRESSED_DATA_INFO")
    dec, props = E.decompress_inner(outer)
    inner = E.EsfFile.from_bytes(dec)

    makran_id = None
    for fa in find_all(inner.root, "FACTION_ARRAY"):
        for item in fa.items:
            fnode = item[0]
            if fnode.children[1].get_str(inner) == "att_fact_makran":
                makran_id = safe_uint(fnode.children[0])
                break
    assert makran_id is not None, "att_fact_makran not found in save!"

    reg_arr = next(find_all(inner.root, "REGIONS_ARRAY"))
    upgraded = []
    skipped_foreign = []

    for rit in reg_arr.items:
        reg = rit[0]
        rname = reg.children[1].get_str(inner)
        int_kids = [safe_uint(c) for c in reg.children if c.kind == "prim"]
        if makran_id not in int_kids:
            continue

        rsa = next(find_all(reg, "REGION_SLOT_ARRAY"), None)
        if not rsa or not rsa.items:
            continue
        primary_slot = rsa.items[0][0]
        bb = next(find_all(primary_slot, "BUILDING_BASE"), None)
        if not bb or len(bb.children) <= 4:
            continue
        bk = bb.children[1].get_str(inner)
        orig = bb.children[4].get_str(inner) if bb.children[4].tag in (0x0E, 0x0F) else ""

        if orig == "att_fact_makran" and bk in SRC_TO_DST:
            new_bk = SRC_TO_DST[bk]
            n_changed = patch_queued_strings(primary_slot, inner)
            upgraded.append((rname, bk, new_bk, n_changed))
        elif orig == "att_fact_makran":
            print(f"  [SKIP] {rname:36s} already {bk}")
        else:
            skipped_foreign.append((rname, bk, orig))

    print(f"\n[MIGR] Upgraded {len(upgraded)} Gupta-built settlements (orig=att_fact_makran):")
    for rname, old_b, new_b, nch in upgraded:
        print(f"  + {rname:36s}: {old_b} -> {new_b} (nodes={nch})")

    print(f"\n[KEEP] Preserved {len(skipped_foreign)} conquered foreign settlements (Convert button intact):")
    for rname, bk, orig in skipped_foreign:
        print(f"  = {rname:36s}: {bk} (orig={orig})")

    # Also update Makran's Victory Conditions (outer & inner VICTORY_MISSION_OPTIONS + active CAMPAIGN_MISSION_MANAGER)
    # from disabled att_bld_eastern_sassanid_city_major_4 -> gupta_bld_city_major_4 so all 3 victories are completable!
    def replace_str_deep(node, esf_obj, old_s, new_s):
        cnt = 0
        if node.kind == "prim" and node.tag in (0x0E, 0x0F):
            if node.get_str(esf_obj) == old_s:
                node.set_ascii(esf_obj, new_s)
                cnt += 1
        for c in getattr(node, "children", []) or []:
            cnt += replace_str_deep(c, esf_obj, old_s, new_s)
        for it in getattr(node, "items", []) or []:
            for c in it:
                cnt += replace_str_deep(c, esf_obj, old_s, new_s)
        return cnt

    vmo_patched = 0
    for esf_obj in (outer, inner):
        pre = next(find_all(esf_obj.root, "CAMPAIGN_PREOPEN_MAP_INFO"), None)
        vmo = pre.child("VICTORY_MISSION_OPTIONS") if pre else None
        if vmo:
            for it in vmo.items:
                if it[0].get_str(esf_obj) == "att_fact_makran":
                    for nd in it[1:]:
                        vmo_patched += replace_str_deep(nd, esf_obj, "att_bld_eastern_sassanid_city_major_4", "gupta_bld_city_major_4")
    # Also patch Makran's active victory missions inside FACTION(att_fact_makran) -> CAMPAIGN_MISSION_MANAGER -> ALL_MISSIONS!
    for fa in find_all(inner.root, "FACTION_ARRAY"):
        for it in fa.items:
            fnode = it[0]
            if fnode.children[1].get_str(inner) == "att_fact_makran":
                for cmm in find_all(fnode, "CAMPAIGN_MISSION_MANAGER"):
                    vmo_patched += replace_str_deep(cmm, inner, "att_bld_eastern_sassanid_city_major_4", "gupta_bld_city_major_4")
    print(f"\n[VICT] Updated {vmo_patched} Makran victory objective refs (att_bld_eastern_sassanid_city_major_4 -> gupta_bld_city_major_4)")

    if not upgraded and vmo_patched == 0:
        print("\n[DONE] Nothing to change in save.")
        return

    new_inner = inner.to_bytes()
    print(f"\n[PACK] Recompressing inner ESF ({len(new_inner):,} B) with LZMA1 props={props.hex()}...")
    new_comp = E.compress_inner(new_inner, props)
    cd.children[0].raw = new_comp
    cdi.children[0].set_uint(len(new_inner))

    new_outer = outer.to_bytes()
    tmp_path = save_path + ".tmp"
    open(tmp_path, "wb").write(new_outer)

    # Full round-trip verification (exact same verifier used on startpos.esf!) before replacing target save
    v_outer = E.EsfFile.from_bytes(open(tmp_path, "rb").read())
    v_dec, _ = E.decompress_inner(v_outer)
    assert v_dec == new_inner, "Round-trip LZMA verification mismatch!"
    v_inner = E.EsfFile.from_bytes(v_dec)
    v_reg_arr = next(find_all(v_inner.root, "REGIONS_ARRAY"))
    v_map = {}
    for rit in v_reg_arr.items:
        reg = rit[0]
        rname = reg.children[1].get_str(v_inner)
        if any(rname == u[0] for u in upgraded):
            bb = next(find_all(next(find_all(reg, "REGION_SLOT_ARRAY")).items[0][0], "BUILDING_BASE"))
            v_map[rname] = (bb.children[1].get_str(v_inner), bb.children[4].get_str(v_inner))
    for rname, _, new_b, _ in upgraded:
        assert v_map[rname] == (new_b, "att_fact_makran"), f"Verification failed for {rname}: {v_map[rname]}"

    os.replace(tmp_path, save_path)
    print(f"[PASS] Verified lossless LZMA + ESF round-trip & updated {save_path} ({len(new_outer):,} B)!")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = os.path.join(SAVE_DIR, "Gupta Empire 404 AD Winter.save")
    migrate_save(target)
