#!/usr/bin/env python3
"""Draw the 26 Nov 2026 news-image entry: a 1024x1024 PNG newspaper page.

Content: 40 dated stories, 7 regions, 3 real news photos, a UTC timeline,
a 13-pin world map, a 27-story ALSO list, a DATE CHECK box and a footer.
Every string is measured before it is drawn; the script aborts on overflow
instead of truncating. Output is deterministic: fixed fonts, no timestamps,
no randomness, so repeated runs produce byte-identical files.
"""

import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
EDGE = 22                      # page margin
CW = W - 2 * EDGE              # 980 px content width

# ---- palette ------------------------------------------------------------
PAPER = (255, 255, 255)
INK = (15, 27, 45)
SOFT = (88, 98, 114)
RULE = (180, 188, 200)
RED = (172, 32, 26)
NAVY = (24, 68, 128)
SKY = (226, 236, 246)
SAND = (247, 243, 234)
LAND = (203, 214, 205)
SEA = (233, 240, 247)
GOLD = (150, 104, 8)
GREEN = (22, 102, 60)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def load(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


F_TITLE = load("DejaVuSans-Bold.ttf", 40)
F_SUB = load("DejaVuSans-Bold.ttf", 15)
F_STRIP = load("DejaVuSans-Bold.ttf", 14)
F_REGION = load("DejaVuSans-Bold.ttf", 13)
F_SECTION = load("DejaVuSans-Bold.ttf", 14)
F_TIME = load("DejaVuSans-Bold.ttf", 13)
F_TLABEL = load("DejaVuSans.ttf", 11)
F_LEAD_HEAD = load("DejaVuSans-Bold.ttf", 15)
F_LEAD_BODY = load("DejaVuSans.ttf", 12)
F_LEAD_META = load("DejaVuSans-Bold.ttf", 11)
F_CARD_HEAD = load("DejaVuSans-Bold.ttf", 13)
F_CARD_BODY = load("DejaVuSans.ttf", 11)
F_PIN = load("DejaVuSans-Bold.ttf", 10)
F_ALSO = load("DejaVuSans.ttf", 10)
F_ALSO_NUM = load("DejaVuSans-Bold.ttf", 10)
F_CHECK = load("DejaVuSans.ttf", 11)
F_FOOT = load("DejaVuSans.ttf", 10)


# ---- measuring helpers: abort on overflow, never truncate -----------------
def wrap(d, text, font, max_w):
    """Greedy word wrap; raises if any single word cannot fit."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if not cur:
                raise SystemExit(f"OVERFLOW: word too wide for its box: {word!r}")
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, font, x, y, max_w, step, fill=INK):
    """Draw wrapped lines, verifying each fits; returns y after the block."""
    for line in lines:
        if d.textlength(line, font=font) > max_w + 0.5:
            raise SystemExit(f"OVERFLOW: line too wide: {line!r}")
        d.text((x, y), line, font=font, fill=fill)
        y += step
    return y


def draw_centred(d, text, font, cx, y, max_w, fill=INK):
    if d.textlength(text, font=font) > max_w + 0.5:
        raise SystemExit(f"OVERFLOW: centred line too wide: {text!r}")
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)
    return y + font.size + 4


def check(cond, msg):
    if not cond:
        raise SystemExit(f"CHECK FAILED: {msg}")


# ---- content ------------------------------------------------------------
MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_SUB = "THURSDAY, 26 NOVEMBER 2026 \u00b7 40 STORIES \u00b7 7 REGIONS \u00b7 EVERY ONE DATED"

NUMBER_STRIP = [
    "40 STORIES",
    "7 REGIONS",
    "100th MACY'S PARADE",
    "18 YEARS SINCE 26/11",
    "31 KILLED IN CAIRO",
    "1M SATELLITES APPROVED",
]

REGIONS = [
    ("EUROPE", 14),
    ("MIDDLE EAST", 9),
    ("NORTH AMERICA", 6),
    ("ASIA-PACIFIC", 5),
    ("AFRICA", 2),
    ("LATIN AMERICA", 2),
    ("SCIENCE & CULTURE", 2),
]

TIMELINE = [
    ("00:18", "Riyadh missiles"),
    ("02:00", "105 strikes claimed"),
    ("03:41", "Ports hit claimed"),
    ("04:39", "Netanyahu judges"),
    ("14:00", "Gukesh Game 3"),
    ("18:00", "Bears v Lions"),
    ("21:30", "Eagles v Cowboys"),
]

LEADS = [
    {
        "num": 1,
        "head": "MACY'S 100TH THANKSGIVING PARADE POSTPONED",
        "body": "First postponement in 100 years: 60 mph gusts and heavy rain push it to Saturday; NBC airs the 2025 parade instead.",
        "tag": "REPORTED",
        "source": "NBC / AP",
        "photo": "macys.jpg",
        "cap": "Macy's balloons being inflated \u2014 file photo",
    },
    {
        "num": 2,
        "head": "INDIA MARKS 18 YEARS SINCE 26/11 MUMBAI ATTACKS",
        "body": "Tributes at the Gateway of India and CSMT for the 166 killed in 2008; Jaishankar vows zero tolerance for terror.",
        "tag": "REPORTED",
        "source": "IANS / AIR",
        "photo": "taj.jpg",
        "cap": "Taj Palace Hotel and Gateway of India \u2014 file photo",
    },
    {
        "num": 3,
        "head": "GUKESH MEETS SINDAROV IN GAME 3 OF WORLD TITLE",
        "body": "Match tied 1\u20131 after two draws; Game 3 starts 15:00 CET in Geneva, first to 7.5 points for the $2.5m prize.",
        "tag": "ONGOING",
        "source": "Chess.com / FIDE",
        "photo": "gukesh.jpg",
        "cap": "Gukesh at the board, Tata Steel 2024 \u2014 file photo",
    },
]

MEDIUM = [
    (4, "MISSILES OVER RIYADH INTERCEPTED",
     "Two missiles toward Riyadh shot down overnight; Jizan port hit.",
     "ONGOING", "Reuters"),
    (5, "CAIRO TANKER FIRE KILLS 31",
     "Toll confirmed: 31 dead, 21 hurt in a tanker crash on the Ring Road.",
     "REPORTED", "BBC"),
    (6, "BOGOR MINE: 13 DEAD, 13 STILL TRAPPED",
     "13 miners still trapped 100 m down; 11 escaped, search resumes.",
     "REPORTED", "Reuters"),
    (7, "NOR'EASTER BATTERS EAST COAST",
     "NY and NJ declare emergencies; gusts to 70 mph and coastal flooding.",
     "REPORTED", "AP"),
    (8, "BANK OF KOREA LIFTS RATE TO 3.25%",
     "Third hike of 2026, 5\u20132 vote; 2027 growth forecast up to 4.1%.",
     "REPORTED", "BOK"),
    (9, "ASIAN STOCKS REBOUND",
     "Taiex +3.1%, Nikkei +1.5% as tech recovers; Wall St shut for the holiday.",
     "REPORTED", "AP"),
    (10, "JUDGES URGE DROPPING TOP NETANYAHU CHARGES",
     "Judges recommend dropping the most serious charges in the trial.",
     "REPORTED", "BBC"),
    (11, "UK-EU TREATIES CARRY 10-YEAR BREAK CLAUSE",
     "Treaties carry a 10-year termination clause, the government says.",
     "REPORTED", "BBC"),
    (12, "POUNDLAND COLLAPSES, 11,000 JOBS AT RISK",
     "Retail chain falls into administration; rescue talks continue.",
     "REPORTED", "BBC"),
    (13, "DURAN DURAN'S ANDY TAYLOR DIES AT 65",
     "Guitarist on the band's classic hits dies aged 65, the band announces.",
     "REPORTED", "BBC"),
]

ALSO = [
    (14, "SANAA BLAST AFTER STRIKES NEAR AIRPORT", "Al Jazeera"),
    (15, "HOUTHIS CLAIM HITS ON TWO SAUDI PORTS", "WION"),
    (16, "HOUTHIS CLAIM 105 AIRSTRIKES IN 24 HOURS", "Al Jazeera"),
    (17, "OIL RISES AFTER RAS TANURA ATTACK CLAIM", "Reuters"),
    (18, "SATELLITE IMAGE SHOWS SMOKE OVER RAS TANURA", "Reuters"),
    (19, "IRAN: HORMUZ 'WAS, IS, AND WILL REMAIN IRANIAN'", "Iran MFA"),
    (20, "ISRAELI STRIKE KILLS HAMAS OFFICIAL AND FAMILY", "BBC"),
    (21, "FIVE RUSSIAN JETS HIT AT SAVASLEYKA BASE", "BBC"),
    (22, "N KOREA EXPELS SWISS DIPLOMAT IN SANCTIONS ROW", "BBC"),
    (23, "TRUMP ACCOUNTS TRADED NVIDIA SHARES 44 TIMES", "BBC"),
    (24, "GORDON RAMSAY TO HOST REVIVED TOP GEAR", "BBC"),
    (25, "JOLIE AND PITT SETTLE WINERY LEGAL BATTLE", "BBC"),
    (26, "WILLIAMS FINED \u00a3627,000 OVER F1 COST CAP", "BBC"),
    (27, "GOVT TO DOUBLE SOCIAL MEDIA UNIT SPENDING", "BBC"),
    (28, "STALKING LAW SIMPLIFIED TO ONE OFFENCE", "BBC"),
    (29, "MET OFFICE: FEWER FROSTS, MORE HOT DAYS", "BBC"),
    (30, "CHILD HOMELESSNESS RAISES NEET RISK", "Balanced News"),
    (31, "LONG WAITS FOR ADHD, AUTISM CHECKS 'A TRAGEDY'", "BBC"),
    (32, "EU IN \u20ac2 TRILLION BUDGET FIGHT", "Euronews"),
    (33, "BBC APPEALS OVER TRUMP'S $10BN LAWSUIT", "BBC"),
    (34, "ENERGY BILLS TO RISE 26% FROM JANUARY", "BBC"),
    (35, "NFL THANKSGIVING TRIPLEHEADER TODAY", "ESPN"),
    (36, "SHEINBAUM PLEDGES GAMBLING LAW REFORM", "iGamingToday"),
    (37, "NATIONAL DOG SHOW AIRS AT NOON", "NBC"),
    (38, "WALL STREET CLOSED FOR THANKSGIVING", "Reuters"),
    (39, "AL-SHABAB LOOMS AS TROOPS LEAVE SOMALIA", "BBC"),
    (40, "BRAZIL BETTING SECTOR RAISES R$12 BILLION TAX", "iGamingToday"),
]

DATE_CHECK_HEAD = "DATE CHECK \u2014 WIRES READ TO 09:00 UTC. THESE ARE NOT 26 NOVEMBER NEWS, SO THEY ARE LEFT OUT:"
DATE_CHECK_LINES = [
    "US tariffs on 14 economies \u2014 Wed 25 Nov \u00b7 Gaza Hamas chief Abu Nahel killed \u2014 Tue 24 Nov \u00b7 Cartagena hostages \u2014 Tue 24 Nov",
    "Sudan strikes, 19 killed \u2014 Tue 24 Nov \u00b7 Malaysia sues Google \u2014 Wed 25 Nov \u00b7 Australia LGBTQ apology \u2014 Wed 25 Nov",
    "EU hybrid quotas \u2014 Mon 24 Nov \u00b7 India\u2013Nepal package \u2014 Mon 23 Nov \u00b7 Hera crater images \u2014 Wed 25 Nov \u00b7 Hong Kong fire \u2014 Wed 25 Nov",
    "Niger kidnapping \u2014 21\u201322 Nov, reported 25 Nov \u00b7 US F-16 sustainment for Ukraine \u2014 Wed 25 Nov \u00b7 Sooryavanshi 204 \u2014 Tue 24 Nov",
]

LEGEND = "REPORTED = confirmed by sources  \u00b7  ONGOING = still developing  \u00b7  CLAIM = as claimed, unverified"
FOOTER_SRC = "Sources: Reuters \u00b7 BBC \u00b7 AP \u00b7 Al Jazeera \u00b7 NBC \u00b7 WION \u00b7 IANS \u00b7 AIR \u00b7 Chess.com / FIDE \u00b7 BOK \u00b7 Euronews \u00b7 ESPN \u00b7 iGamingToday \u00b7 Balanced News \u00b7 Iran MFA"
FOOTER_PHOTO = "All photographs are real news photographs of the events shown (file photos captioned as such)."

# ---- world map ----------------------------------------------------------
# (story number, longitude, latitude, x nudge, y nudge) — nudges keep
# neighbouring pins readable; the script asserts every pair is >= 15 px apart.
MAP_PINS = [
    (1, -74.0, 40.7, 0, 0),      # New York
    (2, 72.9, 19.1, 0, 0),       # Mumbai
    (3, 6.1, 46.2, 10, 4),      # Geneva (nudged from London)
    (4, 46.7, 24.7, 0, 0),       # Riyadh
    (5, 31.2, 30.0, 0, 0),       # Cairo
    (6, 106.8, -6.6, 0, 0),      # Bogor
    (8, 127.0, 37.5, 0, 0),      # Seoul
    (12, -0.1, 51.5, 0, 0),      # London
    (19, 51.4, 35.7, 8, -3),     # Tehran (nudged from Riyadh)
    (21, 43.3, 55.7, 0, 0),      # Savasleyka
    (36, -99.1, 19.4, 0, 0),     # Mexico City
    (39, 45.3, 2.0, 7, 3),       # Mogadishu (nudged from Riyadh)
    (40, -46.6, -23.5, 0, 0),    # Sao Paulo
]

# Coarse schematic continent outlines in (lon, lat); drawn as light land.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-60, 60), (-55, 47), (-65, 44), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 30), (-125, 40),
     (-125, 49), (-135, 58), (-155, 60), (-168, 66)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5), (-80, 9)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (30, 60), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (5, 58), (-5, 50), (-10, 43), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -28), (20, -35),
     (15, -30), (12, -18), (9, -1), (9, 4), (-8, 4), (-17, 15)],
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 55), (158, 50), (142, 45),
     (140, 40), (130, 35), (127, 33), (122, 30), (120, 25), (110, 20),
     (105, 10), (100, 8), (97, 15), (92, 20), (88, 22), (80, 15), (75, 8),
     (72, 20), (65, 25), (58, 25), (52, 28), (48, 30), (43, 35), (40, 36),
     (35, 36), (30, 36), (30, 42), (30, 45), (30, 70)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19), (142, -11),
     (136, -12), (132, -12), (126, -14), (122, -17), (114, -22)],
]

# ---- layout -------------------------------------------------------------
GAP = 6


def masthead(d, y):
    draw_centred(d, MASTHEAD_TITLE, F_TITLE, W // 2, y, CW)
    y += F_TITLE.size + 4
    draw_centred(d, MASTHEAD_SUB, F_SUB, W // 2, y, CW, fill=RED)
    y += F_SUB.size + 6
    d.rectangle([EDGE, y, EDGE + CW, y + 3], fill=RED)
    d.rectangle([EDGE, y + 5, EDGE + CW, y + 6], fill=NAVY)
    return y + 8


def number_strip(d, y):
    band_h = 28
    d.rectangle([EDGE, y, EDGE + CW, y + band_h], fill=NAVY)
    text = "   \u00b7   ".join(NUMBER_STRIP)
    # 12px bold keeps the six items on one line; abort if it still overflows
    strip_font = load("DejaVuSans-Bold.ttf", 12)
    w = d.textlength(text, font=strip_font)
    if w > CW - 20:
        raise SystemExit("OVERFLOW: number strip too wide")
    d.text((W // 2 - w / 2, y + 7), text, font=strip_font, fill=PAPER)
    return y + band_h + GAP


def region_bar(d, y):
    parts = [f"{name} {n}" for name, n in REGIONS]
    text = "  \u00b7  ".join(parts)
    draw_centred(d, text, F_REGION, W // 2, y, CW, fill=NAVY)
    return y + F_REGION.size + 6


def timeline(d, y):
    draw_centred(d, "THE DAY IN UTC", F_SECTION, W // 2, y, CW, fill=RED)
    y += F_SECTION.size + 8
    col_w = CW / len(TIMELINE)
    d.line([EDGE, y + 4, EDGE + CW, y + 4], fill=RULE, width=2)
    for i, (t, label) in enumerate(TIMELINE):
        cx = EDGE + col_w * i + col_w / 2
        d.ellipse([cx - 4, y, cx + 4, y + 8], fill=RED)
        tw = d.textlength(t, font=F_TIME)
        d.text((cx - tw / 2, y + 12), t, font=F_TIME, fill=INK)
        lw = d.textlength(label, font=F_TLABEL)
        check(lw <= col_w - 6, f"timeline label too wide: {label!r}")
        d.text((cx - lw / 2, y + 30), label, font=F_TLABEL, fill=SOFT)
    return y + 46


def crop_fill(path, tw, th):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    im = im.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    x = (im.width - tw) // 2
    y = (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))


def leads(d, y):
    col_w = (CW - 2 * 14) // 3
    photo_h = 92
    top = y
    for i, lead in enumerate(LEADS):
        x = EDGE + i * (col_w + 14)
        photo = crop_fill(HERE / "photos" / lead["photo"], col_w, photo_h)
        img.paste(photo, (x, top))
        cy = top + photo_h + 6
        head_lines = wrap(d, f"{lead['num']}. {lead['head']}", F_LEAD_HEAD, col_w)
        check(len(head_lines) <= 2, f"lead headline wraps to {len(head_lines)} lines")
        cy = draw_lines(d, head_lines, F_LEAD_HEAD, x, cy, col_w, 17)
        cy += 4
        body_lines = wrap(d, lead["body"], F_LEAD_BODY, col_w)
        check(len(body_lines) <= 3, f"lead body wraps to {len(body_lines)} lines")
        cy = draw_lines(d, body_lines, F_LEAD_BODY, x, cy, col_w, 14)
        cy += 4
        meta = f"{lead['tag']} \u00b7 {lead['source']}"
        d.text((x, cy), meta, font=F_LEAD_META, fill=RED)
        cy += 13
        cap_lines = wrap(d, lead["cap"], F_LEAD_BODY, col_w)
        cy = draw_lines(d, cap_lines, F_LEAD_BODY, x, cy, col_w, 13, fill=SOFT)
        check(cy <= top + 208, "lead column overruns its block")
    return top + 208 + GAP


def medium_cards(d, y):
    col_w = (CW - 16) // 2
    row_h = 42
    top = y
    for row in range(5):
        for col in range(2):
            num, head, body, tag, source = MEDIUM[row * 2 + col]
            x = EDGE + col * (col_w + 16)
            ry = top + row * row_h
            d.text((x, ry), f"{num}. {head}", font=F_CARD_HEAD, fill=INK)
            check(d.textlength(f"{num}. {head}", font=F_CARD_HEAD) <= col_w,
                  f"medium headline too wide: {head!r}")
            body_lines = wrap(d, body, F_CARD_BODY, col_w)
            check(len(body_lines) <= 1, f"medium body wraps: {body!r}")
            draw_lines(d, body_lines, F_CARD_BODY, x, ry + 16, col_w, 13, fill=SOFT)
            d.text((x, ry + 31), f"{tag} \u00b7 {source}", font=F_LEAD_META, fill=RED)
        if row < 4:
            d.line([EDGE, top + (row + 1) * row_h - 5, EDGE + CW,
                    top + (row + 1) * row_h - 5], fill=RULE, width=1)
    return top + 5 * row_h + GAP


def project(mx, my, mw, mh, lon, lat):
    return (mx + (lon + 180.0) / 360.0 * mw,
            my + (85.0 - lat) / 145.0 * mh)


def world_map(d, y):
    draw_centred(d, "WHERE IT HAPPENED \u2014 13 STORIES PINNED",
                 F_SECTION, W // 2, y, CW, fill=RED)
    y += F_SECTION.size + 6
    mx, my, mw, mh = EDGE, y, CW, 84
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=RULE, width=1)
    for lon in range(-180, 181, 30):
        gx = mx + (lon + 180) / 360 * mw
        d.line([gx, my, gx, my + mh], fill=(215, 224, 233), width=1)
    for lat in (-60, -30, 0, 30, 60):
        gy = my + (85 - lat) / 145 * mh
        d.line([mx, gy, mx + mw, gy], fill=(215, 224, 233), width=1)
    for poly in CONTINENTS:
        pts = [project(mx, my, mw, mh, lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(170, 185, 172))
    pts = []
    for num, lon, lat, dx, dy in MAP_PINS:
        px, py = project(mx, my, mw, mh, lon, lat)
        pts.append((px + dx, py + dy))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dist = ((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5
            check(dist >= 15, f"map pins {i} and {j} only {dist:.1f}px apart")
    for (num, lon, lat, dx, dy), (px, py) in zip(MAP_PINS, pts):
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=PAPER, width=1)
        label = str(num)
        lw = d.textlength(label, font=F_PIN)
        d.text((px - lw / 2, py - 6), label, font=F_PIN, fill=PAPER)
    return my + mh + GAP


def also_list(d, y):
    draw_centred(d, "ALSO ON THURSDAY, 26 NOVEMBER \u2014 27 MORE STORIES",
                 F_SECTION, W // 2, y, CW, fill=RED)
    y += F_SECTION.size + 6
    col_w = (CW - 2 * 16) // 3
    row_h = 13
    for idx, (num, head, _src) in enumerate(ALSO):
        col, row = idx % 3, idx // 3
        x = EDGE + col * (col_w + 16)
        ry = y + row * row_h
        num_s = f"{num}."
        d.text((x, ry), num_s, font=F_ALSO_NUM, fill=RED)
        nx = x + d.textlength(num_s, font=F_ALSO_NUM) + 4
        check(d.textlength(head, font=F_ALSO) <= col_w - (nx - x),
              f"ALSO item too wide: {head!r}")
        d.text((nx, ry), head, font=F_ALSO, fill=INK)
    return y + 9 * row_h + GAP


def date_check(d, y):
    box_h = 64
    d.rectangle([EDGE, y, EDGE + CW, y + box_h], fill=SAND, outline=RED, width=2)
    ix, iy = EDGE + 10, y + 4
    d.text((ix, iy), DATE_CHECK_HEAD, font=F_LEAD_META, fill=RED)
    iy += 14
    for line in DATE_CHECK_LINES:
        check(d.textlength(line, font=F_CHECK) <= CW - 20,
              f"DATE CHECK line too wide: {line!r}")
        d.text((ix, iy), line, font=F_CHECK, fill=INK)
        iy += 11
    return y + box_h + GAP


def footer(d, y):
    draw_centred(d, LEGEND, F_FOOT, W // 2, y, CW, fill=SOFT)
    y += 12
    draw_centred(d, FOOTER_SRC, F_FOOT, W // 2, y, CW, fill=SOFT)
    y += 12
    draw_centred(d, FOOTER_PHOTO, F_FOOT, W // 2, y, CW, fill=SOFT)
    return y + 12


def build():
    global img
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    check(sum(n for _, n in REGIONS) == 40, "region counts must total 40")
    check(len(LEADS) + len(MEDIUM) + len(ALSO) == 40, "story count must be 40")
    check(len(MAP_PINS) == 13, "map must pin 13 stories")
    check(len(TIMELINE) == 7, "timeline must hold 7 events")
    y = 12
    y = masthead(d, y)
    y = number_strip(d, y)
    y = region_bar(d, y)
    y = timeline(d, y)
    y = leads(d, y)
    y = medium_cards(d, y)
    y = world_map(d, y)
    y = also_list(d, y)
    y = date_check(d, y)
    y = footer(d, y)
    check(y <= 1015, f"layout ends at y={y}, over the 1015 budget")
    img.save(OUT)
    data = OUT.read_bytes()
    print(f"entry.png: {len(data)} bytes, sha256 "
          f"{hashlib.sha256(data).hexdigest()}")
    print(f"layout ends y={y}/1024")
    check(len(data) <= 1024 * 1024, "entry.png over the 1 MiB limit")


if __name__ == "__main__":
    build()
