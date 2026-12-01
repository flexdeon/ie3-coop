"""IE GO Chrono Stones (EUR) 1v1 save builder + player table for the in-app picker.
usage: gen_cs_1v1.py <editor_src_dir> <base game.ie> <out game.ie> <out joueurs_cs.tsv> [count]"""
import re, struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cs_save
src, base, out, out_tsv = sys.argv[1:5]
count = int(sys.argv[5]) if len(sys.argv) > 5 else 336
P = os.path.join(src, 'InazumaEleven', 'Common', 'GO')
pl = open(os.path.join(P, 'Players', 'Players.cs'), encoding='utf-8-sig').read()
pl = pl[pl.index('Cs = new'):]; pl = pl[:pl.index('};')]
players = {}
for m in re.finditer(r'\{0x([0-9A-Fa-f]{8}), new Player\("((?:[^"\\]|\\.)*)", Position\.(\w+)\(\), Element\.(\w+)\(\), Gender\.(\w+)\(\), new List<UInt32>\(\)\{([^}]*)\}, new List<int>\(\)\{([^}]*)\}, (\d+)\)\}', pl):
    pid = int(m.group(1), 16)
    if pid == 0: continue
    if 'mix' in m.group(2).lower():
        continue  # Miximax forms are not real players: no model, portrait or stamina in game
    moves = [int(x, 16) for x in re.findall(r'0x([0-9A-Fa-f]+)', m.group(6))]
    stats = [int(x) for x in re.findall(r'-?\d+', m.group(7))]
    players[pid] = dict(name=m.group(2), pos=m.group(3), moves=moves, stats=stats, freedom=int(m.group(8)))
mv = open(os.path.join(P, 'Moves', 'Moves.cs'), encoding='utf-8-sig').read()
mv = mv[mv.index('Cs = new'):]; mv = mv[:mv.index('};')]
evo = {}
for m in re.finditer(r'\{0x([0-9A-Fa-f]{8}), new Move\("(?:[^"\\]|\\.)*",\s*[^,]+,\s*[^,]+,\s*-?\d+,\s*-?\d+,\s*-?\d+,\s*-?\d+,\s*(\d+)', mv):
    evo[int(m.group(1), 16)] = int(m.group(2))

PLAYER_DATA, PLAYER_INDEX, MAXP, BLK = 0x5B1C, 0x1C4E0, 336, 0x104
# a chapter 1 save only shows 112 players (16 + 6 reserve pages); a finished one shows 336
d = bytearray(cs_save.decrypt(open(base, 'rb').read()))
assert struct.unpack_from('<H', d, 4)[0] == 0x4CF1, 'not an EUR Chrono Stones save'
d[0x3C:0x3C + 16] = b'IE'.ljust(16, b'\0')  # player name
index = [x for x in struct.unpack_from('<%di' % MAXP, d, PLAYER_INDEX) if x]
blocks = {}
for i in range(MAXP):  # a played save can have empty slots between blocks
    b = bytes(d[PLAYER_DATA + i * BLK:PLAYER_DATA + (i + 1) * BLK])
    v = struct.unpack_from('<i', b, 0)[0]
    if v:
        blocks[v] = bytearray(b)
have = set(struct.unpack_from('<I', b, 4)[0] for b in blocks.values())

def max_block(b, pid):
    p = players.get(pid)
    b[0x12] = 99                                    # level
    if p:
        struct.pack_into('<hhh', b, 0x0C, p['stats'][0], p['stats'][1], p['freedom'])
    for k in range(6):
        o = 0x58 + k * 12
        mid = struct.unpack_from('<I', b, o)[0]
        if mid:
            b[o + 4] = max(1, min(evo.get(mid, 1), 5))  # move level (max evolution)
            b[o + 5] = 0
            struct.pack_into('<I', b, o + 6, 1)         # learned
    return b

def new_block(index_value, pid):
    p = players[pid]
    b = bytearray(BLK)
    struct.pack_into('<iI', b, 0, index_value, pid)
    for k, mid in enumerate((p['moves'] + [0, 0, 0, 0])[:6]):
        struct.pack_into('<I', b, 0x58 + k * 12, mid)
    return max_block(b, pid)

def next_index(v):
    lo, hi = (v & 0xFFFF) + 1, ((v >> 16) & 0xFFFF) + 1
    return ((hi & 0xFFFF) << 16) | (lo & 0xFFFF)

for k in list(blocks):
    # players already in the save: only the level (their moves already have valid counters)
    blocks[k][0x12] = 99
power = lambda p: sum(p['stats'][2:9])
pool = sorted((pid for pid in players if pid not in have), key=lambda x: -power(players[x]))
order = list(index)
# index = (recruit counter << 16) | reserve slot; the game drops a player whose slot
# (low 12 bits) is not below the roster capacity (112 in chapter 1, 336 when finished)
hi_used = set((v >> 16) & 0xFFFF for v in blocks)
free_slots = sorted(set(range(MAXP)) - set(v & 0xFFF for v in blocks))
hi = max(hi_used) + 1
for pid in pool[:max(0, min(count - len(order), len(free_slots)))]:
    while hi in hi_used: hi += 1
    v = struct.unpack('<i', struct.pack('<I', (hi << 16) | free_slots.pop(0)))[0]
    hi_used.add(hi)
    blocks[v] = new_block(v, pid); order.append(v)
struct.pack_into('<%di' % MAXP, d, PLAYER_INDEX, *(order + [0] * (MAXP - len(order))))
srt = sorted(blocks)
for i in range(MAXP):
    d[PLAYER_DATA + i * BLK:PLAYER_DATA + (i + 1) * BLK] = blocks[srt[i]] if i < len(srt) else bytes(BLK)
open(out, 'wb').write(cs_save.encrypt(d))
rows = []
seen = {}
for pid, p in sorted(players.items(), key=lambda kv: kv[1]['name'].lower()):
    if len(p['stats']) < 10 or len(p['moves']) < 4: continue
    name = p['name'].replace('\t', ' ')
    seen[name] = seen.get(name, 0) + 1
    if seen[name] > 1: name += ' (v%d)' % seen[name]
    mvl = [max(1, min(evo.get(m, 1), 5)) if m else 0 for m in p['moves'][:4]]
    rows.append('\t'.join(map(str, [pid, name, power(p), p['stats'][0], p['stats'][1], p['freedom']] + p['moves'][:4] + mvl)))
open(out_tsv, 'w', encoding='utf-8', newline='\n').write('# id\tnom\tpuissance\tPV\tPT\tliberte\tm1\tm2\tm3\tm4\tn1\tn2\tn3\tn4\n' + '\n'.join(rows) + '\n')
print('players db', len(players), 'moves', len(evo), 'roster', len(order), 'table', len(rows))
