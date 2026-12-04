#!/usr/bin/env python3
"""Render the 3 Dec 2026 world-news broadsheet (1024x1024, deterministic)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (243, 234, 211)
INK = (18, 18, 20)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
GOLD = (232, 184, 75)
PAPER = (250, 246, 232)
MUTED = (214, 206, 184)

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"]


def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif_r(size):
    return font("DejaVuSerif.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading, max_lines=9):
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# number, kicker, badge, headline, body, source, why (lead only)
CARDS = [
    (1, "UKRAINE · WAR", "CONFIRMED", "Russian missile hits Kyiv mall roof; 4 dead",
     "Wednesday: 25 dead, German embassy + National Opera hit, 90+ wounded.",
     "BBC · Reuters", "WHY IT MATTERS: Kyiv civilians again in the firing line."),
    (2, "NEPAL · DISASTER", "OFFICIAL", "Nepal declares 3,915 missing dead",
     "August glacial-flood toll now 5,366 dead; 1,370 still missing, 33,000 affected.",
     "Reuters · AP", "WHY IT MATTERS: a $4.77bn rebuilding bill follows."),
    (3, "IRAN · ENERGY", "CLAIM", "CLAIM: tanker struck a mine in Hormuz",
     "IRGC claims mines laid; US denies any ship hit, lanes clear. Oil −2.6% to $84.72.",
     "Reuters", "WHY IT MATTERS: a disputed claim moves oil + shipping."),
    (4, "CHINA · N. KOREA", "REPORTED", "Kim ends rare China state visit",
     "Armoured train home after tea with Xi in Tianjin.", "Yonhap · Reuters", ""),
    (5, "MARKETS · CRYPTO", "CONFIRMED", "Bitcoin plunges 14% in a day",
     "Crypto market below $2tn after NSA warning: AI + quantum could break today's encryption.",
     "Reuters · BBC", ""),
    (6, "S. KOREA · COURTS", "CONFIRMED", "Kim Keon Hee 5-year term upheld",
     "Supreme Court ruled Thursday; 9 years in total.", "Reuters · AP", ""),
    (7, "SPACE · SCIENCE", "TODAY", "Europa Clipper swings by Earth",
     "20:14 UTC, ±3,200 km over the Atlantic off W. Africa, stealing speed for Jupiter.",
     "NASA JPL · BBC Sky at Night", ""),
    (8, "GLOBAL · CLIMATE", "OFFICIAL", "Strongest El Niño since 1950",
     "WMO: under way, lasts to March; heat + flood risk worldwide.", "Reuters · UN", ""),
    (9, "GAZA · AID", "REPORTED", "Winter storm floods 20,000+ tents",
     "4,902 families, 67 sites; 5 children drowned in Khan Younis; 1.4m in tents.",
     "UN OCHA · CARE", ""),
    (10, "INDIA · POLITICS", "CONFIRMED", "850-seat delimitation passed 177–65",
     "33% women's quota for the 2029 election.",
     "Hindu BusinessLine · ANI", ""),
    (11, "EUROPE · DEFENCE", "OFFICIAL", "Denmark joins French nuclear umbrella",
     "Signed in Paris; no French weapons in Denmark, Paris keeps control.",
     "Reuters · Élysée", ""),
    (12, "BRITAIN · CYBER", "OFFICIAL", "Hospitals banned from paying ransoms",
     "Schools + public bodies too; big firms must report attacks within 72 hours.",
     "Reuters · BBC", ""),
    (13, "SAUDI · SYRIA", "REPORTED", "Syria navy chief dies at Saudi base",
     "Training accident, joint probe; Syrian sources blame Houthi strike, 4 hurt in Riyadh.",
     "AP · Reuters", ""),
]

ALSO = [
    "El Salvador forces move on gangs · France 24",
    "Pope condemns West Bank church arson · AP",
    "Nvidia's Huang grilled on AI chips · AP",
    "Gaza force: Morocco, Kosovo, Albania · Reuters",
    "Vatican report blames Church on abuse · Reuters",
    "Yamal out until 2027, hamstring injury · Reuters",
    "Nobel peace chair removed, first in 125 years · BBC",
    "Sudan: 19m acutely hungry, UN warns · UN",
    "Japan rejects China East China Sea claim · SCMP",
    "Eisenkot coalition talks snag on two rabbis · AP",
    "Brent settles at $95.53 · Markets",
    "Sri Lanka flood toll reaches 355 · Wires",
    "Chess: Gukesh–Sindarov 4.5–2.5 · Chess Wires",
    "Fort Hood execution path cleared · AP",
    "Mackay quake M5.3, Queensland, 02:21 UTC · 9 News",
    "Haaland 100th home goal; Leeds 2–0 · Reuters",
    "Dončić 45-pt triple-double, Lakers 129–123 · FLM",
    "Hyland buzzer-beater, Wolves rally 24 · Field Level",
    "Snooker: Trump 6–2; Wu 6–5 Ding · Sportradar",
    "Knight Riders chase 155, win by 4 wkts · Sportradar",
    "Dow closes up 322, seventh straight rise · Reuters",
    "Gold rises 1.6% to $3,662/oz · Reuters",
    "Sensex falls 263 pre-RBI decision · Hindu BL",
    "Safran buys control of Theon for €3.9bn · Reuters",
    "Hershey buys BUILT Brands for $2.8bn · Reuters",
    "Tech Mahindra: Gemini AI for 50,000 · PRN·ANI",
    "Brain-protein ageing study · Mayo · Neuron",
    "Colorado snow warning 5–10in, I-25 · NWS",
]

DATE_CHECK = [
    "Mauritania migrant boat sank — 30 Nov",
    "Copernicus Nov heat record +2.05°C — 2 Dec",
    "Spotify Wrapped / Bad Bunny — 2 Dec",
    "Warren Buffett dies aged 96 — 1 Dec",
    "Michael Caine dies aged 93 — 1 Dec",
    "Kim Jong Un arrives Beijing — 1 Dec",
    "FAO food-price report — 2 Dec",
]


SKIES = [(38, 64, 110), (52, 84, 96), (96, 44, 40), (44, 58, 84), (70, 52, 16),
         (58, 58, 72), (10, 16, 48), (150, 84, 30), (64, 78, 96), (96, 70, 34),
         (36, 62, 96), (24, 70, 66), (84, 62, 40)]


def scene(d, n, box):
    """Flat-vector scene strip, one per card, drawn with plain shapes."""
    x0, y0, x1, y1 = (int(v) for v in box)
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=SKIES[n - 1])
    cx, gy = x0 + w // 2, y1 - 6
    sun = (245, 200, 90)
    pale = (236, 230, 210)
    dark = (20, 24, 34)
    if n == 1:  # mall + smoke + missile trail
        d.rectangle([cx - 34, gy - 26, cx + 34, gy], fill=pale)
        for i in range(4):
            d.rectangle([cx - 28 + i * 16, gy - 18, cx - 18 + i * 16, gy - 6], fill=(90, 140, 180))
        d.line([x0 + 8, y0 + 4, cx + 18, gy - 28], fill=(255, 170, 60), width=3)
        for r in (5, 7, 9):
            d.ellipse([cx + 16 - r, gy - 25 - r, cx + 16 + r, gy - 25 + r], fill=(120, 120, 128))
    elif n == 2:  # peaks + flood + tents
        d.polygon([(x0 + 6, gy), (cx - 18, y0 + 6), (cx + 16, gy)], fill=(210, 220, 228))
        d.polygon([(cx - 6, gy), (cx + 26, y0 + 12), (x1 - 6, gy)], fill=(180, 196, 208))
        d.rectangle([x0, gy - 8, x1, y1], fill=(52, 110, 160))
        for tx in (x0 + 14, cx + 22):
            d.polygon([(tx, gy - 6), (tx + 9, gy - 18), (tx + 18, gy - 6)], fill=(232, 150, 60))
    elif n == 3:  # tanker + mine + waves
        d.polygon([(cx - 42, gy - 14), (cx + 42, gy - 14), (cx + 30, gy - 2), (cx - 30, gy - 2)], fill=(120, 90, 80))
        d.rectangle([cx - 30, gy - 24, cx + 6, gy - 14], fill=(190, 60, 50))
        d.rectangle([cx + 16, gy - 30, cx + 28, gy - 14], fill=pale)
        mx, my = x0 + 18, gy - 10
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=dark)
        for a in range(0, 360, 45):
            d.line([mx, my, mx + 11 * math.cos(math.radians(a)), my + 11 * math.sin(math.radians(a))], fill=dark, width=2)
        for i in range(3):
            d.arc([x0 + 8 + i * 34, gy - 8, x0 + 40 + i * 34, gy + 4], 180, 360, fill=(170, 210, 235), width=2)
    elif n == 4:  # armoured train
        d.rectangle([cx - 46, gy - 22, cx + 46, gy - 6], fill=(86, 118, 96))
        for i in range(5):
            d.rectangle([cx - 40 + i * 17, gy - 18, cx - 30 + i * 17, gy - 11], fill=(250, 220, 130))
        d.line([x0 + 4, gy, x1 - 4, gy], fill=pale, width=2)
        for wx in range(cx - 38, cx + 42, 16):
            d.ellipse([wx - 4, gy - 6, wx + 4, gy + 2], fill=dark)
    elif n == 5:  # coin + falling chart
        d.ellipse([cx - 50, y0 + 3, cx - 20, y0 + 33], fill=(245, 170, 40), outline=(160, 100, 10), width=3)
        d.text((cx - 41, y0 + 7), "B", font=sans_b(20), fill=(90, 55, 0))
        pts = [(cx - 4, y0 + 8), (cx + 14, y0 + 16), (cx + 26, y0 + 12), (cx + 46, gy - 4)]
        d.line(pts, fill=(255, 90, 80), width=4)
        d.polygon([(cx + 46, gy - 4), (cx + 34, gy - 6), (cx + 42, gy - 16)], fill=(255, 90, 80))
    elif n == 6:  # courthouse + gavel
        d.polygon([(cx - 40, gy - 26), (cx, y0 + 5), (cx + 40, gy - 26)], fill=pale)
        for i in range(4):
            d.rectangle([cx - 34 + i * 20, gy - 24, cx - 26 + i * 20, gy - 4], fill=(220, 212, 190))
        d.rectangle([cx - 42, gy - 4, cx + 42, gy], fill=pale)
        d.line([cx + 30, gy - 20, cx + 46, gy - 6], fill=(150, 95, 45), width=5)
        d.rectangle([cx + 22, gy - 28, cx + 40, gy - 19], fill=(120, 72, 32))
    elif n == 7:  # probe + arc + Earth
        d.ellipse([x1 - 44, gy - 30, x1 - 12, gy + 2], fill=(70, 140, 210))
        d.arc([x0 + 6, y0 - 8, x1 - 16, y1 + 8], 300, 70, fill=(250, 220, 130), width=2)
        d.rectangle([cx - 8, y0 + 10, cx + 8, y0 + 24], fill=pale)
        d.rectangle([cx - 34, y0 + 12, cx - 10, y0 + 22], fill=(70, 110, 190))
        d.rectangle([cx + 10, y0 + 12, cx + 34, y0 + 22], fill=(70, 110, 190))
        for sx, sy in [(x0 + 14, y0 + 8), (x0 + 30, gy - 12), (cx + 40, y0 + 6)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    elif n == 8:  # sun + Pacific wave
        d.ellipse([cx - 44, y0 + 5, cx - 18, y0 + 31], fill=sun)
        for a in range(0, 360, 45):
            d.line([cx - 31 + 16 * math.cos(math.radians(a)), y0 + 18 + 16 * math.sin(math.radians(a)),
                    cx - 31 + 21 * math.cos(math.radians(a)), y0 + 18 + 21 * math.sin(math.radians(a))], fill=sun, width=3)
        for row in range(2):
            pts = [(x0 + 6 + i * 8, gy - 14 + row * 10 + 5 * math.sin(i / 2.2)) for i in range(int(w / 8))]
            d.line(pts, fill=(140, 210, 240), width=3)
    elif n == 9:  # tent rows + puddles
        for i, tx in enumerate(range(x0 + 10, x1 - 26, 30)):
            ty = gy - 2 - (i % 2) * 4
            d.polygon([(tx, ty), (tx + 13, ty - 16), (tx + 26, ty)], fill=(228, 222, 200) if i % 2 else (200, 190, 160))
            d.polygon([(tx + 9, ty), (tx + 13, ty - 9), (tx + 17, ty)], fill=dark)
        d.ellipse([x0 + 16, gy - 4, cx + 10, gy + 3], fill=(90, 150, 200))
        d.ellipse([cx + 18, gy - 4, x1 - 12, gy + 3], fill=(90, 150, 200))
    elif n == 10:  # parliament dome
        d.arc([cx - 26, y0 + 6, cx + 26, gy - 4], 180, 360, fill=(240, 220, 180), width=8)
        d.line([cx, y0 + 2, cx, y0 - 2], fill=GOLD, width=3)
        d.rectangle([cx - 44, gy - 16, cx + 44, gy], fill=(222, 204, 170))
        for i in range(6):
            d.rectangle([cx - 38 + i * 14, gy - 12, cx - 32 + i * 14, gy - 3], fill=(120, 90, 50))
    elif n == 11:  # umbrella over Europe blob
        d.pieslice([cx - 44, y0 + 2, cx + 44, y0 + 42], 180, 360, fill=(50, 90, 170))
        d.line([cx, y0 + 20, cx, gy - 2], fill=pale, width=3)
        d.arc([cx, gy - 12, cx + 14, gy + 2], 0, 180, fill=pale, width=3)
        d.ellipse([cx - 30, gy - 12, cx + 6, gy], fill=(120, 180, 120))
        d.ellipse([cx + 2, gy - 16, cx + 34, gy - 2], fill=(140, 196, 130))
    elif n == 12:  # shield + padlock
        d.polygon([(cx - 20, y0 + 3), (cx + 20, y0 + 3), (cx + 20, gy - 12), (cx, gy + 2), (cx - 20, gy - 12)], fill=(60, 130, 200))
        d.arc([cx - 8, gy - 27, cx + 8, gy - 13], 180, 360, fill=GOLD, width=4)
        d.rectangle([cx - 11, gy - 20, cx + 11, gy - 7], fill=GOLD)
        d.ellipse([cx - 3, gy - 16, cx + 3, gy - 10], fill=dark)
    elif n == 13:  # warship + anchor
        d.polygon([(cx - 46, gy - 12), (cx + 46, gy - 12), (cx + 32, gy), (cx - 32, gy)], fill=(96, 108, 124))
        d.rectangle([cx - 12, gy - 23, cx + 14, gy - 12], fill=(130, 144, 160))
        d.line([cx + 14, gy - 20, cx + 38, gy - 26], fill=pale, width=4)
        ax, ay = x0 + 18, y0 + 3
        d.ellipse([ax - 4, ay, ax + 4, ay + 7], outline=GOLD, width=2)
        d.line([ax, ay + 7, ax, ay + 23], fill=GOLD, width=3)
        d.arc([ax - 11, ay + 10, ax + 11, ay + 27], 20, 160, fill=GOLD, width=3)


# Simplified continent outlines as (lon, lat) polygons for the dot map.
LAND = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66), (-80, 62), (-78, 58),
     (-65, 50), (-60, 46), (-70, 42), (-74, 38), (-76, 34), (-81, 31), (-81, 25), (-84, 30),
     (-90, 29), (-97, 26), (-97, 20), (-94, 17), (-87, 15), (-83, 9), (-78, 7), (-83, 14),
     (-90, 14), (-97, 16), (-105, 20), (-110, 24), (-114, 30), (-120, 35), (-124, 42),
     (-124, 48), (-132, 56), (-150, 60), (-162, 62)],
    [(-78, 7), (-70, 11), (-60, 8), (-50, 0), (-44, -3), (-35, -8), (-39, -15), (-40, -22),
     (-48, -28), (-54, -35), (-62, -39), (-65, -45), (-68, -52), (-71, -54), (-74, -48),
     (-73, -38), (-71, -28), (-70, -18), (-75, -14), (-80, -5), (-80, 1)],
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31), (34, 28), (38, 22),
     (43, 12), (48, 11), (51, 12), (48, 5), (42, -5), (40, -15), (36, -22), (33, -27),
     (28, -33), (20, -35), (17, -30), (14, -22), (12, -15), (13, -8), (9, 0), (9, 4),
     (-8, 5), (-14, 8)],
    [(-10, 36), (-9, 43), (-2, 49), (0, 51), (5, 53), (8, 55), (10, 57), (18, 56),
     (21, 60), (25, 66), (30, 70), (45, 68), (60, 69), (75, 72), (95, 76), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (162, 60), (156, 51), (142, 50),
     (140, 40), (135, 35), (129, 33), (122, 31), (120, 25), (110, 20), (108, 12),
     (104, 8), (100, 6), (98, 10), (94, 17), (91, 22), (86, 20), (80, 13), (77, 8),
     (72, 20), (66, 25), (61, 25), (56, 26), (52, 28), (48, 30), (44, 29), (42, 20),
     (43, 12), (39, 20), (35, 28), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40),
     (15, 38), (12, 44), (7, 44), (3, 43), (0, 39), (-2, 37)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32), (136, -35),
     (140, -38), (145, -38), (150, -37), (153, -30), (153, -25), (150, -22), (146, -19),
     (142, -11), (141, -17), (136, -15), (132, -11), (126, -14), (122, -17), (117, -20)],
    [(-22, 64), (-14, 64), (-14, 66), (-22, 66)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 54), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42), (139, 38), (135, 34)],
]

PINS = {1: (30, 50), 2: (88, 30), 3: (56, 26), 4: (117, 39), 5: (-74, 40), 6: (127, 37),
        7: (-32, 8), 8: (-152, -2), 9: (34, 31), 10: (76, 19), 11: (12, 55), 12: (0, 52),
        13: (45, 24)}


def in_poly(lon, lat, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 38, 66), outline=NAVY, width=2)
    d.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED · pins 1–13", font=sans_b(11), fill=GOLD)
    mx0, my0, mx1, my1 = x0 + 6, y0 + 22, x1 - 6, y1 - 6

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * (mx1 - mx0),
                my0 + (78 - lat) / 138 * (my1 - my0))

    lat = -56
    while lat <= 76:
        lon = -178
        while lon <= 178:
            if any(in_poly(lon, lat, p) for p in LAND):
                px, py = proj(lon, lat)
                d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(168, 196, 160))
            lon += 4
        lat += 4
    for n, (lon, la) in PINS.items():
        px, py = proj(lon, la)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        t = str(n)
        d.text((px - d.textlength(t, font=sans_b(9)) / 2, py - 6), t, font=sans_b(9), fill=(255, 255, 255))


CARD_BG = [(22, 30, 54), (30, 30, 38), (62, 24, 28), (24, 40, 44), (44, 36, 18),
           (34, 34, 52), (14, 22, 52), (66, 38, 20), (40, 44, 52), (52, 40, 24),
           (26, 42, 64), (20, 48, 44), (56, 44, 30)]
BADGE_BG = {"CONFIRMED": (46, 140, 80), "OFFICIAL": (52, 100, 190), "REPORTED": (150, 110, 30),
            "CLAIM": (205, 40, 40), "TODAY": (140, 70, 180)}


def draw_card(d, card, box, lead=False):
    n, kicker, badge, head, body, source, why = card
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=CARD_BG[n - 1])
    d.rectangle([x0, y0, x1, y0 + 4], fill=GOLD if lead else (150, 140, 110))
    # number disc + kicker + badge
    d.ellipse([x0 + 7, y0 + 9, x0 + 27, y0 + 29], fill=RED)
    t = str(n)
    d.text((x0 + 17 - d.textlength(t, font=sans_b(12)) / 2, y0 + 12), t,
           font=sans_b(12), fill=(255, 255, 255))
    d.text((x0 + 32, y0 + 13), kicker, font=sans_b(9 if lead else 8), fill=GOLD)
    bw = d.textlength(badge, font=sans_b(8)) + 10
    d.rounded_rectangle([x1 - bw - 6, y0 + 9, x1 - 6, y0 + 24], 6, fill=BADGE_BG[badge])
    d.text((x1 - bw - 1, y0 + 12), badge, font=sans_b(8), fill=(255, 255, 255))
    if lead:
        text_w = (x1 - x0) - 112
        hy = text_block(d, (x0 + 9, y0 + 33), head, serif(20), PAPER, (x1 - x0) - 18, 23, 2)
        y = text_block(d, (x0 + 9, hy + 4), body, sans(11), MUTED, text_w, 14, 3)
        text_block(d, (x0 + 9, y + 4), why, serif_r(11), GOLD, text_w, 14, 2)
        d.text((x0 + 9, y1 - 15), source, font=sans_b(9), fill=(170, 200, 230))
        stat = {1: ("4", "dead Thu"), 2: ("5,366", "dead in all"),
                3: ("$84.72", "oil, −2.6%")}[n]
        d.text((x1 - 94, hy + 4), stat[0], font=serif(22), fill=GOLD)
        d.text((x1 - 94, hy + 32), stat[1], font=sans_b(10), fill=MUTED)
        scene(d, n, (x1 - 96, y1 - 52, x1 - 7, y1 - 8))
    else:
        text_w = (x1 - x0) - 16
        y = text_block(d, (x0 + 8, y0 + 31), head, serif(14), PAPER, text_w, 16, 3)
        y = text_block(d, (x0 + 8, y + 2), body, sans(10), MUTED, text_w, 12.5, 3)
        d.text((x0 + 8, y1 - 50), source, font=sans_b(8), fill=(170, 200, 230))
        scene(d, n, (x0 + 6, y1 - 38, x1 - 6, y1 - 6))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # ribbon + giant serif masthead on cream
    d.rectangle([0, 0, W, 21], fill=NAVY)
    d.text((12, 4), "THE WORLD IN ONE PAGE", font=sans_b(11), fill=(255, 255, 255))
    right = "41 STORIES · THURSDAY EDITION"
    d.text((W - 12 - d.textlength(right, font=sans_b(11)), 4), right,
           font=sans_b(11), fill=GOLD)
    d.text((10, 24), "3 DECEMBER 2026", font=serif(60), fill=INK)
    sub = "WORLD\nNEWS"
    d.text((W - 118, 30), sub, font=serif(24), fill=RED, spacing=2)
    # ticker
    d.rectangle([0, 94, W, 116], fill=RED)
    tick = ("KYIV MALL HIT, 4 DEAD  ·  NEPAL TOLL 5,366  ·  HORMUZ CLAIM DENIED  ·  "
            "BITCOIN −14%  ·  CLIPPER 20:14 UTC  ·  EL NIÑO STRONGEST SINCE 1950")
    d.text((12, 100), tick, font=sans_b(11), fill=(255, 255, 255))
    # KPI strip
    kpis = [("5,366", "Nepal flood dead"), ("4 + 25", "Kyiv: Thu + Wed dead"),
            ("$84.72", "oil after −2.6%"), ("−14%", "Bitcoin in a day"),
            ("20,000+", "Gaza tents flooded"), ("850", "India seats, 177–65")]
    kw = W / 6
    for i, (big, small) in enumerate(kpis):
        x = i * kw
        if i:
            d.line([x, 120, x, 150], fill=(180, 168, 140), width=1)
        d.text((x + 10, 119), big, font=serif(21), fill=NAVY)
        d.text((x + 10, 143), small, font=sans(9.5), fill=(90, 80, 60))
    # honest timeline: only two verified clock times
    d.rectangle([0, 156, W, 176], fill=(232, 222, 196))
    d.text((12, 160), "THURSDAY (UTC)", font=sans_b(10), fill=RED)
    d.line([128, 173, 900, 173], fill=NAVY, width=2)
    for x, label in [(150, "02:21 Mackay M5.3 quake"), (470, "daytime: courts · parliaments · markets"),
                     (790, "20:14 Europa Clipper flyby")]:
        d.ellipse([x - 4, 169, x + 4, 177], fill=RED)
        d.text((x + 8, 158), label, font=sans_b(10), fill=INK)
    # cards: 3 lead + 5 + 5, all dark
    rows = [(CARDS[0:3], 180, 362, True), (CARDS[3:8], 368, 519, False),
            (CARDS[8:13], 525, 676, False)]
    for cards, y0, y1, lead in rows:
        gap = 6
        cw = (W - 24 - gap * (len(cards) - 1)) / len(cards)
        for i, card in enumerate(cards):
            x0 = 12 + i * (cw + gap)
            draw_card(d, card, (x0, y0, x0 + cw, y1), lead)
    # map (left) + red DATE CHECK (right)
    draw_map(d, (12, 682, 452, 826))
    d.rectangle([458, 682, 1012, 826], fill=(252, 240, 232), outline=RED, width=3)
    d.text((468, 688), "DATE CHECK — NOT 3 DECEMBER, DELIBERATELY LEFT OUT",
           font=sans_b(12), fill=RED)
    for i, item in enumerate(DATE_CHECK):
        col, row = i % 2, i // 2
        d.text((468 + col * 272, 710 + row * 24), "✕ " + item, font=sans(11), fill=(90, 30, 30))
    d.text((468, 710 + 4 * 24), "Thursday's page carries Thursday's news only.",
           font=serif_r(11), fill=(90, 30, 30))
    # ALSO along the bottom, four balanced columns, nothing clipped
    d.rectangle([0, 832, W, 1018], fill=NAVY)
    d.text((12, 838), "ALSO ON THURSDAY · 14–41", font=sans_b(13), fill=GOLD)
    d.text((W - 12 - d.textlength("28 more stories, sources shown", font=sans(10)),
            840), "28 more stories, sources shown", font=sans(10), fill=MUTED)
    col_w = (W - 24) / 4
    for i, item in enumerate(ALSO):
        col, row = i // 7, i % 7
        x = 12 + col * col_w
        y = 862 + row * 21
        d.text((x, y), f"{14 + i}", font=sans_b(10), fill=GOLD)
        # shrink-to-fit guard so no line ever touches the right edge
        size = 10.5
        while d.textlength(item, font=sans(size)) > col_w - 30 and size > 8:
            size -= 0.5
        d.text((x + 24, y), item, font=sans(size), fill=PAPER)
    d.text((12, 1006), "", font=sans(8), fill=MUTED)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
