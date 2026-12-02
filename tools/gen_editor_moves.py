"""Move / fighting spirit / equipment tables for the in-app 1v1 editor.
usage: gen_editor_moves.py <ie3_toolbox_dir> <feliz_InazumaEleven_dir> <app_dir>
  ie3_toolbox_dir: SwareJonge/Inazuma-Eleven-Toolbox (Dict.cs, Moves.cs)
  feliz_InazumaEleven_dir: Tiniifan/InazumaElevenSaveEditor .../InazumaEleven"""
import re, sys
tb, fz, app = sys.argv[1:4]
GO = fz + '/Common/GO/'

def section(text, name):
    s = text[text.index('> ' + name + ' = new'):]
    return s[:s.index('};')]

# ---------------------------------------------------------------- Chrono Stones moves
mv = section(open(GO + 'Moves/Moves.cs', encoding='utf-8-sig').read(), 'Cs')
POS = {'Shot': 'Tir', 'Dribble': 'Dribble', 'Block': 'Défense', 'Save': 'Arrêt'}
ELEM = {'Fire': 'Feu', 'Wind': 'Air', 'Wood': 'Bois', 'Earth': 'Terre', 'Void': 'Néant'}
rows = []
for m in re.finditer(r'\{\s*0x([0-9A-Fa-f]+)\s*,\s*new Move\("([^"]*)"\s*,\s*(?:Element\.(\w+)\(\)|null)\s*,\s*(?:Position\.(\w+)\(\)|null)\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*(\d+)', mv):
    mid, name, el, pos, count = int(m.group(1), 16), m.group(2).strip(), m.group(3), m.group(4), int(m.group(5))
    if mid == 0 or not name:
        continue
    kind = POS.get(pos, 'Talent') if pos else 'Talent'
    rows.append((kind, name, mid, max(1, min(count, 6)), ELEM.get(el, '')))
rows.sort(key=lambda r: (['Tir', 'Dribble', 'Défense', 'Arrêt', 'Talent'].index(r[0]), r[1].lower()))
open(app + '/cs_1v1/techniques_cs.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tniveau_max\ttype\telement\tnom\n' +
    ''.join('%d\t%d\t%s\t%s\t%s\n' % (r[2], r[3], r[0], r[4], r[1]) for r in rows))

# ---------------------------------------------------------------- fighting spirits
av = open(GO + 'Avatars/Avatars.cs', encoding='utf-8-sig').read()
av = av[:av.index('> Galaxy')]
spirits = sorted({(n, int(a, 16)) for a, n in re.findall(r'\{\s*0x([0-9A-Fa-f]+)\s*,\s*new Avatar\("([^"]*)"', av) if int(a, 16)}, key=lambda x: x[0].lower())
open(app + '/cs_1v1/esprits_cs.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tnom\n' + ''.join('%d\t%s\n' % (i, n) for n, i in spirits))

# ---------------------------------------------------------------- equipment (group 2)
eq = section(open(GO + 'Equipments/Equipments.cs', encoding='utf-8-sig').read(), 'Cs')
SLOT = {'Boots': 1, 'Gloves': 2, 'Bracelet': 3, 'Pendant': 4}
equips = []
for a, n, t, st in re.findall(r'\{\s*0x([0-9A-Fa-f]+)\s*,\s*new Equipment\("([^"]*)"\s*,\s*new EquipmentType\("(\w+)"\)\s*,\s*new List<int>\(\)\{([^}]*)\}', eq):
    if t not in SLOT or int(a, 16) == 0:
        continue
    bonus = sum(int(x) for x in st.replace(' ', '').split(',') if x.strip())
    equips.append((SLOT[t], -bonus, n.strip(), int(a, 16)))
equips.sort()
open(app + '/cs_1v1/equipements_cs.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tslot(1=chaussures,2=gants,3=bracelet,4=pendentif)\tbonus_total\tnom\n' +
    ''.join('%d\t%d\t%d\t%s\n' % (e[3], e[0], -e[1], e[2]) for e in equips))

# ---------------------------------------------------------------- IE3 moves
dic = open(tb + '/Dict.cs', encoding='utf-8-sig').read()
dic = dic[dic.index('MoveToStr'):]
dic = dic[:dic.index('};')]
ie3moves = [(int(a, 16), n.strip()) for a, n in re.findall(r'\{\s*(0x[0-9A-Fa-f]+)\s*,\s*"([^"]*)"\s*\}', dic)]
mvs = open(tb + '/Moves.cs', encoding='utf-8-sig').read()
g = mvs[mvs.index('IE3MoveGrowth = new'):]
g = g[:g.index('};')]
growth = dict(re.findall(r'\{\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\}', g))
TIMES = {  # times used needed for each level (toolbox SetNewLevel)
    'L (Slow)': [0, 20, 45, 70, 100], 'L (Medium)': [0, 20, 40, 60, 90], 'L (Fast)': [0, 15, 35, 55, 80],
    'Shin (Slow)': [0, 15, 33], 'Shin (Medium)': [0, 9, 27], 'Shin (Fast)': [0, 6, 21],
    'V (Slow)': [0, 15, 33], 'V (Medium)': [0, 9, 27], 'V (Fast)': [0, 6, 21]}
out = []
for mid, name in ie3moves:
    if mid == 0 or not name or name.lower() == 'none':
        continue
    t = TIMES.get(growth.get(name, ''), [0])
    kind = growth.get(name, '').split(' ')[0] or '-'
    out.append((name.lower(), mid, ','.join(map(str, t)), kind, name))
out.sort()
open(app + '/ie3_1v1/techniques_ie3.tsv', 'w', encoding='utf-8', newline='\n').write(
    '# id\tseuils_utilisations_par_niveau\tevolution\tnom\n' +
    ''.join('%d\t%s\t%s\t%s\n' % (o[1], o[2], o[3], o[4]) for o in out))
print('cs moves', len(rows), 'spirits', len(spirits), 'equipment', len(equips), 'ie3 moves', len(out),
      'ie3 with growth', sum(1 for o in out if o[2] != '0'))
