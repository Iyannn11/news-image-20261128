#!/usr/bin/env python3
"""Render the News 28 entry image (1024x1024 PNG) with Pillow.

Fresh build for news-image-20261128. All 30 stories come from SOURCES.md
(verified first-reported Sat 28 Nov 2026 UTC; no Israel/Gaza; Spain framed
as eve-of-election). Renders entry.png next to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

W, H = 1024, 1024
BG = (242, 245, 249)
NAVY = (11, 36, 71)
NAVY_LIGHT = (19, 52, 96)
GOLD = (232, 184, 75)
INK = (17, 24, 39)
MUTED = (90, 100, 116)
CARD = (255, 255, 255)
WHITE = (255, 255, 255)

CAT_COLORS = {
    "WORLD": (29, 78, 216),
    "MARKETS": (21, 128, 61),
    "TECH": (124, 58, 237),
    "SCIENCE": (14, 116, 144),
    "HEALTH": (190, 18, 60),
    "SPORT": (194, 65, 12),
    "CULTURE": (190, 24, 93),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, sizes, max_w, max_lines, bold=True):
    """Pick the largest size from `sizes` whose wrap fits in max_lines.

    Returns (lines, font). Truncates with an ellipsis only as a last resort
    and flags it via the returned `truncated` boolean.
    """
    path = SANS_BOLD if bold else SANS
    for size in sizes:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return lines, fnt, False
    fnt = font(path, sizes[-1])
    lines = wrap(draw, text, fnt, max_w)
    while len(lines) > max_lines:
        lines = lines[:-1]
    if lines:
        last = lines[-1]
        while draw.textlength(last + "…", font=fnt) > max_w and len(last) > 1:
            last = last[:-1]
        lines[-1] = last + "…"
    return lines, fnt, True


# ---------------------------------------------------------------- stories
# (headline, detail, category). Order: heroes first, then the 28 grid cards
# in category order WORLD, MARKETS, TECH/SCIENCE/HEALTH, SPORT, CULTURE.
HEROES = [
    ("TAIWAN VOTES", "WORLD",
     "Taiwan votes: KMT holds Taipei",
     "Chiang Wan-an re-elected 53.7%; nuclear referendum passes, 62% yes"),
    ("SPAIN · VOTES SUNDAY", "WORLD",
     "Spain heads to snap election",
     "Right leads polls; PP and Vox could oust Sánchez on Sunday"),
]

GRID = [
    ("WORLD", "Blast beside Afghan school kills 10",
     "110 wounded in Kunar, Asadabad"),
    ("WORLD", "Myanmar strikes kill dozens",
     "About 20 dead at a wedding venue"),
    ("WORLD", "Houthis and Saudis trade attacks",
     "Riyadh intercepts missile; 11 killed in Yemen"),
    ("WORLD", "Russia says it downed 1,246 drones",
     "Nine killed in Ukraine overnight"),
    ("WORLD", "Uganda starts first mRNA Ebola trial",
     "Africa's first trial of its kind"),
    ("WORLD", "Labor loses Victoria after 12 years",
     "Jess Wilson, 36, to become premier"),
    ("WORLD", "Peru helicopter crash kills eight",
     "Pilot sole survivor in VRAEM"),
    ("WORLD", "El Niño floods hit Peru and Ecuador",
     "34 dead in Ecuador; 47,000 affected"),
    ("WORLD", "Eight bodies found on migrant boat",
     "Off Canary Islands; six in serious condition"),
    ("WORLD", "Costa Rica bars UN rapporteur",
     "Albanese refused entry; UN chief objects"),
    ("MARKETS", "Markets rebound as AI fears ease",
     "S&P +1.6%, Nasdaq +2.31%, Shanghai +3.73%"),
    ("MARKETS", "Oil near $91 on Houthi attacks",
     "Brent $90.84 as Iran blockade bites"),
    ("MARKETS", "Crypto slides: Bitcoin $59,643",
     "BTC −3.5%, Ethereum −4.6%"),
    ("MARKETS", "Nvidia chips found on Chinese site",
     "Shares dip 2.6% to $145.39"),
    ("MARKETS", "Brands shift $254m orders to India",
     "From Bangladesh; Zara, H&M, M&S cited"),
    ("MARKETS", "Poland defends $300m Palantir deal",
     "Military-AI contract under fire"),
    ("TECH", "Pentagon denies Air Force cloud hack",
     "Reuters, NBC reported breach; denial follows"),
    ("TECH", "North Korean hackers launder $6.3bn",
     "Crypto haul washed, report says"),
    ("SCIENCE", "NASA probes photograph Earth",
     "Escapade en route to Mars"),
    ("TECH", "South Korea breaks ground on AI hub",
     "Major data centre in Gangwon"),
    ("HEALTH", "Millions of wives unprotected",
     "South Asia study on marital rape laws"),
    ("SPORT", "Palmeiras win 4th Libertadores",
     "Fourth title in São Paulo"),
    ("SPORT", "Malinin sets short-program record",
     "World record in Tokyo"),
    ("SPORT", "Russell takes Qatar GP pole",
     "Pole at Lusail for Sunday's race"),
    ("SPORT", "Alavés stun Real Madrid 2-1",
     "La Liga upset in Vitoria-Gasteiz"),
    ("SPORT", "Shiffrin second on Killington return",
     "World Cup comeback, alpine skiing"),
    ("CULTURE", "Macy's parade two days late",
     "Storms pushed Thanksgiving parade to Saturday"),
    ("CULTURE", "Soul Train honours Tyla, Chaka Khan",
     "Awards night in Chicago"),
]

# ---------------------------------------------------------------- drawing

def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


def draw_ballot_box(draw, x, y, s, color):
    """Simple ballot-box icon: box + slot + ballot slip."""
    draw.rectangle([x, y + s * 0.35, x + s, y + s], outline=color, width=3)
    draw.line([x + s * 0.2, y + s * 0.35, x + s * 0.8, y + s * 0.35],
              fill=color, width=3)
    # ballot slip going into the slot
    draw.polygon([(x + s * 0.35, y), (x + s * 0.62, y),
                  (x + s * 0.55, y + s * 0.42), (x + s * 0.28, y + s * 0.42)],
                 fill=color)
    # check mark on the box
    draw.line([x + s * 0.3, y + s * 0.68, x + s * 0.45, y + s * 0.82,
               x + s * 0.72, y + s * 0.52], fill=color, width=3)


def draw_flag(draw, x, y, s, color):
    """Simple flag icon: pole + waving flag."""
    draw.line([x, y, x, y + s], fill=color, width=3)
    draw.polygon([(x + 3, y), (x + s, y + s * 0.12), (x + s * 0.78, y + s * 0.32),
                  (x + s, y + s * 0.5), (x + 3, y + s * 0.42)], fill=color)


def draw_header(draw):
    draw.rectangle([0, 0, W, 104], fill=NAVY)
    draw.rectangle([0, 104, W, 108], fill=GOLD)
    title = font(SANS_BOLD, 40)
    draw.text((28, 14), "THE WORLD IN ONE DAY", font=title, fill=WHITE)
    sub = font(SANS_BOLD, 21)
    draw.text((28, 62), "SATURDAY 28 NOVEMBER 2026", font=sub, fill=GOLD)
    badge = font(SANS_BOLD, 20)
    label = "30 STORIES"
    bw = draw.textlength(label, font=badge) + 28
    bx0 = W - 28 - bw
    rounded(draw, [bx0, 30, bx0 + bw, 74], 22, outline=GOLD, width=2)
    draw.text((bx0 + 14, 40), label, font=badge, fill=GOLD)


def draw_hero(draw, x, y, w, h, kicker, cat, headline, detail, icon):
    rounded(draw, [x, y, x + w, y + h], 10, fill=CARD)
    color = CAT_COLORS[cat]
    # top accent bar
    draw.rounded_rectangle([x, y, x + w, y + 8], radius=4, fill=color)
    draw.rectangle([x, y + 4, x + w, y + 8], fill=color)
    # icon top-right
    if icon == "ballot":
        draw_ballot_box(draw, x + w - 62, y + 22, 40, color)
    else:
        draw_flag(draw, x + w - 62, y + 22, 40, color)
    # kicker
    kf = font(SANS_BOLD, 13)
    draw.text((x + 18, y + 22), kicker, font=kf, fill=color)
    # headline, up to 3 lines
    lines, hf, trunc = fit_text(draw, headline, [26, 24, 22], w - 36, 3)
    ty = y + 48
    for ln in lines:
        draw.text((x + 18, ty), ln, font=hf, fill=INK)
        ty += hf.size + 4
    # detail, up to 2 lines
    dlines, df, dtrunc = fit_text(draw, detail, [14, 13], w - 36, 2,
                                  bold=False)
    ty += 4
    for ln in dlines:
        draw.text((x + 18, ty), ln, font=df, fill=MUTED)
        ty += df.size + 4
    if trunc or dtrunc:
        print("WARNING truncated hero:", headline)


def draw_grid_card(draw, x, y, w, h, cat, headline, detail):
    color = CAT_COLORS[cat]
    rounded(draw, [x, y, x + w, y + h], 8, fill=CARD)
    # left spine
    draw.rounded_rectangle([x, y, x + 6, y + h], radius=3, fill=color)
    draw.rectangle([x + 3, y, x + 6, y + h], fill=color)
    tx = x + 16
    tw = w - 26
    # category label
    lf = font(SANS_BOLD, 10)
    draw.text((tx, y + 8), cat, font=lf, fill=color)
    # headline, up to 2 lines
    lines, hf, trunc = fit_text(draw, headline, [13, 12], tw, 2)
    ty = y + 24
    for ln in lines:
        draw.text((tx, ty), ln, font=hf, fill=INK)
        ty += hf.size + 3
    # detail, up to 2 lines
    dlines, df, dtrunc = fit_text(draw, detail, [10.5, 10], tw, 2,
                                  bold=False)
    ty += 1
    for ln in dlines:
        draw.text((tx, ty), ln, font=df, fill=MUTED)
        ty += df.size + 3
    if trunc or dtrunc:
        print("WARNING truncated card:", headline)


def draw_bottom(draw):
    draw.rectangle([0, 948, W, H], fill=NAVY)
    tf = font(SANS_BOLD, 13)
    draw.text((28, 960), "TIMELINE · UTC", font=tf, fill=GOLD)
    bf = font(SANS, 13)
    draw.text((180, 960),
              "08:00  Taiwan polls close   ·   08:30  Victoria projected   ·   "
              "14:12  First Taiwan results",
              font=bf, fill=WHITE)
    sf = font(SANS, 11.5)
    draw.text((28, 990), "Sources: AP · Reuters · BBC · AAP · CEC Taiwan",
              font=sf, fill=(170, 180, 198))


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    # heroes: y 118..296
    draw_hero(draw, 24, 118, 476, 178, HEROES[0][0], HEROES[0][1],
              HEROES[0][2], HEROES[0][3], "ballot")
    draw_hero(draw, 524, 118, 476, 178, HEROES[1][0], HEROES[1][1],
              HEROES[1][2], HEROES[1][3], "flag")
    # grid: 4 cols x 7 rows, y 308..936
    cols, rows = 4, 7
    gx, gy = 24, 308
    gap_x, gap_y = 12, 6
    cw = (W - 2 * gx - (cols - 1) * gap_x) // cols
    ch = (936 - gy - (rows - 1) * gap_y) // rows
    for i, (cat, headline, detail) in enumerate(GRID):
        r, c = divmod(i, cols)
        x = gx + c * (cw + gap_x)
        y = gy + r * (ch + gap_y)
        draw_grid_card(draw, x, y, cw, ch, cat, headline, detail)
    draw_bottom(draw)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} ({size} bytes, {W}x{H})")
    assert size <= 1_048_576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
