"""Round 1: Copper Cab, Ashford Parcel, Bay Supply Co., Velvet Mirage, Arroyo Airways,
Ashford Savings & Trust, Ironwood Tavern, Grounded Coffee."""
import math
from lib import *


# ---------------------------------------------------------------- 1 COPPER CAB
class CopperCab(Brand):
    id, name, kind, era = 'copper-cab', 'Copper Cab', 'taxi firm', '1974, repainted often'
    where = 'Copper Cab office and rank in Ashford City; taxi job; airport minibus.'
    c1, c2, acc = '#b8642e', '#17140f', '#f1e3c0'
    wear = 1
    notes = 'Disc with a checker belt, the way 1970s cab firms marked their doors. Italic Arial Black, never set straight.'
    hang_box = (68, 46)
    hang_real = (0.68, 0.46)

    def checker(self, x0, x1, y, rows, sq, c_a, c_b, clip_r=None, cx=0, cy=0):
        out = []
        n = int(math.ceil((x1 - x0) / sq))
        for r in range(rows):
            for i in range(n):
                if (i + r) % 2:
                    continue
                xa, xb = x0 + i * sq, min(x1, x0 + (i + 1) * sq)
                ya, yb = y + r * sq, y + (r + 1) * sq
                if clip_r:
                    lim = math.sqrt(max(0, clip_r ** 2 - max((ya - cy) ** 2, (yb - cy) ** 2)))
                    xa, xb = max(xa, cx - lim), min(xb, cx + lim)
                    if xb <= xa:
                        continue
                out.append(R(xa, ya, xb - xa, yb - ya, fill=c_a))
        return out

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c2))
        g.add(C(0, 0, 45, fill=self.c1))
        g.add(R(-44.3, -8, 88.6, 16, fill=self.acc))
        g.add(self.checker(-44, 44, -8, 2, 8, self.c2, None, 44.3))
        g.add(T('COPPER', 'black', 10.5, 0, 0, fill=self.acc, arc=(0, 0, 30), track=0.4))
        g.add(T('CAB', 'black', 17, 1, 34, fill=self.c2, skew=0.16, track=1))
        g.add(C(0, 0, 45, fill='none', stroke=self.acc, stroke_width=1.2))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(self.checker(0, W, 3, 1, 6, self.c1, None))
        doc.add(self.checker(0, W, H - 9, 1, 6, self.c1, None))
        doc.add(R(0, 9, W, 0.8, fill=self.c1), R(0, H - 9.8, W, 0.8, fill=self.c1))
        doc.add(mark(doc, self, 48, 45, 66))
        doc.add(fx(doc, 'COPPER CAB', 'black', 40, 92, 65, fill=self.c1, anchor='start', skew=0.18, track=1,
                   shadow=(2.2, 2.2, '#000'), inline=(0.6, '#f6c08a'), maxw=344))
        doc.add(R(452, 18, 1.2, 54, fill=self.c1))
        doc.add(T('24 HOURS', 'black', 11, 466, 36, fill=self.acc, anchor='start', skew=0.18))
        doc.add(T('ASHFORD 4-2200', 'arial-b', 9.5, 466, 52, fill=self.c1, anchor='start', maxw=124))
        doc.add(T('CITY - AIRPORT - PORT', 'arial-b', 5.2, 466, 64, fill=self.acc, anchor='start', track=0.4, maxw=124))
        doc.add(wear(W, H, self.wear, 11, chip='#5a4a3a'))

    def hang(self, doc):
        # a roof-light shaped board hung from the office bracket
        doc.add(chains(20, 48, 1, 12))
        body = poly([(10, 12), (58, 12), (64, 42), (4, 42)])
        doc.add(P(body, fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(P(body, fill=self.acc))
        doc.add(P(poly([(4, 36), (64, 36), (64, 42), (4, 42)]), fill=self.c2))
        doc.add(self.checker(4.6, 63.4, 36, 2, 3, self.c1, None))
        doc.add(T('TAXI', 'black', 12, 34, 32.5, fill=self.c2, skew=0.16, track=1.5, maxw=38))
        doc.add(T('COPPER CAB', 'black', 3.4, 34, 18.2, fill=self.c1, skew=0.16, track=0.5))
        doc.add(P(body, fill='none', stroke=self.c2, stroke_width=1.2))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#c8743c'), (0.6, self.c1), (1, '#8e4a22')])))
        doc.add(R(0, 150, W, 22, fill=self.acc))
        doc.add(self.checker(0, W, 150, 2, 11, self.c2, None))
        doc.add(R(0, 196, W, 44, fill=self.c2))
        doc.add(seams(W, 196, 140, '#000', 0.15))
        doc.add(mark(doc, self, 590, 82, 120))
        doc.add(fx(doc, 'COPPER CAB', 'black', 62, 36, 104, fill=self.acc, anchor='start', skew=0.18, track=2,
                   shadow=(3.5, 3.5, self.c2), maxw=480))
        doc.add(T('CITY  -  AIRPORT  -  PORT  -  24 HOURS', 'black', 11, 38, 132, fill=self.c2, anchor='start', skew=0.18, maxw=480))
        doc.add(T('ASHFORD 4-2200', 'black', 22, 350, 225, fill=self.c1, skew=0.18))
        doc.add(T('CAB 27', 'arial-b', 6, 664, 190, fill=self.c2, anchor='end'))
        doc.add(T('LICENSED HACKNEY CARRIAGE No. 0127 - ASHFORD CITY', 'arial', 3.4, 20, 190, fill=self.c2, anchor='start'))
        doc.add(wear(W, H, self.wear, 12, chip='#6a3a1c'))


# ---------------------------------------------------------------- 2 ASHFORD PARCEL
class AshfordParcel(Brand):
    id, name, kind, era = 'ashford-parcel', 'Ashford Parcel', 'courier and parcel shops', '2012 rebrand'
    where = 'Shed 4 courier depot, parcel-shop counters, the courier job vans.'
    c1, c2, acc = '#1d2a44', '#f6c21c', '#ffffff'
    wear = 0
    notes = 'Flat 2010s identity: an isometric box whose face becomes an arrow. Lowercase Arial bold wordmark.'
    logo_box = (240, 100)
    hang_box = (52, 66)
    hang_real = (0.45, 0.62)

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-48, -48, 96, 96, 18), fill=self.c1))
        # isometric box
        cx, cy, s = 0, 2, 30
        top = [(cx, cy - s), (cx + s * 0.87, cy - s * 0.5), (cx, cy), (cx - s * 0.87, cy - s * 0.5)]
        left = [(cx - s * 0.87, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx - s * 0.87, cy + s * 0.5)]
        right = [(cx, cy), (cx + s * 0.87, cy - s * 0.5), (cx + s * 0.87, cy + s * 0.5), (cx, cy + s)]
        g.add(P(poly(top), fill='#ffd95a'), P(poly(left), fill=self.c2), P(poly(right), fill='#d9a20c'))
        # tape line on top
        g.add(P(poly([(cx - s * 0.435 - 2.5, cy - s * 0.75 + 1.4), (cx + s * 0.435 - 2.5, cy - s * 0.25 + 1.4),
                      (cx + s * 0.435 + 2.5, cy - s * 0.25 - 1.4), (cx - s * 0.435 + 2.5, cy - s * 0.75 - 1.4)]), fill='#e8b51a'))
        # arrow on the right face, following the isometric slope
        def iso(u, v):
            return (cx + u * s * 0.87, cy - u * s * 0.5 + v * s)
        arrow = [iso(0.12, 0.42), iso(0.5, 0.42), iso(0.5, 0.28), iso(0.86, 0.55), iso(0.5, 0.82), iso(0.5, 0.68), iso(0.12, 0.68)]
        g.add(P(poly(arrow), fill=self.c1))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 0, 240, 100, 14), fill=self.c1))
        doc.add(mark(doc, self, 50, 50, 84))
        doc.add(T('ashford', 'arial-b', 26, 98, 47, fill=self.acc, anchor='start'))
        doc.add(T('parcel', 'arial-b', 26, 98, 82, fill=self.c2, anchor='start'))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#ffffff'))
        doc.add(R(0, H - 7, W, 7, fill=self.c2))
        doc.add(R(430, 0, 170, H - 7, fill=self.c1))
        doc.add(mark(doc, self, 46, 41, 64))
        doc.add(T('ashford parcel', 'arial-b', 34, 88, 58, fill=self.c1, anchor='start', maxw=330))
        doc.add(T('Parcel shop', 'arial-b', 13, 448, 34, fill=self.acc, anchor='start'))
        doc.add(T('Drop off  -  Collect  -  Return', 'arial', 7.5, 448, 50, fill=self.c2, anchor='start', maxw=140))
        doc.add(T('Mon-Sat 7-21', 'arial', 7.5, 448, 66, fill=self.acc, anchor='start'))
        doc.add(R(0, 0, W, 1.2, fill='#000', opacity=0.08))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 44, 48, self.c1, chain_col='#555', top=14)
        doc.add(out)
        doc.add(mark(doc, self, x + w / 2, y + 20, 30))
        doc.add(T('parcel shop', 'arial-b', 4.6, x + w / 2, y + 42, fill=self.c2))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f7f7f5'))
        doc.add(P(poly([(260, H), (W, 30), (W, H)]), fill=self.c2))
        doc.add(P(poly([(330, H), (W, 70), (W, 92), (372, H)]), fill=self.c1))
        doc.add(seams(W, 222, 175, '#000', 0.08))
        doc.add(mark(doc, self, 70, 70, 92))
        doc.add(T('ashford parcel', 'arial-b', 46, 130, 92, fill=self.c1, anchor='start'))
        doc.add(T('Next door by noon.', 'arial-b', 15, 132, 126, fill='#5a6478', anchor='start'))
        doc.add(T('Track a parcel: ASHFORD 300 300', 'arial', 9, 24, 200, fill=self.c1, anchor='start'))
        doc.add(T('AP 1142', 'arial-b', 6, 676, 216, fill=self.c1, anchor='end'))
        doc.add(rub_strip(W, 222, 18, '#2b2e33'))


# ---------------------------------------------------------------- 3 BAY SUPPLY CO.
class BaySupply(Brand):
    id, name, kind, era = 'bay-supply', 'Bay Supply Co.', 'chandlery and hardware merchant', '1961, hand-painted'
    where = 'Harbour-side store near the port; supply runs.'
    c1, c2, acc = '#1f4e5a', '#efe4c8', '#b3362c'
    wear = 2
    notes = 'Sign-writer\'s job from 1961: rope ring and anchor, Georgia capitals with a red drop shadow, chipped paint.'
    hang_box = (56, 72)
    hang_real = (0.5, 0.62)

    def anchor(self, s, col):
        g = G()
        k = s / 50
        st = dict(fill='none', stroke=col, stroke_linecap='round')
        g.add(C(0, -36 * k, 5 * k, fill='none', stroke=col, stroke_width=3 * k))
        g.add(P('M0 %sL0 %s' % (f1(-31 * k), f1(32 * k)), stroke_width=5 * k, **st))
        g.add(P('M%s %sL%s %s' % (f1(-16 * k), f1(-22 * k), f1(16 * k), f1(-22 * k)), stroke_width=4.5 * k, **st))
        g.add(P(arc_c(0, 4 * k, 27 * k, 27 * k, 160, 20), stroke_width=5 * k, **st))
        for sg in (-1, 1):
            x, y = sg * 27 * k * math.cos(math.radians(20)), 4 * k + 27 * k * math.sin(math.radians(20))
            g.add(P(poly([(x, y - 9 * k), (x + sg * 6 * k, y + 2 * k), (x - sg * 4 * k, y + 1 * k)]), fill=col))
        g.add(P(poly([(-5 * k, 33 * k), (0, 39 * k), (5 * k, 33 * k)]), fill=col))
        return g

    def rope(self, r, col, dark, w=4.0, n=64):
        out = [C(0, 0, r, fill='none', stroke=dark, stroke_width=w)]
        for i in range(n):
            a = 2 * math.pi * i / n
            x1, y1 = (r - w * 0.45) * math.cos(a), (r - w * 0.45) * math.sin(a)
            a2 = a + 2 * math.pi / n * 0.9
            x2, y2 = (r + w * 0.45) * math.cos(a2), (r + w * 0.45) * math.sin(a2)
            out.append(line(x1, y1, x2, y2, stroke=col, w=w * 0.42, stroke_linecap='round'))
        return out

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(self.rope(45, '#d9c79a', '#7a6a48', 4, 44))
        g.add(C(0, 0, 40, fill=self.c1))
        g.add(G(self.anchor(24, self.c2), transform='translate(0 2)'))
        g.add(T('BAY SUPPLY CO.', 'georgia-b', 7.2, 0, 0, fill=self.c2, arc=(0, 0, 29.5), track=0.8))
        g.add(T('EST. 1961', 'georgia-b', 5.2, 0, 0, fill=self.acc, arc=(0, 0, -35.5), track=1.2))
        g.add(sparkle(-21, 20, 2.4, fill=self.c2), sparkle(21, 20, 2.4, fill=self.c2))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#5a3e26'))                        # moulding
        doc.add(R(4, 4, W - 8, H - 8, fill=self.c1))
        doc.add(woodgrain(4, 4, W - 8, H - 8, '#0f2c34', 3, step=4.5, op=0.35))
        doc.add(R(9, 9, W - 18, H - 18, fill='none', stroke=self.c2, stroke_width=1.2))
        doc.add(R(11.5, 11.5, W - 23, H - 23, fill='none', stroke=self.acc, stroke_width=0.6))
        doc.add(mark(doc, self, 52, 45, 62), mark(doc, self, W - 52, 45, 62))
        doc.add(fx(doc, 'BAY SUPPLY CO.', 'georgia-b', 36, W / 2, 56, fill=self.c2, track=3, shadow=(2.4, 2.0, self.acc), maxw=390))
        doc.add(T('ROPE  -  PAINT  -  TACKLE  -  HARDWARE', 'georgia-b', 6.6, W / 2, 72, fill=self.c2, track=1.6))
        doc.add(wear(W, H, self.wear, 31, chip='#8f7552', rust='#3a2414'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'shield', 48, 54, self.c1, edge=self.c2, edge_w=1.6, top=14)
        doc.add(out)
        doc.add(G(self.anchor(13, self.c2), transform='translate(%s %s)' % (f1(x + w / 2), f1(y + 26))))
        doc.add(T('BAY SUPPLY', 'georgia-b', 4.4, x + w / 2, y + 9.5, fill=self.c2, track=0.4))
        doc.add(T('CO.', 'georgia-b', 3.6, x + w / 2, y + 44, fill=self.acc, track=0.6))
        doc.add(G(wear(w - 12, h - 20, 2, 33, chip='#8f7552', fade=None), transform='translate(%s %s)' % (x + 6, y + 4)))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 160, W, 80, fill=self.c2))
        doc.add(R(0, 156, W, 2.2, fill=self.acc), R(0, 162, W, 1.0, fill=self.acc))
        doc.add(seams(W, H, 100, '#000', 0.2))
        doc.add(rivets(6, W - 6, 6, 36, 1.1, '#173a44', '#4a7a86'))
        doc.add(mark(doc, self, 96, 80, 124))
        doc.add(fx(doc, 'BAY SUPPLY CO.', 'georgia-b', 50, 420, 92, fill=self.c2, track=4, shadow=(3, 2.6, self.acc), maxw=470))
        doc.add(T('Marine & Hardware Merchants', 'georgia-i', 17, 420, 126, fill=self.c2))
        doc.add(T('HARBOUR ROAD, ASHFORD CITY  -  TEL. ASH 2-1961', 'georgia-b', 9, 350, 192, fill=self.c1, track=1.2))
        doc.add(T('ROPE  -  CHAIN  -  PAINT  -  TACKLE  -  ENGINE SPARES  -  TIMBER', 'arial-b', 6.4, 350, 212, fill=self.acc, track=1))
        doc.add(T('No. 4', 'georgia-b', 6, 684, 150, fill=self.c2, anchor='end'))
        doc.add(wear(W, H, self.wear, 34, chip='#a08a66', rust='#5a3418', scale=1.6))


# ---------------------------------------------------------------- 4 VELVET MIRAGE
class VelvetMirage(Brand):
    id, name, kind, era = 'velvet-mirage', 'Velvet Mirage', 'nightclub and cocktail lounge', '1986 neon, kept alive'
    where = 'The club off the highway before the city (src/road/club).'
    c1, c2, acc = '#2a0f2e', '#e0338e', '#f2c14e'
    wear = 0
    notes = 'Mid-80s neon: a gold deco arch with heat-shimmer lines. Neon drawn as layered strokes, no filters.'
    logo_box = (170, 100)
    hang_box = (60, 64)
    hang_real = (0.56, 0.56)

    def arch_d(self, w, h, x=0, y=0):
        r = w / 2
        return ('M%s %s' % (f1(x - r), f1(y + h / 2)) + 'L%s %s' % (f1(x - r), f1(y - h / 2 + r))
                + arc_c(x, y - h / 2 + r, r, r, 180, 360, False) + 'L%s %s' % (f1(x + r), f1(y + h / 2)))

    def mark(self, doc):
        g = G()
        g.add(P(self.arch_d(64, 88, 0, 2) + 'Z', fill=self.c1))
        g.add(P(self.arch_d(64, 88, 0, 2), fill='none', stroke=self.acc, stroke_width=3.2))
        g.add(P(self.arch_d(52, 76, 0, 2), fill='none', stroke=self.acc, stroke_width=1.1))
        for i, yy in enumerate((10, 20, 30)):
            g.add(P(wave_d(-20, 20, yy, 2.6, 13), fill='none', stroke=self.c2, stroke_width=2.6, stroke_linecap='round'))
        g.add(sparkle(0, -18, 10, fill=self.acc))
        g.add(sparkle(11, -28, 3.5, fill=self.c2))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 0, 170, 100, 6), fill=self.c1))
        doc.add(mark(doc, self, 34, 50, 80))
        doc.add(T('Velvet', 'georgia-bi', 20, 70, 50, fill=self.c2, anchor='start', maxw=92))
        doc.add(fx(doc, 'MIRAGE', 'mono', 13, 72, 74, fill=self.acc, anchor='start', track=3.2, mono_sw=2.2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#140812'))
        doc.add(R(3, 3, W - 6, H - 6, fill=self.c1))
        doc.add(R(3, 3, W - 6, H - 6, fill=grad(doc, [(0, '#3d1642'), (1, '#1d0a20')])))
        for x in (44, W - 44):
            doc.add(neon_use(doc, self.arch_d(40, 66, x, 45) + 'Z', self.acc, 2.0))
            for yy in (52, 60):
                doc.add(neon_use(doc, wave_d(x - 11, x + 11, yy, 1.8, 8), self.c2, 1.6))
        doc.add(neon_text(doc, 'Velvet', 34, 196, 54, self.c2, w=2.6, font='georgia-bi'))
        doc.add(neon_text(doc, 'MIRAGE', 30, 404, 56, self.acc, w=3.0, track=6))
        doc.add(T('COCKTAILS  -  SHOWS  -  OPEN LATE', 'arial-b', 6.4, W / 2, 78, fill='#c9a0c0', track=2.4))
        doc.add(screws([(10, 10), (W - 10, 10), (10, H - 10), (W - 10, H - 10)], 1.2, '#6a4a64'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'diamond', 52, 48, '#160913', edge=self.acc, edge_w=1.4, top=14)
        doc.add(out)
        cx, cy = x + w / 2, y + h / 2
        doc.add(neon_text(doc, 'OPEN', 9, cx, cy + 1, self.c2, w=1.4, track=1))
        doc.add(neon_text(doc, 'LATE', 5, cx, cy + 10, self.acc, w=0.9, track=1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#0e050f'), (0.55, self.c1), (1, '#4a1a4e')], 0, 0, 1, 0)))
        for i in range(9):
            doc.add(P(wave_d(0, W, 168 + i * 7, 3 + i * 0.4, 70 + i * 6), fill='none', stroke=self.c2, stroke_width=1.2, opacity=round(0.5 - i * 0.045, 2)))
        doc.add(neon_use(doc, self.arch_d(110, 170, 590, 112) + 'Z', self.acc, 3.0))
        doc.add(sparkle(590, 80, 22, fill=self.acc))
        doc.add(neon_text(doc, 'Velvet', 64, 70, 100, self.c2, w=4.0, font='georgia-bi', anchor='start'))
        doc.add(neon_text(doc, 'MIRAGE', 44, 78, 158, self.acc, w=4.6, anchor='start', track=10))
        doc.add(T('OFF THE HIGHWAY, BEFORE THE CITY LIGHTS', 'arial-b', 9, 80, 196, fill='#e6c6de', anchor='start', track=1.6))
        doc.add(T('COCKTAILS  -  SHOWS  -  OPEN TILL LATE', 'arial-b', 7, 80, 212, fill=self.acc, anchor='start', track=1.6))




# ---------------------------------------------------------------- 5 ARROYO AIRWAYS
class ArroyoAirways(Brand):
    id, name, kind, era = 'arroyo-airways', 'Arroyo Airways', 'regional airline', '1994 identity'
    where = 'Sundown Regional Airport: check-in desks, gates, catering trucks; matches the ARROYO AIRWAYS jet livery.'
    c1, c2, acc = '#173a6b', '#d4683a', '#f3b63a'
    wear = 0
    notes = 'Early-90s airline: a sun behind a terracotta swoosh that doubles as a dry riverbed. Wide italic capitals.'
    logo_box = (220, 100)
    hang_box = (64, 44)
    hang_real = (0.6, 0.34)

    def swoosh(self, x0, y0, x1, y1, t0, t1, bend):
        """tapered crescent from (x0,y0) to (x1,y1); thickness t0 at start, t1 at end"""
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + bend
        d = 'M%s %sQ%s %s %s %s' % (f1(x0), f1(y0), f1(mx), f1(my), f1(x1), f1(y1))
        d += 'L%s %sQ%s %s %s %sZ' % (f1(x1), f1(y1 + t1), f1(mx), f1(my + (t0 + t1)), f1(x0), f1(y0 + t0))
        return d

    def mark(self, doc):
        g = G()
        g.add(C(8, -12, 30, fill=self.acc))
        g.add(P(self.swoosh(-48, 26, 48, -30, 4, 14, 30), fill=self.c2))
        g.add(P(self.swoosh(-46, 40, 48, -8, 2, 6, 28), fill=self.c1))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 0, 220, 100, 10), fill='#ffffff'))
        doc.add(mark(doc, self, 46, 52, 76))
        doc.add(T('ARROYO', 'black', 28, 92, 54, fill=self.c1, anchor='start', sx=1.08, skew=0.14, maxw=116))
        doc.add(T('AIRWAYS', 'arial-b', 11, 94, 74, fill=self.c2, anchor='start', track=6.4, skew=0.14, maxw=112))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#22508f'), (1, '#10294d')])))
        doc.add(R(0, H - 10, W, 6, fill=self.c2), R(0, H - 4, W, 4, fill=self.acc))
        doc.add(R(452, 0, 148, H - 10, fill='#0c1f3b'))
        doc.add(C(50, 42, 34, fill='#ffffff'))
        doc.add(mark(doc, self, 50, 43, 54))
        doc.add(T('ARROYO AIRWAYS', 'black', 30, 98, 56, fill='#ffffff', anchor='start', sx=1.05, skew=0.14, maxw=340))
        doc.add(T('CHECK-IN', 'arial-b', 9, 526, 32, fill='#9fb6d6', track=3))
        doc.add(T('12 - 18', 'black', 22, 526, 62, fill=self.acc, skew=0.1))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 56, 26, self.c1, chain_col='#777', top=14)
        doc.add(out)
        doc.add(C(x + 12, y + 13, 9.5, fill='#fff'))
        doc.add(mark(doc, self, x + 12, y + 13.5, 15))
        doc.add(T('BAG DROP', 'black', 6.4, x + 24, y + 12.5, fill='#ffffff', anchor='start', skew=0.12, maxw=29))
        doc.add(T('ARROYO AIRWAYS', 'arial-b', 2.4, x + 24, y + 18.5, fill=self.acc, anchor='start', track=0.5, maxw=29))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f5f6f7'))
        # cheatline that rises to the rear, like the aircraft
        doc.add(P('M0 176L330 176Q520 176 700 90L700 128Q540 196 340 196L0 196Z', fill=self.c1))
        doc.add(P('M0 160L330 160Q510 160 700 62L700 80Q520 172 336 172L0 172Z', fill=self.c2))
        doc.add(P('M0 152L330 152Q505 152 700 50L700 58Q510 158 334 158L0 158Z', fill=self.acc))
        doc.add(R(0, 196, W, 44, fill='#dfe3e8'))
        doc.add(seams(W, 196, 116, '#000', 0.09))
        doc.add(T('ARROYO', 'black', 56, 40, 110, fill=self.c1, anchor='start', sx=1.08, skew=0.14))
        doc.add(T('AIRWAYS', 'arial-b', 20, 44, 140, fill=self.c2, anchor='start', track=11, skew=0.14))
        doc.add(mark(doc, self, 600, 60, 90))
        doc.add(T('INFLIGHT CATERING', 'arial-b', 9, 44, 222, fill=self.c1, anchor='start', track=2))
        doc.add(T('AA-CT 17', 'arial-b', 7, 660, 222, fill=self.c1, anchor='end'))
        doc.add(chevron_tape(0, 232, W, 4, '#d62b2b', '#ffffff', 20))


# ---------------------------------------------------------------- 6 ASHFORD SAVINGS & TRUST
class AshfordSavings(Brand):
    id, name, kind, era = 'ashford-savings', 'Ashford Savings & Trust', 'bank', '1963 modernist refit'
    where = 'The bank in Ashford City (bank job); branch fascia, ATM lobby, cash van.'
    c1, c2, acc = '#1e4a3a', '#e7e1d2', '#b8923a'
    wear = 1
    notes = 'Arch of seven stones with a bronze keystone: safe, old, solid. Tracked Georgia capitals, bronze on stone.'
    logo_box = (250, 100)
    hang_box = (52, 62)
    hang_real = (0.5, 0.56)

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 48, fill=self.c1))
        g.add(C(0, 0, 44, fill='none', stroke=self.acc, stroke_width=1.6))
        # a small portico: pediment, two columns, keystone with the A in the doorway
        g.add(P(poly([(-34, -18), (0, -36), (34, -18)]), fill=self.c2))
        g.add(P(poly([(-26, -21), (0, -32), (26, -21)]), fill=self.c1))
        g.add(R(-36, -18, 72, 5, fill=self.c2))
        for x in (-30, 20):
            g.add(R(x, -11, 10, 36, fill=self.c2))
            g.add(R(x - 2, -13, 14, 3, fill=self.c2), R(x - 2, 24, 14, 3, fill=self.c2))
            g.add(line(x + 3.3, -9, x + 3.3, 23, stroke=self.c1, w=0.8), line(x + 6.7, -9, x + 6.7, 23, stroke=self.c1, w=0.8))
        g.add(P(poly([(-10, -10), (10, -10), (7, 8), (-7, 8)]), fill=self.acc))
        g.add(T('A', 'georgia-b', 12, 0, 4, fill=self.c1))
        g.add(R(-38, 27, 76, 4, fill=self.acc))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 92))
        doc.add(T('ASHFORD', 'georgia-b', 26, 104, 50, fill=self.acc, anchor='start', track=5, maxw=140))
        doc.add(T('SAVINGS & TRUST', 'georgia', 11, 106, 72, fill=self.acc, anchor='start', track=3.6, maxw=138))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#efeadf'), (1, '#d6cfbf')])))
        for x in range(0, W, 75):
            doc.add(line(x, 0, x, H, stroke='#a89f8c', w=0.6))
        doc.add(line(0, 45, W, 45, stroke='#a89f8c', w=0.5))
        doc.add(R(0, 0, W, 3, fill='#bdb4a2'), R(0, H - 3, W, 3, fill='#a89f8c'))
        bronze = metal(doc, '#a8823a', '#e2c27a', '#6e521f')
        doc.add(G(mark(doc, self, 52, 46, 58), transform='translate(1.2 1.6)', opacity=0.3))
        doc.add(mark(doc, self, 52, 45, 58))
        doc.add(fx(doc, 'ASHFORD SAVINGS & TRUST', 'georgia-b', 28, 345, 58, fill=bronze, track=4.4,
                   shadow=(1.4, 2.0, '#3a3226', 0.45), maxw=460))
        doc.add(screws([(x, 22) for x in (120, 560)], 0.8, '#8c7a55'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'oval', 44, 46, self.c1, edge=self.acc, edge_w=1.4, top=14)
        doc.add(out)
        doc.add(mark(doc, self, x + w / 2, y + 19, 24))
        doc.add(T('BANK', 'georgia-b', 5, x + w / 2, y + 38.5, fill=self.acc, track=1.4))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#26584a'), (1, '#173a2e')])))
        doc.add(R(0, 40, W, 1.2, fill=self.acc), R(0, 44, W, 0.5, fill=self.acc))
        doc.add(R(0, 196, W, 1.2, fill=self.acc))
        doc.add(seams(W, H, 175, '#000', 0.2))
        for x in range(30, W, 88):
            doc.add(rivets(x, x + 60, 20, 5, 1.0, '#173a2e', '#5a8a7a'))
        doc.add(mark(doc, self, 120, 118, 110))
        doc.add(T('ASHFORD SAVINGS & TRUST', 'georgia-b', 22, 200, 112, fill=self.acc, anchor='start', track=3, maxw=470))
        doc.add(T('SECURE CASH TRANSIT', 'arial-b', 11, 202, 138, fill=self.c2, anchor='start', track=4))
        doc.add(T('CREW CANNOT OPEN THE SAFE', 'arial-b', 6.4, 202, 172, fill='#9fbcae', anchor='start', track=1.5))
        doc.add(T('UNIT 06', 'arial-b', 7, 670, 30, fill=self.c2, anchor='end', track=1))
        doc.add(chevron_tape(0, 214, W, 8, '#f2c400', '#1c1c1c', 18))
        doc.add(wear(W, H, self.wear, 61, chip='#0f2a21'))


# ---------------------------------------------------------------- 7 IRONWOOD TAVERN
class IronwoodTavern(Brand):
    id, name, kind, era = 'ironwood-tavern', 'Ironwood Tavern', 'bar', '1978, carved and gilded'
    where = 'Bar with guards (bar jobs); matches the IRONWOOD TAVERN flyer already on city walls.'
    c1, c2, acc = '#3b2618', '#d99a3e', '#2f5a3a'
    wear = 2
    notes = 'Carved-board bar sign: a gnarled desert ironwood tree, gilded Georgia capitals on dark planks.'
    hang_box = (60, 70)
    hang_real = (0.56, 0.6)

    def tree(self, col, k=1.0):
        """desert ironwood: several twisting trunks under a wide, flat, layered crown"""
        g = G()
        st = dict(fill='none', stroke=col, stroke_linecap='round')
        g.add(P('M-2 30C-3 22 -1 16 -8 8C-12 4 -16 2 -22 0', stroke_width=4.2, **st))
        g.add(P('M0 30C1 20 4 14 2 6C1 2 -2 -1 -4 -4', stroke_width=3.6, **st))
        g.add(P('M2 30C4 22 10 16 16 10C20 6 24 4 28 3', stroke_width=3.6, **st))
        g.add(P('M-8 9C-6 4 -9 0 -12 -3', stroke_width=2, **st))
        g.add(P('M10 15C14 10 12 4 14 0', stroke_width=2, **st))
        for cx, cy, rx, ry in ((-20, -2, 14, 6), (-4, -8, 17, 7), (14, -5, 16, 6.5), (27, 2, 10, 4.5), (-30, 4, 8, 3.8), (4, -14, 10, 4.5), (-14, -11, 8, 3.5)):
            g.add(E(cx, cy, rx, ry, fill=col))
        g.add(P('M-34 7Q-20 1 -6 5Q8 0 20 5Q30 3 37 6', fill='none', stroke='#000', stroke_width=0.9, opacity=0.25))
        g.add(R(-30, 30, 60, 2.2, fill=col))
        if k != 1.0:
            g.a['transform'] = 'scale(%s)' % k
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(C(0, 0, 45, fill='none', stroke=self.c2, stroke_width=2.2))
        g.add(C(0, 0, 42, fill='none', stroke=self.c2, stroke_width=0.6))
        g.add(G(self.tree(self.c2, 0.82), transform='translate(0 -2)'))
        g.add(T('EST.', 'georgia-b', 5, -27, 32, fill=self.c2))
        g.add(T('1978', 'georgia-b', 5, 27, 32, fill=self.c2))
        return g

    def logo(self, doc):
        doc.add(E(50, 50, 49, 49, fill=self.c1))
        doc.add(woodgrain(8, 10, 84, 80, '#1c120a', 7, step=3, op=0.5))
        doc.add(C(50, 50, 45, fill='none', stroke=self.c2, stroke_width=2))
        doc.add(G(self.tree(self.c2, 0.6), transform='translate(50 52)'))
        doc.add(T('IRONWOOD', 'georgia-b', 9.5, 50, 50, fill=self.c2, arc=(50, 50, 33), track=1.2))
        doc.add(T('TAVERN', 'georgia-b', 8, 50, 50, fill=self.c2, arc=(50, 50, -41), track=2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(woodgrain(0, 0, W, H, '#1a0f07', 71, step=3.4, op=0.55))
        doc.add(planks(0, 0, W, H, 3, '#140b05', None))
        doc.add(R(0, 0, W, H, fill='none', stroke='#1a0f07', stroke_width=5))
        gold = grad(doc, [(0, '#f6d28a'), (0.5, self.c2), (1, '#9a6420')])
        doc.add(G(self.tree(self.c2, 0.95), transform='translate(48 42)'), G(self.tree(self.c2, 0.95), transform='translate(552 42)'))
        doc.add(fx(doc, 'IRONWOOD TAVERN', 'georgia-b', 34, W / 2, 55, fill=gold, track=3.4, outline=(1.2, '#120a04'),
                   shadow=(1.6, 1.8, '#000', 0.6), maxw=410))
        doc.add(T('COLD BEER  -  POOL  -  SINCE 1978', 'georgia-b', 7, W / 2, 75, fill='#e9d3a8', track=2))
        doc.add(wear(W, H, self.wear, 72, chip='#7a5a3a', rust='#000'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'arch', 52, 54, self.c1, edge=self.c2, edge_w=1.4, top=14)
        doc.add(out)
        doc.add(G(self.tree(self.c2, 0.55), transform='translate(%s %s)' % (f1(x + w / 2), f1(y + 25))))
        doc.add(T('TAVERN', 'georgia-b', 6, x + w / 2, y + 48, fill=self.c2, track=1.2))
        doc.add(G(wear(w - 14, h - 22, 2, 73, chip='#7a5a3a', fade=None), transform='translate(%s %s)' % (x + 7, y + 14)))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.acc))
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#000', 0), (1, '#000', 0.35)])))
        # gold pinstripe panel with corner flourishes
        doc.add(P(rrect_d(18, 16, W - 36, H - 50, 14), fill='none', stroke=self.c2, stroke_width=1.6))
        doc.add(P(rrect_d(24, 22, W - 48, H - 62, 10), fill='none', stroke=self.c2, stroke_width=0.6))
        for (x, y, sx, sy) in ((24, 22, 1, 1), (W - 24, 22, -1, 1), (24, H - 40, 1, -1), (W - 24, H - 40, -1, -1)):
            doc.add(P('M0 14C8 14 14 8 14 0M6 22C18 20 22 14 22 4', fill='none', stroke=self.c2, stroke_width=1.0,
                      transform='translate(%s %s) scale(%s %s)' % (x, y, sx, sy)))
        doc.add(mark(doc, self, 112, 96, 112))
        gold = grad(doc, [(0, '#f6d28a'), (0.5, self.c2), (1, '#9a6420')])
        doc.add(fx(doc, 'IRONWOOD TAVERN', 'georgia-b', 40, 420, 98, fill=gold, track=3, shadow=(2, 2.4, '#10200f'), maxw=410))
        doc.add(T('Mobile Bar & Private Events', 'georgia-i', 16, 420, 130, fill='#f1e2c2'))
        doc.add(T('PARTIES  -  WEDDINGS  -  WAKES', 'georgia-b', 7.5, 420, 160, fill=self.c2, track=2.4))
        doc.add(R(0, 210, W, 30, fill='#1d2a1d'))
        doc.add(wear(W, H, self.wear, 74, chip='#9aa58c', rust='#5a3a1a', scale=1.4))


# ---------------------------------------------------------------- 8 GROUNDED COFFEE
class GroundedCoffee(Brand):
    id, name, kind, era = 'grounded-coffee', 'Grounded Coffee', 'coffee bar', '2017'
    where = 'Coffee bar (the GROUNDED COFFEE sign in the game); cart at the airport.'
    c1, c2, acc = '#26231f', '#f4f1ea', '#c45a3b'
    wear = 0
    notes = 'Line-art horizon with a bean rising like the sun. Thin lowercase Arial, lots of empty space.'
    logo_box = (200, 100)
    hang_box = (52, 62)
    hang_real = (0.45, 0.45)

    def mark(self, doc, col=None, sun=None):
        col = col or self.c1
        sun = sun or self.acc
        g = G()
        st = dict(fill='none', stroke=col, stroke_linecap='round')
        g.add(C(0, 0, 46, stroke_width=3.2, **st))
        g.add(P(arc_c(0, 6, 17, 22, 180, 360) + 'Z', fill=sun))
        g.add(P('M-9 6C-4 -2 4 -6 4 -16', fill='none', stroke=self.c2, stroke_width=2.4, stroke_linecap='round'))
        g.add(line(-46, 6, 46, 6, stroke=col, w=3.2))
        g.add(line(-40, 16, 40, 16, stroke=col, w=2.0))
        g.add(line(-32, 25, 32, 25, stroke=col, w=1.4))
        g.add(line(-20, 33, 20, 33, stroke=col, w=1.0))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 46, 50, 80))
        doc.add(T('grounded', 'arial', 27, 96, 54, fill=self.acc, anchor='start', maxw=98))
        doc.add(T('COFFEE', 'arial-b', 7.6, 98, 70, fill=self.acc, anchor='start', track=6.2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 0, W, H, fill='none', stroke='#3a3630', stroke_width=2))
        g = self.mark(doc, self.c2)
        g.a['transform'] = 'translate(176 45) scale(0.6)'
        doc.add(g)
        doc.add(T('grounded', 'arial', 34, 214, 57, fill=self.c2, anchor='start'))
        doc.add(T('COFFEE', 'arial-b', 7, 216, 74, fill=self.acc, anchor='start', track=6))
        doc.add(C(560, 45, 2.2, fill=self.acc))
        doc.add(T('roasted in ashford', 'arial', 5.2, 552, 47, fill='#a39c90', anchor='end'))

    def hang(self, doc):
        doc.add(line(26, 1, 26, 8, stroke='#222', w=1.0))
        doc.add(C(26, 34, 25, fill='#000', opacity=0.2, transform='translate(0.8 1.2)'))
        doc.add(C(26, 34, 25, fill=self.c2))
        doc.add(C(26, 34, 25, fill='none', stroke=self.c1, stroke_width=0.8))
        doc.add(mark(doc, self, 26, 34, 38))
        doc.add(R(23, 6, 6, 3, fill='#222'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(P(arc_c(560, 150, 130, 160, 180, 360) + 'Z', fill=self.acc))
        doc.add(P('M490 150C520 100 590 60 590 -6', fill='none', stroke=self.c1, stroke_width=12, stroke_linecap='round'))
        for i, (y, w_) in enumerate(((150, 8), (176, 5), (198, 3.4), (216, 2.2))):
            doc.add(line(0, y, W, y, stroke=self.c2, w=w_))
        doc.add(T('grounded', 'arial', 52, 40, 100, fill=self.c2, anchor='start'))
        doc.add(T('COFFEE', 'arial-b', 11, 43, 124, fill=self.acc, anchor='start', track=10))
        doc.add(T('for people who are up too early', 'arial', 8, 43, 232, fill='#a39c90', anchor='start'))


BRANDS = [CopperCab(), AshfordParcel(), BaySupply(), VelvetMirage(), ArroyoAirways(), AshfordSavings(), IronwoodTavern(), GroundedCoffee()]
