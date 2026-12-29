"""Airport wayfinding and road/street signs. Units: mm (airport) and mm (road)."""
import math
from lib import Canvas, measure, port_logo

AY, AK, AG = '#ffc72c', '#1b1d21', '#3a3d44'   # airport yellow on charcoal
GREEN, WHITE, BLACK, YEL = '#006b45', '#ffffff', '#111111', '#f7c600'


def arrow(c, x, y, s, ang, col):
    """Bold arrow centred at x,y, pointing ang degrees (0 = right, -90 = up)."""
    pts = [(-40, -12), (6, -12), (6, -32), (42, 0), (6, 32), (6, 12), (-40, 12)]
    a = math.radians(ang)
    c.poly([(x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in pts], col)


def picto_plane(c, x, y, s, col, ang=-45):
    pts = [(0, -40), (5, -30), (5, -10), (38, 8), (38, 15), (5, 6), (4, 26), (14, 34), (14, 39), (0, 35), (-14, 39), (-14, 34), (-4, 26), (-5, 6), (-38, 15), (-38, 8), (-5, -10), (-5, -30)]
    a = math.radians(ang + 90)
    c.poly([(x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in pts], col)


def picto_bag(c, x, y, s, col, bg):
    c.rect(x - 30 * s, y - 20 * s, 60 * s, 46 * s, col, rx=6 * s)
    c.rect(x - 12 * s, y - 34 * s, 24 * s, 16 * s, 'none', stroke=col, sw=5 * s)
    c.rect(x - 30 * s, y - 2 * s, 60 * s, 3 * s, bg)


def picto_taxi(c, x, y, s, col, bg):
    c.poly([(x - 40 * s, y + 8 * s), (x - 36 * s, y - 8 * s), (x - 22 * s, y - 10 * s), (x - 14 * s, y - 26 * s), (x + 16 * s, y - 26 * s),
            (x + 24 * s, y - 10 * s), (x + 38 * s, y - 8 * s), (x + 40 * s, y + 8 * s)], col)
    c.rect(x - 9 * s, y - 34 * s, 18 * s, 7 * s, col)
    c.circle(x - 22 * s, y + 10 * s, 9 * s, col); c.circle(x + 22 * s, y + 10 * s, 9 * s, col)
    c.circle(x - 22 * s, y + 10 * s, 4 * s, bg); c.circle(x + 22 * s, y + 10 * s, 4 * s, bg)


def picto_wc(c, x, y, s, col):
    for dx, skirt in ((-18, False), (18, True)):
        cx = x + dx * s
        c.circle(cx, y - 26 * s, 6 * s, col)
        if skirt:
            c.poly([(cx - 6 * s, y - 18 * s), (cx + 6 * s, y - 18 * s), (cx + 12 * s, y + 8 * s), (cx - 12 * s, y + 8 * s)], col)
        else:
            c.rect(cx - 7 * s, y - 18 * s, 14 * s, 26 * s, col)
        c.rect(cx - 6 * s, y + 8 * s, 4 * s, 18 * s, col); c.rect(cx + 2 * s, y + 8 * s, 4 * s, 18 * s, col)
    c.rect(x - 1 * s, y - 34 * s, 2 * s, 62 * s, col)


def airport_overhead():
    c = Canvas(2400, 600, AK)
    c.rect(0, 0, 2400, 12, AG); c.rect(0, 588, 2400, 12, AG)
    # three panels
    for i in (1, 2):
        c.rect(i * 800 - 3, 40, 6, 520, AG)
    picto_plane(c, 110, 300, 2.2, AY)
    arrow(c, 300, 300, 1.8, -90, AY)
    c.text(380, 280, 'Gates 1–6', 140, AY, 'Arial', bold=True, maxw=400)
    c.text(380, 390, 'Departures lounge', 60, WHITE, 'Arial', maxw=400)
    c.text(380, 470, '3 min walk', 50, '#a9adb5', 'Arial', maxw=400)
    picto_bag(c, 900, 300, 2.4, AY, AK)
    arrow(c, 1080, 300, 1.8, 180, AY)
    c.text(1195, 250, 'Baggage', 130, AY, 'Arial', bold=True, maxw=390)
    c.text(1195, 380, 'reclaim', 130, AY, 'Arial', bold=True, maxw=390)
    c.text(1195, 460, 'Belts A and B', 46, '#a9adb5', 'Arial', maxw=600)
    picto_taxi(c, 1700, 300, 2.4, AY, AK)
    arrow(c, 2290, 300, 1.8, 0, AY)
    c.text(1850, 280, 'Exit', 140, AY, 'Arial', bold=True, maxw=340)
    c.text(1850, 390, 'Taxis, buses', 60, WHITE, 'Arial', maxw=330)
    c.text(1850, 470, 'Car park', 50, '#a9adb5', 'Arial', maxw=330)
    c.save('airport-overhead-gates-reclaim-exit', 'airport wayfinding', 'Hung from the ceiling inside the terminal, after check-in and security',
           (2.4, 0.6), 'Yellow-on-charcoal three-panel overhead sign with pictograms and arrows.')


def airport_canopy():
    c = Canvas(3000, 600, AK)
    c.rect(0, 0, 3000, 600, 'none', stroke=AG, sw=20)
    picto_plane(c, 200, 300, 2.6, AY, -45)
    c.text(360, 360, 'DEPARTURES', 170, WHITE, 'Arial', bold=True, ls=10, maxw=1100)
    c.rect(1540, 60, 8, 480, AG)
    picto_plane(c, 1720, 300, 2.6, AY, 45)
    c.text(1880, 360, 'ARRIVALS', 170, WHITE, 'Arial', bold=True, ls=10, maxw=1000)
    c.text(360, 470, 'Check-in  ·  Private flights kiosk', 50, AY, 'Arial', maxw=1100)
    c.text(1880, 470, 'Meeting point  ·  Taxis  ·  Route 4 bus', 50, AY, 'Arial', maxw=1050)
    c.save('airport-canopy-departures-arrivals', 'airport wayfinding', 'Above the terminal entrance canopy, landside',
           (3.0, 0.6), 'The terminal has hanging DEPARTURES / ARRIVALS signs in the game; this is a print-quality version. Plane pictogram climbs/descends.')


def airport_security():
    c = Canvas(600, 1000, WHITE)
    c.rect(0, 0, 600, 160, AK)
    c.text(300, 70, 'SECURITY', 70, AY, 'Arial', bold=True, anchor='middle', ls=6)
    c.text(300, 130, 'CHECKPOINT', 50, WHITE, 'Arial', bold=True, anchor='middle', ls=6)
    c.text(300, 230, 'Please remove:', 40, AK, 'Arial', bold=True, anchor='middle')
    items = ['Belts', 'Watches and coins', 'Laptops and tablets', 'Jackets and hats', 'Strong opinions']
    for i, t in enumerate(items):
        y = 300 + i * 66
        c.circle(90, y - 14, 18, AY)
        c.text(90, y - 2, str(i + 1), 26, AK, 'Arial Black', anchor='middle')
        c.text(130, y, t, 40, AK, 'Arial', maxw=430)
    c.rect(40, 640, 520, 4, AK)
    c.text(300, 700, 'Liquids over 100 ml go in the bin.', 30, AK, 'Arial', bold=True, anchor='middle', maxw=520)
    c.text(300, 745, 'So do jokes about bombs. All of them.', 30, AK, 'Arial', anchor='middle', maxw=520)
    c.text(300, 805, 'Firearms must be declared at check-in,', 26, AK, 'Arial', anchor='middle', maxw=520)
    c.text(300, 840, 'not produced at the checkpoint.', 26, AK, 'Arial', anchor='middle', maxw=520)
    c.rect(0, 900, 600, 100, AK)
    c.text(300, 962, 'SUNDOWN REGIONAL AIRPORT', 34, AY, 'Arial', bold=True, anchor='middle', ls=2, maxw=560)
    c.save('airport-security-checkpoint', 'airport wayfinding', 'Floor stand at the security lanes inside the terminal',
           (0.6, 1.0), 'White floor-stand board with charcoal and yellow header.')


def airport_gate(n=4):
    c = Canvas(900, 1200, AK)
    c.rect(0, 0, 900, 1200, 'none', stroke=AG, sw=20)
    c.text(450, 230, 'GATE', 160, WHITE, 'Arial', bold=True, anchor='middle', ls=20)
    c.circle(450, 560, 260, AY)
    c.text(450, 700, str(n), 400, AK, 'Arial Black', anchor='middle')
    c.text(450, 930, 'Arroyo Airways', 70, WHITE, 'Arial', bold=True, anchor='middle')
    c.text(450, 1010, 'Boarding closes 15 minutes before departure.', 36, '#a9adb5', 'Arial', anchor='middle', maxw=800)
    c.text(450, 1060, 'It has never once waited for anyone.', 36, '#a9adb5', 'Arial', italic=True, anchor='middle', maxw=800)
    picto_wc(c, 120, 1134, 1.5, AY)
    c.text(190, 1150, 'Toilets', 56, AY, 'Arial', bold=True)
    arrow(c, 430, 1132, 1.1, 0, AY)
    c.save('airport-gate-4', 'airport wayfinding', 'Column at each of the six gates (change the number); this one is Gate 4',
           (0.9, 1.2), 'Big gate number in a yellow disc; the template works for gates 1 to 6.')


def airport_taxi():
    c = Canvas(1200, 600, AY)
    c.rect(0, 0, 1200, 600, 'none', stroke=AK, sw=20)
    picto_taxi(c, 200, 290, 3.4, AK, AY)
    c.text(400, 230, 'TAXIS', 150, AK, 'Arial Black', maxw=760)
    c.text(404, 320, 'Copper Cab rank  ·  Wait here', 48, AK, 'Arial', bold=True, maxw=760)
    c.text(404, 400, 'Halcyon Tower about $38  ·  Port about $44', 40, AK, 'Arial', maxw=760)
    c.text(404, 470, 'Please queue. Fighting over a cab does not make it come faster.', 28, AK, 'Arial', italic=True, maxw=760)
    c.rect(0, 520, 1200, 80, AK)
    c.text(600, 572, 'NO UNLICENSED DRIVERS  ·  NO HAGGLING  ·  NO HORSES', 34, AY, 'Arial Black', anchor='middle', maxw=1140)
    c.save('airport-taxi-rank', 'airport wayfinding', 'Kerb outside the terminal, arrivals side',
           (1.2, 0.6), 'Reverse colours (charcoal on yellow) for the outdoor rank sign.')


def road_guide():
    c = Canvas(3600, 1800, GREEN)
    c.rect(30, 30, 3540, 1740, 'none', stroke=WHITE, sw=30, rx=60)
    rows = [('Ashford City', '12'), ('Sundown Regional Airport', '31'), ('Fort Redmesa', '46'), ('Coyote Wells', '186')]
    for i, (a, b) in enumerate(rows):
        y = 420 + i * 380
        c.text(220, y, a, 260, WHITE, 'Arial', bold=True, maxw=2600)
        c.text(3380, y, b, 260, WHITE, 'Arial', bold=True, anchor='end')
    c.save('road-guide-distances-eastbound', 'road and street sign', 'Highway shoulder after the first bar, heading east',
           (3.6, 1.8), 'Green guide sign in miles. Order follows the game map: city, airport, fort, then the strip at Coyote Wells.')


def road_speed():
    c = Canvas(600, 1050, WHITE)
    c.rect(12, 12, 576, 726, 'none', stroke=BLACK, sw=14, rx=30)
    c.text(300, 190, 'SPEED', 140, BLACK, 'Arial', bold=True, anchor='middle', maxw=480)
    c.text(300, 340, 'LIMIT', 140, BLACK, 'Arial', bold=True, anchor='middle', maxw=480)
    c.text(300, 650, '65', 340, BLACK, 'Arial', bold=True, anchor='middle')
    c.rect(0, 770, 600, 280, YEL)
    c.rect(12, 782, 576, 256, 'none', stroke=BLACK, sw=10, rx=20)
    c.text(300, 880, 'SPEED CHECKED', 70, BLACK, 'Arial', bold=True, anchor='middle', maxw=540)
    c.text(300, 980, 'BY HELICOPTER', 70, BLACK, 'Arial', bold=True, anchor='middle', maxw=540)
    c.save('road-speed-limit-65', 'road and street sign', 'Open highway, both directions, every few miles',
           (0.6, 1.05), 'Regulatory sign with a yellow rider plate below (the police helicopter is real in the game).')


def road_blades():
    names = ['Juniper St', 'Copper St', 'Mesa St', 'Ashford Blvd', 'Canyon St', 'Central St', 'Sage St', 'Pinon St']
    c = Canvas(900, 8 * 170 + 10)
    for i, n in enumerate(names):
        y = 10 + i * 170
        c.rect(0, y, 900, 150, GREEN, rx=14)
        c.rect(8, y + 8, 884, 134, 'none', stroke=WHITE, sw=4, rx=10)
        num = ['100', '200', '300', '400', '500', '600', '700', '800'][i]
        c.text(40, y + 108, n, 96, WHITE, 'Arial', bold=True, maxw=700)
        c.text(860, y + 70, num, 34, WHITE, 'Arial', bold=True, anchor='end')
        c.text(860, y + 112, 'BLOCK', 26, WHITE, 'Arial', bold=True, anchor='end')
    c.save('road-street-name-blades', 'road and street sign', 'Street corners in Ashford City; cut each blade out of the sheet (0.9 x 0.15 m each)',
           (0.9, 1.37), 'Eight street-name blades using the street names already in the game.')


def road_fort_exit():
    c = Canvas(3000, 1500, GREEN)
    c.rect(24, 24, 2952, 1452, 'none', stroke=WHITE, sw=24, rx=50)
    c.rect(2350, 60, 560, 220, WHITE, rx=20)
    c.text(2630, 220, 'EXIT 9', 150, GREEN, 'Arial', bold=True, anchor='middle')
    c.text(200, 560, 'Fort Redmesa', 300, WHITE, 'Arial', bold=True, maxw=2600)
    c.text(200, 860, 'Main Gate', 220, WHITE, 'Arial', bold=True)
    c.text(200, 1200, '1/2 MILE', 200, WHITE, 'Arial', bold=True)
    arrow(c, 2550, 1050, 6, -45, WHITE)
    c.save('road-exit-fort-redmesa', 'road and street sign', 'Highway before the Fort Redmesa access road (eastbound)',
           (3.0, 1.5), 'Green exit sign with diagonal arrow.')


def road_port_trucks():
    c = Canvas(2400, 1200, '#2c6480')
    c.rect(20, 20, 2360, 1160, 'none', stroke=WHITE, sw=20, rx=40)
    port_logo(c, 300, 420, 220, ring=WHITE)
    c.text(620, 360, 'ASHFORD PORT', 220, WHITE, 'Arial Black', maxw=1700)
    c.text(620, 560, 'Trucks and port traffic', 130, WHITE, 'Arial', bold=True, maxw=1700)
    c.text(620, 700, 'North Gate', 130, WHITE, 'Arial', bold=True)
    arrow(c, 1950, 900, 6, 0, WHITE)
    c.text(620, 1000, 'Have your papers ready. All of them.', 80, '#cfe3ee', 'Arial', italic=True, maxw=980)
    c.save('road-port-trucks-north-gate', 'road and street sign', 'City streets leading to the port; junction before the North Gate',
           (2.4, 1.2), 'Port blue direction sign with the A-over-waves mark.')


def road_prison():
    c = Canvas(1200, 900, WHITE)
    c.rect(14, 14, 1172, 872, 'none', stroke=BLACK, sw=16, rx=30)
    c.text(600, 190, 'SUNDOWN COUNTY', 120, BLACK, 'Arial', bold=True, anchor='middle', maxw=1080)
    c.text(600, 340, 'PRISON AREA', 150, BLACK, 'Arial', bold=True, anchor='middle', maxw=1080)
    c.rect(60, 400, 1080, 10, BLACK)
    c.text(600, 540, 'DO NOT STOP FOR', 110, BLACK, 'Arial', bold=True, anchor='middle', maxw=1080)
    c.text(600, 680, 'HITCHHIKERS', 140, BLACK, 'Arial', bold=True, anchor='middle', maxw=1080)
    c.text(600, 810, 'especially ones carrying a laundry bag', 56, BLACK, 'Arial', italic=True, anchor='middle', maxw=1080)
    c.save('road-prison-area-hitchhikers', 'road and street sign', 'Highway either side of Sundown County Prison',
           (1.2, 0.9), 'Black-on-white regulatory-style sign; the last line is the joke.')


def road_last_gas():
    c = Canvas(1200, 1200)
    c.poly([(600, 10), (1190, 600), (600, 1190), (10, 600)], YEL)
    c.poly([(600, 40), (1160, 600), (600, 1160), (40, 600)], 'none', stroke=BLACK, sw=16)
    c.text(600, 480, 'LAST GAS', 140, BLACK, 'Arial', bold=True, anchor='middle', maxw=560)
    c.text(600, 660, '90', 240, BLACK, 'Arial', bold=True, anchor='middle')
    c.text(600, 800, 'MILES', 130, BLACK, 'Arial', bold=True, anchor='middle')
    c.text(600, 900, 'Pronghorn Mart, mile 140', 50, BLACK, 'Arial', bold=True, anchor='middle', maxw=480)
    c.save('road-last-gas-90-miles', 'road and street sign', 'Highway just past the last fuel station before the long desert stretch',
           (1.2, 1.2), 'Yellow diamond warning sign (transparent corners).')


def road_crossing():
    c = Canvas(1300, 1300)
    for ang in (45, -45):
        c.rect(50, 590, 1200, 120, WHITE, stroke=BLACK, sw=10, rot=(ang, 650, 650))
    for ang, words in ((45, ('RAIL', 'ROAD')), (-45, ('CROSS', 'ING'))):
        a = math.radians(ang)
        for d, w in ((-300, words[0]), (300, words[1])):
            x = 650 + d * math.cos(a) - 33 * math.sin(a)
            y = 650 + d * math.sin(a) + 33 * math.cos(a)
            c.text(x, y, w, 92, BLACK, 'Arial', bold=True, anchor='middle', rot=ang, maxw=400)
    c.save('road-railroad-crossbuck', 'road and street sign', 'The level crossing on the Fort Redmesa access road, and other crossings',
           (1.3, 1.3), 'Crossbuck. A standard shape; text sits on the two blades. Transparent ground.')


def road_welcome():
    c = Canvas(2400, 1500, '#1f5c6e')
    c.rect(30, 30, 2340, 1440, 'none', stroke='#f2e6cf', sw=24, rx=60)
    c.circle(1950, 520, 300, '#e58358')
    for i in range(5):
        c.rect(1650, 560 + i * 50, 600, 18, '#1f5c6e')
    c.poly([(1640, 820), (2260, 820), (2260, 900), (1640, 900)], '#2c6480')
    c.text(160, 330, 'WELCOME TO', 130, '#f2e6cf', 'Arial', bold=True, ls=12)
    c.text(160, 620, 'Ashford City', 300, WHITE, 'Georgia', bold=True, italic=True, maxw=1300)
    c.text(160, 800, 'EST. 1871  ·  POP. 48,210', 110, '#f2e6cf', 'Arial', bold=True, ls=4, maxw=1500)
    c.text(160, 1060, 'Please drive carefully.', 110, WHITE, 'Arial', maxw=2100)
    c.text(160, 1220, 'We have only just fixed the pothole.', 110, '#f2e6cf', 'Arial', italic=True, maxw=2100)
    c.text(160, 1380, 'Twinned with nowhere in particular', 60, '#9fc2d4', 'Arial', maxw=2100)
    c.save('road-welcome-to-ashford', 'road and street sign', 'Highway at both city limits',
           (2.4, 1.5), 'Civic welcome sign in teal with a setting sun over the sea; ties to the pothole story.')


ALL = [airport_overhead, airport_canopy, airport_security, airport_gate, airport_taxi,
       road_guide, road_speed, road_blades, road_fort_exit, road_port_trucks, road_prison, road_last_gas, road_crossing, road_welcome]
