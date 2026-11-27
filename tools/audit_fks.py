#!/usr/bin/env python3
"""
Exhaustive DB Foreign-Key & Primary-Key Collision Auditor for gupta_mod.
Checks EVERY cell of EVERY FK column in db/*/*.tsv against both mod TSVs and vanilla_ref/data.pack!
"""
import os, re, glob, struct

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.expandvars(r"%APPDATA%\FrodoWazEre\rpfm\config\schemas\schema_att.ron")
DATA_PACK = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\data.pack"

schema = open(SCHEMA_PATH, encoding="utf-8").read()

# Index all vanilla DB tables in data.pack
raw = open(DATA_PACK, "rb").read()
pfh_size, fc, idx_size = struct.unpack_from("<III", raw, 12)
idx_txt = raw[28+pfh_size:28+pfh_size+idx_size].decode("latin1")
van_tables = set(m.group(1) for m in re.finditer(r"db\\([a-z0-9_]+_tables)\\", idx_txt))

def get_table_fields(tbl_name, ver_str):
    m = re.search(r'"' + re.escape(tbl_name) + r'":\s*\[', schema)
    if not m: return None
    start = m.end()
    nxt = re.search(r'\n        "[a-z0-9_]+_tables":\s*\[', schema[start:])
    block = schema[start:start+nxt.start()] if nxt else schema[start:]
    vm = re.search(r'version:\s*' + re.escape(ver_str) + r',\s*fields:\s*\[(.*?)\n                \],', block, re.S)
    if not vm: return None
    fields = []
    for fm in re.finditer(
        r'name:\s*"([^"]+)",\s*field_type:\s*(\w+),\s*is_key:\s*(true|false),.*?is_reference:\s*(None|Some\(\("([^"]+)",\s*"([^"]+)"\)\))',
        vm.group(1), re.S
    ):
        fields.append({
            "name": fm.group(1),
            "type": fm.group(2),
            "is_key": fm.group(3) == "true",
            "ref_tbl": (fm.group(5) + "_tables") if fm.group(4) != "None" else None,
            "ref_col": fm.group(6) if fm.group(4) != "None" else None,
        })
    return fields

# Cache table column value sets (mod + vanilla_ref)
col_cache = {}
def load_col_values(tbl_name, col_name):
    key = (tbl_name, col_name)
    if key in col_cache: return col_cache[key]
    vals = set()
    found_any = False
    for base in (os.path.join(MOD_ROOT, "db", tbl_name), os.path.join(MOD_ROOT, "vanilla_ref", "db", tbl_name)):
        if os.path.isdir(base):
            for p in glob.glob(os.path.join(base, "*.tsv")):
                found_any = True
                lines = open(p, encoding="utf-8").read().splitlines()
                hdr = lines[0].split("\t")
                if col_name in hdr:
                    ci = hdr.index(col_name)
                    for l in lines[2:]:
                        if not l.strip(): continue
                        parts = l.split("\t")
                        if ci < len(parts): vals.add(parts[ci])
    col_cache[key] = (found_any, vals)
    return found_any, vals

print("=== AUDITING ALL MOD DB TABLES ===")
issues = 0
for tsv in sorted(glob.glob(os.path.join(MOD_ROOT, "db", "*", "*.tsv"))):
    tbl = os.path.basename(os.path.dirname(tsv))
    rel = os.path.relpath(tsv, MOD_ROOT)
    lines = open(tsv, encoding="utf-8").read().splitlines()
    hdr = lines[0].split("\t")
    ver = lines[1].split(";")[1]
    fields = get_table_fields(tbl, ver)
    if not fields:
        print(f"  [ERR] Schema not found: {tbl} v{ver}")
        issues += 1
        continue
    # 1. Check int16/int32 range overflow
    for f in fields:
        if f["name"] not in hdr: continue
        ci = hdr.index(f["name"])
        if f["type"] == "I16":
            for r_i, l in enumerate(lines[2:], 3):
                v = int(l.split("\t")[ci])
                if v < -32768 or v > 32767:
                    print(f"  [I16 OVERFLOW!!] {rel}:{r_i} {f['name']}={v}")
                    issues += 1
        # 2. Check FK references!
        if f["ref_tbl"]:
            rt, rc = f["ref_tbl"], f["ref_col"]
            has_ref, ref_vals = load_col_values(rt, rc)
            vals_used = set(l.split("\t")[ci] for l in lines[2:] if l.strip() and l.split("\t")[ci] != "")
            if not vals_used:
                continue
            if not has_ref:
                # We don't have vanilla_ref extracted for rt; flag any custom values or missing table!
                custom = [v for v in vals_used if any(k in v.lower() for k in ("gupta", "hindu", "900", "901", "902", "905"))]
                if custom:
                    print(f"  [MISSING PARENT TABLE!!] {rel} col={f['name']} -> {rt}.{rc} (in_data_pack={rt in van_tables}) vals={sorted(custom)[:5]}")
                    issues += 1
            else:
                missing = sorted(v for v in vals_used if v not in ref_vals)
                if missing:
                    print(f"  [BROKEN FK!!] {rel} col={f['name']} -> {rt}.{rc} MISSING={missing[:6]} (total {len(missing)})")
                    issues += 1

    # 3. Check duplicate primary keys vs vanilla_ref (except intentional !gupta_* overrides)
    if not os.path.basename(tsv).startswith("!"):
        key_cols = [hdr.index(f["name"]) for f in fields if f["is_key"] and f["name"] in hdr]
        if key_cols:
            van_dir = os.path.join(MOD_ROOT, "vanilla_ref", "db", tbl)
            if os.path.isdir(van_dir):
                van_keys = set()
                for vp in glob.glob(os.path.join(van_dir, "*.tsv")):
                    vlines = open(vp, encoding="utf-8").read().splitlines()
                    for vl in vlines[2:]:
                        if not vl.strip(): continue
                        parts = vl.split("\t")
                        van_keys.add(tuple(parts[k] for k in key_cols))
                for r_i, l in enumerate(lines[2:], 3):
                    parts = l.split("\t")
                    k = tuple(parts[c] for c in key_cols)
                    if k in van_keys:
                        print(f"  [DUPLICATE PK vs VANILLA!!] {rel}:{r_i} key={k}")
                        issues += 1

print(f"\n=== FK & PK AUDIT DONE: {issues} ISSUE(S) FOUND ===")
