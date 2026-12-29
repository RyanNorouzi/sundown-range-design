"""Round 6: Tallow & Sons, Dustbowl Transport, Graywater Freight, Pier 7 Fish Market, Kwik Screen Phone Repair,
La Lumbre Taqueria, Ashford Herald, Last Chance Liquor."""
import math
from lib import *


# ---------------------------------------------------------------- 33 TALLOW & SONS HAULAGE
class Tallow(Brand):
    id, name, kind, era = 'tallow-sons', 'Tallow & Sons', 'haulage contractor', '1969, sign-written by hand'
    where = 'Old haulage yard by the port; maroon lorries on the highway.'
    c1, c2, acc = '#6d1f2a', '#f0e2c0', '#c8a040'
    wear = 2
    notes = 'Traditional sign-writing: gold coach-lines with curled corners, shaded Georgia capitals, a T&S cartouche.'
    logo_box = (140, 100)
    hang_box = (56, 50)
    hang_real = (0.55, 0.4)

    def cartouche(self, w, h, fill, edge):
        g = G()
        d = circ_d(0, 0, w / 2, h / 2)
        g.add(P(d, fill=fill))
        g.add(P(d, fill='none', stroke=edge, stroke_width=h * 0.05))
        g.add(P(circ_d(0, 0, w / 2 - h * 0.09, h / 2 - h * 0.09), fill='none', stroke=edge, stroke_width=h * 0.016))
        for sg in (-1, 1):
            x = sg * w / 2
            g.add(P('M%s %sC%s %s %s %s %s %s' % tuple(f1(v) for v in (x, 0, x + sg * h * 0.2, -h * 0.3, x + sg * h * 0.36, h * 0.1, x + sg * h * 0.18, h * 0.16)),
                    fill='none', stroke=edge, stroke_width=h * 0.04, stroke_linecap='round'))
        return g

    def mark(self, doc):
        g = G()
        g.add(self.cartouche(76, 62, self.c1, self.acc))
        g.add(T('T&S', 'georgia-bi', 22, 0, 8, fill=self.c2))
        g.add(T('HAULAGE', 'georgia-b', 4.6, 0, 20, fill=self.acc, track=1.6))
        return g

    def coach(self, x, y, w, h, col, r=10):
        out = [P(rrect_d(x, y, w, h, r), fill='none', stroke=col, stroke_width=1.6),
               P(rrect_d(x + 5, y + 5, w - 10, h - 10, r * 0.7), fill='none', stroke=col, stroke_width=0.6)]
        for (cx, cy, sx, sy) in ((x + 5, y + 5, 1, 1), (x + w - 5, y + 5, -1, 1), (x + 5, y + h - 5, 1, -1), (x + w - 5, y + h - 5, -1, -1)):
            out.append(P('M0 16C10 16 16 10 16 0M4 24C6 14 14 6 24 4M10 10C12 12 14 12 16 10', fill='none', stroke=col, stroke_width=0.9,
                         transform='translate(%s %s) scale(%s %s)' % (f1(cx), f1(cy), sx, sy)))
        return out

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(woodgrain(0, 0, W, H, '#3a0e14', 331, step=4, op=0.3))
        doc.add(self.coach(6, 6, W - 12, H - 12, self.acc, 6))
        doc.add(mark(doc, self, 60, 45, 70))
        doc.add(fx(doc, 'TALLOW & SONS', 'georgia-b', 34, 340, 55, fill=self.c2, track=3, extrude=(2.4, 2.4, 4, self.acc), shadow=(3.4, 3.4, '#2a0a10'), maxw=380))
        doc.add(T('HAULAGE CONTRACTORS  -  EST. 1969', 'georgia-b', 7, 340, 72, fill=self.acc, track=2))
        doc.add(wear(W, H, self.wear, 331, chip='#9a6a5a', rust='#2a0a10'))

    def hang(self, doc):
        doc.add(chains(16, 40, 1, 14))
        g = self.cartouche(40, 30, self.c1, self.acc)
        doc.add(G(P(circ_d(0, 0, 20, 15), fill='#000', opacity=0.25), transform='translate(28.8 31.2)'))
        doc.add(G(g, transform='translate(28 30)'))
        doc.add(T('OFFICE', 'georgia-b', 5, 28, 32, fill=self.c2, track=1))
        doc.add(T('drivers ring twice', 'georgia-i', 2.2, 28, 37, fill=self.acc))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#ffffff', 0.06), (0.5, '#000000', 0), (1, '#000000', 0.25)])))
        doc.add(self.coach(14, 14, W - 28, H - 40, self.acc, 12))
        doc.add(fx(doc, 'TALLOW & SONS', 'georgia-b', 50, W / 2, 92, fill=self.c2, track=5, extrude=(3, 3, 5, self.acc), shadow=(4.4, 4.4, '#2a0a10'), maxw=560))
        doc.add(T('Haulage Contractors', 'georgia-bi', 20, W / 2, 128, fill=self.acc))
        doc.add(T('ASHFORD CITY  -  TEL. ASH 4-1969  -  NO LOAD TOO AWKWARD', 'georgia-b', 8.6, W / 2, 168, fill=self.c2, track=2))
        doc.add(mark(doc, self, 90, 188, 36), mark(doc, self, 610, 188, 36))
        doc.add(T('FLEET No. 12', 'georgia-b', 6, W / 2, 196, fill=self.acc, track=2))
        doc.add(R(0, 226, W, 14, fill='#1a1a1a'))
        doc.add(wear(W, H, self.wear, 332, chip='#b08070', rust='#3a1a10', scale=1.6))


# ---------------------------------------------------------------- 34 DUSTBOWL TRANSPORT
class Dustbowl(Brand):
    id, name, kind, era = 'dustbowl-transport', 'Dustbowl Transport', 'long-distance trucking', '1983'
    where = 'Trucking firm; big trailers at the port and on the desert highway.'
    c1, c2, acc = '#6e4b2a', '#f08a24', '#f6c744'
    wear = 2
    notes = 'Early-80s trucking: split italic capitals with speed slits, long orange and yellow stripes.'
    logo_box = (220, 100)
    hang_box = (60, 40)
    hang_real = (0.6, 0.3)

    def slits(self, x, y_top, h, w, bg, n=3):
        out = []
        for i in range(n):
            yy = y_top + h * (0.32 + i * 0.18)
            out.append(R(x, yy, w, h * 0.055, fill=bg))
        return out

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-48, -40, 96, 80, 10), fill=self.c1))
        g.add(T('DT', 'black', 40, -2, 20, fill=self.c2, skew=0.24, sx=1.1))
        g.add(self.slits(-46, -20, 40, 92, self.c1))
        g.add(R(-48, 26, 96, 4, fill=self.acc), R(-48, 32, 96, 4, fill=self.c2))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 46, 50, 88))
        doc.add(T('DUSTBOWL', 'black', 22, 98, 52, fill=self.c2, anchor='start', skew=0.24, maxw=118))
        doc.add(T('TRANSPORT', 'black', 10, 100, 70, fill=self.c1, anchor='start', skew=0.24, track=2.2, maxw=114))
        doc.add(R(98, 76, 118, 3, fill=self.acc))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 60, W, 7, fill=self.c2), R(0, 70, W, 7, fill=self.acc))
        doc.add(mark(doc, self, 52, 42, 70))
        doc.add(T('DUSTBOWL TRANSPORT', 'black', 32, 104, 52, fill=self.c2, anchor='start', skew=0.24, maxw=470))
        doc.add(self.slits(100, 20, 32, 480, self.c1))
        doc.add(T('COAST TO DESERT SINCE 1983', 'black', 5.4, 580, 85, fill=self.acc, anchor='end', skew=0.2, track=1))
        doc.add(wear(W, H, self.wear, 341, chip='#a8865a', rust='#3a2010'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'rect', 52, 22, self.acc, edge=self.c1, edge_w=1.6, chain_col='#444', top=14)
        doc.add(out)
        doc.add(T('GOODS IN', 'black', 6, x + w / 2, y + 11.5, fill=self.c1, skew=0.22, track=0.6, maxw=44))
        doc.add(T('drivers report to office', 'arial-b', 2.4, x + w / 2, y + 17.6, fill=self.c1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#efe6d2'))
        doc.add(P(poly([(0, 150), (W, 120), (W, 140), (0, 170)]), fill=self.c1))
        doc.add(P(poly([(0, 174), (W, 144), (W, 160), (0, 190)]), fill=self.c2))
        doc.add(P(poly([(0, 194), (W, 164), (W, 176), (0, 206)]), fill=self.acc))
        doc.add(seams(W, H, 70, '#000', 0.12))
        doc.add(T('DUSTBOWL', 'black', 72, 36, 106, fill=self.c1, anchor='start', skew=0.24, track=2, maxw=500))
        doc.add(self.slits(30, 34, 72, 530, '#efe6d2'))
        doc.add(T('TRANSPORT', 'black', 22, 40, 136, fill=self.c2, anchor='start', skew=0.24, track=6))
        doc.add(mark(doc, self, 636, 66, 84))
        doc.add(T('COAST TO DESERT  -  REFRIGERATED & GENERAL', 'black', 8, 680, 226, fill=self.c1, anchor='end', skew=0.2, track=1))
        doc.add(R(0, 232, W, 8, fill='#2a2a2a'))
        doc.add(wear(W, H, self.wear, 342, chip='#c8b89a', rust='#6a3a1a', scale=1.6))


# ---------------------------------------------------------------- 35 GRAYWATER FREIGHT
class Graywater(Brand):
    id, name, kind, era = 'graywater-freight', 'Graywater Freight', 'freight forwarder and haulier', '1999'
    where = 'Freight sheds at the container port; curtain-side lorries.'
    c1, c2, acc = '#5b6670', '#1f5aa6', '#ffd200'
    wear = 1
    notes = 'Late-90s corporate: a G drawn as a circling arrow with a gradient swoosh, bold italic plus light capitals.'
    logo_box = (240, 100)
    hang_box = (64, 40)
    hang_real = (0.62, 0.32)

    def mark(self, doc):
        g = G()
        blue = grad(doc, [(0, '#3f82d6'), (1, '#143e78')], 0, 0, 1, 1)
        ring = arc_pts(0, 0, 44, 44, -40, 250, 40) + arc_pts(0, 0, 30, 30, 250, -40, 40)
        g.add(P(poly(ring), fill=blue))
        g.add(P(poly([(16, -10), (52, -10), (34, 14)]), fill=blue, transform='rotate(-10 34 0)'))
        g.add(R(6, -5, 24, 10, fill=blue))
        g.add(P('M-30 26C-10 40 20 40 40 20', fill='none', stroke=self.acc, stroke_width=4, stroke_linecap='round'))
        return g

    def logo(self, doc):
        doc.add(mark(doc, self, 48, 50, 88))
        doc.add(T('GRAYWATER', 'arial-bi', 24, 100, 54, fill=self.c2, anchor='start', maxw=134))
        doc.add(T('FREIGHT', 'arial', 12, 101, 74, fill=self.c1, anchor='start', track=8, maxw=132))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=metal(doc, '#b9c0c6', '#e8ecef', '#8d969d')))
        doc.add(P('M0 90L0 72C200 60 420 86 600 52L600 90Z', fill=self.c2))
        doc.add(P('M0 72C200 60 420 86 600 52', fill='none', stroke=self.acc, stroke_width=2.4))
        doc.add(mark(doc, self, 52, 40, 60))
        doc.add(T('GRAYWATER', 'arial-bi', 34, 96, 52, fill=self.c2, anchor='start'))
        doc.add(T('FREIGHT', 'arial', 15, 104 + width_of('GRAYWATER', 'arial-bi', 34), 52, fill=self.c1, anchor='start', track=6))
        doc.add(wear(W, H, self.wear, 351, chip='#fff'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'rect', 56, 22, self.acc, edge='#222', edge_w=1.4, chain_col='#444', top=14)
        doc.add(out)
        doc.add(R(x, y, 12, h, fill='#222'))
        doc.add(T('3', 'arial-b', 12, x + 6, y + 16, fill=self.acc))
        doc.add(T('LOADING BAY', 'arial-b', 5, x + 15, y + 10.5, fill='#222', anchor='start', maxw=38))
        doc.add(T('REVERSE SLOWLY', 'arial-b', 3, x + 15, y + 17, fill='#222', anchor='start', maxw=38))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#e6e9ec'))
        # curtain folds
        for x in range(0, W, 22):
            doc.add(R(x, 8, 10, 216, fill='#000', opacity=0.035))
        doc.add(R(0, 0, W, 8, fill='#9aa2a8'), R(0, 224, W, 16, fill='#4a5258'))
        for x in range(30, W, 50):
            doc.add(R(x, 218, 4, 10, fill='#2a2f33'))
        blue = grad(doc, [(0, '#3f82d6'), (1, '#143e78')], 0, 0, 1, 0)
        doc.add(P('M0 224L0 176C240 150 470 200 700 110L700 224Z', fill=blue))
        doc.add(P('M0 176C240 150 470 200 700 110', fill='none', stroke=self.acc, stroke_width=4))
        doc.add(mark(doc, self, 80, 74, 104))
        doc.add(T('GRAYWATER', 'arial-bi', 54, 148, 96, fill=self.c2, anchor='start'))
        doc.add(T('FREIGHT', 'arial', 20, 150, 124, fill=self.c1, anchor='start', track=12))
        doc.add(T('Port  -  Road  -  Warehousing  -  0800 GRAYWATER', 'arial-bi', 10, 680, 208, fill='#ffffff', anchor='end'))
        doc.add(wear(W, H, self.wear, 352, chip='#fff'))


# ---------------------------------------------------------------- 36 PIER 7 FISH MARKET
class Pier7(Brand):
    id, name, kind, era = 'pier7-fish', 'Pier 7 Fish Market', 'fish market and fish counter', '1974'
    where = 'Fish market on the harbour front by the marina; refrigerated van.'
    c1, c2, acc = '#233e5c', '#ffffff', '#d6402f'
    wear = 2
    notes = 'Seaside 70s: a fish leaping through a red-and-white lifebuoy; white weatherboard; a fish-shaped hanging board.'
    hang_box = (70, 44)
    hang_real = (0.75, 0.38)

    def fish_d(self, s=1.0, cx=0, cy=0):
        k = s
        return ('M%s %sC%s %s %s %s %s %sL%s %sL%s %sL%s %sL%s %sC%s %s %s %s %s %sZ' % tuple(f1(v) for v in (
            cx - 34 * k, cy, cx - 20 * k, cy - 16 * k, cx + 8 * k, cy - 16 * k, cx + 22 * k, cy - 2 * k,
            cx + 36 * k, cy - 12 * k, cx + 32 * k, cy, cx + 36 * k, cy + 12 * k,
            cx + 22 * k, cy + 2 * k, cx + 8 * k, cy + 16 * k, cx - 20 * k, cy + 16 * k, cx - 34 * k, cy)))

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 46, fill=self.c2))
        for i in range(8):
            if i % 2 == 0:
                p = arc_pts(0, 0, 46, 46, i * 45 - 22.5, i * 45 + 22.5, 6) + arc_pts(0, 0, 30, 30, i * 45 + 22.5, i * 45 - 22.5, 6)
                g.add(P(poly(p), fill=self.acc))
        g.add(C(0, 0, 46, fill='none', stroke=self.c1, stroke_width=1.6))
        g.add(C(0, 0, 30, fill=self.c1))
        g.add(P(self.fish_d(0.9, 2, -2), fill=self.c2, transform='rotate(-24)'))
        g.add(C(-22, -12, 2, fill=self.c1, transform='rotate(-24)'))
        g.add(T('PIER 7', 'black', 7, 0, 22, fill=self.c2, track=1))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#f4f4ef'))
        for y in range(0, H, 15):
            doc.add(R(0, y + 13, W, 2, fill='#c9ccc8'), R(0, y + 12, W, 1, fill='#ffffff'))
        doc.add(R(0, 0, W, H, fill='none', stroke=self.c1, stroke_width=4))
        doc.add(mark(doc, self, 52, 45, 74))
        doc.add(T('PIER 7', 'black', 38, 100, 62, fill=self.acc, anchor='start'))
        doc.add(T('FISH MARKET', 'georgia-b', 26, 112 + width_of('PIER 7', 'black', 38), 61, fill=self.c1, anchor='start', track=2, maxw=586 - 112 - width_of('PIER 7', 'black', 38)))
        doc.add(T('FRESH OFF THE BOATS EVERY MORNING  -  ICE  -  BAIT', 'arial-b', 6.4, 100, 80, fill=self.c1, anchor='start', track=1.4))
        doc.add(wear(W, H, self.wear, 361, chip='#9aa6b0', rust='#7a4a26'))

    def hang(self, doc):
        doc.add(chains(22, 46, 1, 12))
        d = self.fish_d(0.9, 34, 28)
        doc.add(P(d, fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
        doc.add(P(d, fill=self.c1))
        doc.add(P(self.fish_d(0.82, 34, 28), fill='none', stroke=self.c2, stroke_width=0.8))
        doc.add(C(10, 25, 1.8, fill=self.c2))
        doc.add(T('FRESH', 'black', 5.6, 30, 28, fill=self.c2, track=0.6))
        doc.add(T('FISH', 'black', 4.4, 30, 34, fill=self.acc, track=0.8))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#f7f8f8'))
        for i in range(4):
            doc.add(P(wave_d(0, W, 168 + i * 14, 5, 90 + i * 10, 240), fill=self.c1 if i % 2 == 0 else '#3a6a94', opacity=0.9))
        doc.add(mark(doc, self, 600, 84, 120))
        doc.add(T('PIER 7', 'black', 56, 40, 80, fill=self.acc, anchor='start'))
        doc.add(T('FISH MARKET', 'georgia-b', 34, 40, 124, fill=self.c1, anchor='start', track=3, maxw=480))
        doc.add(T('Off the boat this morning, on your plate tonight.', 'georgia-i', 12, 42, 150, fill=self.c1, anchor='start'))
        doc.add(T('REFRIGERATED  -  KEEP BELOW 4°C', 'arial-b', 7, 680, 228, fill='#ffffff', anchor='end', track=1))
        doc.add(wear(W, H, self.wear, 362, chip='#b8c4cc', rust='#7a4a26', scale=1.4))


# ---------------------------------------------------------------- 37 KWIK SCREEN PHONE REPAIR
class KwikScreen(Brand):
    id, name, kind, era = 'kwik-screen', 'Kwik Screen Phone Repair', 'phone repair kiosk', '2014, home-made'
    where = 'Narrow phone-repair shop squeezed between bigger shops; a tiny van.'
    c1, c2, acc = '#1565ff', '#ffffff', '#ffd400'
    wear = 0
    notes = 'Low-budget 2010s: a phone with a sticking plaster, bold italic Arial, every service listed, a starburst sticker.'
    logo_box = (230, 100)
    hang_box = (56, 50)
    hang_real = (0.5, 0.4)

    def phone(self, col, screen):
        g = G()
        g.add(P(rrect_d(-22, -40, 44, 80, 8), fill=col))
        g.add(R(-18, -32, 36, 62, fill=screen))
        for d in ('M-10 -28L-2 -12L-12 0L-4 14', 'M-2 -12L10 -6L14 8', 'M-12 0L-18 4', 'M10 -6L18 -16'):
            g.add(P(d, fill='none', stroke='#5a6a7a', stroke_width=1.2))
        g.add(C(0, 35, 2.4, fill=screen))
        g.add(G(P(rrect_d(-26, -7, 52, 14, 5), fill='#e8b88a'), R(-8, -6, 16, 12, fill='#d49a6a'),
                *[C(x, y, 0.8, fill='#b07a4a') for x in (-20, -16, 16, 20) for y in (-3, 3)], transform='rotate(-30)'))
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 48, fill=self.acc))
        g.add(G(self.phone(self.c1, '#dfe9ff'), transform='scale(0.95)'))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 4, 230, 92, 8), fill=self.c1))
        doc.add(mark(doc, self, 46, 50, 78))
        doc.add(fx(doc, 'KWIK SCREEN', 'arial-bi', 22, 90, 50, fill=self.c2, anchor='start', shadow=(1.6, 1.6, '#0a2a80'), maxw=132))
        doc.add(T('PHONE REPAIR', 'arial-bi', 11, 91, 70, fill=self.acc, anchor='start', maxw=130))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(mark(doc, self, 46, 45, 70))
        doc.add(fx(doc, 'KWIK SCREEN', 'arial-bi', 32, 92, 46, fill=self.c2, anchor='start', outline=(1.4, '#0a2a80'), shadow=(2.4, 2.4, '#0a2a80')))
        doc.add(T('PHONE - TABLET - LAPTOP REPAIR - UNLOCKING - CASES', 'arial-bi', 8.6, 94, 66, fill=self.acc, anchor='start', maxw=360))
        doc.add(T('WHILE U WAIT!!', 'arial-bi', 8.6, 94, 80, fill=self.c2, anchor='start'))
        doc.add(starburst(530, 45, 40, 32, 16, fill=self.acc))
        doc.add(T('CRACKED', 'arial-bi', 8, 530, 38, fill='#d01818'))
        doc.add(T('SCREEN?', 'arial-bi', 8, 530, 49, fill='#d01818'))
        doc.add(T('FROM $29', 'arial-bi', 6, 530, 59, fill=self.c1))
        doc.add(R(0, 0, W, 2, fill='#ffffff', opacity=0.35))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'rect', 48, 32, self.acc, edge=self.c1, edge_w=1.4, chain_col='#666', top=14)
        doc.add(out)
        doc.add(T('WE FIX', 'arial-bi', 6, x + w / 2, y + 11, fill=self.c1))
        doc.add(T('CRACKED', 'arial-bi', 6.6, x + w / 2, y + 20, fill='#d01818'))
        doc.add(T('SCREENS', 'arial-bi', 6, x + w / 2, y + 28, fill=self.c1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill='#ffffff'))
        doc.add(R(0, 150, W, 90, fill=self.c1))
        doc.add(P(poly([(500, 0), (W, 0), (W, 150), (420, 150)]), fill=self.c1))
        doc.add(mark(doc, self, 600, 76, 110))
        doc.add(fx(doc, 'KWIK SCREEN', 'arial-bi', 50, 36, 90, fill=self.c1, anchor='start', shadow=(3, 3, '#0a2a80'), maxw=400))
        doc.add(T('PHONE REPAIR', 'arial-bi', 24, 38, 126, fill='#d01818', anchor='start'))
        doc.add(T('MOBILE SERVICE - WE COME 2 U - ALL MAKES - CHEAP', 'arial-bi', 14, 36, 182, fill=self.acc, anchor='start', maxw=630))
        doc.add(T('CALL OR TEXT 07700 KWIK FIX', 'arial-bi', 14, 36, 210, fill=self.c2, anchor='start'))
        doc.add(T('No data looked at. Promise.', 'arial-i', 6, 680, 232, fill='#c8d8ff', anchor='end'))


# ---------------------------------------------------------------- 38 LA LUMBRE TAQUERIA
class LaLumbre(Brand):
    id, name, kind, era = 'la-lumbre', 'La Lumbre Taqueria', 'taqueria and taco truck', '1996, hand-painted'
    where = 'Taqueria near the port gate and its taco truck at night markets.'
    c1, c2, acc = '#f7c531', '#c8302c', '#2d8a4e'
    wear = 2
    notes = 'Hand-painted 90s: a three-tongue flame, outlined Georgia capitals, a row of paper pennants.'
    logo_box = (110, 110)
    hang_box = (56, 64)
    hang_real = (0.5, 0.55)

    def flame(self, s=1.0):
        g = G(transform='scale(%s)' % s if s != 1 else None)
        g.add(P('M0 30C-22 30 -28 10 -16 -6C-14 6 -8 8 -6 4C-10 -14 0 -26 4 -38C6 -24 16 -18 16 -6C20 -10 22 -14 22 -20C30 -6 26 30 0 30Z', fill=self.c2))
        g.add(P('M0 30C-12 30 -16 18 -8 8C-6 14 -2 14 0 10C-2 0 4 -8 6 -16C10 -4 16 4 12 18C10 26 6 30 0 30Z', fill='#f08a24'))
        g.add(P('M0 30C-6 30 -7 22 -3 18C0 22 3 18 4 14C8 22 6 30 0 30Z', fill=self.c1))
        return g

    def pennants(self, x0, x1, y, size, n):
        out = [line(x0, y, x1, y, stroke='#222', w=0.6)]
        cols = (self.c2, self.acc, '#2a8ad0', '#f08a24', '#d04aa0')
        step = (x1 - x0) / n
        for i in range(n):
            x = x0 + i * step + step * 0.1
            out.append(P(poly([(x, y), (x + step * 0.8, y), (x + step * 0.4, y + size)]), fill=cols[i % len(cols)]))
        return out

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 49, fill=self.c1))
        g.add(C(0, 0, 45, fill='none', stroke=self.c2, stroke_width=2))
        g.add(G(self.flame(0.95), transform='translate(0 -4)'))
        g.add(T('LA LUMBRE', 'georgia-b', 8, 0, 0, fill=self.acc, arc=(0, 0, -38), track=1.4))
        return g

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(self.pennants(0, W, 3, 10, 30))
        doc.add(mark(doc, self, 50, 50, 66), mark(doc, self, W - 50, 50, 66))
        doc.add(fx(doc, 'LA LUMBRE', 'georgia-b', 36, W / 2, 64, fill=self.c2, track=3, outline=(1.8, '#1a1a1a'), shadow=(3, 3, self.acc)))
        doc.add(T('TACOS  -  BURRITOS  -  AGUAS FRESCAS', 'georgia-b', 7, W / 2, 81, fill='#1a1a1a', track=1.6))
        doc.add(wear(W, H, self.wear, 381, chip='#fff2c0', rust='#7a4a26'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 48, 46, self.acc, edge=self.c1, edge_w=1.4, top=14)
        doc.add(out)
        doc.add(G(self.flame(0.5), transform='translate(%s %s)' % (f1(x + w / 2), f1(y + 18))))
        doc.add(T('TACOS', 'georgia-b', 6, x + w / 2, y + 41, fill=self.c1, track=1))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(self.pennants(0, W, 4, 16, 28))
        doc.add(R(0, 182, W, 12, fill=self.c2), R(0, 196, W, 12, fill=self.acc))
        doc.add(R(0, 208, W, 32, fill='#2a2a2a'))
        doc.add(mark(doc, self, 96, 104, 130))
        doc.add(fx(doc, 'LA LUMBRE', 'georgia-b', 54, 410, 108, fill=self.c2, track=5, outline=(2.6, '#1a1a1a'), shadow=(4, 4, self.acc), maxw=440))
        doc.add(T('TAQUERIA', 'georgia-b', 20, 410, 142, fill=self.acc, track=8))
        doc.add(T('AL PASTOR  -  CARNITAS  -  POLLO  -  NOPALES  -  HORCHATA', 'georgia-b', 8, 410, 168, fill='#1a1a1a', track=1.6))
        doc.add(T('ORDER HERE', 'arial-b', 6.6, 640, 226, fill=self.c1, track=2))
        doc.add(wear(W, H, self.wear, 382, chip='#fff2c0', rust='#7a4a26', scale=1.4))


# ---------------------------------------------------------------- 39 ASHFORD HERALD
class AshfordHerald(Brand):
    id, name, kind, era = 'ashford-herald', 'Ashford Herald', 'daily newspaper', 'masthead 1958, vans 1960s style'
    where = 'Newspaper offices and print works; delivery vans; newsagent signs. (Front pages are agent 2\'s.)'
    c1, c2, acc = '#111111', '#efeae0', '#b5221c'
    wear = 1
    notes = 'Old-school daily: a lighthouse roundel between the words of a Georgia masthead, red rules.'
    logo_box = (280, 100)
    hang_box = (40, 76)
    hang_real = (0.4, 0.75)

    def lighthouse(self, col, bg, beam):
        g = G()
        g.add(P(poly([(-26, -30), (-4, -24), (-4, -20), (-26, -14)]), fill=beam, opacity=0.9))
        g.add(P(poly([(26, -30), (4, -24), (4, -20), (26, -14)]), fill=beam, opacity=0.9))
        g.add(P(poly([(-7, 26), (7, 26), (4.5, -14), (-4.5, -14)]), fill=col))
        g.add(R(-5, -24, 10, 9, fill=beam))
        g.add(P(poly([(-7, -24), (0, -32), (7, -24)]), fill=col))
        g.add(R(-8, -15, 16, 2.4, fill=col))
        for y in (-4, 8):
            g.add(R(-6, y, 12, 4, fill=bg))
        g.add(P(wave_d(-30, 30, 30, 2, 12), fill='none', stroke=col, stroke_width=2))
        return g

    def mark(self, doc):
        g = G()
        g.add(C(0, 0, 48, fill=self.c2))
        g.add(C(0, 0, 48, fill='none', stroke=self.c1, stroke_width=2.4))
        g.add(C(0, 0, 43, fill='none', stroke=self.c1, stroke_width=0.8))
        g.add(G(self.lighthouse(self.c1, self.c2, self.acc), transform='translate(0 2) scale(1.05)'))
        return g

    def logo(self, doc):
        doc.add(R(0, 0, 280, 100, fill=self.c2))
        doc.add(R(0, 10, 280, 1.2, fill=self.c1), R(0, 88, 280, 1.2, fill=self.c1), R(0, 91, 280, 3, fill=self.acc))
        doc.add(mark(doc, self, 44, 50, 64))
        doc.add(T('The Ashford', 'georgia-b', 15, 84, 40, fill=self.c1, anchor='start', maxw=188))
        doc.add(T('Herald', 'georgia-b', 26, 84, 75, fill=self.c1, anchor='start', maxw=188))
        doc.add(T('EVERY MORNING SINCE 1958', 'georgia', 4.2, 274, 84, fill=self.acc, anchor='end', track=1.2))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, H - 8, W, 3, fill=self.acc))
        doc.add(mark(doc, self, 52, 42, 64))
        doc.add(T('THE ASHFORD HERALD', 'georgia-b', 34, 96, 57, fill=self.c2, anchor='start', track=3, maxw=380 - 30))
        doc.add(T('NEWS', 'georgia-b', 8, 586, 32, fill=self.c2, anchor='end', track=2))
        doc.add(T('CLASSIFIEDS', 'georgia-b', 8, 586, 46, fill=self.c2, anchor='end', track=2))
        doc.add(T('PRINT WORKS', 'georgia-b', 8, 586, 60, fill=self.acc, anchor='end', track=2))
        doc.add(wear(W, H, self.wear, 391, chip='#555'))

    def hang(self, doc):
        # newsagent's enamel blade: HERALD SOLD HERE
        doc.add(R(0, 6, 4, 2, fill='#333'), R(0, 68, 4, 2, fill='#333'))
        doc.add(R(4.8, 3.2, 32, 70, fill='#000', opacity=0.25))
        doc.add(P(board_d('notch', 4, 2, 32, 70), fill=self.acc))
        doc.add(P(board_d('notch', 6.5, 4.5, 27, 65), fill='none', stroke=self.c2, stroke_width=0.8))
        doc.add(mark(doc, self, 20, 18, 18))
        doc.add(T('HERALD', 'georgia-b', 5.4, 20, 38, fill=self.c2, track=0.6, maxw=26))
        doc.add(T('SOLD', 'georgia-b', 5.4, 20, 50, fill=self.c2, track=1))
        doc.add(T('HERE', 'georgia-b', 5.4, 20, 61, fill=self.c2, track=1))
        doc.add(wear(30, 66, 1, 393, chip='#efeae0'))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.acc))
        doc.add(R(0, 0, W, 112, fill=self.c2))
        doc.add(R(0, 112, W, 4, fill=self.c1))
        doc.add(T('The Ashford', 'georgia-b', 32, 300, 82, fill=self.c1, anchor='end', maxw=270))
        doc.add(mark(doc, self, 350, 58, 88))
        doc.add(T('Herald', 'georgia-b', 32, 400, 82, fill=self.c1, anchor='start'))
        doc.add(T('Every morning, rain or shine. Mostly shine.', 'georgia-i', 16, W / 2, 160, fill=self.c2))
        doc.add(T('DELIVERIES  -  CIRCULATION DEPT.  -  ASH 3-1958', 'georgia-b', 8, W / 2, 196, fill=self.c2, track=2))
        doc.add(T('VAN 7', 'georgia-b', 6, 680, 230, fill=self.c2, anchor='end'))
        doc.add(wear(W, H, self.wear, 392, chip='#e8c8c0'))


# ---------------------------------------------------------------- 40 LAST CHANCE LIQUOR
class LastChance(Brand):
    id, name, kind, era = 'last-chance-liquor', 'Last Chance Liquor', 'liquor store', '1982 neon on the highway'
    where = 'Liquor store at the last junction on the desert highway before the long empty stretch.'
    c1, c2, acc = '#1c1c1c', '#ff3b30', '#ffd23f'
    wear = 2
    notes = 'Roadside 80s: a bent neon arrow with chasing bulbs, monoline neon capitals, a sign that has seen things.'
    logo_box = (220, 100)
    hang_box = (56, 44)
    hang_real = (0.5, 0.35)

    def arrow_d(self, x, y, s):
        pts = [(x - 40 * s, y - 10 * s), (x + 14 * s, y - 10 * s), (x + 14 * s, y - 22 * s), (x + 40 * s, y), (x + 14 * s, y + 22 * s),
               (x + 14 * s, y + 10 * s), (x - 40 * s, y + 10 * s)]
        return poly(pts)

    def mark(self, doc):
        g = G()
        g.add(P(rrect_d(-48, -40, 96, 80, 8), fill=self.c1))
        g.add(neon_use(doc, self.arrow_d(2, 4, 1.05), self.acc, 2.4))
        g.add(neon_text(doc, 'LAST', 10, -6, -18, self.c2, w=1.6, track=1))
        g.add(neon_text(doc, 'CHANCE', 9, -4, 8, self.c2, w=1.4, track=0.5))
        return g

    def logo(self, doc):
        doc.add(P(rrect_d(0, 0, 220, 100, 8), fill=self.c1))
        doc.add(mark(doc, self, 50, 50, 84))
        doc.add(neon_text(doc, 'LAST CHANCE', 14, 98, 46, self.c2, w=2.0, anchor='start', maxw=114))
        doc.add(neon_text(doc, 'LIQUOR', 13, 100, 72, self.acc, w=1.8, anchor='start', track=3))

    def sign(self, doc):
        W, H = SIGN_W, SIGN_H
        doc.add(R(0, 0, W, H, fill='#0d0d0d'))
        doc.add(R(3, 3, W - 6, H - 6, fill=self.c1))
        doc.add(neon_use(doc, self.arrow_d(500, 45, 1.75), self.acc, 2.4))
        doc.add(bulbs(442, 45, 520, 45, 8, 1.6))
        doc.add(neon_text(doc, 'LAST CHANCE', 30, 30, 50, self.c2, w=3.2, anchor='start', track=2, maxw=370))
        doc.add(neon_text(doc, 'LIQUOR', 12, 30, 76, self.acc, w=1.6, anchor='start', track=4))
        doc.add(T('COLD BEER - ICE - SMOKES - NEXT STORE 60 MILES', 'arial-b', 5.6, 400, 76, fill='#9a9a9a', anchor='end', maxw=240))
        doc.add(wear(W, H, self.wear, 401, chip='#4a4a4a', rust='#6a3a1a'))

    def hang(self, doc):
        out, (x, y, w, h) = hanging(doc, 'round', 48, 26, '#111', edge='#333', edge_w=1, chain_col='#333', top=14)
        doc.add(out)
        doc.add(neon_text(doc, 'ICE', 8, x + 12, y + 17, '#6ad8ff', w=1.2, track=0.4))
        doc.add(neon_text(doc, 'OPEN', 5, x + 35, y + 16, self.c2, w=0.9, track=0.2, maxw=17))

    def van(self, doc):
        W, H = VAN_W, VAN_H
        doc.add(R(0, 0, W, H, fill=self.c1))
        doc.add(R(0, 0, W, H, fill=grad(doc, [(0, '#2a1a12', 0.0), (1, '#5a1a10', 0.6)])))
        doc.add(neon_use(doc, self.arrow_d(580, 100, 2.6), self.acc, 4))
        doc.add(bulbs(494, 100, 610, 100, 8, 2.6))
        doc.add(neon_text(doc, 'LAST CHANCE', 50, 36, 96, self.c2, w=4.8, anchor='start', track=3, maxw=420 - 40))
        doc.add(neon_text(doc, 'LIQUOR', 24, 40, 140, self.acc, w=2.8, anchor='start', track=8))
        doc.add(T('LAST STOP BEFORE 60 MILES OF NOTHING', 'arial-b', 11, 40, 196, fill='#d8d0c8', anchor='start', track=1.6))
        doc.add(T('WE CHECK ID. EVEN YOURS, CARL.', 'arial-b', 6, 680, 226, fill='#8a8078', anchor='end'))
        doc.add(wear(W, H, self.wear, 402, chip='#3a3a3a', rust='#6a3a1a', scale=1.4))


BRANDS = [Tallow(), Dustbowl(), Graywater(), Pier7(), KwikScreen(), LaLumbre(), AshfordHerald(), LastChance()]
