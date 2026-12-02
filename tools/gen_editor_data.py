"""Tables used by the in-app 1v1 editor.
usage: gen_editor_data.py <ie3_toolbox_dir> <feliz_items_cs> <app_dir>"""
import re, sys
tb, feliz_items, app = sys.argv[1:4]
pcs = open(tb + '/Player.cs', encoding='utf-8-sig').read()
ie3 = pcs[pcs.index('public static class IE3'):]
players = {m.group(1): [int(x.strip(), 0) for x in m.group(2).split(',')]
           for m in re.finditer(r'private static Player (\w+) = new Player\(([^)]*)\);', ie3)}
ids = {int(a, 16): b for a, b in re.findall(r'\{\s*(0x[0-9A-Fa-f]+)\s*,\s*(\w+)\s*\}', ie3[ie3.index('IE3Player = new'):])}
rows = []
for pid, var in sorted(ids.items()):
    p = players.get(var)
    if not p or len(p) != 37 or pid == 0:
        continue
    # id, FP, TP, kick, body, control, guard, speed, stamina, guts, maxtotal, exptype
    rows.append('\t'.join(map(str, [pid, p[0], p[1]] + p[2:9] + [p[9], p[36]])))
open(app + '/ie3_1v1/stats_ie3.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tFP\tTP\tkick\tbody\tcontrol\tguard\tspeed\tstamina\tguts\tmaxtotal\texptype\n' + '\n'.join(rows) + '\n')
ex = open(tb + '/EXP.cs', encoding='utf-8-sig').read()
tables = {m.group(1): [int(x) for x in re.findall(r'^\s*(\d+)\s*,?', m.group(2), re.M)]
          for m in re.finditer(r'static uint\[\] (Type\d+)\s*=\s*\{(.*?)\};', ex, re.S)}
out = []
for t in sorted(tables, key=lambda s: int(s[4:])):
    out.append('\t'.join(map(str, tables[t][:99])))
open(app + '/ie3_1v1/exp_ie3.tsv', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
it = open(tb + '/Items.cs', encoding='utf-8-sig').read()
sec = it[it.index('static class ItemsIE3'):]; sec = sec[:sec.index('};')]
items = sorted(set((int(a, 16), b) for a, b in re.findall(r'^\{\s*(0x[0-9A-Fa-f]+)\s*,\s*"([^"]*)"\s*\}', sec, re.M)))
items = [(o, n) for o, n in items if 0xC8 + o <= 0x4B7]
open(app + '/ie3_1v1/objets_ie3.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# offset\tnom\n' + '\n'.join('%d\t%s' % (0xC8 + o, n) for o, n in items) + '\n')
cs = open(feliz_items, encoding='utf-8-sig').read()
cs = cs[cs.index('Dictionary<uint, Item> Cs'):]
cs = cs[:cs.index('};')]
cits = [(int(a, 16), int(c), int(s), n) for a, n, c, s in
        re.findall(r'\{\s*0x([0-9A-Fa-f]+)\s*,\s*new Item\("([^"]*)"\s*,\s*(-?\d+)\s*,\s*(-?\d+)\)\s*\}', cs)]
cits = [x for x in cits if x[0] != 0 and x[1] in (1, 2, 3)]
open(app + '/cs_1v1/objets_cs.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tcategorie\tsous_categorie\tnom\n' + '\n'.join('%d\t%d\t%d\t%s' % x for x in cits) + '\n')
from collections import Counter
print('ie3 stats', len(rows), 'exp types', len(out), 'ie3 items', len(items), 'cs items', len(cits), Counter(x[1] for x in cits))
