"""Round 3: Halcyon Hotel, Ashford Port, Lucky Spoon Diner, Mesa Moon Diner, Two Forks Diner,
Spin City Coin Laundry, Tidewell Pharmacy, Silver Dollar Pawn."""
import math
from lib import *


# ---------------------------------------------------------------- 9 HALCYON HOTEL
class HalcyonHotel(Brand):
    id, name, kind, era = 'halcyon-hotel', 'Halcyon Hotel', 'old city hotel', '1960s enamel, from a 1931 house'
    where = 'The old Halcyon Hotel (its ghost sign is already painted on city brick); hotel shuttle.'
    c1, c2, acc = '#1c2a44', '#e8dfc8', '#7a2b20'
    wear = 1
    notes = 'Halcyon means kingfisher: a diving kingfisher in a lozenge. Navy, cream and maroon match the ghost sign.'
    logo_box = (240, 100)
    hang_box = (52, 64)
    hang_real = (0.48, 0.52)

    def bird(self, col, breast, k=1.0):
        """kingfisher diving down-left: body, long beak, wing, short tail"""
        g = G(transform='rotate(28) scale(%s)' % k)
        g.add(P('M-30 0L-12 -3C-6 -8 6 -9 14 -5L28 -9L24 -2L30 2L18 3C10 9 -4 9 -12 4Z', fill=col))
        g.add(P('M-10 3C-4 8 6 8 12 3C6 5 -2 6 -10 3Z', fill=breast))
        g.add(P('M-4 -5C2 -20 14 -24 24 -22C16 -16 10 -10 8 -5Z', fill=col))
        g.add(P('M0 -6C6 -16 14 -20 20 -21', fill='none', stroke=breast, stroke_width=1.0))
        g.add(C(-7, -3, 1.4, fill=breast))
        return g

    def mark(self, doc):
        g = G()
        g.add(P(poly([(0, -49), (49, 0), (0, 49), (-49, 0)]), fill=self.c1))
        g.add(P(poly([(0, -43), (43, 0), (0, 43), (-43, 0)]), fill='none', stroke=self.c2, stroke_width=1.4))
        g.add(T('H', 'georgia-b', 40, 0, 20, fill=self.acc))
        g.add(G(self.bird(self.c2, '#d98a5a', 0.95), transform='translate(2 -2)'))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 96))
        doc.add(T('HALCYON', 'georgia-b', 26, 108, 54, fill=self.acc, anchor='start', track=4, maxw=126))
        doc.add(R(108, 64, 30, 1, fill=self.acc), R(204, 64, 30, 1, fill=self.acc))
        doc.add(T('HOTEL', 'georgia', 9, 171, 69, fill=self.acc, track=4))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#0f1828'))
        doc.add(P(board_d('notch', 3, 3, W - 6, H - 6), fill=self.c1))
        doc.add(P(board_d('notch', 8, 8, W - 16, H - 16), fill='none', stroke=self.c2, stroke_width=1.2))
        doc.add(mark(doc, self, 50, 45, 60), mark(doc, self, W - 50, 45, 60))
        doc.add(T('HALCYON HOTEL', 'georgia-b', 36, W / 2, 56, fill=self.c2, track=6, maxw=400))
        doc.add(T('ROOMS  -  COCKTAIL BAR  -  BALLROOM', 'georgia', 7, W / 2, 73, fill='#c9a68a', track=2.2))
        doc.add(screws([(14, 14), (W - 14, 14), (14, H - 14), (W - 14, H - 14)], 1.3, '#9a9a9a'))
        doc.add(wear(W, H, self.wear, 91, chip='#2a2a2a'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'oval', 44, 48, self.acc, edge=self.c2, edge_w=1.4, top=14)
        doc.add(out)
        doc.add(G(self.bird(self.c2, '#e3b08a', 0.42), transform='translate(%s %s)' % (f1(x + w / 2 + 1), f1(y + 18))))
        doc.add(T('HOTEL', 'georgia-b', 5.6, x + w / 2, y + 36, fill=self.c2, track=1.4))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 150, W, 48, fill=self.acc))
        doc.add(R(0, 146, W, 1.6, fill=self.c2), R(0, 201, W, 1.6, fill=self.c2))
        doc.add(seams(W, H, 140, '#000', 0.25))
        doc.add(mark(doc, self, 98, 88, 116))
        doc.add(T('HALCYON HOTEL', 'georgia-b', 44, 400, 100, fill=self.c2, track=7, maxw=440))
        doc.add(T('Station & Airport Service', 'georgia-i', 16, 400, 132, fill='#c9b8a0'))
        doc.add(T('GUESTS ONLY  -  ASK AT THE DESK', 'georgia', 9, 400, 180, fill=self.c2, track=2.4))
        doc.add(T('COACH 3', 'georgia-b', 6, 680, 230, fill=self.c2, anchor='end', track=1))
        doc.add(wear(W, H, self.wear, 92, chip='#3a4a66'))


# ---------------------------------------------------------------- 10 ASHFORD PORT (fixed logo)
class AshfordPort(Brand):
    id, name, kind, era = 'ashford-port', 'Ashford Port', 'port authority', 'fixed logo; signage 2000s'
    where = 'Container port gates, harbour office, port service trucks; harbour-runner job.'
    c1, c2, acc = '#2c6480', '#ffffff', '#e8762b'
    wear = 1
    notes = 'The fixed in-game logo: white A over waves on blue #2c6480. Drawn here, not changed.'
    logo_box = (250, 100)
    hang_box = (70, 40)
    hang_real = (0.7, 0.3)

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-48, -48, 96, 96, 8), fill=self.c1))
        g.add(P(poly([(-8, -36), (8, -36), (28, 8), (16, 8), (11, -4), (-11, -4), (-16, 8), (-28, 8)]) +
                poly([(-7, -13), (7, -13), (0, -29)]), fill=self.c2, fill_rule='evenodd'))
        for i, y in enumerate((18, 28, 38)):
            g.add(P(wave_d(-36, 36, y, 3, 24), fill='none', stroke=self.c2, stroke_width=4.2 - i * 0.6, stroke_linecap='round'))
        return g

    def logo(self, doc):
        doc.add(R(0, 0, 250, 100, fill=self.c1))
        doc.add(mark(doc, self, 50, 50, 84))
        doc.add(T('ASHFORD PORT', 'arial-b', 20, 100, 52, fill=self.c2, anchor='start', maxw=140))
        doc.add(R(100, 60, 140, 1, fill=self.acc))
        doc.add(T('PORT AUTHORITY', 'arial', 8.2, 100, 74, fill='#cfe0ea', anchor='start', track=2.6, maxw=140))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, H - 8, W, 8, fill=self.acc))
        doc.add(mark(doc, self, 46, 41, 62))
        doc.add(T('ASHFORD PORT', 'arial-b', 34, 92, 56, fill=self.c2, anchor='start', track=1, maxw=292))
        doc.add(R(400, 16, 1.4, 50, fill='#ffffff', opacity=0.5))
        doc.add(T('GATE 2', 'arial-b', 18, 418, 40, fill=self.c2, anchor='start'))
        doc.add(T('HAULIERS: HAVE YOUR BOOKING', 'arial-b', 5.2, 418, 55, fill='#cfe0ea', anchor='start', maxw=170))
        doc.add(T('NUMBER READY AT THE BARRIER', 'arial-b', 5.2, 418, 64, fill='#cfe0ea', anchor='start', maxw=170))
        doc.add(corner_screws(0, 0, W, H - 8, 4, 1.1, '#8aa8b8'))
        doc.add(wear(W, H, self.wear, 101, chip='#9ab0bc'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'rect', 62, 22, self.c2, edge=self.c1, edge_w=1.2, chain_col='#666', top=14)
        doc.add(out)
        doc.add(mark(doc, self, x + 11, y + 11, 16))
        doc.add(T('HARBOUR OFFICE', 'arial-b', 4.6, x + 21, y + 11.5, fill=self.c1, anchor='start', maxw=38))
        doc.add(T('VHF CHANNEL 14', 'arial', 2.8, x + 21, y + 17, fill=self.acc, anchor='start', maxw=38))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f4f6f7'))
        doc.add(R(0, 168, W, 30, fill=self.c1))
        # rear chevrons
        for i in range(6):
            x = 560 + i * 26
            doc.add(P(poly([(x, 168), (x + 13, 168), (x + 29, 198), (x + 16, 198)]), fill=self.acc))
        doc.add(R(0, 198, W, 42, fill='#d7dde0'))
        doc.add(seams(W, 168, 140, '#000', 0.1))
        doc.add(mark(doc, self, 82, 86, 110))
        doc.add(T('ASHFORD PORT', 'arial-b', 46, 152, 100, fill=self.c1, anchor='start'))
        doc.add(T('PORT SERVICES  -  MOORING  -  PILOTAGE', 'arial-b', 11, 154, 130, fill='#4a6a7c', anchor='start', track=1.5))
        doc.add(T('PS 08', 'arial-b', 11, 30, 190, fill='#ffffff', anchor='start'))
        doc.add(T('MAX SPEED ON QUAYS 15 KM/H', 'arial-b', 6, 540, 220, fill=self.c1, anchor='end'))
        doc.add(wear(W, H, self.wear, 102, chip='#9aa'))


# ---------------------------------------------------------------- 11 LUCKY SPOON DINER
class LuckySpoon(Brand):
    id, name, kind, era = 'lucky-spoon', 'Lucky Spoon Diner', 'diner', '1962 googie'
    where = 'Roadside diner on the desert highway and a city corner branch.'
    c1, c2, acc = '#c8202f', '#fbf0d9', '#2bb3b1'
    wear = 1
    notes = 'Space-age 1962: turquoise boomerang, starbursts, a tilted spoon; Georgia bold italic with white outline.'
    logo_box = (220, 110)
    hang_box = (60, 74)
    hang_real = (0.55, 0.6)

    def boomerang(self, x, y, s, fill):
        return P('M%s %sQ%s %s %s %sQ%s %s %s %sQ%s %s %s %sQ%s %s %s %sZ' % tuple(f1(v) for v in (
            x - 50 * s, y + 18 * s, x - 10 * s, y - 30 * s, x + 50 * s, y - 14 * s, x + 6 * s, y - 14 * s, x - 20 * s, y + 4 * s,
            x - 30 * s, y + 18 * s, x - 38 * s, y + 24 * s, x - 46 * s, y + 26 * s, x - 50 * s, y + 18 * s)), fill=fill)

    def spoon(self, col, edge):
        g = G(transform='rotate(-35)')
        g.add(E(0, -22, 10, 14, fill=col, stroke=edge, stroke_width=2.4))
        g.add(E(-2.5, -25, 3, 7, fill='#ffffff', opacity=0.7))
        g.add(P('M-2.5 -8L2.5 -8L4 34Q0 38 -4 34Z', fill=col, stroke=edge, stroke_width=2.4, stroke_linejoin='round'))
        return g

    def mark(self, doc):
        g = G()
        g.add(self.boomerang(0, 4, 1.0, self.acc))
        g.add(starburst(30, -24, 14, 5, 8, fill=self.c1))
        g.add(starburst(-36, -16, 7, 2.4, 4, fill=self.c1))
        g.add(self.spoon(self.c2, self.c1))
        return g

    def logo(self, doc):
        doc.add(self.boomerang(110, 58, 2.1, self.acc))
        doc.add(starburst(186, 22, 16, 5.5, 8, fill=self.c1), sparkle(30, 26, 8, fill=self.c1))
        doc.add(fx(doc, 'Lucky Spoon', 'georgia-bi', 30, 110, 62, fill=self.c1, outline=(2.4, '#ffffff'), shadow=(2.6, 2.6, '#5a1016'), maxw=196))
        doc.add(P(rrect_d(80, 72, 60, 18, 9), fill=self.c1))
        doc.add(T('DINER', 'black', 10, 110, 86, fill='#ffffff', track=2.4))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        chrome = metal(doc, '#b9bec4', '#ffffff', '#6d747c')
        doc.add(R(0, 0, W, H, fill=chrome))
        doc.add(R(0, 5, W, H - 10, fill=self.c2))
        doc.add(self.boomerang(70, 50, 1.25, self.acc), G(self.boomerang(0, 0, 1.25, self.acc), transform='translate(530 50) scale(-1 1)'))
        doc.add(starburst(110, 22, 12, 4, 8, fill=self.c1), starburst(492, 24, 10, 3.4, 8, fill=self.c1))
        doc.add(sparkle(36, 24, 6, fill=self.c1), sparkle(566, 28, 5, fill=self.c1))
        doc.add(fx(doc, 'Lucky Spoon', 'georgia-bi', 38, 300, 52, fill=self.c1, outline=(2.6, '#ffffff'), shadow=(2.6, 2.6, '#5a1016'), maxw=320))
        doc.add(P(rrect_d(238, 60, 124, 20, 10), fill=self.c1))
        doc.add(T('DINER  -  OPEN 6 AM', 'black', 8.6, 300, 74.5, fill='#ffffff', track=1.6, maxw=110))
        doc.add(wear(W, H, self.wear, 111, chip='#e8e2d0'))

    def hang(self, doc):
        doc.add(chains(18, 42, 1, 16))
        pts = star_pts(30, 44, 10, 27, 20, -90)
        doc.add(P(poly(pts), fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(P(poly(pts), fill=self.c1))
        doc.add(C(30, 44, 17, fill=self.c2))
        doc.add(T('EAT', 'black', 10, 30, 49, fill=self.c1, skew=0.12, track=1))
        doc.add(T('PIE', 'georgia-bi', 4.4, 30, 56, fill=self.acc))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(R(0, 176, W, 64, fill=self.c1))
        chrome = metal(doc, '#b9bec4', '#ffffff', '#6d747c')
        doc.add(R(0, 170, W, 7, fill=chrome))
        doc.add(self.boomerang(520, 96, 2.8, self.acc))
        doc.add(G(self.spoon(self.c2, self.c1), transform='translate(530 90) scale(2.2)'))
        doc.add(starburst(640, 34, 22, 7, 8, fill=self.c1), sparkle(420, 40, 10, fill=self.c1))
        doc.add(fx(doc, 'Lucky Spoon', 'georgia-bi', 56, 40, 110, fill=self.c1, anchor='start', outline=(3, '#ffffff'), shadow=(3.4, 3.4, '#5a1016'), maxw=380))
        doc.add(T('DINER  -  CATERING  -  PIES BY THE DOZEN', 'black', 10, 44, 146, fill=self.acc, anchor='start', track=1, maxw=330))
        doc.add(T('HIGHWAY 9 AT MILE 41  -  AND ON ORCHARD STREET', 'arial-b', 9, 350, 212, fill='#ffffff', track=1))
        doc.add(wear(W, H, self.wear, 112, chip='#e8d8c0'))


# ---------------------------------------------------------------- 12 MESA MOON DINER
class MesaMoon(Brand):
    id, name, kind, era = 'mesa-moon', 'Mesa Moon Diner', '24-hour diner', '1984 neon'
    where = 'All-night diner on the highway at the city edge; lit at night.'
    c1, c2, acc = '#14183a', '#ff4f9a', '#3ee8f0'
    wear = 1
    notes = 'Neon on a dark raceway box: crescent moon over a mesa, monoline capitals. Readable at night first.'
    logo_box = (200, 100)
    hang_box = (60, 48)
    hang_real = (0.6, 0.4)

    def mesa_d(self, x, y, s):
        return poly([(x - 40 * s, y), (x - 28 * s, y - 14 * s), (x - 12 * s, y - 14 * s), (x - 6 * s, y - 6 * s),
                     (x + 8 * s, y - 6 * s), (x + 14 * s, y - 20 * s), (x + 30 * s, y - 20 * s), (x + 40 * s, y)], False)

    def moon_d(self, x, y, r):
        return arc_c(x, y, r, r, 40, 320) + arc_c(x + r * 0.45, y, r * 0.78, r * 0.78, 300, 60, False)[0:] + 'Z'

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(neon_use(doc, self.moon_d(10, -14, 16), self.acc, 2.6))
        g.add(neon_use(doc, self.mesa_d(0, 26, 1.0), self.c2, 2.6))
        g.add(neon_use(doc, 'M-40 32L40 32', self.c2, 1.8))
        g.add(C(0, 0, 46, fill='none', stroke='#2a2f5a', stroke_width=2))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 0, 200, 100, 10), fill=self.c1))
        doc.add(mark(doc, self, 44, 50, 80))
        doc.add(neon_text(doc, 'MESA MOON', 17, 140, 50, self.c2, w=2.2, maxw=104))
        doc.add(neon_text(doc, 'DINER', 10, 140, 72, self.acc, w=1.4, track=4))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#0a0c1e'))
        doc.add(R(2, 2, W - 4, H - 4, fill=grad(doc, [(0, '#1d2350'), (1, self.c1)])))
        doc.add(neon_use(doc, rrect_d(7, 7, W - 14, H - 14, 6), self.acc, 1.4))
        doc.add(neon_use(doc, self.moon_d(52, 34, 18), self.acc, 2.4))
        doc.add(neon_use(doc, self.mesa_d(46, 70, 0.9), self.c2, 2.4))
        doc.add(neon_text(doc, 'MESA MOON', 36, 268, 60, self.c2, w=3.6, track=2, maxw=300))
        doc.add(neon_text(doc, 'DINER', 14, 500, 42, self.acc, w=1.8, track=3))
        doc.add(neon_text(doc, 'OPEN 24 HRS', 7.5, 500, 64, '#ffd84a', w=1.1, track=1))
        doc.add(wear(W, H, self.wear, 121, chip='#3a3f6a'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 52, 30, '#0d1028', edge='#2f355e', edge_w=1, chain_col='#444', top=14)
        doc.add(out)
        doc.add(neon_text(doc, 'EAT', 10, x + 18, y + 20, self.c2, w=1.6, track=0.5))
        doc.add(neon_use(doc, 'M%s %sL%s %sM%s %sL%s %sL%s %s' % (x + 36, y + 15, x + 47, y + 15, x + 43, y + 10.5, x + 47.5, y + 15, x + 43, y + 19.5), self.acc, 1.6))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#0d1030'), (0.62, '#2a1f5a'), (0.78, '#a0306e'), (1, '#ff8a4a')])))
        for i in range(9):
            y = 176 + i * i * 0.9 + i * 4
            doc.add(line(0, y, W, y, stroke=self.acc, w=0.8, opacity=0.6))
        for i in range(-12, 13):
            doc.add(line(350 + i * 12, 176, 350 + i * 60, 240, stroke=self.acc, w=0.8, opacity=0.6))
        doc.add(C(560, 120, 54, fill=grad(doc, [(0, '#ffd84a'), (1, self.c2)])))
        for i, y in enumerate((130, 142, 154, 166)):
            doc.add(R(500, y, 120, 3 + i * 1.4, fill='#2a1f5a'))
        doc.add(neon_use(doc, self.mesa_d(560, 178, 3.2), self.c2, 3))
        doc.add(neon_text(doc, 'MESA MOON', 46, 40, 92, self.c2, w=4.4, anchor='start', track=3, maxw=420))
        doc.add(neon_text(doc, 'DINER  -  OPEN 24 HOURS', 14, 44, 128, self.acc, w=2.0, anchor='start', track=1.5))

# ---------------------------------------------------------------- 13 TWO FORKS DINER
class TwoForks(Brand):
    id, name, kind, era = 'two-forks', 'Two Forks Diner', 'diner', '2008 farmhouse revival'
    where = 'Breakfast diner in the city; a food van at the port gate.'
    c1, c2, acc = '#5c6b3a', '#e9dcc0', '#d9a521'
    wear = 1
    notes = 'Rubber-stamp roundel with crossed forks; condensed Arial Black on kraft planks. Self-consciously old.'
    hang_box = (56, 68)
    hang_real = (0.5, 0.5)

    def fork(self, col):
        g = G()
        g.add(P(rrect_d(-2.4, 2, 4.8, 34, 2.4), fill=col))
        g.add(P('M-8 -26L-8 -6Q-8 4 0 4Q8 4 8 -6L8 -26L6 -26L6 -8L3.3 -8L3.3 -26L1.1 -26L1.1 -8L-1.1 -8L-1.1 -26L-3.3 -26L-3.3 -8L-6 -8L-6 -26Z', fill=col))
        return g

    def mark(self, doc, col=None):
        col = col or self.c1
        g = G()
        g.add(C(0, 0, 47, fill='none', stroke=col, stroke_width=3.4))
        g.add(C(0, 0, 41, fill='none', stroke=col, stroke_width=1))
        f1_ = self.fork(col); f1_.a['transform'] = 'rotate(-32) translate(0 -2)'
        f2_ = self.fork(col); f2_.a['transform'] = 'rotate(32) translate(0 -2)'
        g.add(f1_, f2_)
        g.add(T('TWO FORKS', 'black', 7, 0, 0, fill=col, arc=(0, 0, 31), track=1.4, sx=0.86))
        g.add(T('DINER - 2008', 'black', 5.4, 0, 0, fill=col, arc=(0, 0, -36.5), track=1.2, sx=0.86))
        return g

    def logo(self, doc):
        doc.add(C(50, 50, 49, fill=self.c2))
        doc.add(mark(doc, self, 50, 50, 96))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c2))
        doc.add(woodgrain(0, 0, W, H, '#a08a62', 131, step=3.2, op=0.45))
        doc.add(planks(0, 0, W, H, 4, '#8a7550', None))
        doc.add(R(0, 0, W, H, fill='none', stroke=self.c1, stroke_width=6))
        doc.add(mark(doc, self, 52, 45, 70), mark(doc, self, W - 52, 45, 70))
        doc.add(T('TWO FORKS DINER', 'black', 34, W / 2, 56, fill=self.c1, sx=0.8, track=4, maxw=400))
        doc.add(R(150, 64, 300, 1.4, fill=self.acc))
        doc.add(T('BREAKFAST  -  LUNCH  -  PIE', 'black', 7, W / 2, 76, fill=self.c1, sx=0.85, track=3))
        doc.add(wear(W, H, 2, 132, chip='#f6f0e2', fade=None))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 14))
        doc.add(C(28, 40, 25, fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(C(28, 40, 25, fill=self.c1))
        g = self.mark(doc, self.c2)
        g.a['transform'] = 'translate(28 40) scale(0.48)'
        doc.add(g)

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 150, W, 90, fill=self.c2))
        doc.add(woodgrain(0, 150, W, 90, '#a08a62', 133, step=4, op=0.4))
        doc.add(R(0, 146, W, 4, fill=self.acc))
        g = self.mark(doc, self.c2)
        g.a['transform'] = 'translate(100 76) scale(1.2)'
        doc.add(g)
        doc.add(T('TWO FORKS DINER', 'black', 50, 200, 96, fill=self.c2, anchor='start', sx=0.8, track=5, maxw=460))
        doc.add(T('Breakfast served till we run out of eggs', 'georgia-i', 13, 202, 126, fill='#d9dcc0', anchor='start'))
        doc.add(T('EGGS  -  HASH  -  BISCUITS  -  PIE  -  COFFEE', 'black', 10, 350, 200, fill=self.c1, sx=0.85, track=3))
        doc.add(wear(W, H, self.wear, 134, chip='#e9dcc0'))


# ---------------------------------------------------------------- 14 SPIN CITY COIN LAUNDRY
class SpinCity(Brand):
    id, name, kind, era = 'spin-city', 'Spin City Coin Laundry', 'laundromat', '1973'
    where = 'Laundromat on a city side street; open late, lit inside.'
    c1, c2, acc = '#f07c22', '#5a3418', '#f6d24a'
    wear = 2
    notes = 'Early-70s: triple stripes that swoop, a washing-machine porthole, fat round monoline capitals.'
    logo_box = (220, 100)
    hang_box = (56, 64)
    hang_real = (0.5, 0.5)

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c2))
        g.add(C(0, 0, 41, fill='#d8d0c4'))
        g.add(C(0, 0, 35, fill=self.c1))
        for i, r in enumerate((26, 18, 10)):
            g.add(P(arc_c(0, 0, r, r, i * 70, i * 70 + 250), fill='none', stroke=self.acc, stroke_width=4.4, stroke_linecap='round'))
        for x, y, r in ((-20, -18, 4), (-12, -26, 2.6), (22, 16, 3.2), (16, 24, 2)):
            g.add(C(x, y, r, fill='#ffffff', opacity=0.85))
        g.add(E(-14, -20, 10, 5, fill='#ffffff', opacity=0.25, transform='rotate(-40 -14 -20)'))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 92))
        doc.add(fx(doc, 'SPIN CITY', 'mono', 18, 104, 50, fill=self.c1, anchor='start', mono_sw=5.4, maxw=112))
        doc.add(T('COIN LAUNDRY', 'black', 8.4, 104, 72, fill=self.c2, anchor='start', track=1.5, maxw=112))
        doc.add(R(104, 78, 112, 3, fill=self.acc), R(104, 82.5, 112, 3, fill=self.c1))

    def stripes(self, x0, y0, x1, y1, ws, cols, k=1.0):
        out = []
        off = 0
        for wd, c in zip(ws, cols):
            d = 'M%s %sC%s %s %s %s %s %sL%s %s' % (f1(x0), f1(y0 + off), f1(x0 + 60 * k), f1(y0 + off), f1(x1 - 80 * k), f1(y1 + off),
                                                   f1(x1), f1(y1 + off), f1(x1 + 2000), f1(y1 + off))
            out.append(P(d, fill='none', stroke=c, stroke_width=wd))
            off += wd
        return out

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#f3e8d2'))
        doc.add(P('M-10 82C40 82 60 66 110 66L610 66', fill='none', stroke=self.acc, stroke_width=5))
        doc.add(P('M-10 87C40 87 60 71 110 71L610 71', fill='none', stroke=self.c1, stroke_width=5))
        doc.add(P('M-10 92C40 92 60 76 110 76L610 76', fill='none', stroke=self.c2, stroke_width=5))
        doc.add(mark(doc, self, 52, 37, 62))
        doc.add(fx(doc, 'SPIN CITY', 'mono', 34, 98, 54, fill=self.c2, anchor='start', mono_sw=9, track=1, maxw=286))
        doc.add(T('COIN LAUNDRY', 'black', 11, 400, 34, fill=self.c1, anchor='start', track=1))
        doc.add(T('DRY CLEANING - OPEN 7-11', 'arial-b', 6.4, 400, 50, fill=self.c2, anchor='start', maxw=180))
        doc.add(R(0, 0, W, H, fill='none', stroke=self.c2, stroke_width=3))
        doc.add(wear(W, H, self.wear, 141, chip='#b8a88a', rust='#7a4a26'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 12))
        doc.add(C(28, 38, 24, fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(mark(doc, self, 28, 38, 48))
        doc.add(P(rrect_d(10, 50, 36, 10, 5), fill=self.c2))
        doc.add(fx(doc, 'COIN-OP', 'mono', 4.4, 28, 57.3, fill=self.acc, mono_sw=1.3, maxw=31))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f3e8d2'))
        doc.add(self.stripes(-10, 214, 300, 150, (12, 12, 12), (self.acc, self.c1, self.c2), 1.4))
        doc.add(mark(doc, self, 628, 70, 96))
        doc.add(fx(doc, 'SPIN CITY', 'mono', 56, 40, 100, fill=self.c2, anchor='start', mono_sw=15, track=2, maxw=520))
        doc.add(T('COIN LAUNDRY  -  PICK-UP & DELIVERY', 'black', 12, 44, 132, fill=self.c1, anchor='start', track=1, maxw=470))
        doc.add(T('WE WASH IT. YOU WEAR IT. 1140 DELANO AVE.', 'arial-b', 7, 680, 232, fill=self.c2, anchor='end', track=1))
        doc.add(wear(W, H, self.wear, 142, chip='#b8a88a', rust='#7a4a26', scale=1.4))


# ---------------------------------------------------------------- 15 TIDEWELL PHARMACY
class Tidewell(Brand):
    id, name, kind, era = 'tidewell-pharmacy', 'Tidewell Pharmacy', 'pharmacy', '1998 lightbox'
    where = 'Corner pharmacy in Ashford City; a lit box sign and a green cross.'
    c1, c2, acc = '#1c9a5b', '#f7faf8', '#1d3557'
    wear = 0
    notes = 'Late-90s retail: rounded green cross split by a white wave; Arial bold in a backlit box.'
    logo_box = (230, 100)
    hang_box = (60, 72)
    hang_real = (0.55, 0.55)

    def cross_d(self, s, cx=0, cy=0):
        a, b = 15 * s, 45 * s
        r = 5 * s
        pts = [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)]
        return poly([(cx + x, cy + y) for x, y in pts])

    def mark(self, doc):
        g = G()
        g.add(P(self.cross_d(1.05), fill=self.c1, stroke=self.c1, stroke_width=6, stroke_linejoin='round'))
        g.add(P(wave_d(-46, 46, 2, 5, 30), fill='none', stroke=self.c2, stroke_width=6))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 88))
        doc.add(T('Tidewell', 'arial-b', 30, 102, 56, fill=self.c1, anchor='start', maxw=122))
        doc.add(T('PHARMACY', 'arial-b', 9, 104, 74, fill=self.c1, anchor='start', track=5.2, maxw=118))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=metal(doc, '#a6acb0', '#e4e8ea', '#7d8488')))
        doc.add(R(5, 5, W - 10, H - 10, fill=grad(doc, [(0, '#ffffff'), (1, '#e9f2ed')])))
        doc.add(R(5, H - 22, W - 10, 17, fill=self.c1))
        doc.add(mark(doc, self, 50, 38, 50))
        doc.add(T('Tidewell', 'arial-b', 36, 88, 56, fill=self.c1, anchor='start'))
        doc.add(T('PHARMACY', 'arial-b', 12, 292, 56, fill=self.acc, anchor='start', track=6))
        doc.add(T('Prescriptions  -  Health  -  Beauty  -  Photo', 'arial-b', 8.4, W / 2, 79, fill=self.c2, track=1))
        for x in (120, 240, 360, 480):
            doc.add(line(x, 5, x, H - 22, stroke='#000', w=0.4, opacity=0.06))

    def hang(self, doc):
        doc.add(chains(20, 40, 1, 12))
        d = self.cross_d(0.52, 30, 40)
        doc.add(P(d, fill='#000', opacity=0.25, stroke='#000', stroke_width=3, stroke_linejoin='round', transform='translate(0.8 1.2)'))
        doc.add(P(d, fill='#13804a', stroke='#13804a', stroke_width=3.4, stroke_linejoin='round'))
        doc.add(P(self.cross_d(0.46, 30, 40), fill=self.c1, stroke=self.c1, stroke_width=2, stroke_linejoin='round'))
        doc.add(P(wave_d(8, 52, 41, 2.6, 15), fill='none', stroke=self.c2, stroke_width=2.6))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#fbfdfc'))
        doc.add(P(wave_d(0, W, 170, 10, 230, 240), fill=self.c1))
        doc.add(P(wave_d(0, W, 160, 10, 230), fill='none', stroke=self.c1, stroke_width=3))
        doc.add(seams(W, 200, 175, '#000', 0.07))
        doc.add(mark(doc, self, 76, 76, 96))
        doc.add(T('Tidewell', 'arial-b', 52, 140, 96, fill=self.c1, anchor='start'))
        doc.add(T('PHARMACY', 'arial-b', 16, 420, 96, fill=self.acc, anchor='start', track=7))
        doc.add(T('Prescriptions delivered to your door, same day.', 'arial', 12, 142, 128, fill=self.acc, anchor='start'))
        doc.add(T('Medicines on board are locked away. Driver has no access.', 'arial', 6, 680, 226, fill='#ffffff', anchor='end'))


# ---------------------------------------------------------------- 16 SILVER DOLLAR PAWN
class SilverDollar(Brand):
    id, name, kind, era = 'silver-dollar-pawn', 'Silver Dollar Pawn', 'pawn shop', '1981, added to ever since'
    where = 'Pawn shop on a rough city block; bars on the windows.'
    c1, c2, acc = '#111111', '#c0c4c8', '#e0b040'
    wear = 2
    notes = 'Chrome Impact capitals on black, a reeded silver coin with a star, three gold balls. Loud and a bit tired.'
    logo_box = (230, 100)
    hang_box = (56, 64)
    hang_real = (0.5, 0.55)

    def mark(self, doc):
        g = G()
        silver = rgrad(doc, [(0, '#ffffff'), (0.6, self.c2), (1, '#6e747a')], 0.35, 0.3, 0.8)
        g.add(C(0, 0, 49, fill='#7a7f85'))
        for i in range(72):
            a = 2 * math.pi * i / 72
            g.add(line(45 * math.cos(a), 45 * math.sin(a), 49 * math.cos(a), 49 * math.sin(a), stroke='#d9dde0', w=1.2))
        g.add(C(0, 0, 44, fill=silver))
        g.add(C(0, 0, 38, fill='none', stroke='#8a9096', stroke_width=1))
        g.add(P(poly(star_pts(0, -2, 5, 18, 7.5)), fill='#9aa0a6'))
        g.add(P(poly(star_pts(0, -2, 5, 15, 6)), fill='#eef0f2'))
        g.add(T('SILVER DOLLAR', 'impact', 6.4, 0, 0, fill='#4a4f55', arc=(0, 0, 30), track=0.8))
        g.add(T('ONE', 'impact', 6, 0, 32, fill='#4a4f55', track=1.4))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 50, 50, 90))
        chrome = metal(doc, '#9aa0a6', '#ffffff', '#4a4f55')
        doc.add(fx(doc, 'SILVER DOLLAR', 'impact', 24, 104, 52, fill=chrome, anchor='start', outline=(1.2, '#111'), maxw=122))
        doc.add(P(rrect_d(104, 60, 90, 16, 2), fill=self.acc))
        doc.add(T('PAWN & LOAN', 'impact', 9.4, 149, 72.5, fill=self.c1, track=1.2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(3, 3, W - 6, H - 6, fill='none', stroke=self.acc, stroke_width=1.4))
        chrome = metal(doc, '#9aa0a6', '#ffffff', '#3e434a')
        doc.add(mark(doc, self, 50, 45, 72))
        doc.add(fx(doc, 'SILVER DOLLAR PAWN', 'impact', 42, 96, 66, fill=chrome, anchor='start', track=1, shadow=(2, 2, '#000'), maxw=360))
        doc.add(P(rrect_d(470, 12, 118, 30, 3), fill='#c81e1e'))
        doc.add(T('WE BUY GOLD', 'impact', 15, 529, 33.5, fill='#ffffff', track=1))
        doc.add(T('LOANS - TOOLS - GUITARS', 'impact', 8, 529, 58, fill=self.acc, track=0.6, maxw=114))
        doc.add(T('JEWELRY - CAMERAS - TVs', 'impact', 8, 529, 72, fill=self.acc, track=0.6, maxw=114))
        doc.add(wear(W, H, self.wear, 161, chip='#5a5a5a', rust='#6a3a1a'))

    def hang(self, doc):
        # the old pawnbroker's three balls on a bar
        doc.add(R(4, 6, 48, 3.4, fill='#2a2a2a'))
        doc.add(C(6, 7.7, 2.4, fill='#2a2a2a'), C(50, 7.7, 2.4, fill='#2a2a2a'))
        gold = rgrad(doc, [(0, '#fff2b8'), (0.45, self.acc), (1, '#7a5410')], 0.35, 0.3, 0.75)
        for x, y in ((14, 26), (42, 26), (28, 50)):
            doc.add(line(x, 9, x, y - 10, stroke='#2a2a2a', w=1.0))
            doc.add(C(x + 0.8, y + 1.2, 10, fill='#000', opacity=0.25))
            doc.add(C(x, y, 10, fill=gold))
        doc.add(line(28, 9, 28, 40, stroke='#2a2a2a', w=1.0))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        chrome = metal(doc, '#9aa0a6', '#ffffff', '#3e434a')
        doc.add(R(0, 150, W, 8, fill=chrome))
        doc.add(mark(doc, self, 600, 76, 120))
        doc.add(fx(doc, 'SILVER DOLLAR', 'impact', 62, 36, 100, fill=chrome, anchor='start', track=2, shadow=(3, 3, '#000'), maxw=470))
        doc.add(T('PAWN  -  LOAN  -  GOLD BOUGHT', 'impact', 18, 38, 136, fill=self.acc, anchor='start', track=2))
        doc.add(T('WE COLLECT. CASH TODAY. NO QUESTIONS ABOUT THE GUITAR.', 'impact', 11, 350, 192, fill='#ffffff', track=1))
        doc.add(T('LICENSED PAWNBROKER No. 2231', 'arial', 5, 664, 228, fill='#888', anchor='end'))
        doc.add(wear(W, H, self.wear, 162, chip='#444', rust='#6a3a1a', scale=1.4))


BRANDS = [HalcyonHotel(), AshfordPort(), LuckySpoon(), MesaMoon(), TwoForks(), SpinCity(), Tidewell(), SilverDollar()]
