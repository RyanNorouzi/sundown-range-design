"""Builds every brand piece: python build.py [brand ids...] [--sheet NAME] [--no-svg]
Writes SVGs to ../<brand-id>/, index.json and index.html at ../, preview sheets to ../_preview/."""
import json
import os
import re
import sys
import svg
from svg import Doc, R, T, G, P, El, f1
import lib
import raster
from PIL import Image, ImageDraw

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
MODULES = ['brands_a', 'brands_b', 'brands_c', 'brands_d', 'brands_e']


def all_brands():
    out = []
    for m in MODULES:
        try:
            mod = __import__(m)
        except ModuleNotFoundError as e:
            if e.name == m:
                continue
            raise
        out += mod.BRANDS
    return out


def palette_into(b, d):
    cols = [(b.c1, 'PRIMARY'), (b.c2, 'SECONDARY'), (b.acc, 'ACCENT')]
    d.add(R(0, 0, 120, 60, fill='#f4f2ee'))
    for i, (c, lab) in enumerate(cols):
        x = 4 + i * 38.7
        d.add(R(x, 4, 35, 36, fill=c, stroke='#00000022' if False else None))
        d.add(R(x, 4, 35, 36, fill='none', stroke='#000', stroke_width=0.2, opacity=0.3))
        d.add(T(lab, 'arial-b', 2.6, x, 46, fill='#333', anchor='start', track=0.3))
        d.add(T(c.upper(), 'arial', 3.2, x, 52, fill='#111', anchor='start'))
    d.add(T(b.name.upper(), 'arial-b', 2.4, 4, 57.5, fill='#777', anchor='start', track=0.2, maxw=112))


def build_brand(b, write=True):
    docs = {}
    def mk(kind, w, h, title, fn):
        d = Doc(w, h, '%s %s' % (b.name, title))
        svg.CUR_DOC = d
        fn(d)
        svg.CUR_DOC = None
        docs[kind] = d
    mk('logo', b.logo_box[0], b.logo_box[1], 'logo', b.logo)
    mk('sign', lib.SIGN_W, lib.SIGN_H, 'shopfront sign', b.sign)
    mk('hanging', b.hang_box[0], b.hang_box[1], 'hanging sign', b.hang)
    mk('palette', 120, 60, 'palette', lambda d: palette_into(b, d))
    mk('vehicle', lib.VAN_W, lib.VAN_H, 'vehicle side', b.van)
    entries = []
    folder = os.path.join(OUT, b.id)
    os.makedirs(folder, exist_ok=True)
    sizes = {'logo': None, 'sign': [6.0, 0.9], 'hanging': list(b.hang_real), 'palette': None, 'vehicle': [7.0, 2.4]}
    where = {
        'logo': 'brand mark; reuse on uniforms, cups, receipts, door glass. ' + b.where,
        'sign': 'shopfront fascia over the entrance. ' + b.where,
        'hanging': 'small sign on a bracket or chains beside the door, or over a counter. ' + b.where,
        'palette': 'colour reference for anything else made for this business',
        'vehicle': 'side of the firm\'s van or lorry body (left side; mirror for the right). ' + b.where,
    }
    for kind, doc in docs.items():
        xml = doc.xml()
        fn = '%s/%s-%s.svg' % (b.id, b.id, kind)
        problems = check(xml)
        if write:
            with open(os.path.join(OUT, fn), 'w', encoding='utf-8') as f:
                f.write(xml)
        entries.append({'id': '%s-%s' % (b.id, kind), 'file': fn, 'kind': kind, 'brand': b.name, 'business': b.kind,
                        'era': b.era, 'where_used': where[kind], 'real_size_metres': sizes[kind],
                        'colours': [b.c1, b.c2, b.acc], 'notes': b.notes if kind in ('logo',) else (b.piece_notes.get(kind, '') if hasattr(b, 'piece_notes') else ''),
                        'bytes': len(xml.encode()), 'problems': problems})
    return docs, entries


def check(xml):
    p = []
    if len(xml.encode()) > 40 * 1024:
        p.append('over 40 KB')
    for bad in ('<script', '<filter', 'xlink:href="http', '<image', '<text', '<foreignObject', 'url(http'):
        if bad in xml:
            p.append('contains ' + bad)
    if 'viewBox' not in xml:
        p.append('no viewBox')
    return p


def sheet(brands, all_docs, name):
    """contact sheet: per brand one row: logo on light + dark, sign, sign at in-game 20 m size, hanging, van"""
    rows = []
    for b in brands:
        docs = all_docs[b.id]
        logo_l = raster.render(docs['logo'], 150 if docs['logo'].w <= docs['logo'].h * 1.3 else 230, bg='#f2efe8')
        logo_d = raster.render(docs['logo'], logo_l.width, bg='#1b1d22')
        sign = raster.render(docs['sign'], 900, bg='#9a9a9a')
        sign20 = raster.render(docs['sign'], 330, bg='#9a9a9a')
        hang = raster.render(docs['hanging'], 160 if docs['hanging'].w < docs['hanging'].h * 1.4 else 220, bg='#c9c4b8')
        van = raster.render(docs['vehicle'], 560, bg='#9a9a9a')
        W = 20 + logo_l.width * 2 + 10 + 900 + 20
        H = max(logo_l.height, 0) + sign.height + 30 + van.height + 20
        H = max(H, logo_l.height + 20 + hang.height + 20)
        row = Image.new('RGB', (W, H), '#d8d8d8')
        dr = ImageDraw.Draw(row)
        dr.text((10, 2), '%s  (%s, %s)' % (b.name, b.kind, b.era), fill='#000')
        row.paste(logo_l, (10, 14)); row.paste(logo_d, (10 + logo_l.width, 14))
        row.paste(hang, (10, 14 + logo_l.height + 10))
        x0 = 20 + logo_l.width * 2
        row.paste(sign, (x0, 14))
        row.paste(sign20, (x0, 14 + sign.height + 8))
        row.paste(van, (x0 + 340, 14 + sign.height + 8))
        rows.append(row)
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows)
    out = Image.new('RGB', (W, H), '#ffffff')
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height
    os.makedirs(os.path.join(OUT, '_preview'), exist_ok=True)
    out.save(os.path.join(OUT, '_preview', name + '.png'))
    return out.size


def write_index(entries):
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=1)
    by = {}
    for e in entries:
        by.setdefault(e['brand'], []).append(e)
    parts = ['<!doctype html><meta charset="utf-8"><title>Sundown Range - brands and shopfronts</title>',
             '<style>body{font:14px Arial,sans-serif;margin:16px;background:#e9e7e2;color:#222}h2{margin:28px 0 6px;font-size:17px}'
             '.b{display:grid;grid-template-columns:1fr 1fr;gap:8px}.c{padding:12px}.l{background:#f6f4ef}.d{background:#18191d;color:#ccc}'
             '.c img{display:block;max-width:100%;margin:0 0 10px}.s{max-height:150px}.v{width:100%}.small{font-size:12px;color:#666}'
             '.row{display:flex;gap:12px;align-items:flex-end;flex-wrap:wrap}.row img{margin:0}</style>',
             '<h1>Sundown Range: brands and shopfronts</h1><p>Each business is shown twice: on a light ground (left) and a dark ground (right). '
             'Order in each panel: logo, hanging sign and palette; shopfront sign (6 x 0.9 m); vehicle side (7 x 2.4 m).</p>']
    for brand, es in by.items():
        k = {e['kind']: e for e in es}
        e0 = es[0]
        parts.append('<h2>%s</h2><div class="small">%s &middot; %s &middot; colours %s</div><div class="b">' % (
            brand, e0['business'], e0['era'], ' '.join(e0['colours'])))
        for cls in ('l', 'd'):
            parts.append('<div class="c %s"><div class="row"><img class="s" src="%s" style="height:110px"><img src="%s" style="height:110px"><img src="%s" style="height:70px"></div>'
                         '<img class="v" src="%s"><img class="v" src="%s"></div>' % (
                             cls, k['logo']['file'], k['hanging']['file'], k['palette']['file'], k['sign']['file'], k['vehicle']['file']))
        parts.append('</div>')
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts))


def main():
    args = sys.argv[1:]
    name = 'sheet'
    if '--sheet' in args:
        i = args.index('--sheet'); name = args[i + 1]; del args[i:i + 2]
    nosheet = '--no-sheet' in args
    args = [a for a in args if a != '--no-sheet']
    brands = all_brands()
    sel = [b for b in brands if not args or b.id in args]
    all_docs = {}
    entries = []
    for b in brands:
        docs, es = build_brand(b, write=(b in sel))
        all_docs[b.id] = docs
        entries += es
    write_index(entries)
    for e in entries:
        if e['problems'] or e['bytes'] > 30000:
            print(e['file'], e['bytes'], e['problems'])
    if sel and not nosheet:
        print(sheet(sel, all_docs, name))


if __name__ == '__main__':
    main()
