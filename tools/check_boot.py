import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esf_tool as E

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

print("=== 1. Check campaign_religious_relations & diplomatic_relations_religion composite keys ===")
for path, cols in [
    ("db/campaign_religious_relations_tables/gupta_campaign_religious_relations.tsv", (1, 4, 5)),
    ("db/diplomatic_relations_religion_tables/gupta_diplomatic_relations_religion.tsv", (0, 2, 3)),
]:
    lines = open(os.path.join(MOD_ROOT, path), encoding="utf-8").read().splitlines()[2:]
    seen = set(); dups = []
    for l in lines:
        p = l.split("\t")
        k = tuple(p[c] for c in cols)
        if k in seen: dups.append(k)
        seen.add(k)
    print(f"  {os.path.basename(path)}: {len(lines)} rows, dups={len(dups)} {dups[:3]}")

print("\n=== 2. Check ALL main_attila rows in vanilla ministerial_positions_culture_details.tsv ===")
mp = open(os.path.join(MOD_ROOT, "vanilla_ref", "db", "ministerial_positions_culture_details_tables", "ministerial_positions_culture_details.tsv"), encoding="utf-8").read().splitlines()
for l in mp[2:]:
    p = l.split("\t")
    if p[6] == "" and (p[1] != "" or "sands" in l or "eastern" in l):
        print(" ", l)

print("\n=== 3. Check Makran vs Sassanid ALL 100 children in startpos.esf ===")
raw = open(os.path.join(MOD_ROOT, "campaigns", "main_attila", "startpos.esf"), "rb").read()
outer = E.EsfFile.from_bytes(raw)
inner_raw, _ = E.decompress_inner(outer)
inner = E.EsfFile.from_bytes(inner_raw)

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

f_arr = find_rec(inner.root, "FACTION_ARRAY")
k2f = {it[0].children[1].get_str(inner): it[0] for it in f_arr.items}
mak = k2f["att_fact_makran"]; sas = k2f["att_fact_sassanid_empire"]

def cat(n):
    if n.kind in ("rec", "rec_arr"): return (n.kind, n.name)
    if n.kind == "arr": return ("arr", hex(n.tag))
    if n.tag in (0x01, 0x12, 0x13): return ("bool",)
    if n.tag in (0x06, 0x07, 0x08, 0x14, 0x15, 0x16, 0x17, 0x18): return ("uint",)
    if n.tag in (0x04, 0x19, 0x1A, 0x1B, 0x1C): return ("int",)
    return (hex(n.tag),)

diffs = 0
for i in range(max(len(mak.children), len(sas.children))):
    mc = mak.children[i]; sc = sas.children[i]
    if cat(mc) != cat(sc):
        diffs += 1
        print(f"  [CHILD DIFF at {i}] mak={cat(mc)} vs sas={cat(sc)}")
print(f"Total FACTION child type mismatches (Makran vs Sassanid): {diffs}")
