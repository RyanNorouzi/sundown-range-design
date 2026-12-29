"""Sundown Range screens: phone apps, maps, pause, shops, mission cards, HUD strip.
Every SVG is self-contained: icon geometry from icons.py is inlined, no links, no scripts, no filters.
Run: python build/screens.py   (writes screens/*.svg and build/screens-manifest.json)
"""
import json, os, re, sys, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons import ICONS, star_pts  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'screens')
ICON = {i['id']: i['body'] for i in ICONS}

INK, PANEL, RAISED, LINE = '#0e1114', '#151a1f', '#1f262d', '#323b44'
TXT, TXT2, DIS, ONA = '#f4efe4', '#b9b2a4', '#6f6a61', '#1b1208'
AMB, AMB_D, RED, RED_D, GRN, TEAL, PBLUE = '#ffb454', '#d9803a', '#ff4b3a', '#b3261e', '#5fd07a', '#3fb6a8', '#3d8bff'
VIO, COR, SKY, PORT = '#b48cff', '#ff7a59', '#6fb3ff', '#2c6480'
FD = "'Arial Black', Impact, Arial"
FN = "Impact, 'Arial Black', Arial"
FB = 'Arial'
FV = 'Georgia'
MAPC = dict(sea='#17394d', shallow='#1f4d63', land='#2a2620', desert='#4a3a28', block='#3a352d', block_hi='#4b443a',
            road='#8c8577', major='#d8cdb8', hwy=AMB, park='#2f4a32', restricted='#5a2420')

def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def T(x, y, s, size=15, f=FB, w=None, c=TXT, a=None, ls=None, o=None, op=None, italic=False):
    at = f' font-size="{size}" font-family="{f}"'
    if w: at += f' font-weight="{w}"'
    if italic: at += ' font-style="italic"'
    if a: at += f' text-anchor="{a}"'
    if ls: at += f' letter-spacing="{ls}"'
    if op is not None: at += f' fill-opacity="{op}"'
    if o: at += f' stroke="{INK}" stroke-width="{o}" stroke-linejoin="round" paint-order="stroke"'
    return f'<text x="{x}" y="{y}" fill="{c}"{at}>{esc(s)}</text>'
def LABEL(x, y, s, c=TXT2, a=None, size=12):
    return T(x, y, s.upper(), size, FB, 'bold', c, a, '1.4')
def rect(x, y, w, h, fill, rx=0, op=None, stroke=None, sw=1, extra=''):
    r = f' rx="{rx}"' if rx else ''
    o = f' fill-opacity="{op}"' if op is not None else ''
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{r} fill="{fill}"{o}{s}{extra}/>'
def cut(x, y, w, h, c=14, fill=PANEL, op=0.94, rule=None, stroke=None):
    d = f'M{x} {y}H{x + w - c}L{x + w} {y + c}V{y + h}H{x}Z'
    s = f'<path d="{d}" fill="{fill}"' + (f' fill-opacity="{op}"' if op < 1 else '') + (f' stroke="{stroke}" stroke-width="1"' if stroke else '') + '/>'
    if rule: s += f'<path d="M{x} {y + 1.5}H{x + w - c - 1.5}" stroke="{rule}" stroke-width="3"/>'
    return s
def icon(id_, x, y, size=24):
    k = size / 24
    return (f'<g transform="translate({x} {y}) scale({k:g})" fill="#f4efe4" stroke="#0e1114" stroke-width="1.5" '
            f'stroke-linejoin="round" stroke-linecap="round" paint-order="stroke">{ICON[id_]}</g>')
def kw(label): return 12 + sum(5 if c == ' ' else 10.4 for c in label)
def key(x, y, label, fill=TXT, col=INK, h=20):
    w = kw(label)
    return rect(x, y - h + 5, w, h, fill, 4) + T(x + w / 2, y, label, 13, FD, None, col, 'middle'), w
def keycap(x, y, label, fill=TXT, col=INK):
    return key(x, y, label, fill, col)[0]
def hint(x, y, pairs, a='start', c=TXT2, size=13):
    """Key hints like [E] START  [Q] DECLINE. Returns svg; widths estimated."""
    out = ''; cx = x
    if a == 'end':
        tot = sum(kw(k) + 7 + 9.4 * len(t) + 18 for k, t in pairs) - 18
        cx = x - tot
    for k, t in pairs:
        s, w = key(cx, y, k)
        out += s + T(cx + w + 7, y, t.upper(), size, FB, 'bold', c, None, '1')
        cx += w + 7 + 9.4 * len(t) + 18
    return out
def bar(x, y, w, frac, col=AMB, h=6, bg='#323b44'):
    return rect(x, y, w, h, bg, h / 2) + rect(x, y, max(h, w * frac), h, col, h / 2)
def stars(x, y, n_on, size=22, gap=4, lost=False):
    out = ''
    for i in range(5):
        ids = 's-star-full' if i < n_on else 's-star-empty'
        if lost and i < n_on: ids = 's-star-lost'
        out += icon(ids, x + i * (size + gap), y, size)
    return out
def svg(w, h, body, defs='', title=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<title>{esc(title)}</title>' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')

# ------------------------------------------------------------------ PHONE
PW, PH = 292, 520
PHONE_DEFS = ('<linearGradient id="pb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b3f42"/>'
              '<stop offset=".4" stop-color="#101214"/><stop offset="1" stop-color="#26292b"/></linearGradient>'
              '<radialGradient id="wp" cx=".8" cy="0" r="1.25"><stop offset="0" stop-color="#d9803a"/>'
              '<stop offset=".34" stop-color="#8c3a34"/><stop offset=".72" stop-color="#23303f"/><stop offset="1" stop-color="#10171e"/></radialGradient>'
              '<clipPath id="scr"><rect x="11" y="11" width="270" height="498" rx="28"/></clipPath>')
def phone(inner, foot, wall=False, cash='$1,240', extra_defs='', dark_status=False):
    b = rect(0, 0, PW, PH, 'url(#pb)', 38) + rect(.75, .75, PW - 1.5, PH - 1.5, 'none', 37.5, stroke='#ffffff', sw=1.5, extra=' stroke-opacity=".16"')
    b += rect(11, 11, 270, 498, 'url(#wp)' if wall else '#10171e', 28)
    b += f'<g clip-path="url(#scr)">{inner}</g>'
    b += rect(114, 19, 64, 18, '#07090a', 9)
    st = ''
    if dark_status: st += rect(22, 19, 84, 20, INK, 10, .7) + rect(186, 19, 84, 20, INK, 10, .7)
    b += st + T(34, 34, '07:42', 14, FB, 'bold') + T(258, 34, cash, 14, FB, 'bold', TXT, 'end')
    if foot: b += T(146, 497, foot, 12, FB, 'bold', TXT2, 'middle', '1')
    return b, PHONE_DEFS + extra_defs
def header(title, col, ic):
    return rect(23, 50, 36, 36, col, 9) + icon(ic, 29, 56, 24) + T(70, 76, title, 21, FD)
def prow(y, title, sub, ic, n=None, right=None, sel=False, h=52, col=AMB, rcol=TXT2):
    s = rect(21, y, 250, h, RAISED, 12)
    if sel: s += rect(21, y, 250, h, col, 12, .18) + rect(21, y + 8, 3, h - 16, col)
    x = 33
    if n is not None:
        s += rect(x, y + h / 2 - 12, 24, 24, col if sel else TXT, 7) + T(x + 12, y + h / 2 + 5, str(n), 14, FD, None, ONA, 'middle'); x += 32
    if ic: s += icon(ic, x, y + h / 2 - 12, 24); x += 32
    if sub:
        s += T(x, y + h / 2 - 3, title, 15, FB, 'bold') + T(x, y + h / 2 + 15, sub, 14, FB, None, TXT2)
    else:
        s += T(x, y + h / 2 + 5, title, 15, FB, 'bold')
    if right: s += T(261, y + (h / 2 - 3 if sub else h / 2 + 5), right, 12, FB, 'bold', rcol, 'end', '1')
    return s

SCREENS = []
def add(id_, kind, w, h, body, defs, where, notes, title):
    SCREENS.append(dict(id=id_, kind=kind, w=w, h=h, svg=svg(w, h, body, defs, title), where=where, notes=notes))

def phone_home():
    inner = T(146, 120, '07:42', 66, FN, None, TXT, 'middle') + LABEL(146, 144, 'Tuesday 14 June  ·  31°C  ·  clear', TXT, 'middle')
    apps = [('JOBS', AMB, 'app-jobs'), ('MAP', TEAL, 'app-map'), ('MESSAGES', SKY, 'app-messages'),
            ('BANK', GRN, 'app-bank'), ('CAMERA', COR, 'app-camera'), ('MUSIC', VIO, 'app-music')]
    for i, (n, c, ic) in enumerate(apps):
        x, y = 23 + (i % 3) * 85, 166 + (i // 3) * 95
        inner += cut(x, y, 76, 86, 12, PANEL, .9, c) + icon(ic, x + 20, y + 14, 36)
        inner += T(x + 38, y + 72, n, 12, FB, 'bold', TXT, 'middle', '.6') + T(x + 8, y + 22, str(i + 1), 12, FD, None, c)
        if n == 'MESSAGES': inner += rect(x + 54, y + 8, 18, 18, RED_D, 9) + T(x + 63, y + 21.5, '2', 12, FD, None, TXT, 'middle')
    inner += cut(23, 364, 246, 74, 12, PANEL, .92, SKY) + rect(35, 378, 34, 34, SKY, 17) + T(52, 401, 'M', 16, FD, None, ONA, 'middle')
    inner += T(80, 390, 'MASON', 14, FB, 'bold') + T(259, 390, '2 min', 12, FB, 'bold', TXT2, 'end')
    inner += T(80, 410, '“You up? Marina, ten', 14, FV, None, TXT) + T(80, 428, 'minutes.”', 14, FV, None, TXT)
    b, d = phone(inner, '[1]–[6] OPEN  ·  [M] PUT AWAY', wall=True)
    add('phone-home', 'screen/phone', PW, PH, b, d, 'Phone [M], home screen', 'Wallpaper keeps the game\'s sunset gradient; every label sits on an opaque tile.', 'Phone: home')

def phone_jobs():
    inner = header('JOBS', AMB, 'app-jobs')
    inner += cut(21, 98, 250, 112, 14, PANEL, 1, AMB) + LABEL(35, 122, 'On shift', AMB) + LABEL(245, 122, 'Pay ×1.3', AMB, 'end') + T(35, 148, 'COPPER CAB', 21, FD)
    inner += T(35, 168, 'Taxi driver  ·  rank CABBIE', 14, FB, None, TXT2) + bar(35, 180, 222, 7 / 12)
    inner += T(35, 202, '7 / 12 rides to NIGHT OWL', 14, FB, None, TXT)
    inner += prow(222, 'ASHFORD PARCEL', 'Courier · DRIVER', 'j-parcel', 1)
    inner += prow(280, 'COPPER CAB', 'Taxi · CABBIE · on shift', 'j-taxi-sign', 2, None, True)
    inner += prow(338, 'BAY SUPPLY CO.', 'Harbour · DECKHAND', 'j-anchor', 3)
    inner += prow(396, 'End shift', None, 'j-shift', 4, None, h=44)
    b, d = phone(inner, '[1]–[4] CHOOSE  ·  [M] PUT AWAY')
    add('phone-jobs', 'screen/phone', PW, PH, b, d, 'Phone [M] > Jobs; replaces the plain list in src/road/jobs/phone.js',
        'Uses real job names, ranks, STEPS and bonus maths from plan.js (rank 1 = x1.3).', 'Phone: jobs')

# ------------------------------------------------------------------ CITY MAP GEOMETRY (game coordinates)
XS = [1262, 1360, 1458, 1550, 1642, 1740, 1838]
ZS = [-210, -122, -38, 44, 126, 210, 298]
XN = ['CANYON ST', 'PINON ST', 'MESA ST', 'CENTRAL ST', 'JUNIPER ST', 'COPPER ST', 'SAGE ST']
ZN = ['N 3RD AVE', 'N 2ND AVE', 'N 1ST AVE', 'ASHFORD BLVD', 'S 1ST AVE', 'S 2ND AVE', 'S 3RD AVE']
SHORE = -262
def city_map(ox, oy, s, x0, z0, w, h, labels=True, lab_size=12, detail=True):
    """Draw Ashford City. (x0, z0) is the game coordinate at the map's top-left; s = px per metre."""
    X = lambda x: round(ox + (x - x0) * s, 1)
    Z = lambda z: round(oy + (z - z0) * s, 1)
    g = rect(ox, oy, w, h, MAPC['land'])
    # sea to the north, with the port quay and marina
    g += rect(ox, oy, w, max(0, Z(SHORE) - oy), MAPC['sea'])
    g += rect(ox, Z(SHORE) - 6 * s, w, 6 * s, MAPC['shallow'])
    g += rect(X(1405), Z(-330), (1612 - 1405) * s, (SHORE - -330) * s, MAPC['block'])  # container quay
    if detail:
        cols = [AMB, '#c4513c', '#3f7fa0', '#7a8a3c', '#a8a29a']
        k = 0
        for qx in range(1414, 1600, 14):
            for qz in (-322, -306):
                g += rect(X(qx), Z(qz), 11 * s, 6 * s, cols[k % 5]); k += 1
        for cx in (1440, 1520, 1590):
            g += rect(X(cx), Z(-352), 3 * s, 30 * s, TXT2)
    g += rect(X(1490), Z(-298), 30 * s, 14 * s, MAPC['block_hi'])  # Shed 4
    g += rect(X(1650), Z(-300), 140 * s, 5 * s, MAPC['road'])  # marina boardwalk
    for px in range(1660, 1790, 22):
        g += rect(X(px), Z(-342), 3 * s, 42 * s, MAPC['road'])
    # blocks
    for i in range(6):
        for j in range(6):
            a, b2 = XS[i] + 10, XS[i + 1] - 10
            c = ZS[j] + (17 if ZS[j] == 44 else 10); d = ZS[j + 1] - (17 if ZS[j + 1] == 44 else 10)
            fill = MAPC['block']
            if (i, j) == (1, 4): fill = MAPC['park']
            if (i, j) == (4, 2): fill = MAPC['block_hi']
            g += rect(X(a), Z(c), (b2 - a) * s, (d - c) * s, fill, 1.5)
    # roads
    for x in XS: g += rect(X(x) - max(1.5, 6 * s) / 2, Z(-262), max(1.5, 6 * s), (310 - -262) * s, MAPC['road'])
    for z in ZS:
        if z == 44: continue
        g += rect(X(1250), Z(z) - max(1.5, 6 * s) / 2, 600 * s, max(1.5, 6 * s), MAPC['road'])
    g += rect(X(1504) - 2, Z(-262), 4, 0, MAPC['road'])
    g += rect(ox, Z(44) - max(3, 11 * s) / 2, w, max(3, 11 * s), MAPC['hwy'])  # Ashford Blvd = the highway
    if labels:
        for x, n in zip(XS, XN):
            lw = len(n) * 7.6 + 12
            g += rect(X(x) - lw / 2, oy + h - 26, lw, 20, INK, 10, .88) + T(X(x), oy + h - 11, n, lab_size, FB, 'bold', MAPC['major'], 'middle')
        for z, n in zip(ZS, ZN):
            if z == 44: continue
            g += T(X(1270), Z(z) - 5, n, lab_size, FB, 'bold', MAPC['major'], None, '1')
        g += T(X(1270), Z(44) - 9, 'ASHFORD BLVD', lab_size + 1, FD, None, AMB, None, '1', o=3)
    return g, X, Z

def phone_map():
    inner = header('MAP', TEAL, 'app-map')
    m, X, Z = city_map(21, 96, .384, 1236, -372, 250, 236, labels=False)
    inner += f'<g clip-path="url(#mc)">{m}'
    route = [(1550, 70), (1550, -38), (1550, -226), (1504, -226), (1504, -284)]
    pts = ' '.join(f'{X(x)},{Z(z)}' for x, z in route)
    inner += f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    inner += f'<polyline points="{pts}" fill="none" stroke="{TEAL}" stroke-width="3.5" stroke-linejoin="round"/>'
    inner += icon('p-waypoint', X(1504) - 11, Z(-284) - 22, 22) + icon('p-home', X(1705) - 10, Z(-8) - 10, 20)
    inner += icon('p-ashford-port', X(1420) - 9, Z(-360), 18) + icon('p-marina', X(1720) - 10, Z(-362), 20)
    inner += f'<g transform="translate({X(1550)} {Z(70)})"><circle r="11" fill="{AMB}" fill-opacity=".25"/>' + icon('p-player', -9, -10, 18) + '</g>'
    inner += '</g>' + rect(21, 96, 250, 236, 'none', 12, stroke=LINE, sw=1)
    inner += LABEL(31, 116, 'Ashford City', TXT) if False else ''
    inner += cut(21, 340, 250, 58, 12, PANEL, 1, TEAL) + icon('j-depot', 33, 356, 26)
    inner += T(68, 364, 'SHED 4, ASHFORD PORT', 14, FB, 'bold') + T(68, 385, '0.4 km  ·  1 min  ·  route set', 14, FB, None, TXT2)
    inner += prow(404, 'HOME, HALCYON TOWER', None, None, 1, None, h=36)
    inner += prow(444, 'YOUR CAR', None, None, 2, '60 m', h=36)
    b, d = phone(inner, '[1]–[7] ROUTE  ·  [M] PUT AWAY', extra_defs='<clipPath id="mc"><rect x="21" y="96" width="250" height="236" rx="12"/></clipPath>')
    add('phone-map', 'screen/phone', PW, PH, b, d, 'Phone [M] > Map; matches the MAP list in src/road/jobs/index.js',
        'Mini map drawn from the real street grid (layout.js XS/ZS). Teal = route, amber = you.', 'Phone: map')

def phone_messages():
    inner = header('MESSAGES', SKY, 'app-messages')
    rows = [('M', SKY, 'MASON', 'Marina, ten minutes.', '07:40', True),
            ('AP', AMB, 'ASHFORD PARCEL', '4 parcels at Shed 4', '07:12', True),
            ('CC', '#c9824a', 'COPPER CAB', 'Night bonus from 22:00', 'Mon', False),
            ('BS', TEAL, 'BAY SUPPLY CO.', 'Fuel run to the bay?', 'Sun', False),
            ('?', DIS, 'UNKNOWN NUMBER', 'We saw your car.', 'Sat', False)]
    for i, (ini, c, n, prev, t, un) in enumerate(rows):
        y = 98 + i * 64
        inner += rect(21, y, 250, 58, RAISED if un else PANEL, 12) + rect(31, y + 11, 36, 36, c, 18)
        inner += T(49, y + 34, ini, 14 if len(ini) > 1 else 16, FD, None, ONA, 'middle')
        inner += T(77, y + 25, n, 14, FB, 'bold') + T(77, y + 44, prev, 14, FB, None, TXT if un else TXT2)
        inner += T(261, y + 25, t, 12, FB, 'bold', SKY if un else TXT2, 'end')
        if un: inner += rect(253, y + 34, 8, 8, SKY, 4)
        if i == 0: inner += rect(21, y + 8, 3, 42, SKY)
    b, d = phone(inner, '[1]–[5] OPEN  ·  [M] PUT AWAY')
    add('phone-messages', 'screen/phone', PW, PH, b, d, 'Phone [M] > Messages (inbox)', 'Unread rows are brighter and carry a dot; placeholder copy only.', 'Phone: messages inbox')

def bubble(y, text_lines, mine=False):
    w = max(len(l) for l in text_lines) * 7.4 + 26; h = 20 * len(text_lines) + 16
    x = 271 - w if mine else 21
    fill = AMB if mine else RAISED; col = ONA if mine else TXT
    s = rect(x, y, w, h, fill, 14)
    s += rect(x + w - 14, y + h - 14, 14, 14, fill, 3) if mine else rect(x, y + h - 14, 14, 14, fill, 3)
    for k, l in enumerate(text_lines): s += T(x + 13, y + 27 + 20 * k, l, 14, FV, None, col)
    return s, y + h + 8
def phone_thread():
    inner = rect(23, 52, 34, 34, SKY, 17) + T(40, 75, 'M', 16, FD, None, ONA, 'middle') + T(68, 68, 'MASON', 18, FD) + T(68, 86, 'last seen 07:40', 13, FB, None, TXT2)
    inner += rect(21, 96, 250, 1, LINE)
    y = 110
    for lines, mine in ([['You up?'], False], [['Marina, ten minutes.', 'Bring the van.'], False], [['Which van?'], True],
                        [['The one that isn’t', 'stolen.'], False]):
        s, y = bubble(y, lines, mine); inner += s
    inner += LABEL(146, y + 12, 'Reply', TXT2, 'middle')
    inner += prow(y + 22, '“On my way.”', None, None, 1, None, True, 40, SKY)
    inner += prow(y + 68, '“Give me an hour.”', None, None, 2, None, False, 40, SKY)
    b, d = phone(inner, '[1]–[2] REPLY  ·  [M] PUT AWAY')
    add('phone-thread', 'screen/phone', PW, PH, b, d, 'Phone [M] > Messages > a conversation',
        'Speech in Georgia (type.voice). Outgoing = amber with dark text. Copy is placeholder for agent 5.', 'Phone: message thread')

def phone_bank():
    inner = header('BANK', GRN, 'app-bank')
    inner += cut(21, 98, 250, 108, 14, PANEL, 1, GRN) + LABEL(35, 122, 'Balance') + T(35, 166, '$12,480', 44, FN, None, TXT)
    inner += T(35, 192, 'Cash on you', 14, FB, None, TXT2) + T(257, 192, '$1,240', 14, FB, 'bold', TXT, 'end')
    tx = [('+$64', GRN, 'Copper Cab fare', 'Today 07:31', 'j-taxi-sign'), ('−$38', TXT, 'Fuel, Ashford Blvd', 'Today 07:02', 'p-fuel'),
          ('+$286', GRN, 'Ashford Parcel pay', 'Yesterday', 'j-parcel'), ('−$500', RED, 'Police fine', 'Yesterday', 's-badge')]
    inner += LABEL(23, 228, 'Recent')
    for i, (amt, c, n, t, ic) in enumerate(tx):
        y = 238 + i * 50
        inner += rect(21, y, 250, 44, RAISED, 10) + icon(ic, 31, y + 10, 24) + T(64, y + 19, n, 14, FB, 'bold') + T(64, y + 36, t, 13, FB, None, TXT2)
        inner += T(261, y + 28, amt, 18 if c == RED else 16, FN if c == RED else FB, None if c == RED else 'bold', c, 'end')
    inner += rect(21, 442, 121, 40, RAISED, 10) + rect(150, 442, 121, 40, RAISED, 10)
    inner += keycap(31, 468, '1') + T(56, 468, 'DEPOSIT', 13, FB, 'bold') + keycap(160, 468, '2') + T(185, 468, 'WITHDRAW', 13, FB, 'bold')
    b, d = phone(inner, '[M] PUT AWAY')
    add('phone-bank', 'screen/phone', PW, PH, b, d, 'Phone [M] > Bank', 'Money in = green; money out = cream; fines = red. Bank has no brand on purpose (agent 1 owns business marks).', 'Phone: bank')

def phone_camera():
    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3550"/><stop offset=".55" stop-color="#c8643a"/>'
            '<stop offset="1" stop-color="#f0a656"/></linearGradient>')
    v = rect(11, 11, 270, 498, 'url(#sky)') + '<circle cx="196" cy="250" r="34" fill="#ffd9a0"/>'
    v += rect(11, 300, 270, 209, '#1c3546')
    for i in range(7): v += rect(11, 312 + i * 14, 270, 2, '#f0a656', 0, .25 - i * .03)
    sky = [(11, 210, 34), (45, 236, 26), (71, 186, 30), (101, 226, 22), (123, 120, 28), (151, 200, 36), (187, 244, 24), (211, 170, 30), (241, 222, 40)]
    for x, top, w in sky: v += rect(x, top, w, 300 - top, '#141a22')
    v += rect(127, 102, 20, 18, '#141a22') + rect(130, 92, 14, 12, AMB_D)  # Halcyon Tower crown
    for x, top, w in sky:
        for wy in range(top + 10, 292, 14):
            for wx in range(x + 5, x + w - 4, 8):
                if (wx * 7 + wy * 3) % 5 < 2: v += rect(wx, wy, 3, 5, '#ffcf7a', 0, .8)
    v += rect(11, 300, 270, 2, '#0b1016')
    ov = ''
    for gx in (101, 191): ov += rect(gx, 46, 1, 368, '#ffffff', 0, .3)
    for gy in (170, 290): ov += rect(11, gy, 270, 1, '#ffffff', 0, .3)
    ov += f'<path d="M118 200h-12v12M174 200h12v12M118 274h-12v-12M174 274h12v-12" fill="none" stroke="{INK}" stroke-width="5"/>'
    ov += f'<path d="M118 200h-12v12M174 200h12v12M118 274h-12v-12M174 274h12v-12" fill="none" stroke="{AMB}" stroke-width="2.5"/>'
    ov += rect(76, 52, 140, 24, INK, 12, .78) + T(146, 69, 'ASHFORD CITY  ·  07:42', 12, FB, 'bold', TXT, 'middle', '.6')
    ov += rect(232, 88, 38, 24, INK, 12, .78) + T(251, 105, '1×', 13, FD, None, AMB, 'middle')
    ov += rect(11, 408, 270, 101, INK, 0, .92)
    for k, (lab, x, on) in enumerate((('SELFIE', 76, False), ('PHOTO', 146, True), ('ZOOM', 216, False))):
        ov += T(x, 428, lab, 12, FB, 'bold', AMB if on else TXT2, 'middle', '1.2')
    ov += '<circle cx="146" cy="458" r="23" fill="none" stroke="#f4efe4" stroke-width="3"/><circle cx="146" cy="458" r="17" fill="#f4efe4"/>'
    ov += rect(38, 441, 34, 34, '#2b3550', 7, stroke=TXT, sw=1.5) + rect(42, 455, 26, 16, '#141a22', 3)
    ov += icon('app-camera', 210, 446, 24)
    b, d = phone(v + ov, '[E] SNAP  ·  [Q] SELFIE  ·  [M] AWAY', extra_defs=defs, dark_status=True)
    add('phone-camera', 'screen/phone', PW, PH, b, d, 'Phone [M] > Camera',
        'Worst-case readability test: every label sits on an ink pill or the bottom bar, never on the photo.', 'Phone: camera')

def phone_music():
    defs = ('<linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a2560"/><stop offset="1" stop-color="#b48cff"/></linearGradient>')
    inner = header('MUSIC', VIO, 'app-music')
    inner += rect(21, 98, 250, 128, 'url(#art)', 14) + '<circle cx="196" cy="150" r="30" fill="#ffb454"/>'
    inner += '<path d="M21 226V196l40-12 18 6 30-22 26 14 34-8 30 16 30-6 42 12v30z" fill="#1d1330"/>'
    for k in range(4): inner += rect(21, 205 + k * 5, 250, 1.5, '#b48cff', 0, .5)
    inner += LABEL(23, 250, 'On air  ·  98.4 FM', VIO) + T(23, 276, 'Track title here', 21, FD) + T(23, 296, 'Artist name  ·  Surf rock', 14, FB, None, TXT2)
    inner += bar(23, 308, 246, .33, VIO) + T(23, 328, '1:12', 12, FB, 'bold', TXT2) + T(269, 328, '3:40', 12, FB, 'bold', TXT2, 'end')
    inner += f'<path d="M98 342v18M120 342l-14 9 14 9z" fill="{TXT}" stroke="{TXT}" stroke-width="2" stroke-linejoin="round"/>'
    inner += f'<circle cx="146" cy="351" r="17" fill="{VIO}"/><path d="M140 343h4v16h-4zM148 343h4v16h-4z" fill="{ONA}"/>'
    inner += f'<path d="M194 342v18M172 342l14 9-14 9z" fill="{TXT}" stroke="{TXT}" stroke-width="2" stroke-linejoin="round"/>'
    st = [('88.2', 'Country'), ('94.6', 'Talk'), ('98.4', 'Surf rock'), ('101.8', 'Soul'), ('106.0', 'Electronic')]
    for i, (fq, g) in enumerate(st):
        y = 380 + i * 22
        on = fq == '98.4'
        if on: inner += rect(21, y - 15, 250, 21, VIO, 6, .2)
        inner += T(33, y, f'{i + 1}', 13, FD, None, VIO if on else TXT2) + T(54, y, fq, 14, FB, 'bold', TXT if on else TXT2) + T(108, y, g, 14, FB, None, TXT if on else TXT2)
    b, d = phone(inner, '[1]–[5] STATION  ·  [M] PUT AWAY', extra_defs=defs)
    add('phone-music', 'screen/phone', PW, PH, b, d, 'Phone [M] > Music / radio; also the in-car radio',
        'Station names and track titles are placeholders for agents 5 and 6; frequencies and genres only.', 'Phone: music')

# ------------------------------------------------------------------ FULL SCREENS (1280 x 720)
SW, SH = 1280, 720
def scrim(op=.62): return rect(0, 0, SW, SH, INK, 0, op)
def tabs(active):
    names = ['MAP', 'REGION', 'JOBS', 'STATS', 'SETTINGS']
    s = rect(0, 0, SW, 64, INK, 0, .94) + T(32, 42, 'SUNDOWN RANGE', 20, FD, None, AMB, None, '1')
    s += keycap(300, 42, 'Q', TXT2)
    x = 334
    for n in names:
        w = 30 + len(n) * 10.5
        on = n == active
        if on: s += rect(x, 61, w, 3, AMB)
        s += T(x + w / 2, 42, n, 15, FD, None, TXT if on else TXT2, 'middle', '1')
        x += w + 8
    s += keycap(x + 6, 42, 'E', TXT2)
    s += T(1248, 42, '$1,240', 20, FN, None, GRN, 'end') + T(1150, 42, '07:42', 20, FN, None, TXT, 'end')
    return s

def map_city():
    s = rect(0, 0, SW, SH, MAPC['land'])
    m, X, Z = city_map(0, 64, .92, 1050, -380, 940, 656, labels=True, lab_size=12)
    s += m
    # places
    pl = [('p-home', 1705, -8, 'HALCYON TOWER', AMB), ('j-depot', 1504, -291, 'SHED 4 ', TXT), ('p-ashford-port', 1440, -350, 'ASHFORD PORT', TXT),
          ('p-marina', 1720, -352, 'THE MARINA', TXT), ('p-bank', 1600, 84, 'BANK', TXT), ('p-bar', 1410, -80, 'BAR', TXT),
          ('p-diner', 1792, 168, 'DINER', TXT), ('p-fuel', 1150, 130, 'FUEL', TXT), ('p-gun-counter', 1408, 168, 'GUN COUNTER', TXT),
          ('p-clothes', 1600, -166, 'CLOTHES', TXT), ('p-garage', 1600, 252, 'GARAGE', TXT), ('p-police-station', 1792, -80, 'POLICE', TXT)]
    for ic, x, z, n, c in pl:
        s += rect(X(x) - 15, Z(z) - 15, 30, 30, INK, 8, .85) + icon(ic, X(x) - 12, Z(z) - 12, 24)
        if n.endswith(' '): s += T(X(x) + 20, Z(z) + 5, n.strip(), 12, FB, 'bold', c, None, '1', o=3)
        else: s += T(X(x), Z(z) + 30, n, 12, FB, 'bold', c, 'middle', '1', o=3)
    route = [(1550, 84), (1550, -38), (1458, -38), (1458, -226), (1504, -226), (1504, -284)]
    pts = ' '.join(f'{X(x)},{Z(z)}' for x, z in route)
    s += f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
    s += f'<polyline points="{pts}" fill="none" stroke="{TEAL}" stroke-width="5" stroke-linejoin="round" stroke-dasharray="1 0"/>'
    s += icon('p-waypoint', X(1504) - 16, Z(-284) - 40, 32)
    s += f'<g transform="translate({X(1550)} {Z(84)})"><circle r="20" fill="{AMB}" fill-opacity=".22"/>' + icon('p-player', -14, -16, 28) + '</g>'
    s += icon('v-police', X(1700) - 12, Z(210) - 12, 24) + f'<circle cx="{X(1700)}" cy="{Z(210)}" r="30" fill="{PBLUE}" fill-opacity=".18" stroke="{PBLUE}" stroke-width="1.5"/>'
    s += T(16, Z(44) + 26, '◄  TO THE RANGE', 13, FB, 'bold', AMB, None, '1', o=3)
    s += T(930, Z(44) - 10, '►  SUNDOWN REGIONAL AIRPORT', 13, FB, 'bold', AMB, 'end', '1', o=3)
    # compass + scale
    s += rect(24, 84, 56, 56, INK, 28, .85) + T(52, 104, 'N', 15, FD, None, AMB, 'middle') + '<path d="M52 110l7 18-7-4-7 4z" fill="#f4efe4"/>'
    s += rect(24, 150, 150, 34, INK, 8, .85) + rect(36, 168, 92, 4, TXT) + T(136, 173, '100 m', 12, FB, 'bold', TXT)
    # right column
    s += rect(940, 64, 340, 656, PANEL)
    s += LABEL(964, 100, 'Ashford City', AMB) + T(964, 132, 'COPPER ST', 26, FD) + T(964, 156, 'You are here  ·  in a car', 14, FB, None, TXT2)
    s += cut(956, 176, 308, 96, 14, RAISED, 1, TEAL) + icon('p-waypoint', 970, 198, 28)
    s += T(1010, 210, 'SHED 4, ASHFORD PORT', 15, FB, 'bold') + T(1010, 232, 'Ashford Parcel pickup', 14, FB, None, TXT2) + T(1010, 256, '0.6 km  ·  2 min', 14, FB, 'bold', TEAL)
    s += LABEL(964, 300, 'Legend')
    leg = [('p-player', 'You'), ('p-waypoint', 'Waypoint'), ('p-home', 'Home, Halcyon Tower'), ('j-depot', 'Job pickup'),
           ('v-police', 'Police (seen)'), ('p-gun-counter', 'Shops'), ('p-ashford-port', 'Ashford Port')]
    for i, (ic, n) in enumerate(leg):
        y = 314 + i * 36
        s += icon(ic, 964, y, 24) + T(1000, y + 17, n, 15, FB)
    s += rect(964, 572, 36, 6, AMB, 3) + T(1010, 579, 'Ashford Blvd (highway)', 14, FB, None, TXT2)
    s += rect(964, 596, 36, 6, TEAL, 3) + T(1010, 603, 'Route', 14, FB, None, TXT2)
    s += rect(940, 640, 340, 1, LINE) + hint(964, 684, [('W A S D', 'Pan'), ('R', 'Route'), ('ESC', 'Back')])
    s = tabs('MAP') + '' if False else s + tabs('MAP')
    add('map-city', 'screen/map', SW, SH, s, '', 'Pause > MAP tab (full screen, opaque)',
        'Drawn 1 px per metre from layout.js: 7 streets x 7 avenues, Ashford Blvd as the highway, sea and port to the north. Shop positions are illustrative.', 'City map: Ashford City')

def map_region():
    import math
    s = rect(0, 0, SW, SH, MAPC['desert'])
    X = lambda x: round(40 + x * (1200 / 7000), 1)
    road = lambda x: 430 + 22 * math.sin(x / 900)
    for k in range(5):  # faint contour lines
        y0 = 150 + k * 120
        pts = ' '.join(f'{px},{y0 + 18 * math.sin(px / 140 + k):.1f}' for px in range(0, 1300, 40))
        s += f'<polyline points="{pts}" fill="none" stroke="#56452f" stroke-width="2"/>'
    cy0 = road(1550) - 84
    coast = (f'M{X(120)} 64L{X(300)} {cy0 - 44}Q{X(420)} {cy0 - 26} {X(800)} {cy0 - 24}L{X(1250)} {cy0}L{X(1850)} {cy0}'
             f'L{X(2400)} {cy0 - 26}Q{X(2850)} {cy0 - 30} {X(2950)} {cy0 - 52}L{X(3100)} 64z')
    s += f'<path d="{coast}" fill="{MAPC["sea"]}" stroke="{MAPC["shallow"]}" stroke-width="6"/>'
    for k in range(3):
        s += f'<path d="M{X(1100) + k * 30} {110 + k * 26}q30-8 60 0t60 0" fill="none" stroke="{MAPC["shallow"]}" stroke-width="2"/>'
    mes = [(80, 600, 70), (700, 640, 90), (900, 560, 50), (2350, 610, 80), (2600, 250, 90), (2950, 330, 60), (3300, 640, 70),
           (4500, 260, 100), (5000, 640, 60), (5400, 250, 80), (6100, 270, 60), (6700, 250, 90), (6900, 640, 70), (5600, 660, 60), (3700, 250, 70)]
    for mx, my, mw in mes:
        x = X(mx)
        s += f'<path d="M{x} {my}h{mw}l-12-22h-{mw - 30}z" fill="#5c4630"/><path d="M{x + 9} {my - 9}h{mw - 22}" stroke="#6e5538" stroke-width="2"/>'
    wash = ' '.join(f'{X(x)},{road(x) + 150 + 30 * math.sin(x / 400):.1f}' for x in range(2000, 5800, 100))
    s += f'<polyline points="{wash}" fill="none" stroke="#6b5539" stroke-width="3" stroke-dasharray="10 6"/>'
    # areas
    cy = road(1550)
    s += rect(X(1250), cy - 64, X(1850) - X(1250), 100, MAPC['block'], 3)
    for gx in range(1262, 1839, 98): s += rect(X(gx), cy - 64, 1.5, 100, MAPC['road'])
    for gz in (-50, -34, -18, 2, 18):  s += rect(X(1250), cy + gz, X(1850) - X(1250), 1.5, MAPC['road'])
    for px in (1430, 1500, 1570, 1680, 1720, 1760): s += rect(X(px), cy - 82, 4, 18, MAPC['block_hi'])
    ay = road(4000)
    s += rect(X(3000), ay + 34, X(5000) - X(3000), 110, '#3c3a36', 6) + rect(X(3050), ay + 96, X(4850) - X(3050), 12, MAPC['road'], 2)
    s += rect(X(3200), ay + 50, 60, 22, '#55524c', 2) + rect(X(3600), ay + 50, 40, 22, '#55524c', 2)
    fy = road(6350)
    s += f'<path d="M{X(5900)} {fy + 34}h{X(6800) - X(5900)}v140h-{X(6800) - X(5900)}z" fill="{MAPC["restricted"]}" stroke="{RED}" stroke-width="2" stroke-dasharray="8 6"/>'
    py_ = road(300)
    s += f'<path d="M{X(230)} {py_ + 40}h50v54h-50z" fill="{MAPC["restricted"]}" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5"/>'
    pts = ' '.join(f'{X(x)},{road(x):.1f}' for x in range(-300, 7400, 100))
    s += f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="12"/><polyline points="{pts}" fill="none" stroke="{AMB}" stroke-width="6"/>'
    for k in range(0, 8):
        kx = X(k * 1000); ky = road(k * 1000)
        s += rect(kx - 1, ky - 12, 2, 24, TXT) + T(kx + 5, ky + 24, f'{k} km', 12, FB, 'bold', TXT, None, None, o=3)
    # labels: (game x, y offset from road, x offset, icon, name, sub)
    places = [(190, -150, 0, 'p-range', 'THE RANGE', 'Open country'), (255, 150, 0, 'p-prison', 'PRISON', 'Restricted'),
              (1040, -92, -40, 'p-club', 'VELVET MIRAGE', 'Off the highway'), (1550, 92, 0, 'p-city', 'ASHFORD CITY', 'Home, jobs, shops'),
              (1550, -230, 0, 'p-ashford-port', 'ASHFORD PORT', 'Docks and marina'), (3950, 184, 0, 'p-airport', 'SUNDOWN REGIONAL AIRPORT', 'Flights, hangars'),
              (6350, 104, 0, 'p-fort', 'FORT REDMESA', 'Restricted, hostile')]
    for x, dz, dx, ic, n, sub in places:
        px, py = X(x) + dx, road(x) + dz
        w = max(len(n) * 9.6, len(sub) * 7.4) + 56
        bx = min(max(px - w / 2, 12), SW - w - 12)
        red = 'Restricted' in sub
        s += cut(bx, py - 22, w, 50, 10, PANEL, .94, RED if red else AMB) + icon(ic, bx + 10, py - 12, 26)
        s += T(bx + 44, py, n, 14, FB, 'bold') + T(bx + 44, py + 18, sub, 13, FB, None, RED if red else TXT2)
    s += f'<line x1="{X(1040)}" y1="{road(1040) - 66}" x2="{X(1040)}" y2="{road(1040) - 8}" stroke="{TXT}" stroke-width="1.5"/>'
    s += f'<g transform="translate({X(1705)} {road(1705) - 4})"><circle r="16" fill="{AMB}" fill-opacity=".35"/>' + icon('p-player', -11, -12, 22) + '</g>'
    s += rect(24, 640, 470, 56, INK, 10, .88) + rect(40, 666, 36, 6, AMB, 3) + T(84, 673, 'Highway', 14, FB, None, TXT)
    s += rect(164, 660, 26, 18, MAPC['restricted'], 2, stroke=RED, sw=2) + T(198, 673, 'Restricted', 14, FB, None, TXT)
    s += rect(300, 668, 171.4, 4, TXT) + rect(300, 662, 2, 16, TXT) + rect(469.4, 662, 2, 16, TXT) + T(386, 657, '1 km', 12, FB, 'bold', TXT, 'middle')
    s += rect(900, 640, 356, 56, INK, 10, .88) + hint(916, 674, [('W A S D', 'Pan'), ('R', 'Route'), ('ESC', 'Back')])
    s += rect(1090, 84, 166, 40, INK, 10, .88) + T(1173, 110, 'N  ▲', 15, FD, None, AMB, 'middle')
    s += tabs('REGION')
    add('map-region', 'screen/map', SW, SH, s, '', 'Pause > REGION tab',
        'Highway runs west to east (game x 0-7000, 1 km = 171 px). Order and sides follow path.js: Range, prison, Velvet Mirage, city, airport, Fort Redmesa. North-south distances exaggerated; coastline shape is a guess.', 'Region map: Sundown Range')

def pause_menu():
    s = scrim(.66) + rect(0, 0, 470, SH, INK, 0, .9) + rect(470, 0, 3, SH, AMB)
    s += T(56, 120, 'PAUSED', 48, FN, None, TXT, None, '2') + LABEL(58, 148, 'Sundown Range', AMB)
    items = ['RESUME', 'MAP', 'JOBS', 'STATS', 'SETTINGS', 'QUIT TO TITLE']
    for i, n in enumerate(items):
        y = 210 + i * 62
        on = i == 0
        if on: s += cut(40, y - 38, 390, 54, 14, AMB, 1)
        ic = {'RESUME': 'p-player', 'MAP': 'app-map', 'JOBS': 'app-jobs', 'STATS': 'j-rank', 'SETTINGS': 'app-settings', 'QUIT TO TITLE': 'p-home'}[n]
        s += icon(ic, 60, y - 26, 28) + T(104, y, n, 26, FD, None, ONA if on else (TXT2 if n == 'QUIT TO TITLE' else TXT))
        if on: s += f'<path d="M398 {y - 18}l12 8-12 8z" fill="{ONA}"/>'
    s += hint(56, 660, [('↑ ↓', 'Move'), ('ENTER', 'Choose'), ('ESC', 'Resume')])
    # status column
    x0 = 800
    s += cut(x0, 96, 440, 128, 16, PANEL, .94, AMB) + LABEL(x0 + 24, 126, 'Right now') + T(x0 + 24, 162, 'COPPER ST, ASHFORD CITY', 22, FD)
    s += T(x0 + 24, 188, 'Tuesday 14 June  ·  07:42  ·  31°C', 15, FB, None, TXT2) + T(x0 + 24, 210, 'Saved at Halcyon Tower, 2 min ago', 14, FB, None, TXT2)
    s += cut(x0, 240, 440, 150, 16, PANEL, .94, AMB) + LABEL(x0 + 24, 270, 'Work') + icon('j-taxi-sign', x0 + 24, 284, 36)
    s += T(x0 + 72, 302, 'COPPER CAB  ·  CABBIE', 18, FD) + T(x0 + 72, 324, 'Taxi driver, pay ×1.3', 15, FB, None, TXT2)
    s += bar(x0 + 24, 342, 392, 7 / 12) + T(x0 + 24, 372, '7 / 12 rides to NIGHT OWL', 15, FB, None, TXT)
    s += cut(x0, 406, 440, 118, 16, PANEL, .94, RED) + LABEL(x0 + 24, 436, 'Police') + stars(x0 + 24, 450, 2, 30, 6)
    s += T(x0 + 216, 472, 'WANTED: 2 STARS', 16, FD, None, RED) + T(x0 + 24, 506, 'Lie low or change cars to lose them.', 15, FB, None, TXT2)
    s += cut(x0, 540, 440, 84, 16, PANEL, .94, GRN) + LABEL(x0 + 24, 570, 'Money') + T(x0 + 24, 606, '$1,240', 30, FN, None, GRN)
    s += T(x0 + 170, 600, 'cash', 14, FB, None, TXT2) + T(x0 + 290, 606, '$12,480', 22, FN, None, TXT) + T(x0 + 390, 600, 'bank', 14, FB, None, TXT2)
    add('pause-menu', 'screen/pause', SW, SH, s, '', 'Esc: pause menu over the frozen game',
        'Left column is 90 percent ink, right cards 94 percent panel; the 3D frame shows only through the 66 percent scrim between them.', 'Pause menu')

def shop(id_, title, kicker, accent, cats, rows, detail, where, notes):
    s = rect(0, 0, SW, SH, INK, 0, .35) + rect(700, 0, 580, SH, INK, 0, .92) + rect(700, 0, 3, SH, accent)
    s += LABEL(732, 60, kicker, accent) + T(732, 98, title, 30, FD) + T(1248, 98, '$1,240', 26, FN, None, GRN, 'end')
    x = 732
    cats = ['ALL'] + cats
    for i, c in enumerate(cats):
        w = 24 + len(c) * 10; on = i == 0
        s += rect(x, 120, w, 32, accent if on else RAISED, 16) + T(x + w / 2, 141, c, 13, FB, 'bold', ONA if on else TXT, 'middle', '1'); x += w + 8
    for i, (ic, n, sub, price, state) in enumerate(rows):
        y = 170 + i * 64; on = i == 1
        s += rect(732, y, 516, 56, RAISED, 10)
        if on: s += rect(732, y, 516, 56, accent, 10, .2) + rect(732, y + 8, 3, 40, accent)
        if ic.startswith('#'):
            s += rect(748, y + 12, 32, 32, ic, 8, stroke=INK, sw=1.5)
        else:
            s += icon(ic, 748, y + 10, 36 if ic[0] in 'wv' else 32)
        dim = state == 'locked'
        s += T(800, y + 25, n, 16, FB, 'bold', DIS if dim else TXT) + T(800, y + 45, sub, 14, FB, None, DIS if dim else TXT2)
        if state == 'owned': s += rect(1150, y + 17, 82, 24, 'none', 12, stroke=GRN, sw=1.5) + T(1191, y + 34, 'OWNED', 12, FB, 'bold', GRN, 'middle', '1')
        elif state == 'locked': s += T(1232, y + 26, 'LOCKED', 12, FB, 'bold', DIS, 'end', '1') + T(1232, y + 44, price, 13, FB, None, DIS, 'end')
        else: s += T(1232, y + 36, price, 22, FN, None, accent if on else TXT, 'end')
    s += rect(700, 640, 580, 1, LINE) + hint(732, 684, [('↑ ↓', 'Browse'), ('E', 'Buy'), ('Q A', 'Tab'), ('ESC', 'Leave')])
    # detail card on the left, over the world
    s += cut(40, 380, 600, 290, 18, PANEL, .94, accent) + detail
    add(id_, 'screen/shop', SW, SH, s, '', where, notes, title)
def stat(x, y, n, frac, col=AMB, w=250):
    return T(x, y, n, 14, FB, 'bold', TXT2, None, '1') + bar(x + 120, y - 9, w, frac, col, 8)
def shops():
    d = T(64, 420, 'WASP-9', 30, FD) + T(64, 446, 'Compact SMG  ·  32-round magazine', 15, FB, None, TXT2) + icon('w-smg', 430, 396, 180)
    d += stat(64, 500, 'DAMAGE', .32) + stat(64, 530, 'FIRE RATE', .95) + stat(64, 560, 'RANGE', .3) + stat(64, 590, 'CONTROL', .62)
    d += T(64, 640, '$1,800', 34, FN, None, AMB) + hint(600, 640, [('E', 'Buy'), ('F', 'Try at range')], 'end')
    shop('shop-weapons', 'GUN COUNTER', 'Licensed dealer  ·  Ashford City', AMB, ['PISTOLS', 'SMGS', 'RIFLES', 'HEAVY', 'AMMO', 'GEAR'],
         [('w-pistol', 'VP-45', 'Pistol · 15 rounds', '$450', 'owned'), ('w-smg', 'WASP-9', 'SMG · 32 rounds', '$1,800', ''),
          ('w-rifle', 'K4 VANDAL', 'Rifle · 30 rounds', '$3,200', ''), ('w-shotgun', 'MASTIFF-12', 'Shotgun · 8 shells', '$2,100', ''),
          ('w-dmr', 'ARGUS M20', 'Marksman · 20 rounds', 'Clean record needed', 'locked'), ('w-ammo-pistol', '9 mm rounds ×60', 'Fits VP-45, WASP-9', '$60', ''),
          ('w-armour', 'Body armour', 'Absorbs about 4 hits', '$900', '')], d,
         'Gun shop counter (interior), opened with [E] at the till', 'Weapon names from src/weapons/defs.js; stats roughly follow defs (WASP-9: low damage, 950 rpm). Prices are placeholders.')
    d = T(64, 420, 'CANVAS WORK JACKET', 26, FD) + T(64, 446, 'Jackets  ·  in 4 colours', 15, FB, None, TXT2)
    for i, c in enumerate(['#8a5a34', '#3c4a3a', '#2c3c56', '#1f1f22']):
        d += rect(64 + i * 52, 470, 40, 40, c, 8, stroke=AMB if i == 0 else LINE, sw=3 if i == 0 else 1)
    d += T(64, 540, 'Colour: Saddle', 15, FB, None, TXT) + T(64, 566, 'Hides stains, not much else.', 15, FV, None, TXT2, italic=True)
    d += '<path d="M468 402l28-12h20l28 12 24 18 14 120-26 6-12-90v148H468V456l-12 90-26-6 14-120z" fill="#8a5a34" stroke="#0e1114" stroke-width="3" stroke-linejoin="round"/>'
    d += '<path d="M496 390l10 26 10-26M506 416v226M478 560h20M514 560h20M468 456l-6-30M544 456l6-30" fill="none" stroke="#0e1114" stroke-width="3" stroke-linejoin="round"/>'
    d += '<path d="M496 390l10 26-18 14-8-34zM516 390l-10 26 18 14 8-34z" fill="#6e4628" stroke="#0e1114" stroke-width="3" stroke-linejoin="round"/>'
    d += T(64, 640, '$140', 34, FN, None, VIO) + hint(600, 640, [('E', 'Buy'), ('R', 'Try on')], 'end')
    shop('shop-clothes', 'CLOTHES', 'Outfitters  ·  Ashford City', VIO, ['JACKETS', 'SHIRTS', 'TROUSERS', 'SHOES', 'HATS'],
         [('#2c2c2c', 'Plain black tee', 'Shirts · cotton', 'Wearing', 'owned'), ('#8a5a34', 'Canvas work jacket', 'Jackets · 4 colours', '$140', ''),
          ('#2c3c56', 'Driver’s bomber', 'Jackets · 3 colours', '$220', ''), ('#c9824a', 'Copper-tone overshirt', 'Shirts · 2 colours', '$85', ''),
          ('#3c4a3a', 'Dock worker’s coat', 'Jackets · waterproof', '$180', ''), ('#5a2420', 'Long leather coat', 'Rank SKIPPER or higher', '$1,200', 'locked'),
          ('#d8cdb8', 'Linen suit jacket', 'Jackets · 2 colours', '$460', '')], d,
         'Clothes shop interior, changing-room counter', 'Swatches stand in for 3D previews; violet accent keeps it apart from the gun counter. Item names are placeholders.')
    d = T(64, 420, 'RESPRAY', 30, FD) + T(64, 446, 'Your car  ·  sedan  ·  damage 38%', 15, FB, None, TXT2)
    cols = ['#b3261e', '#ffb454', '#2c6480', '#3c4a3a', '#f4efe4', '#1f1f22', '#8a5a34', '#5fd07a', '#6f6a61', '#c9824a']
    for i, c in enumerate(cols):
        d += rect(64 + (i % 5) * 52, 470 + (i // 5) * 52, 40, 40, c, 8, stroke=AMB if i == 2 else LINE, sw=3 if i == 2 else 1)
    d += f'<g transform="translate(360 440) scale(10)">' + ICON['v-sedan'].replace('<path d="M2 16.5', '<path fill="#2c6480" stroke="#0e1114" stroke-width=".4" d="M2 16.5', 1) + '</g>'
    d += T(64, 600, 'A new colour drops one wanted star.', 15, FB, None, TXT)
    d += T(64, 640, '$300', 34, FN, None, TEAL) + hint(600, 640, [('E', 'Spray'), ('← →', 'Colour')], 'end')
    shop('shop-garage', 'REPAIR GARAGE', 'Repair  ·  respray  ·  plates', TEAL, ['REPAIR', 'RESPRAY', 'PLATES', 'ENGINE', 'ARMOUR'],
         [('p-garage', 'Full repair', 'Body, glass, tyres', '$420', ''), ('v-sedan', 'Respray', 'Any colour, 10 minutes', '$300', ''),
          ('p-parking', 'New plates', 'Clears plate sightings', '$650', ''), ('s-spikes', 'Run-flat tyres', 'Ignore spike strips', '$1,400', ''),
          ('w-armour', 'Armour plating', 'Needs rank ROUTE MASTER', '$5,500', 'locked'), ('v-muscle', 'Engine tune', 'More pull uphill', '$900', '')], d,
         'Garage bay, drive in and stop', 'Respray ties into the wanted system (lose a star). Teal accent = vehicles and travel.')
    d = T(64, 420, 'MARINE FUEL, 20 L', 26, FD) + T(64, 446, 'Bay Supply Co.  ·  for the boat', 15, FB, None, TXT2) + icon('p-fuel', 440, 400, 150)
    d += stat(64, 500, 'STOCK', .8, GRN) + T(64, 540, 'Harbour runners pay trade price.', 15, FB, None, TXT) + T(64, 566, 'Rank MATE or higher: 15% off.', 15, FB, None, TXT2)
    d += T(64, 640, '$45', 34, FN, None, GRN) + hint(600, 640, [('E', 'Buy'), ('+ −', 'Quantity')], 'end')
    shop('shop-supply', 'BAY SUPPLY CO.', 'Marina counter  ·  The Marina', GRN, ['BOAT', 'CARGO', 'FOOD', 'FIRST AID'],
         [('j-crate', 'Cargo crates ×4', 'Empty, for supply runs', '$25', ''), ('p-fuel', 'Marine fuel, 20 L', 'Fills a supply boat', '$45', ''),
          ('j-anchor', 'Spare anchor', 'Small craft', '$110', ''), ('s-health', 'First-aid kit', 'Restores health', '$60', ''),
          ('v-speedboat', 'Speedboat hire', 'One hour, returns to marina', '$300', ''), ('v-supply-boat', 'Own supply boat', 'Rank SKIPPER', '$18,000', 'locked')], d,
         'Bay Supply Co. counter at the marina', 'Existing in-game business name, set in type only (no logo; logos are agent 1).')

# ------------------------------------------------------------------ MISSION CARDS
CW = 460
def card_head(title, kicker, ic, accent, h):
    s = cut(0, 0, CW, h, 22, PANEL, .95) + rect(0, 0, 6, h, accent)
    s += rect(24, 24, 52, 52, accent, 12) + icon(ic, 30, 30, 40)
    s += LABEL(92, 44, kicker, accent) + T(92, 72, title, 22, FD)
    return s
def step(y, ic, a, b=None):
    s = icon(ic, 26, y - 18, 24) + T(62, y - 2 if b else y, a, 15, FB, 'bold')
    if b: s += T(62, y + 17, b, 14, FB, None, TXT2)
    return s
def brief(id_, kicker, title, ic, accent, steps, fails, pay, where):
    h = 136 + len(steps) * 48 + 30 + len(fails) * 24 + 96
    s = card_head(title, kicker, ic, accent, h)
    y = 120
    for st in steps: s += step(y + 20, *st); y += 48
    s += rect(24, y + 6, CW - 48, 1, LINE) + LABEL(24, y + 32, 'You fail if', RED)
    y += 40
    for f in fails:
        s += f'<path d="M26 {y + 6}l8 8M34 {y + 6}l-8 8" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/>' + T(46, y + 16, f, 14, FB, None, TXT); y += 24
    s += rect(0, h - 76, CW, 76, INK, 0, .6)
    s += LABEL(24, h - 46, 'Pay') + T(24, h - 18, pay, 26, FN, None, GRN)
    s += hint(CW - 24, h - 30, [('E', 'Start'), ('Q', 'Decline')], 'end')
    add(id_, 'card/briefing', CW, h, s, '', where, 'Placeholder copy (agent 5 writes the missions). Sits left of centre, 40 px from the screen edge.', title)
def cards():
    brief('brief-courier', 'Ashford Parcel  ·  Courier', 'FOUR DROPS BEFORE NOON', 'j-parcel', AMB,
          [('j-depot', 'Collect at Shed 4, Ashford Port', 'Van is parked by the roller door'), ('j-route', 'Deliver 4 parcels', '24 Copper St, 9 Mesa St, +2 more'),
           ('j-shift', 'Time: 6:00', 'Clock starts when you leave the depot')],
          ['A parcel takes too much damage', 'The van is wrecked or left behind'], '$180 × 1.3', 'Shown when a courier job is chosen on the phone')
    brief('brief-taxi', 'Copper Cab  ·  Fare', 'AIRPORT RUN', 'j-taxi-sign', '#c9824a',
          [('j-passenger', 'Pick up at 24 Copper St', 'Passenger waiting at the kerb'), ('p-airport', 'Drop at Sundown Regional Airport', '2.4 km east on the highway'),
           ('j-tip', 'Drive smoothly for a tip', 'Every crash costs you part of it')],
          ['The passenger gets out after 3 crashes', 'The police get involved'], '$64 + tip', 'Shown when a fare is accepted')
    brief('brief-harbour', 'Bay Supply Co.  ·  Harbour runner', 'FUEL TO THE BAY', 'j-anchor', TEAL,
          [('p-marina', 'Take the supply boat from The Marina', 'Moored on the third pontoon'), ('j-crate', 'Supply 3 vessels in the bay', 'Slow down alongside to hand over'),
           ('p-ashford-port', 'Stay clear of Ashford Port traffic', 'Ships have right of way')],
          ['The boat sinks', 'You leave the bay with cargo aboard'], '$240', 'Shown when a harbour run is chosen')

def result(id_, ok, title, sub, rows, total, extra, where):
    accent = GRN if ok else RED
    h = 150 + len(rows) * 34 + 70 + (100 if ok else 120)
    s = cut(0, 0, CW, h, 22, PANEL, .95) + f'<path d="M0 0H{CW - 22}L{CW - 16} 6H0z" fill="{accent}"/>'
    s += icon('j-parcel-done' if ok else 's-health-low', 24, 28, 44) if ok is not None else ''
    s += T(84, 66, title, 34, FN, None, accent, None, '1') + T(84, 92, sub, 15, FB, None, TXT2)
    y = 132
    for n, v, c in rows:
        s += T(24, y, n, 15, FB, None, TXT) + T(CW - 24, y, v, 17, FB, 'bold', c, 'end'); y += 34
    s += rect(24, y - 16, CW - 48, 1, LINE) + T(24, y + 22, 'TOTAL', 15, FD, None, TXT2) + T(CW - 24, y + 26, total, 40, FN, None, GRN if ok else TXT, 'end')
    s += extra(y + 50)
    s += hint(CW - 24, h - 24, [('E', 'Next job') if ok else ('E', 'Retry'), ('M', 'Phone')], 'end')
    add(id_, 'card/results', CW, h, s, '', where, 'Pass = green rule and title, fail = red. Numbers in Impact so they read at a glance.', title)
def results():
    def rank(y):
        return LABEL(24, y + 10, 'Rank  ·  driver') + bar(24, y + 22, CW - 48, 9 / 12, AMB, 8) + T(24, y + 52, '9 / 12 drops to SENIOR DRIVER', 15, FB) + icon('j-rank', CW - 48, y + 34, 24)
    result('result-pass', True, 'DELIVERED', 'Ashford Parcel  ·  4 of 4 drops', [('Base pay', '$180', TXT), ('Time bonus (1:12 left)', '+$40', GRN), ('Rank bonus ×1.3', '+$66', GRN), ('Parcel damage', '−$0', TXT2)],
           '$286', rank, 'After the last drop of a job')
    def fail(y):
        return LABEL(24, y + 10, 'Police') + stars(24, y + 20, 2, 26, 5) + T(178, y + 40, '+2 STARS', 18, FD, None, RED) + T(24, y + 74, 'Lose them before you take another fare.', 15, FB, None, TXT2)
    result('result-fail', False, 'FARE LOST', 'Copper Cab  ·  passenger got out', [('Fare', '$0', TXT2), ('Damage to cab', '−$120', RED), ('Tip', '$0', TXT2)],
           '−$120', fail, 'When a job fails')

def hud_strip():
    W_, H_ = 640, 200
    s = ''
    s += stars(16, 16, 3, 30, 6) + T(16, 74, 'Wanted 3 (seen)', 13, FB, 'bold', TXT, None, '1', o=3)
    s += stars(240, 16, 3, 30, 6, lost=True) + T(240, 74, 'Lost sight (flashing)', 13, FB, 'bold', TXT, None, '1', o=3)
    s += stars(464, 16, 0, 30, 6) + T(464, 74, 'Clean', 13, FB, 'bold', TXT, None, '1', o=3)
    s += cut(16, 96, 400, 56, 12, PANEL, .94, PBLUE) + icon('s-searchlight', 30, 110, 28)
    s += T(70, 118, 'POLICE LOST SIGHT', 15, FD, None, TXT) + T(70, 140, 'Stay hidden 0:12 to lose them', 14, FB, None, TXT2)
    s += rect(16, 160, 400 * .6, 4, PBLUE, 2)
    s += cut(430, 96, 194, 56, 12, PANEL, .94, GRN) + icon('j-cash', 444, 110, 28) + T(484, 132, '+$64', 24, FN, None, GRN)
    add('hud-wanted', 'screen/hud', W_, H_, s, '', 'HUD top-right: wanted stars and the toasts that pop under them',
        'Stars carry their own ink outline so they need no panel; captions here use the 3 px text outline from tokens.', 'HUD: wanted stars and toasts')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (phone_home, phone_jobs, phone_map, phone_messages, phone_thread, phone_bank, phone_camera, phone_music,
              map_city, map_region, pause_menu, shops, cards, results, hud_strip):
        f()
    man = []
    for sc in SCREENS:
        s = sc['svg']
        ET.fromstring(s)
        n = len(s.encode())
        bad = [k for k in ('<script', 'href', '<filter', 'filter=', '<image') if k in s]
        fams = set(re.findall(r'font-family="([^"]+)"', s))
        assert all(f.split(',')[0].strip("' ") in ('Arial Black', 'Impact', 'Georgia', 'Arial') for f in fams), fams
        with open(os.path.join(OUT, sc['id'] + '.svg'), 'w', encoding='utf-8', newline='\n') as fh: fh.write(s)
        cols = sorted(set(c.lower() for c in re.findall(r'#[0-9a-fA-F]{6}', s)))
        man.append(dict(id=sc['id'], file=f"screens/{sc['id']}.svg", kind=sc['kind'], where_used=sc['where'], real_size_metres=None,
                        colours=cols, notes=f"{sc['w']}x{sc['h']} px at 720p. {sc['notes']}",
                        size_bytes=n))
        print(f"{sc['id']:16} {n:6} B {'OVER 40KB' if n >= 40000 else ''} {bad or ''}")
    with open(os.path.join(HERE, 'screens-manifest.json'), 'w', encoding='utf-8') as fh: json.dump(man, fh, indent=1)
