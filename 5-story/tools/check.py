"""Checks the story JSON: valid files, required counts, every line under 90 characters,
headlines under 60, mission fields present, speakers known, no duplicate lines.
Run: python -I tools/check.py <folder>"""
import json, sys, os, collections

root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(os.path.join(root, f), encoding='utf-8'))
problems, lines = [], []

def line(where, text, limit=89):
    lines.append((where, text))
    if len(text) > limit:
        problems.append(f'TOO LONG ({len(text)}>{limit}) {where}: {text}')

ch = J('characters.json')['characters']
ids = {c['id'] for c in ch}
if len(ch) != 12: problems.append(f'characters: {len(ch)} not 12')
for c in ch:
    for k in ('id', 'name', 'role', 'wants', 'voice', 'tics', 'sample_lines', 'body_kind'):
        if k not in c: problems.append(f'character {c.get("id")} missing {k}')
    for i, s in enumerate(c['sample_lines']): line(f'characters/{c["id"]}/{i}', s)

minor = set()
missions = []
for f in ('missions_act1.json', 'missions_act2.json', 'missions_act3.json'):
    missions += J(f)['missions']
if len(missions) != 30: problems.append(f'missions: {len(missions)} not 30')
for m in missions:
    for k in ('id', 'title', 'giver', 'steps', 'places', 'fail', 'pay', 'lines', 'uses', 'new_glue'):
        if k not in m: problems.append(f'mission {m.get("id")} missing {k}')
    if m['giver'] not in ids: problems.append(f'mission {m["id"]} giver {m["giver"]} unknown')
    for i, l in enumerate(m['lines']):
        line(f'{m["id"]}/{i}', l['text'])
        if l['who'] not in ids and l['who'] != 'player': minor.add(l['who'])
if len({m['id'] for m in missions}) != 30: problems.append('duplicate mission ids')

def groups(f, want):
    g = J(f)['groups']; n = 0
    for k, arr in g.items():
        for i, s in enumerate(arr): line(f'{f}/{k}_{i+1}', s); n += 1
    if n != want: problems.append(f'{f}: {n} lines, want {want}')
    return n
groups('taxi_lines.json', 200)
groups('passersby.json', 150)

pr = J('police_radio.json')['calls']
if len(pr) != 60: problems.append(f'police radio: {len(pr)} not 60')
for c in pr: line(f'police/{c["id"]}', c['text'])

nw = J('news.json')['items']
if len(nw) != 40: problems.append(f'news: {len(nw)} not 40')
for n in nw:
    if not n.get('trigger'): problems.append(f'news {n["id"]} has no trigger')
    line(f'news/{n["id"]}/headline', n['headline'], 59)
    for i, b in enumerate(n['body']): line(f'news/{n["id"]}/{i}', b)

st = J('radio.json')['stations']
if len(st) != 5: problems.append(f'radio: {len(st)} stations not 5')
for s in st:
    for i, t in enumerate(s['idents']): line(f'radio/{s["id"]}/ident{i}', t)
    for h in s['hosts']:
        for i, t in enumerate(h['lines']): line(f'radio/{s["id"]}/{h["name"]}/{i}', t)
    for a in s['adverts']:
        for i, t in enumerate(a['lines']): line(f'radio/{s["id"]}/ad/{a["advertiser"]}/{i}', t)

seen = collections.defaultdict(list)
for w, t in lines: seen[t.strip().lower()].append(w)
dups = {t: w for t, w in seen.items() if len(w) > 1}
for t, w in dups.items(): problems.append(f'DUPLICATE x{len(w)}: "{t}" at {", ".join(w)}')

for w, t in lines:
    if '—' in t: problems.append(f'em dash at {w}')

print(f'{len(lines)} lines checked; longest {max(len(t) for _, t in lines)} chars')
print('minor speakers:', ', '.join(sorted(minor)))
print('\n'.join(problems) if problems else 'NO PROBLEMS')
