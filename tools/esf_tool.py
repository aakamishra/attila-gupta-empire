#!/usr/bin/env python3
"""
Lossless CA ABCA ESF Parser, Round-Trip Verifier, Inspector & Patcher
for Total War: Attila campaigns/main_attila/startpos.esf.
"""
import sys, struct, lzma

def read_varint(buf, pos):
    val = 0
    nbytes = 0
    while True:
        b = buf[pos]; pos += 1; nbytes += 1
        val = (val << 7) | (b & 0x7F)
        if not (b & 0x80):
            return val, pos, nbytes

def write_varint(val, min_bytes=1):
    chunks = []
    v = val
    while True:
        chunks.append(v & 0x7F)
        v >>= 7
        if v == 0:
            break
    while len(chunks) < min_bytes:
        chunks.append(0)
    chunks.reverse()
    out = bytearray()
    for i, c in enumerate(chunks):
        out.append(c | (0x80 if i < len(chunks) - 1 else 0))
    return bytes(out)

# Fixed-size primitive byte lengths
PRIM_FIXED = {
    0x01: 1,   # Bool
    0x02: 1,   # SByte
    0x03: 2,   # Int16
    0x04: 4,   # Int32
    0x05: 8,   # Int64
    0x06: 1,   # Byte
    0x07: 2,   # UInt16
    0x08: 4,   # UInt32
    0x09: 8,   # UInt64
    0x0A: 4,   # Float32
    0x0B: 8,   # Float64
    0x0C: 8,   # Coord2D
    0x0D: 12,  # Coord3D
    0x0E: 4,   # UTF16 string index (u32)
    0x0F: 4,   # ASCII string index (u32)
    0x10: 2,   # Angle (i16)
    0x12: 0,   # Bool true
    0x13: 0,   # Bool false
    0x14: 0,   # UInt32 = 0
    0x15: 0,   # UInt32 = 1
    0x16: 1,   # UInt32 (1 byte)
    0x17: 2,   # UInt32 (2 bytes)
    0x18: 3,   # UInt32 (3 bytes)
    0x19: 0,   # Int32 = 0
    0x1A: 1,   # Int32 (1 byte)
    0x1B: 2,   # Int32 (2 bytes)
    0x1C: 3,   # Int32 (3 bytes)
    0x1D: 0,   # Float32 = 0.0
    0x21: 4,   # Unknown/Flags u32?
    0x22: 1,
    0x23: 2,
    0x24: 4,
    0x25: 8,
    0x26: 1,   # Bool/flag?
}

class EsfNode:
    __slots__ = ('kind', 'tag', 'name', 'version', 'is_long', 'size_min_bytes',
                 'count_min_bytes', 'item_min_bytes', 'raw', 'children', 'items')
    def __init__(self, kind, tag=0, name=None, version=0, is_long=False,
                 size_min_bytes=1, count_min_bytes=1, item_min_bytes=None,
                 raw=b'', children=None, items=None):
        self.kind = kind              # 'prim', 'arr', 'rec', 'rec_arr'
        self.tag = tag
        self.name = name
        self.version = version
        self.is_long = is_long
        self.size_min_bytes = size_min_bytes
        self.count_min_bytes = count_min_bytes
        self.item_min_bytes = item_min_bytes
        self.raw = raw
        self.children = children
        self.items = items

    def get_bool(self):
        if self.tag == 0x12: return True
        if self.tag == 0x13: return False
        if self.tag == 0x01: return self.raw[0] != 0
        raise ValueError(f"Not bool tag 0x{self.tag:02X}")

    def set_bool(self, v: bool):
        if self.tag in (0x12, 0x13):
            self.tag = 0x12 if v else 0x13
            self.raw = b''
        elif self.tag == 0x01:
            self.raw = b'\x01' if v else b'\x00'
        else:
            self.tag = 0x12 if v else 0x13
            self.raw = b''

    def get_uint(self):
        if self.tag == 0x14: return 0
        if self.tag == 0x15: return 1
        if self.tag == 0x16: return self.raw[0]
        if self.tag == 0x17: return struct.unpack('<H', self.raw)[0]
        if self.tag == 0x18: return self.raw[0] | (self.raw[1]<<8) | (self.raw[2]<<16)
        if self.tag == 0x08: return struct.unpack('<I', self.raw)[0]
        if self.tag == 0x07: return struct.unpack('<H', self.raw)[0]
        if self.tag == 0x06: return self.raw[0]
        raise ValueError(f"Not uint tag 0x{self.tag:02X}")

    def set_uint(self, v: int):
        # CRITICAL: Preserve exact ESF primitive type family!
        # Tag 0x06 (Byte/uint8) and 0x07 (UInt16) are distinct C++ types from UInt32 (0x08/0x14..0x18).
        # Changing 0x06 -> 0x16 (e.g. in FACTION_FLAG_AND_COLOURS RGB) causes Attila's ESF reader to
        # loop infinitely and throw stdext::bad_alloc during Campaign Model Load!
        if self.tag == 0x06:
            assert 0 <= v <= 0xFF, f"Byte out of range: {v}"
            self.raw = bytes([v])
        elif self.tag == 0x07:
            assert 0 <= v <= 0xFFFF, f"UInt16 out of range: {v}"
            self.raw = struct.pack('<H', v)
        elif self.tag == 0x08:
            self.raw = struct.pack('<I', v)
        elif self.tag in (0x14, 0x15, 0x16, 0x17, 0x18):
            if v == 0: self.tag = 0x14; self.raw = b''
            elif v == 1: self.tag = 0x15; self.raw = b''
            elif v <= 0xFF: self.tag = 0x16; self.raw = bytes([v])
            elif v <= 0xFFFF: self.tag = 0x17; self.raw = struct.pack('<H', v)
            elif v <= 0xFFFFFF: self.tag = 0x18; self.raw = bytes([v & 0xFF, (v>>8)&0xFF, (v>>16)&0xFF])
            else: self.tag = 0x08; self.raw = struct.pack('<I', v)
        else:
            raise ValueError(f"Cannot set_uint on non-uint tag 0x{self.tag:02X}")

    def get_int(self):
        if self.tag == 0x19: return 0
        if self.tag == 0x1A: return struct.unpack('<b', self.raw)[0]
        if self.tag == 0x1B: return struct.unpack('<h', self.raw)[0]
        if self.tag == 0x1C:
            u = self.raw[0] | (self.raw[1]<<8) | (self.raw[2]<<16)
            return u - 0x1000000 if (u & 0x800000) else u
        if self.tag == 0x04: return struct.unpack('<i', self.raw)[0]
        raise ValueError(f"Not int tag 0x{self.tag:02X}")

    def get_str(self, esf):
        if self.tag == 0x0F:
            idx, = struct.unpack('<I', self.raw)
            return esf.ascii_strings[idx]
        if self.tag == 0x0E:
            idx, = struct.unpack('<I', self.raw)
            return esf.utf16_strings[idx]
        raise ValueError(f"Not str tag 0x{self.tag:02X}")

    def set_ascii(self, esf, s: str):
        self.tag = 0x0F
        idx = esf.get_or_add_ascii(s)
        self.raw = struct.pack('<I', idx)

    def set_utf16(self, esf, s: str):
        self.tag = 0x0E
        idx = esf.get_or_add_utf16(s)
        self.raw = struct.pack('<I', idx)

    def child(self, name):
        for c in (self.children or []):
            if c.name == name:
                return c
        return None

    def children_named(self, name):
        return [c for c in (self.children or []) if c.name == name]

class EsfFile:
    def __init__(self):
        self.magic = b'\xCA\xAB\x00\x00'
        self.unknown = 0
        self.timestamp = 0
        self.node_names = []
        self.node_name_to_idx = {}
        self.utf16_strings = {}
        self.utf16_order = []
        self.ascii_strings = {}
        self.ascii_order = []
        self.root = None

    def get_or_add_ascii(self, s):
        for idx, val in self.ascii_strings.items():
            if val == s: return idx
        new_idx = (max(self.ascii_strings.keys()) + 1) if self.ascii_strings else 0
        self.ascii_strings[new_idx] = s
        self.ascii_order.append(new_idx)
        return new_idx

    def get_or_add_utf16(self, s):
        for idx, val in self.utf16_strings.items():
            if val == s: return idx
        new_idx = (max(self.utf16_strings.keys()) + 1) if self.utf16_strings else 0
        self.utf16_strings[new_idx] = s
        self.utf16_order.append(new_idx)
        return new_idx

    @classmethod
    def from_bytes(cls, data: bytes):
        esf = cls()
        esf.magic = data[0:4]
        assert esf.magic == b'\xCA\xAB\x00\x00', f"Bad magic: {esf.magic.hex()}"
        esf.unknown, esf.timestamp, names_off = struct.unpack_from('<III', data, 4)

        p = names_off
        nc, = struct.unpack_from('<H', data, p); p += 2
        for i in range(nc):
            l, = struct.unpack_from('<H', data, p); p += 2
            nm = data[p:p+l].decode('ascii'); p += l
            esf.node_names.append(nm)
            esf.node_name_to_idx[nm] = i

        uc, = struct.unpack_from('<I', data, p); p += 4
        for _ in range(uc):
            l, = struct.unpack_from('<H', data, p); p += 2
            s = data[p:p+l*2].decode('utf-16-le'); p += l * 2
            idx, = struct.unpack_from('<I', data, p); p += 4
            esf.utf16_strings[idx] = s
            esf.utf16_order.append(idx)

        ac, = struct.unpack_from('<I', data, p); p += 4
        for _ in range(ac):
            l, = struct.unpack_from('<H', data, p); p += 2
            s = data[p:p+l].decode('latin1'); p += l
            idx, = struct.unpack_from('<I', data, p); p += 4
            esf.ascii_strings[idx] = s
            esf.ascii_order.append(idx)
        assert p == len(data), f"Trailing bytes: {p} != {len(data)}"

        esf.root, end_p = esf._read_node(data, 16, is_root=True)
        assert end_p == names_off, f"Tree end {end_p} != names_off {names_off}"
        return esf

    def _read_node(self, data, pos, is_root=False):
        t = data[pos]; pos += 1
        if t & 0x80:
            is_arr = bool(t & 0x40)
            is_long = bool(t & 0x20) or (is_root and t in (0x80, 0xC0))
            if is_long:
                name_idx, = struct.unpack_from('<H', data, pos); pos += 2
                ver = data[pos]; pos += 1
            else:
                ver = (t >> 1) & 0x0F
                name_idx = ((t & 0x01) << 8) | data[pos]; pos += 1
            name = self.node_names[name_idx]
            size, pos, sbytes = read_varint(data, pos)
            if not is_arr:
                end = pos + size
                children = []
                while pos < end:
                    ch, pos = self._read_node(data, pos, False)
                    children.append(ch)
                assert pos == end, f"Record {name} overrun {pos} != {end}"
                return EsfNode('rec', tag=t, name=name, version=ver, is_long=is_long,
                               size_min_bytes=sbytes, children=children), pos
            else:
                count, pos, cbytes = read_varint(data, pos)
                end = pos + size
                items = []
                imin = []
                for _ in range(count):
                    isize, pos, ib = read_varint(data, pos)
                    imin.append(ib)
                    iend = pos + isize
                    ch_list = []
                    while pos < iend:
                        ch, pos = self._read_node(data, pos, False)
                        ch_list.append(ch)
                    assert pos == iend, f"RecordArray {name} item overrun {pos} != {iend}"
                    items.append(ch_list)
                assert pos == end, f"RecordArray {name} overrun {pos} != {end}"
                return EsfNode('rec_arr', tag=t, name=name, version=ver, is_long=is_long,
                               size_min_bytes=sbytes, count_min_bytes=cbytes,
                               item_min_bytes=imin, items=items), pos
        elif t & 0x40:
            # Primitive array
            size, pos, sbytes = read_varint(data, pos)
            raw = data[pos:pos+size]; pos += size
            return EsfNode('arr', tag=t, size_min_bytes=sbytes, raw=raw), pos
        else:
            if t not in PRIM_FIXED:
                raise RuntimeError(f"Unknown primitive tag 0x{t:02X} at offset {pos-1}")
            ln = PRIM_FIXED[t]
            raw = data[pos:pos+ln]; pos += ln
            return EsfNode('prim', tag=t, raw=raw), pos

    def to_bytes(self) -> bytes:
        tree = self._write_node(self.root, is_root=True)
        names_off = 16 + len(tree)
        out = bytearray()
        out += self.magic
        out += struct.pack('<III', self.unknown, self.timestamp, names_off)
        out += tree
        # Node names
        out += struct.pack('<H', len(self.node_names))
        for nm in self.node_names:
            b = nm.encode('ascii')
            out += struct.pack('<H', len(b)) + b
        # UTF-16 strings
        out += struct.pack('<I', len(self.utf16_order))
        for idx in self.utf16_order:
            b = self.utf16_strings[idx].encode('utf-16-le')
            out += struct.pack('<H', len(b)//2) + b + struct.pack('<I', idx)
        # ASCII strings
        out += struct.pack('<I', len(self.ascii_order))
        for idx in self.ascii_order:
            b = self.ascii_strings[idx].encode('latin1')
            out += struct.pack('<H', len(b)) + b + struct.pack('<I', idx)
        return bytes(out)

    def _write_node(self, node: EsfNode, is_root=False) -> bytes:
        if node.kind == 'prim':
            return bytes([node.tag]) + node.raw
        if node.kind == 'arr':
            return bytes([node.tag]) + write_varint(len(node.raw), node.size_min_bytes) + node.raw
        name_idx = self.node_name_to_idx[node.name]
        if node.kind == 'rec':
            body = b''.join(self._write_node(c, False) for c in node.children)
            if node.is_long:
                tag = node.tag if is_root else 0xA0
                hdr = bytes([tag]) + struct.pack('<HB', name_idx, node.version)
            else:
                tag = 0x80 | ((node.version & 0x0F) << 1) | ((name_idx >> 8) & 1)
                hdr = bytes([tag, name_idx & 0xFF])
            return hdr + write_varint(len(body), node.size_min_bytes) + body
        if node.kind == 'rec_arr':
            count_bytes = write_varint(len(node.items), node.count_min_bytes)
            parts = []
            for i, ch_list in enumerate(node.items):
                ibody = b''.join(self._write_node(c, False) for c in ch_list)
                imb = node.item_min_bytes[i] if (node.item_min_bytes and i < len(node.item_min_bytes)) else 1
                parts.append(write_varint(len(ibody), imb))
                parts.append(ibody)
            items_body = b''.join(parts)
            if node.is_long:
                tag = node.tag if is_root else 0xE0
                hdr = bytes([tag]) + struct.pack('<HB', name_idx, node.version)
            else:
                tag = 0xC0 | ((node.version & 0x0F) << 1) | ((name_idx >> 8) & 1)
                hdr = bytes([tag, name_idx & 0xFF])
            return hdr + write_varint(len(items_body), node.size_min_bytes) + count_bytes + items_body
        raise ValueError(node.kind)

def decompress_inner(outer_esf: EsfFile):
    cd = outer_esf.root.child('COMPRESSED_DATA')
    cdi = cd.child('COMPRESSED_DATA_INFO') or outer_esf.root.child('COMPRESSED_DATA_INFO')
    comp_bytes = cd.children[0].raw
    uncomp_size = cdi.children[0].get_uint()
    props = cdi.children[1].raw
    filters = [lzma._decode_filter_properties(lzma.FILTER_LZMA1, props)]
    dec = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=filters)
    inner_bytes = dec.decompress(comp_bytes, max_length=uncomp_size)
    assert len(inner_bytes) == uncomp_size, f"Decomp len {len(inner_bytes)} != {uncomp_size}"
    return inner_bytes, props

def compress_inner(inner_bytes: bytes, props: bytes) -> bytes:
    filters = [lzma._decode_filter_properties(lzma.FILTER_LZMA1, props)]
    comp = lzma.LZMACompressor(lzma.FORMAT_RAW, filters=filters)
    return comp.compress(inner_bytes) + comp.flush()

def fmt_val(n, esf):
    if n.kind == 'prim':
        if n.tag in (0x01, 0x12, 0x13): return f"bool({n.get_bool()})"
        if n.tag in (0x06, 0x07, 0x08, 0x14, 0x15, 0x16, 0x17, 0x18): return f"u({n.get_uint()})"
        if n.tag in (0x04, 0x19, 0x1A, 0x1B, 0x1C): return f"i({n.get_int()})"
        if n.tag == 0x0F: return f"asc({n.get_str(esf)!r})"
        if n.tag == 0x0E: return f"u16({n.get_str(esf)!r})"
        return f"p0x{n.tag:02X}({n.raw.hex()})"
    if n.kind == 'arr': return f"arr0x{n.tag:02X}[{len(n.raw)}B]"
    if n.kind == 'rec': return f"REC<{n.name} v{n.version} ch={len(n.children)}>"
    if n.kind == 'rec_arr': return f"ARR<{n.name} v{n.version} n={len(n.items)}>"

def dump_tree(node, esf, depth=0, max_depth=3):
    ind = "  " * depth
    if node.kind == 'rec':
        prims = [fmt_val(c, esf) for c in node.children if c.kind != 'rec' and c.kind != 'rec_arr']
        print(f"{ind}{node.name} (v{node.version}): " + ", ".join(prims[:12]))
        if depth < max_depth:
            for c in node.children:
                if c.kind in ('rec', 'rec_arr'):
                    dump_tree(c, esf, depth+1, max_depth)
    elif node.kind == 'rec_arr':
        print(f"{ind}{node.name}[] (v{node.version}, count={len(node.items)})")

def cmd_inspect(path):
    outer, inner = cmd_verify(path)
    print("\n=== OUTER CAMPAIGN_PREOPEN_MAP_INFO ===")
    pre = outer.root.child('CAMPAIGN_PREOPEN_MAP_INFO')
    for c in pre.children:
        print("  child:", fmt_val(c, outer))

    # Check PLAYERS_ARRAY for Makran vs Sassanids
    ps = pre.child('CAMPAIGN_PLAYERS_SETUP').child('PLAYERS_ARRAY')
    for idx, item in enumerate(ps.items):
        setup = item[0]
        strs = [c.get_str(outer) for c in setup.children if c.kind == 'prim' and c.tag == 0x0F]
        if any(s in ('att_fact_makran', 'att_fact_sassanid_empire', 'att_fact_axum') for s in strs):
            print(f"\nPLAYERS_ARRAY[{idx}]:")
            dump_tree(setup, outer, 1, 3)

    # Check FACTION_INFOS for Makran vs Sassanids
    fi_arr = pre.child('FACTION_INFOS')
    for idx, item in enumerate(fi_arr.items):
        strs = [c.get_str(outer) for c in item if c.kind == 'prim' and c.tag == 0x0F]
        if any(s in ('att_fact_makran', 'att_fact_sassanid_empire') for s in strs):
            print(f"\nFACTION_INFOS[{idx}]:")
            for c in item:
                if c.kind in ('rec', 'rec_arr'): dump_tree(c, outer, 1, 3)
                else: print("  ", fmt_val(c, outer))

    # Check REGION_OWNERSHIPS for makran regions
    rot = pre.child('REGION_OWNERSHIPS_BY_THEATRE')
    for t_item in rot.items:
        for ro in t_item:
            if ro.name == 'REGION_OWNERSHIPS':
                for r_item in ro.items:
                    strs = [c.get_str(outer) for c in r_item if c.kind == 'prim' and c.tag == 0x0F]
                    if any('makran' in s for s in strs):
                        print("PREOPEN REGION_OWNERSHIP:", [fmt_val(c, outer) for c in r_item])

    print("\n=== INNER ESF ROOT & FACTIONS ===")
    print("Inner root:", inner.root.name, "children:", [fmt_val(c, inner) for c in inner.root.children])
    # Walk to WORLD -> FACTION_ARRAY & REGION_MANAGER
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

    f_arr = find_rec(inner.root, 'FACTION_ARRAY')
    print(f"FACTION_ARRAY count={len(f_arr.items)}")
    makran_id = None
    id_to_key = {}
    for idx, it in enumerate(f_arr.items):
        fac = it[0]
        fid = fac.children[0].get_uint()
        fkey = fac.children[1].get_str(inner)
        id_to_key[fid] = fkey
        if fkey in ('att_fact_makran', 'att_fact_sassanid_empire', 'att_fact_axum', 'att_fact_himyar', 'att_fact_eastern_roman_empire'):
            if fkey == 'att_fact_makran': makran_id = fid
            print(f"\n--- FACTION [{idx}] id={fid} key={fkey} ---")
            print("  primitives:", [(i, fmt_val(c, inner)) for i, c in enumerate(fac.children) if c.kind == 'prim'][:22])
            print("  sub-records:", [f"{i}:{c.name}" for i, c in enumerate(fac.children) if c.kind in ('rec','rec_arr')])

    # Inspect Makran's CHARACTER_ARRAY, MILITARY_FORCE_ARRAY, DIPLOMACY_MANAGER, RELIGION
    for idx, it in enumerate(f_arr.items):
        fac = it[0]
        if fac.children[1].get_str(inner) == 'att_fact_makran':
            print("\n=== MAKRAN DETAILS ===")
            for c in fac.children:
                if c.name in ('POLITICS_MANAGER', 'FACTION_ECONOMICS', 'CHARACTER_ARRAY', 'MILITARY_FORCE_ARRAY', 'DIPLOMACY_MANAGER', 'FAMILY_TREE'):
                    print(f"  [{c.name}]:", fmt_val(c, inner))
                    if c.name == 'CHARACTER_ARRAY':
                        for ci, ch_it in enumerate(c.items[:6]):
                            ch = ch_it[0]
                            cd = ch.child('CHARACTER_DETAILS')
                            print(f"    Char[{ci}] id={ch.children[0].get_uint()} sub={[x.name for x in ch.children if x.kind in ('rec','rec_arr')]}")
                            if cd:
                                cn = cd.child('CHARACTER_NAME')
                                print(f"      CD prims={[(i, fmt_val(x, inner)) for i,x in enumerate(cd.children) if x.kind=='prim'][:10]}")
                                if cn: dump_tree(cn, inner, 4, 5)
                    if c.name == 'MILITARY_FORCE_ARRAY':
                        for mi, mf_it in enumerate(c.items):
                            mf = mf_it[0]
                            ua = mf.child('UNIT_LIST') or mf.child('LAND_UNIT_LIST')
                            print(f"    Force[{mi}] sub={[x.name for x in mf.children if x.kind in ('rec','rec_arr')]}")
                    if c.name == 'DIPLOMACY_MANAGER':
                        dr = c.child('DIPLOMACY_RELATIONSHIPS_ARRAY')
                        if dr:
                            for di, dit in enumerate(dr.items):
                                drec = dit[0]
                                target_id = drec.children[0].get_uint()
                                pvals = [fmt_val(x, inner) for x in drec.children if x.kind == 'prim']
                                # print non-neutral relationships (treaties / vassalage / war)
                                t_key = id_to_key.get(target_id, str(target_id))
                                if t_key in ('att_fact_sassanid_empire','att_fact_axum','att_fact_himyar','att_fact_eastern_roman_empire') or any('neutral' not in v and 'asc(' in v for v in pvals):
                                    print(f"    Dipl -> {t_key} (id={target_id}): {pvals[:10]}")

    # Check REGION_ARRAY for Makran's 3 regions
    r_arr = find_rec(inner.root, 'REGION_ARRAY')
    print("\n=== MAKRAN PROVINCE REGIONS IN INNER ESF ===")
    for idx, it in enumerate(r_arr.items):
        reg = it[0]
        rkey = reg.children[0].get_str(inner)
        if 'makran' in rkey:
            owner_prims = [(i, fmt_val(x, inner)) for i,x in enumerate(reg.children) if x.kind == 'prim']
            print(f"  Region[{idx}] {rkey}: prims={owner_prims[:12]}")
            for sub in reg.children:
                if sub.name in ('SETTLEMENT', 'REGION_SLOT_ARRAY', 'FACTION_OWNERSHIP'):
                    print(f"    sub {sub.name}: {fmt_val(sub, inner)}")

def cmd_verify(path):
    raw = open(path, 'rb').read()
    outer = EsfFile.from_bytes(raw)
    rt_outer = outer.to_bytes()
    assert rt_outer == raw, f"OUTER MISMATCH! len {len(rt_outer)} vs {len(raw)}"
    print(f"[PASS] Outer ESF 100% byte-for-byte lossless round-trip ({len(raw):,} bytes)!")

    inner_raw, props = decompress_inner(outer)
    print(f"[INFO] Decompressed inner ESF: {len(inner_raw):,} bytes (LZMA props={props.hex()})")
    inner = EsfFile.from_bytes(inner_raw)
    rt_inner = inner.to_bytes()
    assert rt_inner == inner_raw, f"INNER MISMATCH! len {len(rt_inner)} vs {len(inner_raw)}"
    print(f"[PASS] Inner ESF 100% byte-for-byte lossless round-trip ({len(inner_raw):,} bytes)!")
    return outer, inner

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 2 else 'verify'
    path = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    if cmd == 'inspect':
        cmd_inspect(path)
    else:
        cmd_verify(path)
