"""Writes index.json and index.html for the story folder from the JSON content files.
Run: python -I tools/build_index.py <folder>"""
import json, sys, os, html

root = sys.argv[1]
J = lambda f: json.load(open(os.path.join(root, f), encoding='utf-8'))
E = html.escape
index, pieces = [], []   # pieces: (id, title, html body)

chars = J('characters.json')['characters']
names = {c['id']: c['name'] for c in chars}
names['player'] = 'You'
def who(w): return names.get(w, w.replace('npc_', '').replace('_', ' ').title())

for c in chars:
    index.append({'id': c['id'], 'file': 'characters.json', 'kind': 'character',
                  'where_used': c['where'], 'real_size_metres': None, 'colours': None,
                  'notes': f"Body kind '{c['body_kind']}'. {c['role']}"})
    body = (f"<p class=meta>{E(c['role'])}</p><dl><dt>Wants</dt><dd>{E(c['wants'])}</dd>"
            f"<dt>Secret</dt><dd>{E(c['secret'])}</dd><dt>Voice</dt><dd>{E(c['voice'])}</dd>"
            f"<dt>Tics</dt><dd>{E('; '.join(c['tics']))}</dd></dl><ul class=lines>"
            + ''.join(f'<li>{E(s)}</li>' for s in c['sample_lines']) + '</ul>')
    pieces.append(('Characters', c['id'], c['name'], body))

for f in ('missions_act1.json', 'missions_act2.json', 'missions_act3.json'):
    act = J(f)
    for m in act['missions']:
        index.append({'id': m['id'], 'file': f, 'kind': 'mission', 'where_used': '; '.join(m['places']),
                      'real_size_metres': None, 'colours': None,
                      'notes': f"Act {act['act']}, giver {m['giver']}, {m['wanted_stars']} stars, ${m['pay']['cash']:,}. Needs: {m['new_glue']}"})
        body = (f"<p class=meta>Act {act['act']} · {E(m['type'])} · giver {E(who(m['giver']))} · "
                f"{m['wanted_stars']} stars · ${m['pay']['cash']:,} ({E(m['pay']['note'])})</p>"
                f"<p>{E(m['summary'])}</p><b>Steps</b><ol>" + ''.join(f'<li>{E(s)}</li>' for s in m['steps'])
                + '</ol><b>Fails if</b><ul>' + ''.join(f'<li>{E(s)}</li>' for s in m['fail'])
                + f"</ul><p class=meta>Uses: {E(', '.join(m['uses']))}. New glue: {E(m['new_glue'])}</p><ul class=lines>"
                + ''.join(f"<li><b>{E(who(l['who']))}:</b> {E(l['text'])}</li>" for l in m['lines']) + '</ul>')
        pieces.append((f"Missions, act {act['act']}: {act['act_title']}", m['id'], m['title'], body))

for f, kind, where in (('taxi_lines.json', 'taxi_lines', 'Copper Cab passenger seat, during taxi shifts'),
                       ('passersby.json', 'passerby_remarks', 'People on the streets, port, beach and airport')):
    for g, arr in J(f)['groups'].items():
        gid = f"{f.split('.')[0]}_{g}"
        index.append({'id': gid, 'file': f, 'kind': kind, 'where_used': where, 'real_size_metres': None,
                      'colours': None, 'notes': f'{len(arr)} lines, group "{g}"'})
        pieces.append((('Taxi passenger lines' if kind == 'taxi_lines' else 'Passer-by remarks'), gid,
                       f'{g} ({len(arr)})', '<ol class=lines>' + ''.join(f'<li>{E(s)}</li>' for s in arr) + '</ol>'))

pr = J('police_radio.json')
index.append({'id': 'police_radio', 'file': 'police_radio.json', 'kind': 'police_radio', 'where_used': 'Radio line on screen while wanted',
              'real_size_metres': None, 'colours': None, 'notes': f"{len(pr['calls'])} calls keyed by event"})
pieces.append(('Police radio', 'police_radio', f"{len(pr['calls'])} calls",
               '<ol class=lines>' + ''.join(f"<li><span class=tag>{E(c['event'])}</span> <b>{E(c['speaker'])}:</b> {E(c['text'])}</li>" for c in pr['calls']) + '</ol>'))

nw = J('news.json')['items']
index.append({'id': 'news', 'file': 'news.json', 'kind': 'news', 'where_used': 'Phone, radio bulletins, newspapers in the world (text only)',
              'real_size_metres': None, 'colours': None, 'notes': f'{len(nw)} items, each with a trigger'})
for n in nw:
    pieces.append(('News that reacts', n['id'], n['headline'],
                   f"<p class=meta><span class=tag>{E(n['trigger'])}</span> {E(n['condition'])} · {E(n['outlet'])}</p>"
                   + ''.join(f'<p>{E(b)}</p>' for b in n['body'])))

for s in J('radio.json')['stations']:
    index.append({'id': 'radio_' + s['id'], 'file': 'radio.json', 'kind': 'radio_station', 'where_used': 'Car, boat and penthouse radio',
                  'real_size_metres': None, 'colours': None, 'notes': f"{s['name']} {s['frequency']}: {s['music']}"})
    body = f"<p class=meta>{E(s['frequency'])} · {E(s['music'])}</p><b>Idents</b><ul class=lines>" + ''.join(f'<li>{E(t)}</li>' for t in s['idents']) + '</ul>'
    for h in s['hosts']:
        body += f"<b>{E(h['name'])}</b> <span class=meta>{E(h['voice'])}</span><ul class=lines>" + ''.join(f'<li>{E(t)}</li>' for t in h['lines']) + '</ul>'
    for a in s['adverts']:
        body += f"<b>Advert: {E(a['advertiser'])}</b><ul class=lines>" + ''.join(f'<li>{E(t)}</li>' for t in a['lines']) + '</ul>'
    pieces.append(('Radio stations', 'radio_' + s['id'], s['name'], body))

json.dump(index, open(os.path.join(root, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

out, section = [], None
for sec, pid, title, body in pieces:
    if sec != section:
        out.append(f'<h2>{E(sec)}</h2>'); section = sec
    cell = f'<h3>{E(title)} <small>{E(pid)}</small></h3>{body}'
    out.append(f'<div class=row id="{E(pid)}"><div class="cell light">{cell}</div><div class="cell dark">{cell}</div></div>')

page = f"""<!doctype html><html lang=en><meta charset=utf-8><title>Sundown Range: story, missions and voices</title>
<style>
body{{margin:0;font:15px/1.45 Georgia,serif;background:#8a8a8a;color:#111}}
header{{padding:16px 20px;background:#222;color:#eee;font-family:Arial,sans-serif}}
h2{{font-family:"Arial Black",Arial,sans-serif;margin:28px 20px 8px;color:#111}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:0 20px 10px}}
.cell{{padding:12px 16px}} .light{{background:#f6f3ec;color:#1b1b1b}} .dark{{background:#16181c;color:#e8e4da}}
h3{{font-family:Arial,sans-serif;margin:0 0 6px;font-size:17px}} small{{font-weight:normal;opacity:.6;font-size:12px}}
.meta{{opacity:.75;font-size:13px;font-family:Arial,sans-serif}} .tag{{font-family:monospace;font-size:12px;padding:0 4px;border:1px solid currentColor;border-radius:3px}}
ul.lines,ol.lines{{margin:6px 0 10px;padding-left:22px}} dl{{margin:4px 0}} dt{{font-weight:bold;font-family:Arial,sans-serif;font-size:13px}} dd{{margin:0 0 4px 12px}}
.light b{{color:#7a2e12}} .dark b{{color:#f0b25a}}
</style>
<header><b>Sundown Range: story, missions and voices</b> (agent 5). Every piece shown on a light and a dark background.
Source files: characters.json, missions_act1-3.json, taxi_lines.json, passersby.json, police_radio.json, news.json, radio.json.</header>
{''.join(out)}
</html>"""
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(page)
print(len(index), 'index entries;', len(pieces), 'pieces; html', len(page) // 1024, 'KB')
