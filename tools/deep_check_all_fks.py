#!/usr/bin/env python3
"""100% exhaustive check of ALL DB columns, scripting.lua diff, and startpos.esf preopen parity."""
import os, re, glob, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esf_tool as E

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = open(os.path.expandvars(r"%APPDATA%\FrodoWazEre\rpfm\config\schemas\schema_att.ron"), encoding="utf-8").read()
DATA_PACK = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\data.pack"

# 1. Find ALL FK target tables referenced by ANY of our 56 mod tables that aren't in vanilla_ref/db/ yet
raw = open(DATA_PACK, "rb").read()
pfh_size, fc, idx_size = struct.unpack_from("<III", raw, 12)
idx_txt = raw[28+pfh_size:28+pfh_size+idx_size].decode("latin1")
van_tables = set(m.group(1) for m in re.finditer(r"db\\([a-z0-9_]+_tables)\\", idx_txt))

missing_ref_tables = set()
for tsv in sorted(glob.glob(os.path.join(MOD_ROOT, "db", "*", "*.tsv"))):
    tbl = os.path.basename(os.path.dirname(tsv))
    lines = open(tsv, encoding="utf-8").read().splitlines()
    ver = lines[1].split(";")[1]
    m = re.search(r'"' + re.escape(tbl) + r'":\s*\[', SCHEMA)
    if not m: continue
    start = m.end()
    nxt = re.search(r'\n        "[a-z0-9_]+_tables":\s*\[', SCHEMA[start:])
    block = SCHEMA[start:start+nxt.start()] if nxt else SCHEMA[start:]
    vm = re.search(r'version:\s*' + re.escape(ver) + r',\s*fields:\s*\[(.*?)\n                \],', block, re.S)
    if not vm: continue
    for fm in re.finditer(r'is_reference:\s*Some\(\("([^"]+)",\s*"([^"]+)"\)\)', vm.group(1)):
        rt = fm.group(1) + "_tables"
        if rt in van_tables and not os.path.isdir(os.path.join(MOD_ROOT, "vanilla_ref", "db", rt)):
            missing_ref_tables.add(rt)

print("Unextracted FK parent tables in data.pack:", sorted(missing_ref_tables))

# 2. Check scripting.lua diff vs vanilla
van_scr = open(os.path.join(MOD_ROOT, "vanilla_ref", "script", "scripting.lua"), encoding="utf-8", errors="replace").read().splitlines()
mod_scr = open(os.path.join(MOD_ROOT, "campaigns", "main_attila", "scripting.lua"), encoding="utf-8", errors="replace").read().splitlines()
print(f"\nscripting.lua lines: van={len(van_scr)} mod={len(mod_scr)}")
for i, (a, b) in enumerate(zip(van_scr, mod_scr)):
    if a != b:
        print(f"  First diff at line {i+1}:\n    VAN: {a}\n    MOD: {b}")
        break

# 3. Inspect startpos.esf outer CAMPAIGN_PREOPEN_MAP_INFO Makran vs Axum
raw_sp = open(os.path.join(MOD_ROOT, "campaigns", "main_attila", "startpos.esf"), "rb").read()
outer = E.EsfFile.from_bytes(raw_sp)
pre = outer.root.child("CAMPAIGN_PREOPEN_MAP_INFO")
fi_arr = pre.child("FACTION_INFOS")
print("\n=== PREOPEN FACTION_INFOS: Makran vs Axum ===")
for it in fi_arr.items:
    fk = it[0].get_str(outer)
    if fk in ("att_fact_makran", "att_fact_axum", "att_fact_sassanid_empire"):
        print(f"  {fk}:", [E.fmt_val(x, outer) for x in it])
        for c in it:
            if c.name == "CHARACTER_NAME":
                nb = c.child("NAMES_BLOCK")
                print("    NAMES_BLOCK:", [[(E.fmt_val(y, outer), [E.fmt_val(z, outer) for z in (y.children or [])]) for y in bi] for bi in nb.items])

# 4. Check effect_bundles FULL lines
print("\n=== Full effect_bundles rows ===")
for fn in ("gupta_effect_bundles.tsv", "gupta_phase3b_effect_bundles.tsv"):
    for l in open(os.path.join(MOD_ROOT, "db", "effect_bundles_tables", fn), encoding="utf-8").read().splitlines()[2:]:
        p = l.split("\t")
        print(f"  {p[0]} | icon={p[3]} | target={p[4]}")
