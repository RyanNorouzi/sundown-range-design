"""Check every SVG in icons/ and screens/ against the brief's format rules."""
import os, re, json, xml.etree.ElementTree as ET
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ok = bad = 0; biggest = (0, '')
idx = {e['file'] for e in json.load(open(os.path.join(root, 'index.json'), encoding='utf-8'))}
for d in ('icons', 'screens'):
    for f in sorted(os.listdir(os.path.join(root, d))):
        p = os.path.join(root, d, f); s = open(p, encoding='utf-8').read(); n = os.path.getsize(p)
        e = ET.fromstring(s); probs = []
        if not e.get('viewBox'): probs.append('no viewBox')
        if n >= 40000: probs.append(f'{n} B')
        for k in ('<script', 'href', '<filter', 'filter=', '<image', '@import', 'url(http'):
            if k in s: probs.append(k)
        for fam in re.findall(r'font-family="([^"]+)"', s):
            for part in fam.split(','):
                if part.strip().strip("'") not in ('Arial Black', 'Impact', 'Georgia', 'Arial', 'sans-serif', 'serif'): probs.append('font ' + part)
        if f'{d}/{f}' not in idx: probs.append('not in index.json')
        biggest = max(biggest, (n, f))
        if probs: bad += 1; print(f, probs)
        else: ok += 1
print('ok', ok, 'bad', bad, 'largest', biggest)
