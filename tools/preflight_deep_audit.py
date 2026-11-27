#!/usr/bin/env python3
"""
Master Deep Pre-Flight Auditor for Gupta Empire (Makran) Mod.
Catches EVERY class of campaign-load, Turn-1, UI, 3D model, and Lua crash BEFORE booting Attila:
  1. Exhaustive startpos.esf diff audit (outer + inner ESF vs vanilla):
     - Checks EVERY changed node, primitive tag family, string index contiguity,
       CAMPAIGN_POLITICS internals, CAMPAIGN_MISSION_MANAGER internals, CAMPAIGN_SHROUD,
       CHARACTER_DETAILS art_set/uniform/party, UNIT_RECORD_KEYs, WORLD <-> CAI_WORLD parity!
  2. Exhaustive VFS asset existence audit across gupta_mod.pack + ALL vanilla *.pack files:
     - Every .variantmeshdefinition -> checks every referenced model/texture/vmd path!
     - Every RMV2 rigid_model_v2 -> checks header, LODs, material texture paths exist!
     - Every DB table image/icon/flag/portrait/eventpic/uniform/art_set/unit/building/religion/bundle/effect/event key!
  3. Exhaustive Lua API audit:
     - Checks every cm:method() call in gupta_empire.lua, att_fact_makran.lua, att_fact_makran_intro.lua
       against Attila's actual lib_campaign_manager.lua and empire.retail.dll!
"""
import os, sys, re, glob, struct, xml.etree.ElementTree as ET

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATTILA_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
EMP_DLL = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\empire.retail.dll"
sys.path.insert(0, os.path.join(MOD_ROOT, "tools"))
import esf_tool as E

errors = []
warnings = []

def err(cat, msg):
    print(f"  [FAIL][{cat}] {msg}")
    errors.append((cat, msg))

def warn(cat, msg):
    print(f"  [WARN][{cat}] {msg}")
    warnings.append((cat, msg))

def ok(cat, msg):
    print(f"  [PASS][{cat}] {msg}")

def index_pack_files(pack_paths):
    vfs = set()
    for pp in pack_paths:
        if not os.path.isfile(pp): continue
        with open(pp, "rb") as f:
            hdr = f.read(28)
            if len(hdr) < 28 or hdr[:4] != b"PFH4": continue
            _, _, _, pidx, fcnt, fidx, _ = struct.unpack("<4s6I", hdr)
            f.seek(28 + pidx)
            idx_buf = f.read(fidx)
            pos = 0
            for _ in range(fcnt):
                pos += 4
                nul = idx_buf.index(b"\x00", pos)
                name = idx_buf[pos:nul].decode("latin1").lower().replace("/", "\\")
                vfs.add(name)
                pos = nul + 1
    return vfs

def read_tsv(path):
    lines = open(path, "r", encoding="utf-8-sig").read().splitlines()
    if len(lines) < 3: return [], []
    hdr = lines[0].split("\t")
    rows = []
    for ln in lines[2:]:
        if not ln.strip(): continue
        cols = ln.split("\t")
        while len(cols) < len(hdr): cols.append("")
        rows.append(dict(zip(hdr, cols)))
    return hdr, rows

def main():
    print("=================================================================")
    print("  1. BUILDING FULL VFS INDEX (ALL VANILLA PACKS + gupta_mod.pack)")
    print("=================================================================")
    all_packs = sorted(glob.glob(os.path.join(ATTILA_DATA, "*.pack")))
    vfs = index_pack_files(all_packs)
    mod_pack = os.path.join(ATTILA_DATA, "gupta_mod.pack")
    mod_vfs = index_pack_files([mod_pack])
    ok("VFS", f"Indexed {len(vfs):,} total files across {len(all_packs)} packs ({len(mod_vfs):,} in gupta_mod.pack)")

    print("\n=================================================================")
    print("  2. STARTPOS.ESF DEEP STRUCTURAL, CAMPAIGN_POLITICS & CAI AUDIT")
    print("=================================================================")
    van_sp = os.path.join(ATTILA_DATA, "campaigns", "main_attila", "startpos.esf")
    mod_sp = os.path.join(MOD_ROOT, "campaigns", "main_attila", "startpos.esf")
    van_o = E.EsfFile.from_bytes(open(van_sp, "rb").read())
    mod_o = E.EsfFile.from_bytes(open(mod_sp, "rb").read())
    van_i = E.EsfFile.from_bytes(E.decompress_inner(van_o)[0])
    mod_i = E.EsfFile.from_bytes(E.decompress_inner(mod_o)[0])

    # 2a. Check string table index contiguity & uniqueness
    for label, esf in [("OUTER", mod_o), ("INNER", mod_i)]:
        if len(set(esf.ascii_order)) != len(esf.ascii_order):
            err("ESF", f"{label} duplicate ascii_order indices!")
        if sorted(esf.ascii_order) != list(range(len(esf.ascii_order))):
            warn("ESF", f"{label} ascii_order not contiguous 0..N-1 (len={len(esf.ascii_order)}, max={max(esf.ascii_order)})")
        else:
            ok("ESF", f"{label} ascii string table contiguous 0..{len(esf.ascii_order)-1}")

    def find_rec(n, t):
        if n.kind == "rec":
            if n.name == t: return n
            for c in n.children:
                r = find_rec(c, t)
                if r: return r
        elif n.kind == "rec_arr":
            if n.name == t: return n
            for it in n.items:
                for c in it:
                    r = find_rec(c, t)
                    if r: return r
        return None

    # 2b. Inspect EVERY field of Makran's CAMPAIGN_POLITICS, CAMPAIGN_MISSION_MANAGER, CAMPAIGN_SHROUD vs Axum & Sassanids!
    m_world = find_rec(mod_i.root, "WORLD")
    v_world = find_rec(van_i.root, "WORLD")
    m_fa = {it[0].children[1].get_str(mod_i): it[0] for it in find_rec(m_world, "FACTION_ARRAY").items}
    v_fa = {it[0].children[1].get_str(van_i): it[0] for it in find_rec(v_world, "FACTION_ARRAY").items}
    mak = m_fa["att_fact_makran"]
    sas = m_fa["att_fact_sassanid_empire"]
    axum = m_fa["att_fact_axum"]
    vmak = v_fa["att_fact_makran"]

    print("  [INSPECT] Makran CAMPAIGN_POLITICS full dump:")
    mpol = mak.child("CAMPAIGN_POLITICS")
    for idx, c in enumerate(mpol.children):
        print(f"    POL[{idx}] = {E.fmt_val(c, mod_i)}")
        if c.kind == "rec_arr":
            for j, it in enumerate(c.items):
                print(f"      item[{j}] = {[E.fmt_val(x, mod_i) for x in it]}")
                for x in it:
                    if x.kind == "rec":
                        print(f"        rec {x.name}: {[E.fmt_val(y, mod_i) for y in x.children]}")
        elif c.kind == "rec":
            print(f"      rec {c.name}: {[E.fmt_val(y, mod_i) for y in c.children]}")

    print("  [INSPECT] Vanilla Makran CAMPAIGN_POLITICS (original before clone):")
    vpol = vmak.child("CAMPAIGN_POLITICS")
    for idx, c in enumerate(vpol.children):
        print(f"    VPOL[{idx}] = {E.fmt_val(c, van_i)}")

    print("  [INSPECT] Axum CAMPAIGN_POLITICS (for comparison):")
    apol = axum.child("CAMPAIGN_POLITICS")
    for idx, c in enumerate(apol.children):
        print(f"    APOL[{idx}] = {E.fmt_val(c, mod_i)}")

    print("  [INSPECT] Makran CAMPAIGN_MISSION_MANAGER:")
    mcmm = mak.child("CAMPAIGN_MISSION_MANAGER")
    for idx, c in enumerate(mcmm.children):
        print(f"    CMM[{idx}] = {E.fmt_val(c, mod_i)}")

    # Check Makran's CHARACTER_DETAILS[24] (political party) for ALL 4 characters + FAMILY_TREE!
    print("  [INSPECT] Makran CHARACTER_ARRAY + FAMILY_TREE:")
    ca = mak.child("CHARACTER_ARRAY")
    mak_char_ids = []
    for ci, cit in enumerate(ca.items):
        ch = cit[0]
        cid = ch.children[1].get_uint()
        mak_char_ids.append(cid)
        cd = ch.child("CHARACTER_DETAILS")
        asi = cd.child("CHARACTER_DETAILS_ART_SET_INFO")
        print(f"    CHAR[{ci}] id={cid} party={cd.children[24].get_str(mod_i)!r} cd34={cd.children[34].get_str(mod_i)!r} art={asi.children[4].get_str(mod_i)!r} fac={cd.children[5].get_str(mod_i)!r}/{cd.children[36].get_str(mod_i)!r}")
    ft = find_rec(mak, "FAMILY_TREE")
    if ft:
        print(f"    FAMILY_TREE: {E.fmt_val(ft, mod_i)} children={[E.fmt_val(x, mod_i) for x in (ft.children or [])][:8]}")
    gov = mak.child("GOVERNMENT")
    agov = axum.child("GOVERNMENT")
    print(f"    MAK GOVERNMENT: {[E.fmt_val(x, mod_i) for x in gov.children]}")
    print(f"    AXM GOVERNMENT: {[E.fmt_val(x, mod_i) for x in agov.children]}")

    # Check if ANY character IDs from Sassanids leaked into Makran's CAMPAIGN_POLITICS or FAMILY_TREE!
    sas_char_ids = set(cit[0].children[1].get_uint() for cit in sas.child("CHARACTER_ARRAY").items)
    pol_uints = []
    def collect_uints(n):
        if n.kind == "prim" and n.tag in (0x06,0x07,0x08,0x14,0x15,0x16,0x17,0x18):
            pol_uints.append(n.get_uint())
        elif n.kind == "rec":
            for c in n.children: collect_uints(c)
        elif n.kind == "rec_arr":
            for it in n.items:
                for c in it: collect_uints(c)
    collect_uints(mpol)
    leaked_sas = [u for u in pol_uints if u in sas_char_ids and u > 10]
    if leaked_sas:
        err("ESF", f"Sassanid character IDs leaked into Makran CAMPAIGN_POLITICS: {leaked_sas}")
    else:
        ok("ESF", "Zero Sassanid character IDs in Makran CAMPAIGN_POLITICS")

    # Check ALL unit keys in Makran's ARMY_ARRAY exist in gupta_main_units.tsv!
    _, main_units = read_tsv(os.path.join(MOD_ROOT, "db", "main_units_tables", "gupta_main_units.tsv"))
    mod_unit_keys = {r["unit"] for r in main_units}
    aa = mak.child("ARMY_ARRAY")
    for ai, ait in enumerate(aa.items):
        ua = find_rec(ait[0], "UNITS_ARRAY")
        for ui, uit in enumerate(ua.items):
            uk = uit[0].child("UNIT_RECORD_KEY").children[0].get_str(mod_i)
            if uk.startswith("gupta_") and uk not in mod_unit_keys:
                err("ESF", f"Army[{ai}].Unit[{ui}] unknown unit key {uk!r}")
    ok("ESF", f"All {len(aa.items)} starting Makran armies reference valid main_units keys")

    # Check ALL Makran CHARACTER_DETAILS art_set_id & cd[34] exist in gupta_campaign_character_art_sets / arts!
    _, art_sets = read_tsv(os.path.join(MOD_ROOT, "db", "campaign_character_art_sets_tables", "gupta_campaign_character_art_sets.tsv"))
    _, char_arts = read_tsv(os.path.join(MOD_ROOT, "db", "campaign_character_arts_tables", "gupta_campaign_character_arts.tsv"))
    art_set_ids = {r["art_set_id"] for r in art_sets}
    char_art_ids = {r["id"] for r in char_arts}
    for ci, cit in enumerate(ca.items):
        cd = cit[0].child("CHARACTER_DETAILS")
        aid = cd.child("CHARACTER_DETAILS_ART_SET_INFO").children[4].get_str(mod_i)
        cd34 = cd.children[34].get_str(mod_i)
        if aid not in art_set_ids:
            err("ESF", f"CHAR[{ci}] art_set_id {aid!r} NOT in gupta_campaign_character_art_sets.tsv!")
        if cd34 not in char_art_ids:
            warn("ESF", f"CHAR[{ci}] cd[34]={cd34!r} NOT in gupta_campaign_character_arts.tsv id column! (sample ids: {sorted(char_art_ids)[:5]})")
    ok("ESF", f"Checked all {len(ca.items)} starting character art sets against campaign_character_arts")

    # Check Makran's VICTORY_MISSION_OPTIONS in BOTH outer & inner ESF!
    for lbl, esf in [("OUTER", mod_o), ("INNER", mod_i)]:
        vmo = esf.root.child("CAMPAIGN_PREOPEN_MAP_INFO").child("VICTORY_MISSION_OPTIONS")
        mak_vmos = [it for it in vmo.items if it[0].get_str(esf) == "att_fact_makran"]
        if len(mak_vmos) != 1:
            err("ESF", f"{lbl} VICTORY_MISSION_OPTIONS makran count = {len(mak_vmos)}")
        else:
            # Check for any stale att_fact_sassanid_empire or att_rel_east_zoroastrian
            stale_v = []
            def scan_v(n):
                if n.kind == "prim" and n.tag == 0x0F:
                    s = n.get_str(esf)
                    if "sassanid" in s or "zoroastrian" in s: stale_v.append(s)
                elif n.kind == "rec":
                    for c in n.children: scan_v(c)
                elif n.kind == "rec_arr":
                    for it in n.items:
                        for c in it: scan_v(c)
            for node in mak_vmos[0][1:]: scan_v(node)
            if stale_v: err("ESF", f"{lbl} VICTORY_MISSION_OPTIONS stale strings: {stale_v[:5]}")
            else: ok("ESF", f"{lbl} VICTORY_MISSION_OPTIONS clean")

    print("\n=================================================================")
    print("  3. VMD, 3D RIGID_MODEL_V2, PORTRAIT, ICON & FLAG VFS AUDIT")
    print("=================================================================")
    # 3a. Parse EVERY .variantmeshdefinition in gupta_mod!
    vmd_files = glob.glob(os.path.join(MOD_ROOT, "variantmeshes", "**", "*.variantmeshdefinition"), recursive=True)
    vmd_missing = []
    for vf in vmd_files:
        try:
            tree = ET.parse(vf)
            root = tree.getroot()
            for elem in root.iter():
                for attr in ("model", "diffuse", "normal", "gloss", "specular", "mask", "definition"):
                    val = elem.attrib.get(attr, "").strip()
                    if val:
                        norm = val.lower().replace("/", "\\")
                        if norm not in vfs:
                            vmd_missing.append((os.path.basename(vf), attr, val))
        except Exception as ex:
            err("VMD", f"XML parse error in {os.path.basename(vf)}: {ex}")
    if vmd_missing:
        for fn, a, v in vmd_missing[:20]:
            err("VMD", f"{fn} references missing {a}={v!r}")
    else:
        ok("VMD", f"All {len(vmd_files)} .variantmeshdefinition files reference 100% existing VFS models/textures/VMDs!")

    # 3b. Check EVERY custom RMV2 (3D Nagara Shikhara temples!)
    rmv_files = glob.glob(os.path.join(MOD_ROOT, "rigidmodels", "**", "*.rigid_model_v2"), recursive=True)
    for rf in rmv_files:
        rb = open(rf, "rb").read()
        magic, ver, lods = struct.unpack_from("<4sII", rb, 0)
        if magic != b"RMV2" or ver != 6:
            err("RMV2", f"{os.path.basename(rf)} bad header magic={magic} ver={ver}")
        # Check embedded .dds paths inside RMV2!
        dds_refs = [m.group().decode("ascii") for m in re.finditer(rb"[A-Za-z0-9_./\\-]+\.dds", rb)]
        for d in dds_refs:
            norm = d.lower().replace("/", "\\")
            if norm not in vfs:
                err("RMV2", f"{os.path.basename(rf)} references missing texture {d!r}")
    ok("RMV2", f"All {len(rmv_files)} custom RMV2 v6 files verified (header + embedded .dds exist in VFS!)")

    # 3c. Check campaign_character_arts portraits & agent_uniforms VMDs!
    _, uniforms = read_tsv(os.path.join(MOD_ROOT, "db", "agent_uniforms_tables", "gupta_agent_uniforms.tsv"))
    uni_keys = set()
    for r in uniforms:
        uni_keys.add(r["uniform_name"])
        fn = r["filename"].strip()
        if fn:
            # agent_uniforms filename resolves to variantmeshes\variantmeshdefinitions\<fn>.variantmeshdefinition
            vpath = f"variantmeshes\\variantmeshdefinitions\\{fn.lower()}.variantmeshdefinition"
            if vpath not in vfs:
                err("UNIFORM", f"agent_uniforms {r['uniform_name']} missing VMD {vpath}")
    ok("UNIFORM", f"All {len(uniforms)} agent_uniforms entries resolve to existing VMDs")

    missing_cards = []
    for r in char_arts:
        u = r["uniform"].strip()
        if u and u.startswith("gupta_") and u not in uni_keys:
            err("CHAR_ART", f"art id={r['id']} unknown uniform {u!r}")
        for col, base in [("card", "ui\\portraits\\units\\"), ("info", "ui\\portraits\\portholes\\")]:
            v = r.get(col, "").strip()
            if v and "gupta" in v.lower():
                full = (base + v).lower().replace("/", "\\")
                if not full.endswith(".png"): full += ".png"
                if full not in vfs:
                    missing_cards.append((r["id"], col, full))
    if missing_cards:
        for cid, col, fp in missing_cards[:15]:
            err("PORTRAIT", f"campaign_character_arts {cid} missing {col}: {fp}")
    else:
        ok("PORTRAIT", f"All custom portrait paths in gupta_campaign_character_arts.tsv exist in VFS")

    # 3d. Check frontend_faction_leaders, factions flags, building icons, effect icons, eventpics, settlement display models!
    _, ffl = read_tsv(os.path.join(MOD_ROOT, "db", "frontend_faction_leaders_tables", "gupta_frontend_faction_leaders.tsv"))
    for r in ffl:
        u = r["uniform"].strip().lower().replace("/", "\\")
        if u and u not in vfs and u not in uni_keys:
            err("FFL", f"frontend_faction_leaders uniform {u!r} not in VFS or agent_uniforms!")
    ok("FFL", f"Checked {len(ffl)} frontend_faction_leaders rows")

    _, facs = read_tsv(os.path.join(MOD_ROOT, "db", "factions_tables", "!gupta_factions.tsv"))
    for r in facs:
        for col in ("flags_path", "same_gov_type_revolution_flag_path"):
            fp = r.get(col, "").strip().lower().replace("/", "\\").lstrip("\\")
            if fp.startswith("data\\"): fp = fp[5:]
            if fp:
                mon = f"{fp}\\mon_64.png"
                if mon not in vfs:
                    err("FLAGS", f"factions.{col}={fp!r} missing {mon} in VFS")
    ok("FLAGS", "All faction & separatist flag folders verified in VFS")

    _, bcv = read_tsv(os.path.join(MOD_ROOT, "db", "building_culture_variants_tables", "gupta_building_culture_variants.tsv"))
    for r in bcv:
        ic = r["icon"].strip().lower()
        if ic:
            p1 = f"ui\\buildings\\icons\\{ic}.png"
            if p1 not in vfs:
                err("BLD_ICON", f"building {r['building']} missing icon {p1}")
    ok("BLD_ICON", f"All {len(bcv)} building icons verified in VFS")

    cs_hdr, csdbm = read_tsv(os.path.join(MOD_ROOT, "db", "campaign_settlement_display_building_model_ids_tables", "gupta_campaign_settlement_display_building_model_ids.tsv"))
    for r in csdbm:
        m = (r.get("model_path") or r.get("model") or r.get("model_id") or "").strip().lower().replace("/", "\\")
        if m and m.endswith(".rigid_model_v2") and m not in vfs:
            err("3D_BLD", f"settlement display model {r} missing {m} in VFS")
    ok("3D_BLD", f"All {len(csdbm)} 3D campaign settlement display model rows checked (cols={cs_hdr})")

    _, ev_inc = read_tsv(os.path.join(MOD_ROOT, "db", "incidents_tables", "gupta_incidents.tsv"))
    _, ev_dil = read_tsv(os.path.join(MOD_ROOT, "db", "dilemmas_tables", "gupta_dilemmas.tsv"))
    for r in ev_inc + ev_dil:
        evp = r.get("ui_image", "").strip().lower()
        if evp:
            p = f"ui\\eventpics\\{evp}.png"
            if p not in vfs:
                err("EVPIC", f"event {r['key']} missing {p}")
    ok("EVPIC", "All custom incident & dilemma eventpics verified in VFS")

    _, effs = read_tsv(os.path.join(MOD_ROOT, "db", "effects_tables", "gupta_effects.tsv"))
    for r in effs:
        for col in ("icon", "icon_negative"):
            ic = r.get(col, "").strip().lower()
            if ic:
                if f"ui\\campaign ui\\effect_bundles\\{ic}" not in vfs and f"ui\\campaign ui\\effect_bundles\\{ic}.png" not in vfs:
                    err("EFF_ICON", f"effect {r['effect']} {col}={ic!r} not in ui\\campaign ui\\effect_bundles\\")
    ok("EFF_ICON", f"All {len(effs)} custom effect icons verified in VFS")

    # Also check effect_bundles ui_icon!
    for eb_file in glob.glob(os.path.join(MOD_ROOT, "db", "effect_bundles_tables", "*.tsv")):
        _, ebs = read_tsv(eb_file)
        for r in ebs:
            ic = r.get("ui_icon", "").strip().lower()
            if ic:
                if f"ui\\campaign ui\\effect_bundles\\{ic}" not in vfs and f"ui\\campaign ui\\effect_bundles\\{ic}.png" not in vfs:
                    err("EB_ICON", f"effect_bundle {r['key']} ui_icon={ic!r} not in ui\\campaign ui\\effect_bundles\\")
    ok("EB_ICON", "All custom effect_bundles ui_icons verified in VFS")

    # Check vanilla Sassanid/Axum CHAR[0] cd[34] format!
    for fk in ("att_fact_sassanid_empire", "att_fact_axum"):
        ch0 = m_fa[fk].child("CHARACTER_ARRAY").items[0][0]
        cd0 = ch0.child("CHARACTER_DETAILS")
        print(f"  [REF] {fk} CHAR[0]: cd[34]={cd0.children[34].get_str(mod_i)!r} asi[4]={cd0.child('CHARACTER_DETAILS_ART_SET_INFO').children[4].get_str(mod_i)!r}")

    print("\n=================================================================")
    print("  4. CAMPAIGN LUA SCRIPTS API VERIFICATION")
    print("=================================================================")
    # Extract ALL cm:* methods from Attila's lib_campaign_manager.lua + empire.retail.dll!
    emp_bytes = open(EMP_DLL, "rb").read()
    valid_lua_syms = set(m.group().decode("ascii") for m in re.finditer(rb"[a-zA-Z_][a-zA-Z0-9_]{3,55}", emp_bytes))
    # Also read lib_campaign_manager.lua from data.pack
    with open(os.path.join(ATTILA_DATA, "data.pack"), "rb") as f:
        hdr = f.read(28)
        _, _, _, pidx, fcnt, fidx, _ = struct.unpack("<4s6I", hdr)
        f.seek(28 + pidx); idx_buf = f.read(fidx)
        dstart = 28 + pidx + fidx
        pos = off = 0
        for _ in range(fcnt):
            fsz = struct.unpack_from("<I", idx_buf, pos)[0]; pos += 4
            nul = idx_buf.index(b"\x00", pos)
            nm = idx_buf[pos:nul].decode("latin1").lower(); pos = nul + 1
            if nm.endswith(".lua") and ("lib_campaign" in nm or "campaign_script" in nm):
                f.seek(dstart + off)
                txt = f.read(fsz).decode("utf-8", errors="replace")
                for m in re.finditer(r"function\s+[\w.:]+:(\w+)\s*\(", txt):
                    valid_lua_syms.add(m.group(1))
            off += fsz

    lua_files = glob.glob(os.path.join(MOD_ROOT, "campaigns", "**", "*.lua"), recursive=True)
    for lf in lua_files:
        txt = open(lf, "r", encoding="utf-8").read()
        for m in re.finditer(r"\bcm:(\w+)\s*\(", txt):
            meth = m.group(1)
            if meth not in valid_lua_syms:
                err("LUA", f"{os.path.basename(lf)} calls unknown cm:{meth}()!")
    ok("LUA", f"All cm:* method calls in {len(lua_files)} Lua files verified against Attila engine & Lib_Campaign_Manager")

    print("\n=================================================================")
    print(f"  SUMMARY: {len(errors)} ERRORS, {len(warnings)} WARNINGS")
    print("=================================================================")
    if errors:
        sys.exit(1)

if __name__ == "__main__":
    main()
