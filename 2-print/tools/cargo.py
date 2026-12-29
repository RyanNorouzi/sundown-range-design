"""Container door markings, cargo labels, crate stencils. Units: mm."""
import random
from lib import Canvas, wrap, iso6346, port_logo

LINES = [  # name as written, owner code, serial, door colour used only for the preview strip, notes
    ('CORVANE', 'CRVU', '418207', '#c0392b'),
    ('blue tern', 'BLTU', '730551', '#2d6fb7'),
    ('HALBRECHT', 'HLBU', '205894', '#e07b22'),
    ('OSTREA', 'OSTU', '661430', '#3a8f5a'),
    ('VANTRY', 'VNTU', '092716', '#6b4b8a'),
    ('KESTREL LINE', 'KSTU', '482910', '#9a2f2f'),
    ('MERIDIAN', 'MRDU', '357048', '#1f5c6e'),
]


def door_marks(name, code, serial, col, i):
    """Markings for the right-hand door of a 40 ft container: 1.2 x 2.5 m. Transparent ground, white paint."""
    c = Canvas(1200, 2500)
    W = '#f4f4f0'
    chk = iso6346(code, serial)
    c.text(120, 300, code, 150, W, 'Arial', bold=True, ls=6)
    c.text(120, 470, serial, 150, W, 'Arial', bold=True, ls=6)
    c.rect(760, 340, 150, 150, 'none', stroke=W, sw=12)
    c.text(835, 470, str(chk), 140, W, 'Arial', bold=True, anchor='middle')
    tcode = ['45G1', '42G1', '45G1', '22G1', '42G1', '45G1', '22G1'][i]
    c.text(120, 620, tcode, 110, W, 'Arial', bold=True, ls=6)
    if tcode.startswith('45'):
        # high-cube warning band along the top of the door, yellow and black
        for k in range(14):
            c.poly([(k * 90, 30), (k * 90 + 45, 30), (k * 90 + 85, 110), (k * 90 + 40, 110)], '#f2c230')
            c.poly([(k * 90 + 45, 30), (k * 90 + 90, 30), (k * 90 + 130, 110), (k * 90 + 85, 110)], '#111111')
        c.text(1080, 620, 'HIGH CUBE  9′ 6″', 60, W, 'Arial', bold=True, anchor='end')
    # line name, large, like a painted wordmark (plain lettering, not a logo)
    fam = 'Georgia' if name == 'blue tern' else 'Arial Black'
    ny = [1050, 900, 1250, 1050, 950, 1150, 1000][i]
    if i in (2, 5):   # some lines paint a band behind the name
        c.rect(60, ny - 210, 1080, 280, 'none', stroke=W, sw=14)
    c.text(600, ny, name, 200, W, fam, bold=(fam == 'Georgia'), italic=(name == 'blue tern'), anchor='middle', maxw=1000)
    if i in (0, 4, 6):
        c.text(600, ny + 110, ['WORLDWIDE CONTAINER SERVICE', '', '', '', 'BULK  ·  BOX  ·  BACK AGAIN', '', 'A MERIDIAN GROUP COMPANY'][i], 50, W, 'Arial', bold=True, anchor='middle', ls=6, maxw=1000)
    # CSC safety plate, lower left
    c.rect(120, 1460, 300, 170, 'none', stroke=W, sw=5)
    c.text(270, 1500, 'CSC SAFETY APPROVAL', 24, W, 'Arial', bold=True, anchor='middle', maxw=280)
    for k in range(4):
        c.rect(140, 1520 + k * 24, 260, 4, W, op=0.7)
    # weights panel
    y = 1720
    if tcode.startswith('22'):
        rows = [('MAX. GROSS', '30,480 KG', '67,200 LB'), ('TARE', '2,230 KG', '4,920 LB'), ('NET', '28,250 KG', '62,280 LB'),
                ('CU. CAP.', '33.2 CU.M', '1,172 CU.FT')]
    elif tcode.startswith('42'):
        rows = [('MAX. GROSS', '30,480 KG', '67,200 LB'), ('TARE', '3,750 KG', '8,270 LB'), ('NET', '26,730 KG', '58,930 LB'),
                ('CU. CAP.', '67.7 CU.M', '2,390 CU.FT')]
    else:
        rows = [('MAX. GROSS', '32,500 KG', '71,650 LB'), ('TARE', '3,880 KG', '8,550 LB'), ('NET', '28,620 KG', '63,100 LB'),
                ('CU. CAP.', '76.3 CU.M', '2,694 CU.FT')]
    for a, b, d in rows:
        c.text(120, y, a, 48, W, 'Arial', bold=True)
        c.text(700, y, b, 48, W, 'Arial', bold=True, anchor='end')
        c.text(1080, y, d, 48, W, 'Arial', bold=True, anchor='end')
        y += 72
    c.rect(120, 2040, 960, 200, 'none', stroke=W, sw=6)
    jokes = ['Inspected at Ashford Port. Contents as declared, more or less.',
             'Do not climb. Do not stack more than nine high. Do not ask.',
             'If found adrift, please return to the nearest harbour master.',
             'This box has been around the world four times and seen nothing.',
             'Fumigated. The smell is a feature.',
             'Weight limits are a promise, not a suggestion.',
             'Property of Meridian Group. Mostly empty on the way back.']
    c.text(140, 2110, 'SAFETY APPROVED FOR TRANSPORT UNDER CUSTOMS SEAL', 34, W, 'Arial', bold=True, maxw=920)
    c.text(140, 2170, jokes[i], 34, W, 'Arial', maxw=920)
    c.text(140, 2220, 'Plate No. %s-%03d' % (code, 100 + i * 37), 30, W, 'Arial', maxw=920)
    c.save('cargo-container-door-%s' % code.lower(), 'cargo label / container marking',
           'Right-hand door of %s containers at the port, on ships, trains and lorries' % name, (1.2, 2.5),
           'White paint on a transparent ground (lay over the door texture). Owner code %s, ISO 6346 check digit %d, size/type %s with matching weights. Door colour %s suggested.' % (code, chk, tcode, col),
           colours=['#f4f4f0', col])


def doors():
    for i, (n, code, serial, col) in enumerate(LINES):
        door_marks(n, code, serial, col, i)


def label_parcel():
    c = Canvas(150, 100, '#ffffff')
    c.rect(0, 0, 150, 18, '#f2c230')
    c.text(6, 13, 'ASHFORD PARCEL', 10, '#2a2118', 'Arial Black', maxw=86)
    c.text(144, 13, 'NEXT DAY', 8, '#2a2118', 'Arial Black', anchor='end')
    c.text(6, 26, 'FROM: Bay Supply Co., North Quay, Ashford Port', 3.6, '#111', 'Arial')
    c.text(6, 34, 'TO:', 4, '#111', 'Arial', bold=True)
    for i, l in enumerate(['Ms. D. Okafor', 'Flat 3B, 41 Juniper St', 'Ashford City']):
        c.text(16, 34 + i * 6.2, l, 5.4, '#111', 'Arial', bold=(i == 0))
    c.rect(100, 22, 44, 30, 'none', stroke='#111', sw=0.6)
    c.text(122, 31, 'ROUTE', 3.6, '#111', 'Arial', bold=True, anchor='middle')
    c.text(122, 47, 'C7', 16, '#111', 'Arial Black', anchor='middle')
    c.barcode(6, 58, 90, 18, seed=7)
    c.text(51, 81, 'AP 4420 9187 3306', 4.2, '#111', 'Arial', anchor='middle', ls=0.6)
    c.text(100, 62, 'Weight: 2.4 kg', 3.6, '#111', 'Arial')
    c.text(100, 68, 'Attempts: 3', 3.6, '#111', 'Arial')
    c.text(100, 74, 'Leave with neighbour: NO', 3.6, '#111', 'Arial', bold=True)
    c.text(100, 79, '(they know what they did)', 3.2, '#111', 'Arial', italic=True)
    c.rect(0, 88, 150, 12, '#2a2118')
    c.text(75, 96, 'Collected at Shed 4  ·  Signed for by: ____________', 4.2, '#f2c230', 'Arial', bold=True, anchor='middle')
    c.save('cargo-label-ashford-parcel', 'cargo label', 'Every parcel box in the courier job; boxes in vans and at Shed 4',
           (0.15, 0.1), 'Thermal-printer courier label with barcode and route code.')


def label_aircargo():
    c = Canvas(150, 100, '#ffffff')
    c.rect(0, 0, 150, 100, 'none', stroke='#111', sw=0.8)
    c.rect(0, 0, 150, 16, '#16405e')
    c.text(6, 11, 'AIR CARGO', 9, '#ffffff', 'Arial Black')
    c.text(144, 11, 'ARROYO AIRWAYS', 6, '#ffffff', 'Arial', bold=True, anchor='end')
    c.text(6, 24, 'AIR WAYBILL No.', 3.4, '#555', 'Arial', bold=True)
    c.text(6, 33, '784-2290 5513', 8, '#111', 'Arial Black')
    c.line(0, 37, 150, 37, '#111', 0.5)
    c.text(6, 44, 'ORIGIN', 3.4, '#555', 'Arial', bold=True); c.text(78, 44, 'DESTINATION', 3.4, '#555', 'Arial', bold=True)
    c.text(6, 54, 'SUNDOWN REGIONAL', 6.4, '#111', 'Arial Black', maxw=68)
    c.text(78, 54, 'COYOTE WELLS STRIP', 6.4, '#111', 'Arial Black', maxw=66)
    c.line(75, 38, 75, 60, '#111', 0.5); c.line(0, 60, 150, 60, '#111', 0.5)
    c.text(6, 67, 'PIECES  1 of 1     WEIGHT  14 kg', 4, '#111', 'Arial', bold=True)
    c.text(6, 74, 'CONTENTS: “Machine parts” (rattles)', 4, '#111', 'Arial')
    c.barcode(6, 78, 100, 14, seed=11)
    c.rect(112, 66, 32, 28, '#d7262e')
    c.text(128, 78, 'THIS', 5, '#ffffff', 'Arial Black', anchor='middle')
    c.text(128, 85, 'WAY', 5, '#ffffff', 'Arial Black', anchor='middle')
    c.text(128, 92, 'UP ↑', 5, '#ffffff', 'Arial Black', anchor='middle')
    c.save('cargo-label-air-cargo', 'cargo label', 'Cargo shed and baggage carts at Sundown Regional Airport; boxes on the private jet',
           (0.15, 0.1), 'Air waybill label. No real airport codes used: names written out.')


def label_hazmat():
    c = Canvas(250, 250)
    c.poly([(125, 4), (246, 125), (125, 246), (4, 125)], '#d7262e')
    c.poly([(125, 14), (236, 125), (125, 236), (14, 125)], 'none', stroke='#ffffff', sw=3)
    # flame
    c.poly([(125, 34), (138, 58), (150, 76), (157, 96), (152, 112), (140, 122), (143, 102), (134, 88), (127, 106), (118, 92), (111, 106), (113, 122),
            (100, 112), (94, 96), (99, 78), (110, 62), (114, 74), (121, 56)], '#ffffff')
    c.rect(90, 126, 70, 5, '#ffffff')
    c.text(125, 158, 'FLAMMABLE', 22, '#ffffff', 'Arial Black', anchor='middle', maxw=150)
    c.text(125, 182, 'LIQUID', 22, '#ffffff', 'Arial Black', anchor='middle')
    c.text(125, 224, '3', 30, '#ffffff', 'Arial Black', anchor='middle')
    c.save('cargo-label-flammable-3', 'cargo label', 'Fuel drums, tanker trailers, some containers at the port, the airport fuel farm',
           (0.25, 0.25), 'Generic dangerous-goods diamond (class 3). Transparent corners. Standard symbol, no brand.')


def label_baysupply():
    c = Canvas(200, 140, '#efe4c8')
    c.rect(4, 4, 192, 132, 'none', stroke='#1f3550', sw=1.5)
    c.text(100, 22, 'BAY SUPPLY CO.', 14, '#1f3550', 'Arial Black', anchor='middle', ls=1)
    c.text(100, 31, 'PROVISIONS FOR VESSELS IN THE BAY', 5, '#1f3550', 'Arial', bold=True, anchor='middle', ls=0.6)
    c.line(14, 36, 186, 36, '#1f3550', 0.6)
    rows = [('VESSEL', 'MV Patience Grey, anchorage 3'), ('CONTENTS', 'Coffee, tinned peaches, rope, 1 cake'), ('PACKED BY', 'Earl'), ('DELIVER BY', 'Before the tide turns')]
    y = 48
    for a, b in rows:
        c.text(14, y, a, 5, '#1f3550', 'Arial', bold=True)
        c.text(62, y, b, 6.4, '#111', 'Georgia', italic=True)
        c.line(62, y + 2, 186, y + 2, '#9a8f74', 0.3)
        y += 14
    c.rect(14, 104, 172, 24, '#b03a2e')
    c.text(100, 120, 'KEEP DRY  ·  DO NOT DROP IN THE BAY', 8, '#ffffff', 'Arial Black', anchor='middle', maxw=164)
    c.save('cargo-label-bay-supply-crate', 'cargo label', 'Supply crates carried by boat in the harbour-runner job',
           (0.2, 0.14), 'Printed form with handwritten-style fill-ins.')


def stencil_fragile():
    c = Canvas(800, 600)
    K = '#151515'
    # up arrows
    for x in (90, 200):
        c.poly([(x, 60), (x + 40, 130), (x + 16, 130), (x + 16, 240), (x - 16, 240), (x - 16, 130), (x - 40, 130)], K)
    c.rect(50, 260, 190, 14, K)
    c.text(290, 150, 'FRAGILE', 120, K, 'Impact', ls=6, maxw=480)
    c.text(290, 230, 'HANDLE WITH CARE', 52, K, 'Arial Black', maxw=480)
    # glass
    c.poly([(100, 330), (200, 330), (186, 420), (114, 420)], K)
    c.poly([(112, 342), (188, 342), (180, 400), (120, 400)], 'none')
    c.rect(146, 420, 8, 80, K); c.rect(110, 500, 80, 12, K)
    # umbrella
    c.poly(c.arc_pts(268, 420, 58, 55, 180, 360, 18), K)
    c.rect(264, 420, 8, 80, K)
    c.poly([(272, 500), (272, 510), (288, 510), (288, 496), (280, 496), (280, 502)], K)
    c.text(350, 400, 'THIS SIDE UP', 56, K, 'Arial Black', maxw=430)
    c.text(350, 470, 'KEEP DRY', 56, K, 'Arial Black')
    c.text(350, 540, 'If it rattles, it was like that when we got it.', 22, K, 'Arial', italic=True, maxw=430)
    c.save('stencil-crate-fragile', 'crate stencil', 'Wooden crates at the port, Bay Supply Co., the airport cargo shed',
           (0.8, 0.6), 'Black spray stencil on a transparent ground: arrows, glass and umbrella marks.', colours=['#151515'])


def stencil_army():
    c = Canvas(1000, 500)
    K = '#e8e0c4'
    c.text(500, 100, 'RATIONS, FIELD', 86, K, 'Arial Black', anchor='middle', ls=6, maxw=940)
    c.text(500, 180, '12 MEALS  ·  MENU 4: “BEEF” STEW', 46, K, 'Arial Black', anchor='middle', maxw=940)
    c.text(500, 260, 'PROPERTY OF FORT REDMESA  ·  4TH DAB', 40, K, 'Arial', bold=True, anchor='middle', ls=3, maxw=940)
    c.text(500, 320, 'LOT 7Q-114  ·  GROSS WT 11 KG  ·  CUBE 0.03 M³', 36, K, 'Arial', bold=True, anchor='middle', maxw=940)
    c.text(500, 410, 'DO NOT USE AS A STEP. DO NOT USE AS A TABLE.', 34, K, 'Arial', bold=True, anchor='middle', maxw=940)
    c.text(500, 460, 'DO NOT TRADE FOR CIGARETTES.', 34, K, 'Arial', bold=True, anchor='middle', maxw=940)
    c.save('stencil-crate-army-rations', 'crate stencil', 'Olive drab crates in Fort Redmesa stores, trucks and the bunker',
           (1.0, 0.5), 'Pale buff stencil on transparent ground, to sit on olive drab.', colours=['#e8e0c4', '#4b5320'])


def stencil_port():
    c = Canvas(1000, 400)
    K = '#f4f4f0'
    port_logo(c, 160, 200, 120)
    c.text(320, 160, 'PROPERTY OF', 60, K, 'Arial Black', ls=4)
    c.text(320, 250, 'ASHFORD PORT', 96, K, 'Arial Black', maxw=650)
    c.text(320, 320, 'DO NOT REMOVE FROM THE TERMINAL', 36, K, 'Arial', bold=True, ls=2, maxw=650)
    c.text(320, 368, 'Especially not in a car at three in the morning.', 26, K, 'Arial', italic=True, maxw=650)
    c.save('stencil-ashford-port-property', 'crate stencil', 'Pallets, trolleys, barriers, cones and equipment cages at the port',
           (1.0, 0.4), 'White stencil plus the A-over-waves disc in port blue. Transparent ground.', colours=['#f4f4f0', '#2c6480'])


ALL = [doors, label_parcel, label_aircargo, label_hazmat, label_baysupply, stencil_fragile, stencil_army, stencil_port]
