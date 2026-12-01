import re, struct, zlib, sys, json
tb = sys.argv[1]; base = sys.argv[2]; out = sys.argv[3]; count = int(sys.argv[4]) if len(sys.argv) > 4 else 100
pcs = open(tb + '/Player.cs', encoding='utf-8-sig').read()
ie3 = pcs[pcs.index('public static class IE3'):]
players = {}
for m in re.finditer(r'private static Player (\w+) = new Player\(([^)]*)\);', ie3):
    nums = [int(x.strip(), 0) for x in m.group(2).split(',')]
    players[m.group(1)] = nums
ids = {}
for m in re.finditer(r'\{\s*(0x[0-9A-Fa-f]+)\s*,\s*(\w+)\s*\}', ie3[ie3.index('IE3Player = new'):]):
    ids[int(m.group(1), 16)] = m.group(2)
dc = open(tb + '/Dict.cs', encoding='utf-8-sig').read()
move_name = {int(a, 16): b for a, b in re.findall(r'\{(0x[0-9A-Fa-f]+),\s*"([^"]*)"\}', dc[dc.index('MoveToStr'):])}
mv = open(tb + '/Moves.cs', encoding='utf-8-sig').read()
ie3g = mv[mv.index('IE3MoveGrowth = new'):]
ie3g = ie3g[:ie3g.index('};')]
growth = dict(re.findall(r'\{\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\}', ie3g))
ex = open(tb + '/EXP.cs', encoding='utf-8-sig').read()
tables = {}
for m in re.finditer(r'static uint\[\] (Type\d+)\s*=\s*\{(.*?)\};', ex, re.S):
    tables[m.group(1)] = [int(x) for x in re.findall(r'^\s*(\d+)\s*,?', m.group(2), re.M)]
order = sorted(tables, key=lambda s: int(s[4:]))
exp_tables = [tables[t] for t in order]

def max_times(gtype):
    if gtype.startswith('L'):
        return {'L (Slow)': 100, 'L (Medium)': 90, 'L (Fast)': 80}[gtype]
    if gtype.endswith('(Medium)'): return 27
    if gtype.endswith('(Fast)'): return 21
    if gtype.endswith('(Slow)'): return 33
    return 0

def base_name(n):
    n = re.sub(r'_(RA|R|IJ|NG|OG|DE|GE|ZE)$', '', n)
    return re.sub(r'\d+$', '', n)

best = {}
for pid, name in ids.items():
    p = players.get(name)
    if not p or len(p) != 37: continue
    if pid >= int(sys.argv[5], 16) if len(sys.argv) > 5 else pid >= 0x1000: continue
    total = p[9]
    b = base_name(name)
    if b not in best or total > best[b][0]:
        best[b] = (total, pid, name)
d0 = open(base, 'rb').read()
n_base = d0[0x57]
base_ids = [struct.unpack_from('<H', d0, 0x11F8 + i * 0x6C + 4)[0] for i in range(n_base)]
base_names = set(base_name(ids[i]) for i in base_ids if i in ids)
pool = [c for c in sorted(best.values(), reverse=True) if c[1] not in base_ids and base_name(c[2]) not in base_names]
chosen = [(0, pid, ids[pid]) for pid in base_ids if pid in ids] + pool[:count - n_base]

d = bytearray(open(base, 'rb').read())
assert d[4:19] == b'INAZUMA_ELEVEN3'
START, LEN = 0x11F8, 0x6C
template = bytes(d[START:START + LEN])
for i, (total, pid, name) in enumerate(chosen):
    p = players[name]
    b = bytearray(d[START + i * LEN:START + (i + 1) * LEN]) if i < n_base else bytearray(template)
    exptype = p[36]
    exp = exp_tables[exptype][98] if exptype < len(exp_tables) and len(exp_tables[exptype]) >= 99 else exp_tables[0][98]
    struct.pack_into('<I', b, 0x00, exp)
    struct.pack_into('<H', b, 0x04, pid)
    if i >= n_base:
        struct.pack_into('<H', b, 0x06, 0)
    struct.pack_into('<H', b, 0x18, 20)   # trained FP
    struct.pack_into('<H', b, 0x1A, 20)   # trained TP
    struct.pack_into('<H', b, 0x34, p[0] + 20)
    struct.pack_into('<H', b, 0x36, p[1] + 20)
    moves = p[28:32]
    for k in range(6):
        mid = moves[k] if k < 4 else 0
        struct.pack_into('<H', b, 0x38 + 2 * k, mid)
        b[0x44 + k] = max_times(growth.get(move_name.get(mid, ''), '')) if mid else 0
    b[0x4A] = 99
    if i >= n_base:
        b[0x5B] = 0x10  # not a story-required member (0x15 = captain)
        b[0x57] = (i + 1) & 0xFF
        b[0x58] = (i + 1) & 0xFF
    d[START + i * LEN:START + (i + 1) * LEN] = b
d[0x57] = len(chosen)
# items x99
it = open(tb + '/Items.cs', encoding='utf-8-sig').read()
sec = it[it.index('static class ItemsIE3'):]
sec = sec[:sec.index('};')]
item_pos = set(int(a, 16) for a in re.findall(r'^\{\s*(0x[0-9A-Fa-f]+)\s*,\s*"[^"]*"\s*\}', sec, re.M))
CK2S, CK2L, ITEM_END = 0xC8, 0x59A0, 0x4B7
n_items = 0
for off in item_pos:
    a = CK2S + off
    if CK2S <= a <= ITEM_END:
        d[a] = 99; n_items += 1
struct.pack_into('<I', d, 0x4E8, 999999)  # prestige
struct.pack_into('<I', d, 0x4EC, 999999)  # friendship
d[0x55] = 99  # team level (summary)
struct.pack_into('<I', d, 0x44, zlib.crc32(bytes(d[CK2S:CK2S + CK2L])))
struct.pack_into('<I', d, 0x40, zlib.crc32(bytes(d[0x44:0x44 + 0x84])))
open(out, 'wb').write(d)
print(json.dumps({'players': len(chosen), 'items': n_items, 'exp_tables': len(exp_tables), 'first': [c[2] for c in chosen[:15]]}))
