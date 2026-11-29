#!/usr/bin/env python3
"""Render the 28 November 2026 world-news broadsheet as a deterministic
1024x1024 PNG.

Pure Pillow, standard library only, no network, no clock, no randomness:
rendering twice produces byte-identical output. Run:  python3 render.py
[out.png]
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (172, 32, 28)
GRAY = (96, 91, 82)
RULE = (18, 18, 18)
LIGHT_RULE = (180, 172, 156)
NAVY = (16, 34, 64)
SKY = (120, 170, 220)
GOLD = (232, 176, 48)
WHITE = (245, 245, 240)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    """Greedy word wrap measured with the real font."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc(d, text, f, width):
    if d.textlength(text, font=f) <= width:
        return text
    while text and d.textlength(text + "\u2026", font=f) > width:
        text = text[:-1]
    return text + "\u2026"


def starburst(d, cx, cy, r_out, r_in, n=12, fill=GOLD):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def draw_lead_visual(d, x, y, w, h):
    """Riyadh at night: skyline, a rising interceptor trail, a burst."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    # stars
    for sx, sy in ((18, 14), (52, 26), (96, 10), (150, 22), (210, 12),
                   (250, 30), (280, 16), (120, 34), (180, 8)):
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill=WHITE)
    # skyline silhouettes
    base = y + h
    for bx, bw, bh in ((0, 34, 52), (36, 26, 78), (64, 30, 60),
                       (96, 22, 92), (120, 40, 48), (162, 26, 70),
                       (190, 30, 56), (222, 24, 84), (248, 48, 44)):
        d.rectangle([x + bx, base - bh, x + bx + bw, base],
                    fill=(8, 18, 38))
    # lit windows
    for wx, wy in ((8, base - 40), (44, base - 62), (72, base - 44),
                   (104, base - 76), (130, base - 34), (170, base - 54),
                   (200, base - 40), (230, base - 66), (258, base - 30)):
        d.rectangle([x + wx, wy, x + wx + 4, wy + 5], fill=GOLD)
    # interceptor trail rising to the burst
    d.line([(x + 60, base - 20), (x + 190, y + 52)], fill=WHITE, width=2)
    d.line([(x + 60, base - 20), (x + 190, y + 52)], fill=SKY, width=5)
    starburst(d, x + 196, y + 46, 30, 14)
    starburst(d, x + 196, y + 46, 16, 7, fill=RED)
    # caption
    f_cap = font(SANSB, 12)
    d.text((x + 10, y + h - 22), "RIYADH \u00b7 MISSILE INTERCEPT",
           font=f_cap, fill=WHITE)


def draw_school(d, x, y, w, h):
    """Schoolhouse silhouette: roof, walls, door, windows."""
    d.polygon([(x + 4, y + 18), (x + w // 2, y + 2), (x + w - 4, y + 18)],
              fill=RED)
    d.rectangle([x + 10, y + 18, x + w - 10, y + h], fill=INK)
    d.rectangle([x + w // 2 - 7, y + h - 16, x + w // 2 + 7, y + h],
                fill=PAPER)
    for wx in (x + 16, x + w - 26):
        d.rectangle([wx, y + 24, wx + 10, y + 32], fill=GOLD)


def draw_flags(d, x, y, w, h):
    """Two facing flag bars: US stripes and Russian tricolour."""
    d.rectangle([x, y, x + w // 2 - 4, y + h], fill=(178, 34, 34))
    for i in range(4):
        d.rectangle([x, y + i * h // 4, x + w // 2 - 4,
                     y + (i + 1) * h // 4], fill=(255, 255, 255)
                    if i % 2 else (178, 34, 34))
    d.rectangle([x, y, x + 26, y + h // 2], fill=(40, 60, 140))
    d.rectangle([x + w // 2 + 4, y, x + w, y + h // 3], fill=WHITE)
    d.rectangle([x + w // 2 + 4, y + h // 3, x + w, y + 2 * h // 3],
                fill=(40, 60, 140))
    d.rectangle([x + w // 2 + 4, y + 2 * h // 3, x + w, y + h],
                fill=(200, 40, 40))


def draw_bars(d, x, y, w, h):
    """Bar chart: three bars, one rising."""
    heights = [0.55, 0.8, 0.95]
    bw = w // 4
    for i, frac in enumerate(heights):
        bx = x + i * bw + 4
        bh = int(h * frac)
        d.rectangle([bx, y + h - bh, bx + bw - 8, y + h],
                    fill=RED if i == 2 else INK)
    d.line([(x, y + h), (x + w, y + h)], fill=RULE, width=2)


# --- the 50 stories ---
# (number, kicker, headline, body) for the lead (1) and secondary (2-4)
LEAD = (
    "GULF \u00b7 LEAD STORY",
    "Saudi defences intercept Houthi missiles aimed at Riyadh",
    "Saudi air defences intercepted several projectiles fired towards the "
    "kingdom on Saturday, including a cruise missile aimed at Riyadh "
    "overnight; the Houthis claimed attacks on the capital's airport and "
    "energy sites.",
)

SECONDARY = [
    ("MYANMAR", "Airstrike on village school kills at least 30",
     "A military airstrike on a school in a rebel-held village in central "
     "Magway Region killed at least 30 people, including an infant and "
     "schoolchildren.",
     draw_school),
    ("UKRAINE", "Zelensky hits out at 'strange' Trump\u2013Putin friendship",
     "Ukraine's president told the BBC Putin should not be treated as a "
     "friend; Kyiv proposed a Black Sea ceasefire to let grain exports flow.",
     draw_flags),
    ("MARKETS", "Black Friday shoppers turn to AI as Spain votes Sunday",
     "Shoppers used AI to hunt deals as Black Friday opened the holiday "
     "season; Spain votes on Sunday with the far right poised to shape "
     "government.",
     draw_bars),
]

# (number, headline) for the numbered index (5..50)
INDEX = [
    (5, "Gaza clinic strike kills two MSF staff"),
    (6, "Afghanistan blast kills 10 students, injures 100+"),
    (7, "Student-led protest in Albania turns violent"),
    (8, "Greece rescues 41 migrants, two dead off Gavdos"),
    (9, "Netanyahu offers unity deal, Eisenkot to lead first"),
    (10, "UN rapporteur Albanese barred by Costa Rica, lands in Mexico"),
    (11, "Eight nations urge Palestinian elections by early 2027"),
    (12, "Iran used Starlink in attacks on US forces, WaPo reports"),
    (13, "Iran urges Iraq to reject US interference in trade"),
    (14, "Kuwait summons Iran envoy after deadly drone strike"),
    (15, "Pakistan, Turkey pledge to defend Saudi Arabia"),
    (16, "Argentina bid to halt Falklands drilling rejected"),
    (17, "Russia says it downed 1,246 Ukrainian drones overnight"),
    (18, "Ukraine proposes Black Sea ceasefire for grain"),
    (19, "Germany passes record \u20ac556bn budget for 2027"),
    (20, "France enters technical recession"),
    (21, "Norse Atlantic files for bankruptcy, halts flights"),
    (22, "Kenya cult leader guilty over 123 starvation deaths"),
    (23, "Hackers breach US Air Force Cloud One platform"),
    (24, "Fourteen migrants found dead off Canary Islands"),
    (25, "Taiwan local elections: DPP concedes Taipei mayoral race"),
    (26, "Australian conservatives win Victoria, ousting Labor"),
    (27, "Canada court upholds Quebec religious-symbols ban"),
    (28, "Spain snap election looms; Vox poised for power"),
    (29, "290,000 Canadians petition to oust US ambassador"),
    (30, "Mexico slams US cartel-reporting hotline"),
    (31, "US CENTCOM rejects Iran tanker-seizure claims"),
    (32, "Putin unveils nuclear-powered submarine"),
    (33, "Zhuhai air show: J-35A stealth jet and MA700 on display"),
    (34, "North Korea halts arms shipments to Russia"),
    (35, "US Army declares Dark Eagle hypersonic missile ready"),
    (36, "AfD's Weidel warns of German party ban in 2027"),
    (37, "Honduras bus crash kills nine, injures 28"),
    (38, "Armed men seize cargo ship off Yemen"),
    (39, "Niger attack kills 13 National Guard soldiers"),
    (40, "Lebanon seeks extension for UN peacekeepers"),
    (41, "Brazil rejects Macron remarks on meat quality"),
    (42, "Uganda begins experimental Ebola vaccine trial"),
    (43, "Nigerian senator Idiat Adebule dies aged 56"),
    (44, "Chinese stocks rally after government support"),
    (45, "Black Friday: $12.9bn US online spend forecast"),
    (46, "AI build-out puts $1.8tn costs on business"),
    (47, "Brentford stun Manchester United 4-0 at Old Trafford"),
    (48, "Mexico women qualify for 2027 World Cup and LA28"),
    (49, "Canada women qualify for 2027 World Cup and LA28"),
    (50, "Malinin wins NHK Trophy, books Grand Prix Final"),
]

FOOTER_SOURCES = (
    "Sources: Reuters, BBC News, Associated Press, Al Jazeera, AFP, "
    "The Guardian, South China Morning Post, Euronews, Gulf News, Fortune, "
    "Adobe, LiveScore, UK Maritime Trade Operations. "
    "Full story list with sources: STORIES.md"
)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin
    x0, x1 = mx, W - mx

    # --- dateline bar ---
    f_bar = font(SANSB, 15)
    d.text((x0, 20), "SATURDAY 28 NOVEMBER 2026", font=f_bar, fill=RED)
    right = "50 STORIES \u00b7 ONE DAY \u00b7 ONE IMAGE"
    d.text((x1 - d.textlength(right, font=f_bar), 20), right,
           font=f_bar, fill=INK)
    d.line([(x0, 46), (x1, 46)], fill=RULE, width=2)

    # --- masthead ---
    f_mast = font(SERIFB, 58)
    title = "THE WORLD TODAY"
    d.text(((W - d.textlength(title, font=f_mast)) / 2, 52), title,
           font=f_mast, fill=INK)
    f_sub = font(SERIF, 17)
    sub = "The world's news of Saturday 28 November 2026 \u2014 in one image"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 122), sub,
           font=f_sub, fill=GRAY)
    d.line([(x0, 152), (x1, 152)], fill=RULE, width=3)
    d.line([(x0, 157), (x1, 157)], fill=RULE, width=1)

    # --- lead story: text left, drawn scene right ---
    y = 172
    vis_w, vis_h = 296, 176
    vis_x = x1 - vis_w
    draw_lead_visual(d, vis_x, y + 4, vis_w, vis_h)
    text_w = vis_x - x0 - 24
    f_kick = font(SANSB, 15)
    d.text((x0, y), LEAD[0], font=f_kick, fill=RED)
    y += 24
    f_lead = font(SERIFB, 32)
    for line in wrap(d, LEAD[1], f_lead, text_w):
        d.text((x0, y), line, font=f_lead, fill=INK)
        y += 38
    y += 4
    f_deck = font(SERIF, 15)
    for line in wrap(d, LEAD[2], f_deck, text_w):
        d.text((x0, y), line, font=f_deck, fill=INK)
        y += 20
    y = max(y, 172 + 4 + vis_h) + 8
    d.line([(x0, y), (x1, y)], fill=RULE, width=1)
    y += 10

    # --- three secondary stories, each with a drawn icon ---
    col_w = (x1 - x0 - 2 * 24) // 3
    top = y
    bottom = top
    for i, (kick, head, body, draw_icon) in enumerate(SECONDARY):
        cx = x0 + i * (col_w + 24)
        cy = top
        draw_icon(d, cx, cy, col_w, 36)
        cy += 42
        d.text((cx, cy), kick, font=font(SANSB, 13), fill=RED)
        cy += 19
        for line in wrap(d, head, font(SERIFB, 17), col_w):
            d.text((cx, cy), line, font=font(SERIFB, 17), fill=INK)
            cy += 21
        cy += 2
        for line in wrap(d, body, font(SANS, 12), col_w):
            d.text((cx, cy), line, font=font(SANS, 12), fill=INK)
            cy += 16
        bottom = max(bottom, cy)
    y = bottom + 10
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 8

    # --- numbered index: stories 5..50, two columns ---
    f_sec = font(SANSB, 16)
    d.text((x0, y), "THE DAY IN 50 STORIES", font=f_sec, fill=INK)
    d.text((x1 - d.textlength("Stories 5\u201350 below; 1\u20134 above",
                               font=font(SANS, 13)), y + 2),
           "Stories 5\u201350 below; 1\u20134 above", font=font(SANS, 13),
           fill=GRAY)
    y += 24
    d.line([(x0, y), (x1, y)], fill=LIGHT_RULE, width=1)
    y += 6

    f_num = font(SANSB, 12)
    f_item = font(SANS, 12)
    rows = (len(INDEX) + 1) // 2
    row_h = 14
    col2_x = x0 + (x1 - x0) // 2 + 12
    for r in range(rows):
        for c, x in enumerate((x0, col2_x)):
            idx = r + c * rows
            if idx >= len(INDEX):
                continue
            num, head = INDEX[idx]
            num_s = f"{num:02d}"
            d.text((x, y + r * row_h), num_s, font=f_num, fill=RED)
            num_w = d.textlength(num_s + "  ", font=f_num)
            avail = (x1 - x0) // 2 - 12 - num_w - 6
            d.text((x + num_w, y + r * row_h),
                   trunc(d, head, f_item, avail), font=f_item, fill=INK)
    y += rows * row_h + 6

    # --- footer ---
    d.line([(x0, y), (x1, y)], fill=RULE, width=1)
    y += 6
    f_foot = font(SANS, 11)
    for line in wrap(d, FOOTER_SOURCES, f_foot, x1 - x0):
        d.text((x0, y), line, font=f_foot, fill=GRAY)
        y += 15
    assert y <= H - 8, f"layout overflow: bottom y={y}"
    img.save(out, "PNG")
    print(f"wrote {out} ({W}x{H}), bottom y={y}")


if __name__ == "__main__":
    main()
