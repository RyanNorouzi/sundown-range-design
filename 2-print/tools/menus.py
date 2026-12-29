"""Bar menus, price lists, timetables. Units: mm."""
import math, random
from lib import Canvas, measure, wrap


def dots(c, x0, x1, y, col, size):
    """Leader dots between an item and its price."""
    if x1 - x0 < size:
        return
    n = int((x1 - x0) / (size * 0.55))
    c.text(x0, y, '.' * n, size, col, 'Arial', tl=x1 - x0)


def priced(c, x, y, w, item, price, size, col, fam='Arial', bold=False, italic=False, desc=None, dcol=None, dsize=None):
    c.text(x, y, item, size, col, fam, bold=bold, italic=italic)
    c.text(x + w, y, price, size, col, fam, bold=bold, anchor='end')
    a = x + measure(item, size, fam, bold, italic) + size * 0.4
    b = x + w - measure(price, size, fam, bold) - size * 0.4
    dots(c, a, b, y, col, size)
    if desc:
        ds = dsize or size * 0.72
        rows = wrap(desc, ds, w - size * 3, fam, False, True)
        for i, r in enumerate(rows):
            c.text(x, y + ds * 1.35 * (i + 1), r, ds, dcol or col, fam, italic=True)
        return y + ds * 1.35 * len(rows)
    return y


def menu_velvet():
    c = Canvas(300, 450, '#120a10')
    c.rect(10, 10, 280, 430, 'none', stroke='#e8c06a', sw=1.2)
    c.rect(15, 15, 270, 420, 'none', stroke='#e8c06a', sw=0.4)
    c.text(150, 62, 'Velvet Mirage', 38, '#e8c06a', 'Georgia', bold=True, italic=True, anchor='middle', maxw=250)
    c.text(150, 80, 'COCKTAILS  ·  WINE  ·  BOTTLE SERVICE', 8, '#f3e6d0', 'Arial', anchor='middle', ls=2)
    c.rect(110, 90, 80, 0.8, '#e8c06a')
    items = [('Mirage Martini', '$16', 'Gin, dry vermouth, a twist, and a view of something that may not be there.'),
             ('Midnight Margarita', '$15', 'Tequila, lime, smoked salt. Tastes better after midnight; most things do.'),
             ('Neon Mule', '$14', 'Vodka, ginger beer, lime, glows faintly under the stage lights.'),
             ('The Velvet Rope', '$18', 'Bourbon, cherry, bitters. You may not be on the list, but this is.'),
             ('Desert Rose Spritz', '$13', 'Sparkling wine, blood orange, a single rose petal, decorative.'),
             ('Old Tom Collins', '$14', 'Old Tom gin, lemon, soda. Older than the club; better behaved.')]
    y = 116
    for name, p, d in items:
        y = priced(c, 30, y, 240, name, p, 10.5, '#f3e6d0', 'Georgia', bold=True, desc=d, dcol='#bfa98a', dsize=7) + 21
    c.rect(110, y - 4, 80, 0.8, '#e8c06a')
    c.text(150, y + 10, 'BOTTLE SERVICE', 9, '#e8c06a', 'Arial', bold=True, anchor='middle', ls=2)
    y += 26
    for name, p in [('House Champagne', '$180'), ('Reserve Champagne', '$420'), ('Vodka, with mixers and sparklers', '$260')]:
        priced(c, 30, y, 240, name, p, 9, '#f3e6d0', 'Georgia')
        y += 15
    c.text(150, 426, 'Gratuity is not included. Neither is a ride home; ask the doorman for a Copper Cab.', 5.4, '#8a7a66', 'Arial', italic=True, anchor='middle', maxw=260)
    c.save('menu-velvet-mirage-cocktails', 'bar menu', 'Velvet Mirage tables and bar top, VIP lounge',
           (0.3, 0.45), 'Black and gold menu card; drink names follow the ones already in the club.')


def menu_ironwood():
    c = Canvas(900, 1200, '#5b3a22')
    c.rect(40, 40, 820, 1120, '#25292a')
    r = random.Random(5)
    for _ in range(60):       # chalk smudges
        c.ellipse(r.uniform(60, 840), r.uniform(60, 1140), r.uniform(20, 90), r.uniform(6, 20), '#ffffff', op=0.03)
    chalk = '#ecebe4'
    c.text(450, 135, 'IRONWOOD', 96, chalk, 'Georgia', bold=True, anchor='middle', ls=10, maxw=760)
    c.text(450, 188, '~ TAVERN ~', 40, '#e9c46a', 'Georgia', italic=True, anchor='middle', ls=6)
    c.line(150, 215, 750, 215, chalk, 3)
    y = 275
    c.text(100, y, 'ON TAP', 44, '#e9c46a', 'Georgia', bold=True, italic=True)
    y += 52
    for name, p in [('Rustwater Lager', '4.50'), ('Six Dry Miles Pale Ale', '5.25'), ('Mesa Stout', '5.50'), ('Whatever Earl brewed', '3.00')]:
        priced(c, 110, y, 680, name, p, 34, chalk, 'Georgia', italic=True)
        y += 50
    y += 16
    c.text(100, y, 'SPIRITS', 44, '#e9c46a', 'Georgia', bold=True, italic=True)
    y += 52
    for name, p in [('Rye, neat', '6.00'), ('Rye, with ice', '6.00'), ('Rye, with a question', '6.50'), ('Mezcal', '7.00')]:
        priced(c, 110, y, 680, name, p, 34, chalk, 'Georgia', italic=True)
        y += 50
    y += 16
    c.text(100, y, 'FOOD', 44, '#e9c46a', 'Georgia', bold=True, italic=True)
    y += 52
    for name, p in [('Chili: mild, hot, or Earl’s', '7.00'), ('Pickled egg (a dare)', '1.00'), ('Bowl of peanuts', 'free*')]:
        priced(c, 110, y, 680, name, p, 34, chalk, 'Georgia', italic=True)
        y += 50
    c.text(450, 1080, 'NO TABS. EVER.', 48, chalk, 'Georgia', bold=True, anchor='middle', ls=4)
    c.text(450, 1124, '*peanuts are free; the shells go on the floor, not at the band', 22, chalk, 'Georgia', italic=True, anchor='middle', maxw=740)
    c.save('menu-ironwood-tavern-chalkboard', 'bar menu', 'Behind the bar at the Ironwood Tavern (highway bar)',
           (0.9, 1.2), 'Hand-chalked look on a wood-framed blackboard. NO TABS. EVER. and Rustwater are signs already in the game.')


def menu_rustyspur():
    c = Canvas(600, 800, '#3a2a1e')
    c.rect(24, 24, 552, 752, '#141414')
    for y in range(40, 770, 12):
        c.line(30, y, 570, y, '#202020', 1.2)
    white = '#f4f4f0'
    c.text(300, 96, 'THE RUSTY SPUR', 52, white, 'Arial Black', anchor='middle', maxw=520)
    c.text(300, 136, 'HAPPY HOUR 4-6  ALL DRINKS $1 OFF', 22, '#e74c3c', 'Arial Black', anchor='middle', maxw=520)
    rows = [('DRAFT BEER', '4'), ('BOTTLED BEER', '5'), ('WELL DRINKS', '6'), ('TEQUILA SHOT', '5'), ('WHISKEY SHOT', '5'),
            ('SODA OR WATER', '2'), ('HOT DOG', '3'), ('NACHO CUP', '4'), ('FRIES', '3')]
    y = 200
    for name, p in rows:
        c.text(70, y, name, 30, white, 'Arial Black')
        c.text(530, y, p, 30, white, 'Arial Black', anchor='end')
        y += 52
    c.text(300, y + 26, 'FIGHT NIGHT SATURDAY', 26, '#e74c3c', 'Arial Black', anchor='middle', maxw=520)
    c.text(300, y + 66, 'NO SHIRT NO SHOES NO CHANCE', 22, white, 'Arial Black', anchor='middle', maxw=520)
    c.text(300, y + 100, 'WE ARE OUT OF LETTER E SO DONT ASK', 16, white, 'Arial Black', anchor='middle', maxw=520)
    c.save('menu-rusty-spur-letterboard', 'bar menu', 'Wall behind the bar at the Rusty Spur (highway bar)',
           (0.6, 0.8), 'Black felt letterboard with white plastic letters; the last line jokes about missing letters (and has no apostrophe, on purpose).')


def price_cab():
    c = Canvas(200, 140, '#ffffff')
    c.rect(0, 0, 200, 30, '#b8632f')
    c.text(100, 20, 'COPPER CAB  ·  FARES', 13, '#ffffff', 'Arial Black', anchor='middle', maxw=190)
    rows = [('Flag fare (on entry)', '$3.20'), ('Each 1/5 mile', '$0.55'), ('Each minute waiting', '$0.40'), ('Airport surcharge', '$4.00'),
            ('Each extra passenger', '$1.00'), ('Luggage', 'free'), ('Soiling the cab', '$100.00')]
    y = 44
    for a, b in rows:
        priced(c, 12, y, 176, a, b, 7.2, '#111')
        y += 11
    c.rect(0, 122, 200, 18, '#1a1410')
    c.text(100, 130, 'Licence 0471  ·  Complaints: 555-0142  ·  Compliments: also 555-0142', 4.8, '#f6e7c8', 'Arial', anchor='middle', maxw=190)
    c.text(100, 137, 'The driver chooses the music. You choose the tip.', 4.6, '#d8b79a', 'Arial', italic=True, anchor='middle')
    c.save('price-copper-cab-fares', 'price list', 'Rear side window and partition of every Copper Cab; taxi rank post',
           (0.2, 0.14), 'Window fare card. Flag fare matches the Herald story ($3.20).')


def price_baysupply():
    c = Canvas(210, 297, '#f3efe2')
    c.rect(0, 0, 210, 40, '#1f3550')
    c.text(105, 20, 'BAY SUPPLY CO.', 16, '#ffffff', 'Arial Black', anchor='middle', ls=2)
    c.text(105, 32, 'Ship chandlers  ·  North Quay  ·  Price list, this season', 6, '#c9d6e6', 'Arial', anchor='middle')
    sections = [('AT THE QUAY', [('Diesel, marine, per gallon', '4.85'), ('Fresh water, per 100 gallons', '6.00'),
                                  ('Block ice, 25 lb', '5.50'), ('Bait, frozen, per box', '9.00')]),
                ('ROPE & HARDWARE', [('Mooring line, 3/4 in., per fathom', '7.20'), ('Shackle, galvanised', '3.40'),
                                     ('Fender, medium', '38.00'), ('Rivets, per hundred', '11.00'), ('Duct tape (the good one)', '8.50')]),
                ('DELIVERED TO YOUR VESSEL', [('Provisions crate, crew of 6', '140.00'), ('Spare parts, “as available”', 'ask'),
                                               ('Delivery in the bay, per run', '25.00'), ('Delivery in a storm', '250.00')])]
    y = 60
    for h, rows in sections:
        c.rect(14, y - 7, 182, 10, '#d9d1bb')
        c.text(18, y, h, 6.8, '#1f3550', 'Arial', bold=True, ls=1)
        y += 12
        for a, b in rows:
            priced(c, 18, y, 174, a, b, 6.4, '#222')
            y += 11.5
        y += 13
    c.text(105, 270, 'Accounts settled on the first of the month. Unpaid accounts settled by Earl.', 5.2, '#1f3550', 'Arial', italic=True, anchor='middle', maxw=190)
    c.text(105, 282, 'We do not ask what you are carrying. We charge by the crate.', 5.2, '#1f3550', 'Arial', italic=True, anchor='middle', maxw=190)
    c.staple(20, 6, 0)
    c.save('price-bay-supply-co', 'price list', 'Bay Supply Co. counter, pinned by the till; the harbour-runner job board',
           (0.21, 0.297), 'Typed chandlery price list on cream with navy headings and leader dots.')


def price_jackal():
    c = Canvas(300, 420, '#151515')
    c.rect(0, 0, 300, 70, '#f0b429')
    c.text(150, 44, 'JACKAL CUSTOMS', 30, '#151515', 'Impact', anchor='middle', ls=3)
    c.text(150, 62, 'SERVICE MENU', 10, '#151515', 'Arial Black', anchor='middle', ls=4)
    rows = [('Full respray, any colour', '$1,200'), ('Respray, same colour, “fresh”', '$900'), ('Window tint, dark', '$250'),
            ('Window tint, very dark', '$400'), ('New plates', 'ask Teo'), ('Engine number', 'what engine number?'),
            ('Dent removal', '$150'), ('Dent explanation', '$50'), ('Same-day job', 'double'), ('Job we never did', 'triple')]
    y = 100
    for a, b in rows:
        priced(c, 22, y, 256, a, b, 11, '#f4f4f0')
        y += 24
    c.rect(22, 352, 256, 2, '#f0b429')
    c.text(150, 376, 'CASH ONLY  ·  NO RECEIPTS  ·  NO PHOTOS', 12, '#f0b429', 'Arial Black', anchor='middle', maxw=256)
    c.text(150, 400, 'Customer cars are left at the owner’s risk. So are customers.', 7, '#8c8c8c', 'Arial', italic=True, anchor='middle', maxw=256)
    c.save('price-jackal-customs', 'price list', 'Inside the Jackal Customs chop shop, by the office door',
           (0.3, 0.42), 'Shady price board: yellow header on black. Pairs with billboard 20.')


def price_commissary():
    c = Canvas(216, 279, '#f7f7f2')
    c.rect(12, 12, 192, 30, 'none', stroke='#111', sw=0.8)
    c.text(108, 24, 'SUNDOWN COUNTY PRISON', 9, '#111', 'Arial', bold=True, anchor='middle', ls=1)
    c.text(108, 36, 'COMMISSARY PRICE LIST  ·  FORM C-12', 7, '#111', 'Arial', anchor='middle')
    head = ['ITEM', 'CODE', 'PRICE']
    rows = [('Instant noodle soup, chicken', '101', '0.45'), ('Instant noodle soup, chili', '102', '0.45'),
            ('Instant noodle soup, “beef”', '103', '0.45'), ('Instant coffee, 4 oz', '110', '3.10'),
            ('Peanut butter, 16 oz', '121', '2.80'), ('Tortillas, 10 count', '124', '1.75'), ('Honey bun', '130', '0.90'),
            ('Playing cards', '140', '1.50'), ('Stamped envelope', '150', '0.75'), ('Writing pad', '151', '1.10'),
            ('Pencil, short', '152', '0.15'), ('Soap', '160', '0.60'), ('Toothbrush, short handle', '161', '0.50'),
            ('Shower sandals', '170', '2.40'), ('Radio batteries, AA x2', '180', '1.30')]
    x0, cw = 16, [128, 26, 30]
    y = 56
    c.rect(x0, y - 7, sum(cw), 10, '#111')
    xx = x0
    for i, h in enumerate(head):
        c.text(xx + 2 if i == 0 else xx + cw[i] - 2, y, h, 6, '#ffffff', 'Arial', bold=True, anchor='start' if i == 0 else 'end')
        xx += cw[i]
    y += 10
    for k, (a, code, p) in enumerate(rows):
        if k % 2 == 0:
            c.rect(x0, y - 6.6, sum(cw), 9, '#e6e6de')
        c.text(x0 + 2, y, a, 6, '#111', 'Arial')
        c.text(x0 + cw[0] + cw[1] - 2, y, code, 6, '#111', 'Arial', anchor='end')
        c.text(x0 + sum(cw) - 2, y, p, 6, '#111', 'Arial', anchor='end')
        y += 9
    y = c.para(16, y + 10, 'Orders are filled on Tuesdays. Spending limit $60 per week. Soups may not be used as currency, as stakes, as payment for laundry, or as a building material.', 5.6, 184, lead=1.35)
    c.text(16, y + 8, 'By order of the Warden. Prices subject to change without notice, or reason.', 5, '#444', 'Arial', italic=True)
    c.save('price-prison-commissary', 'price list', 'Prison commissary window, cell-block noticeboard',
           (0.216, 0.279), 'Photocopied form, zebra table. Soups are money in the game’s prison; this nods to it.')


def timetable_route4():
    c = Canvas(500, 700, '#ffffff')
    c.rect(0, 0, 500, 90, '#0e6b5c')
    c.circle(60, 45, 30, '#ffffff')
    c.text(60, 60, '4', 44, '#0e6b5c', 'Arial Black', anchor='middle')
    c.text(110, 40, 'HARBOUR  ↔  AIRPORT', 26, '#ffffff', 'Arial Black', maxw=370)
    c.text(110, 68, 'Ashford City Transit  ·  Weekdays  ·  From this stop: CENTRAL ST', 12, '#d8efe9', 'Arial', bold=True, maxw=370)
    stops = ['Ashford Port, North Gate', 'Marina', 'Halcyon Tower', 'Central St', 'Copper St', 'Ashford Blvd & Mesa St', 'Juniper St', 'Airport']
    times = [[5, 50], [6, 20], [6, 50], [7, 15], [7, 35], [7, 55], [8, 20], [9, 0], [10, 0], [11, 0], [12, 0], [13, 0], [14, 0], [15, 0], [16, 0], [16, 30], [17, 0], [17, 30], [18, 0], [19, 0], [20, 30], [22, 0]]
    offs = [0, 4, 9, 13, 16, 20, 24, 38]
    c.text(24, 120, 'Departure times. Buses leave on time; they are rarely early, sometimes brave.', 9, '#333', 'Arial', italic=True, maxw=452)
    # stop list across the top as a line diagram
    y = 160
    c.rect(40, y - 2, 420, 4, '#0e6b5c')
    for i, s in enumerate(stops):
        x = 40 + i * 60
        here = s == 'Central St'
        c.circle(x, y, 7 if here else 5, '#0e6b5c' if here else '#ffffff', stroke='#0e6b5c', sw=2)
        c.text(x + 2, y + 14, s, 7.4, '#111', 'Arial', bold=here, rot=40)
    # table: departure times from Central St with arrival at airport
    ty = 290
    c.rect(24, ty - 16, 452, 22, '#0e6b5c')
    for half in range(2):
        for j, h in enumerate(['PORT', 'CENTRAL ST', 'AIRPORT']):
            c.text(24 + half * 226 + 40 + j * 73, ty, h, 9, '#ffffff', 'Arial Black', anchor='middle' if j else 'start', maxw=70)
    for k, (hh, mm) in enumerate(times):
        row = k % 11
        colgrp = k // 11
        yy = ty + 26 + row * 22
        if colgrp == 0 and row % 2 == 0:
            c.rect(24, yy - 15, 452, 22, '#eef6f4')

    def fmt(h, m):
        h += m // 60; m %= 60
        return '%d:%02d' % (h, m)
    # two blocks of three columns are too cramped; use one block, 22 rows in two halves side by side
    for k, (hh, mm) in enumerate(times):
        half = k // 11
        row = k % 11
        yy = ty + 26 + row * 22
        base = 24 + half * 226
        c.text(base + 40, yy, fmt(hh, mm), 11, '#111', 'Arial')
        c.text(base + 113, yy, fmt(hh, mm + offs[3]), 11, '#111', 'Arial', bold=True)
        c.text(base + 186, yy, fmt(hh, mm + offs[7]), 11, '#111', 'Arial')
    c.rect(249, ty - 16, 2, 270, '#0e6b5c')
    c.text(24, 590, 'Exact fare $1.75. Drivers carry no change and limited patience.', 11, '#111', 'Arial', bold=True)
    c.text(24, 610, 'Last bus 22:00. After that: Copper Cab, or a long walk along the bay.', 11, '#111', 'Arial')
    c.text(24, 630, 'No hot food, no open drinks, no surfboards on the 7:15 (you know who you are).', 10, '#444', 'Arial', italic=True)
    c.rect(0, 660, 500, 40, '#0e6b5c')
    c.text(250, 685, 'ASHFORD CITY TRANSIT  ·  Lost property: depot office, Juniper St', 11, '#ffffff', 'Arial', bold=True, anchor='middle', maxw=470)
    c.save('timetable-bus-route-4', 'bus timetable', 'Bus stop poles and shelters in Ashford City (Central St version)',
           (0.5, 0.7), 'Route line diagram with this stop marked, and departure table in two halves. Times add up from the stop offsets.')


def timetable_coach():
    c = Canvas(420, 594, '#f1e4c4')
    c.rect(0, 0, 420, 110, '#7a2a1c')
    c.text(210, 54, 'ROUTE 90', 40, '#f1e4c4', 'Impact', anchor='middle', ls=6)
    c.text(210, 88, 'ASHFORD CITY  —  COYOTE WELLS', 18, '#f1e4c4', 'Arial Black', anchor='middle', maxw=390)
    c.text(210, 140, 'Sundown County Coach Service', 15, '#3a2414', 'Georgia', bold=True, italic=True, anchor='middle')
    c.text(210, 160, 'MONDAYS AND THURSDAYS ONLY', 14, '#7a2a1c', 'Arial Black', anchor='middle')
    stops = [('Ashford City, Central St', '7:00', '19:40'), ('Velvet Mirage (request stop)', '7:20', '19:20'),
             ('Ironwood Tavern', '7:35', '19:05'), ('Sundown Regional Airport', '7:55', '18:45'),
             ('Rusty Spur', '8:15', '18:25'), ('Fort Redmesa, main gate', '8:45', '17:55'),
             ('Sundown County Prison (visitors)', '9:20', '17:20'), ('Pronghorn Mart, mile 140', '10:30', '16:10'),
             ('Coyote Wells, by the water tower', '12:10', '14:30')]
    y = 200
    c.text(30, y, 'STOP', 12, '#3a2414', 'Arial Black')
    c.text(300, y, 'OUT', 12, '#3a2414', 'Arial Black', anchor='middle')
    c.text(370, y, 'BACK', 12, '#3a2414', 'Arial Black', anchor='middle')
    c.rect(26, y + 6, 368, 2, '#3a2414')
    y += 30
    for s, a, b in stops:
        c.text(30, y, s, 13, '#3a2414', 'Arial', maxw=240)
        c.text(300, y, a, 13, '#3a2414', 'Arial', bold=True, anchor='middle')
        c.text(370, y, b, 13, '#3a2414', 'Arial', bold=True, anchor='middle')
        c.line(26, y + 8, 394, y + 8, '#c9b48a', 0.6)
        y += 29
    y += 4
    y = c.para(30, y, 'Stops at the prison are for visitors only. Passengers boarding there must show a release paper, not a laundry ticket.', 11, 360, lead=1.35, fam='Arial')
    y = c.para(30, y + 6, 'Carry water. The coach has air conditioning on the way out. On the way back it has opinions.', 10.5, 360, lead=1.35, fam='Arial', italic=True)
    c.rect(0, 560, 420, 34, '#3a2414')
    c.text(210, 582, 'Fare $12 one way  ·  $20 return  ·  Pay the driver', 13, '#f1e4c4', 'Arial', bold=True, anchor='middle')
    c.save('timetable-coach-route-90', 'bus timetable', 'Desert bus stops along the highway, Coyote Wells, prison visitor centre',
           (0.42, 0.594), 'Twice-weekly desert coach linking every highway location in the game. Times are consistent both ways.')


ALL = [menu_velvet, menu_ironwood, menu_rustyspur, price_cab, price_baysupply, price_jackal, price_commissary, timetable_route4, timetable_coach]
