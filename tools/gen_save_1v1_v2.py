"""Builds the IE3 Coop 1v1 save from a finished-game EU save + the player table for the in-app picker.
usage: gen_save_1v1_v2.py <toolbox_dir> <finished_save> <out_save> <out_tsv>"""
import re, struct, zlib, sys
tb, base, out, out_tsv = sys.argv[1:5]
pcs = open(tb + '/Player.cs', encoding='utf-8-sig').read()
ie3 = pcs[pcs.index('public static class IE3'):]
players = {m.group(1): [int(x.strip(), 0) for x in m.group(2).split(',')]
           for m in re.finditer(r'private static Player (\w+) = new Player\(([^)]*)\);', ie3)}
ids = {int(a, 16): b for a, b in re.findall(r'\{\s*(0x[0-9A-Fa-f]+)\s*,\s*(\w+)\s*\}', ie3[ie3.index('IE3Player = new'):])}
pl = open(tb + '/Players.cs', encoding='utf-8-sig').read()
nice = {int(a, 16): b.strip() for a, b in re.findall(r'\{\s*(0x[0-9A-Fa-f]+)\s*,\s*"([^"]*)"\s*\}', pl)}
dc = open(tb + '/Dict.cs', encoding='utf-8-sig').read()
move_name = {int(a, 16): b for a, b in re.findall(r'\{(0x[0-9A-Fa-f]+),\s*"([^"]*)"\}', dc[dc.index('MoveToStr'):])}
mv = open(tb + '/Moves.cs', encoding='utf-8-sig').read()
g = mv[mv.index('IE3MoveGrowth = new'):]; g = g[:g.index('};')]
growth = dict(re.findall(r'\{\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\}', g))
ex = open(tb + '/EXP.cs', encoding='utf-8-sig').read()
tables = {m.group(1): [int(x) for x in re.findall(r'^\s*(\d+)\s*,?', m.group(2), re.M)]
          for m in re.finditer(r'static uint\[\] (Type\d+)\s*=\s*\{(.*?)\};', ex, re.S)}
exp_tables = [tables[t] for t in sorted(tables, key=lambda s: int(s[4:]))]

def max_times(mid):
    gt = growth.get(move_name.get(mid, ''), '')
    if gt.startswith('L'): return {'L (Slow)': 100, 'L (Medium)': 90, 'L (Fast)': 80}.get(gt, 0)
    if gt.endswith('(Medium)'): return 27
    if gt.endswith('(Fast)'): return 21
    if gt.endswith('(Slow)'): return 33
    return 0
def exp99(p):
    t = p[36]
    return exp_tables[t][98] if t < len(exp_tables) and len(exp_tables[t]) >= 99 else exp_tables[0][98]

d = bytearray(open(base, 'rb').read())
assert d[4:19] == b'INAZUMA_ELEVEN3' and d[0x54] >= 11, 'need a finished EU save'
for off, n in ((0x5C, 20), (0x4C8, 22)):
    d[off:off + n] = b'IE3'.ljust(n, b'\0')
START, LEN = 0x11F8, 0x6C
for i in range(d[0x57]):
    o = START + i * LEN
    pid = struct.unpack_from('<H', d, o + 4)[0]
    p = players.get(ids.get(pid, ''), None)
    if p: struct.pack_into('<I', d, o, exp99(p))
    d[o + 0x4A] = 99
    struct.pack_into('<H', d, o + 0x18, 20); struct.pack_into('<H', d, o + 0x1A, 20)
    if p:
        struct.pack_into('<H', d, o + 0x34, p[0] + 20); struct.pack_into('<H', d, o + 0x36, p[1] + 20)
    for k in range(6):
        mid = struct.unpack_from('<H', d, o + 0x38 + 2 * k)[0]
        if mid: d[o + 0x44 + k] = max(d[o + 0x44 + k], max_times(mid))
it = open(tb + '/Items.cs', encoding='utf-8-sig').read()
sec = it[it.index('static class ItemsIE3'):]; sec = sec[:sec.index('};')]
for off in set(int(a, 16) for a in re.findall(r'^\{\s*(0x[0-9A-Fa-f]+)\s*,\s*"[^"]*"\s*\}', sec, re.M)):
    if 0xC8 + off <= 0x4B7: d[0xC8 + off] = 99
struct.pack_into('<I', d, 0x4E8, 999999); struct.pack_into('<I', d, 0x4EC, 999999)
struct.pack_into('<I', d, 0x44, zlib.crc32(bytes(d[0xC8:0xC8 + 0x59A0])))
struct.pack_into('<I', d, 0x40, zlib.crc32(bytes(d[0x44:0x44 + 0x84])))
struct.pack_into('<I', d, 0x00, zlib.crc32(bytes(d[0x04:0x40])))
open(out, 'wb').write(d)

def label(pid, var):
    base_n = nice.get(pid) or var.replace('_', ' ')
    m = re.search(r'(_(?:RA|R|IJ|NG|OG|DE|GE|ZE|FD|Redux|Fusion|Aiden|Little\d*)|\d+)$', var)
    return base_n + (' (' + m.group(1).lstrip('_') + ')' if m and m.group(1).lstrip('_') not in base_n else '')
rows = []
seen = {}
for pid, var in sorted(ids.items()):
    p = players.get(var)
    if not p or len(p) != 37 or pid == 0: continue
    mv4 = p[28:32]
    lab = label(pid, var).replace('\t', ' ')
    seen[lab] = seen.get(lab, 0) + 1
    if seen[lab] > 1: lab += ' (v%d)' % seen[lab]
    rows.append('\t'.join(map(str, [pid, lab, p[9], p[0] + 20, p[1] + 20, exp99(p)]
                              + mv4 + [max_times(m) if m else 0 for m in mv4])))
open(out_tsv, 'w', encoding='utf-8', newline='\n').write(
    '# id\tnom\ttotal\tFP\tTP\texp99\tm1\tm2\tm3\tm4\tt1\tt2\tt3\tt4\n' + '\n'.join(rows) + '\n')
print('players in save', d[0x57], 'chapter', d[0x54], 'table rows', len(rows))
