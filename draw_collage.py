#!/usr/bin/env python3
"""Build a one-page newspaper front page for 29 November 2026.

The script paints a 1024 by 1024 PNG: a navy masthead, a lead strip
about Spain's snap election, a schematic world map carrying eight
numbered pins, a UTC timeline of the day, and a grid of 39 dated
stories (40 counting the lead) spanning ten regions. Every story
shows its region, a UTC timestamp, a trust mark and a small
pictogram. Rendering is fully deterministic: fixed fonts, no clock
reads, no randomness, so repeated runs produce identical bytes.
"""

import os

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W = 1024
PAGE_H = 1024
BAND_H = 58
LEAD_Y0 = 62
LEAD_Y1 = 138
MAP_Y0 = 142
MAP_Y1 = 300
TIME_Y0 = 300
TIME_Y1 = 346
GRID_Y0 = 350
COLS = 3
ROWS = 13
CELL_W = 330
CELL_H = 46
CELL_GAP = 2
COL_XS = (8, 347, 686)
LEGEND_Y = 976
FOOT_Y = 1000

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
NAVY = (13, 42, 88)
NAVY_PALE = (176, 196, 222)
LEAD_BG = (250, 250, 247)
GREY = (70, 70, 70)
GREY_FAINT = (122, 122, 122)
RULE = (216, 216, 216)
RED = (184, 28, 28)
LAND = (204, 215, 227)
LAND_LINE = (150, 165, 185)
GRATICULE = (232, 236, 240)
PIN_FILL = (178, 34, 34)

BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PLAIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

MASTHEAD_LINE = ("40 STORIES  ·  10 REGIONS  ·  WORLD MAP + 8 PINS  ·  "
                 "UTC TIMELINE  ·  ILLUSTRATED")

REGION_INK = {
    "MIDDLE EAST": (176, 84, 10),
    "EUROPE": (28, 76, 214),
    "ASIA": (14, 116, 108),
    "INDIA": (192, 64, 12),
    "USA": (30, 76, 120),
    "LATIN AMERICA": (124, 32, 204),
    "AFRICA": (20, 126, 60),
    "OCEANIA": (2, 130, 196),
    "TECH": (2, 104, 158),
    "SPORT": (76, 122, 14),
}

TRUST = {"v": "●", "s": "◐", "c": "○"}

# One dict per grid story: region, pictogram, UTC hour, trust level,
# headline and one-line summary. 39 entries; the lead makes 40.
STORIES = [
    {"region": "MIDDLE EAST", "mark": "✚", "utc": "04:00", "trust": "v",
     "head": "ISRAELI STRIKE KILLS TWO MSF MEDICS",
     "sub": "Gaza City funerals held; charity's toll hits 17"},
    {"region": "MIDDLE EAST", "mark": "⚓", "utc": "06:00", "trust": "s",
     "head": "MINES HIT TWO MORE TANKERS NEAR HORMUZ",
     "sub": "IRGC navy reports blasts close to Khasab"},
    {"region": "MIDDLE EAST", "mark": "✈", "utc": "09:00", "trust": "v",
     "head": "SAUDI DEFENCES DOWN HOUTHI MISSILES",
     "sub": "Rebels claim strikes on Riyadh airport, energy sites"},
    {"region": "MIDDLE EAST", "mark": "✈", "utc": "08:00", "trust": "s",
     "head": "IRAN SAYS IT DOWNED ENEMY DRONE",
     "sub": "Claim over Hormuz lacks outside confirmation"},
    {"region": "MIDDLE EAST", "mark": "⚠", "utc": "12:00", "trust": "s",
     "head": "HAMAS SAYS ISRAEL TARGETED AL-HAYYA",
     "sub": "Hamas leader's son survives Gaza City attack"},
    {"region": "MIDDLE EAST", "mark": "⚓", "utc": "10:00", "trust": "v",
     "head": "GULF OF ADEN HIJACK ENDS, CREW SAFE",
     "sub": "Gunmen quit seized ship; no crew harmed"},
    {"region": "MIDDLE EAST", "mark": "⚖", "utc": "14:00", "trust": "s",
     "head": "NETANYAHU FLOATS RIVAL AS PM FIRST",
     "sub": "Rotation offer to Eisenkot; talks stuck"},
    {"region": "EUROPE", "mark": "✈", "utc": "06:00", "trust": "v",
     "head": "MOSCOW CLAIMS 1,246 UKRAINIAN DRONES DOWNED",
     "sub": "Biggest overnight tally yet; Kyiv silent"},
    {"region": "EUROPE", "mark": "✈", "utc": "08:00", "trust": "v",
     "head": "TEN CIVILIANS KILLED IN UKRAINE DRONE RAIDS",
     "sub": "Seven die in Nizhyn; Chernihiv also struck"},
    {"region": "EUROPE", "mark": "⚖", "utc": "15:00", "trust": "s",
     "head": "EU BUDGET TALKS COLLAPSE",
     "sub": "Spending rows end negotiations abruptly"},
    {"region": "EUROPE", "mark": "⚖", "utc": "10:00", "trust": "s",
     "head": "HUNGARY ENDS BAN ON UKRAINE COMMANDER",
     "sub": "Travel bar on 'Magyar' Brovdi lifted"},
    {"region": "EUROPE", "mark": "⚠", "utc": "12:00", "trust": "s",
     "head": "CYBER ATTACK HITS UK PENSIONS DEPARTMENT",
     "sub": "Outage deliberate, officials say; payments flow"},
    {"region": "EUROPE", "mark": "★", "utc": "18:00", "trust": "s",
     "head": "FAR-RIGHT VIGILANTES FUEL FRENCH UNREST",
     "sub": "Officials blame vigilante groups for clashes"},
    {"region": "ASIA", "mark": "★", "utc": "02:00", "trust": "v",
     "head": "KMT TAKES TAIWAN'S LOCAL ELECTIONS",
     "sub": "Opposition wins 11 of 22 mayor, county races"},
    {"region": "ASIA", "mark": "★", "utc": "03:00", "trust": "v",
     "head": "TAIWAN BACKS NUCLEAR POWER IN REFERENDUM",
     "sub": "Yes wins 7.43m to 4.56m — 62 per cent"},
    {"region": "ASIA", "mark": "✚", "utc": "05:00", "trust": "v",
     "head": "KUNAR SCHOOL BLAST DEATH TOLL REACHES 10",
     "sub": "110 hurt, mostly children; funerals held"},
    {"region": "ASIA", "mark": "✈", "utc": "07:00", "trust": "s",
     "head": "MYANMAR AIR RAIDS KILL ABOUT 60",
     "sub": "Wedding venue in Moe Bye hit; 21 dead there"},
    {"region": "ASIA", "mark": "⚖", "utc": "09:00", "trust": "s",
     "head": "SEOUL WATCHES FOR POSSIBLE KIM CHINA TRIP",
     "sub": "Reports say Kim Jong-un may visit Beijing"},
    {"region": "ASIA", "mark": "♦", "utc": "11:00", "trust": "v",
     "head": "CHINA'S FACTORY PROFITS SURGE",
     "sub": "Fastest growth in five months"},
]
STORIES += [
    {"region": "INDIA", "mark": "⚽", "utc": "02:00", "trust": "v",
     "head": "PANT SETS WTC SIXES RECORD",
     "sub": "Indian keeper passes Stokes for most sixes"},
    {"region": "INDIA", "mark": "★", "utc": "04:00", "trust": "v",
     "head": "GUKESH, SINDAROV DRAW A FOURTH TIME, 2–2",
     "sub": "Title match stays level after game four"},
    {"region": "INDIA", "mark": "⚖", "utc": "06:00", "trust": "s",
     "head": "DMK ENDORSES DELIMITATION BILL",
     "sub": "Bill redraws seats of 97 Lok Sabha MPs"},
    {"region": "USA", "mark": "☂", "utc": "08:00", "trust": "v",
     "head": "5.0 QUAKE RATTLES LOS ANGELES",
     "sub": "Off Manhattan Beach; no serious damage"},
    {"region": "USA", "mark": "⚠", "utc": "09:00", "trust": "v",
     "head": "FIRE AT CHEVRON EL SEGUNDO REFINERY",
     "sub": "Smoke rises after quake; magnitude 4.7"},
    {"region": "USA", "mark": "★", "utc": "10:00", "trust": "v",
     "head": "MACY'S PARADE FINALLY STEPS OFF",
     "sub": "100th parade a day late after storm delay"},
    {"region": "USA", "mark": "⚙", "utc": "12:00", "trust": "v",
     "head": "OPENAI SUES APPLE IN RETURN",
     "sub": "Countersuit alleges trade-secret theft"},
    {"region": "USA", "mark": "⚠", "utc": "14:00", "trust": "s",
     "head": "US AIR FORCE CLOUD PLATFORM BREACHED",
     "sub": "Hackers hit Cloud One, Reuters reports"},
    {"region": "USA", "mark": "♦", "utc": "16:00", "trust": "s",
     "head": "GOLD AT $3,651 AS GULF TENSIONS BITE",
     "sub": "Brent $95.27; bitcoin $59,300"},
    {"region": "LATIN AMERICA", "mark": "♦", "utc": "18:00", "trust": "v",
     "head": "ARGENTINA LOSES FALKLANDS OIL CHALLENGE",
     "sub": "Tribunal lets Sea Lion drilling go ahead"},
    {"region": "LATIN AMERICA", "mark": "⚖", "utc": "20:00", "trust": "s",
     "head": "COSTA RICA TURNS AWAY UN RAPPORTEUR",
     "sub": "Albanese held at airport for two nights"},
    {"region": "LATIN AMERICA", "mark": "✈", "utc": "22:00", "trust": "s",
     "head": "BRAZILIANS TRICKED INTO FIGHTING FOR RUSSIA",
     "sub": "Men lured by big salaries, NYT finds"},
    {"region": "AFRICA", "mark": "⚖", "utc": "13:00", "trust": "s",
     "head": "ALGERIA COUNTS LOCAL ELECTION VOTES",
     "sub": "Polls close; tallies begin across country"},
    {"region": "AFRICA", "mark": "⚠", "utc": "15:00", "trust": "s",
     "head": "ETHIOPIA–TIGRAY FIGHTING FLARES AGAIN",
     "sub": "Clashes spread along Eritrea border"},
    {"region": "AFRICA", "mark": "✚", "utc": "17:00", "trust": "s",
     "head": "WHO KEEPS EBOLA EMERGENCY IN PLACE",
     "sub": "DR Congo outbreak still running"},
    {"region": "OCEANIA", "mark": "★", "utc": "19:00", "trust": "v",
     "head": "VICTORIA POISED FOR COALITION WIN",
     "sub": "Labor faces defeat after 12 years"},
    {"region": "OCEANIA", "mark": "⚖", "utc": "21:00", "trust": "s",
     "head": "SYDNEY BUYERS CHASE $24M IN DEPOSITS",
     "sub": "Nearly 300 deposits missing; lawyer suspended"},
    {"region": "TECH", "mark": "⚙", "utc": "23:00", "trust": "s",
     "head": "AI 'BOMBSHELL' MAY BREAK ENCRYPTION",
     "sub": "Models near old maths problems, experts warn"},
    {"region": "TECH", "mark": "⚙", "utc": "01:00", "trust": "s",
     "head": "DUROV WARNS IPHONE OWNERS OF HACKS",
     "sub": "Old iOS versions targeted, Telegram boss says"},
    {"region": "SPORT", "mark": "⚽", "utc": "19:00", "trust": "v",
     "head": "SPAIN SWEEP BRITAIN 2–0 IN DAVIS CUP",
     "sub": "Alcaraz sends Spain into the final"},
]

LEAD = {
    "tag": "EUROPE · SPAIN",
    "head": "SPAIN GOES TO THE POLLS IN SNAP ELECTION",
    "dek": "38.7m can vote for 350 seats; polls tip the conservative PP",
    "chips": [("38.7M", "VOTERS"), ("350", "SEATS"), ("176", "TO WIN")],
}

# Numbered map pins: (number, longitude, latitude, place, caption).
PINS = [
    (1, -4, 40, "MADRID", "Snap vote under way"),
    (2, 71, 35, "KUNAR", "School blast: 10 dead"),
    (3, 34, 31, "GAZA", "Two MSF medics killed"),
    (4, 56, 26, "HORMUZ", "Tankers struck by mines"),
    (5, 30, 50, "KYIV", "1,246 drones claimed down"),
    (6, 121, 25, "TAIPEI", "KMT wins; nuclear vote passes"),
    (7, 97, 20, "MOE BYE", "Air raids kill about 60"),
    (8, -118, 34, "LOS ANGELES", "Magnitude 5.0 quake"),
]

# Timeline ticks: (UTC hour, label, label row 0 or 1).
TICKS = [
    (0.0, "TAIWAN POLLS", 0),
    (2.0, "KMT VICTORY", 1),
    (5.0, "KUNAR TOLL 10", 0),
    (9.0, "SPAIN POLLS OPEN", 1),
    (12.0, "NETANYAHU FLOATS DEAL", 0),
    (14.0, "UK PENSIONS HACK", 1),
    (19.0, "SPAIN IN DAVIS CUP FINAL", 0),
    (22.0, "ARGENTINA OIL RULING", 1),
]

# Simplified continent outlines, equirectangular (lon, lat) points.
LANDMASSES = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 70), (-85, 68),
     (-80, 72), (-70, 62), (-60, 55), (-55, 47), (-65, 44), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-95, 19), (-100, 17),
     (-105, 20), (-110, 23), (-115, 29), (-120, 34), (-125, 40),
     (-125, 49), (-135, 58), (-150, 60), (-160, 58)],
    [(-78, 8), (-76, 2), (-72, -4), (-64, -4), (-55, -2), (-50, -4),
     (-42, -8), (-38, -14), (-40, -22), (-48, -28), (-56, -35),
     (-64, -42), (-69, -50), (-71, -54), (-73, -44), (-72, -32),
     (-71, -22), (-74, -16), (-79, -8), (-81, -3), (-79, 5)],
    [(-16, 16), (-12, 26), (-6, 33), (0, 36), (8, 37), (12, 34),
     (20, 32), (30, 31), (34, 28), (36, 22), (38, 18), (42, 12),
     (48, 11), (51, 10), (46, 4), (42, -2), (40, -10), (36, -18),
     (32, -26), (28, -33), (20, -35), (16, -30), (13, -20), (12, -10),
     (9, 0), (9, 4), (-8, 5), (-14, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (0, 46), (2, 50), (4, 53), (8, 57),
     (10, 59), (14, 56), (18, 56), (22, 58), (25, 60), (28, 66),
     (30, 70), (34, 68), (38, 66), (42, 64), (44, 60), (40, 56),
     (38, 50), (34, 46), (30, 45), (26, 42), (23, 39), (20, 40),
     (16, 38), (12, 38), (8, 39), (3, 38), (-1, 37), (-6, 36)],
    [(40, 68), (48, 70), (56, 71), (66, 72), (76, 73), (86, 74),
     (96, 75), (106, 76), (116, 74), (126, 72), (136, 71), (146, 72),
     (156, 70), (164, 66), (172, 65), (176, 62), (168, 60), (160, 55),
     (156, 51), (148, 44), (140, 40), (134, 34), (128, 30), (122, 26),
     (116, 22), (110, 19), (106, 14), (102, 8), (99, 10), (96, 15),
     (92, 21), (88, 22), (84, 19), (80, 14), (77, 8), (75, 12),
     (72, 20), (68, 23), (64, 25), (60, 25), (56, 26), (52, 28),
     (48, 30), (44, 31), (41, 34), (39, 38), (38, 44), (38, 52),
     (38, 60)],
    [(114, -22), (114, -30), (116, -34), (122, -34), (128, -32),
     (134, -34), (140, -38), (146, -39), (150, -37), (153, -31),
     (153, -26), (150, -22), (146, -19), (142, -11), (140, -14),
     (136, -12), (132, -12), (128, -14), (124, -16), (120, -19),
     (116, -21)],
]

MAP_LEFT = 8
MAP_RIGHT = 640
MAP_TOP = 148
MAP_BOT = 292


def load_font(bold, size):
    """Fetch a DejaVu face at the requested weight and size."""
    return ImageFont.truetype(BOLD_PATH if bold else PLAIN_PATH, size)


def text_width(dr, s, f):
    """Pixel width of a string in the given face."""
    return dr.textlength(s, font=f)


def wrap_lines(dr, s, f, width, max_lines):
    """Greedy word wrap, capped at max_lines, last line ellipsised."""
    out = []
    rest = s.split()
    cur = ""
    while rest and len(out) < max_lines:
        word = rest.pop(0)
        trial = word if not cur else cur + " " + word
        if text_width(dr, trial, f) <= width or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur and len(out) < max_lines:
        out.append(cur)
    if out and len(out) == max_lines and rest:
        tail = out[-1]
        while tail and text_width(dr, tail + " …", f) > width:
            tail = tail.rsplit(" ", 1)[0] if " " in tail else tail[:-1]
        out[-1] = tail + " …"
    return out


def one_line(dr, s, f, width):
    """Squeeze a string onto one line, trimming at a word edge."""
    if text_width(dr, s, f) <= width:
        return s
    kept = ""
    for word in s.split():
        trial = word if not kept else kept + " " + word
        if text_width(dr, trial + " …", f) <= width:
            kept = trial
        else:
            break
    return (kept + " …") if kept else s[:1] + "…"


def centered(dr, s, f, fill, y, cx=PAGE_W // 2):
    """Draw a string centred on cx at height y."""
    w = text_width(dr, s, f)
    dr.text((cx - w / 2, y), s, font=f, fill=fill)


_SEEN_GLYPHS = {}


def glyph_supported(ch):
    """Whether DejaVu draws this glyph (pixels differ from .notdef)."""
    if ch in _SEEN_GLYPHS:
        return _SEEN_GLYPHS[ch]
    face = load_font(False, 20)

    def pixels(g):
        tile = Image.new("L", (24, 24), 0)
        ImageDraw.Draw(tile).text((2, 2), g, font=face, fill=255)
        return tile.tobytes()

    ok = pixels(ch) != pixels("\uffff")
    _SEEN_GLYPHS[ch] = ok
    return ok


def icon(ch):
    """The glyph itself, or a star when the face lacks it."""
    return ch if glyph_supported(ch) else "★"


def paint_masthead(dr):
    """Navy band: the date, then the spec-sheet tagline."""
    dr.rectangle([0, 0, PAGE_W, BAND_H], fill=NAVY)
    centered(dr, "SUNDAY, 29 NOVEMBER 2026", load_font(True, 30), WHITE, 4)
    centered(dr, MASTHEAD_LINE, load_font(False, 12), NAVY_PALE, 40)


def paint_chip(dr, x0, y0, big, small):
    """One bordered fact chip: big value over a small label."""
    w, h = 62, 48
    dr.rectangle([x0, y0, x0 + w, y0 + h], outline=RED, width=2)
    centered(dr, big, load_font(True, 16), RED, y0 + 4, cx=x0 + w // 2)
    centered(dr, small, load_font(True, 8), GREY, y0 + 27, cx=x0 + w // 2)


def paint_lead(dr):
    """Lead strip: tag, headline, dek and three fact chips."""
    dr.rectangle([0, LEAD_Y0, PAGE_W, LEAD_Y1], fill=LEAD_BG)
    dr.rectangle([0, LEAD_Y0, 6, LEAD_Y1], fill=RED)
    dr.text((18, LEAD_Y0 + 4), LEAD["tag"], font=load_font(True, 11),
            fill=RED)
    dr.text((18, LEAD_Y0 + 22), LEAD["head"], font=load_font(True, 24),
            fill=BLACK)
    dr.text((18, LEAD_Y0 + 54), LEAD["dek"], font=load_font(False, 13),
            fill=GREY)
    chips = LEAD["chips"]
    start = PAGE_W - 12 - len(chips) * (62 + 6) + 6
    for i, (big, small) in enumerate(chips):
        paint_chip(dr, start + i * (62 + 6), LEAD_Y0 + 12, big, small)


def project(lon, lat):
    """Equirectangular projection of lon/lat into the map box."""
    x = MAP_LEFT + (lon + 180.0) / 360.0 * (MAP_RIGHT - MAP_LEFT)
    y = MAP_TOP + (80.0 - lat) / 140.0 * (MAP_BOT - MAP_TOP)
    return x, y


def paint_map(dr):
    """Schematic world map with numbered pins, plus the pin key."""
    dr.text((MAP_LEFT, MAP_Y0 + 2), "ON THE MAP — 8 PINNED STORIES",
            font=load_font(True, 11), fill=BLACK)
    for lon in range(-120, 181, 60):
        gx, _ = project(lon, 0)
        dr.line([(gx, MAP_TOP), (gx, MAP_BOT)], fill=GRATICULE, width=1)
    for lat in (60, 30, 0, -30):
        _, gy = project(0, lat)
        dr.line([(MAP_LEFT, gy), (MAP_RIGHT, gy)], fill=GRATICULE, width=1)
    for poly in LANDMASSES:
        pts = [project(lon, lat) for lon, lat in poly]
        dr.polygon(pts, fill=LAND, outline=LAND_LINE)
    for lon, lat, rx, ry in [(-2, 54, 4, 7), (139, 37, 4, 8),
                             (167, -42, 4, 6), (174, -41, 3, 5)]:
        ix, iy = project(lon, lat)
        dr.ellipse([ix - rx, iy - ry, ix + rx, iy + ry],
                   fill=LAND, outline=LAND_LINE)
    for num, lon, lat, _place, _cap in PINS:
        px, py = project(lon, lat)
        r = 9
        dr.ellipse([px - r, py - r, px + r, py + r], fill=PIN_FILL,
                   outline=WHITE, width=2)
        label = str(num)
        lw = text_width(dr, label, load_font(True, 10))
        dr.text((px - lw / 2, py - 7), label, font=load_font(True, 10),
                fill=WHITE)
    lx = 652
    dr.text((lx, MAP_Y0 + 2), "WHERE IT HAPPENED",
            font=load_font(True, 11), fill=BLACK)
    yy = MAP_Y0 + 20
    for num, _lon, _lat, place, cap in PINS:
        r = 7
        dr.ellipse([lx, yy, lx + 2 * r, yy + 2 * r], fill=PIN_FILL)
        lw = text_width(dr, str(num), load_font(True, 9))
        dr.text((lx + r - lw / 2, yy), str(num), font=load_font(True, 9),
                fill=WHITE)
        dr.text((lx + 20, yy), place, font=load_font(True, 10), fill=BLACK)
        pw = text_width(dr, place + "  ", load_font(True, 10))
        dr.text((lx + 20 + pw, yy), "— " + cap, font=load_font(False, 10),
                fill=GREY)
        yy += 17


def paint_timeline(dr):
    """UTC strip: a 00:00–24:00 axis with eight event ticks.

    Tick labels alternate between two rows above the axis so neighbours
    never collide; hour labels sit below the axis.
    """
    x0, x1 = 8, PAGE_W - 8
    axis = TIME_Y1 - 12
    hw = text_width(dr, "THE DAY IN UTC", load_font(True, 11))
    dr.text((x1 - hw, TIME_Y0 + 2), "THE DAY IN UTC",
            font=load_font(True, 11), fill=BLACK)
    dr.line([(x0, axis), (x1, axis)], fill=BLACK, width=2)
    for hour in range(0, 25, 4):
        hx = x0 + hour / 24.0 * (x1 - x0)
        dr.line([(hx, axis), (hx, axis + 5)], fill=BLACK, width=1)
        tag = f"{hour:02d}:00"
        tw = text_width(dr, tag, load_font(False, 8))
        tx = min(max(hx - tw / 2, x0), x1 - tw)
        dr.text((tx, axis + 6), tag, font=load_font(False, 8),
                fill=GREY_FAINT)
    for hour, tag, row in TICKS:
        tx = x0 + hour / 24.0 * (x1 - x0)
        ly = TIME_Y0 + 2 + row * 12
        tw = text_width(dr, tag, load_font(True, 8))
        lx = min(max(tx - tw / 2, x0), x1 - tw)
        dr.text((lx, ly), tag, font=load_font(True, 8), fill=RED)
        dr.line([(tx, ly + 10), (tx, axis)], fill=RED, width=1)
        dr.ellipse([tx - 3, axis - 3, tx + 3, axis + 3], fill=RED)


def paint_cell(dr, x, y, story):
    """One grid cell: colour bar, region + UTC + trust, icon, headline."""
    ink = REGION_INK[story["region"]]
    dr.rectangle([x, y, x + CELL_W, y + CELL_H], fill=WHITE,
                 outline=RULE, width=1)
    dr.rectangle([x, y, x + 4, y + CELL_H], fill=ink)
    ix = x + 12
    iw = CELL_W - 20
    tagline = f"{story['region']} · {story['utc']} UTC"
    dr.text((ix, y + 2), tagline, font=load_font(True, 8), fill=ink)
    mark = TRUST[story["trust"]]
    mw = text_width(dr, mark, load_font(True, 9))
    dr.text((x + CELL_W - 34 - mw, y + 2), mark, font=load_font(True, 9),
            fill=ink)
    dr.text((x + CELL_W - 26, y + 0), icon(story["mark"]),
            font=load_font(False, 13), fill=ink)
    face = load_font(True, 11)
    for j, line in enumerate(wrap_lines(dr, story["head"], face, iw, 2)):
        dr.text((ix, y + 13 + j * 12), line, font=face, fill=BLACK)
    dek = one_line(dr, story["sub"], load_font(False, 9), iw)
    dr.text((ix, y + 36), dek, font=load_font(False, 9), fill=GREY)


def paint_grid(dr):
    """Three columns by thirteen rows of story cells."""
    for idx, story in enumerate(STORIES):
        col, row = idx % COLS, idx // COLS
        paint_cell(dr, COL_XS[col], GRID_Y0 + row * (CELL_H + CELL_GAP),
                   story)


def paint_footer(dr):
    """Trust-mark key, source line and credit line."""
    centered(dr,
             "● CONFIRMED BY 2+ WIRES   ◐ ONE SOURCE   "
             "○ UNCONFIRMED CLAIM  —  SOURCES: REUTERS, AP, AFP, "
             "BBC, NYT, GUARDIAN",
             load_font(False, 10), GREY, LEGEND_Y)
    centered(dr,
             "SUNDAY 29 NOVEMBER 2026  ·  40 STORIES  ·  10 REGIONS  ·  "
             "ALL TIMES UTC",
             load_font(False, 10), GREY_FAINT, FOOT_Y)


def build_page():
    """Compose the whole front page and hand back the image."""
    page = Image.new("RGB", (PAGE_W, PAGE_H), WHITE)
    dr = ImageDraw.Draw(page)
    paint_masthead(dr)
    paint_lead(dr)
    paint_map(dr)
    paint_timeline(dr)
    paint_grid(dr)
    paint_footer(dr)
    return page


def build_and_save():
    """Render the page, write the PNG, and report its size."""
    page = build_page()
    page.save(OUT_PATH, "PNG", optimize=True)
    size = os.path.getsize(OUT_PATH)
    print(f"Saved {OUT_PATH}: {page.size[0]}x{page.size[1]}, {size} bytes")


if __name__ == "__main__":
    build_and_save()
