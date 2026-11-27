#!/usr/bin/env python3
"""Compare every compiled DB table's binary header in gupta_mod.pack against vanilla data.pack,
and check for any non-ASCII chars in DB TSVs."""
import os, struct, glob

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read_pack_entries(pack_path):
    raw = open(pack_path, "rb").read()
    pfh_size, fc, idx_size = struct.unpack_from("<III", raw, 12)
    pos = 28 + pfh_size
    data_off = pos + idx_size
    entries = {}
    for _ in range(fc):
        sz, = struct.unpack_from("<I", raw, pos); pos += 4
        z = raw.index(b"\x00", pos)
        name = raw[pos:z].decode("utf-8", "replace")
        pos = z + 1
        entries[name.lower()] = raw[data_off:data_off+sz]
        data_off += sz
    return entries

van = read_pack_entries(r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\data.pack")
mod = read_pack_entries(r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data\gupta_mod.pack")

def parse_hdr(b):
    p = 0
    has_guid = False; has_ver = False; ver = None
    if b[p:p+4] == b"\xfd\xfe\xfc\xff":
        has_guid = True; p += 4
        glen, = struct.unpack_from("<H", b, p); p += 2 + glen*2
    if b[p:p+4] == b"\xfc\xfd\xfe\xff":
        has_ver = True; p += 4
        ver, = struct.unpack_from("<i", b, p); p += 4
    flag = b[p]; cnt, = struct.unpack_from("<I", b, p+1)
    return (has_guid, has_ver, ver, flag, cnt, p+5)

print("=== 1. DB Binary Header Comparison (Vanilla data.pack vs gupta_mod.pack) ===")
hdr_mismatches = 0
for mp, mb in sorted(mod.items()):
    if not mp.startswith("db\\"): continue
    tbl = mp.split("\\")[1]
    vkeys = [k for k in van if k.startswith(f"db\\{tbl}\\")]
    if not vkeys:
        print(f"  [NO VANILLA] {mp}"); continue
    vb = van[vkeys[0]]
    vh = parse_hdr(vb); mh = parse_hdr(mb)
    if (vh[0], vh[1], vh[2], vh[3]) != (mh[0], mh[1], mh[2], mh[3]):
        hdr_mismatches += 1
        print(f"  [HEADER MISMATCH!!] {mp}:\n    VAN(guid={vh[0]},hasVer={vh[1]},ver={vh[2]},flag={vh[3]})\n    MOD(guid={mh[0]},hasVer={mh[1]},ver={mh[2]},flag={mh[3]})")
print(f"Total binary header mismatches: {hdr_mismatches}")

print("\n=== 2. Check Non-ASCII Characters in DB TSVs ===")
for p in sorted(glob.glob(os.path.join(MOD_ROOT, "db", "*", "*.tsv"))):
    txt = open(p, encoding="utf-8").read()
    non_asc = sorted(set(ch for ch in txt if ord(ch) > 127))
    if non_asc:
        print(f"  [NON-ASCII] {os.path.relpath(p, MOD_ROOT)}: {[hex(ord(c)) for c in non_asc]}")
