import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esf_tool as E

mod_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(mod_root, "campaigns", "main_attila", "startpos.esf"), "rb").read()
outer = E.EsfFile.from_bytes(raw)
inner_raw, _ = E.decompress_inner(outer)
inner = E.EsfFile.from_bytes(inner_raw)

mu_lines = open(os.path.join(mod_root, "db", "main_units_tables", "gupta_main_units.tsv"), encoding="utf-8").read().splitlines()
unit_col = mu_lines[0].split("\t").index("unit")
main_units = set(l.split("\t")[unit_col] for l in mu_lines[2:] if l.strip())

def find_rec(node, target):
    if node.kind == "rec":
        if node.name == target: return node
        for c in node.children:
            r = find_rec(c, target)
            if r: return r
    elif node.kind == "rec_arr":
        if node.name == target: return node
        for it in node.items:
            for c in it:
                r = find_rec(c, target)
                if r: return r
    return None

world = find_rec(inner.root, "WORLD")
f_arr = find_rec(world, "FACTION_ARRAY")
k2f = {it[0].children[1].get_str(inner): it[0] for it in f_arr.items}
id2k = {it[0].children[0].get_uint(): it[0].children[1].get_str(inner) for it in f_arr.items}
mak = k2f["att_fact_makran"]
sas = k2f["att_fact_sassanid_empire"]

assert mak.child("CAMPAIGN_PLAYER_SETUP").children[3].get_bool() is True
assert mak.child("FACTION_RELIGION_MANAGER").children[0].get_str(inner) == "att_rel_hinduism"
assert mak.children[30].get_str(inner) == "att_gupta"
assert mak.children[34].get_uint() == 0
assert mak.child("CHARACTER_ARRAY").items[0][0].children[26].get_str(inner) == "gupta_ashvarohi"

bad_u = []
total_u = 0
armies = mak.child("ARMY_ARRAY").items
for ai, ait in enumerate(armies):
    ua = find_rec(ait[0], "UNITS_ARRAY")
    for uit in ua.items:
        uk = uit[0].child("UNIT_RECORD_KEY").children[0].get_str(inner)
        total_u += 1
        if uk not in main_units:
            bad_u.append((ai, uk))
assert len(bad_u) == 0, f"Invalid units in startpos: {bad_u}"

rm = world.child("REGION_MANAGER").child("REGIONS_ARRAY")
mak_regs = [it[0].children[1].get_str(inner) for it in rm.items if it[0].children[16].get_str(inner) == "att_fact_makran"]
assert set(mak_regs) == {"att_reg_makran_pura", "att_reg_makran_harmosia", "att_reg_makran_phra"}, f"Unexpected regions: {mak_regs}"

dra = mak.child("OLD_DIPLOMACY_MANAGER").child("DIPLOMACY_RELATIONSHIPS_ARRAY")
non_n = []
for dit in dra.items:
    tid = dit[0].get_uint(); r = dit[1]
    st = r.children[3].get_str(inner); tr = r.children[1].get_bool(); nap = r.children[19].get_bool()
    if st != "neutral" or tr or nap:
        non_n.append(f"{id2k[tid]}(st={st},trade={tr},nap={nap})")

# Verify symmetry on Sassanids -> Makran
dra_s = sas.child("OLD_DIPLOMACY_MANAGER").child("DIPLOMACY_RELATIONSHIPS_ARRAY")
mak_id = mak.children[0].get_uint()
for dit in dra_s.items:
    if dit[0].get_uint() == mak_id:
        r = dit[1]
        assert r.children[3].get_str(inner) == "neutral"
        assert r.children[1].get_bool() is False
        assert r.children[8].get_int() == 0

print("[PASS] startpos.esf cross-reference audit 100% CLEAN!")
print(f"  Playable=True | Religion=att_rel_hinduism | MilGroup=att_gupta | VassalMaster=0")
print(f"  Regions ({len(mak_regs)}): {mak_regs}")
print(f"  Forces: {len(armies)} armies, {total_u} Gupta units (0 invalid)")
print(f"  Diplomacy: {non_n}")
