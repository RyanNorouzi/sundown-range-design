"""Billboards 1-10. 12 x 4 m faces, viewBox 1200 x 400 (1 unit = 1 cm)."""
import math, random
from lib import Canvas, port_logo, measure

W, H = 1200, 400
KIND = 'billboard 12 x 4 m'


def seams(c, n=6, col='#000000'):
    """Paper billboards go up in vertical sheets: faint seams and a slight lift at one corner."""
    for i in range(1, n):
        c.line(W * i / n, 0, W * i / n, H, col, 0.8, op=0.10)
    c.line(0, H / 2, W, H / 2, col, 0.6, op=0.06)


def bands(c, cols, y0=0, y1=H, x0=0, x1=W):
    h = (y1 - y0) / len(cols)
    for i, col in enumerate(cols):
        c.rect(x0, y0 + i * h, x1 - x0, h + 0.6, col)


def bb01():
    c = Canvas(W, H)
    bands(c, ['#1d2440', '#2a2f52', '#3d3a5e', '#5c4566', '#8a5466', '#b86a5c', '#de8f57', '#f0b35e'])
    # sea line and city
    c.rect(0, 340, W, 60, '#14182c')
    r = random.Random(4)
    x = 0
    while x < W:
        bw = r.uniform(24, 60); bh = r.uniform(25, 95)
        c.rect(x, 340 - bh, bw, bh + 2, '#191d33')
        x += bw + r.uniform(-4, 6)
    # the tower: slim, stepped crown, lit penthouse
    tx = 905
    c.poly([(tx - 52, 400), (tx - 52, 92), (tx - 38, 78), (tx - 38, 52), (tx - 12, 30), (tx - 8, 6), (tx - 4, 30),
            (tx + 22, 52), (tx + 22, 78), (tx + 36, 92), (tx + 36, 400)], '#0f1222')
    for row in range(12):
        for col in range(5):
            yy = 104 + row * 21
            on = r.random() < 0.35
            c.rect(tx - 44 + col * 16, yy, 9, 12, '#f3c46a' if on else '#262b45')
    c.rect(tx - 34, 60, 52, 14, '#ffe2a0')   # penthouse glow
    c.circle(tx - 8, 6, 3, '#ff5a4a')       # aircraft light
    c.text(60, 150, 'LIVE ABOVE', 92, '#ffffff', 'Georgia', ls=4)
    c.text(60, 245, 'IT ALL.', 92, '#ffffff', 'Georgia', ls=4)
    c.rect(62, 270, 300, 3, '#f0b35e')
    c.text(62, 306, 'HALCYON TOWER', 30, '#f6e7c8', 'Arial', bold=True, ls=9)
    c.text(62, 336, 'Penthouse residences from $4.2 million', 20, '#f6e7c8', 'Georgia', italic=True)
    c.text(62, 383, 'Lifts serviced quarterly. Views not guaranteed during sandstorms.', 10, '#c9b8a8', 'Arial')
    c.text(1180, 386, 'A MERIDIAN GROUP DEVELOPMENT', 11, '#c9b8a8', 'Arial', bold=True, anchor='end', ls=2)
    seams(c)
    c.save('billboard-01-halcyon-tower', KIND, 'City avenue, facing traffic into Ashford City; also near the penthouse',
           (12, 4), 'Dusk skyline in flat screen-print bands. The player wakes in this tower.')


def cab(c, x, y, s, body='#d9873d', dark='#1a1410'):
    """Side view of a boxy sedan taxi, origin at front-bottom of the wheels."""
    P = lambda pts: [(x + px * s, y + py * s) for px, py in pts]
    c.poly(P([(0, -18), (4, -34), (40, -38), (62, -62), (128, -62), (150, -38), (196, -34), (200, -18), (196, -6), (4, -6)]), body)
    c.poly(P([(68, -58), (96, -58), (96, -38), (52, -38)]), '#2b3a44')
    c.poly(P([(100, -58), (126, -58), (144, -38), (100, -38)]), '#2b3a44')
    c.rect(x + 86 * s, y - 72 * s, 30 * s, 10 * s, '#f6e7c8', rx=2 * s)
    c.text(x + 101 * s, y - 64 * s, 'CAB', 8 * s, dark, 'Arial Black', anchor='middle')
    for i in range(8):
        c.rect(x + (20 + i * 20) * s, y - 26 * s, 10 * s, 5 * s, dark)
        c.rect(x + (30 + i * 20) * s, y - 21 * s, 10 * s, 5 * s, dark)
    for wx in (40, 160):
        c.circle(x + wx * s, y - 6 * s, 17 * s, dark)
        c.circle(x + wx * s, y - 6 * s, 8 * s, '#8c8c8c')
    c.rect(x + 192 * s, y - 30 * s, 8 * s, 6 * s, '#fff4c2')
    c.rect(x + 0 * s, y - 30 * s, 5 * s, 6 * s, '#c0302a')


def bb02():
    c = Canvas(W, H, '#b8632f')
    c.rect(0, 0, W, 34, '#1a1410')
    for i in range(0, W, 34):
        c.rect(i, 0 if (i // 34) % 2 else 17, 17, 17, '#f6e7c8')
        c.rect(i + 17, 17 if (i // 34) % 2 else 0, 17, 17, '#f6e7c8')
    c.rect(0, 366, W, 34, '#1a1410')
    c.text(48, 168, 'WE KNOW', 128, '#f6e7c8', 'Impact', ls=2)
    c.text(48, 300, 'A SHORTCUT.', 128, '#1a1410', 'Impact', ls=2)
    cab(c, 720, 330, 2.2)
    c.text(48, 390, 'COPPER CAB  ·  555-0142  ·  Ashford City’s oldest taxi firm', 20, '#f6e7c8', 'Arial', bold=True)
    c.text(1180, 390, 'Shortcut may be longer than the usual route.', 11, '#d8b79a', 'Arial', anchor='end')
    seams(c)
    c.save('billboard-02-copper-cab', KIND, 'City avenue and highway into the city',
           (12, 4), 'Copper ground, checker bands. The cab is generic (not the agent-1 livery).')


def parcel(c, x, y, s):
    c.poly([(x, y), (x + 150 * s, y - 40 * s), (x + 260 * s, y), (x + 110 * s, y + 40 * s)], '#d9b27a')
    c.poly([(x, y), (x + 110 * s, y + 40 * s), (x + 110 * s, y + 190 * s), (x, y + 150 * s)], '#b88a52')
    c.poly([(x + 110 * s, y + 40 * s), (x + 260 * s, y), (x + 260 * s, y + 150 * s), (x + 110 * s, y + 190 * s)], '#c99c62')
    c.poly([(x + 60 * s, y - 16 * s), (x + 205 * s, y + 21 * s), (x + 205 * s, y + 39 * s), (x + 60 * s, y + 2 * s)], '#e9d7a8', op=0.8)
    c.poly([(x + 155 * s, y + 70 * s), (x + 235 * s, y + 48 * s), (x + 235 * s, y + 98 * s), (x + 155 * s, y + 120 * s)], '#ffffff')
    for k in range(3):
        c.poly([(x + 162 * s, y + (80 + k * 10) * s), (x + 220 * s, y + (64 + k * 10) * s), (x + 220 * s, y + (67 + k * 10) * s),
                (x + 162 * s, y + (83 + k * 10) * s)], '#333333')


def bb03():
    c = Canvas(W, H, '#f2c230')
    c.rect(0, 300, W, 100, '#2a2118')
    c.text(50, 120, 'IF YOU’RE HOME,', 92, '#2a2118', 'Arial Black', maxw=760)
    c.text(50, 225, 'WE’RE ALREADY THERE.', 92, '#2a2118', 'Arial Black', maxw=760)
    parcel(c, 860, 90, 1.05)
    c.text(50, 352, 'ASHFORD PARCEL', 40, '#f2c230', 'Arial Black', ls=3)
    c.text(50, 383, 'Collected at Shed 4. Delivered to your door, or at least near it.', 18, '#f6e9c0', 'Arial')
    c.text(1180, 383, 'If you’re not home, we were there earlier.', 11, '#bba77a', 'Arial', anchor='end')
    seams(c)
    c.save('billboard-03-ashford-parcel', KIND, 'Port road and city side streets',
           (12, 4), 'The courier job. Mustard and dark brown; parcel drawn in three tones.')


def rope_coil(c, cx, cy, r, col='#c9a46a', dark='#7d5c32'):
    for k in range(6):
        rr = r - k * r * 0.14
        c.circle(cx, cy, rr, 'none', stroke=dark, sw=r * 0.1)
        c.circle(cx, cy, rr, 'none', stroke=col, sw=r * 0.07)
    c.circle(cx, cy, r * 0.22, '#f1e6cc')


def anchor(c, cx, cy, s, col):
    c.circle(cx, cy - 92 * s, 16 * s, 'none', stroke=col, sw=8 * s)
    c.rect(cx - 6 * s, cy - 76 * s, 12 * s, 150 * s, col)
    c.rect(cx - 46 * s, cy - 56 * s, 92 * s, 11 * s, col, rx=5 * s)
    pts = c.arc_pts(cx, cy + 20 * s, 72 * s, 60 * s, 10, 170, 20)
    c.poly(pts, None, stroke=col, sw=12 * s, closed=False)
    c.poly([(cx + 82 * s, cy + 20 * s), (cx + 60 * s, cy + 48 * s), (cx + 84 * s, cy + 46 * s)], col)
    c.poly([(cx - 82 * s, cy + 20 * s), (cx - 60 * s, cy + 48 * s), (cx - 84 * s, cy + 46 * s)], col)


def bb04():
    c = Canvas(W, H, '#efe4c8')
    c.rect(14, 14, W - 28, H - 28, 'none', stroke='#1f3550', sw=6)
    c.rect(26, 26, W - 52, H - 52, 'none', stroke='#1f3550', sw=1.5)
    anchor(c, 170, 205, 1.45, '#1f3550')
    c.text(330, 150, 'ROPE. RIVETS.', 96, '#b03a2e', 'Georgia', bold=True, maxw=640)
    c.text(330, 250, 'RESOLVE.', 96, '#1f3550', 'Georgia', bold=True)
    c.text(332, 300, 'BAY SUPPLY CO.', 34, '#1f3550', 'Arial Black', ls=6)
    c.text(332, 334, 'Chandlers to every vessel in the bay since 1931  ·  North Quay, Ashford Port', 18, '#1f3550', 'Georgia', italic=True)
    rope_coil(c, 1090, 250, 66)
    c.text(332, 366, 'Open 6 a.m. The tide doesn’t wait, and neither does Earl.', 11, '#6a5a44', 'Arial')
    seams(c)
    c.save('billboard-04-bay-supply', KIND, 'Harbour front and marina approach',
           (12, 4), 'Old-fashioned chandlery ad: cream, navy and signal red with a double rule border.')


def plane(c, x, y, s, col='#ffffff'):
    """Airliner seen from below, nose to the right."""
    c.poly([(x - 150 * s, y - 6 * s), (x + 130 * s, y - 9 * s), (x + 160 * s, y), (x + 130 * s, y + 9 * s), (x - 150 * s, y + 6 * s),
            (x - 165 * s, y)], col)
    c.poly([(x + 10 * s, y - 8 * s), (x - 50 * s, y - 120 * s), (x - 72 * s, y - 120 * s), (x - 40 * s, y - 8 * s)], col)
    c.poly([(x + 10 * s, y + 8 * s), (x - 50 * s, y + 120 * s), (x - 72 * s, y + 120 * s), (x - 40 * s, y + 8 * s)], col)
    c.poly([(x - 120 * s, y - 5 * s), (x - 150 * s, y - 46 * s), (x - 162 * s, y - 46 * s), (x - 150 * s, y - 5 * s)], col)
    c.poly([(x - 120 * s, y + 5 * s), (x - 150 * s, y + 46 * s), (x - 162 * s, y + 46 * s), (x - 150 * s, y + 5 * s)], col)
    c.ellipse(x - 22 * s, y - 52 * s, 16 * s, 7 * s, col)
    c.ellipse(x - 22 * s, y + 52 * s, 16 * s, 7 * s, col)


def bb05():
    c = Canvas(W, H)
    bands(c, ['#2f7fb8', '#3b8cc2', '#4c9acb', '#62a9d4', '#7cb9dc', '#9ccae3'])
    c.rect(0, 352, W, 48, '#e4c79a')
    for i in range(0, W, 80):
        c.rect(i, 372, 44, 6, '#ffffff')
    plane(c, 975, 160, 1.15)
    for k in range(2):
        c.poly([(560, 150 + k * 22), (800, 156 + k * 8), (800, 159 + k * 8), (560, 156 + k * 22)], '#ffffff', op=0.45)
    c.text(50, 110, 'SIX GATES.', 84, '#ffffff', 'Arial Black')
    c.text(50, 200, 'SHORT WALKS.', 84, '#ffffff', 'Arial Black')
    c.text(50, 290, 'NO EXCUSES.', 84, '#16405e', 'Arial Black')
    c.text(50, 338, 'SUNDOWN REGIONAL AIRPORT  →  NEXT EXIT', 26, '#16405e', 'Arial', bold=True, ls=1)
    c.text(50, 394, 'Daily Arroyo Airways service. Private flights booked at the kiosk. Parking is a short walk too.', 12, '#4a3c28', 'Arial')
    seams(c)
    c.save('billboard-05-airport', KIND, 'Highway approaching the airport from the city side',
           (12, 4), 'Sky bands, airliner seen from below, painted runway edge along the foot.')


def bb06():
    c = Canvas(W, H, '#2a0f1e')
    r = random.Random(6)
    for _ in range(140):
        c.circle(r.uniform(0, W), r.uniform(0, H), r.uniform(0.8, 2.6), '#e8c06a', op=r.uniform(0.25, 0.9))
    c.rect(0, 0, W, 12, '#e8c06a'); c.rect(0, H - 12, W, 12, '#e8c06a')
    # cocktail glass in gold line
    gx, gy = 1000, 70
    c.poly([(gx - 110, gy), (gx + 110, gy), (gx, gy + 140)], 'none', stroke='#e8c06a', sw=7)
    c.poly([(gx - 82, gy + 26), (gx + 82, gy + 26), (gx, gy + 112)], '#7a1d3a')
    c.rect(gx - 4, gy + 140, 8, 110, '#e8c06a')
    c.ellipse(gx, gy + 254, 62, 10, '#e8c06a')
    c.circle(gx + 34, gy + 44, 12, '#3d8a4a')
    c.line(gx + 34, gy + 44, gx + 90, gy - 26, '#e8c06a', 3)
    c.text(60, 160, 'Velvet Mirage', 122, '#e8c06a', 'Georgia', bold=True, italic=True, maxw=790)
    c.text(64, 236, 'IT’S NOT A MIRAGE. IT’S A FRIDAY.', 36, '#f7e8d0', 'Arial', bold=True, ls=3)
    c.text(64, 300, "GENTLEMEN'S CLUB  ·  LIVE DJ NIGHTLY  ·  OPEN TILL 4 AM", 24, '#e8c06a', 'Arial', ls=2)
    c.text(64, 334, 'Next right off the highway, before Ashford City', 18, '#f7e8d0', 'Georgia', italic=True)
    c.text(64, 376, '21+. Dress code enforced. Common sense encouraged.', 11, '#b89a7c', 'Arial')
    seams(c, col='#ffffff')
    c.save('billboard-06-velvet-mirage', KIND, 'Highway between the first bar and the city, before the club turn-off',
           (12, 4), 'Gold on dark burgundy, matching the game club’s name plate (#e8c06a, italic bold Georgia). Kept tasteful: a glass, not a person.')


def bb07():
    c = Canvas(W, H, '#e9e6dd')
    r = random.Random(7)
    # a column of faux newsprint on the right
    for col in range(3):
        x0 = 790 + col * 132
        for row in range(26):
            wv = r.uniform(80, 118) if row % 9 != 8 else r.uniform(30, 70)
            c.rect(x0, 60 + row * 11, wv, 4, '#9b978d')
    c.rect(780, 30, 400, 3, '#111111'); c.rect(780, 350, 400, 3, '#111111')
    c.text(980, 24, 'THE ASHFORD HERALD', 20, '#111111', 'Georgia', bold=True, anchor='middle', ls=2)
    c.text(50, 92, 'Ashford Herald', 44, '#111111', 'Georgia', bold=True, italic=True)
    c.rect(50, 108, 690, 3, '#111111')
    c.text(50, 200, 'WE PRINT WHAT', 82, '#111111', 'Georgia', bold=True, maxw=700)
    c.text(50, 290, 'THEY’D RATHER', 82, '#111111', 'Georgia', bold=True, maxw=700)
    c.text(50, 375, 'WE DIDN’T.', 82, '#b3261e', 'Georgia', bold=True)
    c.text(1180, 384, 'Daily since 1898  ·  $1.25  ·  Corrections on page 14. Usually.', 13, '#333333', 'Arial', anchor='end')
    seams(c)
    c.save('billboard-07-ashford-herald', KIND, 'City streets, near newsstands',
           (12, 4), 'Black serif on newsprint grey with one red line. Body columns are grey bars on purpose (unreadable at any distance).')


def cactus(c, x, y, s, col):
    c.rect(x - 14 * s, y - 170 * s, 28 * s, 170 * s, col, rx=14 * s)
    c.rect(x - 60 * s, y - 110 * s, 22 * s, 60 * s, col, rx=11 * s)
    c.rect(x - 60 * s, y - 62 * s, 50 * s, 20 * s, col, rx=10 * s)
    c.rect(x + 38 * s, y - 140 * s, 22 * s, 70 * s, col, rx=11 * s)
    c.rect(x + 10 * s, y - 86 * s, 50 * s, 20 * s, col, rx=10 * s)


def bb08():
    c = Canvas(W, H, '#e8c48a')
    c.circle(990, 230, 150, '#d9572c')
    for i in range(5):
        c.rect(820, 170 + i * 26, 340, 9, '#e8c48a')
    c.poly([(0, 330), (200, 300), (420, 322), (700, 290), (1000, 318), (1200, 296), (1200, 400), (0, 400)], '#b4703c')
    cactus(c, 1080, 330, 1.0, '#3c4a2c')
    c.rect(0, 0, W, 64, '#2b2118')
    c.text(50, 46, 'THE DESERT DAILY', 34, '#e8c48a', 'Georgia', bold=True, ls=4)
    c.text(1150, 44, 'EST. 1922', 20, '#e8c48a', 'Arial', bold=True, anchor='end', ls=4)
    c.text(50, 170, '400 MILES OF NOTHING.', 78, '#2b2118', 'Impact', ls=1)
    c.text(50, 262, 'COVERED DAILY.', 78, '#2b2118', 'Impact', ls=1)
    c.text(50, 360, 'Sold at every gas station that’s still open.', 26, '#fff1d8', 'Georgia', italic=True)
    c.text(50, 386, 'Weather forecast: hot. Tomorrow: also hot.', 12, '#f5dcb6', 'Arial')
    seams(c)
    c.save('billboard-08-desert-daily', KIND, 'Open desert highway, either side of Coyote Wells',
           (12, 4), 'Sun-faded ochre, banded sun, mesa line and saguaro. Impact headline.')


LINE_COLS = [('CORVANE', '#c0392b'), ('BLUE TERN', '#2d6fb7'), ('HALBRECHT', '#e07b22'), ('OSTREA', '#3a8f5a'),
             ('VANTRY', '#6b4b8a'), ('KESTREL LINE', '#9a2f2f'), ('MERIDIAN', '#1f5c6e')]


def bb09():
    c = Canvas(W, H, '#2c6480')
    # container stack on the right, each in a line colour with corrugation
    r = random.Random(9)
    for row in range(5):
        for k in range(3):
            name, col = LINE_COLS[(row * 3 + k) % 7]
            x = 700 + k * 168 + (row % 2) * 12
            y = 360 - (row + 1) * 62
            c.rect(x, y, 160, 58, col)
            for j in range(1, 16):
                c.rect(x + j * 10, y + 4, 2.5, 50, '#000000', op=0.15)
            c.rect(x, y, 160, 4, '#000000', op=0.2)
    c.rect(0, 360, W, 40, '#173a4c')
    port_logo(c, 120, 128, 72, ring='#ffffff')
    c.text(220, 120, 'TWO MILLION', 70, '#ffffff', 'Arial Black', maxw=460)
    c.text(220, 192, 'BOXES A YEAR.', 70, '#ffffff', 'Arial Black', maxw=460)
    c.text(222, 248, 'Every one of them checked. Probably.', 28, '#cfe3ee', 'Georgia', italic=True)
    c.text(50, 330, 'ASHFORD PORT  ·  Gateway to everywhere else', 26, '#ffffff', 'Arial', bold=True, ls=1)
    c.text(50, 388, 'Port traffic: use the North Gate. Customs enquiries: Shed 1, between 9 and 11.', 12, '#9fc2d4', 'Arial')
    seams(c, col='#ffffff')
    c.save('billboard-09-ashford-port', KIND, 'Port approach road, visible from the container yard',
           (12, 4), 'Port blue #2c6480 with the white A-over-waves mark; stacked boxes in the seven line colours.')


def tank(c, x, y, s, col):
    c.poly([(x, y), (x + 260 * s, y), (x + 280 * s, y - 30 * s), (x - 20 * s, y - 30 * s)], col)
    c.poly([(x - 10 * s, y - 30 * s), (x + 270 * s, y - 30 * s), (x + 250 * s, y - 62 * s), (x + 20 * s, y - 62 * s)], col)
    c.poly([(x + 70 * s, y - 62 * s), (x + 200 * s, y - 62 * s), (x + 186 * s, y - 100 * s), (x + 90 * s, y - 100 * s)], col)
    c.rect(x + 196 * s, y - 88 * s, 190 * s, 10 * s, col)
    for i in range(7):
        c.circle(x + (10 + i * 40) * s, y - 14 * s, 12 * s, '#d8c49a')
        c.circle(x + (10 + i * 40) * s, y - 14 * s, 5 * s, col)


def bb10():
    c = Canvas(W, H, '#c9b48a')
    r = random.Random(10)
    for _ in range(26):
        x, y, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(30, 90)
        c.ellipse(x, y, rr, rr * 0.6, r.choice(['#b8a175', '#a99268', '#d6c39b']), op=0.7)
    c.rect(0, 0, 18, H, '#3d3a2a'); c.rect(W - 18, 0, 18, H, '#3d3a2a')
    tank(c, 760, 330, 1.05, '#3d3a2a')
    c.text(60, 140, 'IRON IN', 112, '#3d3a2a', 'Impact', ls=8)
    c.text(60, 262, 'THE SUN.', 112, '#7a2a1c', 'Impact', ls=8)
    c.text(62, 310, '4TH DESERT ARMORED BRIGADE  ·  FORT REDMESA', 28, '#2a2a1c', 'Arial Black', ls=1, maxw=640)
    c.text(62, 345, 'Now enlisting. Ask at the main gate, politely, and slowly.', 20, '#2a2a1c', 'Arial', bold=True)
    c.text(62, 380, 'Free housing. Free meals. Free sand, delivered daily by the wind.', 12, '#4a4430', 'Arial')
    seams(c)
    c.save('billboard-10-fort-redmesa', KIND, 'Highway east of the airport, before the Fort Redmesa turn-off',
           (12, 4), 'Desert-camouflage blotches, stencil-weight Impact, tank silhouette in olive drab.')


ALL = [bb01, bb02, bb03, bb04, bb05, bb06, bb07, bb08, bb09, bb10]
