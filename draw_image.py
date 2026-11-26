#!/usr/bin/env python3
"""Draw the news-image entry for Thursday 26 November 2026.

One 1024x1024 PNG front page: 40 dated stories, 7 regions, real news
photos on the three lead cards. The script MEASURES every string and
ABORTS on any overflow instead of truncating. Deterministic: identical
bytes on every run (fixed fonts, no timestamps, no randomness).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
PHOTOS = HERE / "photos"

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996

# --- palette ---
INK = (18, 24, 38)
NAVY = (16, 38, 76)
NAVY_DK = (10, 26, 54)
RED = (178, 34, 34)
GOLD = (197, 148, 44)
PAPER = (250, 248, 243)
CARD = (255, 255, 255)
LINE = (178, 182, 194)
SEA = (216, 229, 241)
LAND = (96, 124, 164)
LAND_EDGE = (70, 96, 138)
MUTED = (88, 94, 110)
GREEN = (28, 110, 66)

FDIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FDIR}/{name}", size)


TITLE = font("DejaVuSerif-Bold.ttf", 32)
SUB = font("DejaVuSans-Bold.ttf", 13)
NUM_BIG = font("DejaVuSans-Bold.ttf", 24)
NUM_LBL = font("DejaVuSans.ttf", 9)
REG_B = font("DejaVuSans-Bold.ttf", 11)
TIME_B = font("DejaVuSans-Bold.ttf", 10)
TIME = font("DejaVuSans.ttf", 10)
LEAD_H = font("DejaVuSans-Bold.ttf", 14)
LEAD_B = font("DejaVuSans.ttf", 11)
TAG_B = font("DejaVuSans-Bold.ttf", 9)
CAP = font("DejaVuSans.ttf", 9)
MED_H = font("DejaVuSans-Bold.ttf", 11)
MED_B = font("DejaVuSans.ttf", 10)
ALSO_F = font("DejaVuSans.ttf", 10)
ALSO_B = font("DejaVuSans-Bold.ttf", 10)
SEC_H = font("DejaVuSans-Bold.ttf", 12)
DC_F = font("DejaVuSans.ttf", 10)
FOOT = font("DejaVuSans.ttf", 9)
FOOT_B = font("DejaVuSans-Bold.ttf", 9)
PIN_F = font("DejaVuSans-Bold.ttf", 9)


class Overflow(Exception):
    pass


def tw(d, s, f):
    return d.textlength(s, font=f)


def must_fit(d, s, f, max_w, what):
    if tw(d, s, f) > max_w:
        raise Overflow(f"{what}: {s!r} is {tw(d, s, f):.0f}px, max {max_w}px")


def wrap(d, s, f, max_w, what, max_lines=None):
    """Greedy wrap; raises if any single word cannot fit or too many lines."""
    lines, cur = [], ""
    for w_ in s.split():
        trial = f"{cur} {w_}".strip()
        if tw(d, trial, f) <= max_w:
            cur = trial
        else:
            if not cur:
                raise Overflow(f"{what}: word {w_!r} too wide")
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        raise Overflow(f"{what}: {len(lines)} lines, max {max_lines}: {s!r}")
    return lines


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


# --- content ---
REGIONS = [
    ("EUROPE", 14), ("MIDDLE EAST", 9), ("NORTH AMERICA", 6),
    ("ASIA-PACIFIC", 5), ("AFRICA", 2), ("LATIN AMERICA", 2),
    ("SCIENCE & CULTURE", 2),
]
TOTAL = 40
assert sum(c for _, c in REGIONS) == TOTAL

NUMBERS = [
    ("40", "STORIES"),
    ("7", "REGIONS"),
    ("100th", "MACY'S PARADE"),
    ("18", "YEARS SINCE 26/11"),
    ("31", "KILLED IN CAIRO"),
    ("1M", "SATELLITES APPROVED"),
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
    dict(n=1, photo="macys.jpg", tag="REPORTED", src="NBC / AP",
         head="MACY'S 100TH THANKSGIVING PARADE POSTPONED",
         body=("First postponement in 100 years: 60 mph gusts and heavy rain "
               "force the parade to Saturday; NBC airs the 2025 parade instead."),
         cap="PHOTO: Macy's parade balloons being inflated (file photo)"),
    dict(n=2, photo="taj.jpg", tag="REPORTED", src="IANS / AIR",
         head="INDIA MARKS 18 YEARS SINCE 26/11 MUMBAI ATTACKS",
         body=("Tributes at the Gateway of India and CSMT for the 166 killed "
               "in 2008; Jaishankar vows zero tolerance for terror."),
         cap="PHOTO: Taj Palace Hotel and Gateway of India, Mumbai (file photo)"),
    dict(n=3, photo="gukesh.jpg", tag="ONGOING", src="Chess.com / FIDE",
         head="GUKESH MEETS SINDAROV IN GAME 3 OF WORLD TITLE",
         body=("Match tied 1\u20131 after two draws; Game 3 starts 15:00 CET "
               "in Geneva, first to 7.5 points for the $2.5m prize."),
         cap="PHOTO: Gukesh at the board, Tata Steel 2024 (file photo)"),
]

MEDIUM = [
    (4, "MIDDLE EAST", "MISSILES OVER RIYADH INTERCEPTED",
     "Two missiles toward Riyadh shot down overnight; Jizan port hit.",
     "ONGOING", "Reuters"),
    (5, "AFRICA", "CAIRO TANKER FIRE KILLS 31",
     "Toll confirmed: 31 dead, 21 hurt in a tanker crash on the Ring Road.",
     "REPORTED", "BBC"),
    (6, "ASIA-PACIFIC", "BOGOR MINE: 13 DEAD, 13 STILL TRAPPED",
     "13 miners still trapped 100 m down; 11 escaped, search resumes.",
     "REPORTED", "Reuters"),
    (7, "NORTH AMERICA", "NOR'EASTER BATTERS EAST COAST",
     "NY and NJ declare emergencies; gusts to 70 mph and coastal flooding.",
     "REPORTED", "AP"),
    (8, "ASIA-PACIFIC", "BANK OF KOREA LIFTS RATE TO 3.25%",
     "Third hike of 2026, 5\u20132 vote; 2027 growth forecast up to 4.1%.",
     "REPORTED", "BOK"),
    (9, "ASIA-PACIFIC", "ASIAN STOCKS REBOUND",
     "Taiex +3.1%, Nikkei +1.5% as tech recovers; Wall St shut for the holiday.",
     "REPORTED", "AP"),
    (10, "MIDDLE EAST", "JUDGES URGE DROPPING TOP NETANYAHU CHARGES",
     "Judges recommend dropping the most serious charges in the trial.",
     "REPORTED", "BBC"),
    (11, "EUROPE", "UK-EU TREATIES CARRY 10-YEAR BREAK CLAUSE",
     "Treaties carry a 10-year termination clause, the government says.",
     "REPORTED", "BBC"),
    (12, "EUROPE", "POUNDLAND COLLAPSES, 11,000 JOBS AT RISK",
     "Retail chain falls into administration; rescue talks continue.",
     "REPORTED", "BBC"),
    (13, "EUROPE", "DURAN DURAN'S ANDY TAYLOR DIES AT 65",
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
assert len(ALSO) == 27 and len(MEDIUM) == 10 and len(LEADS) == 3
assert 3 + 10 + 27 == TOTAL

DATE_CHECK = [
    "US tariffs on 14 economies \u2014 Wed 25 Nov  \u00b7  Gaza Hamas chief Abu Nahel killed \u2014 Tue 24 Nov  \u00b7  Cartagena hostages \u2014 Tue 24 Nov",
    "Sudan strikes, 19 killed \u2014 Tue 24 Nov  \u00b7  Malaysia sues Google \u2014 Wed 25 Nov  \u00b7  Australia LGBTQ apology \u2014 Wed 25 Nov",
    "EU hybrid quotas \u2014 Mon 24 Nov  \u00b7  India\u2013Nepal package \u2014 Mon 23 Nov  \u00b7  Hera crater images \u2014 Wed 25 Nov  \u00b7  Hong Kong fire \u2014 Wed 25 Nov",
    "Niger kidnapping \u2014 21\u201322 Nov, reported 25 Nov  \u00b7  US F-16 sustainment for Ukraine \u2014 Wed 25 Nov  \u00b7  Sooryavanshi 204 \u2014 Tue 24 Nov",
]

# map pins: story number -> (lon, lat, label)
PINS = [
    (1, -74.0, 40.7, "New York"), (2, 72.8, 18.9, "Mumbai"),
    (3, 6.14, 46.2, "Geneva"), (4, 46.7, 24.7, "Riyadh"),
    (5, 31.2, 30.0, "Cairo"), (6, 106.8, -6.6, "Bogor"),
    (8, 127.0, 37.5, "Seoul"), (12, 0.0, 51.5, "London"),
    (19, 51.4, 35.7, "Tehran"), (21, 43.5, 55.5, "Savasleyka"),
    (36, -99.1, 19.4, "Mexico City"), (39, 45.3, 2.0, "Mogadishu"),
    (40, -46.6, -23.5, "S\u00e3o Paulo"),
]

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-90, 20), (-105, 20),
     (-115, 30), (-125, 40), (-150, 60), (-168, 66)],
    # South America
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -40), (-70, -52), (-73, -40), (-80, -20), (-80, 10)],
    # Europe
    [(-10, 36), (-9, 43), (0, 46), (-2, 50), (5, 53), (8, 57), (18, 56),
     (21, 60), (30, 70), (40, 68), (30, 60), (25, 55), (20, 45), (12, 44),
     (3, 42), (-10, 36)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -25), (12, -5), (9, 4), (-8, 5), (-17, 15)],
    # Asia
    [(40, 68), (60, 70), (80, 73), (110, 75), (140, 72), (160, 70),
     (178, 65), (160, 60), (140, 45), (130, 40), (122, 30), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 22),
     (60, 25), (50, 28), (45, 30), (40, 36), (40, 68)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (135, -12), (130, -13),
     (122, -14), (113, -22)],
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 6

    # --- masthead ---
    title = "THE WORLD IN ONE DAY"
    must_fit(d, title, TITLE, CW, "masthead title")
    d.text(((W - tw(d, title, TITLE)) / 2, y), title, font=TITLE, fill=NAVY_DK)
    y += 40
    sub = "THURSDAY, 26 NOVEMBER 2026  \u00b7  40 STORIES  \u00b7  7 REGIONS  \u00b7  EVERY ONE DATED"
    must_fit(d, sub, SUB, CW, "masthead subline")
    d.text(((W - tw(d, sub, SUB)) / 2, y), sub, font=SUB, fill=RED)
    y += 22
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=NAVY, width=2)
    y += 6

    # --- number strip: 6 boxes ---
    nbox_w = (CW - 5 * 6) // 6
    top = y
    for i, (num, lbl) in enumerate(NUMBERS):
        x0 = MARGIN + i * (nbox_w + 6)
        rect(d, (x0, top, x0 + nbox_w, top + 42), fill=CARD, outline=LINE)
        must_fit(d, num, NUM_BIG, nbox_w - 8, f"number {num}")
        must_fit(d, lbl, NUM_LBL, nbox_w - 8, f"number label {lbl}")
        d.text(((x0 + x0 + nbox_w - tw(d, num, NUM_BIG)) / 2, top + 2),
               num, font=NUM_BIG, fill=NAVY_DK)
        d.text(((x0 + x0 + nbox_w - tw(d, lbl, NUM_LBL)) / 2, top + 28),
               lbl, font=NUM_LBL, fill=MUTED)
    y = top + 48

    # --- region bar ---
    parts = [f"{name} {n}" for name, n in REGIONS]
    reg = "   \u00b7   ".join(parts)
    must_fit(d, reg, REG_B, CW, "region bar")
    d.text(((W - tw(d, reg, REG_B)) / 2, y), reg, font=REG_B, fill=NAVY)
    y += 20
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=LINE, width=1)
    y += 5

    # --- UTC timeline strip ---
    t_h = 20
    rect(d, (MARGIN, y, W - MARGIN, y + t_h), fill=NAVY)
    tx = MARGIN + 8
    for t, ev in TIMELINE:
        wseg = tw(d, t + "  ", TIME_B) + tw(d, ev, TIME)
        if tx + wseg > W - MARGIN - 4:
            raise Overflow(f"timeline overflows at {t}  {ev}")
        d.text((tx, y + 4), t, font=TIME_B, fill=GOLD)
        d.text((tx + tw(d, t + "  ", TIME_B), y + 4), ev, font=TIME, fill=(255, 255, 255))
        tx += wseg + 14
        if (t, ev) != TIMELINE[-1]:
            d.text((tx - 8, y + 4), "\u00b7", font=TIME, fill=GOLD)
    y += t_h + 6

    # --- lead cards ---
    lead_w = (CW - 2 * 8) // 3
    lead_h = 222
    lead_top = y
    for i, L in enumerate(LEADS):
        x0 = MARGIN + i * (lead_w + 8)
        rect(d, (x0, lead_top, x0 + lead_w, lead_top + lead_h),
             fill=CARD, outline=LINE)
        photo = Image.open(PHOTOS / L["photo"]).convert("RGB")
        pw, ph = lead_w, 112
        # center-crop to the photo box aspect
        iw, ih = photo.size
        scale = max(pw / iw, ph / ih)
        nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
        photo = photo.resize((nw, nh), Image.LANCZOS)
        ox, oy = (nw - pw) // 2, (nh - ph) // 2
        img.paste(photo.crop((ox, oy, ox + pw, oy + ph)), (x0, lead_top))
        # number badge on the photo
        bx, by = x0 + 6, lead_top + 6
        d.ellipse([bx, by, bx + 24, by + 24], fill=RED, outline=(255, 255, 255), width=2)
        num_s = str(L["n"])
        d.text((bx + (24 - tw(d, num_s, TAG_B)) / 2, by + 6), num_s,
               font=TAG_B, fill=(255, 255, 255))
        ty = lead_top + ph + 6
        head_lines = wrap(d, L["head"], LEAD_H, lead_w - 12, f"lead {L['n']} head", 2)
        for ln in head_lines:
            d.text((x0 + 6, ty), ln, font=LEAD_H, fill=INK)
            ty += 17
        body_lines = wrap(d, L["body"], LEAD_B, lead_w - 12, f"lead {L['n']} body", 3)
        for ln in body_lines:
            d.text((x0 + 6, ty), ln, font=LEAD_B, fill=INK)
            ty += 14
        tag_src = f"{L['tag']}  \u00b7  {L['src']}"
        must_fit(d, tag_src, TAG_B, lead_w - 12, f"lead {L['n']} tag")
        d.text((x0 + 6, lead_top + lead_h - 28), tag_src, font=TAG_B,
               fill=RED if L["tag"] == "CLAIM" else GREEN)
        cap = L["cap"]
        must_fit(d, cap, CAP, lead_w - 12, f"lead {L['n']} caption")
        d.text((x0 + 6, lead_top + lead_h - 15), cap, font=CAP, fill=MUTED)
    y = lead_top + lead_h + 6

    # --- medium cards #4-13: 2 columns x 5 rows ---
    med_top = y
    med_w = (CW - 8) // 2
    med_h = 32
    for idx, (n, region, head, body, tag, src) in enumerate(MEDIUM):
        col, row = idx % 2, idx // 2
        x0 = MARGIN + col * (med_w + 8)
        y0 = med_top + row * med_h
        rect(d, (x0, y0, x0 + med_w, y0 + med_h - 3), fill=CARD, outline=LINE)
        hline = f"{n}. {head}"
        must_fit(d, hline, MED_H, med_w - 10, f"medium {n} headline")
        d.text((x0 + 5, y0 + 2), hline, font=MED_H, fill=INK)
        bline = f"{body}  [{tag} \u00b7 {src}]"
        must_fit(d, bline, MED_B, med_w - 10, f"medium {n} body")
        d.text((x0 + 5, y0 + 17), bline, font=MED_B, fill=MUTED)
    y = med_top + 5 * med_h + 4

    # --- world map with numbered pins ---
    map_top = y
    map_h = 142
    rect(d, (MARGIN, map_top, W - MARGIN, map_top + map_h), fill=SEA, outline=LINE)
    mh = "WHERE IT HAPPENED \u2014 13 STORIES PINNED"
    must_fit(d, mh, SEC_H, CW - 16, "map heading")
    d.text((MARGIN + 8, map_top + 3), mh, font=SEC_H, fill=NAVY_DK)
    mx0, my0 = MARGIN, map_top + 20
    mw, mhgt = CW, map_h - 20

    def project(lon, lat):
        x = mx0 + (lon + 170.0) / 360.0 * mw
        yy = my0 + (75.0 - lat) / 130.0 * mhgt
        return x, yy

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pin_xy = []
    for n, lon, lat, _lbl in PINS:
        px, py = project(lon, lat)
        pin_xy.append((n, px, py))
    for i in range(len(pin_xy)):
        for j in range(i + 1, len(pin_xy)):
            dx = pin_xy[i][1] - pin_xy[j][1]
            dy = pin_xy[i][2] - pin_xy[j][2]
            if (dx * dx + dy * dy) ** 0.5 < 15:
                raise Overflow(
                    f"map pins {pin_xy[i][0]} and {pin_xy[j][0]} only "
                    f"{(dx * dx + dy * dy) ** 0.5:.0f}px apart")
    for n, px, py in pin_xy:
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        ns = str(n)
        d.text((px - tw(d, ns, PIN_F) / 2, py - 6), ns, font=PIN_F,
               fill=(255, 255, 255))
    y = map_top + map_h + 6

    # --- ALSO list #14-40: two columns ---
    also_top = y
    ah = "ALSO ON THURSDAY, 26 NOVEMBER \u2014 27 MORE STORIES"
    must_fit(d, ah, SEC_H, CW, "also heading")
    d.text((MARGIN, also_top), ah, font=SEC_H, fill=NAVY_DK)
    y = also_top + 17
    col_w = (CW - 16) // 2
    row_h = 12
    left, right = ALSO[:14], ALSO[14:]
    for ci, col in enumerate((left, right)):
        x0 = MARGIN + ci * (col_w + 16)
        for ri, (n, head, src) in enumerate(col):
            line = f"{n}. {head} \u2014 {src}"
            must_fit(d, line, ALSO_F, col_w, f"also {n}")
            d.text((x0, y + ri * row_h), line, font=ALSO_F, fill=INK)
    y = y + 14 * row_h + 4

    # --- DATE CHECK box ---
    dc_top = y
    dc_h = 20 + 4 * 12 + 6
    rect(d, (MARGIN, dc_top, W - MARGIN, dc_top + dc_h), fill=(255, 244, 224),
         outline=GOLD, width=1)
    dch = "DATE CHECK \u2014 WIRES READ TO 09:00 UTC. THESE ARE NOT 26 NOVEMBER NEWS, SO THEY ARE LEFT OUT:"
    must_fit(d, dch, TAG_B, CW - 16, "date check heading")
    d.text((MARGIN + 8, dc_top + 4), dch, font=TAG_B, fill=NAVY_DK)
    for i, line in enumerate(DATE_CHECK):
        must_fit(d, line, DC_F, CW - 16, f"date check line {i}")
        d.text((MARGIN + 8, dc_top + 20 + i * 12), line, font=DC_F, fill=INK)
    y = dc_top + dc_h + 5

    # --- tag legend + footer ---
    legend = "REPORTED = confirmed by sources   \u00b7   ONGOING = still developing   \u00b7   CLAIM = as claimed, unverified"
    must_fit(d, legend, FOOT_B, CW, "legend")
    d.text(((W - tw(d, legend, FOOT_B)) / 2, y), legend, font=FOOT_B, fill=NAVY)
    y += 14
    foot1 = ("Sources: Reuters, AP, BBC, Al Jazeera, WION, IANS, Chess.com, FIDE, Euronews, NBC, ESPN, iGamingToday "
             "\u2014 all events Thursday, 26 November 2026.")
    must_fit(d, foot1, FOOT, CW, "footer sources")
    d.text(((W - tw(d, foot1, FOOT)) / 2, y), foot1, font=FOOT, fill=MUTED)
    y += 12
    foot2 = "All photographs are real news photographs of the events shown (file photos captioned as such)."
    must_fit(d, foot2, FOOT_B, CW, "footer photos")
    d.text(((W - tw(d, foot2, FOOT_B)) / 2, y), foot2, font=FOOT_B, fill=MUTED)
    y += 12

    if y > H:
        raise Overflow(f"layout ends at y={y}, over 1024px")
    print(f"layout ends at y={y} of {H}")
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    try:
        main()
    except Overflow as e:
        print(f"OVERFLOW: {e}", file=sys.stderr)
        sys.exit(1)
