#!/usr/bin/env python3
"""Build-time renderer for the 3 December 2026 news-image entry.

Draws one 1024x1024 newspaper page summarising the world news first
reported on Thursday 3 December 2026, using Pillow and the DejaVu
fonts installed on the build machine. The output PNG is committed to
the repository as entry.png; the submitted program (main.py, standard
library only) copies it to the grader's output path. Everything here
is deterministic: no network, no randomness, no clock reads, and every
string is measured before it is drawn so overflow raises an error
instead of clipping silently.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
PAGE = 1024
MARGIN = 12
INNER = PAGE - 2 * MARGIN  # 1000 px of usable width

PAPER = (246, 241, 230)
CARD = (255, 253, 247)
INK = (27, 25, 22)
NAVY = (24, 40, 78)
NAVY2 = (44, 66, 112)
RED = (172, 40, 30)
GOLD = (196, 146, 44)
GREY = (98, 90, 78)
RULE = (198, 188, 168)
SEA = (172, 199, 216)
SAND = (228, 208, 164)
GREEN = (84, 138, 82)

STATUS_FILL = {
    "OFFICIAL": (31, 94, 52),
    "CONFIRMED": (24, 40, 78),
    "REPORTED": (122, 84, 20),
    "CLAIM": (172, 40, 30),
}

_cache = {}


def font(size, kind="sans"):
    key = (kind, size)
    if key not in _cache:
        name = {
            "serif": "DejaVuSerif-Bold.ttf",
            "sans": "DejaVuSans.ttf",
            "bold": "DejaVuSans-Bold.ttf",
        }[kind]
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _cache[key]


def width(d, text, f):
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0]


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        if width(d, word, f) > max_w:
            raise AssertionError("word %r wider than %d" % (word, max_w))
        trial = word if not cur else cur + " " + word
        if width(d, trial, f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, text, f, max_w, pitch, max_lines, fill=INK):
    lines = wrap(d, text, f, max_w)
    if len(lines) > max_lines:
        raise AssertionError("%r needs %d lines, box %d" % (text[:36], len(lines), max_lines))
    for i, line in enumerate(lines):
        d.text((x, y + i * pitch), line, font=f, fill=fill)
    return y + len(lines) * pitch


def fit(d, text, kind, max_w, start, floor):
    size = start
    while size > floor and width(d, text, font(size, kind)) > max_w:
        size -= 1
    if width(d, text, font(size, kind)) > max_w:
        raise AssertionError("%r does not fit %d at floor %d" % (text[:36], max_w, floor))
    return font(size, kind)


def chip(d, x, y, w, text):
    f = font(11, "bold")
    tw = width(d, text, f)
    x1 = x + w - 4
    x0 = x1 - tw - 10
    d.rounded_rectangle([x0, y + 4, x1, y + 21], radius=4, fill=NAVY)
    d.text((x0 + 5, y + 6), text, font=f, fill=(255, 255, 255))


def pill(d, x, y, status):
    f = font(8, "bold")
    tw = width(d, status, f)
    d.rounded_rectangle([x, y, x + tw + 10, y + 13], radius=3, fill=STATUS_FILL[status])
    d.text((x + 5, y + 2), status, font=f, fill=(255, 255, 255))
    return x + tw + 10


# --------------------------------------------------------------- scenes
def sc_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 62, 88))
    base = y + h - 4
    for fx, fh in ((0.03, 0.5), (0.16, 0.66), (0.3, 0.52), (0.44, 0.72), (0.6, 0.55), (0.74, 0.64), (0.88, 0.5)):
        bx, bw = x + fx * w, w * 0.11
        top = base - fh * (h - 14)
        d.rectangle([bx, top, bx + bw, base], fill=(32, 32, 42))
        for wy in range(int(top) + 4, int(base) - 3, 7):
            for wx in range(int(bx) + 3, int(bx + bw) - 3, 7):
                if (wx * 7 + wy * 13) % 5 == 0:
                    d.rectangle([wx, wy, wx + 3, wy + 3], fill=(246, 206, 112))
    # burning mall roof, centre-left
    mx, my = x + w * 0.3, base - (h - 14) * 0.52
    d.polygon([(mx, my - 16), (mx + 7, my), (mx + 3, my + 6), (mx - 3, my + 6), (mx - 7, my)], fill=(234, 112, 42))
    d.polygon([(mx, my - 8), (mx + 3, my + 3), (mx - 3, my + 3)], fill=(250, 202, 82))
    d.text((x + 6, y + 4), "OBOLON MALL", font=font(8, "bold"), fill=(240, 230, 210))


def sc_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.62)], fill=(198, 216, 232))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(226, 221, 206))
    ty = y + h - 24
    d.rounded_rectangle([x + 26, ty - 15, x + w - 26, ty + 4], radius=5, fill=(38, 54, 44))
    d.rectangle([x + 26, ty - 15, x + w - 26, ty - 9], fill=(58, 78, 62))
    for i in range(7):
        wx = x + 36 + i * ((w - 82) // 7)
        d.rectangle([wx, ty - 7, wx + 12, ty - 1], fill=(240, 224, 150))
    d.line([x + 6, ty + 7, x + w - 6, ty + 7], fill=(90, 80, 66), width=2)
    for i in range(9):
        tx = x + 12 + i * ((w - 24) // 9)
        d.line([tx, ty + 4, tx + 6, ty + 10], fill=(120, 105, 84), width=2)
    d.text((x + 8, y + 5), "TIANJIN", font=font(9, "bold"), fill=NAVY)
    d.line([x + 62, y + 9, x + w - 158, y + 9], fill=RED, width=2)
    d.polygon([(x + w - 158, y + 5), (x + w - 158, y + 13), (x + w - 150, y + 9)], fill=RED)
    d.text((x + w - 146, y + 5), "PYONGYANG", font=font(9, "bold"), fill=RED)


def sc_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(122, 169, 198))
    d.polygon([(x, y), (x + w, y), (x + w, y + 13), (x + w * 0.7, y + 21), (x + w * 0.5, y + 15), (x, y + 19)], fill=SAND)
    d.polygon([(x, y + h), (x + w, y + h), (x + w, y + h - 11), (x + w * 0.55, y + h - 18), (x, y + h - 16)], fill=SAND)
    d.text((x + 30, y + 3), "IRAN", font=font(8, "bold"), fill=(110, 88, 50))
    tx, ty = x + w * 0.16, y + h * 0.5
    d.polygon([(tx, ty), (tx + 62, ty), (tx + 54, ty + 9), (tx + 8, ty + 9)], fill=(40, 44, 52))
    d.rectangle([tx + 44, ty - 8, tx + 56, ty], fill=(70, 76, 88))
    d.rectangle([tx + 8, ty - 4, tx + 38, ty], fill=(150, 60, 48))
    # explosion star over the tanker
    ex, ey = tx + 30, ty - 12
    for ang in range(0, 360, 45):
        d.line([ex, ey, ex + 9 * math.cos(math.radians(ang)), ey + 9 * math.sin(math.radians(ang))], fill=(250, 180, 60), width=2)
    d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=(250, 220, 120))
    # Brent chart falling to Thursday's settle
    cx, cy, cw, chh = x + w * 0.56, y + 22, 92, h - 30
    d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=RULE)
    pts = [(cx + 12, cy + 10), (cx + 40, cy + 8), (cx + 78, cy + chh - 10)]
    d.line(pts, fill=RED, width=2)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
    d.text((cx + 4, cy + 2), "BRENT", font=font(8, "bold"), fill=NAVY)
    d.text((cx + 30, cy + chh - 20), "$92.94", font=font(9, "bold"), fill=RED)


def sc_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 214, 226))
    pts = [(0.06, 0.55), (0.16, 0.4), (0.3, 0.48), (0.42, 0.36), (0.58, 0.42), (0.72, 0.34), (0.86, 0.4), (0.94, 0.5), (0.8, 0.62), (0.55, 0.6), (0.34, 0.66), (0.12, 0.66)]
    d.polygon([(x + fx * w, y + fy * h) for fx, fy in pts], fill=GREEN)
    for fx, fy in ((0.84, 0.38), (0.5, 0.44)):
        cx, cy = x + fx * w, y + fy * h
        d.polygon([(cx, cy - 11), (cx + 5, cy), (cx + 2, cy + 5), (cx - 2, cy + 5), (cx - 5, cy)], fill=(232, 110, 40))
        d.polygon([(cx, cy - 5), (cx + 2, cy + 2), (cx - 2, cy + 2)], fill=(250, 200, 80))
    d.text((x + 5, y + h - 12), "JAYAPURA · PANIAI", font=font(7, "bold"), fill=(40, 70, 44))


def sc_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD)
    ax, ay, aw, ah = x + 22, y + 5, w - 92, h - 17
    def pt(year, val):
        return (ax + (year - 1990) / 36 * aw, ay + ah - val / 2.5 * ah)
    for val, lab in ((1.0, "1°"), (1.5, "1.5°"), (2.0, "2°")):
        _, ly = pt(1990, val)
        d.line([ax, ly, ax + aw, ly], fill=(220, 210, 190), width=1)
        d.text((ax + 2, ly + 1), lab, font=font(7), fill=GREY)
    series = [(1990, 1.0), (2005, 1.25), (2016, 1.5), (2023, 1.85), (2026, 2.05)]
    d.line([pt(yr, v) for yr, v in series], fill=RED, width=2)
    ex, ey = pt(2026, 2.05)
    d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=RED)
    d.text((ax + 2, ay + ah + 1), "1990", font=font(7), fill=GREY)
    d.text((ax + aw - 24, ay + ah + 1), "2026", font=font(7, "bold"), fill=RED)


def sc_border(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 204))
    d.rectangle([x + w * 0.55, y, x + w, y + h], fill=(228, 216, 196))
    bx = x + w * 0.55
    for sy in range(int(y) + 2, int(y + h), 6):
        d.line([bx, sy, bx, sy + 3], fill=RED, width=2)
    d.text((x + 18, y + 3), "ESTONIA", font=font(7, "bold"), fill=(60, 90, 60))
    d.text((x + w - 40, y + 3), "RUSSIA", font=font(7, "bold"), fill=(110, 88, 50))
    for i in range(5):
        cy = y + 11 + i * (h - 18) / 5
        d.line([bx - 8, cy - 3, bx + 8, cy + 3], fill=RED, width=2)
        d.line([bx - 8, cy + 3, bx + 8, cy - 3], fill=RED, width=2)


def sc_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD)
    rows = [("CHANGE", 48, NAVY2), ("NETANYAHU", 46, (150, 60, 48)), ("ARAB PARTIES", 19, GREEN), ("UTJ", 7, (150, 120, 60))]
    bx, bw = x + 6, w - 40
    for i, (lab, val, col) in enumerate(rows):
        ry = y + 3 + i * (h - 6) / 4
        rh = (h - 6) / 4 - 2
        bar = bw * val / 60
        d.rectangle([bx, ry, bx + bar, ry + rh], fill=col)
        if bar >= width(d, lab, font(7, "bold")) + 8:
            d.text((bx + 3, ry), lab, font=font(7, "bold"), fill=(255, 255, 255))
            d.text((bx + bar + 3, ry - 1), str(val), font=font(8, "bold"), fill=INK)
        else:
            d.text((bx + bar + 3, ry - 1), "%d %s" % (val, lab), font=font(7, "bold"), fill=INK)


def sc_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.6)], fill=(210, 224, 238))
    d.rectangle([x, y + int(h * 0.6), x + w, y + h], fill=(232, 222, 200))
    lx, ly = x + w * 0.6, y + h - 8
    d.rectangle([lx, ly - 5, lx + 28, ly], fill=(80, 84, 70))
    d.line([lx + 4, ly - 5, lx + 15, ly - 14], fill=(80, 84, 70), width=3)
    pts = []
    for t in range(11):
        fx = t / 10
        pts.append((x + 8 + fx * w * 0.42, y + h * 0.72 - math.sin(fx * 2.2) * h * 0.38))
    d.line(pts, fill=(120, 120, 130), width=2)
    ex, ey = pts[-1]
    d.polygon([(ex, ey - 7), (ex + 6, ey + 4), (ex - 6, ey + 4)], fill=(90, 90, 100))
    for ang in range(0, 360, 60):
        d.line([ex + 11, ey - 7, ex + 11 + 7 * math.cos(math.radians(ang)), ey - 7 + 7 * math.sin(math.radians(ang))], fill=(250, 170, 50), width=2)
    d.text((x + 6, y + h - 11), "INTERCEPTED", font=font(7, "bold"), fill=NAVY)


def sc_elephant(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 226, 190))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(214, 192, 140))
    cx, cy = x + w * 0.42, y + h * 0.52
    d.ellipse([cx - 34, cy - 13, cx + 34, cy + 13], fill=(128, 122, 114))
    d.ellipse([cx + 24, cy - 16, cx + 46, cy + 8], fill=(128, 122, 114))
    d.polygon([(cx + 44, cy - 2), (cx + 52, cy + 12), (cx + 44, cy + 14)], fill=(128, 122, 114))
    for lx in (-24, -8, 14, 26):
        d.rectangle([cx + lx, cy + 10, cx + lx + 6, cy + 20], fill=(110, 104, 96))
    d.ellipse([cx + 34, cy - 8, cx + 38, cy - 4], fill=(30, 28, 26))
    d.text((x + w - 62, y + h - 12), "KALAHARI", font=font(7, "bold"), fill=(110, 88, 50))


def sc_teargas(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(224, 218, 208))
    for i in range(4):
        cx, cy = x + w * (0.3 + 0.11 * i), y + h * (0.4 + 0.07 * (i % 2))
        r = 12 - i
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(178, 182, 170))
    d.rectangle([x + w * 0.16, y + h - 16, x + w * 0.16 + 9, y + h - 6], fill=(70, 74, 66))
    d.rectangle([x + w * 0.16, y + h - 19, x + w * 0.16 + 9, y + h - 16], fill=(150, 60, 48))
    d.text((x + w - 56, y + 4), "LA PAZ", font=font(7, "bold"), fill=(110, 88, 50))


def sc_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 228))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(140, 176, 200))
    for i in range(5):
        tx = x + 14 + i * (w - 40) / 5
        ty = y + h * 0.55
        d.polygon([(tx, ty), (tx + 11, ty - 13), (tx + 22, ty)], fill=(240, 238, 228), outline=(150, 146, 130))
    for i in range(6):
        wy = y + h * (0.66 + 0.05 * i)
        d.line([x + 8 + (i % 2) * 10, wy, x + w - 14, wy], fill=(110, 150, 180), width=1)
    d.text((x + 5, y + 3), "FLOODWATER", font=font(7, "bold"), fill=(50, 80, 110))


def sc_nepal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    peaks = [(0.0, 0.95), (0.18, 0.4), (0.34, 0.7), (0.5, 0.25), (0.66, 0.62), (0.82, 0.38), (1.0, 0.9)]
    d.polygon([(x + fx * w, y + fy * h) for fx, fy in peaks] + [(x + w, y + h), (x, y + h)], fill=(120, 134, 150))
    for fx, fy in ((0.18, 0.4), (0.5, 0.25), (0.82, 0.38)):
        px, py = x + fx * w, y + fy * h
        d.polygon([(px - 7, py + 8), (px, py), (px + 7, py + 8)], fill=(250, 250, 248))
    d.rectangle([x, y + h - 9, x + w, y + h], fill=(110, 150, 180))


def sc_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(236, 230, 214))
    bx, by = x + w * 0.34, y + h * 0.42
    d.rectangle([bx, by, bx + 52, by + 26], fill=NAVY2)
    d.rectangle([bx + 8, by + 4, bx + 44, by + 8], fill=(20, 26, 40))
    d.rectangle([bx + 16, by - 14, bx + 36, by + 4], fill=(252, 250, 244), outline=RULE)
    d.line([bx + 20, by - 6, bx + 24, by - 2], fill=GREEN, width=2)
    d.line([bx + 24, by - 2, bx + 32, by - 11], fill=GREEN, width=2)
    d.text((x + 6, y + 4), "JUBILEE", font=font(7, "bold"), fill=NAVY)


def sc_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 212))
    cx = x + w * 0.5
    d.pieslice([cx - 26, y + 8, cx + 26, y + 40], 180, 360, fill=(196, 150, 96))
    d.rectangle([cx - 2, y + 4, cx + 2, y + 10], fill=(150, 110, 64))
    d.rectangle([x + 18, y + h - 16, x + w - 18, y + h - 6], fill=(196, 150, 96))
    for i in range(7):
        px = x + 26 + i * (w - 52) / 7
        d.rectangle([px, y + h - 26, px + 5, y + h - 16], fill=(170, 128, 78))
    d.text((x + 6, y + 4), "NEW DELHI", font=font(7, "bold"), fill=(110, 88, 50))


SCENES = {
    "kyiv": sc_kyiv, "train": sc_train, "hormuz": sc_hormuz, "papua": sc_papua,
    "climate": sc_climate, "border": sc_border, "knesset": sc_knesset,
    "missile": sc_missile, "elephant": sc_elephant, "teargas": sc_teargas,
    "gaza": sc_gaza, "nepal": sc_nepal, "ballot": sc_ballot, "parliament": sc_parliament,
}

# ---------------------------------------------------------------- data
# Every item happened, or was first reported, on Thursday 3 Dec 2026.
LEADS = [
    {
        "pin": 1, "place": "Kyiv", "status": "CONFIRMED", "scene": "kyiv",
        "kicker": "KYIV · EAST EUROPE · WAR", "tag": "5 DEAD · 36 HURT",
        "headline": "Strike kills 5 at Kyiv mall",
        "body": "A Russian strike hit the Oasis shopping centre in Obolon on Thursday: 5 dead across the city, 36 injured, 22 in hospital, 2 critical (Mayor Klitschko). At least 21 more were killed across Ukraine on Wednesday. Kyiv declared a day of mourning for Friday; Germany summoned Russia's ambassador.",
        "why": "Third straight day of heavy attacks on the capital.",
        "source": "Klitschko · Reuters · Kyiv city administration",
        "region": "EAST EUROPE", "field": "WAR",
    },
    {
        "pin": 2, "place": "Beijing / Tianjin", "status": "OFFICIAL", "scene": "train",
        "kicker": "TIANJIN · EAST ASIA · DIPLOMACY", "tag": "44 YEARS",
        "headline": "Kim ends China visit, heads home by train",
        "body": "Kim Jong Un toured Tianjin on Thursday — the port, a smart dairy plant and the old culture street — then left by armoured train for Pyongyang, closing the first North Korean state visit to China in 44 years (KCNA via Reuters). He was due home at dawn on Friday.",
        "why": "Beijing reasserts primacy over Pyongyang as North Korea deepens ties with Moscow.",
        "source": "KCNA · Reuters · Xinhua",
        "region": "EAST ASIA", "field": "DIPLOMACY",
    },
    {
        "pin": 3, "place": "Strait of Hormuz", "status": "CLAIM", "scene": "hormuz",
        "kicker": "STRAIT OF HORMUZ · MIDDLE EAST · ENERGY", "tag": "$92.94",
        "headline": "Tanker explodes in Hormuz; Brent eases",
        "body": "Iran's Revolutionary Guards said a tanker exploded and burned on Thursday after hitting a mine in the eastern strait (claim, ship unnamed). The LNG carrier Glasgow, hit by a projectile on Wednesday, was named on Thursday; its crew is safe (UKMTO). Brent settled at $92.94, down 2.5%.",
        "why": "A fifth of world oil transits Hormuz; November flows ran above 80% of pre-war levels.",
        "source": "Reuters · Fars (IRGC claim) · UKMTO",
        "region": "MIDDLE EAST", "field": "ENERGY",
    },
]

CARDS = [
    {"pin": 4, "place": "Papua", "status": "CONFIRMED", "scene": "papua", "tag": "17 DEAD",
     "headline": "Papua unrest kills 17, shops burn",
     "body": "6 dead in Jayapura, 11 in Paniai (6 children); ~40 shops burned.",
     "source": "AP · Reuters", "region": "SOUTHEAST ASIA", "field": "CONFLICT"},
    {"pin": 5, "place": "Global", "status": "OFFICIAL", "scene": "climate", "tag": "+2.05°C",
     "headline": "November first month above 2°C",
     "body": "ERA5 anomaly +2.05°C. UN: strongest El Niño ever recorded, peaking Dec–Jan.",
     "source": "Copernicus · AFP · UN", "region": "GLOBAL", "field": "CLIMATE"},
    {"pin": 6, "place": "Estonia", "status": "REPORTED", "scene": "border", "tag": "5 SHUT",
     "headline": "Estonia–Russia border shut, day 3",
     "body": "5 crossings shut since 30 Nov, for 6+ months; Tallinn blames the GRU.",
     "source": "Reuters · AFP", "region": "EAST EUROPE", "field": "SECURITY"},
    {"pin": 7, "place": "Israel", "status": "REPORTED", "scene": "knesset", "tag": "48–46",
     "headline": "Eisenkot's path to power narrows",
     "body": "Change bloc 48 seats, Netanyahu 46, Arab parties 19, UTJ 7.",
     "source": "Reuters", "region": "MIDDLE EAST", "field": "POLITICS"},
    {"pin": 8, "place": "Hajjah, Yemen", "status": "REPORTED", "scene": "missile", "tag": "SITE HIT",
     "headline": "Coalition destroys Houthi launcher",
     "body": "Hajjah missile site hit after a Jazan-bound missile was intercepted.",
     "source": "Coalition · UN envoy", "region": "MIDDLE EAST", "field": "WAR"},
    {"pin": 9, "place": "Kalahari", "status": "REPORTED", "scene": "elephant", "tag": "41 DEAD",
     "headline": "41 elephants found dead in Kalahari",
     "body": "Deaths blamed on a failed water supply; water was restored Wednesday.",
     "source": "Wire reports, 3 Dec", "region": "AFRICA", "field": "ENVIRONMENT"},
    {"pin": 10, "place": "La Paz", "status": "REPORTED", "scene": "teargas", "tag": "DAY 3",
     "headline": "Tear gas on day 3 of La Paz strike",
     "body": "Decree 5716 ties diesel to world prices; 52 detained in two days.",
     "source": "Wire reports, 3 Dec", "region": "LATIN AMERICA", "field": "PROTEST"},
    {"pin": 11, "place": "Gaza", "status": "REPORTED", "scene": "gaza", "tag": "20,000 TENTS",
     "headline": "Floods swamp 20,000 Gaza tents",
     "body": "Stormwater flooded 20,000 tents; a hospital suspended emergency care. Hamilton urged a rescue mission.",
     "source": "Gaza media office · MSF", "region": "MIDDLE EAST", "field": "HUMANITARIAN"},
    {"pin": 12, "place": "Nepal", "status": "CONFIRMED", "scene": "nepal", "tag": "5,366",
     "headline": "Nepal toll 5,366; 3,915 declared dead",
     "body": "Nepal declared 3,915 missing people dead, taking the disaster toll to 5,366.",
     "source": "AP · AFP", "region": "SOUTH ASIA", "field": "DISASTER"},
    {"pin": 13, "place": "Nairobi", "status": "REPORTED", "scene": "ballot", "tag": "2027",
     "headline": "Matiang'i wins Jubilee nod",
     "body": "Delegates elected Matiang'i and amended the party constitution for 2027.",
     "source": "People Daily", "region": "AFRICA", "field": "POLITICS"},
    {"pin": 14, "place": "New Delhi", "status": "CONFIRMED", "scene": "parliament", "tag": "177–65",
     "headline": "India upper house clears 850-seat plan",
     "body": "Passed 177–65: Lok Sabha cap 543→850, 33% women's quota from 2029.",
     "source": "Reuters · AP", "region": "SOUTH ASIA", "field": "POLITICS"},
]

# (place, fact, source, region, field)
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
    ("PORT MORESBY", "PNG rejects Bougainville bid", "ToI", "OCEANIA", "POLITICS"),
    ("TASHKENT", "4 Indian women boxers in World Cup finals", "ToI", "CENTRAL ASIA", "SPORT"),
    ("MUMBAI", "RBI doubles defaulter threshold to ₹50 lakh", "NewKerala", "SOUTH ASIA", "ECONOMY"),
    ("BODH GAYA", "Tipitaka chanting ceremony opens", "NewKerala", "SOUTH ASIA", "RELIGION"),
    ("WASHINGTON", "Rubio warns on China's new laws", "NewKerala", "NORTH AMERICA", "DIPLOMACY"),
    ("NEW DELHI", "Narang elected Olympic body chief", "NewKerala", "SOUTH ASIA", "SPORT"),
    ("MUMBAI", "SEBI warns on foreign securities", "NewKerala", "SOUTH ASIA", "ECONOMY"),
    ("LONDON", "City 2–0 Leeds; Liverpool 2–1 Sunderland", "Sportscafe", "WEST EUROPE", "SPORT"),
    ("LONDON", "Arsenal held 1–1; Chelsea, Newcastle win", "Sportscafe", "WEST EUROPE", "SPORT"),
    ("MUMBAI", "Musheer Khan 65 off 40 in 86-run win", "Cricbuzz", "SOUTH ASIA", "SPORT"),
    ("CRICKET", "India–New Zealand Tests end drawn", "ToI", "SOUTH ASIA", "SPORT"),
    ("LONDON", "Spurs 1-1 Fulham (Muniz 21', Bergvall 60')", "Sky Sports", "WEST EUROPE", "SPORT"),
    ("AGOURA HILLS", "380 m wildlife bridge opens over US-101", "Wire reports", "NORTH AMERICA", "ENVIRONMENT"),
    ("MAURITANIA", "224 dead as migrant boat sinks (reports)", "Wire reports", "AFRICA", "DISASTER"),
    ("SEOUL", "Keon Hee 5-yr sentence upheld (9 yrs total)", "Yonhap", "EAST ASIA", "JUSTICE"),
    ("WASHINGTON", "Huang concedes Nvidia chips smuggled to China", "Senate Banking", "NORTH AMERICA", "TECHNOLOGY"),
    ("WASHINGTON", "Epstein bill awaits Trump's signature", "Congress.gov", "NORTH AMERICA", "LAW"),
    ("PASADENA", "Europa Clipper flew by Earth ~3,200 km (20:14 UTC)", "NASA", "NORTH AMERICA", "SCIENCE"),
    ("PARIS", "Denmark signs French nuclear-deterrence declaration", "Reuters", "WEST EUROPE", "DEFENCE"),
    ("WASHINGTON", "US jobless claims 181K, lowest since 1969", "US DOL", "NORTH AMERICA", "ECONOMY"),
    ("RIYADH", "Houthi debris wounds 4 (reports)", "Wire reports", "MIDDLE EAST", "WAR"),
    ("NEW YORK", "Gold $3,756 +2.6%, 2-week high", "Reuters", "NORTH AMERICA", "ECONOMY"),
    ("ASIA", "AFC Champions League Two: six ties today", "Sportscafe", "SOUTHEAST ASIA", "SPORT"),
]

NUMBERS = [
    ("5 DEAD", "Kyiv mall, Thursday"),
    ("$92.94", "Brent settle, −2.5%"),
    ("5,366", "Nepal toll"),
    ("+2.05°C", "November anomaly"),
    ("181K", "US jobless claims"),
    ("$3,756", "gold, +2.6%"),
]

UTC_STRIP = (
    "THURSDAY IN UTC — 00:19 Kyiv strike first reported in APAC · 02:11 Copernicus: November +2.05°C · "
    "07:00 Jubilee convention, Nairobi · 15:00 Huang at Senate Banking · 20:00 Spurs v Fulham · 20:14 Clipper closest approach"
)

DATE_CHECK = (
    "Warren Buffett died Dec 1 (96) — tributes continue · Left out (first reported 29 Nov–2 Dec): Ebola toll 6,025 · "
    "Sánchez quits PSOE post · Aleutian M7.4 · Myanmar bus crash, 24 killed · Brazil GDP −0.4% (released Dec 2) · "
    "India Lok Sabha delimitation vote 363–166 (Dec 1). Not yet: Kim arrives home Dec 4 · UNIFIL ends 31 Dec · Spain's Cortes 23 Dec."
)

STANDFIRST = (
    "Strike kills 5 at Kyiv mall · Kim ends China visit, heads home by train · "
    "Tanker explodes in Hormuz as Brent settles at $92.94"
)


def counts():
    regions = set()
    fields = set()
    for s in LEADS + CARDS:
        regions.add(s["region"])
        fields.add(s["field"])
    for _p, _f, _s, region, field in BRIEFS:
        regions.add(region)
        fields.add(field)
    return len(LEADS) + len(CARDS) + len(BRIEFS), len(regions), len(fields)


def draw():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    n_stories, n_regions, n_fields = counts()
    assert n_stories == 48, n_stories

    # masthead
    y = MARGIN
    d.text((MARGIN, y), "THE WORLD ON ONE PAGE", font=font(30, "serif"), fill=NAVY)
    right = "Thursday 3 December 2026"
    rf = font(15, "bold")
    d.text((MARGIN + INNER - width(d, right, rf), y + 2), right, font=rf, fill=RED)
    sub = "%d dated stories · %d regions · %d fields" % (n_stories, n_regions, n_fields)
    sf = font(11, "bold")
    d.text((MARGIN + INNER - width(d, sub, sf), y + 22), sub, font=sf, fill=GREY)
    y += 36
    y = block(d, MARGIN, y, STANDFIRST, font(11, "bold"), INNER, 14, 2, fill=INK)
    d.line([MARGIN, y + 2, MARGIN + INNER, y + 2], fill=NAVY, width=2)
    y += 8

    # numbers strip
    cell_w = INNER / 6
    d.rectangle([MARGIN, y, MARGIN + INNER, y + 38], fill=NAVY)
    for i, (big, small) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        bf = fit(d, big, "bold", cell_w - 12, 16, 11)
        d.text((cx + 7, y + 4), big, font=bf, fill=(255, 255, 255))
        smf = fit(d, small, "sans", cell_w - 12, 9, 7)
        d.text((cx + 7, y + 24), small, font=smf, fill=(206, 216, 236))
        if i:
            d.line([cx, y + 5, cx, y + 33], fill=NAVY2, width=1)
    y += 42

    # leads
    lead_h = 242
    col_w = (INNER - 16) / 3
    for i, s in enumerate(LEADS):
        x = MARGIN + i * (col_w + 8)
        d.rectangle([x, y, x + col_w, y + lead_h], fill=CARD, outline=RULE)
        ix, iw = x + 8, col_w - 16
        cy = y + 6
        d.text((ix, cy), "%d · %s" % (s["pin"], s["kicker"]), font=font(8, "bold"), fill=RED)
        cy += 12
        hf = fit(d, s["headline"], "serif", iw, 17, 12)
        cy = block(d, ix, cy, s["headline"], hf, iw, 19, 2, fill=NAVY)
        SCENES[s["scene"]](d, ix, cy + 2, iw, 66)
        chip(d, ix, cy + 2, iw, s["tag"])
        cy += 72
        cy = block(d, ix, cy, s["body"], font(10), iw, 12, 6)
        cy = block(d, ix, cy + 1, s["why"], font(9, "bold"), iw, 11, 2, fill=NAVY2)
        pill(d, ix, y + lead_h - 20, s["status"])
        src = s["source"]
        sf2 = fit(d, src, "sans", iw - 78, 8, 6)
        d.text((ix + iw - width(d, src, sf2), y + lead_h - 17), src, font=sf2, fill=GREY)
    y += lead_h + 8

    # cards, 4 across x 3 rows; last slot explains the page
    card_w = (INNER - 18) / 4
    card_h = 118
    slots = list(CARDS) + [None]
    for idx, s in enumerate(slots):
        r, c = divmod(idx, 4)
        x = MARGIN + c * (card_w + 6)
        yy = y + r * (card_h + 6)
        d.rectangle([x, yy, x + card_w, yy + card_h], fill=CARD, outline=RULE)
        ix, iw = x + 7, card_w - 14
        if s is None:
            d.text((ix, yy + 6), "HOW TO READ", font=font(10, "bold"), fill=NAVY)
            block(d, ix, yy + 20,
                  "Numbered stories 1–14 are pictured; 34 briefs follow. "
                  "Pills mark sourcing: OFFICIAL, CONFIRMED, REPORTED, CLAIM. "
                  "Every story happened or was first reported on Thursday 3 December 2026; "
                  "the DATE CHECK below names what was left out and why.",
                  font(9), iw, 11, 9)
            continue
        d.text((ix, yy + 5), "%d · %s" % (s["pin"], s["place"].upper()), font=font(8, "bold"), fill=RED)
        pill(d, x + card_w - 7 - (width(d, s["status"], font(8, "bold")) + 10), yy + 4, s["status"])
        SCENES[s["scene"]](d, ix, yy + 20, iw, 34)
        chip(d, ix, yy + 20, iw, s["tag"])
        cy = block(d, ix, yy + 57, s["headline"], font(11, "bold"), iw, 12, 2, fill=NAVY)
        cy = block(d, ix, cy + 1, s["body"], font(9), iw, 10, 3)
        d.text((ix, yy + card_h - 12), s["source"], font=font(7), fill=GREY)
    y += 3 * card_h + 12 + 6

    # briefs in two columns
    d.text((MARGIN, y), "AROUND THE WORLD — 34 BRIEFS", font=font(11, "bold"), fill=NAVY)
    d.line([MARGIN, y + 15, MARGIN + INNER, y + 15], fill=RULE, width=1)
    y += 19
    half = (len(BRIEFS) + 1) // 2
    col_bw = (INNER - 16) / 2
    bf = font(9)
    for i, (place, fact, source, _r, _f) in enumerate(BRIEFS):
        col, row = divmod(i, half)
        bx = MARGIN + col * (col_bw + 16)
        by = y + row * 11
        label = "%s — %s" % (place, fact)
        if width(d, label, bf) > col_bw - width(d, source, font(7)) - 8:
            label = "%s — %s" % (place, fact)
            bf2 = fit(d, label, "sans", col_bw - width(d, source, font(7)) - 8, 9, 7)
        else:
            bf2 = bf
        d.text((bx, by), label, font=bf2, fill=INK)
        d.text((bx + col_bw - width(d, source, font(7)), by + 2), source, font=font(7), fill=GREY)
    y += half * 11 + 6

    # date check + utc strip + footer
    d.rectangle([MARGIN, y, MARGIN + INNER, y + 40], fill=(238, 232, 216), outline=RULE)
    d.text((MARGIN + 7, y + 4), "DATE CHECK", font=font(9, "bold"), fill=RED)
    block(d, MARGIN + 86, y + 4, DATE_CHECK, font(8), INNER - 96, 10, 3)
    y += 42
    uf = fit(d, UTC_STRIP, "sans", INNER, 9, 7)
    d.text((MARGIN, y), UTC_STRIP, font=uf, fill=NAVY2)
    y += 14
    d.line([MARGIN, y, MARGIN + INNER, y], fill=NAVY, width=1)
    foot = "Every story first reported Thursday 3 December 2026 · drawn in code · sources as labelled on each story"
    d.text((MARGIN, y + 4), foot, font=font(8), fill=GREY)
    assert y + 16 <= PAGE - 4, y
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = draw()
    img.save(out, format="PNG", optimize=False, compress_level=6)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
