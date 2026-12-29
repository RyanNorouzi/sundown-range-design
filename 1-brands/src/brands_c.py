"""Round 4: Benton Bros. Garage, Redline Auto Repair, Gila Tyre & Lube, Seawall Hotel, Desert Rose Motel,
Pinnacle Suites, Paloma Cinema, Kessler's Bakery."""
import math
from lib import *


# ---------------------------------------------------------------- 17 BENTON BROS. GARAGE
class BentonBros(Brand):
    id, name, kind, era = 'benton-bros', 'Benton Bros. Garage', 'garage and towing', '1966 enamel, badly rusted'
    where = 'Old garage on the desert highway; tow truck that turns up at wrecks.'
    c1, c2, acc = '#1b3a6b', '#f4f1e8', '#c62e2b'
    wear = 3
    notes = 'Vitreous-enamel plate of 1966: cut corners, a cog with a B, heavy chips down to black iron and rust.'
    logo_box = (240, 100)
    hang_box = (54, 70)
    hang_real = (0.5, 0.6)

    def cog_d(self, r1, r2, n=12):
        pts = []
        for i in range(n * 4):
            a = 2 * math.pi * i / (n * 4)
            r = r2 if (i % 4) in (1, 2) else r1
            pts.append((r * math.cos(a), r * math.sin(a)))
        return poly(pts)

    def mark(self, doc):
        g = G()
        g.add(P(board_d('shield', -44, -48, 88, 96), fill=self.c1))
        g.add(P(board_d('shield', -39, -43, 78, 86), fill='none', stroke=self.c2, stroke_width=2.2))
        g.add(P(poly([(-44, 10), (0, -6), (44, 10), (44, 22), (0, 6), (-44, 22)]), fill=self.acc))
        g.add(G(P(self.cog_d(22, 28), fill=self.c2), C(0, 0, 17, fill=self.c1), transform='translate(0 -14)'))
        g.add(T('B', 'georgia-b', 20, 0, -4, fill=self.c2))
        g.add(T('EST 1966', 'arial-b', 5.4, 0, 36, fill=self.c2, track=1))
        return g

    def logo(self, doc):
        doc.add(P(board_d('notch', 0, 4, 240, 92), fill=self.c1))
        doc.add(P(board_d('notch', 5, 9, 230, 82), fill='none', stroke=self.c2, stroke_width=1.6))
        doc.add(mark(doc, self, 46, 50, 70))
        doc.add(T('BENTON BROS.', 'georgia-b', 20, 160, 50, fill=self.c2, track=1.5, maxw=140))
        doc.add(R(88, 58, 144, 15, fill=self.acc))
        doc.add(T('GARAGE', 'arial-b', 9, 160, 69.5, fill=self.c2, track=6))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(P(board_d('notch', 0, 0, W, H), fill=self.c1))
        doc.add(P(board_d('notch', 6, 6, W - 12, H - 12), fill='none', stroke=self.c2, stroke_width=2.2))
        doc.add(R(100, 58, 400, 18, fill=self.acc))
        doc.add(mark(doc, self, 50, 45, 66), mark(doc, self, W - 50, 45, 66))
        doc.add(T('BENTON BROS. GARAGE', 'georgia-b', 34, W / 2, 50, fill=self.c2, track=2.4, maxw=390))
        doc.add(T('REPAIRS  -  TOWING  -  WELDING  -  TYRES', 'arial-b', 8.6, W / 2, 71, fill=self.c2, track=2))
        doc.add(C(14, 45, 2.6, fill='#222'), C(W - 14, 45, 2.6, fill='#222'))
        doc.add(wear(W, H, 3, 171, chip='#1a1a1a', rust='#8a4a1a', scale=1.2))
        doc.add(wear(W, H, 2, 172, chip='#9a5a22', rust='#6a3410', fade=None))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'shield', 46, 54, self.c1, edge=self.c2, edge_w=1.4, top=14)
        doc.add(out)
        doc.add(G(P(self.cog_d(9, 11.5), fill=self.c2), C(0, 0, 7, fill=self.c1), T('B', 'georgia-b', 8, 0, 4, fill=self.c2),
                  transform='translate(%s %s)' % (f1(x + w / 2), f1(y + 17))))
        doc.add(R(x + 2, y + 31, w - 4, 8, fill=self.acc))
        doc.add(T('GARAGE', 'arial-b', 4.4, x + w / 2, y + 37, fill=self.c2, track=1))
        doc.add(G(wear(w - 10, h - 18, 3, 173, chip='#1a1a1a', rust='#8a4a1a', fade=None), transform='translate(%s %s)' % (x + 5, y + 3)))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 132, W, 14, fill=self.c2), R(0, 146, W, 14, fill=self.acc))
        doc.add(R(0, 210, W, 30, fill='#162238'))
        doc.add(seams(W, H, 100, '#000', 0.3))
        doc.add(mark(doc, self, 90, 76, 116))
        doc.add(T('BENTON BROS.', 'georgia-b', 50, 170, 92, fill=self.c2, anchor='start', track=3, maxw=500))
        doc.add(T('24 HR TOWING & RECOVERY', 'arial-b', 14, 172, 120, fill='#e6b4a8', anchor='start', track=2, maxw=440))
        doc.add(T('MILE 63, DESERT HIGHWAY  -  CALL RIDGE 7-0866', 'arial-b', 10, 350, 192, fill=self.c2, track=1))
        doc.add(T('WE TOW ANYTHING. TWICE IF NEEDED.', 'arial-b', 6, 680, 230, fill='#8aa0c0', anchor='end'))
        doc.add(wear(W, H, 3, 174, chip='#101010', rust='#8a4a1a', scale=1.8))


# ---------------------------------------------------------------- 18 REDLINE AUTO REPAIR
class Redline(Brand):
    id, name, kind, era = 'redline-auto', 'Redline Auto Repair', 'garage and tuning shop', '1993'
    where = 'Tuning and repair garage in the city; where fast cars get fixed.'
    c1, c2, acc = '#141414', '#d8191f', '#f2f2f2'
    wear = 1
    notes = 'Early-90s tuner style: a rev counter needle in the red, wide slanted Arial Black, speed slashes.'
    logo_box = (240, 90)
    hang_box = (66, 42)
    hang_real = (0.62, 0.34)

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 48, fill=self.c1))
        g.add(C(0, 0, 44, fill='none', stroke='#555', stroke_width=1.6))
        for i in range(11):
            a = math.radians(150 + 24 * i)
            r1 = 30 if i % 2 == 0 else 34
            col = self.c2 if i >= 8 else self.acc
            g.add(line(r1 * math.cos(a), r1 * math.sin(a), 39 * math.cos(a), 39 * math.sin(a), stroke=col, w=3 if i % 2 == 0 else 1.8))
        g.add(P(arc_c(0, 0, 41, 41, 342, 390), fill='none', stroke=self.c2, stroke_width=4.4))
        a = math.radians(366)
        g.add(P(poly([(-4 * math.sin(a), 4 * math.cos(a)), (36 * math.cos(a), 36 * math.sin(a)), (4 * math.sin(a), -4 * math.cos(a))]), fill=self.c2))
        g.add(C(0, 0, 6, fill='#2a2a2a', stroke=self.acc, stroke_width=1.2))
        g.add(T('x1000', 'arial-b', 4.4, 0, 24, fill='#888'))
        return g

    def slab(self, x, y, w, h, sk, fill):
        return P(poly([(x + sk, y), (x + w + sk, y), (x + w, y + h), (x, y + h)]), fill=fill)

    def logo(self, doc):
        doc.add(self.slab(0, 6, 222, 78, 18, self.c1))
        doc.add(mark(doc, self, 52, 45, 64))
        doc.add(T('REDLINE', 'black', 26, 90, 50, fill=self.acc, anchor='start', sx=1.15, skew=0.22, maxw=124))
        for i, y in enumerate((56, 61, 66)):
            doc.add(R(90 - i * 6, y, 120 - i * 18, 2.4, fill=self.c2))
        doc.add(T('AUTO REPAIR', 'arial-b', 6.4, 92, 77, fill='#aaa', anchor='start', track=3, skew=0.2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        for i in range(5):
            x = 470 + i * 26
            doc.add(P(poly([(x + 30, 0), (x + 44, 0), (x + 14, H), (x, H)]), fill=self.c2))
        doc.add(R(0, H - 6, 470, 3, fill=self.c2))
        doc.add(mark(doc, self, 48, 44, 70))
        doc.add(T('REDLINE AUTO', 'black', 38, 94, 60, fill=self.acc, anchor='start', sx=1.12, skew=0.22, maxw=360))
        doc.add(T('REPAIR  -  TUNING  -  DIAGNOSTICS  -  DYNO', 'arial-b', 6.6, 96, 77, fill='#9a9a9a', anchor='start', track=2, skew=0.2))
        doc.add(wear(W, H, self.wear, 181, chip='#3a3a3a'))

    def hang(self, doc):
        doc.add(chains(18, 46, 1, 14))
        doc.add(self.slab(5, 15, 52, 24, 8, '#000'), self.slab(4, 14, 52, 24, 8, self.c2))
        doc.add(T('OPEN', 'black', 10, 32, 30.5, fill=self.acc, skew=0.22, track=1))
        doc.add(T('BAYS 1-4', 'arial-b', 3, 32, 35.6, fill=self.c1, skew=0.2, track=0.8))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        for i in range(7):
            x = 380 + i * 46
            doc.add(P(poly([(x + 90, 0), (x + 114, 0), (x + 24, H), (x, H)]), fill=self.c2, opacity=round(1 - i * 0.11, 2)))
        doc.add(mark(doc, self, 600, 90, 120))
        doc.add(T('REDLINE', 'black', 64, 40, 110, fill=self.acc, anchor='start', sx=1.15, skew=0.22, maxw=470))
        doc.add(T('AUTO REPAIR', 'black', 22, 46, 144, fill=self.c2, anchor='start', sx=1.1, skew=0.22, track=4))
        doc.add(T('IF IT HAS A MOTOR, WE CAN MAKE IT LOUDER.', 'arial-b', 9, 46, 206, fill='#bbbbbb', anchor='start', skew=0.18, track=1))
        doc.add(T('PARTS RUNNER 2', 'arial-b', 5, 46, 226, fill='#666', anchor='start'))
        doc.add(wear(W, H, self.wear, 182, chip='#444'))


# ---------------------------------------------------------------- 19 GILA TYRE & LUBE
class GilaTyre(Brand):
    id, name, kind, era = 'gila-tyre', 'Gila Tyre & Lube', 'tyre and quick-lube garage', '2004 vinyl'
    where = 'Tyre shop on the highway at the city edge; mobile fitting truck.'
    c1, c2, acc = '#f5c400', '#111111', '#e8501d'
    wear = 1
    notes = 'Cheap 2000s cut-vinyl: a Gila monster wrapped round a tyre, Impact capitals with hard shadows, too many offers.'
    logo_box = (230, 100)
    hang_box = (56, 66)
    hang_real = (0.5, 0.5)

    def tyre(self, r, tread=True):
        g = G()
        g.add(C(0, 0, r, fill=self.c2))
        if tread:
            n = 22
            for i in range(n):
                a = 360 * i / n
                g.add(R(-r * 0.09, -r - r * 0.04, r * 0.18, r * 0.16, fill=self.c2, transform='rotate(%s)' % f1(a)))
        g.add(C(0, 0, r * 0.62, fill='#3a3a3a'))
        g.add(C(0, 0, r * 0.55, fill='#b8bcc0'))
        for i in range(5):
            a = math.radians(72 * i - 90)
            g.add(C(r * 0.32 * math.cos(a), r * 0.32 * math.sin(a), r * 0.07, fill='#555'))
        g.add(C(0, 0, r * 0.14, fill='#777'))
        return g

    def lizard(self, r):
        """a Gila monster lying over the top of the tyre: fat beaded body, blunt head, short tail"""
        g = G()
        t = 9.0
        rm = r + t / 2 - 1
        body = arc_pts(0, 0, rm + t / 2, rm + t / 2, 205, 330, 20) + arc_pts(0, 0, rm - t / 2, rm - t / 2, 330, 205, 20)
        for a, sgn in ((228, 1), (250, -1), (298, 1), (318, -1)):
            x, y = (rm - 2) * math.cos(math.radians(a)), (rm - 2) * math.sin(math.radians(a))
            x2, y2 = (rm - 9) * math.cos(math.radians(a + 6 * sgn)), (rm - 9) * math.sin(math.radians(a + 6 * sgn))
            g.add(line(x, y, x2, y2, stroke=self.acc, w=3.6, stroke_linecap='round'))
        g.add(P(poly(body), fill=self.acc))
        hx, hy = (rm + 1) * math.cos(math.radians(336)), (rm + 1) * math.sin(math.radians(336))
        g.add(E(hx + 3, hy + 1, 9, 5.6, fill=self.acc, transform='rotate(66 %s %s)' % (f1(hx + 3), f1(hy + 1))))
        g.add(C(hx + 2, hy - 3, 1.2, fill=self.c2))
        tx, ty = rm * math.cos(math.radians(205)), rm * math.sin(math.radians(205))
        g.add(P(poly([(tx + 3, ty - 4), (tx + 1, ty + 4), (tx - 7, ty + 13)]), fill=self.acc))
        for i, a in enumerate(range(212, 330, 9)):
            x, y = rm * math.cos(math.radians(a)), rm * math.sin(math.radians(a))
            g.add(C(x + (1.4 if i % 2 else -1.4) * math.cos(math.radians(a)), y + (1.4 if i % 2 else -1.4) * math.sin(math.radians(a)), 2.3, fill=self.c2))
        return g

    def mark(self, doc):
        g = G()
        g.add(G(self.tyre(30), transform='translate(0 12)'))
        g.add(G(self.lizard(30), transform='translate(0 12)'))
        return g

    def logo(self, doc):
        doc.add(R(0, 0, 230, 100, fill=self.c1))
        doc.add(mark(doc, self, 48, 50, 86))
        doc.add(fx(doc, 'GILA', 'impact', 40, 100, 58, fill=self.c2, anchor='start', shadow=(2.4, 2.4, self.acc), track=1))
        doc.add(T('TYRE & LUBE', 'impact', 14, 101, 80, fill=self.c2, anchor='start', track=1.4))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 0, W, 6, fill=self.c2), R(0, H - 6, W, 6, fill=self.c2))
        doc.add(mark(doc, self, 50, 46, 72))
        doc.add(fx(doc, 'GILA TYRE & LUBE', 'impact', 46, 96, 67, fill=self.c2, anchor='start', shadow=(2.6, 2.6, self.acc), track=1, maxw=330))
        doc.add(P(poly([(446, 10), (594, 10), (594, 80), (432, 80)]), fill=self.acc))
        doc.add(T('OIL CHANGE', 'impact', 13, 516, 33, fill='#ffffff', track=0.6))
        doc.add(T('15 MIN', 'impact', 22, 516, 60, fill=self.c1, track=0.6))
        doc.add(T('NO APPOINTMENT', 'impact', 6, 516, 73, fill='#ffffff', track=0.8))
        doc.add(wear(W, H, self.wear, 191, chip='#fff6c0'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 12))
        doc.add(C(28.8, 41.2, 24, fill='#000', opacity=0.25))
        doc.add(G(self.tyre(23), transform='translate(28 40)'))
        doc.add(C(28, 40, 12.5, fill=self.c1))
        doc.add(T('TYRES', 'impact', 5.4, 28, 42.6, fill=self.c2, track=0.4))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        for i in range(-2, 30):
            x = i * 26
            doc.add(P(poly([(x, 200), (x + 13, 200), (x + 13 + 40, 240), (x + 40, 240)]), fill=self.c2))
        doc.add(R(0, 196, W, 4, fill=self.c2))
        doc.add(mark(doc, self, 590, 90, 140))
        doc.add(fx(doc, 'GILA', 'impact', 84, 40, 112, fill=self.c2, anchor='start', shadow=(4, 4, self.acc), track=2))
        doc.add(fx(doc, 'TYRE & LUBE', 'impact', 30, 40 + width_of('GILA', 'impact', 84, 2) + 16, 112, fill=self.c2, anchor='start', track=1))
        doc.add(T('MOBILE TYRE FITTING - WE COME TO YOUR FLAT', 'impact', 15, 42, 150, fill=self.acc, anchor='start', track=0.6, maxw=440))
        doc.add(T('CALL 0700-GILA-TYRE', 'impact', 12, 42, 178, fill=self.c2, anchor='start', track=1))
        doc.add(wear(W, H, self.wear, 192, chip='#fff6c0'))


# ---------------------------------------------------------------- 20 SEAWALL HOTEL
class Seawall(Brand):
    id, name, kind, era = 'seawall-hotel', 'Seawall Hotel', 'seafront hotel', '1968 modernist'
    where = 'Concrete hotel on the seafront in Ashford City; airport minibus.'
    c1, c2, acc = '#2e6f8e', '#f6f3ec', '#ee7b5c'
    wear = 1
    notes = 'Swiss-school 1968: an S made of two half-circles over sea lines, lowercase sans, one coral dot.'
    logo_box = (230, 100)
    hang_box = (50, 60)
    hang_real = (0.42, 0.42)

    def mark(self, doc, bg=None, fg=None):
        bg = bg or self.c1
        fg = fg or self.c2
        g = G()
        g.add(R(-48, -48, 96, 96, fill=bg))
        g.add(P(arc_c(0, -14, 15, 15, -25, -270) + arc_c(0, 16, 15, 15, -90, 155, False), fill='none', stroke=fg, stroke_width=8))
        g.add(C(28, -34, 5, fill=self.acc))
        for i, y in enumerate((38, 44)):
            g.add(line(-48, y, 48, y, stroke=fg, w=2.4 - i * 0.8))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 90))
        doc.add(T('seawall', 'arial', 30, 104, 54, fill=self.c1, anchor='start', maxw=118))
        doc.add(T('hotel', 'arial', 15, 105, 76, fill=self.acc, anchor='start'))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, 90, H, fill=self.c1))
        g = self.mark(doc)
        g.a['transform'] = 'translate(45 45) scale(0.78)'
        doc.add(g)
        doc.add(T('seawall hotel', 'arial', 40, 118, 60, fill=self.c1, anchor='start', maxw=380))
        doc.add(C(518, 30, 3, fill=self.acc))
        doc.add(T('sea-view rooms', 'arial', 6.6, 586, 50, fill='#5a7a8a', anchor='end'))
        doc.add(T('since 1968', 'arial', 6.6, 586, 61, fill='#5a7a8a', anchor='end'))
        doc.add(wear(W, H, self.wear, 201, chip='#cfc8b8'))

    def hang(self, doc):
        doc.add(line(10, 1, 10, 10, stroke='#333', w=0.8), line(40, 1, 40, 10, stroke='#333', w=0.8))
        doc.add(R(5.8, 11.2, 40, 40, fill='#000', opacity=0.25))
        doc.add(mark(doc, self, 25, 30, 40))
        doc.add(T('reception', 'arial', 3.8, 25, 57, fill=self.c1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        for i, (y, w_) in enumerate(((150, 16), (174, 10), (192, 6), (204, 3), (212, 1.6))):
            doc.add(R(0, y, W, w_, fill=self.c1))
        doc.add(R(0, 220, W, 20, fill='#2b2f33'))
        doc.add(mark(doc, self, 70, 70, 100))
        doc.add(T('seawall hotel', 'arial', 50, 140, 96, fill=self.c1, anchor='start'))
        doc.add(C(530, 60, 4.4, fill=self.acc))
        doc.add(T('airport  -  station  -  seafront', 'arial', 13, 142, 126, fill='#5a7a8a', anchor='start'))
        doc.add(wear(W, H, self.wear, 202, chip='#cfc8b8'))


# ---------------------------------------------------------------- 21 DESERT ROSE MOTEL
class DesertRose(Brand):
    id, name, kind, era = 'desert-rose', 'Desert Rose Motel', 'motor court motel', '1964'
    where = 'Motel on the desert highway; bulb arrow and vacancy neon.'
    c1, c2, acc = '#e56b8a', '#1f7a7a', '#f7d154'
    wear = 2
    notes = 'Mid-60s motor court: a rose of pointed petals, Georgia italic plus neon capitals, a bulb arrow, VACANCY.'
    hang_box = (64, 40)
    hang_real = (0.62, 0.3)

    def rose(self, r, petal, core):
        g = G()
        for layer, (rr, n, rot, op) in enumerate(((r, 8, 0, 1), (r * 0.72, 8, 22.5, 1), (r * 0.45, 6, 0, 1))):
            col = petal if layer != 1 else '#c94a6c'
            g.add(P(poly(star_pts(0, 0, n, rr, rr * 0.5, rot - 90)), fill=col, stroke='#7a1e38', stroke_width=r * 0.03, stroke_linejoin='round'))
        g.add(C(0, 0, r * 0.18, fill=core))
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c2))
        g.add(C(0, 0, 45, fill='none', stroke=self.acc, stroke_width=1.4))
        g.add(self.rose(36, self.c1, self.acc))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#2a8a8a'), (1, '#165a5a')])))
        doc.add(mark(doc, self, 48, 45, 70))
        doc.add(fx(doc, 'Desert Rose', 'georgia-bi', 38, 96, 56, fill=self.c1, anchor='start', outline=(1.8, '#ffffff'), maxw=230))
        doc.add(neon_text(doc, 'MOTEL', 20, 400, 58, self.acc, w=2.4, track=4))
        doc.add(bulbs(334, 12, 466, 12, 14, 1.6), bulbs(334, 78, 466, 78, 14, 1.6))
        doc.add(R(478, 22, 108, 46, fill='#111', rx=3))
        doc.add(neon_text(doc, 'VACANCY', 9.6, 532, 42, '#ff3b3b', w=1.4, track=0.6))
        doc.add(T('TV  -  POOL  -  AIR COOLED', 'arial-b', 5, 532, 58, fill=self.acc, maxw=96))
        doc.add(wear(W, H, self.wear, 211, chip='#c8c0a8', rust='#6a3a1a'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 56, 22, '#111', edge='#444', edge_w=1, chain_col='#444', top=14)
        doc.add(out)
        doc.add(neon_text(doc, 'NO', 5, x + 8, y + 14, '#5a2a2a', w=0.9, core='#6a3a3a'))
        doc.add(neon_text(doc, 'VACANCY', 6.4, x + 33, y + 14.4, '#ff3b3b', w=1.0, track=0.2, maxw=36))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f2ead8'))
        doc.add(R(0, 150, W, 90, fill=self.c2))
        doc.add(R(0, 144, W, 6, fill=self.c1))
        doc.add(P('M440 30L600 30L600 12L660 60L600 108L600 90L440 90Z', fill=self.c1))
        doc.add(bulbs(452, 60, 590, 60, 12, 2.4))
        doc.add(mark(doc, self, 90, 80, 120))
        doc.add(fx(doc, 'Desert Rose', 'georgia-bi', 50, 170, 92, fill=self.c1, anchor='start', outline=(2.4, '#ffffff'), shadow=(3, 3, '#7a1e38'), maxw=260))
        doc.add(T('MOTEL  -  MILE 28  -  HIGHWAY 9', 'arial-b', 11, 172, 124, fill=self.c2, anchor='start', track=2))
        doc.add(T('COLOR TV IN EVERY ROOM  -  HEATED POOL  -  ICE', 'arial-b', 9, 350, 196, fill='#f2ead8', track=1.4))
        doc.add(wear(W, H, self.wear, 212, chip='#fff', rust='#6a3a1a', scale=1.4))


# ---------------------------------------------------------------- 22 PINNACLE SUITES
class Pinnacle(Brand):
    id, name, kind, era = 'pinnacle-suites', 'Pinnacle Suites', 'business hotel', '2016'
    where = 'Glass business hotel downtown near Halcyon Tower; airport shuttle.'
    c1, c2, acc = '#2b2f36', '#c9b38a', '#ffffff'
    wear = 0
    notes = 'Corporate 2010s: three thin peaks, wide-tracked capitals, champagne metal on graphite. Polite and forgettable on purpose.'
    logo_box = (230, 100)
    hang_box = (46, 66)
    hang_real = (0.4, 0.55)

    def mark(self, doc, col=None):
        col = col or self.c2
        g = G()
        st = dict(fill='none', stroke=col, stroke_linejoin='miter', stroke_width=3)
        g.add(P(poly([(-44, 30), (-18, -6), (8, 30)], False), **st))
        g.add(P(poly([(-26, 30), (6, -34), (38, 30)], False), **st))
        g.add(P(poly([(4, 30), (24, 4), (44, 30)], False), **st))
        g.add(line(-48, 30, 48, 30, stroke=col, w=1.6))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 115, 36, 52))
        doc.add(T('PINNACLE', 'arial', 18, 115, 78, fill='#a8925f', track=8, maxw=210))
        doc.add(T('SUITES', 'arial', 6.6, 115, 92, fill='#a8925f', track=6))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#383d45'), (1, '#1f2227')])))
        for y in range(2, H, 3):
            doc.add(line(0, y, W, y, stroke='#ffffff', w=0.3, opacity=0.025))
        champ = metal(doc, '#b49c70', '#efe2c4', '#7e6a46')
        doc.add(G(mark(doc, self, 120, 46, 50), transform='translate(0.8 1)', opacity=0.4))
        doc.add(mark(doc, self, 120, 45, 50))
        doc.add(fx(doc, 'PINNACLE SUITES', 'arial', 26, 360, 56, fill=champ, track=9, shadow=(0.8, 1.2, '#000', 0.5), maxw=360))

    def hang(self, doc):
        doc.add(line(23, 1, 23, 8, stroke='#555', w=0.8))
        doc.add(R(4.8, 9.2, 38, 54, fill='#000', opacity=0.25))
        doc.add(R(4, 8, 38, 54, fill=self.c1))
        doc.add(mark(doc, self, 23, 28, 24))
        doc.add(T('VALET', 'arial', 4.4, 23, 50, fill=self.c2, track=2))
        doc.add(T('PARKING', 'arial', 2.6, 23, 56, fill='#9a9a9a', track=1.4))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        g = self.mark(doc, '#3a3f48')
        g.a['transform'] = 'translate(560 130) scale(2.6)'
        doc.add(g)
        doc.add(R(0, 196, W, 1.2, fill=self.c2))
        doc.add(mark(doc, self, 80, 80, 60))
        doc.add(T('PINNACLE SUITES', 'arial', 26, 130, 92, fill=self.c2, anchor='start', track=9))
        doc.add(T('Airport transfer for guests', 'arial', 11, 132, 118, fill='#9aa0a8', anchor='start'))


# ---------------------------------------------------------------- 23 PALOMA CINEMA
class Paloma(Brand):
    id, name, kind, era = 'paloma-cinema', 'Paloma Cinema', 'cinema', '1965 marquee'
    where = 'Single-screen cinema on a city avenue: marquee fascia and a vertical blade sign.'
    c1, c2, acc = '#a3161f', '#e9b949', '#fff5dc'
    wear = 1
    notes = 'A dove flying out of a film reel; tracked Georgia capitals ringed with bulbs; tall CINEMA blade.'
    logo_box = (100, 100)
    hang_box = (34, 100)
    hang_real = (0.4, 1.2)

    def dove(self, col):
        g = G()
        g.add(P('M-30 6C-20 2 -8 2 0 4C6 -10 16 -22 34 -28C24 -18 18 -8 14 2C20 2 26 4 30 8L22 10C14 14 -2 16 -14 12L-26 18L-22 10Z', fill=col))
        g.add(C(-24, 4, 1.2, fill=self.c1))
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(C(0, 6, 30, fill='none', stroke=self.c2, stroke_width=3))
        for i in range(5):
            a = math.radians(72 * i - 90)
            g.add(C(16 * math.cos(a), 6 + 16 * math.sin(a), 6, fill=self.c2))
        g.add(C(0, 6, 4, fill=self.c2))
        g.add(G(self.dove(self.acc), transform='translate(4 -12) scale(1.05)'))
        g.add(T('PALOMA', 'georgia-b', 7.6, 0, 0, fill=self.c2, arc=(0, 0, -44.5), track=2))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#5a0a10'))
        doc.add(R(4, 4, W - 8, H - 8, fill=self.c1))
        doc.add(R(14, 16, W - 28, H - 32, fill='none', stroke=self.c2, stroke_width=1.6))
        doc.add(bulbs(12, 9, W - 12, 9, 46, 1.6), bulbs(12, H - 9, W - 12, H - 9, 46, 1.6))
        gold = grad(doc, [(0, '#fff0b8'), (0.5, self.c2), (1, '#a8781e')])
        doc.add(fx(doc, 'PALOMA', 'georgia-b', 40, W / 2, 63, fill=gold, track=10, shadow=(2.4, 2.4, '#3a0508'), maxw=270))
        doc.add(mark(doc, self, 60, 45, 50), mark(doc, self, W - 60, 45, 50))
        doc.add(T('CINEMA', 'georgia-b', 6.4, 122, 49, fill=self.acc, track=2.4), T('EST. 1965', 'georgia-b', 6.4, 478, 49, fill=self.acc, track=2.4))
        doc.add(wear(W, H, self.wear, 231, chip='#e8d8b0'))

    def hang(self, doc):
        # tall blade sign, fixed to the wall with two arms
        doc.add(R(0, 8, 6, 2, fill='#333'), R(0, 88, 6, 2, fill='#333'))
        doc.add(R(6.8, 3.2, 26, 94, fill='#000', opacity=0.25))
        doc.add(R(6, 2, 26, 94, fill=self.c1, rx=3))
        doc.add(R(8.5, 4.5, 21, 89, fill='none', stroke=self.c2, stroke_width=0.8, rx=2))
        doc.add(bulbs(9.5, 7, 9.5, 91, 18, 0.55), bulbs(28.5, 7, 28.5, 91, 18, 0.55))
        for i, ch in enumerate('CINEMA'):
            doc.add(T(ch, 'georgia-b', 9.6, 19, 19 + i * 13.6, fill=self.c2))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        # film strip band
        doc.add(R(0, 168, W, 46, fill='#1a1a1a'))
        for x in range(4, W, 16):
            doc.add(R(x, 172, 8, 6, fill=self.acc, rx=1), R(x, 204, 8, 6, fill=self.acc, rx=1))
        for x in range(0, W, 60):
            doc.add(R(x + 3, 182, 54, 18, fill='#3a2a1a'))
        doc.add(mark(doc, self, 600, 84, 130))
        gold = grad(doc, [(0, '#fff0b8'), (0.5, self.c2), (1, '#a8781e')])
        doc.add(fx(doc, 'PALOMA', 'georgia-b', 66, 40, 106, fill=gold, anchor='start', track=12, shadow=(3, 3, '#3a0508'), maxw=470))
        doc.add(T('CINEMA  -  TWO SHOWS NIGHTLY  -  ORCHARD AVENUE', 'georgia-b', 9, 44, 138, fill=self.acc, anchor='start', track=1.6))
        doc.add(wear(W, H, self.wear, 232, chip='#e8d8b0'))


# ---------------------------------------------------------------- 24 KESSLER'S BAKERY
class Kesslers(Brand):
    id, name, kind, era = 'kesslers-bakery', "Kessler's Bakery", 'bakery', '1967'
    where = 'Family bakery in the old part of Ashford City; bread van does the morning round.'
    c1, c2, acc = '#6b3e1f', '#f6e3b0', '#2f5b8a'
    wear = 1
    notes = 'Old-country bakery: the guild pretzel, scalloped blue edging, Georgia italic with a cream outline.'
    logo_box = (100, 100)
    hang_box = (56, 56)
    hang_real = (0.6, 0.55)

    def pretzel_d(self):
        return ('M-6 18C-26 -2 -30 -22 -14 -26C0 -30 6 -12 0 2C-6 -12 0 -30 14 -26C30 -22 26 -2 6 18'
                'M-16 22C-10 10 10 10 16 22')

    def pretzel(self, col, k=1.0):
        g = G(transform='scale(%s)' % k if k != 1 else None)
        d = self.pretzel_d()
        g.add(P(d, fill='none', stroke='#3a200c', stroke_width=11, stroke_linecap='round'))
        g.add(P(d, fill='none', stroke=col, stroke_width=8.4, stroke_linecap='round'))
        g.add(P(d, fill='none', stroke='#e6a868', stroke_width=2.2, stroke_linecap='round', opacity=0.6, transform='translate(-1 -1.2)'))
        for x, y in ((-20, -14), (-12, -24), (12, -22), (22, -10), (-2, 12), (8, 4), (-18, 4)):
            g.add(R(x, y, 1.6, 1.2, fill='#ffffff', opacity=0.9))
        return g

    def mark(self, doc):
        g = G()
        g.add(E(0, 0, 49, 49, fill=self.acc))
        g.add(E(0, 0, 45, 45, fill=self.c2))
        g.add(G(self.pretzel('#a8642a', 0.95), transform='translate(0 -4)'))
        g.add(T('KESSLER', 'georgia-b', 6.6, 0, 0, fill=self.c1, arc=(0, 0, -36), track=2))
        return g

    def scallops(self, x0, x1, y, r, fill):
        d = 'M%s %s' % (f1(x0), f1(y - r))
        x = x0
        while x < x1:
            d += arc_c(x + r, y - r, r, r, 180, 0, False)
            x += 2 * r
        d += 'L%s %sL%s %sZ' % (f1(x), f1(y - 3 * r), f1(x0), f1(y - 3 * r))
        return P(d, fill=fill)

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, W, 8, fill=self.acc))
        doc.add(G(*[R(x, 8, 10, 4, fill=self.acc) for x in range(0, W, 20)]))
        for x in range(0, W, 20):
            doc.add(P(arc_c(x + 10, 12, 10, 6, 0, 180) + 'Z', fill=self.acc))
        doc.add(R(0, H - 5, W, 5, fill=self.acc))
        doc.add(mark(doc, self, 48, 50, 62), mark(doc, self, W - 48, 50, 62))
        kw = width_of("Kessler\u2019s", 'georgia-bi', 34)
        bw = width_of('BAKERY', 'georgia-b', 18, 5)
        x0 = W / 2 - (kw + 14 + bw) / 2
        doc.add(fx(doc, "Kessler\u2019s", 'georgia-bi', 34, x0, 64, fill=self.c1, anchor='start', outline=(1.6, '#ffffff'), shadow=(2, 2, '#c8a870')))
        doc.add(T('BAKERY', 'georgia-b', 18, x0 + kw + 14, 62, fill=self.acc, anchor='start', track=5))
        doc.add(T('BREAD  -  CAKES  -  PRETZELS  -  SINCE 1967', 'georgia-b', 5.6, W / 2, 79, fill=self.c1, track=1.6))
        doc.add(wear(W, H, self.wear, 241, chip='#ffffff'))

    def hang(self, doc):
        doc.add(R(2, 2, 52, 2.4, fill='#2a2a2a'))
        doc.add(line(14, 4, 18, 16, stroke='#2a2a2a', w=0.8), line(42, 4, 38, 16, stroke='#2a2a2a', w=0.8))
        doc.add(G(self.pretzel('#c89a3a', 0.85), transform='translate(28.8 35.2)', opacity=0.25))
        g = self.pretzel('#c89a3a', 0.85)
        doc.add(G(g, transform='translate(28 34)'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, W, 16, fill=self.acc))
        for x in range(0, W, 28):
            doc.add(P(arc_c(x + 14, 16, 14, 9, 0, 180) + 'Z', fill=self.acc))
        doc.add(R(0, 200, W, 40, fill=self.acc))
        doc.add(mark(doc, self, 100, 110, 130))
        doc.add(fx(doc, "Kessler\u2019s", 'georgia-bi', 56, 190, 118, fill=self.c1, anchor='start', outline=(2.4, '#ffffff'), shadow=(3, 3, '#c8a870')))
        doc.add(T('BAKERY', 'georgia-b', 24, 190 + width_of("Kessler\u2019s", 'georgia-bi', 56) + 14, 116, fill=self.acc, anchor='start', track=5, maxw=150))
        doc.add(T('Fresh from the oven at five every morning', 'georgia-i', 14, 192, 154, fill=self.c1, anchor='start'))
        doc.add(T('17 OLD MILL LANE  -  ASHFORD CITY', 'georgia-b', 9, 350, 225, fill=self.c2, track=2))
        doc.add(wear(W, H, self.wear, 242, chip='#ffffff'))


BRANDS = [BentonBros(), Redline(), GilaTyre(), Seawall(), DesertRose(), Pinnacle(), Paloma(), Kesslers()]
