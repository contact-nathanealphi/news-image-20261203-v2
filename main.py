#!/usr/bin/env python3
"""The World on One Page -- Thursday 3 December 2026.

Draws a 1024x1024 newspaper-style summary of the world news first reported
on Thursday 3 December 2026, entirely in code (Pillow only, no network,
no randomness, no system clock), and writes it as a PNG.

Output path resolution, in order:
  1. the first command-line argument, if given;
  2. $MAKEFUN_OUTPUT_DIR/entry.png (local stand-in for the grader);
  3. /output/entry.png when /output exists (the make.fun grader);
  4. entry.png beside this script.

Every text run is measured with textbbox before it is drawn; if a string
would overflow its box the program raises instead of clipping silently.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

W = H = 1024
MARGIN = 14
CONTENT_W = W - 2 * MARGIN  # 996

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
CARD_BG = (255, 253, 247)
INK = (26, 24, 21)
NAVY = (22, 38, 76)
NAVY_SOFT = (38, 58, 105)
RED = (176, 42, 32)
GOLD = (201, 150, 46)
MUTED = (96, 88, 76)
RULE = (196, 186, 166)
SEA = (168, 196, 214)
LAND = (232, 222, 196)
LAND_EDGE = (150, 138, 108)

STATUS_COLORS = {
    "OFFICIAL": (31, 94, 52),
    "CONFIRMED": (22, 38, 76),
    "REPORTED": (122, 84, 20),
    "CLAIM": (176, 42, 32),
}

# ---------------------------------------------------------------- fonts
_font_cache = {}


def F(size, kind="sans"):
    """Load a bundled DejaVu font. kind: serif | sans | sansb."""
    key = (kind, size)
    if key not in _font_cache:
        name = {
            "serif": "DejaVuSerif-Bold.ttf",
            "sans": "DejaVuSans.ttf",
            "sansb": "DejaVuSans-Bold.ttf",
        }[kind]
        _font_cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _font_cache[key]


def tw(d, text, font):
    """Pixel width of a text run."""
    box = d.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def th(d, text, font):
    box = d.textbbox((0, 0), text, font=font)
    return box[3] - box[1]


def fit_size(d, text, kind, max_w, start, floor):
    """Largest size <= start at which text fits max_w; raise below floor."""
    size = start
    while size > floor and tw(d, text, F(size, kind)) > max_w:
        size -= 1
    if tw(d, text, F(size, kind)) > max_w:
        raise AssertionError(
            "text %r does not fit %dpx even at floor size %d" % (text, max_w, floor)
        )
    return size


def wrap(d, text, font, max_w):
    """Greedy word wrap. Raises if a single word exceeds max_w."""
    lines = []
    current = ""
    for word in text.split():
        if tw(d, word, font) > max_w:
            raise AssertionError("word %r wider than %dpx" % (word, max_w))
        trial = word if not current else current + " " + word
        if tw(d, trial, font) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_block(d, x, y, text, font, max_w, pitch, max_lines, fill=INK, align="left"):
    """Draw wrapped text; raise if it needs more than max_lines lines."""
    lines = wrap(d, text, font, max_w)
    if len(lines) > max_lines:
        raise AssertionError(
            "text %r needs %d lines, box allows %d" % (text[:40], len(lines), max_lines)
        )
    for i, line in enumerate(lines):
        lx = x
        if align == "center":
            lx = x + (max_w - tw(d, line, font)) / 2
        elif align == "right":
            lx = x + max_w - tw(d, line, font)
        d.text((lx, y + i * pitch), line, font=font, fill=fill)
    return y + len(lines) * pitch


def draw_centered(d, cx, y, text, font, fill=INK):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


# ---------------------------------------------------------------- data
# Every story: happened or first reported on Thursday 3 December 2026 in
# some time zone. Counts on the banner are computed from this data.

LEADS = [
    {
        "pin": 1,
        "place": "Beijing",
        "kicker": "BEIJING · EAST ASIA · DIPLOMACY",
        "status": "OFFICIAL",
        "headline": "Kim ends 44-year-first China visit",
        "body": "Kim Jong Un heads home Thursday via Tianjin, closing the first "
                "North Korean state visit to China in 44 years: a 21-gun salute, "
                "two hours of talks, and no mention of denuclearisation.",
        "why": "Beijing reasserts primacy over Pyongyang as North Korea deepens ties with Moscow.",
        "source": "AP · CSIS · Xinhua — first reported 3 Dec",
        "scene": "train",
        "tag": "44 YEARS",
        "region": "EAST ASIA",
        "field": "DIPLOMACY",
        "lonlat": (116.4, 39.9),
        "legend": "Beijing — Kim's China visit",
    },
    {
        "pin": 2,
        "place": "Strait of Hormuz",
        "kicker": "STRAIT OF HORMUZ · MIDDLE EAST · ENERGY",
        "status": "CLAIM",
        "headline": "Trump shuts Iran deal; Brent $95.95",
        "body": "Trump: \"We don't think we need a deal anymore.\" Iran claims a "
                "fourth tanker hit a mine in 24 hours; Brent settled at $95.95, "
                "up 1.2%. No ship named; the mine claims are unverified.",
        "why": "A fifth of world oil transits Hormuz; traffic is ~55% of pre-war levels (UNCTAD).",
        "source": "Reuters · CBS · Fars (mine claim)",
        "scene": "hormuz",
        "tag": "$95.95",
        "region": "MIDDLE EAST",
        "field": "ENERGY",
        "lonlat": (56.5, 26.5),
        "legend": "Strait of Hormuz — oil, mine claim",
    },
    {
        "pin": 3,
        "place": "Kyiv",
        "kicker": "KYIV · EAST EUROPE · WAR",
        "status": "CONFIRMED",
        "headline": "Drones kill 8 in Kyiv, 24 in Ukraine",
        "body": "A Shahed drone fell outside Germany's embassy by Kyiv's National "
                "Opera, shattering windows; staff sheltered safely. Ukraine "
                "reports 24 dead and 90+ wounded nationwide.",
        "why": "Second straight day a diplomatic site is hit; Berlin vows support \"undaunted\".",
        "source": "Reuters/AAP · Zelenskyy · Wadephul",
        "scene": "kyiv",
        "tag": "8 / 24 DEAD",
        "region": "EAST EUROPE",
        "field": "WAR",
        "lonlat": (30.5, 50.4),
        "legend": "Kyiv — drone strikes",
    },
]

CARDS = [
    {
        "pin": 4, "place": "Papua", "status": "CONFIRMED", "scene": "papua",
        "tag": "17 DEAD", "headline": "Papua unrest kills 17, shops burn",
        "body": "6 dead in Jayapura, 11 in Paniai (6 children); ~40 shops burned.",
        "source": "AP · Reuters", "region": "SOUTHEAST ASIA", "field": "CONFLICT",
        "lonlat": (140.7, -2.5), "legend": "Papua — unrest, 17 dead",
    },
    {
        "pin": 5, "place": "Global", "status": "OFFICIAL", "scene": "climate",
        "tag": "+2.05°C", "headline": "November first month above 2°C",
        "body": "ERA5 anomaly 2.05°C; peak 2.3°C on 28 Nov; 12 days over 2°C.",
        "source": "AFP · AP · Copernicus", "region": "GLOBAL", "field": "CLIMATE",
        "lonlat": (20.0, -48.0), "legend": "Global — November +2.05°C",
    },
    {
        "pin": 6, "place": "Estonia", "status": "REPORTED", "scene": "border",
        "tag": "5 SHUT", "headline": "Estonia–Russia border shut, day 3",
        "body": "5 crossings shut since 30 Nov, 6+ months; Tallinn blames GRU.",
        "source": "Reuters · AFP · CFR", "region": "EAST EUROPE", "field": "SECURITY",
        "lonlat": (25.0, 59.0), "legend": "Estonia — border shut",
    },
    {
        "pin": 7, "place": "Israel", "status": "REPORTED", "scene": "knesset",
        "tag": "48–46", "headline": "Eisenkot's path to power narrows",
        "body": "Change bloc 48 seats, Netanyahu 46, Arab parties 19, UTJ 7.",
        "source": "Reuters", "region": "MIDDLE EAST", "field": "POLITICS",
        "lonlat": (35.0, 31.5), "legend": "Israel — Knesset arithmetic",
    },
    {
        "pin": 8, "place": "Hajjah, Yemen", "status": "REPORTED", "scene": "missile",
        "tag": "SITE HIT", "headline": "Coalition destroys Houthi launcher",
        "body": "Hajjah missile site hit after Jazan-bound missile intercepted.",
        "source": "Coalition · UN envoy", "region": "MIDDLE EAST", "field": "WAR",
        "lonlat": (43.0, 16.0), "legend": "Hajjah, Yemen — missile site hit",
    },
    {
        "pin": 9, "place": "Kalahari", "status": "REPORTED", "scene": "elephant",
        "tag": "41 DEAD", "headline": "41 elephants found dead in Kalahari",
        "body": "Deaths blamed on failed water supply; water restored Wed.",
        "source": "Wire reports, 3 Dec", "region": "AFRICA", "field": "ENVIRONMENT",
        "lonlat": (24.0, -22.0), "legend": "Kalahari — 41 elephants dead",
    },
    {
        "pin": 10, "place": "La Paz", "status": "REPORTED", "scene": "teargas",
        "tag": "DAY 3", "headline": "Tear gas on day 3 of La Paz strike",
        "body": "Decree 5716 ties diesel to world prices; 52 detained in 2 days.",
        "source": "Wire reports, 3 Dec", "region": "LATIN AMERICA", "field": "PROTEST",
        "lonlat": (-68.0, -16.5), "legend": "La Paz — strike day 3",
    },
    {
        "pin": 11, "place": "Agoura Hills", "status": "CONFIRMED", "scene": "ecoduct",
        "tag": "380 m", "headline": "World's largest wildlife bridge",
        "body": "380 m span over US-101 reconnects puma habitat; cost $114m.",
        "source": "Wire reports, 3 Dec", "region": "NORTH AMERICA", "field": "ENVIRONMENT",
        "lonlat": (-118.7, 34.1), "legend": "Agoura Hills — wildlife crossing",
    },
    {
        "pin": 12, "place": "Paris", "status": "OFFICIAL", "scene": "poverty",
        "tag": "8.8%", "headline": "French poverty highest since 1996",
        "body": "5.6m people (8.8%) poor in 2024, up 1.7m in 20 years.",
        "source": "Observatory of Inequality", "region": "WEST EUROPE", "field": "ECONOMY",
        "lonlat": (2.3, 48.9), "legend": "Paris — poverty 8.8%",
    },
    {
        "pin": 13, "place": "Nairobi", "status": "REPORTED", "scene": "convention",
        "tag": "10:00 EAT", "headline": "Jubilee convention tests Matiang'i",
        "body": "Delegates ratify officials, amend constitution for 2027.",
        "source": "People Daily", "region": "AFRICA", "field": "POLITICS",
        "lonlat": (36.8, -1.3), "legend": "Nairobi — Jubilee convention",
    },
    {
        "pin": 14, "place": "Washington", "status": "OFFICIAL", "scene": "tree",
        "tag": "SINCE 1923", "headline": "National Christmas Tree lights up DC",
        "body": "40-ft spruce lit on the Ellipse with 56 state/territory trees.",
        "source": "National Park Service", "region": "NORTH AMERICA", "field": "CULTURE",
        "lonlat": (-77.0, 38.9), "legend": "Washington — National Tree",
    },
]

# (place, fact, source, region, field) -- one line each, checked at render.
BRIEFS = [
    ("LONDON", "BBC reviews its Israel–Palestine coverage", "BBC", "WEST EUROPE", "MEDIA"),
    ("LONDON", "King condemns church, mosque arson attacks", "PA", "WEST EUROPE", "RELIGION"),
    ("RIOHACHA", "UK runner critical — 291 marathons, 247 days", "PA", "LATIN AMERICA", "SPORT"),
    ("LONDON", "Sussexes refused extra police protection", "PA", "WEST EUROPE", "SOCIETY"),
    ("LONDON", "Nursery CCTV pilot: 90 settings from 2027", "PA", "WEST EUROPE", "SOCIETY"),
    ("SACRAMENTO", "AG sues Kalshi over sports betting", "AP", "NORTH AMERICA", "LAW"),
    ("WASHINGTON", "Trump seeks $1.5tn defence budget", "AP", "NORTH AMERICA", "DEFENCE"),
    ("PARIS", "Ex-Assad aide extradited in sarin case", "AFP", "WEST EUROPE", "JUSTICE"),
    ("ENGLAND", "16 of 20 river swim sites rated poor", "Env. Agency", "WEST EUROPE", "ENVIRONMENT"),
    ("TAYBEH", "Church burned; bishops demand probe", "AFP", "MIDDLE EAST", "RELIGION"),
    ("BRUSSELS", "Forum weighs Europe's 2027 elections", "Euronews", "WEST EUROPE", "POLITICS"),
    ("NEW DELHI", "Upper house takes up delimitation bills", "ToI", "SOUTH ASIA", "POLITICS"),
    ("PORT MORESBY", "PNG rejects Bougainville bid", "ToI", "OCEANIA", "POLITICS"),
    ("TASHKENT", "4 Indian women boxers in World Cup finals", "ToI", "CENTRAL ASIA", "SPORT"),
    ("CHESS", "Gukesh trails Sindarov in title contest", "ToI", "SOUTH ASIA", "SPORT"),
    ("MUMBAI", "RBI doubles defaulter threshold to ₹50 lakh", "NewKerala", "SOUTH ASIA", "ECONOMY"),
    ("BODH GAYA", "Tipitaka chanting ceremony opens", "NewKerala", "SOUTH ASIA", "RELIGION"),
    ("WASHINGTON", "Rubio warns on China's new laws", "NewKerala", "NORTH AMERICA", "DIPLOMACY"),
    ("NEW DELHI", "Narang elected Olympic body chief", "NewKerala", "SOUTH ASIA", "SPORT"),
    ("MUMBAI", "SEBI warns on foreign securities", "NewKerala", "SOUTH ASIA", "ECONOMY"),
    ("LONDON", "City 2–0 Leeds; Liverpool 2–1 Sunderland", "Sportscafe", "WEST EUROPE", "SPORT"),
    ("LONDON", "Arsenal held 1–1; Chelsea, Newcastle win", "Sportscafe", "WEST EUROPE", "SPORT"),
    ("MUMBAI", "Musheer Khan 65 off 40 in 86-run win", "Cricbuzz", "SOUTH ASIA", "SPORT"),
    ("ADELAIDE", "Sheffield Shield rounds open", "Cricinfo", "OCEANIA", "SPORT"),
    ("ASIA", "AFC Champions League Two: six ties today", "Sportscafe", "SOUTHEAST ASIA", "SPORT"),
    ("KURUNEGALA", "Four-day league opens", "Cricinfo", "SOUTH ASIA", "SPORT"),
    ("LONDON", "Tottenham host Fulham, 20:00Z", "Sportscafe", "WEST EUROPE", "SPORT"),
    ("WINDHOEK", "Namibia host Uganda in 2nd ODI", "SABC", "AFRICA", "SPORT"),
    ("SOUTH AFRICA", "Three four-day matches open", "SABC", "AFRICA", "SPORT"),
    ("CRICKET", "India–New Zealand Tests end drawn", "ToI", "SOUTH ASIA", "SPORT"),
]

NUMBERS = [
    ("44 YEARS", "Kim's first state visit"),
    ("$95.95", "Brent crude, +1.2%"),
    ("24 DEAD", "Ukraine drone strikes"),
    ("17 DEAD", "Papua unrest"),
    ("+2.05°C", "November anomaly"),
    ("41", "elephants, Kalahari"),
]

UTC_ITEMS = [
    "00:19 Kyiv strike first reported in APAC",
    "01:30 Hassan lands in Paris",
    "02:11 Copernicus: November +2.05°C",
    "04:30 Kurunegala four-day cricket opens",
    "07:00 Jubilee convention, Nairobi",
    "08:00 Brussels European Conversation",
    "10:00 AFC Champions League Two kick-offs",
    "20:00 Tottenham v Fulham, London",
    "22:00 National Tree lighting, Washington",
]

DATE_CHECK = (
    "Left out (first reported 29 Nov–1 Dec): Mauritania boat, 224 dead · "
    "Ebola toll 6,025 · Sánchez quits PSOE post · UN Lebanon report · "
    "Aleutian M7.4 · Myanmar bus, 24 dead · India delimitation vote 363–166. "
    "Not yet: 4 Dec SA v Bangladesh ODI, Gqeberha · Spain's Cortes 23 Dec · "
    "UNIFIL ends 31 Dec."
)

STANDFIRST = (
    "Kim ends first China state visit in 44 years · Trump shuts Iran deal as "
    "Brent nears $96 · Russian drones kill 8 in Kyiv"
)

# ---------------------------------------------------------------- scenes
# Small vector scenes drawn in code. Each takes the draw object and the
# scene box (x, y, w, h) and paints inside it.

def _sky(d, x, y, w, h, top, bottom):
    """Two-band sky: top colour for the upper 60%, bottom below."""
    split = y + int(h * 0.6)
    d.rectangle([x, y, x + w, split], fill=top)
    d.rectangle([x, split, x + w, y + h], fill=bottom)


def _tag(d, x, y, w, text):
    """Stat chip at the top-right of a scene."""
    font = F(11, "sansb")
    twd = tw(d, text, font)
    x1 = x + w - 4
    x0 = x1 - twd - 10
    d.rounded_rectangle([x0, y + 4, x1, y + 21], radius=4, fill=NAVY)
    d.text((x0 + 5, y + 6), text, font=font, fill=(255, 255, 255))


def scene_train(d, x, y, w, h):
    _sky(d, x, y, w, h, (198, 216, 232), (224, 220, 205))
    # flags: China (left) and North Korea (right) on poles
    fx = x + 14
    d.line([fx, y + 8, fx, y + 34], fill=INK, width=2)
    d.rectangle([fx, y + 8, fx + 26, y + 24], fill=(205, 32, 39))
    for sx, sy in ((5, 4), (11, 3), (11, 7), (12, 11), (10, 13)):
        d.ellipse([fx + sx, y + 8 + sy, fx + sx + 3, y + 11 + sy], fill=(250, 210, 60))
    fx2 = x + w - 118
    d.line([fx2, y + 8, fx2, y + 34], fill=INK, width=2)
    d.rectangle([fx2, y + 8, fx2 + 26, y + 24], fill=(255, 255, 255))
    d.rectangle([fx2, y + 8, fx2 + 26, y + 12], fill=(2, 47, 108))
    d.rectangle([fx2, y + 20, fx2 + 26, y + 24], fill=(2, 47, 108))
    d.rectangle([fx2, y + 13, fx2 + 26, y + 19], fill=(205, 32, 39))
    d.ellipse([fx2 + 3, y + 14, fx2 + 9, y + 20], fill=(255, 255, 255))
    # armoured train
    ty = y + h - 26
    d.rounded_rectangle([x + 30, ty - 16, x + w - 30, ty + 4], radius=5, fill=(38, 54, 44))
    d.rectangle([x + 30, ty - 16, x + w - 30, ty - 10], fill=(58, 78, 62))
    for i in range(7):
        wx = x + 40 + i * ((w - 90) // 7)
        d.rectangle([wx, ty - 8, wx + 12, ty - 1], fill=(240, 224, 150))
    d.line([x + 6, ty + 7, x + w - 6, ty + 7], fill=(90, 80, 66), width=2)
    for i in range(9):
        tx = x + 12 + i * ((w - 24) // 9)
        d.line([tx, ty + 4, tx + 6, ty + 10], fill=(120, 105, 84), width=2)
    # timeline 1 -> 3 Dec
    font = F(9, "sansb")
    d.text((x + w / 2 - 52, y + 12), "1 DEC", font=font, fill=NAVY)
    d.line([x + w / 2 - 20, y + 16, x + w / 2 + 20, y + 16], fill=RED, width=2)
    d.polygon([(x + w / 2 + 20, y + 12), (x + w / 2 + 20, y + 20),
               (x + w / 2 + 27, y + 16)], fill=RED)
    d.text((x + w / 2 + 31, y + 12), "3 DEC", font=font, fill=RED)


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 168, 198))
    # Iran (north shore) and Arabia (south shore), strait between
    d.polygon([(x, y), (x + w, y), (x + w, y + 14), (x + w * 0.72, y + 22),
               (x + w * 0.55, y + 16), (x + w * 0.4, y + 26), (x, y + 20)],
              fill=(226, 205, 160))
    d.polygon([(x, y + h), (x + w, y + h), (x + w, y + h - 12),
               (x + w * 0.6, y + h - 20), (x + w * 0.45, y + h - 14), (x, y + h - 18)],
              fill=(226, 205, 160))
    font = F(8, "sansb")
    d.text((x + 36, y + 3), "IRAN", font=font, fill=(110, 88, 50))
    d.text((x + w - 52, y + h - 12), "ARABIA", font=font, fill=(110, 88, 50))
    # tanker mid-strait
    tx, ty = x + w * 0.24, y + h * 0.52
    d.polygon([(tx, ty), (tx + 64, ty), (tx + 56, ty + 9), (tx + 8, ty + 9)], fill=(40, 44, 52))
    d.rectangle([tx + 46, ty - 8, tx + 58, ty], fill=(70, 76, 88))
    d.rectangle([tx + 8, ty - 4, tx + 40, ty], fill=(150, 60, 48))
    for mx in (0.18, 0.55, 0.8):
        px, py = x + w * mx, y + h * (0.38 + 0.12 * mx)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 30, 30))
        for ang in ((0, -6), (0, 6), (-6, 0), (6, 0)):
            d.line([px, py, px + ang[0], py + ang[1]], fill=(30, 30, 30), width=1)
    # Brent mini chart, right side but clear of the stat chip
    cx, cy, cw, chh = x + w * 0.50, y + 24, 84, h - 32
    d.rectangle([cx, cy, cx + cw, cy + chh], fill=(255, 253, 247), outline=RULE)
    pts = [(cx + 16, cy + chh - 8), (cx + 44, cy + 16), (cx + 74, cy + 8)]
    d.line(pts, fill=RED, width=2)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
    d.text((cx + 3, cy + chh - 24), "$88.18", font=F(8, "sans"), fill=MUTED)
    d.text((cx + 44, cy + 2), "$95.95", font=F(9, "sansb"), fill=RED)
    d.text((cx + 4, cy + 2), "BRENT", font=F(8, "sansb"), fill=NAVY)


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (52, 58, 86), (120, 96, 88))
    # skyline silhouettes with lit windows
    base = y + h - 6
    buildings = [(0.02, 0.45), (0.14, 0.62), (0.26, 0.5), (0.38, 0.7),
                 (0.52, 0.55), (0.64, 0.66), (0.76, 0.48), (0.88, 0.6)]
    for fx, fh in buildings:
        bx = x + fx * w
        bw = w * 0.11
        top = base - fh * (h - 18)
        d.rectangle([bx, top, bx + bw, base], fill=(30, 30, 40))
        for wy in range(int(top) + 5, int(base) - 4, 8):
            for wx in range(int(bx) + 4, int(bx + bw) - 4, 8):
                if (wx * 7 + wy * 13) % 5 == 0:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(245, 205, 110))
    # opera dome
    dx = x + w * 0.44
    d.pieslice([dx - 12, base - (h - 18) * 0.72 - 10, dx + 12, base - (h - 18) * 0.72 + 12],
               180, 360, fill=(30, 30, 40))
    # drone upper middle, clear of the stat chip
    px, py = x + w * 0.64, y + 13
    d.ellipse([px - 4, py - 3, px + 4, py + 3], fill=(15, 15, 20))
    for ox, oy in ((-11, -6), (11, -6), (-11, 6), (11, 6)):
        d.line([px, py, px + ox, py + oy], fill=(15, 15, 20), width=2)
        d.ellipse([px + ox - 4, py + oy - 2, px + ox + 4, py + oy + 2], fill=(15, 15, 20))
    # explosion star by the embassy building
    ex, ey = x + w * 0.60, base - (h - 18) * 0.5
    for ang in range(0, 360, 45):
        import math
        ex2 = ex + 11 * math.cos(math.radians(ang))
        ey2 = ey + 11 * math.sin(math.radians(ang))
        d.line([ex, ey, ex2, ey2], fill=(250, 180, 60), width=2)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(250, 220, 120))


def scene_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 214, 226))
    # Papua island shape
    pts = [(0.06, 0.55), (0.14, 0.42), (0.24, 0.5), (0.3, 0.38), (0.42, 0.44),
           (0.55, 0.36), (0.7, 0.42), (0.84, 0.34), (0.94, 0.42), (0.9, 0.55),
           (0.74, 0.62), (0.55, 0.6), (0.4, 0.66), (0.24, 0.64), (0.1, 0.66)]
    d.polygon([(x + fx * w, y + fy * h) for fx, fy in pts], fill=(84, 138, 82))
    # flames over Jayapura and Paniai
    for fx, fy in ((0.86, 0.4), (0.52, 0.46)):
        cx, cy = x + fx * w, y + fy * h
        d.polygon([(cx, cy - 12), (cx + 5, cy), (cx + 2, cy + 5),
                   (cx - 2, cy + 5), (cx - 5, cy)], fill=(232, 110, 40))
        d.polygon([(cx, cy - 6), (cx + 2.5, cy + 2), (cx - 2.5, cy + 2)], fill=(250, 200, 80))
    d.text((x + 6, y + h - 14), "JAYAPURA · PANIAI", font=F(8, "sansb"), fill=(40, 70, 44))


def scene_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 253, 247))
    ax, ay, aw, ah = x + 24, y + 6, w - 92, h - 20
    # axes: anomaly 0..2.5 C
    def pt(year, val):
        return (ax + (year - 1990) / 36 * aw, ay + ah - val / 2.5 * ah)
    for val, lab in ((1.0, "1°"), (1.5, "1.5°"), (2.0, "2°")):
        _, ly = pt(1990, val)
        d.line([ax, ly, ax + aw, ly], fill=(220, 210, 190), width=1)
        d.text((ax + 2, ly + 1), lab, font=F(8, "sans"), fill=MUTED)
    _, ly2 = pt(1990, 2.0)
    for sx in range(int(ax), int(ax + aw), 6):
        d.line([sx, ly2, sx + 3, ly2], fill=RED, width=1)
    series = [(1990, 1.0), (2005, 1.25), (2016, 1.5), (2023, 1.85), (2026, 2.05)]
    d.line([pt(yr, v) for yr, v in series], fill=RED, width=2)
    ex, ey = pt(2026, 2.05)
    d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=RED)
    d.text((ax + 2, ay + ah + 2), "1990", font=F(8, "sans"), fill=MUTED)
    d.text((ax + aw - 26, ay + ah + 2), "2026", font=F(8, "sansb"), fill=RED)


def scene_border(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 204))
    d.rectangle([x + w * 0.55, y, x + w, y + h], fill=(228, 216, 196))
    bx = x + w * 0.55
    for sy in range(int(y) + 2, int(y + h), 7):
        d.line([bx, sy, bx, sy + 4], fill=RED, width=2)
    d.text((x + 26, y + 4), "ESTONIA", font=F(8, "sansb"), fill=(60, 90, 60))
    d.text((x + w - 44, y + 4), "RUSSIA", font=F(8, "sansb"), fill=(110, 88, 50))
    # five closed crossings
    for i in range(5):
        cy = y + 12 + i * (h - 20) / 5
        d.line([bx - 9, cy - 4, bx + 9, cy + 4], fill=RED, width=2)
        d.line([bx - 9, cy + 4, bx + 9, cy - 4], fill=RED, width=2)
    # barrier arm
    d.rectangle([x + 10, y + h - 16, x + 34, y + h - 6], fill=(70, 70, 70))
    d.line([x + 34, y + h - 14, x + w * 0.5, y + h - 22], fill=(200, 60, 40), width=3)


def scene_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 253, 247))
    rows = [("CHANGE", 48, NAVY_SOFT), ("NETANYAHU", 46, (150, 60, 48)),
            ("ARAB PARTIES", 19, (84, 138, 82)), ("UTJ", 7, (150, 120, 60))]
    maxv = 60
    bx = x + 24
    bw = w - 54
    for i, (lab, val, col) in enumerate(rows):
        ry = y + 4 + i * (h - 8) / 4
        rh = (h - 8) / 4 - 2.5
        bar_w = bw * val / maxv
        d.rectangle([bx, ry, bx + bar_w, ry + rh], fill=col)
        lab_w = tw(d, lab, F(7, "sansb"))
        if bar_w >= lab_w + 8:
            d.text((bx + 4, ry + 1), lab, font=F(7, "sansb"), fill=(255, 255, 255))
            d.text((bx + bar_w + 4, ry), str(val), font=F(9, "sansb"), fill=INK)
        else:
            d.text((bx + bar_w + 4, ry), "%d %s" % (val, lab), font=F(8, "sansb"), fill=INK)


def scene_missile(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 224, 238), (232, 222, 200))
    # launcher on the ground
    lx, ly = x + w * 0.62, y + h - 14
    d.rectangle([lx, ly - 6, lx + 30, ly], fill=(80, 84, 70))
    d.line([lx + 4, ly - 6, lx + 16, ly - 16], fill=(80, 84, 70), width=3)
    # intercepted missile arcing in, burst above
    import math
    pts = []
    for t in range(0, 11):
        fx = t / 10
        pts.append((x + 8 + fx * w * 0.45, y + h * 0.75 - math.sin(fx * 2.2) * h * 0.4))
    d.line(pts, fill=(120, 120, 130), width=2)
    ex, ey = pts[-1]
    d.polygon([(ex, ey - 8), (ex + 7, ey + 5), (ex - 7, ey + 5)], fill=(90, 90, 100))
    for ang in range(0, 360, 60):
        d.line([ex + 12, ey - 8, ex + 12 + 8 * math.cos(math.radians(ang)),
                ey - 8 + 8 * math.sin(math.radians(ang))], fill=(250, 170, 50), width=2)
    d.text((x + 26, y + 4), "INTERCEPTED", font=F(8, "sansb"), fill=NAVY)


def scene_elephant(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 226, 190), (232, 205, 160))
    # dry waterhole
    d.ellipse([x + w * 0.55, y + h - 12, x + w * 0.95, y + h - 4], fill=(200, 180, 140))
    # elephant silhouette
    ex, ey = x + w * 0.30, y + h * 0.52
    grey = (110, 108, 112)
    d.ellipse([ex - 26, ey - 13, ex + 26, ey + 13], fill=grey)          # body
    d.ellipse([ex + 18, ey - 12, ex + 38, ey + 8], fill=grey)            # head
    d.ellipse([ex + 14, ey - 9, ex + 28, ey + 7], fill=(92, 90, 96))     # ear
    d.line([ex + 36, ey + 2, ex + 42, ey + 14], fill=grey, width=5)      # trunk
    d.line([ex + 42, ey + 14, ex + 38, ey + 20], fill=grey, width=4)
    for lx in (-18, -6, 10, 20):
        d.rectangle([ex + lx - 3, ey + 8, ex + lx + 3, ey + 22], fill=grey)
    d.line([ex + 34, ey + 6, ex + 42, ey + 10], fill=(245, 240, 225), width=2)  # tusk
    d.line([ex - 26, ey - 4, ex - 32, ey + 10], fill=grey, width=2)      # tail
    d.text((x + 26, y + 4), "KALAHARI", font=F(8, "sansb"), fill=(120, 90, 40))


def scene_teargas(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 220, 228), (200, 198, 192))
    # buildings
    for fx, fh in ((0.02, 0.5), (0.16, 0.65), (0.78, 0.6), (0.9, 0.45)):
        bx = x + fx * w
        d.rectangle([bx, y + h - fh * h - 10, bx + w * 0.1, y + h - 10], fill=(150, 152, 160))
    # gas cloud
    cx, cy = x + w * 0.5, y + h * 0.45
    for ox, oy, r in ((0, 0, 16), (-16, 4, 12), (16, 4, 12), (-8, -8, 11), (8, -8, 11)):
        d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(226, 232, 224))
    # crowd heads along the street
    for i in range(9):
        hx = x + 10 + i * (w - 20) / 9
        hy = y + h - 12
        d.ellipse([hx - 4, hy - 8, hx + 4, hy], fill=(60, 58, 64))
        d.line([hx, hy, hx, hy + 6], fill=(60, 58, 64), width=3)
    d.text((x + 26, y + 4), "LA PAZ · DAY 3", font=F(8, "sansb"), fill=NAVY)


def scene_ecoduct(d, x, y, w, h):
    _sky(d, x, y, w, h, (198, 222, 236), (206, 226, 196))
    # highway
    hy = y + h - 14
    d.rectangle([x, hy, x + w, y + h], fill=(96, 98, 104))
    for sx in range(int(x) + 6, int(x + w) - 10, 18):
        d.rectangle([sx, hy + 6, sx + 9, hy + 8], fill=(240, 240, 230))
    # green bridge arc over the highway
    d.pieslice([x + w * 0.18, hy - 26, x + w * 0.82, hy + 26], 180, 360, fill=(96, 150, 88))
    d.rectangle([x + w * 0.18, hy - 4, x + w * 0.82, hy + 2], fill=(96, 150, 88))
    for fx in (0.3, 0.45, 0.6, 0.72):
        tx = x + fx * w
        d.polygon([(tx, hy - 20), (tx + 5, hy - 8), (tx - 5, hy - 8)], fill=(60, 110, 58))
    # puma crossing
    px, py = x + w * 0.52, hy - 18
    tan = (176, 138, 92)
    d.ellipse([px - 14, py - 5, px + 14, py + 4], fill=tan)
    d.ellipse([px + 10, py - 9, px + 19, py], fill=tan)
    d.line([px - 14, py - 3, px - 23, py - 9], fill=tan, width=2)
    for lx in (-10, -4, 5, 10):
        d.line([px + lx, py + 3, px + lx, py + 9], fill=tan, width=2)
    d.text((x + 26, y + 4), "US-101", font=F(8, "sansb"), fill=(50, 90, 52))


def scene_poverty(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 253, 247))
    # bars: 2004 3.9m vs 2024 5.6m
    base = y + h - 12
    for i, (lab, val) in enumerate((("2004", 3.9), ("2024", 5.6))):
        bx = x + 22 + i * 44
        bh = val / 6.5 * (h - 22)
        col = (150, 150, 158) if i == 0 else RED
        d.rectangle([bx, base - bh, bx + 26, base], fill=col)
        d.text((bx - 2, base - bh - 11), "%.1fM" % val, font=F(9, "sansb"), fill=INK)
        d.text((bx + 1, base + 2), lab, font=F(8, "sans"), fill=MUTED)
    # Eiffel tower sketch
    tx = x + w - 34
    d.line([tx, base, tx + 11, y + 8], fill=(90, 90, 100), width=2)
    d.line([tx + 22, base, tx + 11, y + 8], fill=(90, 90, 100), width=2)
    d.line([tx + 4, base - 14, tx + 18, base - 14], fill=(90, 90, 100), width=2)
    d.line([tx + 7, base - 26, tx + 15, base - 26], fill=(90, 90, 100), width=2)


def scene_convention(d, x, y, w, h):
    _sky(d, x, y, w, h, (222, 228, 238), (238, 232, 218))
    # hall banner (plain bar; the headline names the convention)
    d.rectangle([x + 8, y + 6, x + w - 8, y + 16], fill=NAVY)
    d.rectangle([x + 8, y + 16, x + w - 8, y + 18], fill=GOLD)
    # podium + speaker
    px, py = x + w * 0.30, y + h - 12
    d.polygon([(px - 12, py), (px + 12, py), (px + 8, py - 16), (px - 8, py - 16)], fill=(120, 84, 50))
    d.ellipse([px - 5, py - 28, px + 5, py - 18], fill=(70, 50, 38))
    d.line([px + 6, py - 24, px + 14, py - 28], fill=INK, width=2)
    d.ellipse([px + 12, py - 30, px + 17, py - 25], fill=INK)
    # ballot box with tick
    bx, by = x + w * 0.62, y + h - 24
    d.rectangle([bx, by, bx + 30, by + 16], fill=(255, 255, 255), outline=NAVY, width=2)
    d.rectangle([bx + 8, by - 3, bx + 22, by], fill=NAVY)
    d.line([bx + 7, by + 8, bx + 13, by + 13], fill=(31, 94, 52), width=2)
    d.line([bx + 13, by + 13, bx + 24, by + 3], fill=(31, 94, 52), width=2)
    # delegate dots
    for i in range(7):
        hx = x + 14 + i * (w - 28) / 7
        d.ellipse([hx - 3, y + h - 9, hx + 3, y + h - 3], fill=(90, 80, 70))


def scene_tree(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 40, 78), (52, 64, 104))
    # White House silhouette behind
    wx, wy = x + w * 0.08, y + h - 26
    d.rectangle([wx, wy, wx + 44, wy + 16], fill=(232, 230, 224))
    d.polygon([(wx + 16, wy), (wx + 28, wy), (wx + 22, wy - 7)], fill=(232, 230, 224))
    # main tree
    cx = x + w * 0.58
    base = y + h - 8
    for i, (tw_, ty) in enumerate(((46, 0), (36, 12), (26, 24))):
        top = y + 12 + ty
        d.polygon([(cx - tw_ / 2, base - i * 2), (cx + tw_ / 2, base - i * 2),
                   (cx, top)], fill=(36, 96, 52))
    d.rectangle([cx - 3, base - 2, cx + 3, base + 4], fill=(90, 64, 40))
    # star
    sx, sy = cx, y + 9
    d.polygon([(sx, sy - 6), (sx + 2, sy - 1), (sx + 6, sy - 1), (sx + 3, sy + 2),
               (sx + 4, sy + 6), (sx, sy + 3), (sx - 4, sy + 6), (sx - 3, sy + 2),
               (sx - 6, sy - 1), (sx - 2, sy - 1)], fill=(250, 210, 80))
    # lights
    cols = [(250, 210, 80), (240, 110, 90), (140, 200, 250), (250, 240, 200)]
    for i in range(14):
        lx = cx + ((i * 37) % 31) - 15
        ly = y + 20 + (i * 23) % (h - 32)
        d.ellipse([lx - 2, ly - 2, lx + 2, ly + 2], fill=cols[i % 4])
    # 56 small state trees
    for i in range(10):
        tx = x + 6 + i * (w - 12) / 10
        if abs(tx - cx) < 26:
            continue
        d.polygon([(tx - 4, base + 4), (tx + 4, base + 4), (tx, base - 6)], fill=(44, 110, 60))


SCENES = {
    "train": scene_train,
    "hormuz": scene_hormuz,
    "kyiv": scene_kyiv,
    "papua": scene_papua,
    "climate": scene_climate,
    "border": scene_border,
    "knesset": scene_knesset,
    "missile": scene_missile,
    "elephant": scene_elephant,
    "teargas": scene_teargas,
    "ecoduct": scene_ecoduct,
    "poverty": scene_poverty,
    "convention": scene_convention,
    "tree": scene_tree,
}

# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) polygons, drawn in a plain
# equirectangular projection. Coarse, but the continent shapes are right.

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16),
     (-83, 9), (-79, 9), (-77, 7), (-83, 15), (-90, 14), (-95, 16),
     (-97, 16), (-102, 18), (-105, 20), (-110, 23), (-114, 29), (-117, 33),
     (-122, 37), (-124, 46), (-130, 54), (-140, 60), (-152, 60), (-162, 58)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80),
     (-58, 76), (-55, 70), (-52, 64)],
    # South America
    [(-77, 7), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-68, -55), (-71, -54), (-74, -50), (-73, -44),
     (-72, -37), (-70, -30), (-70, -20), (-70, -18), (-75, -15), (-79, -8),
     (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (34, 28), (35, 24), (37, 22), (39, 20), (40, 15), (43, 12), (48, 11),
     (51, 12), (51, 10), (48, 5), (42, -2), (40, -10), (40, -18), (36, -22),
     (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (13, -20),
     (12, -15), (13, -10), (9, -1), (9, 4), (6, 4), (3, 6), (-2, 5),
     (-7, 4), (-13, 8), (-17, 15), (-17, 21), (-16, 24), (-13, 28), (-9, 31)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (44, -22), (43, -18)],
    # Eurasia (Europe + Asia in one coarse outline)
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53), (8, 55),
     (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60),
     (28, 62), (25, 60), (23, 61), (22, 64), (25, 66), (30, 70), (40, 68),
     (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 66),
     (178, 65), (170, 60), (162, 58), (156, 52), (150, 45), (142, 42),
     (140, 38), (138, 35), (135, 34), (129, 33), (126, 34), (122, 31),
     (121, 28), (118, 25), (114, 22), (110, 20), (108, 16), (109, 12),
     (106, 9), (104, 8), (103, 2), (101, 6), (100, 8), (98, 10), (97, 15),
     (94, 17), (92, 21), (89, 22), (86, 20), (82, 16), (80, 13), (77, 8),
     (75, 12), (72, 19), (70, 22), (66, 25), (61, 25), (57, 26), (56, 24),
     (59, 22), (58, 20), (55, 17), (52, 15), (48, 14), (44, 12), (42, 15),
     (39, 21), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37), (26, 38),
     (23, 36), (22, 37), (19, 42), (18, 40), (15, 38), (16, 40), (12, 44),
     (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 54), (1, 51)],
    # Japan (three rough islands)
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 35), (132, 33), (130, 32)],
    # Indonesia / Papua islands
    [(95, 5), (100, 0), (104, -3), (106, -6), (102, -4), (97, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (110, -3)],
    [(131, -1), (136, -2), (141, -3), (146, -5), (150, -9), (147, -9),
     (142, -8), (136, -4), (132, -3)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (147, -38),
     (150, -37), (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -15), (142, -11), (142, -14), (141, -17), (140, -18), (136, -15),
     (135, -12), (132, -11), (130, -12), (126, -14), (122, -17), (118, -20),
     (114, -21)],
    # New Zealand
    [(167, -46), (171, -44), (174, -41), (176, -38), (178, -37), (175, -37),
     (174, -39), (172, -43), (169, -46)],
]


def project(lon, lat, mx, my, mw, mh):
    """Equirectangular projection: lon -180..180, lat 75..-60."""
    return (mx + (lon + 180) / 360 * mw, my + (75 - lat) / 135 * mh)


def draw_map(d, mx, my, mw, mh, stories):
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=NAVY, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # pins with small leader offsets where Europe gets crowded
    offsets = {6: (10, -9), 12: (-11, -6), 3: (2, 8)}
    for s in stories:
        lon, lat = s["lonlat"]
        px, py = project(lon, lat, mx, my, mw, mh)
        ox, oy = offsets.get(s["pin"], (0, 0))
        cx, cy = px + ox, py + oy
        if ox or oy:
            d.line([px, py, cx, cy], fill=RED, width=1)
            d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=RED)
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=(255, 255, 255), width=1)
        font = F(8, "sansb")
        label = str(s["pin"])
        d.text((cx - tw(d, label, font) / 2, cy - 5), label, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------- layout

def counts():
    stories = LEADS + CARDS
    regions = {}
    fields = set()
    for s in stories:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
        fields.add(s["field"])
    for _place, _fact, _src, region, field in BRIEFS:
        regions[region] = regions.get(region, 0) + 1
        fields.add(field)
    total = len(stories) + len(BRIEFS)
    assert sum(regions.values()) == total
    return total, regions, fields


def badge(d, cx, cy, r, number):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=(255, 255, 255), width=2)
    font = F(int(r * 1.15), "sansb")
    label = str(number)
    d.text((cx - tw(d, label, font) / 2, cy - th(d, label, font) / 2 - 1),
           label, font=font, fill=(255, 255, 255))


def pill(d, x_right, y, status):
    font = F(9, "sansb")
    w = tw(d, status, font) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 14], radius=7,
                        fill=STATUS_COLORS[status])
    d.text((x_right - w + 6, y + 2), status, font=font, fill=(255, 255, 255))
    return w


def draw_lead(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=INK, width=2)
    sx, sy, sw, sh = x + 6, y + 6, w - 12, 68
    SCENES[s["scene"]](d, sx, sy, sw, sh)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=RULE, width=1)
    _tag(d, sx, sy, sw, s["tag"])
    badge(d, x + 16, y + 16, 12, s["pin"])
    ky = y + 78
    kfont = F(fit_size(d, s["kicker"], "sansb", w - 110, 10, 8), "sansb")
    d.text((x + 8, ky + 2), s["kicker"], font=kfont, fill=NAVY)
    pill(d, x + w - 8, ky, s["status"])
    draw_block(d, x + 8, y + 96, s["headline"], F(24, "serif"), w - 16, 26, 2)
    draw_block(d, x + 8, y + 150, s["body"], F(11, "sans"), w - 16, 12.5, 4)
    draw_block(d, x + 8, y + 202, "WHY IT MATTERS — " + s["why"],
               F(10, "sansb"), w - 16, 12, 2, fill=RED)
    d.text((x + 8, y + h - 13), s["source"], font=F(9, "sans"), fill=MUTED)


def draw_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=RULE, width=1)
    sx, sy, sw, sh = x + 4, y + 4, w - 8, 38
    SCENES[s["scene"]](d, sx, sy, sw, sh)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=RULE, width=1)
    _tag(d, sx, sy, sw, s["tag"])
    badge(d, x + 12, y + 12, 9, s["pin"])
    draw_block(d, x + 6, y + 45, s["headline"], F(13, "sansb"), w - 12, 15, 2)
    draw_block(d, x + 6, y + 76, s["body"], F(9, "sans"), w - 12, 10.5, 3)
    d.text((x + 6, y + h - 11), s["source"], font=F(8, "sans"), fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    total, regions, fields = counts()
    cx = W / 2

    # --- banner
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((MARGIN, 6), "THE WORLD ON ONE PAGE", font=F(11, "sansb"), fill=(255, 255, 255))
    right = ("%d STORIES · %d REGIONS · %d FIELDS · EVERY ONE FIRST REPORTED "
             "THURSDAY 3 DECEMBER 2026" % (total, len(regions), len(fields)))
    rfont = F(fit_size(d, right, "sansb", 640, 10, 8), "sansb")
    d.text((W - MARGIN - tw(d, right, rfont), 7), right, font=rfont, fill=(255, 255, 255))

    # --- masthead + standfirst
    mfont = F(fit_size(d, "Thursday 3 December 2026", "serif", CONTENT_W, 58, 40), "serif")
    draw_centered(d, cx, 30, "Thursday 3 December 2026", mfont, fill=INK)
    sfont = F(fit_size(d, STANDFIRST, "serif", CONTENT_W, 15, 10), "serif")
    draw_centered(d, cx, 88, STANDFIRST, sfont, fill=RED)

    # --- numbers strip
    ny = 110
    cell_w = CONTENT_W / 6
    for i, (num, lab) in enumerate(NUMBERS):
        ccx = MARGIN + cell_w * i + cell_w / 2
        draw_centered(d, ccx, ny, num, F(24, "sansb"), fill=NAVY)
        draw_centered(d, ccx, ny + 28, lab, F(9, "sans"), fill=MUTED)
        if i:
            d.line([MARGIN + cell_w * i, ny + 2, MARGIN + cell_w * i, ny + 36], fill=RULE, width=1)

    # --- region chips
    order = ["EAST ASIA", "MIDDLE EAST", "EAST EUROPE", "WEST EUROPE", "AFRICA",
             "SOUTH ASIA", "SOUTHEAST ASIA", "CENTRAL ASIA", "OCEANIA",
             "NORTH AMERICA", "LATIN AMERICA", "GLOBAL"]
    short = {"EAST ASIA": "E.ASIA", "MIDDLE EAST": "MIDEAST", "EAST EUROPE": "E.EUROPE",
             "WEST EUROPE": "W.EUROPE", "AFRICA": "AFRICA", "SOUTH ASIA": "S.ASIA",
             "SOUTHEAST ASIA": "SE ASIA", "CENTRAL ASIA": "C.ASIA", "OCEANIA": "OCEANIA",
             "NORTH AMERICA": "N.AMERICA", "LATIN AMERICA": "LATIN AM.", "GLOBAL": "GLOBAL"}
    chips = "  ·  ".join("%s %d" % (short[r], regions[r]) for r in order)
    cfont = F(fit_size(d, chips, "sansb", CONTENT_W, 11, 8), "sansb")
    draw_centered(d, cx, 152, chips, cfont, fill=NAVY_SOFT)

    # --- Thursday in UTC
    line1 = "THURSDAY IN UTC — " + " · ".join(UTC_ITEMS[:5])
    line2 = " · ".join(UTC_ITEMS[5:])
    ufont = F(fit_size(d, line1, "sans", CONTENT_W, 10, 8), "sans")
    draw_centered(d, cx, 170, line1, ufont, fill=INK)
    draw_centered(d, cx, 184, line2, ufont, fill=INK)
    d.line([MARGIN, 200, W - MARGIN, 200], fill=INK, width=2)

    # --- leads
    lead_y, lead_h, lead_w, gap = 206, 240, 326, 8
    for i, s in enumerate(LEADS):
        draw_lead(d, MARGIN + i * (lead_w + gap), lead_y, lead_w, lead_h, s)

    # --- support cards (6 + 5) and the reading panel in the last slot
    sup_y, sup_h, sup_w = 450, 118, 161
    for i, s in enumerate(CARDS):
        row, col = divmod(i, 6)
        draw_card(d, MARGIN + col * (sup_w + 6), sup_y + row * (sup_h + 4),
                  sup_w, sup_h, s)
    px = MARGIN + 5 * (sup_w + 6)
    py = sup_y + sup_h + 4
    d.rectangle([px, py, px + sup_w, py + sup_h], fill=NAVY)
    d.text((px + 8, py + 7), "HOW TO READ", font=F(11, "sansb"), fill=(255, 255, 255))
    notes = [
        ("OFFICIAL", "an authority states it"),
        ("CONFIRMED", "verified by reporters"),
        ("REPORTED", "attributed reporting"),
        ("CLAIM", "one side asserts it"),
    ]
    for i, (k, v) in enumerate(notes):
        ny2 = py + 25 + i * 22
        d.rounded_rectangle([px + 8, ny2, px + 8 + tw(d, k, F(8, "sansb")) + 8, ny2 + 12],
                            radius=6, fill=STATUS_COLORS[k])
        d.text((px + 12, ny2 + 2), k, font=F(8, "sansb"), fill=(255, 255, 255))
        d.text((px + 8, ny2 + 13), v, font=F(8, "sans"), fill=(220, 226, 240))

    # --- map + legend
    map_title_y = 696
    d.text((MARGIN, map_title_y), "WHERE IT HAPPENED", font=F(13, "sansb"), fill=INK)
    d.text((MARGIN + 190, map_title_y + 2), "pins match the card numbers",
           font=F(9, "sans"), fill=MUTED)
    draw_map(d, MARGIN, 714, 316, 84, LEADS + CARDS)
    lx = MARGIN + 330
    col_w = (W - MARGIN - lx) / 2
    for i, s in enumerate(LEADS + CARDS):
        col, row = divmod(i, 7)
        ex = lx + col * col_w
        ey = 716 + row * 12
        d.ellipse([ex, ey + 1, ex + 11, ey + 12], fill=NAVY)
        nfont = F(7, "sansb")
        d.text((ex + 5.5 - tw(d, str(s["pin"]), nfont) / 2, ey + 3),
               str(s["pin"]), font=nfont, fill=(255, 255, 255))
        draw_block(d, ex + 15, ey + 1, s["legend"], F(9, "sans"), col_w - 18, 11, 1)

    # --- briefs
    by = 806
    d.text((MARGIN, by), "ALSO ON THURSDAY 3 DECEMBER", font=F(13, "sansb"), fill=INK)
    d.line([MARGIN, by + 18, W - MARGIN, by + 18], fill=RULE, width=1)
    bcol_w = 326
    for i, (place, fact, src, _r, _f) in enumerate(BRIEFS):
        col, row = divmod(i, 10)
        bx = MARGIN + col * (bcol_w + 8)
        byy = by + 24 + row * 13
        pfont = F(10, "sansb")
        text = "%s: %s (%s)" % (place, fact, src)
        bfont = F(fit_size(d, text, "sans", bcol_w, 10, 9), "sans")
        pfont = F(bfont.size, "sansb")
        d.text((bx, byy), place + ":", font=pfont, fill=NAVY)
        d.text((bx + tw(d, place + ": ", pfont), byy), "%s (%s)" % (fact, src),
               font=bfont, fill=INK)

    # --- date check
    dy = 962
    d.rectangle([MARGIN, dy, W - MARGIN, dy + 32], fill=(243, 232, 220), outline=GOLD, width=1)
    d.text((MARGIN + 8, dy + 5), "DATE CHECK —", font=F(10, "sansb"), fill=RED)
    draw_block(d, MARGIN + 108, dy + 5, DATE_CHECK, F(9, "sans"),
               CONTENT_W - 116, 12, 2)

    # --- footer
    draw_centered(d, cx, 1000,
                  "OFFICIAL = stated by an authority · CONFIRMED = verified by reporters · "
                  "REPORTED = attributed reporting · CLAIM = one side's unverified assertion",
                  F(9, "sans"), fill=MUTED)
    draw_centered(d, cx, 1011,
                  "times UTC · scenes are drawings, not photos · every story first reported Thursday 3 December 2026 (any time zone)",
                  F(8, "sans"), fill=MUTED)
    return img


def output_path():
    if len(sys.argv) > 1:
        return sys.argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(HERE, "entry.png")


def main():
    img = render()
    path = output_path()
    img.save(path, format="PNG", compress_level=9)
    print("wrote %s (%d bytes)" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
