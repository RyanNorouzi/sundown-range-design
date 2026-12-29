"""Round 5: Dunmore Hardware, Sunbelt Shuttle, Halfmoon Brewery, Saltpan Lager, Coyote Wells Brewing Co.,
Sundial Petroleum, Pronghorn Fuel, Kova Energy."""
import math
from lib import *


# ---------------------------------------------------------------- 25 DUNMORE HARDWARE
class Dunmore(Brand):
    id, name, kind, era = 'dunmore-hardware', 'Dunmore Hardware', 'hardware shop and timber yard', '1976'
    where = 'Hardware shop in the city; timber lorry on building sites.'
    c1, c2, acc = '#e06a1b', '#3e2a1e', '#f1e7d0'
    wear = 2
    notes = 'Mid-70s: a hex nut with a D punched through and a spanner behind; chunky lowercase Arial Black.'
    logo_box = (230, 100)
    hang_box = (56, 64)
    hang_real = (0.5, 0.5)

    def hex_d(self, r, cx=0, cy=0):
        return poly([(cx + r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i))) for i in range(6)])

    def mark(self, doc):
        g = G()
        # spanner behind, diagonal
        sp = G(transform='rotate(-40)')
        sp.add(P(rrect_d(-6, -6, 12, 100, 6), fill=self.c2, transform='translate(0 -47)'))
        sp.add(P(poly(arc_pts(0, -46, 15, 15, -66, 246, 30) + [(-6, -50), (-6, -40), (6, -40), (6, -50)]), fill=self.c2))
        sp.add(P(circ_d(0, 46, 12) + circ_d(0, 46, 6), fill=self.c2, fill_rule='evenodd'))
        g.add(sp)
        g.add(P('M-10 -16L2 -16C14 -16 20 -8 20 0C20 8 14 16 2 16L-10 16Z', fill=self.acc))
        d_hole = 'M-10 -16L2 -16C14 -16 20 -8 20 0C20 8 14 16 2 16L-10 16Z'
        g.add(P(self.hex_d(34) + d_hole, fill=self.c1, fill_rule='evenodd', stroke=self.c2, stroke_width=2.4))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 92))
        doc.add(T('dunmore', 'black', 26, 104, 56, fill=self.c1, anchor='start', maxw=120))
        doc.add(R(104, 64, 120, 13, fill=self.c2))
        doc.add(T('HARDWARE', 'arial-b', 8, 164, 74, fill=self.acc, track=4.4))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, 96, H, fill=self.c1))
        doc.add(R(96, 0, 6, H, fill=self.acc), R(106, 0, 3, H, fill=self.c1))
        g = self.mark(doc)
        doc.add(G(g, transform='translate(48 45) scale(0.72)'))
        doc.add(T('dunmore', 'black', 40, 126, 60, fill=self.acc, anchor='start', track=-1))
        doc.add(T('HARDWARE', 'black', 17, 126 + width_of('dunmore', 'black', 40, -1) + 14, 60, fill=self.c1, anchor='start', track=2))
        doc.add(T('PAINT  -  TIMBER  -  KEYS CUT  -  TOOL HIRE  -  GARDEN', 'arial-b', 7, 126, 78, fill='#c9b8a0', anchor='start', track=1.6))
        doc.add(wear(W, H, self.wear, 251, chip='#8a6a4a', rust='#2a1a10'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 12))
        doc.add(P(self.hex_d(24, 28.8, 39.2), fill='#000', opacity=0.25))
        doc.add(P(self.hex_d(24, 28, 38), fill=self.c1, stroke=self.c2, stroke_width=1.6))
        doc.add(C(28, 38, 11, fill=self.c2))
        doc.add(T('KEYS', 'black', 5.4, 28, 37, fill=self.acc, track=0.6))
        doc.add(T('CUT', 'black', 4.4, 28, 43.6, fill=self.c1, track=0.6))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 168, W, 26, fill=self.c2), R(0, 160, W, 4, fill=self.c2), R(0, 198, W, 4, fill=self.c2))
        doc.add(seams(W, H, 100, '#000', 0.18))
        doc.add(mark(doc, self, 90, 82, 120))
        doc.add(T('dunmore', 'black', 62, 170, 104, fill=self.acc, anchor='start', track=-1))
        doc.add(T('HARDWARE', 'black', 22, 174, 136, fill=self.c2, anchor='start', track=5))
        doc.add(T('TIMBER & BUILDING SUPPLIES DELIVERED  -  YARD ON CANAL STREET', 'arial-b', 8.6, 350, 185, fill=self.acc, track=1.2))
        doc.add(T('LOAD SECURED BY A MAN NAMED DOUG', 'arial-b', 5.4, 680, 226, fill=self.c2, anchor='end'))
        doc.add(wear(W, H, self.wear, 252, chip='#f1d8b0', rust='#6a3a1a', scale=1.4))


# ---------------------------------------------------------------- 26 SUNBELT SHUTTLE
class Sunbelt(Brand):
    id, name, kind, era = 'sunbelt-shuttle', 'Sunbelt Shuttle', 'airport shuttle and minicab firm', '1991'
    where = 'Shuttle stop at Sundown Regional Airport and hotels; rival to Copper Cab.'
    c1, c2, acc = '#0f8b8d', '#5b2a86', '#f5b700'
    wear = 1
    notes = 'Pure 1991: confetti of circle, triangle and squiggle; lowercase italic Arial Black. Dated on purpose.'
    logo_box = (230, 100)
    hang_box = (60, 56)
    hang_real = (0.55, 0.45)

    def confetti(self, s=1.0):
        g = G(transform='scale(%s)' % s if s != 1 else None)
        g.add(C(-8, -6, 26, fill=self.acc))
        g.add(P(poly([(-40, 34), (4, -30), (22, 34)]), fill=self.c2, opacity=0.92))
        g.add(P('M-30 -26L-20 -36L-10 -26L0 -36L10 -26L20 -36L30 -26', fill='none', stroke=self.c1, stroke_width=6, stroke_linejoin='round', stroke_linecap='round'))
        g.add(R(18, 6, 16, 16, fill=self.c1, transform='rotate(20 26 14)'))
        return g

    def mark(self, doc):
        g = G()
        g.add(self.confetti())
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 46, 54, 84))
        doc.add(T('sunbelt', 'black', 26, 96, 54, fill=self.c2, anchor='start', skew=0.2, maxw=124))
        doc.add(T('SHUTTLE', 'arial-b', 11, 98, 74, fill=self.c1, anchor='start', track=6, skew=0.2, maxw=120))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#ffffff'))
        for (x, y, k, rot) in ((480, 30, 0.3, 10), (560, 52, 0.34, -20)):
            doc.add(G(self.confetti(), transform='translate(%s %s) rotate(%s) scale(%s)' % (x, y, rot, k)))
        doc.add(R(0, H - 10, W, 5, fill=self.c1), R(0, H - 5, W, 5, fill=self.c2))
        doc.add(mark(doc, self, 46, 42, 62))
        doc.add(T('sunbelt', 'black', 38, 90, 58, fill=self.c2, anchor='start', skew=0.2))
        doc.add(T('SHUTTLE', 'arial-b', 14, 96 + width_of('sunbelt', 'black', 38), 58, fill=self.c1, anchor='start', track=4, skew=0.2))
        doc.add(T('AIRPORT  -  HOTELS  -  PORT  -  EVERY 30 MIN', 'arial-b', 6.4, 92, 73, fill='#555', anchor='start', track=1.6, skew=0.2))
        doc.add(wear(W, H, self.wear, 261, chip='#ddd'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 52, 38, '#ffffff', edge=self.c2, edge_w=1.6, chain_col='#555', top=14)
        doc.add(out)
        doc.add(mark(doc, self, x + 12, y + 18, 18))
        doc.add(T('SHUTTLE', 'black', 6, x + 23, y + 17, fill=self.c2, anchor='start', skew=0.2, maxw=26))
        doc.add(T('STOP', 'black', 6, x + 23, y + 25, fill=self.c1, anchor='start', skew=0.2))
        doc.add(T('next bus: when it comes', 'arial', 2.2, x + w / 2, y + 33.5, fill='#666'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#ffffff'))
        doc.add(P(poly([(0, 160), (W, 110), (W, 150), (0, 200)]), fill=self.c1))
        doc.add(P(poly([(0, 200), (W, 150), (W, 172), (0, 222)]), fill=self.c2))
        doc.add(P(poly([(0, 222), (W, 172), (W, 180), (0, 230)]), fill=self.acc))
        for (x, y, k, rot) in ((470, 50, 0.5, 10), (600, 80, 0.7, -16), (380, 30, 0.25, 40), (660, 22, 0.3, 0), (300, 70, 0.2, 60)):
            doc.add(G(self.confetti(), transform='translate(%s %s) rotate(%s) scale(%s)' % (x, y, rot, k)))
        doc.add(T('sunbelt', 'black', 60, 40, 100, fill=self.c2, anchor='start', skew=0.2))
        doc.add(T('SHUTTLE', 'arial-b', 20, 44, 128, fill=self.c1, anchor='start', track=10, skew=0.2))
        doc.add(T('AIRPORT EVERY 30 MINUTES  -  ASHFORD 6-SUN-BELT', 'arial-b', 8, 680, 232, fill='#ffffff', anchor='end', skew=0.15))
        doc.add(T('VEHICLE 14', 'arial-b', 5, 40, 150, fill='#888', anchor='start'))
        doc.add(wear(W, H, self.wear, 262, chip='#ddd'))


# ---------------------------------------------------------------- 27 HALFMOON BREWERY
class Halfmoon(Brand):
    id, name, kind, era = 'halfmoon-brewery', 'Halfmoon Brewery', 'old brewery and taproom', '1962'
    where = 'Brewery taproom and the dray lorry that supplies the bars.'
    c1, c2, acc = '#1f2a44', '#c9a24a', '#9c2a2a'
    wear = 1
    notes = 'Traditional ale house: a half-moon holding a hop cone, Georgia capitals, a painted pub board of hills at night.'
    hang_box = (60, 76)
    hang_real = (0.6, 0.7)

    def hop(self, s, col, dark):
        g = G(transform='scale(%s)' % s if s != 1 else None)
        rows = ((-14, 1), (-7, 2), (0, 3), (7, 2), (14, 1))
        for y, n in rows:
            for i in range(n):
                x = (i - (n - 1) / 2) * 8
                g.add(P('M%s %sQ%s %s %s %sQ%s %s %s %sZ' % tuple(f1(v) for v in (x - 5.4, y, x - 4, y + 7, x, y + 12, x + 4, y + 7, x + 5.4, y)), fill=col, stroke=dark, stroke_width=0.8))
        g.add(P('M0 -14L0 -22Q4 -26 8 -24', fill='none', stroke=dark, stroke_width=1.4))
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(C(0, 0, 46, fill='none', stroke=self.c2, stroke_width=1.6))
        g.add(P(arc_c(0, -2, 26, 26, 90, 270) + 'Z', fill=self.c2))
        g.add(G(self.hop(0.95, '#b4c860', '#4a5a20'), transform='translate(10 -4)'))
        g.add(P('M14 -26C22 -34 30 -30 30 -24C24 -22 18 -22 14 -26Z', fill='#6f8f3a'))
        g.add(T('HALFMOON', 'georgia-b', 7.4, 0, 0, fill=self.c2, arc=(0, 0, 34), track=2))
        g.add(T('1962', 'georgia-b', 6, 0, 0, fill=self.c2, arc=(0, 0, -40), track=2))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#151d30'))
        doc.add(R(4, 4, W - 8, H - 8, fill=self.c1))
        doc.add(R(10, 10, W - 20, H - 20, fill='none', stroke=self.c2, stroke_width=1.2))
        doc.add(mark(doc, self, 52, 45, 62), mark(doc, self, W - 52, 45, 62))
        doc.add(fx(doc, 'HALFMOON BREWERY', 'georgia-b', 32, W / 2, 55, fill=self.c2, track=4, shadow=(2, 2, self.acc), maxw=400))
        doc.add(T('ALES  -  PORTER  -  TAPROOM', 'georgia-b', 7, W / 2, 73, fill='#d8c8a0', track=3))
        doc.add(wear(W, H, self.wear, 271, chip='#3a4a6a'))

    def hang(self, doc):
        # painted pub board: hills at night under a half moon, name on a banner
        out, (x, y, w, h) = hanging(doc, 'rect', 52, 58, '#0f1830', edge=self.c2, edge_w=2.0, top=14)
        doc.add(out)
        doc.add(R(x + 2, y + 2, w - 4, h - 4, fill=grad(doc, [(0, '#0b1226'), (1, '#2a3a62')])))
        for sx_, sy_ in ((10, 8), (40, 6), (30, 14), (46, 20), (16, 18)):
            doc.add(C(x + sx_, y + sy_, 0.6, fill='#ffffff'))
        doc.add(P(arc_c(x + 30, y + 18, 9, 9, 90, 270) + 'Z', fill='#f2deA0'))
        doc.add(P(poly([(x + 2, y + 40), (x + 14, y + 30), (x + 26, y + 36), (x + 40, y + 28), (x + 50, y + 34), (x + 50, y + 56), (x + 2, y + 56)]), fill='#1c2a1c'))
        doc.add(P(poly([(x + 2, y + 46), (x + 20, y + 38), (x + 34, y + 44), (x + 50, y + 40), (x + 50, y + 56), (x + 2, y + 56)]), fill='#2a3a22'))
        doc.add(P(poly([(x - 2, y + 44), (x + w + 2, y + 44), (x + w - 2, y + 49), (x + w + 2, y + 54), (x - 2, y + 54), (x + 2, y + 49)]), fill=self.acc))
        doc.add(T('HALFMOON', 'georgia-b', 5, x + w / 2, y + 51.6, fill='#f2e2b8', track=1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 176, W, 22, fill=self.acc))
        doc.add(R(0, 172, W, 1.6, fill=self.c2), R(0, 201, W, 1.6, fill=self.c2))
        doc.add(P(rrect_d(16, 14, W - 32, 148, 8), fill='none', stroke=self.c2, stroke_width=1.2))
        doc.add(mark(doc, self, 96, 88, 128))
        doc.add(fx(doc, 'HALFMOON BREWERY', 'georgia-b', 42, 410, 92, fill=self.c2, track=4, shadow=(2.4, 2.4, self.acc), maxw=440))
        doc.add(T('Ales & Porter, brewed in Ashford since 1962', 'georgia-i', 14, 410, 124, fill='#d8c8a0'))
        doc.add(T('DRAY No. 2  -  DELIVERIES TO THE TRADE ONLY', 'georgia-b', 8, 350, 191, fill='#f2e2b8', track=2))
        doc.add(wear(W, H, self.wear, 272, chip='#3a4a6a'))


# ---------------------------------------------------------------- 28 SALTPAN LAGER
class Saltpan(Brand):
    id, name, kind, era = 'saltpan-lager', 'Saltpan Lager', 'lager brewery', '1979'
    where = 'Beer brand on bar fronts and the big beer lorry on the highway.'
    c1, c2, acc = '#2b5aa8', '#ffffff', '#d33f2f'
    wear = 2
    notes = 'Late-70s mass lager: a salt crystal hexagon, condensed Arial Black stacked, a hard red stripe.'
    logo_box = (100, 110)
    hang_box = (56, 64)
    hang_real = (0.45, 0.45)

    def crystal(self, r, top, left, right):
        g = G()
        c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
        pts = [(0, -r), (r * c, -r * s), (r * c, r * s), (0, r), (-r * c, r * s), (-r * c, -r * s)]
        g.add(P(poly([pts[0], pts[1], (0, 0), pts[5]]), fill=top))
        g.add(P(poly([pts[5], (0, 0), pts[3], pts[4]]), fill=left))
        g.add(P(poly([(0, 0), pts[1], pts[2], pts[3]]), fill=right))
        return g

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-46, -48, 92, 96, 6), fill=self.c1))
        g.add(G(self.crystal(22, '#ffffff', '#cfe0f5', '#9dbbe4'), transform='translate(0 -16)'))
        g.add(R(-46, 14, 92, 6, fill=self.acc))
        g.add(T('SALTPAN', 'black', 13, 0, 38, fill=self.c2, sx=0.78, track=0.6, maxw=80))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 52, 100))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 0, W, 22, fill=self.c1), R(0, 22, W, 5, fill=self.acc))
        doc.add(T('BREWED ON THE FLATS SINCE 1979', 'black', 8, W / 2, 15, fill=self.c2, sx=0.85, track=3))
        doc.add(mark(doc, self, 50, 55, 58), mark(doc, self, W - 50, 55, 58))
        doc.add(T('SALTPAN LAGER', 'black', 40, W / 2, 78, fill=self.c1, sx=0.78, track=2, maxw=400))
        doc.add(wear(W, H, self.wear, 281, chip='#9dbbe4', rust='#7a4a26'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 12))
        pts = star_pts(28, 38, 21, 24, 21.6, -90)
        doc.add(P(poly(pts), fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(P(poly(pts), fill=self.acc))
        doc.add(C(28, 38, 18, fill=self.c2))
        doc.add(C(28, 38, 16, fill=self.c1))
        doc.add(T('ICE', 'black', 7, 28, 37, fill=self.c2, sx=0.8, track=1))
        doc.add(T('COLD', 'black', 6, 28, 45.4, fill=self.c2, sx=0.8, track=1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(G(self.crystal(104, '#ffffff', '#cfe0f5', '#9dbbe4'), transform='translate(600 112)', opacity=0.95))
        doc.add(R(0, 176, W, 14, fill=self.acc), R(0, 194, W, 4, fill=self.acc))
        doc.add(T('SALTPAN', 'black', 92, 36, 128, fill=self.c2, anchor='start', sx=0.78, track=2, maxw=430))
        doc.add(T('LAGER', 'black', 30, 40, 164, fill='#cfe0f5', anchor='start', sx=0.8, track=14))
        doc.add(T('BREWED WITH WATER FROM THE FLATS. MOSTLY.', 'black', 9, 40, 222, fill=self.c2, anchor='start', sx=0.85, track=2))
        doc.add(T('KEEP 2 M BACK - AIR BRAKES', 'arial-b', 5, 680, 222, fill='#cfe0f5', anchor='end'))
        doc.add(chevron_tape(0, 232, W, 5, '#f2c400', '#ffffff', 24))
        doc.add(wear(W, H, self.wear, 282, chip='#cfe0f5', rust='#7a4a26', scale=1.6))


# ---------------------------------------------------------------- 29 COYOTE WELLS BREWING CO.
class CoyoteWells(Brand):
    id, name, kind, era = 'coyote-wells', 'Coyote Wells Brewing Co.', 'craft brewery and taproom', '2019'
    where = 'Craft taproom in a converted shed; named after the Coyote Wells airstrip.'
    c1, c2, acc = '#1a1a1a', '#9aae8c', '#f08a3c'
    wear = 0
    notes = 'Craft-beer line art: a howling coyote in a ring with a well-wheel; tracked Arial capitals, matte black.'
    logo_box = (100, 100)
    hang_box = (52, 62)
    hang_real = (0.45, 0.45)

    def coyote(self, col):
        """sitting coyote, head thrown back, howling: a union of simple shapes in one colour"""
        g = G()
        g.add(C(10, 17, 12.5, fill=col))
        g.add(E(-1, 6, 9.5, 19, fill=col, transform='rotate(-18 -1 6)'))
        g.add(R(-10, 12, 6, 18, fill=col))
        g.add(E(-8.5, 29.5, 5, 1.8, fill=col), E(8, 28.5, 10, 2.4, fill=col))
        g.add(P(poly([(-12, -4), (4, -6), (-8, -31), (-20, -27)]), fill=col))
        g.add(E(-15, -30, 8, 6.6, fill=col, transform='rotate(-40 -15 -30)'))
        g.add(P(poly([(-21, -30), (-15, -35.5), (-26, -46)]), fill=col))
        g.add(P(poly([(-12, -34), (-6, -31), (-4, -44)]), fill=col))
        g.add(P('M18 22C24 14 30 16 38 28C32 31 24 30 18 28Z', fill=col))
        return g

    def mark(self, doc, col=None, acc=None):
        col = col or self.c2
        acc = acc or self.acc
        g = G()
        st = dict(fill='none', stroke=col, stroke_linejoin='round', stroke_linecap='round')
        g.add(C(0, 0, 47, stroke_width=2.4, **st))
        g.add(C(0, 0, 42, stroke_width=0.8, **st))
        g.add(P(arc_c(10, 30, 24, 24, 180, 360) + 'Z', fill=acc))
        g.add(G(self.coyote(col), transform='translate(-4 0) scale(0.95)'))
        g.add(line(-38, 30, 38, 30, stroke=col, w=1.8))
        for i in range(3):
            g.add(P(arc_c(-30, -36, 5 + i * 4.5, 5 + i * 4.5, 200, 250), stroke_width=1.2, **st))
        g.add(T('CW', 'arial-b', 6, 0, 41, fill=col, track=2))
        return g

    def logo(self, doc):
        doc.add(C(50, 50, 49, fill=self.c1))
        doc.add(mark(doc, self, 50, 50, 96))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(line(110, 20, 560, 20, stroke=self.c2, w=0.8), line(110, 72, 560, 72, stroke=self.c2, w=0.8))
        doc.add(mark(doc, self, 56, 45, 72))
        doc.add(T('COYOTE WELLS', 'arial-b', 30, 112, 56, fill='#f2efe6', anchor='start', track=7, maxw=310))
        doc.add(T('BREWING CO.', 'arial-b', 10, 560, 44, fill=self.acc, anchor='end', track=3))
        doc.add(T('taproom thu - sun', 'georgia-i', 8, 560, 60, fill=self.c2, anchor='end'))

    def hang(self, doc):
        doc.add(line(26, 1, 26, 8, stroke='#222', w=0.9))
        doc.add(C(26.8, 35.2, 24, fill='#000', opacity=0.25))
        doc.add(C(26, 34, 24, fill=self.c1))
        doc.add(mark(doc, self, 26, 34, 44))
        doc.add(R(23, 6, 6, 3, fill='#222'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        g = self.mark(doc, '#3a4436', '#5a3420')
        g.a['transform'] = 'translate(590 120) scale(2.0)'
        doc.add(g)
        doc.add(T('COYOTE WELLS', 'arial-b', 40, 40, 96, fill='#f2efe6', anchor='start', track=10, maxw=420))
        doc.add(T('BREWING CO.', 'arial-b', 14, 42, 124, fill=self.acc, anchor='start', track=6))
        doc.add(T('small batches, big desert', 'georgia-i', 12, 42, 150, fill=self.c2, anchor='start'))
        doc.add(line(40, 196, 400, 196, stroke=self.c2, w=0.8))
        doc.add(T('KEG RUN  -  PLEASE DO NOT SHAKE THE VAN', 'arial-b', 6.4, 40, 212, fill=self.c2, anchor='start', track=1.6))


# ---------------------------------------------------------------- 30 SUNDIAL PETROLEUM
class Sundial(Brand):
    id, name, kind, era = 'sundial-petroleum', 'Sundial Petroleum', 'fuel station', '1964, still pumping'
    where = 'Old fuel stations on the desert highway (canopy fascia); fuel tanker.'
    c1, c2, acc = '#f4c02a', '#1f6a3a', '#ffffff'
    wear = 2
    notes = 'Mid-60s oil company disc: a sundial face with a gnomon, bold capitals across a band. Faded by forty summers.'
    hang_box = (56, 66)
    hang_real = (0.6, 0.6)

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c2))
        g.add(C(0, 0, 45, fill=self.c1))
        for i in range(13):
            a = math.radians(180 + 15 * i)
            g.add(line(8 * math.cos(a), -6 + 8 * math.sin(a), 40 * math.cos(a), -6 + 40 * math.sin(a), stroke=self.c2, w=1.6 if i % 3 else 3))
        g.add(P(poly([(-3, -6), (3, -6), (18, -38)]), fill=self.c2))
        g.add(R(-45, -6, 90, 22, fill=self.c2))
        g.add(T('SUNDIAL', 'black', 13, 0, 11, fill=self.c1, track=1, maxw=82))
        g.add(P(arc_c(0, 16, 30, 26, 0, 180) + 'Z', fill=self.c1))
        g.add(T('PETROLEUM', 'arial-b', 5, 0, 30, fill=self.c2, track=1.2))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 14, W, 8, fill=self.c1), R(0, H - 22, W, 8, fill=self.c1))
        doc.add(R(30, 0, 90, H, fill=self.c2))
        doc.add(mark(doc, self, 75, 45, 84))
        doc.add(T('SUNDIAL', 'black', 34, 150, 58, fill=self.c1, anchor='start', track=3, maxw=236))
        doc.add(T('SERVICE  -  OIL  -  AIR  -  WATER', 'arial-b', 8, 584, 55, fill=self.acc, anchor='end', track=1.4, maxw=180))
        doc.add(wear(W, H, self.wear, 301, chip='#c8c0a0', rust='#6a4a1a'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 12))
        doc.add(C(28.8, 39.2, 25, fill='#000', opacity=0.25))
        doc.add(mark(doc, self, 28, 38, 50))
        doc.add(G(wear(40, 40, 2, 303, chip='#c8c0a0', fade=None), transform='translate(8 18)'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#f8d45a'), (0.5, self.c1), (1, '#c8961a')])))
        doc.add(R(0, 150, W, 36, fill=self.c2))
        doc.add(R(0, 0, W, 10, fill=self.c2))
        for x in (175, 350, 525):
            doc.add(line(x, 10, x, 240, stroke='#000', w=1.2, opacity=0.2))
        doc.add(mark(doc, self, 90, 80, 120))
        doc.add(T('SUNDIAL PETROLEUM', 'black', 44, 170, 104, fill=self.c2, anchor='start', track=2, maxw=490))
        doc.add(T('DESERT HIGHWAY DEPOT  -  BULK FUEL', 'arial-b', 12, 350, 174, fill=self.c1, track=2))
        doc.add(P(poly([(620, 194), (640, 214), (620, 234), (600, 214)]), fill='#d8331f', stroke='#ffffff', stroke_width=1))
        doc.add(T('3', 'black', 10, 620, 219, fill='#ffffff'))
        doc.add(T('FLAMMABLE  -  NO SMOKING WITHIN 15 M', 'arial-b', 7, 586, 220, fill='#3a2a0a', anchor='end'))
        doc.add(wear(W, H, self.wear, 302, chip='#e8e0c0', rust='#6a4a1a', scale=1.6))


# ---------------------------------------------------------------- 31 PRONGHORN FUEL
class Pronghorn(Brand):
    id, name, kind, era = 'pronghorn-fuel', 'Pronghorn Fuel', 'fuel station and truck stop', '1987'
    where = 'Truck stop on the highway between the fort and the city; fuel trucks.'
    c1, c2, acc = '#8a1c2b', '#ecd9b0', '#f28c28'
    wear = 1
    notes = 'Late-80s: geometric pronghorn head in a hexagon, italic Arial bold, triple stripes in the desert palette.'
    logo_box = (240, 100)
    hang_box = (54, 66)
    hang_real = (0.5, 0.55)

    def head(self, col, horn):
        g = G()
        # face: a long tapering muzzle, front view
        g.add(P(poly([(-12, -10), (12, -10), (16, 0), (6, 30), (0, 34), (-6, 30), (-16, 0)]), fill=col))
        g.add(P(poly([(-12, -10), (-26, -14), (-16, 0)]), fill=col))
        g.add(P(poly([(12, -10), (26, -14), (16, 0)]), fill=col))
        # forked horns
        for sg in (-1, 1):
            g.add(P(poly([(sg * 5, -10), (sg * 9, -10), (sg * 11, -24), (sg * 8, -40), (sg * 4, -40), (sg * 6, -26)]), fill=horn))
            g.add(P(poly([(sg * 10, -22), (sg * 17, -27), (sg * 15, -21)]), fill=horn))
        g.add(P(poly([(-7, 8), (7, 8), (4, 20), (-4, 20)]), fill=self.c2))
        g.add(C(-8, 0, 1.8, fill='#ffffff'), C(8, 0, 1.8, fill='#ffffff'))
        return g

    def hexd(self, r):
        return poly([(r * math.cos(math.radians(60 * i + 30)), r * math.sin(math.radians(60 * i + 30))) for i in range(6)])

    def mark(self, doc):
        g = G()
        g.add(P(self.hexd(50), fill=self.c1))
        g.add(P(self.hexd(44), fill='none', stroke=self.acc, stroke_width=2))
        g.add(G(self.head('#d9a35b', self.c2), transform='translate(0 4) scale(0.95)'))
        return g

    def stripes(self, x0, y, w, k=1.0):
        return [R(x0, y, w, 5 * k, fill=self.c1), R(x0, y + 6.5 * k, w, 5 * k, fill=self.acc), R(x0, y + 13 * k, w, 5 * k, fill='#d9a35b')]

    def logo(self, doc):
        doc.add(mark(doc, self, 48, 50, 92))
        doc.add(T('PRONGHORN', 'arial-bi', 22, 100, 50, fill=self.c1, anchor='start', maxw=134))
        doc.add(self.stripes(100, 58, 134, 0.8))
        doc.add(T('FUEL', 'arial-bi', 10, 100, 86, fill=self.acc, anchor='start', track=5))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(self.stripes(0, 62, W, 1.0))
        doc.add(mark(doc, self, 52, 45, 78))
        doc.add(T('PRONGHORN', 'arial-bi', 36, 104, 54, fill=self.c1, anchor='start', track=1, maxw=280))
        doc.add(T('FUEL  -  DIESEL  -  TRUCK STOP', 'arial-bi', 10, 586, 52, fill=self.c1, anchor='end', track=1, maxw=190))
        doc.add(wear(W, H, self.wear, 311, chip='#fff'))

    def hang(self, doc):
        doc.add(chains(16, 38, 1, 12))
        doc.add(P(self.hexd(24), fill='#000', opacity=0.25, transform='translate(27.8 39.2)'))
        doc.add(P(self.hexd(24), fill=self.c1, transform='translate(27 38)'))
        doc.add(P(self.hexd(20.5), fill='none', stroke=self.acc, stroke_width=1, transform='translate(27 38)'))
        doc.add(T('DIESEL', 'arial-bi', 7, 27, 37, fill=self.c2, track=0.4))
        doc.add(T('TRUCKS', 'arial-bi', 4, 27, 44, fill=self.acc, track=0.6))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f6efe0'))
        doc.add(self.stripes(0, 150, W, 2.0))
        doc.add(R(0, 196, W, 44, fill=self.c1))
        doc.add(mark(doc, self, 600, 76, 120))
        doc.add(T('PRONGHORN', 'arial-bi', 58, 40, 100, fill=self.c1, anchor='start', track=2, maxw=500))
        doc.add(T('FUEL  -  LUBRICANTS  -  ROAD SERVICE', 'arial-bi', 14, 42, 130, fill=self.acc, anchor='start', track=1))
        doc.add(T('FILL UP. KEEP RUNNING.', 'arial-bi', 12, 680, 224, fill=self.c2, anchor='end', track=1.5))
        doc.add(T('UN1202', 'arial-b', 7, 40, 222, fill=self.c2, anchor='start'))
        doc.add(wear(W, H, self.wear, 312, chip='#fff'))


# ---------------------------------------------------------------- 32 KOVA ENERGY
class Kova(Brand):
    id, name, kind, era = 'kova-energy', 'Kova Energy', 'fuel and EV charging station', '2022'
    where = 'New fuel and charging stations at the city edge and the airport.'
    c1, c2, acc = '#0f3d2e', '#b6e35a', '#ffffff'
    wear = 0
    notes = 'Early-2020s: a leaf with a lightning bolt cut through, rounded lowercase, deep green and lime.'
    logo_box = (210, 100)
    hang_box = (56, 50)
    hang_real = (0.5, 0.4)

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-48, -48, 96, 96, 26), fill=self.c1))
        leaf = 'M-24 26C-30 -6 -8 -30 30 -30C30 6 8 30 -24 26Z'
        bolt = poly([(4, -22), (-12, 4), (0, 4), (-6, 22), (12, -6), (0, -6)])
        g.add(P(leaf + bolt, fill=self.c2, fill_rule='evenodd'))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 48, 50, 86))
        doc.add(T('kova', 'arial-b', 40, 100, 62, fill=self.c2, anchor='start', track=-1, maxw=100))
        doc.add(T('energy', 'arial', 9, 102, 80, fill=self.c2, anchor='start', track=2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, H - 4, W, 4, fill=self.c2))
        doc.add(mark(doc, self, 52, 43, 62))
        doc.add(T('kova', 'arial-b', 48, 100, 66, fill=self.acc, anchor='start', track=-1.5))
        doc.add(T('fuel  -  charge  -  coffee', 'arial', 12, 580, 52, fill=self.c2, anchor='end'))
        doc.add(T('open 24/7', 'arial', 7, 580, 66, fill='#7fa892', anchor='end'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 48, 32, self.c2, chain_col='#555', top=14)
        doc.add(out)
        doc.add(T('EV', 'arial-b', 11, x + 14, y + 21, fill=self.c1))
        doc.add(T('CHARGING', 'arial-b', 4, x + 26, y + 14, fill=self.c1, anchor='start', maxw=19))
        doc.add(T('BAYS 1-8', 'arial', 4, x + 26, y + 21, fill=self.c1, anchor='start', maxw=19))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f7f8f6'))
        doc.add(P('M300 240C420 200 520 120 700 100L700 240Z', fill=grad(doc, [(0, self.c1), (1, '#1f6b4e')], 0, 0, 1, 0)))
        doc.add(P('M380 240C480 210 560 150 700 136', fill='none', stroke=self.c2, stroke_width=6))
        doc.add(mark(doc, self, 76, 78, 92))
        doc.add(T('kova', 'arial-b', 66, 140, 104, fill=self.c1, anchor='start', track=-2))
        doc.add(T('energy', 'arial', 14, 144, 128, fill='#2a6a50', anchor='start', track=3))
        doc.add(T('A charger every 40 km of desert. You are welcome.', 'arial', 9, 40, 226, fill=self.c1, anchor='start'))
        doc.add(T('100% ELECTRIC SERVICE VEHICLE', 'arial-b', 6, 680, 226, fill=self.acc, anchor='end', track=1))


BRANDS = [Dunmore(), Sunbelt(), Halfmoon(), Saltpan(), CoyoteWells(), Sundial(), Pronghorn(), Kova()]
