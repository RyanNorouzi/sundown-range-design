"""Front pages: Ashford Herald (city broadsheet) and Desert Daily (county paper). 380 x 580 mm, viewBox in mm."""
import random
from lib import Canvas, wrap, measure

PW, PH = 380, 580
INK = '#161514'
KIND = 'newspaper front page'


def flow(c, text, cols, size=3.3, lead=1.32, cont='Continued on Page 4', fam='Georgia'):
    """Flow text through cols [(x, y0, y1, w)]; justified; drop cap-free. Marks overflow with a jump line."""
    rows = []
    for para in text.split('\n'):
        ws = wrap(para, size, cols[0][3], fam)
        for i, r in enumerate(ws):
            rows.append((r, i == len(ws) - 1, i == 0))
    k = 0
    for ci, (x, y0, y1, w) in enumerate(cols):
        y = y0 + size
        while y <= y1 and k < len(rows):
            r, last, first = rows[k]
            if ci == len(cols) - 1 and y + size * lead > y1 and k < len(rows) - 1:
                c.text(x + w, y, cont + ' ▸', size * 0.95, INK, fam, italic=True, anchor='end')
                return
            ww = measure(r, size, fam)
            xx = x + (size * 1.2 if first and k > 0 else 0)
            wl = w - (xx - x)
            tl = None if last or ww < wl * 0.8 else wl
            c.text(xx, y, r, size, INK, fam, tl=tl)
            y += size * lead
            k += 1


def rule(c, x, y, w, t=0.4, col=INK):
    c.rect(x, y, w, t, col)


def photo_port(c, x, y, w, h, seed=1):
    c.rect(x, y, w, h, '#b9b6ae')
    c.rect(x, y + h * 0.62, w, h * 0.38, '#8d8a83')
    r = random.Random(seed)
    for k in range(3):
        cx = x + w * (0.2 + k * 0.3)
        c.rect(cx - 2, y + h * 0.18, 4, h * 0.46, '#3c3b38')
        c.rect(cx - 2, y + h * 0.18, w * 0.22, 3.5, '#3c3b38')
        c.rect(cx - w * 0.08, y + h * 0.18, w * 0.08, 3.5, '#3c3b38')
        c.line(cx + w * 0.12, y + h * 0.2, cx + w * 0.12, y + h * 0.5, '#3c3b38', 0.5)
    for i in range(14):
        c.rect(x + 4 + i * (w - 8) / 14, y + h * 0.5 + r.choice([0, 0, -7, 7]), (w - 8) / 14 - 1, 7, r.choice(['#6b6964', '#57554f', '#7f7c75']))
    c.rect(x + w * 0.66, y + h * 0.56, 12, 6, '#2d2c2a')     # the forklift, leaving
    c.circle(x + w * 0.66 + 2, y + h * 0.62, 1.8, '#2d2c2a'); c.circle(x + w * 0.66 + 10, y + h * 0.62, 1.8, '#2d2c2a')
    c.rect(x, y, w, h, 'none', stroke=INK, sw=0.3)


def photo_street(c, x, y, w, h):
    c.rect(x, y, w, h, '#c4c1b9')
    c.rect(x, y + h * 0.55, w, h * 0.45, '#8f8c85')
    for i in range(6):
        c.rect(x + i * w / 6 + 2, y + 6, w / 6 - 4, h * 0.5, '#a19e97')
        for j in range(4):
            c.rect(x + i * w / 6 + 5, y + 10 + j * 9, w / 6 - 10, 5, '#d6d3cc')
    # skid marks swerving across the road and a tipped hot dog stand
    c.poly([(x, y + h * 0.9), (x + w * 0.3, y + h * 0.7), (x + w * 0.6, y + h * 0.85), (x + w, y + h * 0.62)], None, stroke='#3a3936', sw=1.6, closed=False)
    c.poly([(x, y + h * 0.95), (x + w * 0.3, y + h * 0.76), (x + w * 0.6, y + h * 0.9), (x + w, y + h * 0.68)], None, stroke='#3a3936', sw=1.6, closed=False)
    c.rect(x + w * 0.42, y + h * 0.6, 22, 10, '#55534e', rot=(-24, x + w * 0.42, y + h * 0.6))
    c.circle(x + w * 0.47, y + h * 0.58, 6, '#706e68')
    c.rect(x, y, w, h, 'none', stroke=INK, sw=0.3)


def photo_desert(c, x, y, w, h, truck=False):
    c.rect(x, y, w, h, '#cfccc4')
    c.poly([(x, y + h * 0.55), (x + w * 0.2, y + h * 0.4), (x + w * 0.35, y + h * 0.4), (x + w * 0.45, y + h * 0.52),
            (x + w * 0.7, y + h * 0.45), (x + w, y + h * 0.5), (x + w, y + h), (x, y + h)], '#9e9b93')
    c.poly([(x + w * 0.4, y + h), (x + w * 0.52, y + h * 0.56), (x + w * 0.56, y + h * 0.56), (x + w * 0.85, y + h)], '#6d6b66')
    if truck:
        c.rect(x + w * 0.44, y + h * 0.44, w * 0.2, h * 0.16, '#2a2927')
        c.rect(x + w * 0.4, y + h * 0.5, w * 0.06, h * 0.1, '#2a2927')
        for k in range(5):
            c.circle(x + w * (0.43 + k * 0.045), y + h * 0.61, 2.4, '#1a1918')
    else:
        c.rect(x + w * 0.15, y + h * 0.48, 22, 16, '#77746e')          # porch
        c.circle(x + w * 0.15 + 30, y + h * 0.5, 2.2, '#2d2c2a')         # Hank, pointing
        c.rect(x + w * 0.15 + 28, y + h * 0.5 + 2, 4, 10, '#2d2c2a')
        c.poly([(x + w * 0.15 + 31, y + h * 0.5 + 4), (x + w * 0.55, y + h * 0.17)], None, stroke='#2d2c2a', sw=0.8, closed=False)
        c.poly([(x + w * 0.15 - 3, y + h * 0.48), (x + w * 0.15 + 11, y + h * 0.4), (x + w * 0.15 + 25, y + h * 0.48)], '#57554f')
        for k in range(4):
            c.ellipse(x + w * (0.55 + k * 0.1), y + h * 0.15 + (k % 2) * 3, 12, 4, '#e6e4de')
    c.rect(x, y, w, h, 'none', stroke=INK, sw=0.3)


def herald_head(c, edition, date, vol):
    c.rect(0, 0, PW, PH, '#efece4')
    m = 14
    c.rect(m, 12, 62, 22, 'none', stroke=INK, sw=0.5)
    c.text(m + 31, 21, edition, 5, INK, 'Arial Black', anchor='middle')
    c.text(m + 31, 29, 'Six sections inside', 3.2, INK, 'Arial', anchor='middle')
    c.rect(PW - m - 62, 12, 62, 22, 'none', stroke=INK, sw=0.5)
    c.text(PW - m - 31, 20, 'TODAY: Sunny, 91°', 4, INK, 'Arial', bold=True, anchor='middle')
    c.text(PW - m - 31, 27, 'Tonight: clear, 68°', 3.4, INK, 'Arial', anchor='middle')
    c.text(PW - m - 31, 32, 'Full weather, Page 2', 3, INK, 'Arial', italic=True, anchor='middle')
    c.text(PW / 2, 47, 'Ashford Herald', 46, INK, 'Georgia', bold=True, italic=True, anchor='middle', maxw=PW - 2 * M - 150)
    c.text(PW / 2, 58, '“We print what they’d rather we didn’t”', 4, INK, 'Georgia', italic=True, anchor='middle')
    rule(c, m, 62, PW - 2 * m, 1.2); rule(c, m, 64.2, PW - 2 * m, 0.3)
    c.text(m, 70, vol, 3.4, INK, 'Arial', bold=True)
    c.text(PW / 2, 70, date, 3.6, INK, 'Arial', bold=True, anchor='middle')
    c.text(PW - m, 70, 'ASHFORD CITY  ·  $1.25', 3.4, INK, 'Arial', bold=True, anchor='end')
    rule(c, m, 72.5, PW - 2 * m, 0.3); rule(c, m, 73.6, PW - 2 * m, 1.0)


M = 14
GUT = 5
CW = (PW - 2 * M - 4 * GUT) / 5


def colx(i):
    return M + i * (CW + GUT)


def span(i, k):
    return k * CW + (k - 1) * GUT


def vrule(c, i, y0, y1):
    x = colx(i) - GUT / 2
    c.rect(x - 0.15, y0, 0.3, y1 - y0, INK)


BODY = 3.6


def balanced(c, text, x0col, ncols, y, size=BODY, lead=1.3, fam='Georgia'):
    """Body text split evenly over ncols starting at column x0col. Returns bottom y."""
    rows = []
    for para in text.split('\n'):
        ws = wrap(para, size, CW, fam)
        rows += [(r, i == len(ws) - 1, i == 0) for i, r in enumerate(ws)]
    per = -(-len(rows) // ncols)
    for k, (r, last, first) in enumerate(rows):
        ci, ri = divmod(k, per)
        x = colx(x0col + ci)
        xx = x + (size * 1.2 if first and k > 0 else 0)
        wl = CW - (xx - x)
        ww = measure(r, size, fam)
        c.text(xx, y + size + ri * size * lead, r, size, INK, fam, tl=None if last or ww < wl * 0.8 else wl)
    for ci in range(1, ncols):
        vrule(c, x0col + ci, y, y + per * size * lead + 1)
    return y + per * size * lead + 2


CLASSIFIEDS = [
    ('ROOM FOR RENT.', 'Juniper St. Quiet tenant wanted. The current tenant is not quiet, which is why he is leaving. 555-0131.'),
    ('GUITAR LESSONS.', 'All ages. I know four chords and I will teach you all of them. Ask for Dale at Dune Records.'),
    ('FOUND:', 'one hubcap, Ashford Blvd. Chrome, slightly bent. Collect from Pico Hardware.'),
    ('BAND WANTED', 'for Saturday nights at the Rusty Spur. Must know at least one song people like.'),
    ('FREE KITTENS.', 'Three. Two of them are lovely. Sage St, ring twice.'),
    ('PSYCHIC READINGS.', 'Walk-ins welcome. I knew you would read this.'),
    ('FOR SALE:', 'speedboat, needs work, needs water. $2,200 or best offer. Marina berth 14.'),
    ('MOVING SALE.', 'Everything goes, including Gary. Saturday 8 a.m., 112 Mesa St.'),
    ('NIGHT SHIFT', 'forklift driver wanted, Ashford Port. No questions asked, none answered.'),
    ('LOST:', 'keys on a keyring shaped like a cactus. If found, note that the car they belong to is also missing.'),
    ('KARATE', 'for adults. Learn to defend yourself, or at least to bow politely first.'),
    ('CHURCH BAKE SALE', 'Sunday after the service. The lemon bars go first. Plan accordingly.'),
    ('WEDDING DJ,', 'most weekends. Will play your song. Will not play the other song.'),
    ('HANDYMAN.', 'Fences, roofs, gutters. No job too small; several jobs too large. 555-0186.'),
    ('TAXI DRIVERS WANTED.', 'Copper Cab. Must know the city, or be good at pretending.'),
    ('WELDER WANTED.', 'Bay Supply Co. Own mask essential. Own eyebrows optional.'),
    ('TYPING DONE', 'at home, fast and accurate. Letters, essays, ransom notes (joke). 555-0158.'),
    ('PIANO,', 'upright, free to anyone who can get it down three flights of stairs. Nobody has yet.'),
]


USED = set()


def classifieds(c, col, ncols, y0, y1, seed=1):
    import random as _r
    r = _r.Random(seed)
    items = [it for it in CLASSIFIEDS if it[0] not in USED] or CLASSIFIEDS[:]
    r.shuffle(items)
    c.text(colx(col), y0 + 5, 'CLASSIFIEDS', 4.6, INK, 'Arial Black')
    c.text(colx(col) + span(col, ncols), y0 + 5, 'To place an ad, call 555-0100', 3.1, INK, 'Arial', italic=True, anchor='end')
    size, lead = 3.2, 1.25
    ci, y = 0, y0 + 10
    for head, body in items:
        rows = wrap(head + ' ' + body, size, CW, 'Arial')
        need = len(rows) * size * lead + 2
        if y + need > y1:
            ci += 1
            y = y0 + 10
            if ci >= ncols:
                break
            vrule(c, col + ci, y0 + 8, y1)
        USED.add(head)
        for i, rr in enumerate(rows):
            if i == 0 and rr.startswith(head):
                c.text(colx(col + ci), y + size, head, size, INK, 'Arial', bold=True)
                rest = rr[len(head):]
                if rest.strip():
                    from lib import measure as _m
                    c.text(colx(col + ci) + _m(head, size, 'Arial', True), y + size, rest, size, INK, 'Arial')
            else:
                c.text(colx(col + ci), y + size, rr, size, INK, 'Arial')
            y += size * lead
        y += 2



def stack(c, col, ncols, y, blocks, fam_head='Georgia', bold_head=True):
    w = span(col, ncols)
    x = colx(col)
    for b in blocks:
        t = b[0]
        if t == 'head':
            rows, size = b[1], b[2]
            for i, r in enumerate(rows):
                c.text(x, y + size * 0.85 + i * size * 1.05, r, size, INK, fam_head, bold=bold_head, maxw=w)
            y += size * 1.05 * len(rows) + 1
        elif t == 'deck':
            for r in wrap(b[1], 4.4, w, 'Georgia', italic=True):
                c.text(x, y + 4, r, 4.4, INK, 'Georgia', italic=True)
                y += 5.4
            y += 1
        elif t == 'by':
            c.text(x, y + 3.5, b[1], 3.3, INK, 'Arial', bold=True)
            y += 6
        elif t == 'body':
            y = balanced(c, b[1], col, ncols, y, size=b[2] if len(b) > 2 else BODY)
        elif t == 'fill':          # balanced body, then classifieds down to y1
            y = balanced(c, b[1], col, ncols, y)
            if b[2] - y > 18:
                rule(c, x, y + 1, w, 0.8)
                classifieds(c, col, ncols, y + 3, b[2], seed=int(y))
            y = b[2]
        elif t == 'ads':
            if b[1] - y > 18:
                rule(c, x, y + 1, w, 0.8)
                classifieds(c, col, ncols, y + 3, b[1], seed=int(y) + 7)
            y = b[1]
        elif t == 'photo':
            fn, h, cap = b[1], b[2], b[3]
            fn(c, x, y, w, h)
            y += h + 1
            for r in wrap(cap, 3.0, w, 'Arial', italic=True):
                c.text(x, y + 3.2, r, 3.0, INK, 'Arial', italic=True)
                y += 3.8
            y += 2
        elif t == 'rule':
            rule(c, x, y + 1, w, 0.4)
            y += 4
        elif t == 'box':
            b[1](c, x, y, w, b[2])
            y += b[2] + 3
        elif t == 'gap':
            y += b[1]
    return y


def headline(c, x, y, rows, size, w, fam='Georgia', bold=True, anchor='start', col=INK):
    for i, r in enumerate(rows):
        c.text(x, y + i * size * 1.06, r, size, col, fam, bold=bold, anchor=anchor, maxw=w)
    return y + (len(rows) - 1) * size * 1.06




def foot(c, left, right='ashford herald — since 1898'):
    rule(c, M, PH - 16, PW - 2 * M, 0.4)
    c.text(M, PH - 10, left, 3.4, INK, 'Arial', bold=True)
    if right:
        c.text(PW - M, PH - 10, right, 3.4, INK, 'Georgia', italic=True, anchor='end')


def lotto_box(c, x, y, w, h):
    c.rect(x, y, w, h, 'none', stroke=INK, sw=0.6)
    c.text(x + w / 2, y + 8, 'DESERT LOTTO', 5, INK, 'Arial Black', anchor='middle')
    for i, nn in enumerate([4, 11, 19, 23, 37, 41]):
        cx = x + w / 2 + (i - 2.5) * 11
        c.circle(cx, y + 17, 4.6, 'none', stroke=INK, sw=0.5)
        c.text(cx, y + 18.6, str(nn), 4.2, INK, 'Arial', bold=True, anchor='middle')
    c.text(x + w / 2, y + h - 4, 'Jackpot not won. Again. Next draw Saturday: $2.4 million.', 3.1, INK, 'Arial', italic=True, anchor='middle', maxw=w - 6)


def halcyon_ad(c, x, y, w, h):
    c.rect(x, y, w, h, INK)
    c.text(x + w / 2, y + 11, 'HALCYON TOWER', 6.5, '#efece4', 'Georgia', bold=True, anchor='middle', ls=1.2)
    c.text(x + w / 2, y + 19, 'Penthouse viewings by appointment', 3.8, '#efece4', 'Georgia', italic=True, anchor='middle')
    c.text(x + w / 2, y + 27, 'Concierge  ·  Valet  ·  Four lifts, usually', 3.4, '#efece4', 'Arial', anchor='middle')
    c.text(x + w / 2, y + h - 4, 'A Meridian Group development', 3, '#bdb8ac', 'Arial', anchor='middle')


def hollis_ad(c, x, y, w, h):
    c.rect(x, y, w, h, 'none', stroke=INK, sw=0.8)
    c.text(x + w / 2, y + 13, 'IN TROUBLE?', 10, INK, 'Arial Black', anchor='middle')
    c.text(x + w / 2, y + 22, 'HOLLIS & DAUGHTER BAIL BONDS', 4.4, INK, 'Arial', bold=True, anchor='middle', maxw=w - 8)
    c.text(x + w / 2, y + 33, '555-0177', 9, INK, 'Arial Black', anchor='middle')
    c.text(x + w / 2, y + h - 4, 'Open 24 hours. We have heard it all before.', 3.2, INK, 'Arial', italic=True, anchor='middle')


def herald_a():
    USED.clear()
    c = Canvas(PW, PH)
    herald_head(c, 'MORNING EDITION', 'TUESDAY, JUNE 10', 'VOL. CXXVIII  ·  No. 41,207')
    y = headline(c, PW / 2, 92, ['PORT BOXES “ALL ACCOUNTED FOR,”', 'SAYS MAN COUNTING THEM'], 17, PW - 2 * M, anchor='middle')
    c.text(PW / 2, y + 10, 'Harbour master says some containers were “briefly in the wrong place”; customs cites binder', 5.2, INK, 'Georgia', italic=True, anchor='middle', maxw=PW - 2 * M)
    top = y + 15
    rule(c, M, top, PW - 2 * M, 0.4)
    bottom = PH - 92
    lead = ('Ashford Port officials on Monday insisted that every container passing through the North Gate last month was logged, '
            'weighed and checked, after a Herald reader reported seeing a forklift “leaving in a hurry” at three in the morning.\n'
            'Harbour Master Ruth Calloway said the port handled more than 160,000 boxes in May and lost none of them. “Some were briefly in '
            'the wrong place,” she said. “That is not the same as lost.”\n'
            'Asked which boxes had been in the wrong place, Ms. Calloway said the information was kept in a binder, and that the binder had '
            'also been briefly in the wrong place. It has since been found on top of a vending machine in Shed 1.\n'
            'Customs officers declined to comment, citing the binder. A spokesman for the Kestrel Line said its boxes were “exactly where '
            'the paperwork says, give or take a quay.” Corvane and Ostrea did not return calls before this edition went to press.\n'
            'Dock workers who spoke to the Herald described the night shift as “quiet, mostly,” though two said they had been told to take '
            'an unusually long tea break on the night in question. “Nobody says no to a long tea break,” one said. “That is the whole '
            'trick of it.”\nThe port authority has promised a full review, to be completed once the binder has been photocopied.')
    courier = ('Ashford Parcel says it needs forty new drivers before the holiday rush. Applicants must hold a licence, own a car and be able '
               'to find Shed 4, which the firm admits “is harder than it sounds.”\nPay rises with punctuality and falls with dents. '
               '“We check the bodywork when you come back,” said depot manager Tess Okonjo. “We can always tell. The scratches '
               'have a way of looking guilty.”\nThe firm’s best driver last year completed eleven thousand deliveries and was late '
               'only twice, both times, she said, “because of the bridge.” There is no bridge on the route.\nApplications at the '
               'depot gate from 7 a.m. Bring your own car, your own licence and, ideally, your own sense of direction. Drivers who have '
               'previously worked for Copper Cab are welcome, though the firm asks that they stop honking at pedestrians.')
    y = stack(c, 0, 3, top + 4, [
        ('photo', photo_port, 110, 'A forklift leaves the container yard at North Gate, in a photograph supplied by a reader who asked not to be named “because of the forklift.”  PHOTO: READER SUBMITTED'),
        ('by', 'By MARTA KOWALCZYK, Herald Staff'),
        ('body', lead), ('rule',),
        ('head', ['COURIER FIRM HIRING “ANYONE WITH A CAR AND A PULSE”'], 8.5),
        ('by', 'By SAM IRELAND'),
        ('fill', courier, bottom, 'Continued on Page 9')])
    vrule(c, 3, top + 3, bottom)
    s2 = ('The pothole on Juniper Street, which residents say has been there since before the street had a name, was filled on Saturday '
          'in a ceremony attended by Mayor Gail Turnbull, two council members and a brass band of four.\n'
          '“This is what results look like,” the mayor said, standing on the patch while the asphalt was still warm. Her left shoe '
          'is expected to recover.\nA second pothole has since been reported at the same address. The mayor’s office said it was '
          '“the same pothole, being dramatic.”\nOpponents called the event a stunt. Council member Hal Briggs noted that the city '
          'had spent more on the band than on the asphalt. “The band was very good,” he added, “which is part of my point.”\n'
          'Election day is November 3. The pothole is not expected to stand.')
    stack(c, 3, 2, top + 4, [
        ('head', ['MAYOR FILLS POTHOLE,', 'CALLS SECOND TERM', '“A FORMALITY”'], 8.4),
        ('deck', 'Juniper Street crater dates back to before the street had a name'),
        ('by', 'By DEV ANAND'),
        ('body', s2), ('gap', 2),
        ('box', lotto_box, 30),
        ('box', halcyon_ad, 40),
        ('ads', bottom)])
    by = PH - 86
    rule(c, M, by, PW - 2 * M, 1.0)
    c.text(M, by + 7, 'IN BRIEF', 5, INK, 'Arial Black')
    briefs = [
        ('Taxi fares up ten cents', 'Copper Cab will raise its flag fare from $3.10 to $3.20 next month. A spokesman blamed fuel, insurance and “one customer who keeps opening the door on the highway.”'),
        ('Fort Redmesa drills', 'Loud bangs east of the airport this week are scheduled. Residents are asked to keep reporting the unscheduled ones.'),
        ('Have you seen Biscuit?', 'A small grey cat with one white sock went missing on Sage Street on Thursday. He is friendly, and will pretend to be starving.'),
        ('Halcyon lifts', 'Lift 2 at Halcyon Tower is back in service after a fault left four residents and a courier stuck for an afternoon. The courier was paid by the hour.'),
        ('Correction', 'A story on Saturday said the Ironwood Tavern serves “the worst coffee in the county.” It does not serve coffee. We regret the error.'),
    ]
    for i, (h, t) in enumerate(briefs):
        x = colx(i)
        c.text(x, by + 15, h, 4.2, INK, 'Georgia', bold=True, maxw=CW)
        flow(c, t, [(x, by + 17, PH - 22, CW)], size=3.3)
        if i:
            vrule(c, i, by + 10, PH - 20)
    foot(c, 'INSIDE: Shipping 8  ·  Courts 11  ·  Corrections 14  ·  Sport 15  ·  Classifieds 17  ·  Puzzles 19')
    c.save('newspaper-ashford-herald-01', KIND, 'News boxes, cafe tables, desks, blowing across streets; readable as a prop when picked up',
           (0.38, 0.58), 'Morning edition. Every paragraph is real copy. Ties in the Turnbull billboard, missing cat Biscuit, Halcyon lifts, courier pay rules.')


def herald_b():
    USED.clear()
    c = Canvas(PW, PH)
    herald_head(c, 'LATE EDITION', 'THURSDAY, JUNE 12', 'VOL. CXXVIII  ·  No. 41,209')
    y = headline(c, PW / 2, 104, ['WHO IS DRIVING', 'LIKE THAT?'], 30, PW - 2 * M, anchor='middle')
    c.text(PW / 2, y + 12, 'Police seek motorist after a night of near-misses on Ashford Boulevard; hot dog stand “a total loss”', 5.2, INK, 'Georgia', italic=True, anchor='middle', maxw=PW - 2 * M)
    top = y + 17
    rule(c, M, top, PW - 2 * M, 0.4)
    bottom = PH - 22
    lead = ('Ashford City Police are appealing for witnesses after a car was seen late on Tuesday mounting the pavement on Ashford Boulevard, '
            'circling the fountain three times and leaving by the port road at what one witness called “a speed I didn’t know a car came in.”\n'
            'A courier van, two parked cars, a bus shelter and a hot dog stand were damaged. Nobody was seriously hurt. The stand’s owner, '
            'Lou Pardo, said he was “more upset about the onions. I had just done the onions.”\n'
            'Witnesses could not agree on the colour of the car, which some described as copper, some as black, and one as “different every time '
            'it came round.” Police are looking into a report that the driver stopped halfway through to pick up a passenger.\n'
            'Detective Sergeant Ray Molina said officers were “following several leads, and also several tyre marks.” Asked whether the driver '
            'might be the same person seen jumping a sports car off the multi-storey car park on Copper Street last month, he said: “I hope not. '
            'I really hope there are not two of them.”\nAnyone with information is asked to call the station, or simply to stop doing it.')
    chief = ('Ashford City Police Chief Doreen Vance said on Wednesday that officers had dealt with more stolen cars this week than in all of March. '
             '“Some of them were stolen twice,” she said. “One of them was stolen by the same man twice. He brought it back in between.”\n'
             'She urged residents to lock their doors, take their keys and “not leave a running car outside Halcyon Tower, for goodness’ sake.”\n'
             'The chief also asked drivers to stop flashing their lights at patrol cars “to see what happens.” What happens, she said, is '
             'paperwork. Overtime has been approved for the weekend. The department’s helicopter is back from repairs and, the chief said, '
             '“very keen to get going.”\nTwo of the stolen cars were later found at the airport long-stay car park with full tanks and '
             'clean windows, which officers described as “considerate, but still a crime.”')
    stack(c, 0, 3, top + 4, [
        ('photo', photo_street, 100, 'Tyre marks on Ashford Boulevard on Wednesday morning. Mr. Pardo says he has “never seen a car go round a fountain like that, and I have seen a lot of cars go round a lot of fountains.”  PHOTO: HERALD'),
        ('by', 'By NORA ESPINOSA, Crime Reporter'),
        ('body', lead), ('rule',),
        ('head', ['POLICE CHIEF: “IT HAS BEEN A WEEK”'], 9),
        ('fill', chief, bottom, 'Continued on Page 5')])
    vrule(c, 3, top + 3, bottom)
    s2 = ('Sundown Regional Airport says an unscheduled departure on Sunday evening was “not a scheduled departure,” and that all six gates '
          'are operating normally. A spokeswoman said the runway had been “thoroughly looked at.”\nArroyo Airways passengers are advised '
          'to arrive two hours early and to keep an eye on their aircraft.')
    s3 = ('Sundown County Prison has moved weekend visiting to 10 a.m. after what the warden called “an unauthorised use of the linen van.” '
          'No inmates are missing, he said, “as of this morning.”\nThe Linen Crew, a group of inmates who work in the laundry, said '
          'through a lawyer that they had “no knowledge of any van, or of any laundry.”')
    stack(c, 3, 2, top + 4, [
        ('head', ['AIRPORT: JET “WAS NOT', 'SUPPOSED TO DO THAT”'], 8.2),
        ('body', s2), ('rule',),
        ('head', ['PRISON CHANGES VISITING', 'AFTER “LAUNDRY INCIDENT”'], 7.6),
        ('body', s3), ('rule',),
        ('head', ['LETTER OF THE DAY'], 6.4),
        ('body', 'Sir, I have lived on Canyon Street for thirty-one years and I have never once seen a car on the roof of the bakery until last Tuesday. I do not wish to see it again. I would, however, like to know how it got there. Yours, A. Pemberton (Mrs.)'),
        ('gap', 2),
        ('box', hollis_ad, 44),
        ('ads', bottom)])
    foot(c, 'INSIDE: Your letters 6  ·  Shipping 8  ·  Courts 11  ·  Corrections 14  ·  Sport 15')
    c.save('newspaper-ashford-herald-02', KIND, 'Same places as edition 01; swap in after the player has caused trouble in the city',
           (0.38, 0.58), 'Late edition reacting to player mayhem: car chase, stolen cars, the airport jet, the prison linen van.')


def daily_head(c, date, vol, price='75¢'):
    c.rect(0, 0, PW, PH, '#ede3cf')
    c.rect(M, 12, PW - 2 * M, 50, '#2b2118')
    c.text(PW / 2, 46, 'THE DESERT DAILY', 34, '#ede3cf', 'Georgia', bold=True, anchor='middle', ls=1.5, maxw=PW - 2 * M - 20)
    c.text(PW / 2, 56, 'Serving Coyote Wells, Sundown County and the long road in between', 4, '#d9c39e', 'Georgia', italic=True, anchor='middle')
    c.text(M, 70, vol, 3.5, INK, 'Arial', bold=True)
    c.text(PW / 2, 70, date, 3.6, INK, 'Arial', bold=True, anchor='middle')
    c.text(PW - M, 70, price + '  ·  FREE AT THE AIRSTRIP', 3.5, INK, 'Arial', bold=True, anchor='end')
    rule(c, M, 73, PW - 2 * M, 0.8)


def daily_a():
    USED.clear()
    c = Canvas(PW, PH)
    daily_head(c, 'WEDNESDAY, JULY 16', 'VOL. 104  ·  No. 197')
    y = headline(c, M, 100, ['RAIN EXPECTED, SAYS MAN', 'WHO SAID SO LAST YEAR'], 21, PW - 2 * M, fam='Impact', bold=False)
    top = y + 8
    rule(c, M, top, PW - 2 * M, 0.4)
    bottom = PH - 22
    s1 = ('Coyote Wells resident Hank Dobbs, 81, has predicted rain for the third week of July for the forty-second year in a row. '
          '“It’s coming,” he told the Daily from his porch, which faces west “so I see it first.”\n'
          'Records kept at the airstrip show that 0.3 inches fell in July 1987, which Mr. Dobbs counts as a win. “One for forty-one is '
          'better than the weatherman,” he said. The weatherman, reached by telephone, agreed.\n'
          'The county has asked residents not to stockpile buckets. Pronghorn Mart reports that it has sold eleven buckets since Monday, '
          'against a usual July total of none.\nMr. Dobbs said that if it does not rain this year, he will predict it again next year. '
          '“That’s the job,” he said. “Somebody has to keep an eye on the sky. Everybody else is looking at their phone.”')
    water = ('The Coyote Wells water tower will be repainted next month for the first time since 1974. The county has chosen “desert sand,” '
             'a colour residents point out is the colour the tower already is.\n“That’s rust,” said county engineer Bo Whitlock. '
             '“The new colour is on purpose.”\nThe repainting will take two weeks, during which the tower will still work, the county '
             'says, “but please do not climb it to watch.” The words COYOTE WELLS will be repainted on the side facing the highway. '
             'The side facing the desert will say nothing, as before, because nobody reads it.\nA proposal to add “HOME OF HANK DOBBS” '
             'was voted down four to one. Mr. Dobbs was the one.\nThe county asks drivers to slow down near the tower while the scaffold is up, '
             'and to stop honking at the painters, who have heard every joke about paint drying and would like to be left to it.')
    stack(c, 0, 3, top + 4, [
        ('photo', photo_desert, 96, 'Hank Dobbs points at a cloud from his porch on Old Well Road. The cloud later left.  PHOTO: DESERT DAILY'),
        ('by', 'By CARLA BEESON'),
        ('body', s1), ('rule',),
        ('head', ['WATER TOWER TO BE PAINTED THE COLOUR IT ALREADY IS'], 8.6),
        ('fill', water, bottom, 'Continued on Page 2')], fam_head='Impact', bold_head=False)
    vrule(c, 3, top + 3, bottom)
    s2 = ('Drivers reported a vast armoured truck moving west on the highway on Tuesday, taking up both lanes and, at one point, part of a gas station. '
          'Sheriff’s deputies said they were “aware of the truck” and “would prefer not to stand in front of it.”\n'
          'Its owners, known locally as the Leviathan Gang, did not return calls, mainly because nobody has their number.')
    def weather(c, x, y, w, h):
        c.rect(x, y, w, h, '#2b2118')
        c.text(x + 5, y + 11, 'WEATHER', 6, '#ede3cf', 'Arial Black')
        c.text(x + 5, y + 22, 'HOT. High 108°. Low 79°.', 5, '#ede3cf', 'Arial', bold=True)
        c.text(x + 5, y + 30, 'Wind: some. Rain: see Hank.', 4.2, '#d9c39e', 'Arial')
        c.text(x + 5, y + 37, 'Sunset 8:14 p.m., as usual, give or take.', 3.4, '#d9c39e', 'Arial', italic=True)
    stack(c, 3, 2, top + 4, [
        ('head', ['TRUCK THE SIZE OF A', 'HOUSE SEEN AGAIN'], 9.5),
        ('photo', lambda c, x, y, w, h: photo_desert(c, x, y, w, h, truck=True), 52, 'The truck, photographed from a safe distance, which the photographer says was “not far enough.”'),
        ('body', s2), ('rule',),
        ('head', ['FORT OPEN DAY CANCELLED'], 6.4),
        ('body', 'Fort Redmesa has cancelled Saturday’s open day because of sand. A spokesman said the sand was “not the usual amount.” The tank rides will be rescheduled.'),
        ('rule',),
        ('head', ['FIGHT NIGHT AT THE RUSTY SPUR'], 6.4),
        ('body', 'The Rusty Spur hosts its monthly fight night on Saturday. Entry is five dollars. The management reminds patrons that the fight is in the ring, not in the parking lot.'),
        ('gap', 2),
        ('box', weather, 40),
        ('ads', bottom)], fam_head='Impact', bold_head=False)
    foot(c, 'INSIDE: Ranch report 3  ·  Sheriff’s log 4  ·  Church notes 6  ·  For sale 7', None)
    c.save('newspaper-desert-daily-01', KIND, 'Gas stations, the bars on the highway, Coyote Wells, the airstrip counter',
           (0.38, 0.58), 'County paper: brown masthead bar, Impact headlines, sun-yellowed newsprint. Mentions the Leviathan truck.')


def windsock_photo(c, px, py, pw, ph):
    c.rect(px, py, pw, ph, '#cfccc4')
    c.rect(px, py + ph * 0.75, pw, ph * 0.25, '#9e9b93')
    for k, xx in enumerate((0.3, 0.7)):
        bx = px + pw * xx
        c.rect(bx - 1, py + 20, 2, ph * 0.75 - 20, '#3c3b38')
        c.poly([(bx, py + 18), (bx + 46, py + 24 + k * 6), (bx + 46, py + 31 + k * 6), (bx, py + 34)], '#77746e')
        for s in range(1, 4):
            c.rect(bx + s * 11.5, py + 18 + s * 1.5 + k * s * 1.5, 5, 14, '#d9d6cf')
    c.rect(px, py, pw, ph, 'none', stroke=INK, sw=0.3)


def daily_b():
    USED.clear()
    c = Canvas(PW, PH)
    daily_head(c, 'FRIDAY, AUGUST 1', 'VOL. 104  ·  No. 213')
    y = headline(c, M, 104, ['AIRSTRIP GETS A', 'SECOND WINDSOCK'], 30, PW - 2 * M, fam='Impact', bold=False)
    c.text(M, y + 11, '“Before, if the sock was broken, you just had to guess,” says strip manager', 5.4, INK, 'Georgia', italic=True, maxw=PW - 2 * M)
    top = y + 16
    rule(c, M, top, PW - 2 * M, 0.4)
    bottom = PH - 22
    s1 = ('Coyote Wells airstrip now has two windsocks, doubling its ability to tell which way the wind is blowing.\n'
          '“Before, if the sock was broken, you just had to guess,” said strip manager Della Ruiz. “Now you can guess with confidence.”\n'
          'The second sock was paid for by a bake sale, a raffle and a pilot who asked not to be named after a landing he described as '
          '“mostly sideways.”\nPrivate flights from Sundown Regional Airport land at the strip several times a week, at $3,000 a '
          'seat. Ms. Ruiz said most passengers “come for the quiet and leave because of it.”\nThe old windsock will stay up. '
          '“It has seniority,” she said.')
    train = ('The westbound freight was forty minutes late through Coyote Wells on Tuesday after the crew stopped to let a tortoise cross '
             'the line. “He was not in a hurry,” said the driver, “and legally, neither was I.”\nThe railway confirmed the delay '
             'and said the tortoise had right of way “under the general principle of being there first.”\nPassengers waiting at the '
             'level crossing near Fort Redmesa were held for a further ten minutes while soldiers on the other side waved at the train. '
             'The train waved back, in the form of its horn, which has five notes and which residents near the crossing say they now hear '
             'in their sleep.\nThe tortoise has been named Gerald by the crew. He was last seen heading south at a steady pace, and is expected '
             'to reach the fort fence some time next spring.')
    stack(c, 0, 3, top + 4, [
        ('photo', windsock_photo, 92, 'Old sock, left; new sock, right. Both agree the wind is from the west.  PHOTO: DESERT DAILY'),
        ('by', 'By CARLA BEESON'),
        ('body', s1), ('rule',),
        ('head', ['FREIGHT TRAIN LATE AFTER TORTOISE CLAIMS RIGHT OF WAY'], 8.6),
        ('fill', train, bottom, 'Continued on Page 3')], fam_head='Impact', bold_head=False)
    vrule(c, 3, top + 3, bottom)
    s2 = ('A fight broke out at the Ironwood Tavern late on Saturday after an argument over a game of pool, a jukebox and, according to '
          'the owner, “whose turn it was to be annoyed.”\nTwo tables, a window and a stuffed moose head were damaged. '
          '“Nobody won,” said the owner. “Especially not the moose.”\nThe bar has hired two more guards and reminds patrons '
          'that the guards are not part of the decor.')

    def log_box(c, x, y, w, h):
        c.text(x, y + 6, 'SHERIFF’S LOG', 6.4, INK, 'Impact')
        log = [('Mon 2:14 a.m.', 'Caller reports lights in the sky over the fort. Lights were a helicopter.'),
               ('Tue 11:02 a.m.', 'Goat on the highway near mile 140. Goat moved on after a talking-to.'),
               ('Wed 6:40 p.m.', 'Man reports his truck stolen. Truck found where he parked it, behind his other truck.'),
               ('Thu 9:15 p.m.', 'Noise complaint, Velvet Mirage parking lot. Deputies advised all parties to go home.'),
               ('Fri 4:30 a.m.', 'Prison van seen speeding west with its doors open. Van belongs to the laundry. Matter referred.')]
        yy = y + 12
        for t, s in log:
            c.text(x, yy + 3, t, 3.3, INK, 'Arial', bold=True)
            rows = wrap(s, 3.4, w - 25, 'Georgia')
            for i, r in enumerate(rows):
                c.text(x + 25, yy + 3 + i * 4.4, r, 3.4, INK, 'Georgia')
            yy += 4.4 * len(rows) + 2.6

    def flights_ad(c, x, y, w, h):
        c.rect(x, y, w, h, 'none', stroke=INK, sw=0.8)
        c.text(x + w / 2, y + 12, 'SCENIC FLIGHTS', 8, INK, 'Impact', anchor='middle')
        c.text(x + w / 2, y + 21, 'Over Ashford City and the desert  ·  $1,500', 3.8, INK, 'Arial', bold=True, anchor='middle', maxw=w - 8)
        c.text(x + w / 2, y + 29, 'Book at the airport kiosk or the strip counter', 3.4, INK, 'Arial', anchor='middle', maxw=w - 8)
        c.text(x + w / 2, y + 35, 'Sick bags provided. Pilot provided too.', 3.1, INK, 'Arial', italic=True, anchor='middle')

    stack(c, 3, 2, top + 4, [
        ('head', ['BRAWL AT THE IRONWOOD', 'TAVERN: “NOBODY WON”'], 9.4),
        ('body', s2), ('rule',),
        ('box', log_box, 92),
        ('rule',),
        ('head', ['FOR SALE'], 6.4),
        ('body', 'Pickup, one owner, mostly red. $900 or swap for a goat. Call Earl, 555-0164. / Swamp cooler, works if kicked. $40. / Wedding dress, never worn, long story. $150.'),
        ('gap', 2),
        ('box', flights_ad, 38),
        ('ads', bottom)], fam_head='Impact', bold_head=False)
    foot(c, 'INSIDE: Ranch report 3  ·  Sheriff’s log, continued 4  ·  Obituaries 5  ·  For sale 7', None)
    c.save('newspaper-desert-daily-02', KIND, 'As Desert Daily 01; a second edition so piles of papers are not all identical',
           (0.38, 0.58), 'Small-town news: windsock, freight train and tortoise, Ironwood Tavern brawl, sheriff’s log, scenic flights advert (game prices).')


ALL = [herald_a, herald_b, daily_a, daily_b]
