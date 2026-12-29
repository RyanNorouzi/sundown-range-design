"""Warning/safety signs, prison rules, army notices. Units: mm."""
import math
from lib import Canvas, wrap, measure, port_logo

RED, ORANGE, YELLOW, BLUE, BLACK, WHITE = '#c8102e', '#f26b1d', '#f7c600', '#0050a0', '#111111', '#ffffff'


def person(c, x, by, s, col):
    """Standing figure, feet at by, ~100*s tall."""
    c.circle(x, by - 90 * s, 10 * s, col)
    c.poly([(x - 14 * s, by - 76 * s), (x + 14 * s, by - 76 * s), (x + 18 * s, by - 40 * s), (x + 10 * s, by - 40 * s),
            (x + 9 * s, by), (x + 1 * s, by), (x, by - 34 * s), (x - 1 * s, by), (x - 9 * s, by), (x - 10 * s, by - 40 * s), (x - 18 * s, by - 40 * s)], col)


def holes(c, w, h, col='#9aa0a6'):
    for x, y in ((14, 14), (w - 14, 14), (14, h - 14), (w - 14, h - 14)):
        c.circle(x, y, 4, col)
        c.circle(x, y, 2, '#555')


def header_sign(word, band, word_col, w=600, h=450):
    """ANSI-style header: DANGER (red oval on black), WARNING (orange), CAUTION (yellow), NOTICE (blue)."""
    c = Canvas(w, h, WHITE)
    c.rect(0, 0, w, h, 'none', stroke=BLACK, sw=3)
    if word == 'DANGER':
        c.rect(0, 0, w, 110, BLACK)
        c.ellipse(w / 2, 55, w * 0.38, 40, RED)
        c.ellipse(w / 2, 55, w * 0.38, 40, 'none', stroke=WHITE, sw=4)
        c.text(w / 2, 77, word, 60, WHITE, 'Arial Black', anchor='middle', maxw=w * 0.56)
    else:
        c.rect(0, 0, w, 110, band)
        c.poly([(40, 88), (80, 22), (120, 88)], BLACK if band != BLACK else WHITE)
        c.poly([(54, 80), (80, 36), (106, 80)], band)
        c.rect(77, 48, 6, 18, BLACK); c.rect(77, 70, 6, 6, BLACK)
        c.text(w / 2 + 40, 80, word, 66, word_col, 'Arial Black', anchor='middle', maxw=w - 180)
    return c


def body(c, x, y, w, head, small, head_size=40, small_size=16, col=BLACK, fam='Arial Black'):
    for r in wrap(head, head_size, w, fam):
        c.text(x, y, r, head_size, col, fam)
        y += head_size * 1.12
    y += 6
    for r in wrap(small, small_size, w, 'Arial'):
        c.text(x, y, r, small_size, col, 'Arial')
        y += small_size * 1.3
    return y


def sign_crane():
    c = header_sign('DANGER', BLACK, WHITE)
    # pictogram: hook and load over a person
    px = 30
    c.rect(px, 130, 180, 180, WHITE, stroke=BLACK, sw=3)
    c.poly([(px + 90, 140), (px + 90, 166)], None, stroke=BLACK, sw=4, closed=False)
    c.poly(c.arc_pts(px + 90, 178, 10, 10, 270, 540, 12), None, stroke=BLACK, sw=4, closed=False)
    c.rect(px + 40, 190, 100, 48, BLACK)
    for k in range(6):
        c.rect(px + 48 + k * 15, 194, 4, 40, WHITE)
    person(c, px + 90, 302, 0.55, BLACK)
    c.poly([(px + 66, 250), (px + 114, 250), (px + 90, 258)], RED)
    body(c, 230, 170, 345, 'OVERHEAD LOADS', 'Do not stand or walk under suspended containers. The crane driver cannot see you, and has stopped trying.', 44, 18)
    c.rect(0, 380, 600, 70, '#2c6480')
    port_logo(c, 50, 415, 26, ring='#ffffff')
    c.text(92, 424, 'ASHFORD PORT AUTHORITY  ·  CONTAINER TERMINAL', 18, WHITE, 'Arial', bold=True, maxw=480)
    holes(c, 600, 450)
    c.save('sign-danger-overhead-loads', 'warning and safety sign', 'Container yard fences and crane legs at Ashford Port',
           (0.6, 0.45), 'ANSI-style DANGER header, pictogram of a load over a person, port authority footer with the A-over-waves mark.')


def sign_water():
    c = header_sign('WARNING', ORANGE, BLACK)
    c.rect(30, 130, 180, 180, WHITE, stroke=BLACK, sw=3)
    for k in range(4):
        pts = [(40 + i * 8, 230 + k * 18 + math.sin(i * 0.9) * 5) for i in range(21)]
        c.poly(pts, None, stroke='#0050a0', sw=5, closed=False)
    person(c, 120, 222, 0.5, BLACK)
    c.line(48, 140, 202, 300, RED, 10)
    body(c, 230, 170, 345, 'DEEP WATER. NO SWIMMING.', 'The harbour is 14 metres deep at the quay and contains propellers, cold currents and at least one forklift.', 40, 18)
    c.text(300, 420, 'Lifebuoy every 50 m. Throw it, then shout. Do not shout, then throw it.', 16, BLACK, 'Arial', bold=True, anchor='middle', maxw=560)
    holes(c, 600, 450)
    c.save('sign-warning-deep-water', 'warning and safety sign', 'Quay edges, marina pontoons, the harbour wall',
           (0.6, 0.45), 'Orange WARNING header, crossed-out swimmer pictogram.')


def forklift(c, x, by, s, col):
    c.rect(x, by - 40 * s, 60 * s, 26 * s, col)
    c.poly([(x + 10 * s, by - 40 * s), (x + 16 * s, by - 74 * s), (x + 46 * s, by - 74 * s), (x + 46 * s, by - 40 * s)], None, stroke=col, sw=5 * s)
    c.rect(x + 62 * s, by - 90 * s, 6 * s, 90 * s, col)
    c.rect(x + 68 * s, by - 8 * s, 36 * s, 6 * s, col)
    c.circle(x + 14 * s, by - 8 * s, 10 * s, col); c.circle(x + 50 * s, by - 8 * s, 10 * s, col)


def sign_forklift():
    c = header_sign('CAUTION', YELLOW, BLACK)
    c.rect(30, 130, 180, 180, WHITE, stroke=BLACK, sw=3)
    c.poly([(120, 145), (200, 295), (40, 295)], YELLOW, stroke=BLACK, sw=8)
    forklift(c, 70, 282, 0.82, BLACK)
    body(c, 230, 170, 345, 'FORKLIFT TRUCKS OPERATING', 'Pedestrians use the marked walkways. Forklifts give way to nobody, and do not brake for optimism.', 38, 18)
    c.rect(0, 380, 600, 70, BLACK)
    for i in range(-2, 22):
        c.poly([(i * 40, 450), (i * 40 + 20, 450), (i * 40 + 90, 380), (i * 40 + 70, 380)], YELLOW)
    holes(c, 600, 450)
    c.save('sign-caution-forklifts', 'warning and safety sign', 'Warehouse doors, Shed 4, Bay Supply Co. yard, airport cargo shed',
           (0.6, 0.45), 'Yellow CAUTION header, forklift-in-triangle pictogram, hazard-stripe foot.')


def sign_hardhat():
    c = Canvas(400, 600, WHITE)
    c.rect(0, 0, 400, 600, 'none', stroke=BLACK, sw=3)
    c.circle(200, 170, 130, BLUE)
    c.ellipse(200, 186, 82, 18, WHITE)
    c.poly(c.arc_pts(200, 186, 70, 80, 180, 360, 20), WHITE)
    c.rect(188, 112, 3, 66, BLUE)
    c.rect(209, 112, 3, 66, BLUE)
    c.rect(126, 176, 148, 4, BLUE)
    c.rect(0, 330, 400, 270, BLUE)
    for i, t in enumerate(['HARD HATS', 'MUST BE WORN', 'BEYOND THIS POINT']):
        c.text(200, 386 + i * 52, t, 42, WHITE, 'Arial Black', anchor='middle', maxw=360)
    c.text(200, 540, 'Ashford Port Authority  ·  Hi-vis vests too', 16, WHITE, 'Arial', bold=True, anchor='middle')
    c.text(200, 572, 'Your head is not a buffer.', 16, '#c9dcf2', 'Arial', italic=True, anchor='middle')
    holes(c, 400, 600, '#c9dcf2')
    c.save('sign-mandatory-hard-hats', 'warning and safety sign', 'Port gates, crane access ladders, construction site at the tower',
           (0.4, 0.6), 'Blue mandatory-action sign, white helmet in a blue disc.')


def sign_voltage():
    c = header_sign('DANGER', BLACK, WHITE, 450, 600)
    c.poly([(225, 140), (380, 400), (70, 400)], YELLOW, stroke=BLACK, sw=10)
    c.poly([(240, 190), (190, 300), (228, 300), (200, 380), (268, 268), (230, 268), (262, 190)], BLACK)
    c.text(225, 460, 'HIGH VOLTAGE', 50, BLACK, 'Arial Black', anchor='middle', maxw=410)
    c.text(225, 506, 'KEEP OUT', 40, RED, 'Arial Black', anchor='middle')
    c.text(225, 548, 'Touching it will hurt. Climbing it will hurt more.', 17, BLACK, 'Arial', anchor='middle', maxw=410)
    c.text(225, 576, 'Substation 7  ·  Emergencies 555-0100', 15, BLACK, 'Arial', bold=True, anchor='middle')
    holes(c, 450, 600)
    c.save('sign-danger-high-voltage', 'warning and safety sign', 'Substation fences, transformer kiosks in the city, the airport and the fort',
           (0.45, 0.6), 'Portrait DANGER sign with lightning-bolt triangle.')


def sign_jetblast():
    c = Canvas(900, 450, RED)
    c.rect(18, 18, 864, 414, 'none', stroke=WHITE, sw=6)
    # engine and blast lines
    c.ellipse(140, 225, 70, 70, WHITE)
    c.ellipse(140, 225, 48, 48, RED)
    c.circle(140, 225, 14, WHITE)
    for k in range(5):
        y = 165 + k * 30
        c.poly([(220, y + 2), (330 - abs(k - 2) * 20, y - 4 + k * 2), (330 - abs(k - 2) * 20, y + 8 + k * 2), (220, y + 10)], WHITE)
    c.text(600, 170, 'DANGER', 70, WHITE, 'Arial Black', anchor='middle', maxw=480)
    c.text(600, 260, 'JET BLAST', 96, WHITE, 'Arial Black', anchor='middle', maxw=500)
    c.text(600, 322, 'ENGINES RUNNING', 40, WHITE, 'Arial Black', anchor='middle', maxw=500)
    c.text(600, 362, 'Keep behind the yellow line. Hold on to your hat,', 21, WHITE, 'Arial', bold=True, anchor='middle', maxw=500)
    c.text(600, 386, 'your luggage and your trolley, in that order.', 21, WHITE, 'Arial', bold=True, anchor='middle', maxw=500)
    c.text(60, 420, 'SUNDOWN REGIONAL AIRPORT  ·  AIRSIDE', 13, WHITE, 'Arial', bold=True, ls=2)
    c.save('sign-danger-jet-blast', 'warning and safety sign', 'Apron fence, blast fences behind the gates, service road crossings at the airport',
           (0.9, 0.45), 'Red airside sign with engine-and-blast pictogram.')


def sign_nosmoking():
    c = Canvas(450, 600, WHITE)
    c.rect(0, 0, 450, 600, 'none', stroke=BLACK, sw=3)
    c.circle(225, 190, 150, RED)
    c.circle(225, 190, 118, WHITE)
    c.rect(120, 186, 170, 26, BLACK)
    c.rect(290, 186, 20, 26, '#e65a1f')
    for k in range(3):
        c.poly([(300 + k * 6, 178 - k * 18), (310 + k * 6, 168 - k * 18), (302 + k * 6, 158 - k * 18)], None, stroke='#888', sw=4, closed=False)
    c.poly([(140, 90), (330, 290), (310, 300), (120, 100)], RED)
    c.rect(0, 380, 450, 220, BLACK)
    c.text(225, 432, 'NO SMOKING', 48, WHITE, 'Arial Black', anchor='middle', maxw=410)
    c.text(225, 480, 'NO NAKED FLAMES', 36, YELLOW, 'Arial Black', anchor='middle', maxw=410)
    c.text(225, 522, 'within 15 metres of fuel pumps and tanks', 19, WHITE, 'Arial', anchor='middle', maxw=410)
    c.text(225, 556, 'Yes, that includes vapes. Yes, that includes you.', 17, '#bbbbbb', 'Arial', italic=True, anchor='middle', maxw=410)
    c.text(225, 584, 'Switch off engines and phones while refuelling', 14, '#bbbbbb', 'Arial', anchor='middle')
    c.save('sign-no-smoking-fuel', 'warning and safety sign', 'Fuel station forecourts, the airport fuel farm, the marina fuel dock',
           (0.45, 0.6), 'Prohibition disc and black text panel.')


def prison_rules():
    c = Canvas(600, 900, '#e9e7df')
    c.rect(0, 0, 600, 900, 'none', stroke='#33363b', sw=8)
    c.rect(0, 0, 600, 110, '#33363b')
    c.text(300, 50, 'SUNDOWN COUNTY PRISON', 34, WHITE, 'Arial Black', anchor='middle', maxw=560)
    c.text(300, 88, 'RULES FOR INMATES  ·  READ THEM. THEY ARE ON THE TEST.', 16, '#d0d3d8', 'Arial', bold=True, anchor='middle', maxw=560)
    rules = ['Be in your cell for count at 06:00 and 21:00. Being near your cell is not the same thing.',
             'Lights out at 22:00. Talking after lights out is permitted only in your sleep.',
             'Meals: 07:00, 12:00 and 17:00 in the mess hall. Food stays in the mess hall. So do the trays.',
             'Work detail 08:30 to 12:00: laundry, workshop, kitchen, library or infirmary, as assigned.',
             'Yard time 13:00 to 17:00. You will be searched on the way out. You will be searched on the way back.',
             'Three warnings mean a write-up. A write-up means solitary. Solitary means a lot of thinking.',
             'No fighting. Anyone who strikes an officer will meet several more of them, very quickly.',
             'Soup is food. Soup is not money. Officers know the exchange rate anyway.',
             'Crews, clubs and gangs are not recognised. That includes the Kettle Club, which is not a book club.',
             'The laundry van is not transport. Inmates found inside sheets will be folded.',
             'Gates stay shut. If you find a gate open, stand still and tell an officer. That is the whole rule.']
    y = 150
    for i, r in enumerate(rules):
        c.circle(48, y - 8, 16, '#33363b')
        c.text(48, y - 1, str(i + 1), 18, WHITE, 'Arial Black', anchor='middle')
        rows = wrap(r, 18, 490, 'Arial')
        for k, row in enumerate(rows):
            c.text(78, y + k * 23, row, 18, BLACK, 'Arial')
        y += 23 * len(rows) + 16
    c.rect(30, 830, 540, 2, '#33363b')
    c.text(300, 860, 'By order of the Warden. Ignorance of these rules is not a defence, but it is common.', 15, '#33363b', 'Arial', italic=True, anchor='middle', maxw=540)
    c.save('prison-rules-board', 'prison rules', 'Cell block walls, mess hall, intake room at Sundown County Prison',
           (0.6, 0.9), 'Grey enamel board with numbered rules. Times match the game’s prison day; names the Kettle Club and the linen van.')


def prison_visiting():
    c = Canvas(420, 594, WHITE)
    c.rect(0, 0, 420, 90, '#33363b')
    c.text(210, 42, 'VISITING HOURS', 34, WHITE, 'Arial Black', anchor='middle', maxw=390)
    c.text(210, 72, 'Sundown County Prison  ·  Visitor Centre', 15, '#d0d3d8', 'Arial', bold=True, anchor='middle')
    rows = [('SATURDAY', '10:00 – 12:00'), ('SUNDAY', '10:00 – 12:00'), ('WEEKDAYS', 'Appointment only')]
    y = 140
    for a, b in rows:
        c.text(40, y, a, 22, BLACK, 'Arial Black')
        c.text(380, y, b, 22, BLACK, 'Arial', bold=True, anchor='end', maxw=190)
        c.line(40, y + 10, 380, y + 10, '#999', 1)
        y += 42
    c.rect(40, y - 8, 340, 34, YELLOW)
    c.text(210, y + 15, 'Moved from 9:00 following the laundry incident.', 15, BLACK, 'Arial', bold=True, anchor='middle', maxw=330)
    y += 54
    items = ['Bring photo ID. Every visitor, every time, even if the officer knows your mother.',
             'All visitors and bags will be searched. Cakes will be searched more thoroughly.',
             'One hug at the start and one at the end. Hugs in the middle will be counted.',
             'Do not pass anything across the table. That includes notes, keys, files and “just a pen.”',
             'Children must be supervised. So must adults, frankly.']
    for t in items:
        c.rect(40, y - 9, 8, 8, '#33363b')
        for k, row in enumerate(wrap(t, 13.5, 320, 'Arial')):
            c.text(58, y + k * 17.5, row, 13.5, BLACK, 'Arial')
        y += 17.5 * len(wrap(t, 13.5, 320, 'Arial')) + 10
    c.rect(0, 550, 420, 44, '#33363b')
    c.text(210, 578, 'The Route 90 coach stops here Mondays and Thursdays.', 14, WHITE, 'Arial', bold=True, anchor='middle', maxw=400)
    c.save('prison-visiting-hours', 'prison rules', 'Prison visitor centre entrance and the coach stop outside',
           (0.42, 0.594), 'A2 visitor notice; ties to the Herald story and the coach timetable.')


SAND, OLIVE, DARK = '#d8c8a0', '#4b5320', '#1f2214'


def army_restricted():
    c = Canvas(1200, 800, WHITE)
    c.rect(0, 0, 1200, 800, 'none', stroke=BLACK, sw=6)
    c.rect(0, 0, 1200, 150, RED)
    c.text(600, 110, 'WARNING', 110, WHITE, 'Arial Black', anchor='middle', ls=10)
    c.text(600, 240, 'RESTRICTED AREA', 84, BLACK, 'Arial Black', anchor='middle', maxw=1100)
    lines = ['It is unlawful to enter this installation without the', 'written permission of the commanding officer.',
             'All persons and vehicles entering are liable to search.', 'Photography and drones are prohibited.']
    for i, l in enumerate(lines):
        c.text(600, 320 + i * 50, l, 38, BLACK, 'Arial', bold=(i < 2), anchor='middle', maxw=1100)
    c.rect(0, 530, 1200, 110, BLACK)
    c.text(600, 605, 'USE OF DEADLY FORCE AUTHORIZED', 58, YELLOW, 'Arial Black', anchor='middle', maxw=1120)
    c.text(600, 700, 'FORT REDMESA  ·  4TH DESERT ARMORED BRIGADE', 40, BLACK, 'Arial Black', anchor='middle', maxw=1100)
    c.text(600, 760, 'Lost? Turn around here. The fence goes on for a very long way.', 28, '#444', 'Arial', italic=True, anchor='middle', maxw=1100)
    holes(c, 1200, 800)
    c.save('army-restricted-area', 'army notice', 'Fort Redmesa perimeter fence every 100 m, and both sides of the main gate',
           (1.2, 0.8), 'Standard-looking perimeter warning; the joke is confined to the last line.')


def army_range():
    c = Canvas(900, 1200, RED)
    c.rect(24, 24, 852, 1152, 'none', stroke=WHITE, sw=8)
    # red flag on a pole
    c.rect(150, 120, 14, 340, WHITE)
    c.poly([(164, 130), (360, 180), (164, 240)], WHITE)
    c.poly([(176, 146), (318, 182), (176, 222)], RED)
    c.text(620, 220, 'DANGER', 90, WHITE, 'Arial Black', anchor='middle', maxw=440)
    c.text(620, 330, 'LIVE FIRING', 72, WHITE, 'Arial Black', anchor='middle', maxw=440)
    c.text(450, 560, 'WHEN RED FLAGS ARE FLYING', 52, WHITE, 'Arial Black', anchor='middle', maxw=800)
    c.text(450, 630, 'OR RED LAMPS ARE LIT', 52, WHITE, 'Arial Black', anchor='middle', maxw=800)
    c.text(450, 720, 'DO NOT ENTER', 96, YELLOW, 'Arial Black', anchor='middle', maxw=800)
    c.rect(80, 790, 740, 4, WHITE)
    for i, l in enumerate(['Do not touch any military debris. It may explode.', 'Do not collect it. It may still explode.',
                           'Do not sell it to anyone at the Jackal Customs garage.', 'It will explode, and they will not refund you.']):
        c.text(450, 860 + i * 56, l, 34, WHITE, 'Arial', bold=(i % 2 == 0), anchor='middle', maxw=780)
    c.text(450, 1120, 'RANGE 3  ·  FORT REDMESA RANGE CONTROL  ·  555-0108', 30, WHITE, 'Arial Black', anchor='middle', maxw=780)
    c.save('army-range-live-firing', 'army notice', 'Fort Redmesa firing-range boundary and the desert tracks south of the fort',
           (0.9, 1.2), 'All-red range sign with flag pictogram.')


def army_bulletin():
    c = Canvas(600, 850, '#f4f1e6')
    c.rect(0, 0, 600, 120, OLIVE)
    c.star(70, 60, 36, SAND)
    c.text(120, 52, 'FORT REDMESA', 34, SAND, 'Arial Black', maxw=450)
    c.text(120, 90, 'DAILY NOTICES  ·  2-11 ARMOR & 7TH AVIATION', 16, '#e6dcc0', 'Arial', bold=True, maxw=450)
    items = [('UNIFORM', 'Sleeves down after 1800. Sunglasses are not a uniform item, however good they look.'),
             ('DINING', 'The Sgt. Aldo Reyes Dining Facility closes at 1930. Taco Tuesday has moved to Thursday. Nobody knows why.'),
             ('MOTOR POOL', 'Tank 23 is back from repairs. Whoever parked it in the car wash, see the Sergeant Major.'),
             ('AVIATION', 'Helicopter flights over the Velvet Mirage are not “training.” This has been explained before.'),
             ('LOST AND FOUND', 'Lost: one helmet, size large. Found: one goat. Owner of goat report to S-1.'),
             ('GATE', 'Civilians asking to “just have a look at the tanks” are to be turned away politely, then firmly.'),
             ('RANGE', 'Range 3 is live Monday to Friday. Red flag up means live. Red flag down means also probably live. Ask.')]
    y = 162
    for h, t in items:
        c.text(36, y, h, 15, OLIVE, 'Arial Black')
        y += 22
        rows = wrap(t, 16, 528, 'Arial')
        for k, row in enumerate(rows):
            c.text(36, y + k * 21, row, 16, DARK, 'Arial')
        y += 21 * len(rows) + 16
        c.line(36, y - 10, 564, y - 10, '#c9c2a8', 1)
    c.rect(0, 800, 600, 50, OLIVE)
    c.text(300, 832, 'IRON IN THE SUN', 22, SAND, 'Arial Black', anchor='middle', ls=8)
    c.save('army-daily-notices', 'army notice', 'Noticeboards in Fort Redmesa barracks, the dining facility and the gate house',
           (0.6, 0.85), 'Olive and sand typed bulletin. The dining facility name, units and motto come from the game.')


ALL = [sign_crane, sign_water, sign_forklift, sign_hardhat, sign_voltage, sign_jetblast, sign_nosmoking,
       prison_rules, prison_visiting, army_restricted, army_range, army_bulletin]
