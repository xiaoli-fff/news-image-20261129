#!/usr/bin/env python3
"""Draw the 29 November 2026 front page as a 1024x1024 PNG.

Layout: navy masthead with a spec-sheet tagline, a lead strip on the
Spain snap election, a world map with 8 numbered pins plus a pin
legend, a UTC timeline of the day, then a 3x13 grid of dated stories
(39 grid + lead = 40 stories, 10 regions), each tagged with region,
UTC time, credibility mark and a small pictogram. A credibility
legend and a source line close the page. Everything is rendered with
PIL from the tables below; the output is deterministic (fixed fonts,
no timestamps, no randomness), so repeated runs are byte-identical.
"""

import os

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE_DIR, "entry.png")

WIDTH, HEIGHT = 1024, 1024
MASTHEAD_H = 58
LEAD_TOP, LEAD_BOTTOM = 62, 138
MAP_TOP, MAP_BOTTOM = 142, 300
TL_TOP, TL_BOTTOM = 300, 346
GRID_TOP = 350
GRID_COLS = 3
GRID_ROWS = 13
CELL_W, CELL_H = 330, 46
CELL_DX, CELL_DY = 4, 2
COL_X = [8, 347, 686]
LEGEND_Y = 976
FOOTER_Y = 1000

INK = (0, 0, 0)
PAPER = (255, 255, 255)
NAVY = (12, 44, 90)
NAVY_SOFT = (178, 198, 224)
LEAD_PAPER = (250, 250, 247)
BODY_GREY = (70, 70, 70)
FAINT = (122, 122, 122)
EDGE = (216, 216, 216)
ALERT = (184, 28, 28)
MAP_LAND = (205, 216, 228)
MAP_EDGE = (150, 165, 185)
MAP_GRID = (232, 236, 240)
PIN_RED = (178, 34, 34)

BOLD_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PLAIN_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

REGION_COLOURS = {
    "MIDDLE EAST": (180, 83, 9),
    "EUROPE": (29, 78, 216),
    "UK": (55, 65, 81),
    "ASIA": (15, 118, 110),
    "INDIA": (194, 65, 12),
    "USA": (31, 78, 121),
    "CANADA": (120, 53, 15),
    "LATIN AMERICA": (126, 34, 206),
    "AFRICA": (21, 128, 61),
    "OCEANIA": (2, 132, 199),
    "SPACE": (67, 56, 202),
    "TECH": (3, 105, 161),
    "SPORT": (77, 124, 15),
    "MARKETS": (4, 120, 87),
}

# Credibility marks: ● verified by 2+ wires, ◐ single source,
# ○ unverified claim.
CRED = {"v": "●", "s": "◐", "c": "○"}

# (region, icon glyph, UTC time, credibility, headline, summary)
# 39 stories; the lead story makes 40 in total.
STORIES = [
    ("MIDDLE EAST", "✚", "04:00", "v", "ISRAELI STRIKE KILLS TWO MSF STAFF",
     "Funerals held in Gaza City; MSF toll now 17"),
    ("MIDDLE EAST", "⚓", "06:00", "s", "TWO MORE TANKERS HIT MINES OFF HORMUZ",
     "IRGC Navy: blasts near Khasab port"),
    ("MIDDLE EAST", "✈", "09:00", "v", "SAUDI INTERCEPTS HOUTHI MISSILES",
     "Houthis claim Riyadh airport, energy sites"),
    ("MIDDLE EAST", "✈", "08:00", "s", "IRAN CLAIMS ENEMY DRONE DOWNED",
     "No independent confirmation over Hormuz"),
    ("MIDDLE EAST", "⚠", "12:00", "s", "HAMAS: ISRAEL TRIED TO KILL AL-HAYYA",
     "Hamas chief's son survives Gaza City strike"),
    ("MIDDLE EAST", "⚓", "10:00", "v", "YEMEN SHIP HIJACK ENDS, CREW SAFE",
     "Armed men leave vessel in Gulf of Aden"),
    ("MIDDLE EAST", "⚖", "14:00", "s", "NETANYAHU OFFERS RIVAL PM FIRST",
     "Eisenkot rotation deal; talks stalled"),
    ("EUROPE", "✈", "06:00", "v", "RUSSIA CLAIMS 1,246 UKRAINIAN DRONES DOWNED",
     "Record overnight claim Kyiv cannot verify"),
    ("EUROPE", "✈", "08:00", "v", "DRONE STRIKES KILL 10 CIVILIANS IN UKRAINE",
     "Seven dead in Nizhyn; Chernihiv hit"),
    ("EUROPE", "⚖", "15:00", "s", "EU BUDGET TALKS COLLAPSE",
     "Spending rows end negotiations abruptly"),
    ("EUROPE", "⚖", "10:00", "s", "HUNGARY LIFTS BAN ON UKRAINE COMMANDER",
     "Entry ban on 'Magyar' Brovdi ended"),
    ("EUROPE", "⚠", "12:00", "s", "UK PENSIONS DEPT HIT BY CYBER ATTACK",
     "Deliberate attack caused outage; pay continues"),
    ("EUROPE", "★", "18:00", "s", "FAR-RIGHT VIGILANTES INFLAME FRANCE UNREST",
     "Officials blame vigilantes as protests spread"),
    ("ASIA", "★", "02:00", "v", "KMT WINS TAIWAN LOCAL ELECTIONS",
     "11 of 22 mayor, county posts; DPP takes 10"),
    ("ASIA", "★", "03:00", "v", "TAIWAN NUCLEAR REFERENDUM PASSES",
     "7.43m yes vs 4.56m no — 62% in favour"),
    ("ASIA", "✚", "05:00", "v", "KUNAR SCHOOL BLAST TOLL RISES TO 10",
     "110 wounded, mostly children; funerals held"),
    ("ASIA", "✈", "07:00", "s", "MYANMAR AIRSTRIKES KILL ~60",
     "21 dead at wedding venue in Moe Bye"),
    ("ASIA", "⚖", "09:00", "s", "SEOUL TRACKS POSSIBLE KIM CHINA VISIT",
     "Reports of Kim Jong-un trip watched"),
    ("ASIA", "♦", "11:00", "v", "CHINA FACTORY PROFITS JUMP",
     "Fastest growth in five months"),
    ("INDIA", "⚽", "02:00", "v", "PANT BREAKS WTC SIXES RECORD",
     "Passes Stokes as top six-hitter"),
    ("INDIA", "★", "04:00", "v", "GUKESH-SINDAROV DRAW AGAIN, 2-2",
     "Fourth straight draw in title match"),
    ("INDIA", "⚖", "06:00", "s", "DMK BACKS DELIMITATION BILL",
     "Lok Sabha seats of 97 MPs changed"),
    ("USA", "☂", "08:00", "v", "LA SHAKEN BY 5.0 QUAKE",
     "Off Manhattan Beach; no major damage"),
    ("USA", "⚠", "09:00", "v", "FLAMES AT CHEVRON EL SEGUNDO REFINERY",
     "Smoke seen after quake; 4.7 magnitude"),
    ("USA", "★", "10:00", "v", "MACY'S PARADE STEPS OFF AT LAST",
     "100th parade after first-ever postponement"),
    ("USA", "⚙", "12:00", "v", "OPENAI COUNTERSUES APPLE",
     "Trade secrets dispute escalates"),
    ("USA", "⚠", "14:00", "s", "CLOUD ONE BREACH HITS US AIR FORCE",
     "Hackers hit flagship cloud, Reuters says"),
    ("USA", "♦", "16:00", "s", "GOLD $3,651 AS GULF RISK BITES",
     "Brent $95.27; Bitcoin $59,300"),
    ("LATIN AMERICA", "♦", "18:00", "v", "ARGENTINA LOSES SEA LION OIL BID",
     "Tribunal lets Falklands drilling stand"),
    ("LATIN AMERICA", "⚖", "20:00", "s", "COSTA RICA BARS UN RAPPORTEUR",
     "Albanese held two nights at airport"),
    ("LATIN AMERICA", "✈", "22:00", "s", "BRAZILIANS DUPED INTO FIGHTING FOR RUSSIA",
     "Lured by high salaries, NYT reports"),
    ("AFRICA", "⚖", "13:00", "s", "ALGERIA LOCAL ELECTIONS COUNTED",
     "Voting ends; tallies begin nationwide"),
    ("AFRICA", "⚠", "15:00", "s", "ETHIOPIA-TIGRAY CLASHES ESCALATE",
     "Fighting flares on Eritrea border"),
    ("AFRICA", "✚", "17:00", "s", "WHO KEEPS EBOLA EMERGENCY",
     "DR Congo outbreak continues"),
    ("OCEANIA", "★", "19:00", "v", "VICTORIA: COALITION SET TO WIN",
     "Labor out after 12 years in state vote"),
    ("OCEANIA", "⚖", "21:00", "s", "SYDNEY BUYERS FACE $24M LOSS",
     "~300 deposits missing; solicitor suspended"),
    ("TECH", "⚙", "23:00", "s", "AI 'BOMBSHELL' ON ENCRYPTION FEARED",
     "Models may crack old maths, experts say"),
    ("TECH", "⚙", "01:00", "s", "DUROV WARNS IPHONE USERS OF HACKS",
     "Outdated iOS targeted, Telegram chief says"),
    ("SPORT", "⚽", "19:00", "v", "SPAIN BEAT BRITAIN 2-0 IN DAVIS CUP",
     "Alcaraz powers Spain into the final"),
]

LEAD_TAG = "EUROPE · SPAIN"
LEAD_HEADLINE = "SPAIN VOTES IN SNAP GENERAL ELECTION"
LEAD_DEK = "38.7m eligible, 350 seats; polls favour conservative PP"
LEAD_CHIPS = [("38.7M", "ELIGIBLE"), ("350", "SEATS"), ("176", "MAJORITY")]

# (number, lon, lat, place, short label) for the map pins.
PINS = [
    (1, -4, 40, "MADRID", "Snap election votes"),
    (2, 71, 35, "KUNAR", "School blast toll 10"),
    (3, 34, 31, "GAZA", "MSF staff killed"),
    (4, 56, 26, "HORMUZ", "Tankers hit mines"),
    (5, 30, 50, "KYIV", "1,246 drones claimed"),
    (6, 121, 25, "TAIPEI", "KMT wins; nuclear vote"),
    (7, 97, 20, "MOE BYE", "Airstrikes kill ~60"),
    (8, -118, 34, "LOS ANGELES", "5.0 quake"),
]

# (UTC hour float, short label, label row 0/1) for the timeline ticks.
TIMELINE = [
    (0.0, "TAIWAN VOTE", 0),
    (2.0, "KMT WINS", 1),
    (5.0, "KUNAR TOLL 10", 0),
    (9.0, "SPAIN POLLS OPEN", 1),
    (12.0, "NETANYAHU OFFER", 0),
    (14.0, "UK CYBER ATTACK", 1),
    (19.0, "DAVIS CUP FINAL", 0),
    (22.0, "ARGENTINA OIL BID", 1),
]

# Rough continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 73), (-100, 73),
     (-90, 74), (-85, 70), (-80, 73), (-75, 72), (-65, 60), (-60, 55),
     (-55, 47), (-60, 45), (-70, 42), (-75, 35), (-80, 26), (-81, 31),
     (-85, 30), (-90, 21), (-95, 19), (-97, 16), (-105, 20), (-110, 23),
     (-115, 29), (-120, 34), (-125, 40), (-125, 49), (-135, 58),
     (-145, 60), (-155, 58), (-165, 60)],
    [(-79, 9), (-77, 4), (-75, -2), (-70, -5), (-60, -3), (-52, 0),
     (-50, -5), (-44, -8), (-38, -15), (-40, -22), (-48, -28), (-55, -35),
     (-62, -41), (-68, -50), (-70, -55), (-73, -45), (-73, -35),
     (-71, -25), (-70, -18), (-75, -15), (-80, -8), (-81, -2), (-79, 5)],
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (9, 37), (11, 34),
     (20, 32), (30, 31), (33, 28), (35, 20), (38, 18), (43, 12), (48, 11),
     (51, 10), (46, 5), (42, -2), (40, -10), (36, -18), (32, -26),
     (28, -33), (20, -35), (16, -30), (13, -20), (12, -10), (9, 0), (9, 4),
     (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (0, 49), (2, 51), (5, 53),
     (8, 57), (10, 59), (13, 56), (18, 56), (21, 58), (24, 60), (25, 65),
     (28, 70), (32, 70), (35, 68), (40, 65), (42, 60), (40, 55), (38, 50),
     (35, 47), (30, 46), (28, 44), (23, 40), (22, 38), (19, 40), (15, 38),
     (12, 38), (8, 39), (3, 38), (-1, 37), (-6, 36)],
    [(38, 68), (42, 70), (48, 71), (55, 72), (65, 72), (75, 73), (85, 74),
     (95, 75), (105, 76), (115, 73), (125, 72), (135, 71), (145, 72),
     (155, 70), (165, 66), (170, 66), (178, 65), (175, 62), (170, 60),
     (162, 56), (158, 52), (150, 45), (142, 42), (140, 38), (135, 35),
     (130, 33), (127, 30), (122, 28), (120, 24), (115, 22), (110, 20),
     (108, 15), (105, 10), (103, 8), (100, 7), (98, 12), (95, 16),
     (92, 21), (89, 22), (86, 20), (83, 18), (80, 15), (78, 8), (76, 10),
     (74, 20), (72, 21), (70, 23), (67, 25), (63, 25), (60, 25), (57, 26),
     (54, 27), (52, 28), (50, 30), (48, 30), (45, 30), (43, 32), (41, 36),
     (39, 38), (38, 42), (38, 48), (38, 55), (38, 62)],
    [(114, -22), (114, -28), (115, -33), (118, -35), (124, -33), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (141, -13), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
]

MAP_X0, MAP_X1 = 8, 640
MAP_Y0, MAP_Y1 = 148, 292

MASTHEAD_TAGLINE = ("40 STORIES  ·  10 REGIONS  ·  WORLD MAP + 8 PINS  ·  "
                    "UTC TIMELINE  ·  ILLUSTRATED")


def font(bold, size):
    """Load a DejaVu font at the requested weight and size."""
    return ImageFont.truetype(BOLD_FONT if bold else PLAIN_FONT, size)


def measure(canvas, text, fnt):
    """Pixel width of text in the given font."""
    return canvas.textlength(text, font=fnt)


def wrap(canvas, text, fnt, max_w, limit):
    """Greedy wrap into at most `limit` lines, ellipsising the last."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if measure(canvas, trial, fnt) <= max_w or not current:
            current = trial
        else:
            lines.append(current)
            current = word
        if len(lines) == limit:
            break
    if len(lines) < limit and current:
        lines.append(current)
    if len(lines) == limit and current and lines[-1] != current:
        tail = lines[-1]
        while tail and measure(canvas, tail + " …", fnt) > max_w:
            tail = tail.rsplit(" ", 1)[0] if " " in tail else tail[:-1]
        lines[-1] = tail + " …"
    return lines


def fit_one_line(canvas, text, fnt, max_w):
    """Trim text at a word boundary with … so it fits on one line."""
    if measure(canvas, text, fnt) <= max_w:
        return text
    kept = ""
    for word in text.split():
        trial = word if not kept else kept + " " + word
        if measure(canvas, trial + " …", fnt) <= max_w:
            kept = trial
        else:
            break
    return (kept + " …") if kept else text[:1] + "…"


def centre_text(canvas, text, fnt, fill, y, cx=WIDTH // 2):
    """Draw text centred on cx at height y."""
    w = measure(canvas, text, fnt)
    canvas.text((cx - w / 2, y), text, font=fnt, fill=fill)


_GLYPH_CACHE = {}


def glyph_ok(glyph):
    """True if DejaVu renders `glyph` (pixels differ from .notdef)."""
    if glyph in _GLYPH_CACHE:
        return _GLYPH_CACHE[glyph]
    fnt = font(False, 20)

    def render(g):
        img = Image.new("L", (24, 24), 0)
        d = ImageDraw.Draw(img)
        d.text((2, 2), g, font=fnt, fill=255)
        return img.tobytes()

    ok = render(glyph) != render("\uffff")
    _GLYPH_CACHE[glyph] = ok
    return ok


def safe_icon(glyph):
    """Return the glyph, or ★ when the font lacks it."""
    return glyph if glyph_ok(glyph) else "★"


def draw_masthead(canvas):
    """Navy band: date line plus the spec-sheet tagline."""
    canvas.rectangle([0, 0, WIDTH, MASTHEAD_H], fill=NAVY)
    centre_text(canvas, "SUNDAY, 29 NOVEMBER 2026", font(True, 30),
                PAPER, 4)
    centre_text(canvas, MASTHEAD_TAGLINE,
                font(False, 12), NAVY_SOFT, 40)


def draw_fact_chip(canvas, x0, y0, big, small):
    """One bordered fact chip: a big value over a small label."""
    w, h, gap = 62, 48, 6
    canvas.rectangle([x0, y0, x0 + w, y0 + h], outline=ALERT, width=2)
    centre_text(canvas, big, font(True, 16), ALERT, y0 + 4, cx=x0 + w // 2)
    centre_text(canvas, small, font(True, 8), BODY_GREY, y0 + 27,
                cx=x0 + w // 2)


def draw_lead(canvas):
    """Lead strip: tag, one-line headline, dek and three fact chips."""
    canvas.rectangle([0, LEAD_TOP, WIDTH, LEAD_BOTTOM], fill=LEAD_PAPER)
    canvas.rectangle([0, LEAD_TOP, 6, LEAD_BOTTOM], fill=ALERT)
    canvas.text((18, LEAD_TOP + 4), LEAD_TAG, font=font(True, 11), fill=ALERT)
    canvas.text((18, LEAD_TOP + 22), LEAD_HEADLINE, font=font(True, 24),
                fill=INK)
    canvas.text((18, LEAD_TOP + 54), LEAD_DEK, font=font(False, 13),
                fill=BODY_GREY)
    chip_x = WIDTH - 12 - len(LEAD_CHIPS) * (62 + 6) + 6
    for i, (big, small) in enumerate(LEAD_CHIPS):
        draw_fact_chip(canvas, chip_x + i * (62 + 6), LEAD_TOP + 12,
                       big, small)


def lonlat_to_xy(lon, lat):
    """Equirectangular projection into the map area."""
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (80.0 - lat) / 140.0 * (MAP_Y1 - MAP_Y0)
    return x, y


def draw_map(canvas):
    """Simplified world map with numbered pins, plus the pin legend."""
    canvas.text((MAP_X0, MAP_TOP + 2), "ON THE MAP — 8 PINNED STORIES",
                font=font(True, 11), fill=INK)
    # Graticule.
    for lon in range(-120, 181, 60):
        x, _ = lonlat_to_xy(lon, 0)
        canvas.line([(x, MAP_Y0), (x, MAP_Y1)], fill=MAP_GRID, width=1)
    for lat in (60, 30, 0, -30):
        _, y = lonlat_to_xy(0, lat)
        canvas.line([(MAP_X0, y), (MAP_X1, y)], fill=MAP_GRID, width=1)
    # Continents.
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        canvas.polygon(pts, fill=MAP_LAND, outline=MAP_EDGE)
    # Small islands: UK, Japan, New Zealand.
    for lon, lat, rx, ry in [(-2, 54, 4, 7), (139, 37, 4, 8),
                             (167, -42, 4, 6), (174, -41, 3, 5)]:
        x, y = lonlat_to_xy(lon, lat)
        canvas.ellipse([x - rx, y - ry, x + rx, y + ry],
                       fill=MAP_LAND, outline=MAP_EDGE)
    # Pins.
    for num, lon, lat, _place, _label in PINS:
        x, y = lonlat_to_xy(lon, lat)
        r = 9
        canvas.ellipse([x - r, y - r, x + r, y + r], fill=PIN_RED,
                       outline=PAPER, width=2)
        label = str(num)
        w = measure(canvas, label, font(True, 10))
        canvas.text((x - w / 2, y - 7), label, font=font(True, 10),
                    fill=PAPER)
    # Pin legend, right of the map: one line per pin.
    lx = 652
    canvas.text((lx, MAP_TOP + 2), "WHERE IT HAPPENED",
                font=font(True, 11), fill=INK)
    y = MAP_TOP + 20
    for num, _lon, _lat, place, label in PINS:
        x = lx
        r = 7
        canvas.ellipse([x, y, x + 2 * r, y + 2 * r], fill=PIN_RED)
        w = measure(canvas, str(num), font(True, 9))
        canvas.text((x + r - w / 2, y), str(num), font=font(True, 9),
                    fill=PAPER)
        canvas.text((x + 20, y), place, font=font(True, 10), fill=INK)
        pw = measure(canvas, place + "  ", font(True, 10))
        canvas.text((x + 20 + pw, y), "— " + label, font=font(False, 10),
                    fill=BODY_GREY)
        y += 17


def draw_timeline(canvas):
    """UTC timeline strip: 00:00-24:00 axis with 8 event ticks.

    Event labels sit on two alternating rows above the axis so
    neighbouring ticks never collide; hour labels sit below it.
    """
    x0, x1 = 8, WIDTH - 8
    axis_y = TL_BOTTOM - 12
    hw = measure(canvas, "THE DAY IN UTC", font(True, 11))
    canvas.text((x1 - hw, TL_TOP + 2), "THE DAY IN UTC",
                font=font(True, 11), fill=INK)
    canvas.line([(x0, axis_y), (x1, axis_y)], fill=INK, width=2)
    for hour in range(0, 25, 4):
        x = x0 + hour / 24.0 * (x1 - x0)
        canvas.line([(x, axis_y), (x, axis_y + 5)], fill=INK, width=1)
        label = f"{hour:02d}:00"
        w = measure(canvas, label, font(False, 8))
        tx = min(max(x - w / 2, x0), x1 - w)
        canvas.text((tx, axis_y + 6), label, font=font(False, 8),
                    fill=FAINT)
    for hour, label, row in TIMELINE:
        x = x0 + hour / 24.0 * (x1 - x0)
        ly = TL_TOP + 2 + row * 12
        w = measure(canvas, label, font(True, 8))
        tx = min(max(x - w / 2, x0), x1 - w)
        canvas.text((tx, ly), label, font=font(True, 8), fill=ALERT)
        canvas.line([(x, ly + 10), (x, axis_y)], fill=ALERT, width=1)
        canvas.ellipse([x - 3, axis_y - 3, x + 3, axis_y + 3], fill=ALERT)


def draw_cell(canvas, x, y, story):
    """One grid cell: accent bar, region + UTC + credibility, icon,
    headline and summary."""
    tag, icon, utc, cred, headline, summary = story
    colour = REGION_COLOURS[tag]
    canvas.rectangle([x, y, x + CELL_W, y + CELL_H], fill=PAPER,
                     outline=EDGE, width=1)
    canvas.rectangle([x, y, x + 4, y + CELL_H], fill=colour)
    inner_x = x + 12
    inner_w = CELL_W - 20
    tagline = f"{tag} · {utc} UTC"
    canvas.text((inner_x, y + 2), tagline, font=font(True, 8), fill=colour)
    mark = CRED[cred]
    mw = measure(canvas, mark, font(True, 9))
    canvas.text((x + CELL_W - 34 - mw, y + 2), mark,
                font=font(True, 9), fill=colour)
    canvas.text((x + CELL_W - 26, y + 0), safe_icon(icon),
                font=font(False, 13), fill=colour)
    fnt = font(True, 11)
    lines = wrap(canvas, headline, fnt, inner_w, 2)
    for j, line in enumerate(lines):
        canvas.text((inner_x, y + 13 + j * 12), line, font=fnt, fill=INK)
    dek = fit_one_line(canvas, summary, font(False, 9), inner_w)
    canvas.text((inner_x, y + 36), dek, font=font(False, 9), fill=BODY_GREY)


def draw_grid(canvas):
    """3 columns x 13 rows of story cells."""
    for idx, story in enumerate(STORIES):
        col, row = idx % GRID_COLS, idx // GRID_COLS
        draw_cell(canvas,
                  COL_X[col],
                  GRID_TOP + row * (CELL_H + CELL_DY),
                  story)


def draw_footer(canvas):
    """Credibility legend, source line and credit line."""
    centre_text(canvas,
                "● VERIFIED BY 2+ WIRES   ◐ SINGLE SOURCE   "
                "○ UNVERIFIED CLAIM  —  SOURCES: REUTERS, AP, AFP, "
                "BBC, NYT, GUARDIAN",
                font(False, 10), BODY_GREY, LEGEND_Y)
    centre_text(canvas,
                "SUNDAY 29 NOVEMBER 2026  ·  40 STORIES  ·  10 REGIONS  ·  "
                "ALL TIMES UTC",
                font(False, 10), FAINT, FOOTER_Y)


def compose():
    """Assemble the whole front page and return the image."""
    page = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    canvas = ImageDraw.Draw(page)
    draw_masthead(canvas)
    draw_lead(canvas)
    draw_map(canvas)
    draw_timeline(canvas)
    draw_grid(canvas)
    draw_footer(canvas)
    return page


def main():
    page = compose()
    page.save(TARGET, "PNG", optimize=True)
    size = os.path.getsize(TARGET)
    print(f"Saved {TARGET}: {page.size[0]}x{page.size[1]}, {size} bytes")


if __name__ == "__main__":
    main()
