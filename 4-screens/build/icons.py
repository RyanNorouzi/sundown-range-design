"""Sundown Range icon set: 120 icons on a 24 px grid.
Style: solid cream silhouettes (#f4efe4) with a 1.5 px ink outline painted under the fill,
at most one accent colour per icon. Side views face right, vehicles sit on y = 19.
Run:  python build/icons.py   (writes icons/*.svg and build/icons-manifest.json)
"""
import json, math, os, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'icons')
F, K, A, R, B, G, T = '#f4efe4', '#0e1114', '#ffb454', '#ff4b3a', '#3d8bff', '#5fd07a', '#3fb6a8'
PORT = '#2c6480'

def _f(fill, extra=''):
    s = '' if fill is None else f' fill="{fill}"'
    if fill == K and 'stroke=' not in extra: s += ' stroke="none"'
    return s
def Rc(x, y, w, h, rx=0, fill=None):
    r = f' rx="{rx}"' if rx else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{r}{_f(fill)}/>'
def C(cx, cy, r, fill=None):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"{_f(fill)}/>'
def E(cx, cy, rx, ry, fill=None):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{_f(fill)}/>'
def P(d, fill=None, evenodd=False, extra=''):
    e = ' fill-rule="evenodd"' if evenodd else ''
    return f'<path d="{d}"{_f(fill, extra)}{e}{extra}/>'
def L(d, w=1.5, col=F, dash=None, outline=True):
    """A stroked line with an ink outline underneath (outline=False for ink-only detail)."""
    da = f' stroke-dasharray="{dash}"' if dash else ''
    s = ''
    if outline:
        s += f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w + 1.5}"/>'
    s += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"{da}/>'
    return s
def INK(d, w=1):
    return f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w}"/>'
def RING(cx, cy, r, w=1.5, col=F):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{K}" stroke-width="{w + 1.5}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>')
def W(x, y=16.8, r=2.2):
    """Wheel: cream tyre, ink hub."""
    return C(x, y, r) + C(x, y, round(r * 0.36, 2), K)
def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((round(cx + r * math.cos(a), 2), round(cy + r * math.sin(a), 2)))
    return pts
def poly(pts, fill=None, extra=''):
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}"{_f(fill, extra)}{extra}/>'
def gear(cx, cy, ro, ri, teeth=8):
    pts = []
    for i in range(teeth * 4):
        a = math.radians(i * 360 / (teeth * 4) - 90 + 360 / (teeth * 8))
        r = ro if (i % 4) in (1, 2) else ri
        pts.append((round(cx + r * math.cos(a), 2), round(cy + r * math.sin(a), 2)))
    return pts
WAVES = lambda y=20.6: L(f'M2.5 {y}q2.4-1.4 4.75 0t4.75 0 4.75 0 4.75 0', 1.2, T)

SEDAN = 'M2 16.5V13.6q0-1 1-1.2l4.2-.9 2.4-3h6.2l3 3 2.4.5q.8.2.8 1.1v3.4z'
SEDAN_WIN = 'M10.1 9.4h2.4v2.3H8.3zM13.4 9.4h1.9l2.2 2.3h-4.1z'
HELI = ('M7 11q0-2.8 2.6-2.8h5q3.4 0 4.6 3l.6 2.4q-.2 1.8-2.2 1.8H10q-3 0-3-4.4z')

ICONS = []
def I(id_, cat, name, where, body, notes=''):
    ICONS.append(dict(id=id_, cat=cat, name=name, where=where, body=body, notes=notes))

# ---------------- WEAPONS (26) ----------------
WW = 'weapon wheel, shop rows, HUD weapon block, pickups on the minimap'
I('w-pistol', 'weapon', 'VP-45 pistol', WW,
  Rc(5, 7, 15, 4, .6) + P('M7 11h7v1.6c0 .8-.6 1.4-1.4 1.4H11.2L10 19H5.6l1.6-8z')
  + L('M11.2 13.8c.2 1.4 1.2 1.9 2.4 1.3', .9) + INK('M7 8v2M8.4 8v2M9.8 8v2', .7))
I('w-smg', 'weapon', 'WASP-9 SMG', WW,
  L('M5.4 9.6H2.8v3.6h2.6', 1.1) + Rc(5, 8, 13, 4, .8) + Rc(18, 9.2, 3.6, 1.6) + Rc(11, 12, 2.2, 7, .4)
  + P('M6.5 12h2.6l-.8 5H5.6z') + INK('M14.5 9.2v1.6', .8))
I('w-rifle', 'weapon', 'K4 VANDAL rifle', WW,
  P('M2 9.2 6 8.6v3.8L2 13.4z') + Rc(6, 8, 9, 3.4, .5) + Rc(15, 8.4, 4.6, 2.4, .4) + Rc(19.6, 9, 2.6, 1.1)
  + P('M10.3 11.4h2.4l1.4 5.2-2.4.9z') + P('M7.2 11.4h2l-.7 4H6.6z') + Rc(8, 6.6, 3, 1.4) + INK('M16 9.6h3', .7))
I('w-shotgun', 'weapon', 'MASTIFF-12 shotgun', WW,
  P('M2 8.8 7 8.4V12L2 13.6z') + Rc(7, 8, 4.5, 4, .5) + Rc(11.5, 8, 10.5, 1.6) + Rc(11.5, 9.8, 9, 1.2)
  + Rc(13, 9.6, 5, 2.2, .8) + P('M8 12h2l-.6 3.4H7.2z') + INK('M14.2 9.9v1.6M15.4 9.9v1.6M16.6 9.9v1.6', .6))
I('w-sniper', 'weapon', 'LRX-338 sniper rifle', WW,
  P('M2 9 5.5 8.6v4H4.2L2 14z') + Rc(3, 10, 1.6, 1.4, 0, K) + Rc(5.5, 8.6, 8.5, 2.6, .4) + Rc(14, 9.2, 8, 1)
  + Rc(8.5, 6.4, 1, 2.2) + Rc(12, 6.4, 1, 2.2) + Rc(7, 4.6, 7.5, 2, 1) + Rc(13.5, 4.1, 1.8, 3, .6)
  + L('M17 10.2 15.6 14.6M17 10.2l1.4 4.4', .9) + P('M6.4 11.2h1.8l-.6 3.4H5.8z'))
I('w-lmg', 'weapon', 'HAMMER M7 LMG', WW,
  P('M2 8.6 5.5 8.2v4.6L2 13.6z') + L('M9 7.6V6h4.5v1.6', 1.1) + Rc(5.5, 7.6, 10, 4.6, .6) + Rc(15.5, 8.4, 5, 2.4)
  + C(16.9, 9.6, .45, K) + C(18.4, 9.6, .45, K) + Rc(20.5, 9.1, 1.8, 1) + Rc(9.5, 12.2, 4.4, 4.4, .6)
  + INK('M9.9 14.4h3.6', .7) + P('M6.5 12.2h2l-.6 3.6H5.9z') + L('M19 10.8 17.9 15.2M19 10.8l1.1 4.4', .9))
I('w-dmr', 'weapon', 'ARGUS M20 marksman rifle', WW,
  P('M2 9 6 8.6v3.8L2 13.2z') + Rc(6, 8.4, 9, 3, .4) + Rc(15, 8.6, 4, 2.4, .4) + Rc(19, 9.3, 3.2, 1)
  + Rc(9, 6.8, 1, 1.8) + Rc(12, 6.8, 1, 1.8) + Rc(8, 5, 6, 2, 1) + Rc(10.8, 11.4, 2, 4.6, .3)
  + P('M7 11.4h2l-.7 3.8H6.4z'), 'Scope plus straight box magazine; the sniper has a bipod and no magazine.')
I('w-launcher', 'weapon', 'PIKE LR-84 rocket launcher', WW,
  Rc(3, 8, 15, 3.6, 1) + P('M2 7.2h2.2v5.2H2z') + Rc(9, 6.2, 2.4, 1.8) + P('M8 11.6h1.8l-.4 3.6H7.4z')
  + P('M12.5 11.6h1.8l-.4 3H12.1z') + P('M18 8.1 21.8 9.8 18 11.5z', A), 'Accent = warhead.')
I('w-grenadier', 'weapon', 'THUMPER G6 grenade launcher', WW,
  P('M2 9.4 6 9v3.4L2 13z') + Rc(13, 8.4, 8.6, 3.2, .6) + Rc(15.6, 11.6, 1.6, 3.2, .4) + P('M6.2 12.4h2l-.6 3.8H5.6z')
  + C(10, 10.6, 3.6) + C(10, 8.8, .75, K) + C(8.4, 11.6, .75, K) + C(11.6, 11.6, .75, K))
I('w-knife', 'weapon', 'Knife', WW,
  '<g transform="rotate(-40 12 12)">' + Rc(2.5, 10.7, 6.5, 2.8, 1.2) + Rc(9, 9.4, 1.3, 5.2, .5)
  + P('M10.3 10.4H19.4L22 12.4 10.3 13.6z') + INK('M4.5 11.6v1M6.5 11.6v1', .7) + '</g>')
I('w-bat', 'weapon', 'Baseball bat', WW,
  '<g transform="rotate(-40 12 12)">' + Rc(1.8, 10.6, 1.4, 3, .6) + P('M3 11.3h5.6l10.6-1.5q2.6-.2 2.6 2.4t-2.6 2.4L8.6 13.1H3z')
  + INK('M4.6 11.4v1.6M6.2 11.4v1.6', .6) + '</g>')
I('w-fists', 'weapon', 'Fists (unarmed)', WW,
  Rc(5, 7.5, 13.5, 11, 3.2) + INK('M8.4 7.6v3.6M11.7 7.6v3.6M15 7.6v3.6', 1)
  + P('M5 12.6h7.6q1.6 0 1.6 1.6t-1.6 1.6H5z') + P('M8 18.4h7v3H8z'))
I('w-grenade', 'weapon', 'Grenade', WW,
  E(12, 14.6, 5.2, 5.8) + Rc(10, 6.6, 4, 3, .5) + P('M14 7h3.2l1 4.6-1.1.3L16 8.6h-2z')
  + INK('M7.4 14.6h9.2M12 9.6v10.6', .9) + RING(8.4, 7.4, 1.9, 1.3, A), 'Accent = pin ring.')
I('w-molotov', 'weapon', 'Fire bottle', WW,
  P('M10.2 6.4h3.6v3.2l2.4 2.6V21.2H7.8V12.2l2.4-2.6z') + Rc(9.2, 14, 5.6, 3.8, .3, K)
  + P('M12 1.8c1.8 1.6 2.4 3.2 1.4 4.6h-2.8c-.9-1.3-.3-2.8 1.4-4.6z', A), 'Accent = flame.')
I('w-ammo-pistol', 'weapon', 'Pistol rounds', 'ammo pickups, shop rows',
  Rc(6.4, 11.4, 4, 9, .3, A) + P('M6.4 11.4V9.6q0-3 2-3t2 3v1.8z') + INK('M6.6 18.4h3.6', .7)
  + Rc(13.6, 11.4, 4, 9, .3, A) + P('M13.6 11.4V9.6q0-3 2-3t2 3v1.8z') + INK('M13.8 18.4h3.6', .7), 'Accent = brass cases.')
I('w-ammo-rifle', 'weapon', 'Rifle rounds', 'ammo pickups, shop rows',
  ''.join(Rc(x, 10, 2.8, 10.4, .3, A) + P(f'M{x} 10V8.8l.7-1.1h1.4l.7 1.1V10z', A) + P(f'M{x + .7} 7.7 {x + 1.4} 3.4 {x + 2.1} 7.7z')
          for x in (5.2, 10.6, 16)), 'Accent = brass cases.')
I('w-ammo-shell', 'weapon', 'Shotgun shells', 'ammo pickups, shop rows',
  Rc(6, 4.6, 4.6, 11.6, .8) + Rc(5.7, 16, 5.2, 4.4, .4, A) + INK('M6.2 7.4h4.2', .8)
  + Rc(13.4, 4.6, 4.6, 11.6, .8) + Rc(13.1, 16, 5.2, 4.4, .4, A) + INK('M13.6 7.4h4.2', .8), 'Accent = brass heads.')
I('w-ammo-rocket', 'weapon', 'Rockets', 'ammo pickups, shop rows',
  Rc(10, 8, 4, 10.4, .3) + P('M10 15.4 7.4 20.4H10zM14 15.4l2.6 5H14z') + P('M10 8 12 3 14 8z', A)
  + INK('M10.2 12.2h3.6', .8) + Rc(11, 18.4, 2, 2, 0, K))
I('w-magazine', 'weapon', 'Magazine', 'ammo pickups, reload hint',
  P('M8 4.4h6l3.2 15.4-6.2 1.4z') + P('M9 4.4 9.8 2.8h2.6l.7 1.6z', A) + INK('M9.6 8.4h5M10.4 12h5M11.2 15.6h5', .8))
I('w-armour', 'weapon', 'Body armour', 'shop rows, HUD armour bar',
  P('M7 3h3q2 2.2 4 0h3l1.6 3v14q0 1-1 1H6.4q-1 0-1-1V6z') + INK('M8.4 10.4h7.2M8.4 13.4h7.2M8.4 16.4h7.2', 1)
  + INK('M10 3.2 8.6 8.8M14 3.2l1.4 5.6', .8))
I('w-scope', 'weapon', 'Scope attachment', 'gunsmith panel, shop rows',
  Rc(3, 9.4, 3.2, 5.2, .8) + Rc(5, 10, 11, 4, 1.6) + P('M15.6 9.2 20.8 8.6v6.8l-5.2-.6z') + Rc(9.6, 7.2, 2.6, 2.8, .4)
  + INK('M20.2 9.6v4.8', 1))
I('w-suppressor', 'weapon', 'Suppressor attachment', 'gunsmith panel, shop rows',
  Rc(2.4, 10.4, 3, 3.2, .4) + Rc(5, 8.8, 16.4, 6.4, 2.6) + INK('M9 8.9v6.2M13 8.9v6.2M17 8.9v6.2', .8))
I('w-crowbar', 'weapon', 'Crowbar', WW,
  L('M5.6 19.6 17.2 5.4q1.4-1.8 3-.4l.4.8', 2.2) + L('M5.6 19.6q-1.4 1.4-3 .2', 2.2))
I('w-baton', 'weapon', 'Side-handle baton', WW + '; police loadout',
  L('M4.4 19.8 19.6 4.6', 2.6) + L('M9.2 15 6.8 12.6', 2.4) + INK('M17.6 6.6l1.4 1.4', .8))
I('w-charge', 'weapon', 'Timed charge', WW + '; mission objectives',
  Rc(3.5, 8.5, 17, 11, 1.2) + INK('M7 8.6v10.8M17 8.6v10.8', 1) + Rc(8.4, 10.8, 7.2, 4.4, .6, A)
  + INK('M9.8 12.2v1.6M11.4 12.2v1.6M13 12.2v1.6M14.6 12.2v1.6', .8) + L('M15.6 8.5q1.8-4.4 5.6-3.6', 1), 'Accent = timer face.')
I('w-reticle', 'weapon', 'Aim / target', 'aim assist, mission targets',
  RING(12, 12, 7.4, 1.5) + L('M12 2.2v5M12 16.8v5M2.2 12h5M16.8 12h5', 1.5) + C(12, 12, 1.5, A))

# ---------------- VEHICLES (26) ----------------
VV = 'phone garage list, minimap blips, shop rows, mission briefings'
I('v-sedan', 'vehicle', 'Sedan', VV, P(SEDAN) + P(SEDAN_WIN, K) + W(6.5) + W(17.5))
I('v-coupe', 'vehicle', 'Coupe', VV,
  P('M2 16.5V14q0-1 1-1.2l5-1.3 3.2-2.8h4.4l4.2 3.3 2 .4q.9.2.9 1.2v2.9z') + P('M11.6 9.7h2v2.2H9.4zM14.4 9.7h1l2.6 2.2h-3.6z', K)
  + W(6.4, 16.9, 2.1) + W(17.8, 16.9, 2.1))
I('v-muscle', 'vehicle', 'Muscle car', VV,
  P('M2 16.5v-3.2q0-.9.9-1l3.6-.4 3.4-2.6h4.8l2.6 2.6 4.2.4q.9.1.9 1v3.2z') + P('M2 12.6h2.2v-1.8H2z')
  + P('M10.3 9.6h2.2v2H8.2zM13.4 9.6h1.4l1.8 2h-3.2z', K) + Rc(17.8, 10.6, 2.4, 1.2, .3, A) + W(6.2, 16.6, 2.4) + W(17.6, 16.6, 2.4),
  'Accent = bonnet scoop.')
I('v-suv', 'vehicle', 'SUV', VV,
  P('M2 16.5V9.4q0-1.4 1.4-1.4h11.2l3.6 3.4 2.6.6q1.2.3 1.2 1.4v3.1z') + INK('M3 7.2h10', 1.2)
  + P('M3.6 9.3h3.4v2.6H3.6zM8 9.3h3.4v2.6H8zM12.4 9.3h2l2.6 2.6h-4.6z', K) + W(6.2, 16.6, 2.4) + W(17.5, 16.6, 2.4))
I('v-pickup', 'vehicle', 'Pickup truck', VV,
  P('M2 16.5v-4.6h8.4V7.8h4.4l3.2 3.6 3 .5q1.2.2 1.2 1.3v3.3z') + P('M11.4 8.9h2.8l2.4 2.6h-5.2z', K)
  + INK('M2.4 11.9h7.8', .8) + W(6, 16.6, 2.3) + W(17.6, 16.6, 2.3))
I('v-van', 'vehicle', 'Delivery van', VV + '; Ashford Parcel job',
  P('M2 16.5V7q0-1 1-1h12.6q1 0 1.6.8l3.4 4.4q1.4.6 1.4 1.8v3.5z') + P('M15.4 7.4h1.4l2.8 3.8h-4.2z', K)
  + INK('M13.4 6.6v9.4', .8) + W(6, 16.8, 2.2) + W(17.6, 16.8, 2.2))
I('v-taxi', 'vehicle', 'Taxi', VV + '; Copper Cab job',
  P(SEDAN) + P(SEDAN_WIN, K) + Rc(10.4, 6.2, 4.6, 2, .5, A) + Rc(3.4, 13.6, 17, 1, 0, K)
  + ''.join(Rc(x, 13.6, .9, 1, 0, F) for x in (4.2, 6, 7.8, 9.6, 11.4, 13.2, 15, 16.8, 18.6)) + W(6.5) + W(17.5),
  'Accent = lit roof sign; checker band.')
I('v-police', 'vehicle', 'Police car', VV + '; wanted HUD',
  P(SEDAN) + P(SEDAN_WIN, K) + Rc(9.8, 6.6, 2.9, 1.8, .4, R) + Rc(12.7, 6.6, 2.9, 1.8, .4, B) + INK('M3 14.2h17', 1.4)
  + W(6.5) + W(17.5), 'Uses red and blue together: the one agreed exception (police lights).')
I('v-bus', 'vehicle', 'City bus', VV + '; bus stops',
  P('M2 16.5V6.8q0-1 1-1h17q1 0 1.4 1l.6 2.4v7.3z')
  + P('M3.2 7.4h3v3.2h-3zM7 7.4h3v3.2H7zM10.8 7.4h3v3.2h-3zM14.6 7.4h3v3.2h-3zM18.4 7.4h1.8l.8 3.2h-2.6z', K)
  + W(5.6, 16.8, 2) + W(17.6, 16.8, 2))
I('v-boxtruck', 'vehicle', 'Box truck', VV,
  Rc(2, 5, 13, 10.4, .6) + P('M15.6 16.4V8.4h3.4l2.4 3.6q.6.4.6 1.2v3.2z') + P('M16.6 9.4h2l1.6 2.4h-3.6z', K)
  + Rc(2, 15, 14, 1.4) + W(5.6, 17, 2.1) + W(18.2, 17, 2.1))
I('v-leviathan', 'vehicle', 'The Leviathan (heavy truck)', VV + '; Leviathan missions',
  Rc(2, 6, 12.6, 8.2, .4) + INK('M5.2 6.2v7.8M8.3 6.2v7.8M11.4 6.2v7.8', .7) + Rc(2, 14.2, 20, 1.6)
  + P('M15.2 15V5.8q0-.8.8-.8h3q.9 0 1.2.8l1.6 4.8V15z') + Rc(16.4, 6.4, 3, 3.2, .3, K) + L('M15.9 5V2.6', 1)
  + W(4.2, 17.4, 1.8) + W(8, 17.4, 1.8) + W(18, 17.4, 1.9), 'Long trailer + tall cab; must stay distinct from v-boxtruck.')
I('v-tanker', 'vehicle', 'Fuel tanker', VV,
  Rc(2, 7.2, 13, 7, 3.5) + INK('M6 7.4v6.6M11 7.4v6.6', .8) + Rc(2, 14.2, 20, 1.6)
  + P('M15.8 15V8.6q0-.8.8-.8h2.4q.8 0 1.1.7l1.5 3.5V15z') + Rc(16.8, 9, 2.4, 2.4, .3, K)
  + W(4.4, 17.4, 1.8) + W(8.2, 17.4, 1.8) + W(18.4, 17.4, 1.9))
I('v-motorbike', 'vehicle', 'Motorbike', VV,
  RING(5.4, 16.4, 3, 1.4) + RING(18.4, 16.4, 3, 1.4) + C(5.4, 16.4, .9, K) + C(18.4, 16.4, .9, K)
  + L('M5.4 16.4 9 11.6h5.4l1.6-3.4M16 8.2l2.4 8.2', 1.5) + P('M7.8 11.6q1.4-2.6 5.4-2.2h1.6l-.6 2.2z')
  + L('M15 7.2h2.6', 1.2))
I('v-bicycle', 'vehicle', 'Bicycle', VV,
  RING(5.8, 16, 3.4, 1.2) + RING(18.2, 16, 3.4, 1.2)
  + L('M5.8 16 9.2 10h6.8l2.2 6M9.2 10 12.4 16 16 10M8.4 8.4h2.4M15.4 10l.6-2.6h1.8', 1.3) + C(12.4, 16, .9, K))
I('v-speedboat', 'vehicle', 'Speedboat', VV + '; marina',
  P('M2 13.4h14.6l5.6-1-3.2 5.8H4.6z') + P('M11 13.4l2-3.2h1.6l-1 3.2z', K) + INK('M4 15.6h14', .7) + WAVES(),
  'Accent = water line (teal).')
I('v-supply-boat', 'vehicle', 'Supply boat', VV + '; Bay Supply Co. harbour runs',
  P('M2 13.6h20l-2.8 5H4z') + Rc(3.6, 8, 6, 5.6, .5) + Rc(4.6, 9, 4, 2, .3, K) + L('M6.6 8V3.4', 1)
  + Rc(11.6, 10.4, 3.2, 3.2, .3) + Rc(15.4, 10.4, 3.2, 3.2, .3) + INK('M11.8 12h2.8M15.6 12h2.8', .6) + WAVES(),
  'Cabin aft, crates forward: the harbour-runner boat.')
I('v-container-ship', 'vehicle', 'Container ship', VV + '; Ashford Port',
  P('M2 13.6h20l-2 5H3.6z') + Rc(3, 6, 3.6, 7.6, .3) + Rc(3.6, 7, 2.4, 1.4, 0, K)
  + Rc(8, 9.4, 3.2, 4.2) + Rc(11.4, 9.4, 3.2, 4.2) + Rc(14.8, 9.4, 3.2, 4.2) + Rc(18.2, 9.4, 2.6, 4.2)
  + Rc(11.4, 5.2, 3.2, 4.2, 0, A) + WAVES(21), 'Accent = one container (amber) to read as cargo.')
I('v-heli', 'vehicle', 'Helicopter', VV + '; airport, fort',
  Rc(2.4, 10.2, 5.4, 1.4) + L('M3 7.8v5', 1) + P(HELI) + Rc(12.3, 6.2, 1, 2.2) + L('M4.6 6.2h15.4', 1.2)
  + P('M15.8 9.2h1.8q1.2.6 1.6 2.2h-3.4z', K) + L('M9 17.8h9.6M11 15.6v2.2M16.4 15.6v2.2', 1))
I('v-police-heli', 'vehicle', 'Police helicopter', VV + '; wanted level 3+',
  Rc(2.4, 9.2, 5.4, 1.4) + L('M3 6.8v5', 1) + P('M7 10q0-2.8 2.6-2.8h5q3.4 0 4.6 3l.6 2.4q-.2 1.8-2.2 1.8H10q-3 0-3-4.4z')
  + Rc(12.3, 5.2, 1, 2.2) + L('M4.6 5.2h15.4', 1.2) + P('M15.8 8.2h1.8q1.2.6 1.6 2.2h-3.4z', K)
  + P('M15.4 14.4h1.6l4.4 7.2h-10.4z', B, extra=' fill-opacity=".75"') + L('M8.6 16h7', .9),
  'Accent = blue searchlight beam (75 percent fill opacity, no filter).')
I('v-airliner', 'vehicle', 'Airliner', VV + '; Sundown Regional Airport',
  P('M12 9 21.6 14v1.8L12 13.2 2.4 15.8V14z') + P('M12 18.2l4 2.4v1.2L12 20.8l-4 1v-1.2z') + Rc(11, 2, 2, 20, 1)
  + Rc(6.4, 12.2, 1.4, 2.6, .5) + Rc(16.2, 12.2, 1.4, 2.6, .5) + Rc(11.4, 3.6, 1.2, 1.2, .3, K), 'Top view, nose up.')
I('v-prop-plane', 'vehicle', 'Light aircraft', VV + '; airport',
  Rc(2.4, 8.4, 19.2, 3, 1.2) + Rc(8, 17.2, 8, 2, .6) + Rc(11, 4, 2, 16, 1) + Rc(11.3, 9, 1.4, 1.6, 0, K)
  + L('M9.4 3.6h5.2', 1.2, A), 'Top view; accent = propeller.')
I('v-tank', 'vehicle', 'Tank', VV + '; Fort Redmesa',
  P('M2.6 15.4 4 12h16l1.4 3.4-1.6 2.6H4.2z') + P('M7 12V9.6q0-1.2 1.2-1.2h5.6l1.6 1.4V12z') + Rc(15, 9.2, 7, 1.2)
  + ''.join(C(x, 15.6, .9, K) for x in (6, 9, 12, 15, 18)) + L('M10 8.4V6.6', 1))
I('v-army-truck', 'vehicle', 'Army truck', VV + '; Fort Redmesa',
  P('M2 15V8q0-2 2-2h8.8v9z') + INK('M5 6.2v8.6M8.4 6.2v8.6', .8) + P('M13.4 15.2V9.4h4.2l2.6 3.4h1.4v2.4z')
  + Rc(14.4, 10.2, 2.4, 2, .3, K) + Rc(2, 14.6, 20, 1.4) + W(5, 17.2, 2) + W(9.4, 17.2, 2) + W(18, 17.2, 2))
I('v-forklift', 'vehicle', 'Forklift', VV + '; Ashford Port yard',
  P('M3.4 16.6V10.4h4.4l1.6-4.8h3.8V16.6z') + P('M9.8 7h2v3.2H8.8z', K) + L('M15.6 3.6v13.8', 1.6)
  + L('M15.6 18.2h5.8', 1.4) + Rc(16.6, 11.8, 4.6, 5, .3, A) + L('M12.8 10h2.8', 1) + W(6.2, 17.4, 2.2) + W(12.2, 17.8, 1.7),
  'Accent = pallet load.')
I('v-train', 'vehicle', 'Locomotive', VV + '; rail line',
  P('M2 16.2V8.6q0-1 1-1h14.4q1.4 0 2.2 1l2 3.2q.4.6.4 1.4v3z') + P('M17 9h1.6l1.6 2.6H17z', K)
  + Rc(4, 9, 3, 2.4, .3, K) + Rc(8.4, 9, 3, 2.4, .3, K) + C(20.4, 14, .8, A)
  + W(5, 17.4, 1.5) + W(8.6, 17.4, 1.5) + W(15, 17.4, 1.5) + W(18.6, 17.4, 1.5) + L('M2 19.6h20', .9), 'Accent = headlight.')
I('v-straddle', 'vehicle', 'Straddle carrier', VV + '; Ashford Port container yard',
  Rc(4, 4, 15.6, 2.4, .4) + Rc(4, 6, 2, 11) + Rc(17.6, 6, 2, 11) + Rc(15.4, 2, 3.4, 2.2, .4)
  + Rc(6.6, 9.6, 10.4, 4.8, .3, A) + INK('M9.2 9.8v4.4M11.8 9.8v4.4M14.4 9.8v4.4', .7) + W(5, 18.4, 1.8) + W(18.6, 18.4, 1.8),
  'Port yard machine carrying a container.')

# ---------------- JOBS & PHONE (22) ----------------
JJ = 'phone jobs app, job board rows, mission cards'
BOX = 'M3.5 8 12 4l8.5 4v9.6L12 21.6l-8.5-4z'
I('j-parcel', 'job', 'Parcel (Ashford Parcel)', JJ + '; parcel pickup marker',
  P(BOX) + INK('M3.6 8 12 12l8.4-4M12 12v9.6', 1) + P('M7.4 6 16.2 10.2l-2 .9L5.4 7z', A), 'Accent = tape.')
I('j-parcel-done', 'job', 'Parcel delivered', JJ + '; drop-off confirmation',
  '<g transform="translate(-1.5 -1.5) scale(.9)">' + P(BOX) + INK('M3.6 8 12 12l8.4-4M12 12v9.6', 1) + '</g>'
  + C(17.4, 17.4, 4.4, G) + INK('M15.2 17.5l1.6 1.6 2.9-3.1', 1.5), 'Accent = green tick disc.')
I('j-route', 'job', 'Route', JJ + '; GPS',
  L('M5 18.2q5.5-.6 6.2-6t6.6-4.4', 1.4, F, '1.6 1.4') + C(5, 18.2, 2.2)
  + P('M18 2.4a3.6 3.6 0 0 1 3.6 3.6c0 2.6-3.6 6.2-3.6 6.2s-3.6-3.6-3.6-6.2A3.6 3.6 0 0 1 18 2.4z', T) + C(18, 6, 1.2, K),
  'Accent = teal destination pin (teal = travel).')
I('j-taxi-sign', 'job', 'Taxi roof sign (Copper Cab)', JJ + '; fare available marker',
  P('M4 15.4 6.2 7.6h11.6l2.2 7.8z') + Rc(8, 9.4, 8, 3, .5, A) + Rc(5.6, 15.4, 12.8, 2.4, .4) + INK('M9.4 12.4v3M14.6 12.4v3', .7),
  'Accent = lit panel.')
I('j-meter', 'job', 'Fare meter', JJ + '; taxi fare HUD',
  Rc(3, 5.6, 18, 13, 1.6) + Rc(5, 7.6, 14, 5.2, .6, K)
  + ''.join(Rc(x, 8.6, 1.4, 3.2, .2, A) for x in (6.2, 8.4, 11.6, 13.8)) + C(10.6, 9.4, .4, A) + C(10.6, 11, .4, A)
  + C(7, 15.6, 1, K) + C(12, 15.6, 1, K) + C(17, 15.6, 1, K), 'Accent = digits.')
I('j-passenger', 'job', 'Passenger hailing', JJ + '; taxi pickup marker',
  C(9.4, 5, 2.4) + P('M6 21.4V13q0-3.6 3.4-3.6 1.6 0 2.6.9l3.4-4.4 1.8 1.3-4 5.6v8.6H10.6v-5.6H9v5.6z'))
I('j-tip', 'job', 'Tip', JJ + '; taxi results',
  C(10, 13.4, 7) + RING(10, 13.4, 5, .8, K) + P('M11 9.6q-1-.6-2.2-.4t-1.2 1.3 1.6 1.5 2.4 1.4-.6 2.2-3-.3M10 8.4v1M10 17.4v1', None,
  extra=f' fill="none" stroke="{K}" stroke-width="1.2"') + poly(star_pts(18.6, 5.8, 3.4, 1.4), A), 'Accent = star.')
I('j-anchor', 'job', 'Harbour runner (Bay Supply Co.)', JJ + '; marina marker',
  RING(12, 4.6, 1.8, 1.4) + L('M12 6.6V20.2M8.2 9.2h7.6', 2) + L('M4.6 13.6q.8 6.6 7.4 6.6t7.4-6.6', 2)
  + P('M3.2 15.4 4.4 11.6l2.8 2.6zM20.8 15.4l-1.2-3.8-2.8 2.6z'))
I('j-crate', 'job', 'Cargo crate', JJ + '; harbour supply drops',
  Rc(3.6, 3.6, 16.8, 16.8, 1) + f'<rect x="6.2" y="6.2" width="11.6" height="11.6" fill="none" stroke="{K}" stroke-width="1"/>'
  + INK('M6.2 17.8 17.8 6.2', 1.2) + INK('M3.6 12h2.6M17.8 12h2.6', .8))
I('j-helm', 'job', 'Ship wheel', JJ + '; boat controls hint',
  L('M12 2.4v19.2M2.4 12h19.2M5.2 5.2l13.6 13.6M18.8 5.2 5.2 18.8', 1.4) + RING(12, 12, 5.6, 1.8) + C(12, 12, 2.2, A))
I('j-rank', 'job', 'Rank up', JJ + '; results rank bar',
  P('M5 14 12 10l7 4v2.8l-7-4-7 4z') + P('M5 19 12 15l7 4v2.6l-7-4-7 4z') + P('M5 9 12 5l7 4v2.8l-7-4-7 4z', A),
  'Accent = newest chevron.')
I('j-shift', 'job', 'Shift clock', JJ + '; time limits',
  C(12, 12.4, 9) + INK('M12 7.2v5.2l3.6 2.2', 1.6) + C(12, 4.6, .6, K) + C(12, 20.2, .6, K) + C(4.2, 12.4, .6, K)
  + C(19.8, 12.4, .6, K) + C(12, 12.4, 1, A))
I('j-clipboard', 'job', 'Job sheet', JJ,
  Rc(5, 4, 14, 17.6, 1.4) + Rc(9, 2.4, 6, 3.2, .8, A) + INK('M8 10h8M8 13.4h8M8 16.8h5', 1.2), 'Accent = clip.')
I('j-depot', 'job', 'Depot (Shed 4)', JJ + '; Shed 4, Ashford Port marker',
  P('M2.5 20.6V9l9.5-5 9.5 5v11.6z') + Rc(7, 12, 10, 8.6, 0, K) + L('M7 14.2h10M7 16.4h10M7 18.6h10', .6, F, outline=False)
  + Rc(10, 7.4, 4, 2.4, .4, A), 'Accent = depot number plate.')
I('app-jobs', 'job', 'Phone app: Jobs', 'phone home screen',
  L('M9 7.6V5.6q0-1 1-1h4q1 0 1 1v2', 1.6) + Rc(3, 7.6, 18, 12, 1.6) + INK('M3.2 12.6h17.6', 1) + Rc(10.4, 11.4, 3.2, 2.4, .4, A))
I('app-map', 'job', 'Phone app: Map', 'phone home screen; pause menu tab',
  P('M3 6l5.6-2 6.8 2 5.6-2v14l-5.6 2-6.8-2L3 20z') + INK('M8.6 4.2v13.6M15.4 6.2v13.6', .9)
  + L('M5 15.6q2.6-5.6 5.8-3t7.4-5.8', 1.2, T))
I('app-messages', 'job', 'Phone app: Messages', 'phone home screen; new-message toast',
  P('M4 5h16q1.5 0 1.5 1.5v9q0 1.5-1.5 1.5h-9l-4.6 3.6V17H4q-1.5 0-1.5-1.5v-9Q2.5 5 4 5z')
  + C(8, 11.2, 1.1, K) + C(12, 11.2, 1.1, K) + C(16, 11.2, 1.1, K))
I('app-bank', 'job', 'Phone app: Bank', 'phone home screen; cash HUD',
  Rc(2.5, 5.5, 19, 13, 1.6) + Rc(2.5, 8.2, 19, 2.6, 0, K) + Rc(5, 12.6, 4, 3, .5, A) + INK('M12 15.2h6.4', 1.2), 'Accent = chip.')
I('app-camera', 'job', 'Phone app: Camera', 'phone home screen',
  P('M3.5 8h3.6l1.6-2.6h6.6L16.9 8h3.6q1 0 1 1v9.6q0 1-1 1h-17q-1 0-1-1V9q0-1 1-1z') + C(12, 13.4, 4.4, K)
  + C(12, 13.4, 2.6, A) + Rc(17.4, 9.6, 2, 1.2, .3, K), 'Accent = lens.')
I('app-music', 'job', 'Phone app: Music', 'phone home screen; radio toast',
  L('M9.4 17.4V6.2M19.4 15.4V3.8', 1.6) + P('M9.4 5.8l10-2.4v3l-10 2.4z') + E(7, 17.6, 2.8, 2.2) + E(17, 15.6, 2.8, 2.2))
I('app-settings', 'job', 'Phone app: Settings', 'phone home screen; pause menu',
  poly(gear(12, 12, 9.4, 7.2)) + C(12, 12, 3, K))
I('j-cash', 'job', 'Cash', JJ + '; pay, results, bank',
  Rc(5, 5.2, 16.6, 10.4, 1) + Rc(2.4, 8.4, 16.6, 10.4, 1, G) + C(10.7, 13.6, 2.6, K) + INK('M4.4 10.4h2M15 16.8h2', 1),
  'Accent = green note on top.')

# ---------------- PLACES (30) ----------------
PP = 'city map, phone map, minimap blips, briefing cards'
I('p-home', 'place', 'Home: Halcyon Tower', PP + '; save point',
  Rc(3.6, 13, 4.4, 8) + Rc(16, 15, 4.4, 6) + P('M8 21V5.2l4-3 4 3V21z') + Rc(8.8, 5.4, 6.4, 2.4, .3, A)
  + INK('M10 10.2h4M10 13h4M10 15.8h4M10 18.6h4', 1) + L('M2.4 21.2h19.2', 1.2), 'Accent = penthouse.')
I('p-city', 'place', 'Ashford City', PP,
  Rc(2.6, 11, 5, 10) + Rc(7.6, 5, 4.4, 16) + L('M9.8 5V2.4', 1) + Rc(12, 8, 4, 13) + Rc(16, 13, 5.4, 8)
  + INK('M9 8h1.6M9 11h1.6M9 14h1.6M13.2 11h1.6M13.2 14h1.6M4 14h2M17.4 16h2.6', 1.2))
I('p-ashford-port', 'place', 'Ashford Port (logo mark)', PP + '; harbour job, port gate',
  Rc(2, 2, 20, 20, 3.2, PORT) + P('M12 4.4 16.8 15.2h-2.5l-1-2.4h-2.6l-1 2.4H7.2zM11.1 10.8h1.8L12 8.4z', '#ffffff', True,
  ' stroke="none"') + f'<path d="M4.4 17.6q1.9-1.5 3.8 0t3.8 0 3.8 0 3.8 0M4.4 20q1.9-1.5 3.8 0t3.8 0 3.8 0 3.8 0" fill="none" stroke="#ffffff" stroke-width="1.2"/>',
  'Existing in-game logo: white A over waves on #2c6480. Kept exact; this is the one icon on a solid field.')
I('p-crane', 'place', 'Port crane', PP + '; port crane jobs',
  Rc(2, 5.2, 20, 2.2) + Rc(5, 7, 1.8, 14) + Rc(11, 7, 1.8, 14) + L('M6.8 11.6 11 16.2M11 11.6l-4.2 4.6', .9)
  + Rc(13.4, 7.2, 3, 2.4, .3) + L('M17.6 7.4v4.8', .9) + Rc(15.2, 12.2, 4.8, 2.8, .3, A) + L('M3 21h11', 1.2), 'Accent = hanging container.')
I('p-containers', 'place', 'Container yard', PP,
  Rc(3, 13, 9, 7.4) + Rc(12, 13, 9, 7.4) + Rc(7.5, 5.6, 9, 7.4, 0, A)
  + INK('M5.2 13.2v7M7.5 13.2v7M9.8 13.2v7M14.2 13.2v7M16.5 13.2v7M18.8 13.2v7M9.7 5.8v7M12 5.8v7M14.3 5.8v7', .6))
I('p-marina', 'place', 'The Marina', PP + '; boat pickup',
  P('M3 15.6h18l-2.6 3.4H5.6z') + L('M11.6 15.6V3', 1.1) + P('M12.5 3.6 19 14.6h-6.5z') + P('M10.7 6 5.4 14.6h5.3z') + WAVES(21))
I('p-bar', 'place', 'Bar', PP + '; bar entrances',
  L('M15.2 10h2.2q1.6 0 1.6 1.6v3.4q0 1.6-1.6 1.6h-2.2', 1.8) + Rc(5, 7, 10.4, 13.6, 1.2, A)
  + P('M4.4 8.2q-.4-3.2 2.8-3 1.2-2 3.6-1 2.4-1.4 4.2.6 1.6.2 1.2 3.4z') + INK('M8 11v7M11.4 11v7', 1), 'Accent = beer.')
I('p-club', 'place', 'Night club (Velvet Mirage)', PP + '; Velvet Mirage',
  L('M12 6V2.2', 1) + C(12, 13.2, 7.4) + INK('M4.8 13.2h14.4M5.8 9.6h12.4M5.8 16.8h12.4M12 5.8v14.8M8.6 6.6q-1.8 6.6 0 13.2M15.4 6.6q1.8 6.6 0 13.2', .8)
  + poly(star_pts(19.4, 4.6, 2.8, 1), A), 'Mirror ball; accent = sparkle.')
I('p-airport', 'place', 'Sundown Regional Airport', PP,
  '<g transform="rotate(45 12 11) translate(1.4 0) scale(.86)">' + P('M12 9 21.6 14v1.8L12 13.2 2.4 15.8V14z')
  + P('M12 18.2l4 2.4v1.2L12 20.8l-4 1v-1.2z') + Rc(11, 2, 2, 20, 1) + '</g>' + L('M2.4 21.4h12', 1.4) + L('M16.4 21.4h5.2', 1.4, A),
  'Climbing plane over runway; accent = runway lights.')
I('p-fort', 'place', 'Fort Redmesa', PP + '; restricted zone',
  P('M3 21V10h2.4v1.8h2.2V10H10v1.8h4V10h2.4v1.8h2.2V10H21v11z') + P('M10 21v-4a2 2 0 0 1 4 0v4z', K)
  + L('M12 10V2.8', 1) + P('M12.5 2.8h5.2l-1.4 1.7 1.4 1.7h-5.2z', A), 'Accent = flag.')
I('p-prison', 'place', 'Prison', PP + '; restricted zone, arrest respawn',
  Rc(3.6, 3.6, 16.8, 16.8, 1.4) + Rc(6.4, 6.4, 11.2, 11.2, 0, K)
  + L('M9.2 6.4v11.2M12 6.4v11.2M14.8 6.4v11.2M6.4 10.6h11.2', 1.3, F, outline=False))
I('p-bank', 'place', 'Bank', PP + '; bank missions',
  P('M2.5 8.8 12 3.4l9.5 5.4z') + Rc(3.4, 8.8, 17.2, 1.6) + ''.join(Rc(x, 10.6, 2.4, 7.6) for x in (4.4, 8.6, 13, 17.2))
  + Rc(2.6, 18.2, 18.8, 2.6, .3))
I('p-atm', 'place', 'Cash machine', PP + '; bank app',
  Rc(5, 3, 14, 18, 1.4) + Rc(7, 5.4, 10, 6, .6, K) + INK('M8.4 14h7.2', 1.2)
  + ''.join(C(x, y, .55, K) for x in (9, 12, 15) for y in (16.2,)) + Rc(8, 18.4, 8, 1.4, .3, G), 'Accent = cash slot.')
I('p-diner', 'place', 'Diner', PP,
  P('M4 9.6h12v5.2q0 5.2-6 5.2t-6-5.2z') + L('M16 11.2h1.4q2 0 2 2t-2 2h-1.6', 1.6) + Rc(3, 20, 15, 1.6, .7)
  + L('M8 2.6q-1.2 1.6 0 3t0 3M12 2.6q-1.2 1.6 0 3t0 3', 1.2, A), 'Accent = steam.')
I('p-fuel', 'place', 'Fuel station', PP,
  Rc(4, 4, 10, 16.4, 1.2) + Rc(6, 6.2, 6, 4, .5, K) + L('M14 8h2.2q1.6 0 1.6 1.6v7.2q0 1.4 1.2 1.4t1.2-1.4V9.2l-2.4-2.6', 1.3)
  + Rc(3, 20, 12, 1.6, .4) + P('M9 12.4q2.2 2.6 2.2 4a2.2 2.2 0 0 1-4.4 0q0-1.4 2.2-4z', A), 'Accent = fuel drop.')
I('p-garage', 'place', 'Repair garage', PP + '; repair and respray shop',
  P('M2.6 21V9.6L12 4l9.4 5.6V21z') + Rc(6, 12, 12, 9, 0, K)
  + P('M15.8 12.4a2.6 2.6 0 0 0-3.3 3.2l-4.2 4.2 1.3 1.2 4.2-4.2a2.6 2.6 0 0 0 3.2-3.2l-1.4 1.4-1.3-.3-.3-1.3z', A),
  'Accent = spanner.')
I('p-gun-counter', 'place', 'Gun counter / range', PP + '; weapon shop',
  C(12, 12, 9) + C(12, 12, 6.4, K) + C(12, 12, 4.4) + C(12, 12, 2, A) + L('M12 1.6v3.6M12 18.8v3.6M1.6 12h3.6M18.8 12h3.6', 1.2),
  'Bullseye, not a gun, so it reads as a shop/range rather than a pickup.')
I('p-clothes', 'place', 'Clothes shop', PP,
  P('M8.5 3.6q1.2 1.8 3.5 1.8t3.5-1.8l5 2.4-1.8 4.4-2.4-1v11.2H7.7V9.4l-2.4 1-1.8-4.4z') + INK('M10 4.4q2 2 4 0', .9))
I('p-clinic', 'place', 'Clinic', PP + '; respawn after a fall',
  Rc(3.4, 4, 17.2, 2.4, .4) + Rc(4, 6, 16, 15, 1) + P('M10.2 8h3.6v3.4H17v3.6h-3.2v3.4h-3.6V15H7v-3.6h3.2z', G),
  'Green cross (not red: the red cross is a protected emblem).')
I('p-police-station', 'place', 'Police station', PP + '; wanted HUD',
  P('M3 21V10l9-5 9 5v11z') + Rc(10, 14.6, 4, 6.4, 0, K) + INK('M5.8 13h2.4M15.8 13h2.4M5.8 16.6h2.4M15.8 16.6h2.4', 1.4)
  + Rc(10.4, 1.8, 3.2, 2.4, .8, B), 'Accent = blue roof light.')
I('p-train-station', 'place', 'Train station', PP + '; rail line',
  P('M6 4q0-1.6 1.6-1.6h8.8Q18 2.4 18 4v12.8q0 1.6-1.6 1.6H7.6Q6 18.4 6 16.8z') + Rc(7.6, 4.4, 8.8, 5.2, 1, K)
  + C(8.8, 14.6, 1.1, A) + C(15.2, 14.6, 1.1, A) + L('M8 18.6 5.6 21.6M16 18.6l2.4 3', 1.3), 'Train front; accent = lamps.')
I('p-bus-stop', 'place', 'Bus stop', PP,
  L('M8 10v11.2', 1.6) + C(8, 6.4, 4.4, A) + Rc(6, 4.6, 4, 3.4, .6, K) + Rc(13, 8.6, 6.6, 10, .8)
  + INK('M14.6 11h3.4M14.6 13.4h3.4M14.6 15.8h3.4', 1), 'Accent = stop disc.')
I('p-highway', 'place', 'Desert highway', PP + '; journey legs',
  C(18.6, 4.6, 2.4, A) + P('M9.6 3.4h4.8l6.6 18H3z') + P('M11.6 4.8h.8l.1 2.4h-1zM11.4 9.2h1.2l.2 3.2h-1.6zM11.1 14.8h1.8l.3 4.6h-2.4z', K),
  'Accent = low sun.')
I('p-range', 'place', 'The Range (mesa country)', PP,
  C(16.8, 5.6, 2.6, A) + P('M2 19.6h20l-3-3.4-1.4-6.6H9.4L7.4 14 4.6 15.6z') + INK('M9.4 12.4h7.6', .8) + L('M2 21.2h20', 1),
  'Accent = sun.')
I('p-beach', 'place', 'Beach', PP,
  L('M12 10.8v9.2', 1.4) + P('M3 11a9 7 0 0 1 18 0z') + P('M9.4 4.4q2.6-.8 5.2 0l1.4 6.6H8z', A)
  + P('M2.4 21.6q9.6-3.2 19.2 0z'), 'Accent = canopy panel.')
I('p-lighthouse', 'place', 'Lighthouse', PP,
  P('M9 20.4l1.2-12h3.6l1.2 12z') + INK('M9.8 12.4h4.4M9.5 16.4h5', 1.6) + Rc(9.8, 5.2, 4.4, 3.2, .4, A) + P('M9.2 5.2 12 2.4l2.8 2.8z')
  + L('M3 4.6l4.8 1.6M21 4.6l-4.8 1.6', 1) + Rc(6, 20, 12, 1.6, .3), 'Accent = lamp.')
I('p-shop', 'place', 'Shop', PP + '; Bay Supply Co. counter, corner shops',
  L('M9 10V6.4a3 3 0 0 1 6 0V10', 1.4) + P('M5 8h14l1 13.4H4z') + C(9, 10.4, .8, K) + C(15, 10.4, .8, K))
I('p-parking', 'place', 'Parking / your car', PP + '; YOUR CAR on the phone map',
  Rc(3, 3, 18, 18, 3) + P('M8.6 18.2V5.8h4.4a3.9 3.9 0 0 1 0 7.8h-1.6v4.6zM11.4 8.4v2.8h1.6a1.4 1.4 0 0 0 0-2.8z', K, True))
I('p-waypoint', 'place', 'Waypoint', PP + '; GPS destination',
  E(12, 21, 3.4, 1, K) + P('M12 2.4a6.6 6.6 0 0 1 6.6 6.6c0 4.6-6.6 12-6.6 12S5.4 13.6 5.4 9A6.6 6.6 0 0 1 12 2.4z') + C(12, 9, 2.6, T),
  'Accent = teal (travel).')
I('p-player', 'place', 'You (player marker)', PP + '; minimap centre',
  P('M12 2.4 19.6 20.6 12 16.6 4.4 20.6z', A), 'Solid amber = you; the only all-accent icon.')

# ---------------- POLICE & STATUS (16) ----------------
SS = 'wanted HUD, results cards, pause stats'
STAR = star_pts(12, 12.8, 9.8, 4)
left = [p for p in STAR if p[0] <= 12.01]
I('s-star-full', 'status', 'Wanted star (on)', SS, poly(STAR, A), 'Accent = amber star.')
I('s-star-empty', 'status', 'Wanted star (off)', SS,
  poly(STAR, 'none', f' stroke="{K}" stroke-width="3"') + poly(STAR, K, f' fill-opacity=".45" stroke="{F}" stroke-width="1.4"'),
  'Hollow: cream outline on a half-clear ink fill; reads on sky and on night.')
I('s-star-lost', 'status', 'Wanted star (police lost sight)', SS + '; flashes with motion.star_flash',
  poly(STAR, 'none', f' stroke="{K}" stroke-width="3"') + poly(STAR, K, f' fill-opacity=".45" stroke="{F}" stroke-width="1.4"')
  + poly(left, A, ' stroke="none"') + L('M12 3.2v13.4', .8, K, outline=False),
  'Half-lit: the static frame of the flashing state; alternate with s-star-full.')
I('s-badge', 'status', 'Police', SS,
  P('M12 2.4l7.6 2.8v6.2c0 5-3.4 8.6-7.6 10.2-4.2-1.6-7.6-5.2-7.6-10.2V5.2z') + poly(star_pts(12, 11.6, 4.4, 1.9), B),
  'Accent = police blue star (blue, never amber: amber stars mean your wanted level).')
I('s-siren', 'status', 'Siren / alert', SS,
  L('M12 1.8v2.4M4.4 4.8 6 6.4M19.6 4.8 18 6.4M2.2 11.4h2.4M19.4 11.4h2.4', 1.4) + P('M6.6 17v-5.6a5.4 5.4 0 0 1 10.8 0V17z', B)
  + P('M9 11.4a3 3 0 0 1 2.4-2.9', None, extra=f' fill="none" stroke="{F}" stroke-width="1.2"') + Rc(4.4, 17, 15.2, 3.4, .6))
I('s-cuffs', 'status', 'Handcuffs', SS + '; arrest',
  Rc(5.4, 7.2, 3.2, 3, .6) + Rc(15.4, 7.2, 3.2, 3, .6) + RING(7, 14.2, 3.8, 1.8) + RING(17, 14.2, 3.8, 1.8)
  + L('M10.2 11.4q1.8-2 3.6 0', 1.2))
I('s-arrested', 'status', 'Arrested', SS + '; arrest results card',
  C(12, 8, 3.4) + P('M4.6 21.4q0-7.4 7.4-7.4t7.4 7.4z') + INK('M7.4 3v18.4M10.4 3v18.4M13.6 3v18.4M16.6 3v18.4', 1.4)
  + L('M3 2.6h18', 1.4))
I('s-roadblock', 'status', 'Roadblock', SS + '; minimap warnings',
  L('M6 12v8M18 12v8', 1.6) + L('M3.8 20.6h4.4M15.8 20.6h4.4', 1.4) + Rc(2.4, 7, 19.2, 5, .6)
  + P('M4.6 7h3l-3 5H2.4v-1.4zM10.6 7h3l-3 5h-3zM16.6 7h3l-3 5h-3z', R, extra=' stroke="none"'), 'Accent = red stripes.')
I('s-spikes', 'status', 'Spike strip', SS + '; minimap warnings',
  ''.join(P(f'M{x} 15.2l1.6-5.4 1.6 5.4z') for x in (3, 7.1, 10.4, 13.7, 17.8)) + Rc(2, 15, 20, 3.2, .6)
  + INK('M5 16.6h14', .8))
I('s-evade', 'status', 'Evaded', SS + '; wanted cleared toast',
  P('M2.2 12q5-7 9.8-7t9.8 7q-5 7-9.8 7T2.2 12z') + C(12, 12, 3.6, K) + L('M4.2 20.2 19.8 3.8', 1.8, A), 'Accent = amber slash (good for you).')
I('s-radio', 'status', 'Police radio', SS + '; police scanner toast',
  Rc(13.4, 2, 1.8, 6, .6) + Rc(7, 7, 10, 14.6, 1.6) + Rc(9, 9, 6, 3.6, .4, K) + C(10, 6, 0) + INK('M9.4 15.2h5.2M9.4 17.2h5.2M9.4 19.2h5.2', 1)
  + C(14, 10.8, .7, A), 'Accent = LED.')
I('s-health', 'status', 'Health', SS + '; HUD health bar',
  P('M12 20.6s-8.6-5.2-8.6-11.2A4.6 4.6 0 0 1 12 6.8a4.6 4.6 0 0 1 8.6 2.6c0 6-8.6 11.2-8.6 11.2z', R))
I('s-health-low', 'status', 'Health critical', SS + '; low-health warning',
  P('M12 20.6s-8.6-5.2-8.6-11.2A4.6 4.6 0 0 1 12 6.8a4.6 4.6 0 0 1 8.6 2.6c0 6-8.6 11.2-8.6 11.2z')
  + L('M12 6.8l-1.6 3.6 2.6 2.2-1.8 3.2.8 3', 1.5, R, outline=False), 'Drained heart, red crack.')
I('s-stamina', 'status', 'Stamina / sprint', SS + '; sprint bar',
  C(15.2, 4.4, 2.2) + L('M13.6 8 10.6 13.2M7.8 9.8l3.2-1.8 3 .2 2.6 3.2M10.6 13.2l3 2.6-1 4.8M10.6 13.2l-2.4 3.4H4.4', 2.1))
I('s-searchlight', 'status', 'Being searched for', SS + '; police search zone',
  P('M10 5.2h4l6.2 15.4H3.8z', F, extra=' fill-opacity=".9"') + E(12, 20.6, 8.2, 1.4, K) + Rc(9.2, 2, 5.6, 3.6, 1, B),
  'Dashed blue ring = police search zone; magnifier = they are looking.')
I('s-cctv', 'status', 'Camera watching', SS + '; bank, airport, prison',
  '<g transform="rotate(16 10 9)">' + Rc(3, 6, 12.6, 5.6, 1.2) + Rc(2, 6.8, 1.8, 4, .4, K) + C(5.2, 8.8, .8, R) + '</g>'
  + L('M13.6 13.2l2 4h3.6', 1.5) + Rc(19, 13.6, 2.6, 7.6, .6), 'Accent = red record LED.')


# ---------------- round 2 redesigns (weak in review) ----------------
FIX = {
 's-searchlight': f'<circle cx="12" cy="12" r="9" fill="none" stroke="{K}" stroke-width="3.6"/>'
   + f'<circle cx="12" cy="12" r="9" fill="none" stroke="{B}" stroke-width="2" stroke-dasharray="3.2 2.4"/>'
   + RING(10.8, 10.8, 3.4, 1.8) + L('M13.3 13.3l3.6 3.6', 2.2),
 'w-fists': Rc(4, 17, 7.6, 4.6, 1) + Rc(4.6, 6, 9, 12.4, 3) + ''.join(Rc(10.4, y, 8.8, 3.2, 1.6) for y in (5.6, 8.8, 12, 15.2))
   + P('M5.6 12.4h7.2q2.2 0 2.2 2.1t-2.2 2.1H5.6z'),
 'v-train': P('M2 16.4V8.2h11.6q4.2 0 6.8 3.4l1.6 2.4v2.4z') + P('M15.6 9.2q2.4.4 4 2.6h-4z', K)
   + ''.join(Rc(x, 9.8, 2.4, 2.2, .4, K) for x in (3.4, 6.6, 9.8)) + INK('M2.2 13.6h19.4', 1) + C(20.4, 14.8, .7, A)
   + W(5, 17.6, 1.4) + W(8.2, 17.6, 1.4) + W(14.6, 17.6, 1.4) + W(17.8, 17.6, 1.4) + L('M2 19.8h20', .9),
 'v-police-heli': Rc(2.4, 9.2, 5.4, 1.4) + L('M3 6.8v5', 1) + P('M15.6 14.2h1.6l4.4 7.2h-6z', B, extra=' fill-opacity=".8"')
   + P('M7 10q0-2.8 2.6-2.8h5q3.4 0 4.6 3l.6 2.4q-.2 1.8-2.2 1.8H10q-3 0-3-4.4z')
   + Rc(12.3, 5.2, 1, 2.2) + L('M4.6 5.2h15.4', 1.2) + P('M15.8 8.2h1.8q1.2.6 1.6 2.2h-3.4z', K) + L('M8.6 16.2h7', .9),
 'p-crane': Rc(2, 4.2, 20, 2, .3) + P('M5 21V6.2h1.8L9.4 21H7.6L6 12.6 4.6 21z') + P('M10.4 21V6.2h1.8V21z')
   + L('M6.2 4.2 9 1.8l2.4 2.4', 1) + Rc(12.6, 6.2, 2.8, 2.2, .3) + L('M18.6 6.2v6', .9)
   + Rc(16, 12.2, 5.2, 3, .3, A) + INK('M17.7 12.4v2.6M19.4 12.4v2.6', .6) + WAVES(20.8),
 's-cuffs': RING(7.4, 15, 4, 1.9) + RING(16.6, 9, 4, 1.9) + Rc(2.2, 13.6, 2.4, 2.8, .5) + Rc(19.4, 7.6, 2.4, 2.8, .5)
   + L('M10.6 12.6l.9-.9M12.6 11.4l.9-.9', 1.3) + C(12, 12, .9),
 'p-range': C(18.6, 5, 2.4, A) + P('M13.6 20.4h8.4l-1.8-2.4-.8-3.4h-2.6l-1 3z') + P('M2 20.4h15l-2.4-2.6-1.4-6.2H5.8L4.4 17.6z')
   + INK('M5.4 14.2h8.4M4.8 16.6h9.8', .8) + L('M2 21.4h20', 1),
 's-arrested': Rc(3, 3, 18, 18, 1.6, K) + C(12, 9.4, 3.2) + P('M5.4 21q0-6.6 6.6-6.6t6.6 6.6z')
   + L('M7.4 3.6v16.8M12 3.6v16.8M16.6 3.6v16.8', 1.2) + L('M3.6 3.6h16.8', 1.4)
   + f'<rect x="3" y="3" width="18" height="18" rx="1.6" fill="none" stroke="{F}" stroke-width="1.4"/>',
 'j-tip': E(10, 18.2, 7, 2.4) + E(10, 15.4, 7, 2.4) + E(10, 12.6, 7, 2.4) + INK('M4.4 12.8q5.6 1.8 11.2 0', .8)
   + poly(star_pts(18.4, 6, 3.6, 1.5), A),
 'w-grenade': E(12, 14.6, 5.2, 5.8) + Rc(10, 6.6, 4, 3, .5) + P('M14 7h3.2l1 4.6-1.1.3L16 8.6h-2z')
   + INK('M7.2 12.6h9.6M7.2 16.6h9.6', .9) + RING(8, 6.6, 1.8, 1.3, A) + L('M9.6 7.4h.8', .9, A, outline=False),
 'v-motorbike': RING(5.2, 16.4, 3, 1.5) + RING(18.6, 16.4, 3, 1.5) + C(5.2, 16.4, .9, K) + C(18.6, 16.4, .9, K)
   + P('M5.2 16.4 8.6 12h3l1.6 2.4h2.4l2-3.6 1.6 1.4-1 4.2z') + P('M7 11.8q.4-1.8 2.6-1.8h3.6l1.4 1.8z')
   + L('M15.6 10.8 17 7.4h1.8', 1.3) + Rc(10.4, 12.6, 3.4, 2.4, .4, K),
 'v-leviathan': Rc(2, 5.4, 13.4, 8.6, .4) + INK('M4.6 5.6v8.2M7.2 5.6v8.2M9.8 5.6v8.2M12.4 5.6v8.2', .6)
   + Rc(2, 14, 13.4, 1.4) + Rc(14.6, 14.6, 7.4, 1.4)
   + P('M15.6 14.6V5.4q0-.8.8-.8h2.8q.9 0 1.2.8l1.6 5v4.2z') + Rc(16.6, 6, 2.8, 3.4, .3, K) + L('M16 4.6V2.2', 1)
   + Rc(20.6, 12, 1.4, 1.6, .2, A) + W(3.8, 17.4, 1.7) + W(7.4, 17.4, 1.7) + W(13, 17.4, 1.7) + W(18.4, 17.4, 1.9),
}
for ic in ICONS:
    if ic['id'] in FIX: ic['body'] = FIX[ic['id']]; ic['notes'] = (ic['notes'] + ' Redrawn in round 2.').strip()
assert set(FIX) <= {i['id'] for i in ICONS}

# ---------------- write ----------------
def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">'
            f'<title>{title}</title>'
            f'<g fill="{F}" stroke="{K}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round" paint-order="stroke">'
            f'{body}</g></svg>\n')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ids = [i['id'] for i in ICONS]
    assert len(ids) == len(set(ids)), 'duplicate ids'
    cats = {}
    man = []
    for ic in ICONS:
        cats[ic['cat']] = cats.get(ic['cat'], 0) + 1
        s = svg(ic['body'], ic['name'].replace('&', 'and'))
        ET.fromstring(s)  # well-formed check
        assert len(s.encode()) < 40_000 and '<script' not in s and 'href' not in s and 'filter' not in s
        with open(os.path.join(OUT, ic['id'] + '.svg'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(s)
        cols = sorted(set(c for c in (F, K, A, R, B, G, T, PORT, '#ffffff') if c in s))
        man.append(dict(id=ic['id'], file=f"icons/{ic['id']}.svg", kind=f"icon/{ic['cat']}", name=ic['name'],
                        where_used=ic['where'], real_size_metres=None, colours=cols,
                        notes=('24 px grid. ' + ic['notes']).strip()))
    with open(os.path.join(HERE, 'icons-manifest.json'), 'w', encoding='utf-8') as fh:
        json.dump(man, fh, indent=1)
    print(len(ICONS), cats)
