"""Posters, gig flyers, missing-cat notices, wanted sheets. Units: mm."""
import math, random
from lib import Canvas, measure, wrap


def cat_sitting(c, cx, by, s, col):
    """Seated cat seen from the side-front, base centre (cx, by), height ~ 100*s."""
    pts = [(-30, 0), (-34, -20), (-30, -45), (-20, -62), (-16, -70), (-19, -92), (-12, -84), (-4, -86), (4, -86), (12, -84),
           (19, -92), (16, -70), (20, -62), (26, -45), (30, -20), (28, 0)]
    c.poly([(cx + x * s, by + y * s) for x, y in pts], col)
    tail = [(26, -2), (40, -4), (52, -12), (56, -24), (52, -30), (48, -22), (42, -14), (30, -10)]
    c.poly([(cx + x * s, by + y * s) for x, y in tail], col)


def tabs(c, x0, x1, y, h, text, phone, size=3.2, col='#111'):
    """Tear-off strips along the bottom of a notice, text rotated."""
    n = int((x1 - x0) // 12)
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * w
        c.line(x, y, x, y + h, '#555', 0.25, dash='1.2 1.2')
        c.text(x + w / 2 + 1.2, y + h - 3, text, size, col, 'Arial', bold=True, rot=-90)
        c.text(x + w / 2 + 5.2, y + h - 3, phone, size, col, 'Arial', rot=-90)
    c.line(x0, y, x1, y, '#555', 0.25, dash='1.2 1.2')


def cat_biscuit():
    c = Canvas(210, 297, '#fbfaf6')
    c.text(105, 40, 'MISSING', 40, '#c21f1f', 'Arial Black', anchor='middle', maxw=190)
    c.text(105, 58, 'HAVE YOU SEEN BISCUIT?', 11, '#111', 'Arial', bold=True, anchor='middle', maxw=190)
    # the "photo": a grey cat on a blue sofa, printed at home
    c.rect(35, 66, 140, 92, '#8fa4b8')
    c.rect(35, 128, 140, 30, '#6b7f94')
    cat_sitting(c, 105, 150, 0.82, '#7d7d80')
    c.ellipse(91.5, 149, 6, 3, '#ffffff')      # the one white sock
    c.circle(100, 87, 1.6, '#e6d36a'); c.circle(110, 87, 1.6, '#e6d36a')
    c.rect(35, 66, 140, 92, 'none', stroke='#333', sw=0.6)
    y = c.para(18, 172, 'Small grey tabby, one white sock (front left). Answers to “Biscuit” or to the sound of a tin being opened anywhere within a mile.', 6, 174, lead=1.3, fam='Arial')
    y = c.para(18, y + 2, 'Last seen Thursday evening on Sage Street, near the bakery. Please check your sheds and garages. He is not allowed out. He knows this.', 6, 174, lead=1.3, fam='Arial')
    c.text(105, y + 8, 'He is friendly and will pretend to be starving. He is not.', 5.2, '#111', 'Arial', italic=True, anchor='middle', maxw=180)
    c.text(105, y + 22, 'PLEASE CALL 555-0149', 10, '#c21f1f', 'Arial Black', anchor='middle')
    tabs(c, 6, 204, 252, 45, 'BISCUIT', '555-0149')
    c.tape(30, 6, 34, 10, -8)
    c.tape(180, 6, 34, 10, 6)
    c.save('notice-missing-cat-biscuit', 'missing-cat notice', 'Lamp posts, bus shelters and noticeboards around Sage Street and the city',
           (0.21, 0.297), 'Home-printed A4 with tear-off tabs and tape. Matches the Herald brief about Biscuit.')


def cat_admiral():
    c = Canvas(210, 297, '#fff1a8')
    c.rect(8, 8, 194, 281, 'none', stroke='#111', sw=1.5)
    c.text(105, 36, 'LOST CAT', 30, '#111', 'Impact', anchor='middle', ls=2)
    c.text(105, 56, 'THE ADMIRAL', 18, '#111', 'Georgia', bold=True, anchor='middle', ls=1)
    c.rect(30, 64, 150, 96, '#ffffff', stroke='#111', sw=0.8)
    # a very large orange cat, lying down like a loaf
    c.ellipse(108, 128, 52, 26, '#e07f24')
    c.ellipse(64, 118, 22, 19, '#e07f24')
    c.poly([(48, 106), (50, 90), (60, 102)], '#e07f24'); c.poly([(68, 101), (78, 88), (80, 104)], '#e07f24')
    for k in range(5):
        c.rect(96 + k * 12, 105, 4, 24, '#c2621a')
    c.circle(58, 116, 1.8, '#111'); c.circle(70, 116, 1.8, '#111')
    c.poly([(158, 132), (176, 112), (180, 116), (164, 138)], '#e07f24')
    c.text(105, 156, 'Actual size: larger than shown', 4, '#555', 'Arial', italic=True, anchor='middle')
    facts = [('Colour:', 'orange, all over, aggressively.'), ('Size:', 'very large. Has been mistaken for a dog, twice.'),
             ('Answers to:', 'nothing. Has never answered to anything.'), ('Last seen:', 'Canyon Street, sitting on a car that was not his.'),
             ('Do not:', 'try to pick him up. You will need a friend, and a lift.')]
    y = 176
    for k, v in facts:
        c.text(20, y, k, 6.4, '#111', 'Arial', bold=True)
        for i, r in enumerate(wrap(v, 6.2, 128, 'Arial')):
            c.text(62, y + i * 8, r, 6.2, '#111', 'Arial')
        y += 8 * len(wrap(v, 6.2, 128, 'Arial')) + 3
    c.rect(20, y + 2, 170, 22, '#111')
    c.text(105, y + 17, 'REWARD $50  ·  555-0172', 11, '#fff1a8', 'Arial Black', anchor='middle', maxw=160)
    c.text(105, y + 32, 'Reward negotiable. He is heavy.', 5, '#111', 'Arial', italic=True, anchor='middle')
    c.staple(105, 4)
    c.save('notice-lost-cat-admiral', 'missing-cat notice', 'Noticeboards, laundromat window, Canyon Street lamp posts',
           (0.21, 0.297), 'Yellow copier paper, Impact title, a loaf-shaped orange cat drawn in.')


def cat_found():
    c = Canvas(148, 210, '#ffffff')
    for i in range(0, 210, 7):
        c.line(10, i + 20, 140, i + 20, '#a9c4e6', 0.3)
    c.line(20, 0, 20, 210, '#e7a0a0', 0.5)
    c.text(78, 26, 'FOUND!', 20, '#1a2f8c', 'Georgia', bold=True, italic=True, anchor='middle', rot=-2)
    lines = ['One black cat.', 'Has been living in my car', 'at the Ashford Parcel depot', 'for nine days.', '',
             'He is not mine.', 'He says otherwise.', '', 'Very clean. Eats crisps.', 'Rides well, hates reversing.', '',
             'If he is yours, please come', 'and get him from Shed 4,', 'ask for Ines (white van).']
    for i, l in enumerate(lines):
        c.text(26, 48 + i * 7, l, 5.4, '#1a2f8c', 'Georgia', italic=True, rot=-1)
    cat_sitting(c, 118, 196, 0.34, '#111')
    c.text(26, 200, 'P.S. He has a name now. It is Dent.', 4.2, '#1a2f8c', 'Georgia', italic=True)
    c.tape(74, 4, 30, 8, 3)
    c.save('notice-found-cat', 'missing-cat notice', 'Ashford Parcel depot noticeboard (Shed 4), port canteen',
           (0.148, 0.21), 'Handwritten-look note on lined pad paper, blue ink. Courier-job in-joke.')


def silhouette(c, cx, by, s, col):
    pts = [(-46, 0), (-44, -18), (-36, -30), (-16, -38), (-12, -46), (-16, -56), (-18, -72), (-12, -86), (0, -90), (12, -86),
           (18, -72), (16, -56), (12, -46), (16, -38), (36, -30), (44, -18), (46, 0)]
    c.poly([(cx + x * s, by + y * s) for x, y in pts], col)


def wanted_courier():
    c = Canvas(216, 279, '#f6f4ee')
    c.rect(0, 0, 216, 30, '#1d2a44')
    c.text(108, 13, 'SUNDOWN COUNTY SHERIFF’S DEPARTMENT', 7, '#ffffff', 'Arial', bold=True, anchor='middle', ls=0.6)
    c.text(108, 23, 'in cooperation with Ashford City Police', 5, '#c9d1e0', 'Arial', anchor='middle')
    c.text(108, 56, 'WANTED', 30, '#b3121b', 'Arial Black', anchor='middle', ls=3)
    c.text(108, 67, 'FOR QUESTIONING', 9, '#111', 'Arial', bold=True, anchor='middle', ls=2)
    # mugshot with height chart
    x0, y0 = 18, 76
    c.rect(x0, y0, 86, 104, '#d9d6cc')
    for k in range(9):
        yy = y0 + 8 + k * 11
        c.line(x0, yy, x0 + 86, yy, '#8c897f', 0.4)
        c.text(x0 + 3, yy - 1.2, str(72 - k * 3), 3, '#6d6a62', 'Arial')
    silhouette(c, x0 + 43, y0 + 104, 0.95, '#2c2c2c')
    c.text(x0 + 43, y0 + 52, '?', 26, '#d9d6cc', 'Arial Black', anchor='middle')
    c.rect(x0, y0, 86, 104, 'none', stroke='#111', sw=0.6)
    c.text(x0 + 43, y0 + 112, 'NO PHOTOGRAPH AVAILABLE', 4, '#111', 'Arial', bold=True, anchor='middle')
    facts = [('NAME', 'Unknown'), ('KNOWN AS', '“The Courier”'), ('HEIGHT', 'Average'), ('BUILD', 'Average'),
             ('VEHICLE', 'Anything with the keys left in'), ('LAST SEEN', 'Leaving Halcyon Tower, in a hurry'),
             ('ASSOCIATE', 'A man called Mason, who “just gives lifts”')]
    y = 84
    for k, v in facts:
        c.text(112, y, k, 4.4, '#6d6a62', 'Arial', bold=True)
        rows = wrap(v, 5.6, 92, 'Arial', bold=True)
        for i, r in enumerate(rows):
            c.text(112, y + 6.4 + i * 6.4, r, 5.6, '#111', 'Arial', bold=True)
        y += 8 + 6.4 * len(rows)
    y = c.para(18, 206, 'Wanted in connection with reckless driving on Ashford Boulevard, the theft of several vehicles, the unscheduled departure of an aircraft, and an incident involving a hot dog stand. Approach with caution, and preferably on foot: the subject is a much better driver than you.', 5.2, 180, lead=1.35, fam='Arial')
    c.rect(18, y + 2, 180, 20, '#b3121b')
    c.text(108, y + 16, 'REWARD $5,000', 13, '#ffffff', 'Arial Black', anchor='middle')
    c.text(108, y + 30, 'Call 555-0111. Callers may remain anonymous. The subject may not.', 4.4, '#111', 'Arial', italic=True, anchor='middle', maxw=180)
    c.save('wanted-the-courier', 'wanted sheet', 'Police station noticeboard, post office, sheriff’s cars, prison intake; appears after the player’s heat rises',
           (0.216, 0.279), 'Official US-letter bulletin about the player, with a blank silhouette. Mentions Mason.')


def wanted_leviathan():
    c = Canvas(300, 420, '#e9d8b4')
    r = random.Random(3)
    for _ in range(40):
        c.circle(r.uniform(0, 300), r.uniform(0, 420), r.uniform(4, 22), '#d9c49a', op=0.35)
    c.rect(10, 10, 280, 400, 'none', stroke='#3a2414', sw=3)
    c.rect(16, 16, 268, 388, 'none', stroke='#3a2414', sw=0.8)
    c.text(150, 72, 'WANTED', 62, '#3a2414', 'Georgia', bold=True, anchor='middle', ls=4, maxw=260)
    c.text(150, 96, 'DEAD SERIOUS', 14, '#7a2414', 'Impact', anchor='middle', ls=6)
    c.rect(40, 106, 220, 2, '#3a2414')
    c.text(150, 134, 'THE LEVIATHAN', 30, '#3a2414', 'Impact', anchor='middle', ls=2, maxw=240)
    c.text(150, 160, 'GANG', 26, '#3a2414', 'Impact', anchor='middle', ls=14)
    # the truck
    tx, ty = 52, 250
    c.rect(tx, ty - 58, 150, 58, '#3a2414')
    c.poly([(tx + 150, ty), (tx + 196, ty), (tx + 196, ty - 30), (tx + 182, ty - 50), (tx + 150, ty - 50)], '#3a2414')
    c.poly([(tx + 160, ty - 46), (tx + 180, ty - 46), (tx + 190, ty - 30), (tx + 160, ty - 30)], '#e9d8b4')
    for k in range(6):
        c.circle(tx + 16 + k * 31, ty + 4, 12, '#3a2414')
        c.circle(tx + 16 + k * 31, ty + 4, 4, '#e9d8b4')
    for k in range(5):
        c.rect(tx + 8 + k * 28, ty - 50, 18, 4, '#e9d8b4')
    c.rect(tx + 196, ty - 12, 8, 8, '#3a2414')
    c.text(150, 290, 'FOR ARMED ROBBERY, HIGHWAY', 11, '#3a2414', 'Georgia', bold=True, anchor='middle', maxw=250)
    c.text(150, 304, 'MENACE, & FAILURE TO SIGNAL', 11, '#3a2414', 'Georgia', bold=True, anchor='middle', maxw=250)
    c.text(150, 344, 'REWARD', 22, '#7a2414', 'Impact', anchor='middle', ls=8)
    c.text(150, 376, '$25,000', 36, '#3a2414', 'Georgia', bold=True, anchor='middle')
    c.text(150, 396, 'Information to the Sheriff, Coyote Wells. Do not attempt to stop the truck.', 6, '#3a2414', 'Georgia', italic=True, anchor='middle', maxw=250)
    c.save('wanted-leviathan-gang', 'wanted sheet', 'Coyote Wells, the highway bars, gas stations; old-style county poster',
           (0.3, 0.42), 'Woodtype frontier-style poster on tan stock. The truck is the Leviathan, drawn as a silhouette.')


def wanted_barstaff():
    c = Canvas(210, 297, '#1c1c1c')
    c.rect(10, 10, 190, 277, 'none', stroke='#d9a441', sw=1.2)
    c.text(105, 52, 'WANTED', 38, '#d9a441', 'Georgia', bold=True, anchor='middle', ls=4, maxw=170)
    c.text(105, 70, 'BAR STAFF', 16, '#f3ead8', 'Arial Black', anchor='middle', ls=4)
    c.text(105, 88, 'at the Ironwood Tavern', 8, '#f3ead8', 'Georgia', italic=True, anchor='middle')
    # bottle and glass
    c.rect(78, 100, 14, 8, '#d9a441'); c.poly([(76, 108), (94, 108), (98, 124), (98, 170), (72, 170), (72, 124)], '#d9a441')
    c.rect(75, 134, 20, 16, '#1c1c1c')
    c.text(85, 145, 'RYE', 5, '#d9a441', 'Arial Black', anchor='middle')
    c.poly([(112, 138), (138, 138), (135, 170), (115, 170)], 'none', stroke='#d9a441', sw=1.4)
    c.rect(115, 150, 20, 18, '#d9a441', op=0.6)
    c.text(105, 190, 'YOU MUST BE ABLE TO:', 7, '#d9a441', 'Arial', bold=True, anchor='middle', ls=1)
    for i, t in enumerate(['Pour.', 'Listen.', 'Duck.']):
        c.text(105, 206 + i * 12, t, 10, '#f3ead8', 'Georgia', bold=True, anchor='middle')
    c.text(105, 250, 'Nights and weekends. Tips good, stories better.', 6, '#f3ead8', 'Arial', anchor='middle', maxw=180)
    c.text(105, 262, 'Apply at the bar. Not during a fight.', 6, '#f3ead8', 'Arial', anchor='middle')
    c.text(105, 278, 'No previous experience required. Previous convictions considered.', 4.4, '#9a9285', 'Arial', italic=True, anchor='middle', maxw=180)
    c.save('wanted-bar-staff', 'wanted sheet', 'Ironwood Tavern window and toilet door; a job advert rather than a police bulletin',
           (0.21, 0.297), 'Gold on black. The Ironwood Tavern is one of the game’s bars.')


def gig_moths():
    c = Canvas(148, 210, '#ff5fa2')
    r = random.Random(11)
    for _ in range(160):
        c.rect(r.uniform(0, 148), r.uniform(0, 210), r.uniform(0.4, 1.4), 0.5, '#7a1b4a', op=0.5)
    # a big moth
    cx, cy = 74, 96
    for sgn in (-1, 1):
        c.poly([(cx, cy - 6), (cx + sgn * 58, cy - 40), (cx + sgn * 64, cy - 6), (cx + sgn * 30, cy + 6)], '#111')
        c.poly([(cx, cy + 2), (cx + sgn * 44, cy + 16), (cx + sgn * 38, cy + 46), (cx + sgn * 10, cy + 28)], '#111')
        c.circle(cx + sgn * 38, cy - 18, 9, '#ff5fa2'); c.circle(cx + sgn * 38, cy - 18, 4, '#111')
    c.ellipse(cx, cy + 6, 5, 26, '#111')
    c.poly([(cx - 2, cy - 18), (cx - 14, cy - 40), (cx - 12, cy - 41), (cx, cy - 20)], '#111')
    c.poly([(cx + 2, cy - 18), (cx + 14, cy - 40), (cx + 12, cy - 41), (cx, cy - 20)], '#111')
    c.text(74, 30, 'MOJAVE MOTHS', 22, '#111', 'Impact', anchor='middle', ls=1, maxw=134)
    c.text(74, 42, 'LIVE AT THE RUSTY SPUR', 8, '#111', 'Arial Black', anchor='middle', maxw=134)
    c.rect(10, 152, 128, 16, '#111')
    c.text(74, 164, 'SATURDAY  ·  9 PM  ·  $5', 10, '#ff5fa2', 'Arial Black', anchor='middle', maxw=122)
    c.text(74, 178, 'with special guests DEAD BATTERIES', 6, '#111', 'Arial', bold=True, anchor='middle')
    c.text(74, 188, 'No cover before nine. Bring boots.', 5, '#111', 'Arial', anchor='middle')
    c.text(74, 202, 'The band would like to apologise in advance for the second set.', 3.4, '#111', 'Arial', italic=True, anchor='middle', maxw=134)
    c.staple(12, 6, 30); c.staple(136, 6, -20)
    c.save('gig-flyer-mojave-moths', 'gig flyer', 'Rusty Spur door, telephone poles along the highway, record shop window',
           (0.148, 0.21), 'Photocopied A5 on fluorescent pink with toner speckle. Band names are already on signs in the game.')


def gig_karaoke():
    c = Canvas(148, 210, '#14213d')
    for i in range(12):
        a = math.radians(i * 30)
        c.poly([(74, 90), (74 + 120 * math.cos(a), 90 + 120 * math.sin(a)), (74 + 120 * math.cos(a + 0.26), 90 + 120 * math.sin(a + 0.26))], '#1d2f55')
    # microphone
    c.circle(74, 72, 16, '#c9ccd6'); c.circle(74, 72, 16, 'none', stroke='#8c90a0', sw=1)
    for k in range(-2, 3):
        c.line(74 + k * 6, 58, 74 + k * 6, 86, '#8c90a0', 0.5)
    c.poly([(66, 86), (82, 86), (78, 120), (70, 120)], '#2b2b2b')
    c.poly([(74, 120), (72, 132), (90, 150)], None, stroke='#2b2b2b', sw=1.4, closed=False)
    c.text(74, 30, 'KARAOKE', 26, '#ffd23f', 'Impact', anchor='middle', ls=2, stroke='#c0392b', sw=1.6)
    c.text(74, 42, 'EVERY TUESDAY AT THE IRONWOOD TAVERN', 5.6, '#ffffff', 'Arial', bold=True, anchor='middle', maxw=134)
    c.text(74, 160, 'Sing badly. Drink responsibly.', 8, '#ffd23f', 'Georgia', bold=True, italic=True, anchor='middle', maxw=134)
    c.text(74, 172, 'Your host: DJ Coyote  ·  Starts 8 PM', 6, '#ffffff', 'Arial', anchor='middle')
    c.text(74, 182, 'Prize for the worst song: another song.', 6, '#ffffff', 'Arial', anchor='middle')
    c.text(74, 200, 'The management reserves the right to unplug the microphone.', 3.6, '#9fa8c0', 'Arial', italic=True, anchor='middle', maxw=134)
    c.save('gig-flyer-karaoke', 'gig flyer', 'Ironwood Tavern noticeboard and toilets; city bars',
           (0.148, 0.21), 'Navy sunburst, yellow-and-red outlined title, chrome microphone.')


def gig_fightnight():
    c = Canvas(356, 559, '#f1e6cc')
    c.text(178, 122, 'FIGHT', 104, '#b3121b', 'Impact', anchor='middle', ls=4, maxw=320)
    c.text(178, 222, 'NIGHT', 104, '#111', 'Impact', anchor='middle', ls=4, maxw=320)
    c.text(178, 256, 'AT THE RUSTY SPUR', 22, '#111', 'Arial Black', anchor='middle', ls=1, maxw=320)
    c.text(178, 284, 'SATURDAY · 8 PM SHARP', 22, '#b3121b', 'Georgia', bold=True, anchor='middle', maxw=320)
    c.rect(18, 296, 320, 3, '#111')
    c.text(178, 322, 'MAIN EVENT · TEN ROUNDS', 14, '#111', 'Arial', bold=True, anchor='middle', ls=2)
    y = 364
    c.text(92, y, '“IRON” RUTH', 26, '#111', 'Impact', anchor='middle', maxw=140)
    c.text(92, y + 30, 'MENDEZ', 32, '#b3121b', 'Impact', anchor='middle', maxw=140)
    c.text(178, y + 16, 'VS.', 22, '#111', 'Georgia', bold=True, italic=True, anchor='middle')
    c.text(264, y, '“GENTLE” BO', 26, '#111', 'Impact', anchor='middle', maxw=140)
    c.text(264, y + 30, 'KOWAL', 32, '#b3121b', 'Impact', anchor='middle', maxw=140)
    c.text(92, y + 46, 'Coyote Wells', 9, '#111', 'Georgia', italic=True, anchor='middle')
    c.text(264, y + 46, 'Ashford Docks', 9, '#111', 'Georgia', italic=True, anchor='middle')
    c.rect(18, 424, 320, 3, '#111')
    for i, t in enumerate(['PLUS FOUR SUPPORTING BOUTS', 'Local favourites  ·  One grudge match  ·  One apology',
                           'Ringside $20  ·  Standing $5  ·  Parking lot: free, but no fighting in it']):
        c.text(178, 450 + i * 20, t, 15 if i == 0 else 11, '#111', 'Arial', bold=(i == 0), anchor='middle', maxw=320)
    c.rect(0, 520, 356, 39, '#111')
    c.text(178, 545, 'COLD BEER  ·  HOT FOOD  ·  NO REFUNDS', 14, '#f1e6cc', 'Arial Black', anchor='middle', ls=2, maxw=330)
    c.save('gig-poster-fight-night', 'gig flyer', 'Rusty Spur walls, highway poles, the prison yard (smuggled copy)',
           (0.356, 0.559), 'Letterpress boxing-poster style: stacked woodtype, red and black on cream. Window-card size.')


def gig_kidmercury():
    c = Canvas(148, 210, '#0b0b12')
    # neon horizon stripes behind a spinning record
    for i in range(10):
        y = 52 + i * 7
        c.rect(0, y, 148, 3 + i * 0.25, ['#ff2fb3', '#7a3cff', '#2fd8ff'][i % 3], op=0.35 + 0.05 * i)
    c.circle(74, 78, 46, '#050507')
    for k in range(6):
        c.circle(74, 78, 42 - k * 4, 'none', stroke='#22222c', sw=0.6)
    c.circle(74, 78, 15, '#ff2fb3')
    c.circle(74, 78, 2, '#0b0b12')
    c.text(74, 74, 'KID', 5, '#0b0b12', 'Arial Black', anchor='middle')
    c.text(74, 88, '45 RPM', 3.2, '#0b0b12', 'Arial', bold=True, anchor='middle')
    c.poly([(34, 60), (44, 52), (50, 58)], '#ffffff', op=0.25)
    c.text(74, 22, 'LIVE DJ', 10, '#2fd8ff', 'Arial Black', anchor='middle', ls=3)
    c.text(74, 146, 'KID MERCURY', 22, '#ff2fb3', 'Impact', anchor='middle', ls=2, maxw=120)
    c.text(74, 166, 'Velvet Mirage', 13, '#e8c06a', 'Georgia', bold=True, italic=True, anchor='middle')
    c.text(74, 177, 'FRIDAY  ·  10 PM TILL 4 AM', 6.4, '#ffffff', 'Arial', bold=True, anchor='middle', ls=1)
    c.text(74, 186, 'Bottle service  ·  VIP lounge  ·  21+', 5.4, '#c9c9d6', 'Arial', anchor='middle')
    c.text(74, 196, 'Dress code enforced. The doorman has seen your shoes.', 4.2, '#c9c9d6', 'Arial', italic=True, anchor='middle', maxw=134)
    c.text(74, 205, 'Free entry before 11 with this flyer', 4.6, '#e8c06a', 'Arial', bold=True, anchor='middle')
    c.save('gig-flyer-kid-mercury', 'gig flyer', 'Handed out on the city avenue; car windscreens; club entrance',
           (0.148, 0.21), 'Glossy club flyer: neon horizon stripes behind a record, Velvet Mirage gold script. Kid Mercury is a game name.')


def poster_tourism():
    c = Canvas(600, 900)
    cols = ['#f7d9a6', '#f5c88c', '#f2b474', '#ee9d62', '#e58358', '#d76a52']
    for i, col in enumerate(cols):
        c.rect(0, i * 85, 600, 86, col)
    c.circle(300, 470, 150, '#fff0c4')
    for i in range(6):
        c.rect(150, 400 + i * 18, 300, 6, cols[min(5, 2 + i // 2)])
    # the tower and the city
    c.poly([(380, 520), (380, 200), (392, 186), (392, 160), (402, 150), (406, 120), (410, 150), (420, 160), (420, 186), (432, 200), (432, 520)], '#2f3a5a')
    r = random.Random(1)
    x = 30
    while x < 570:
        w = r.uniform(30, 60); h = r.uniform(40, 170)
        if not (360 < x < 450):
            c.rect(x, 520 - h, w, h, '#3d4a6c')
        x += w + 4
    c.rect(0, 520, 600, 380, '#2c6480')
    for i in range(10):
        y = 540 + i * 22
        c.poly([(0, y), (600, y + 4), (600, y + 7), (0, y + 3)], '#3d7c99', op=0.7)
    # the desert on the left, a mesa
    c.poly([(0, 520), (0, 430), (40, 430), (60, 455), (140, 460), (170, 520)], '#b4623c')
    # sailboat
    c.poly([(470, 640), (470, 560), (520, 640)], '#ffffff')
    c.poly([(440, 645), (530, 645), (515, 660), (452, 660)], '#1d2b45')
    for k in range(3):
        bx, by = 120 + k * 50, 300 + (k % 2) * 30
        c.poly([(bx - 14, by), (bx - 6, by - 6), (bx, by), (bx + 6, by - 6), (bx + 14, by)], None, stroke='#2f3a5a', sw=3, closed=False)
    c.rect(0, 700, 600, 200, '#1d2b45')
    c.text(300, 780, 'ASHFORD CITY', 76, '#f7d9a6', 'Arial Black', anchor='middle', ls=4, maxw=560)
    c.text(300, 830, 'WHERE THE DESERT MEETS THE SEA', 26, '#ffffff', 'Arial', bold=True, anchor='middle', ls=5, maxw=560)
    c.text(300, 876, 'Ashford City Visitors’ Bureau  ·  Mind the gulls. They are organised.', 13, '#9fb3cc', 'Georgia', italic=True, anchor='middle')
    c.save('poster-ashford-tourism', 'poster', 'Airport arrivals hall, Halcyon Tower lobby, bus shelters, hotel rooms',
           (0.6, 0.9), 'Vintage travel-poster style: desert sunset, Halcyon Tower, harbour in port blue, sailboat and gulls.')


def poster_lockit():
    c = Canvas(420, 594, '#ffffff')
    c.rect(0, 0, 420, 594, '#0f2d52')
    c.rect(20, 20, 380, 360, '#f2c230')
    # a key
    c.circle(150, 200, 70, '#0f2d52'); c.circle(150, 200, 30, '#f2c230')
    c.rect(210, 186, 160, 28, '#0f2d52')
    for k in range(3):
        c.rect(300 + k * 24, 214, 14, 26 + (k % 2) * 14, '#0f2d52')
    c.text(210, 440, 'LOCK IT.', 58, '#ffffff', 'Arial Black', anchor='middle')
    c.text(210, 492, 'POCKET THE KEY.', 40, '#f2c230', 'Arial Black', anchor='middle', maxw=380)
    c.text(210, 526, '212 cars were stolen in Ashford City last month.', 14, '#ffffff', 'Arial', bold=True, anchor='middle', maxw=380)
    c.text(210, 546, '41 of them had the keys in. Three were still running.', 14, '#ffffff', 'Arial', anchor='middle', maxw=380)
    c.text(210, 578, 'ASHFORD CITY POLICE  ·  Don’t make it easy. Make it a walk.', 11, '#9fb3cc', 'Arial', bold=True, anchor='middle', maxw=380)
    c.save('poster-lock-it', 'poster', 'Car parks, Halcyon Tower garage, bus shelters, police station',
           (0.42, 0.594), 'Public safety poster, navy and yellow, big key. Telling for a game about stealing cars.')


def poster_film():
    c = Canvas(690, 1020, '#120c0a')
    # heat haze road to a vanishing point, sun
    c.circle(345, 440, 190, '#c2401f')
    for i in range(8):
        c.rect(120, 360 + i * 22, 450, 7 + i * 0.8, '#120c0a')
    c.poly([(0, 620), (690, 620), (690, 1020), (0, 1020)], '#2a1a12')
    c.poly([(330, 620), (360, 620), (560, 1020), (130, 1020)], '#3c2a20')
    for i in range(6):
        y0 = 640 + i * i * 9
        if 730 < y0 < 812:
            continue
        c.poly([(343, y0), (347, y0), (349 + i, y0 + 10 + i * 4), (341 - i, y0 + 10 + i * 4)], '#e8b85a')
    # lone car silhouette with tail lights
    c.rect(318, 600, 54, 20, '#000000', rx=4); c.rect(326, 588, 38, 14, '#000000', rx=4)
    c.rect(320, 606, 8, 4, '#ff2a1a'); c.rect(362, 606, 8, 4, '#ff2a1a')
    c.text(345, 56, 'COLE VARGA    IMOGEN SATO    WALTER BRECK', 20, '#e8d9c0', 'Arial', bold=True, anchor='middle', ls=3, maxw=620)
    c.text(345, 196, 'HEAT', 120, '#f2e6cf', 'Georgia', bold=True, anchor='middle', ls=30)
    c.text(345, 290, 'SHIMMER', 92, '#f2e6cf', 'Georgia', bold=True, anchor='middle', ls=18, maxw=640)
    c.text(345, 760, 'SOME ROADS DON’T END.', 30, '#e8b85a', 'Arial', bold=True, anchor='middle', ls=6)
    c.text(345, 800, 'THEY JUST GET HOTTER.', 30, '#e8b85a', 'Arial', bold=True, anchor='middle', ls=6)
    credits = ('DUST & EMBER PICTURES presents a MESA LIGHT production  COLE VARGA  IMOGEN SATO  “HEAT SHIMMER”  WALTER BRECK as THE SHERIFF  '
               'music by ANSEL ORTEGA  edited by PRIYA HALLORAN  director of photography TOMAS LINDQVIST  written by JUNE CALDER and ROSS ABERNATHY  '
               'produced by MARGO FENWICK  directed by ELLIS ROURKE')
    y = 900
    for r in wrap(credits, 11, 600, 'Arial'):
        c.text(345, y, r, 11, '#bfae96', 'Arial', anchor='middle', sx=0.82)
        y += 13
    c.text(345, 990, 'NOW SHOWING  ·  NO ONE UNDER 17 WITHOUT A GOOD EXCUSE', 16, '#f2e6cf', 'Arial Black', anchor='middle', maxw=620)
    c.save('poster-film-heat-shimmer', 'poster', 'Cinema frames, bus shelters, video-shop window',
           (0.69, 1.02), 'One-sheet for an invented desert thriller; condensed credit block with invented names. Dust & Ember is a game sign name.')


ALL = [cat_biscuit, cat_admiral, cat_found, wanted_courier, wanted_leviathan, wanted_barstaff,
       gig_moths, gig_karaoke, gig_fightnight, gig_kidmercury, poster_tourism, poster_lockit, poster_film]
