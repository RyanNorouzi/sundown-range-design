"""Billboards 11-20."""
import math, random
from lib import Canvas, measure
from billboards_a import W, H, KIND, seams, bands


def bb11():
    c = Canvas(W, H, '#f4d000')
    for i in range(-10, 70):
        c.poly([(i * 40, 0), (i * 40 + 20, 0), (i * 40 - 20, 40), (i * 40 - 40, 40)], '#111111')
        c.poly([(i * 40, 360), (i * 40 + 20, 360), (i * 40 - 20, 400), (i * 40 - 40, 400)], '#111111')
    c.text(50, 178, 'CALL HOLLIS.', 150, '#111111', 'Impact', ls=2, maxw=720)
    c.rect(800, 64, 360, 150, '#111111', rx=10)
    c.text(980, 120, 'OPEN 24 HOURS', 26, '#f4d000', 'Arial Black', anchor='middle', ls=2)
    c.text(980, 190, '555-0177', 66, '#ffffff', 'Arial Black', anchor='middle', maxw=330)
    c.text(52, 250, 'HOLLIS & DAUGHTER BAIL BONDS', 40, '#111111', 'Arial Black', maxw=1100)
    c.text(52, 296, 'Across the road from Sundown County Court  ·  Se habla español  ·  Cash, card or collateral', 20, '#111111', 'Arial', bold=True, maxw=1100)
    c.text(52, 336, 'We’ve never met a judge we couldn’t wait out.', 13, '#3a3300', 'Arial')
    seams(c)
    c.save('billboard-11-hollis-bail-bonds', KIND, 'Highway near Sundown County Prison and on the city edge',
           (12, 4), 'Hazard-stripe yellow and black. Hollis already appears in the game (CALL HOLLIS.).')


def gavel(c, x, y, s, col):
    c.rect(x - 70 * s, y - 24 * s, 140 * s, 48 * s, col, rx=10 * s, rot=(-30, x, y))
    c.rect(x - 80 * s, y - 30 * s, 16 * s, 60 * s, col, rx=4 * s, rot=(-30, x, y))
    c.rect(x + 64 * s, y - 30 * s, 16 * s, 60 * s, col, rx=4 * s, rot=(-30, x, y))
    c.rect(x - 6 * s, y, 12 * s, 170 * s, col, rx=5 * s, rot=(-30, x, y))
    c.rect(x - 90 * s, y + 150 * s, 180 * s, 28 * s, col, rx=6 * s)


def bb12():
    c = Canvas(W, H, '#14243f')
    c.rect(0, 300, W, 100, '#c9a045')
    gavel(c, 1010, 120, 0.95, '#c9a045')
    c.text(50, 108, 'HURT?', 90, '#ffffff', 'Arial Black')
    c.text(50 + measure('HURT? ', 90, 'Arial Black'), 108, 'HIT?', 90, '#c9a045', 'Arial Black')
    c.text(50, 210, 'HASSLED?', 90, '#ffffff', 'Arial Black')
    c.text(52, 270, 'Dana Prewitt, Attorney at Law', 34, '#ffffff', 'Georgia', italic=True)
    c.text(50, 365, '555-0123', 64, '#14243f', 'Arial Black')
    c.text(400, 345, 'No win, no fee. Some win, some fee.', 24, '#14243f', 'Arial', bold=True)
    c.text(400, 375, 'Copper Street, above the noodle bar', 18, '#14243f', 'Arial')
    c.text(1180, 390, 'Not your lawyer until the cheque clears.', 11, '#3c3018', 'Arial', anchor='end')
    seams(c, col='#ffffff')
    c.save('billboard-12-prewitt-attorney', KIND, 'City avenue, opposite a hospital or police building if there is one',
           (12, 4), 'Navy and brass. Classic injury-lawyer layout without a portrait.')


def bb13():
    c = Canvas(W, H)
    bands(c, ['#f4a3a0', '#f6b3a4', '#f8c3aa', '#f9d2b2', '#fadfbc'], 0, 300)
    c.rect(0, 300, W, 100, '#5d8f9a')
    for i in range(840, W, 60):
        c.ellipse(i + 30, 322 + (i % 120) / 5, 22, 3, '#a9d3d8')
        c.ellipse(i + 2, 372 - (i % 120) / 6, 18, 2.5, '#a9d3d8')
    # motel sign arrow with bulbs
    c.poly([(780, 60), (1140, 60), (1180, 120), (1140, 180), (780, 180)], '#8c2d3c')
    for k in range(18):
        c.circle(796 + k * 20, 74, 4.5, '#fff6c4')
        c.circle(796 + k * 20, 166, 4.5, '#fff6c4')
    c.text(960, 140, 'MOTEL', 62, '#fff6c4', 'Arial Black', anchor='middle', ls=8)
    c.rect(950, 180, 20, 120, '#4a2a2a')
    c.text(50, 92, 'Dusty Rose Motel', 64, '#8c2d3c', 'Georgia', bold=True, italic=True)
    c.text(50, 190, 'AIR CON THAT', 74, '#2f2a3a', 'Arial Black')
    c.text(50, 270, 'ACTUALLY WORKS.', 74, '#2f2a3a', 'Arial Black', maxw=700)
    c.text(50, 345, 'COYOTE WELLS  ·  POOL  ·  COLOR TV  ·  2 MILES', 28, '#ffffff', 'Arial', bold=True, ls=2)
    c.text(50, 382, 'Pool open whenever it has water in it.', 13, '#e6f2f2', 'Arial')
    seams(c)
    c.save('billboard-13-dusty-rose-motel', KIND, 'Desert highway on the approach to Coyote Wells',
           (12, 4), 'Pastel 1960s roadside motel ad; bulb-lit arrow, swimming-pool foot band.')


def bb14():
    c = Canvas(W, H, '#a8281f')
    for i in range(0, W, 50):
        for j in range(0, H, 50):
            if (i // 50 + j // 50) % 2 == 0:
                c.rect(i, j, 50, 50, '#b8342a')
    # slice of pie
    px, py = 960, 220
    c.poly([(px - 170, py + 60), (px + 170, py + 60), (px + 170, py + 110), (px - 170, py + 110)], '#d7a258')
    c.poly([(px - 170, py + 60), (px + 170, py + 60), (px + 20, py - 120)], '#7a2340')
    c.poly([(px - 170, py + 60), (px + 20, py - 120), (px + 10, py - 135), (px - 190, py + 45)], '#e9be72')
    c.poly([(px + 170, py + 60), (px + 20, py - 120), (px + 30, py - 135), (px + 190, py + 50)], '#e9be72')
    for k in range(5):
        c.circle(px - 90 + k * 45, py + 30 - (k % 2) * 30, 10, '#a83255')
    c.ellipse(px, py + 128, 220, 22, '#ffffff', op=0.9)
    c.rect(40, 40, 700, 320, '#fff7e8', rx=16)
    c.text(390, 115, 'LAST PIE', 88, '#a8281f', 'Arial Black', anchor='middle')
    c.text(390, 200, 'FOR 62 MILES.', 70, '#2b1a12', 'Arial Black', anchor='middle', maxw=640)
    c.text(390, 260, 'REDROCK DINER  ·  EXIT NOW', 34, '#a8281f', 'Arial', bold=True, anchor='middle', ls=2)
    c.text(390, 300, 'Pie of the day, coffee all day, breakfast all night', 20, '#2b1a12', 'Georgia', italic=True, anchor='middle')
    c.text(390, 340, 'After that, the pie situation is your problem.', 12, '#7a5a48', 'Arial', anchor='middle')
    seams(c)
    c.save('billboard-14-redrock-diner', KIND, 'Highway, a few hundred metres before the diner or a bar',
           (12, 4), 'Gingham red, cream panel, cherry pie slice. Redrock Diner is a name already in the game.')


def columns(c, x, y, s, col, bg):
    c.poly([(x - 190 * s, y - 150 * s), (x, y - 230 * s), (x + 190 * s, y - 150 * s)], col)
    c.rect(x - 180 * s, y - 145 * s, 360 * s, 18 * s, col)
    for k in range(5):
        cx = x - 140 * s + k * 70 * s
        c.rect(cx - 16 * s, y - 120 * s, 32 * s, 190 * s, col)
        for f in range(3):
            c.rect(cx - 10 * s + f * 8 * s, y - 112 * s, 3 * s, 172 * s, bg, op=0.5)
    c.rect(x - 200 * s, y + 70 * s, 400 * s, 20 * s, col)
    c.circle(x, y - 172 * s, 14 * s, bg)


def bb15():
    c = Canvas(W, H, '#0f3b2e')
    c.rect(0, 0, W, 10, '#d8c27a'); c.rect(0, 390, W, 10, '#d8c27a')
    columns(c, 1000, 260, 0.95, '#d8c27a', '#0f3b2e')
    c.text(50, 70, 'ASHFORD SAVINGS & TRUST', 28, '#d8c27a', 'Georgia', bold=True, ls=4)
    c.rect(50, 86, 520, 2, '#d8c27a')
    c.text(50, 180, 'YOUR MONEY.', 82, '#ffffff', 'Georgia', bold=True)
    c.text(50, 270, 'RIGHT WHERE', 82, '#ffffff', 'Georgia', bold=True, maxw=720)
    c.text(50, 345, 'YOU LEFT IT.', 64, '#d8c27a', 'Georgia', bold=True, maxw=720)
    c.text(1180, 380, 'Vault inspected weekly. Please ignore the drill marks.', 11, '#a6b8a8', 'Arial', anchor='end')
    seams(c, col='#ffffff')
    c.save('billboard-15-savings-and-trust', KIND, 'City avenue near the bank',
           (12, 4), 'Bank green and gold with a temple front. Small print nods at the bank job.')


def bottle(c, x, y, s, glass, label, cap):
    """Contour soda bottle: crown cap, long neck, waisted body."""
    c.rect(x - 13 * s, y - 252 * s, 26 * s, 14 * s, cap, rx=3 * s)
    prof = [(11, -238), (12, -200), (16, -175), (30, -150), (40, -125), (42, -100), (34, -78), (32, -60), (40, -40), (44, -18), (42, 0)]
    pts = [(x + px * s, y + py * s) for px, py in prof] + [(x - px * s, y + py * s) for px, py in reversed(prof)]
    c.poly(pts, glass)
    c.rect(x - 41 * s, y - 112 * s, 82 * s, 46 * s, label, rx=4 * s)
    c.rect(x - 41 * s, y - 112 * s, 82 * s, 6 * s, '#c43b2f')
    c.rect(x + 18 * s, y - 196 * s, 6 * s, 180 * s, '#ffffff', op=0.3)
    c.rect(x - 30 * s, y - 60 * s, 4 * s, 50 * s, '#ffffff', op=0.15)


def bb16():
    c = Canvas(W, H, '#20a39a')
    for i in range(14):
        a = math.radians(-90 + i * 360 / 14)
        a2 = math.radians(-90 + (i + 0.5) * 360 / 14)
        c.poly([(980, 210), (980 + 900 * math.cos(a), 210 + 900 * math.sin(a)), (980 + 900 * math.cos(a2), 210 + 900 * math.sin(a2))], '#24b3a8')
    bottle(c, 920, 380, 1.3, '#3f7f3a', '#f4e04d', '#c43b2f')
    bottle(c, 1060, 380, 1.15, '#3f7f3a', '#f4e04d', '#c43b2f')
    c.text(920, 268, 'MESA', 22, '#2c5a29', 'Arial Black', anchor='middle')
    c.text(920, 285, 'FIZZ', 14, '#2c5a29', 'Arial Black', anchor='middle', ls=3)
    c.text(1060, 281, 'MESA', 19, '#2c5a29', 'Arial Black', anchor='middle')
    c.text(1060, 296, 'FIZZ', 12, '#2c5a29', 'Arial Black', anchor='middle', ls=3)
    c.text(50, 130, 'MESA FIZZ', 120, '#f4e04d', 'Impact', ls=4, stroke='#0d4f4a', sw=8)
    c.text(52, 220, 'TASTES LIKE A DARE.', 60, '#ffffff', 'Impact', ls=2, maxw=700)
    c.text(52, 280, 'Cactus & lime soda  ·  ice cold at every Pronghorn Mart', 24, '#0d4f4a', 'Arial', bold=True, maxw=700)
    c.text(52, 380, 'Contains no actual cactus. We checked after the lawsuit.', 12, '#0d4f4a', 'Arial')
    seams(c)
    c.save('billboard-16-mesa-fizz', KIND, 'Anywhere; good near fuel stations and Pronghorn Mart',
           (12, 4), 'Sunburst teal, lemon wordmark with a dark outline, two bottles. Mesa Fizz and Pronghorn Mart are game names.')


def bb17():
    c = Canvas(W, H, '#ffffff')
    c.rect(0, 0, W, 120, '#1c3f8c')
    for k in range(9):
        c.star(60 + k * 40, 60, 14, '#ffffff')
    c.rect(0, 280, W, 120, '#c6232f')
    c.text(1150, 84, 'RE-ELECT', 60, '#ffffff', 'Arial Black', anchor='end', ls=6)
    c.text(50, 225, 'KEEP TURNBULL.', 110, '#1c3f8c', 'Arial Black', maxw=1100)
    c.text(600, 350, 'SHE FIXED THE POTHOLE.', 56, '#ffffff', 'Arial Black', anchor='middle', maxw=1100)
    c.text(600, 386, 'Mayor Gail Turnbull for Ashford City  ·  Vote November 3  ·  Paid for by Citizens Who Remember the Pothole', 12, '#ffd9dc', 'Arial', anchor='middle')
    seams(c)
    c.save('billboard-17-turnbull-reelect', KIND, 'City streets, and a few on the highway into town',
           (12, 4), 'Election poster red, white and blue. Pairs with the Herald front page story.')


def badge(c, cx, cy, r, col, dark):
    c.star(cx, cy, r, col, k=7, inner=0.62)
    for i in range(7):
        a = math.radians(-90 + i * 360 / 7)
        c.circle(cx + r * math.cos(a), cy + r * math.sin(a), r * 0.09, col)
    c.circle(cx, cy, r * 0.48, dark)
    c.circle(cx, cy, r * 0.40, col)
    c.star(cx, cy, r * 0.3, dark)
    c.text(cx, cy + r * 0.72, 'SHERIFF', r * 0.17, dark, 'Arial Black', anchor='middle')


def bb18():
    c = Canvas(W, H, '#1b1f24')
    c.poly([(800, 400), (900, 220), (950, 220), (1200, 340), (1200, 400)], '#2a2f36')
    for k in range(6):
        y0 = 210 + k * 32
        if 222 < y0 < 390:
            c.poly([(925 + k * 4, y0), (930 + k * 5, y0), (936 + k * 9, y0 + 16), (928 + k * 8, y0 + 16)], '#f2c230')
    badge(c, 1040, 130, 95, '#d8b25a', '#1b1f24')
    c.text(50, 140, 'DRIVE SOBER.', 96, '#ffffff', 'Arial Black', maxw=740)
    c.text(50, 250, 'THE DESERT IS PATIENT.', 96, '#f2c230', 'Arial Black', maxw=740)
    c.text(50, 310, 'A message from the Sundown County Sheriff’s Department', 24, '#c9ccd1', 'Arial', bold=True)
    c.text(50, 360, 'Next services: 90 miles. Next tow truck: also 90 miles.', 20, '#c9ccd1', 'Arial')
    seams(c, col='#ffffff')
    c.save('billboard-18-drive-sober', KIND, 'Open highway between bars, outside the city',
           (12, 4), 'Night palette, seven-point star badge, centre line running into the distance.')


def bb19():
    c = Canvas(W, H, '#f05a28')
    for k in range(9):
        c.circle(1020, 400, 60 + k * 50, 'none', stroke='#ffffff' if k % 2 else '#1b1b1b', sw=10, op=0.35)
    c.rect(950, 300, 140, 100, '#1b1b1b')
    c.rect(1016, 130, 8, 170, '#1b1b1b')
    for k in range(4):
        c.line(1020, 130 + k * 40, 990 - k * 8, 300, '#1b1b1b', 3)
        c.line(1020, 130 + k * 40, 1050 + k * 8, 300, '#1b1b1b', 3)
    c.text(50, 150, 'KSUN FM', 140, '#1b1b1b', 'Impact', ls=4)
    c.text(52, 230, 'THE ONLY THING ON FOR 200 MILES.', 44, '#ffffff', 'Impact', ls=2, maxw=820)
    c.text(52, 290, 'Classic rock for the long road', 30, '#1b1b1b', 'Georgia', italic=True)
    c.text(52, 360, 'Request line 555-0198. DJ Coyote takes requests, in theory.', 18, '#ffffff', 'Arial', bold=True)
    seams(c)
    c.save('billboard-19-ksun-fm', KIND, 'Desert highway, far from the city',
           (12, 4), 'Hot orange with a lattice mast and broadcast rings. KSUN FM and DJ Coyote are game names.')


def bb20():
    c = Canvas(W, H, '#151515')
    r = random.Random(20)
    for k in range(7):
        col = ['#d6312b', '#f0b429', '#2f86c6', '#3fae5a', '#9b4dca', '#ffffff', '#ff7a1a'][k]
        x = 760 + k * 62
        c.rect(x, 40, 50, 300, col)
        c.poly([(x, 340), (x + 50, 340), (x + 50, 350 + r.uniform(5, 40)), (x + 25, 345 + r.uniform(5, 30)), (x, 350 + r.uniform(5, 40))], col)
    c.text(50, 116, 'NEW COLOUR.', 92, '#ffffff', 'Impact', ls=3)
    c.text(50, 214, 'NEW PLATES.', 92, '#f0b429', 'Impact', ls=3)
    c.text(50, 312, 'NO QUESTIONS.', 92, '#d6312b', 'Impact', ls=3)
    c.text(52, 360, 'JACKAL CUSTOMS  ·  Paint, body and “restoration”', 24, '#ffffff', 'Arial', bold=True, maxw=680)
    c.text(52, 388, 'Cash preferred. Paperwork optional. Ask for Teo.', 12, '#8c8c8c', 'Arial')
    seams(c, col='#ffffff')
    c.save('billboard-20-jackal-customs', KIND, 'Back streets near the port; the chop shop',
           (12, 4), 'Black with drip-edged paint swatches. Openly shady: Jackal Customs is the game’s chop shop.')


ALL = [bb11, bb12, bb13, bb14, bb15, bb16, bb17, bb18, bb19, bb20]
