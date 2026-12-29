"""Builds index.json and index.html from the two manifests. Run after icons.py and screens.py."""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
icons = json.load(open(os.path.join(HERE, 'icons-manifest.json'), encoding='utf-8'))
screens = json.load(open(os.path.join(HERE, 'screens-manifest.json'), encoding='utf-8'))
extra = [
    dict(id='tokens', file='tokens.json', kind='tokens', where_used='Every screen: colours, type scale, spacing, shapes, icon rules',
         real_size_metres=None, colours=['#0e1114', '#151a1f', '#1f262d', '#f4efe4', '#b9b2a4', '#ffb454', '#ff4b3a', '#5fd07a', '#3fb6a8', '#3d8bff'],
         notes='Contrast ratios measured with build/contrast.py on panel #151a1f.'),
    dict(id='ui-kit', file='ui-kit.html', kind='reference/html', where_used='Developer reference: tokens as CSS for the DOM HUD (src/ui, src/road/jobs/phone.js)',
         real_size_metres=None, colours=['#0e1114', '#151a1f', '#f4efe4', '#ffb454', '#5fd07a', '#3d8bff'],
         notes='Static HTML/CSS, no script. Cut-corner panel via clip-path; text outline via -webkit-text-stroke + paint-order.'),
]
items = extra + screens + icons
for it in items: it.pop('size_bytes', None)
with open(os.path.join(ROOT, 'index.json'), 'w', encoding='utf-8') as fh:
    json.dump([{k: it[k] for k in ('id', 'file', 'kind', 'where_used', 'real_size_metres', 'colours', 'notes')} for it in items], fh, indent=1, ensure_ascii=False)

E = html.escape
css = '''body{margin:0;font:14px/1.4 Arial;background:#2a2d31;color:#f4efe4}
header{padding:24px 32px;background:#0e1114}h1{font:28px 'Arial Black',Arial;margin:0 0 6px}h2{font:20px 'Arial Black',Arial;margin:32px 32px 12px}
p{margin:0;max-width:900px;color:#b9b2a4}a{color:#ffb454}
.pair{display:flex;gap:0;margin:0 32px 18px;border-radius:8px;overflow:hidden}
.pair>div{flex:1;padding:16px;display:flex;justify-content:center;align-items:center}
.light{background:#ece6da}.dark{background:#151a1f}
.busy{background:repeating-linear-gradient(115deg,#e9e4d6 0 14px,#c86a3a 14px 30px,#3d6f93 30px 44px,#fafafa 44px 52px)}
.cap{margin:0 32px 4px;font-weight:bold}.cap small{font-weight:normal;color:#b9b2a4}
.icons{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:0 32px}
.ic{background:#1f262d;border-radius:8px;padding:8px;text-align:center;font-size:12px}
.ic .row{display:flex;justify-content:center;gap:4px;margin-bottom:6px}
.ic .row span{display:flex;align-items:center;justify-content:center;width:68px;height:60px;border-radius:6px}
.sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:middle;border:1px solid #0006;margin-right:2px}
img.scr{max-width:100%;height:auto;display:block}'''
out = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>4-screens: Sundown Range screens and icons</title><style>{css}</style></head><body>']
out.append('<header><h1>Sundown Range: screens and icons</h1><p>Agent 4 output. Every piece on light and on dark; screens also on a busy stripe that stands in for the moving 3D picture. '
           f'{len(screens)} screens and cards, {len(icons)} icons. Tokens: <a href="tokens.json">tokens.json</a>. CSS reference: <a href="ui-kit.html">ui-kit.html</a>. Notes: <a href="NOTES.md">NOTES.md</a>.</p></header>')
# tokens swatches
tok = json.load(open(os.path.join(ROOT, 'tokens.json'), encoding='utf-8'))
sw = []
def walk(d, pre=''):
    for k, v in d.items():
        if isinstance(v, dict) and 'value' in v: sw.append((pre + k, v['value']))
        elif isinstance(v, dict): walk(v, pre + k + '.')
        elif isinstance(v, str) and v.startswith('#'): sw.append((pre + k, v))
walk(tok['colour'])
out.append('<h2>Colour tokens</h2><div class="icons">' + ''.join(
    f'<div class="ic"><div style="height:36px;border-radius:6px;background:{v};border:1px solid #0008"></div>{E(n)}<br><small>{v}</small></div>' for n, v in sw) + '</div>')
order = ['screen/phone', 'screen/map', 'screen/pause', 'screen/shop', 'card/briefing', 'card/results', 'screen/hud']
names = {'screen/phone': 'Phone (292 x 520, drawn 1:1 at 720p)', 'screen/map': 'Maps (1280 x 720)', 'screen/pause': 'Pause menu (1280 x 720)',
         'screen/shop': 'Shop screens (1280 x 720)', 'card/briefing': 'Mission briefing cards', 'card/results': 'Mission results cards', 'screen/hud': 'HUD strip'}
for k in order:
    grp = [s for s in screens if s['kind'] == k]
    out.append(f'<h2>{E(names[k])}</h2>')
    if k == 'screen/phone':
        for bg in ('light', 'dark', 'busy'):
            out.append(f'<p class="cap" style="margin-top:8px">on {bg}</p><div class="pair"><div class="{bg}" style="gap:16px;flex-wrap:wrap">' +
                       ''.join(f'<img src="{s["file"]}" width="220" alt="{E(s["id"])}" title="{E(s["id"])}">' for s in grp) + '</div></div>')
        for s in grp: out.append(f'<p class="cap">{E(s["id"])} <small>{E(s["where_used"])}. {E(s["notes"])}</small></p>')
        continue
    for s in grp:
        wide = 'screen/map' in k or 'pause' in k or 'shop' in k
        out.append(f'<p class="cap">{E(s["id"])} <small>{E(s["where_used"])}. {E(s["notes"])}</small></p>')
        if wide:
            out.append(f'<div class="pair"><div class="light"><img class="scr" src="{s["file"]}" alt=""></div><div class="dark"><img class="scr" src="{s["file"]}" alt=""></div></div>')
            out.append(f'<div class="pair"><div class="busy"><img class="scr" style="max-width:900px" src="{s["file"]}" alt=""></div></div>')
        else:
            out.append(f'<div class="pair"><div class="light"><img src="{s["file"]}" alt=""></div><div class="dark"><img src="{s["file"]}" alt=""></div><div class="busy"><img src="{s["file"]}" alt=""></div></div>')
cats = [('weapon', 'Weapons'), ('vehicle', 'Vehicles'), ('job', 'Jobs and phone apps'), ('place', 'Places and map markers'), ('status', 'Police and status')]
for c, n in cats:
    grp = [i for i in icons if i['kind'] == 'icon/' + c]
    out.append(f'<h2>Icons: {n} ({len(grp)})</h2><div class="icons">')
    for i in grp:
        f = i['file']
        out.append(f'<div class="ic" title="{E(i["notes"])}"><div class="row"><span class="light"><img src="{f}" width="48" height="48" alt=""></span>'
                   f'<span class="dark"><img src="{f}" width="48" height="48" alt=""></span></div><div class="row"><span class="busy" style="height:36px">'
                   f'<img src="{f}" width="24" height="24" alt=""></span><span class="dark" style="height:36px"><img src="{f}" width="24" height="24" alt=""></span></div>'
                   f'<b>{E(i["id"])}</b><br>{E(i["name"])}</div>')
    out.append('</div>')
out.append('<p style="margin:32px">Generated by build/index.py.</p></body></html>')
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write('\n'.join(out))
print(len(items), 'entries')
