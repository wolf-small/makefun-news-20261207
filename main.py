#!/usr/bin/env python3
"""The World Today - Monday 7 December 2026.

Renders one newspaper-style front page (PNG, 1024x1024) summing up the
world news of Monday 7 December 2026. Every story on the page is a real
reported story with its source and date named. Deterministic: the same
bytes come out on every run.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 30
PAPER = (248, 244, 236)
INK = (24, 22, 20)
GRAY = (96, 90, 82)
RED = (158, 28, 28)
RULE = (60, 56, 50)
BOX_BG = (255, 252, 245)
CHART_BG = (255, 255, 255)
GREEN = (28, 110, 52)

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


SERIF = "LiberationSerif-Regular.ttf"
SERIF_B = "LiberationSerif-Bold.ttf"
SERIF_I = "LiberationSerif-Italic.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"
MAST = "DejaVuSerif-Bold.ttf"


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, leading, color=INK, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def story(draw, x, y, w, head, body, tag, head_size=16, body_size=12.5):
    fh = font(SERIF_B, int(head_size))
    fb = font(SERIF, int(body_size))
    ft = font(SANS, 9)
    y = text_block(draw, x, y, head, fh, w, head_size + 2.5)
    y = text_block(draw, x, y + 1, body, fb, w, body_size + 3)
    draw.text((x, y + 1), tag.upper(), font=ft, fill=GRAY)
    return y + 11


def section_head(draw, x, y, w, label):
    f = font(SANS_B, 13)
    draw.rectangle([x, y, x + w, y + 18], fill=INK)
    draw.text((x + 8, y + 2), label, font=f, fill=(255, 255, 255))
    return y + 24


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    cw = x1 - x0

    # ---------- Masthead ----------
    fm = font(MAST, 58)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=fm)
    d.text(((W - tw) / 2, 10), title, font=fm, fill=INK)
    fsub = font(SANS_B, 20)
    sub = "Monday 7 December 2026"
    sw = d.textlength(sub, font=fsub)
    d.text(((W - sw) / 2, 82), sub, font=fsub, fill=RED)
    ftag = font(SANS, 11)
    tag = "World news in one page  -  every story sourced and dated  -  compiled from wire and press reports"
    tw2 = d.textlength(tag, font=ftag)
    d.text(((W - tw2) / 2, 108), tag, font=ftag, fill=GRAY)
    d.line([x0, 126, x1, 126], fill=INK, width=3)
    d.line([x0, 132, x1, 132], fill=RED, width=1)

    # ---------- Lead story (left) + top stories rail (right) ----------
    lead_w = 588
    rail_x = x0 + lead_w + 18
    rail_w = x1 - rail_x
    y = 144

    f_lead = font(SERIF_B, 30)
    y = text_block(d, x0, y, "Bitcoin claws back toward $47,000 after quantum scare",
                   f_lead, lead_w, 34)
    f_lead_body = font(SERIF, 13.5)
    y = text_block(
        d, x0, y + 3,
        "Bitcoin pushed back above $46,000 on Sunday, steadying after a brutal week: from near $59,600 on "
        "1 December to a low near $40,900 on 5 December. It followed an NSA warning to adopt stronger "
        "encryption, citing AI-company discoveries. U.S. spot Bitcoin ETFs saw about $1.25 billion of "
        "outflows in two sessions; Standard Chartered cut its year-end target to $60,000.",
        f_lead_body, lead_w, 17)
    d.text((x0, y + 2), "TRADINGVIEW / FINNHUB - 6-7 DEC", font=font(SANS, 9), fill=GRAY)
    y += 18

    # Sparkline box with real reported points
    chart = [("1 Dec\nclose", 59600), ("4 Dec\nlow", 42000), ("5 Dec\nlow", 40900), ("6 Dec\n16:22 UTC", 46953)]
    cx0, cy0, cx1, cy1 = x0, y, x0 + lead_w, y + 94
    d.rectangle([cx0, cy0, cx1, cy1], fill=CHART_BG, outline=RULE, width=1)
    d.text((cx0 + 10, cy0 + 6), "BTC/USDT - the week in four prints", font=font(SANS_B, 12), fill=INK)
    vals = [v for _, v in chart]
    lo, hi = 38000, 62000
    px0, px1 = cx0 + 46, cx1 - 30
    py0, py1 = cy0 + 26, cy1 - 28
    pts = []
    for i, v in enumerate(vals):
        px = px0 + (px1 - px0) * i / (len(vals) - 1)
        py = py1 - (py1 - py0) * (v - lo) / (hi - lo)
        pts.append((px, py))
    for gy in (40000, 50000, 60000):
        py = py1 - (py1 - py0) * (gy - lo) / (hi - lo)
        d.line([px0, py, px1, py], fill=(225, 220, 208), width=1)
        d.text((cx0 + 6, py - 6), f"${gy // 1000}k", font=font(SANS, 9), fill=GRAY)
    d.line(pts, fill=RED, width=2)
    for (px, py), (lab, v) in zip(pts, chart):
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
        d.text((px - 16, py - 18), f"${v:,}", font=font(SANS_B, 10), fill=INK)
        for j, part in enumerate(lab.split("\n")):
            d.text((px - 16, py1 + 4 + j * 11), part, font=font(SANS, 9), fill=GRAY)
    d.text((cx1 - 150, cy0 + 6), "+10.6% on the day", font=font(SANS_B, 12), fill=GREEN)
    lead_bottom = cy1 + 10

    # Top stories rail
    ry = section_head(d, rail_x, 144, rail_w, "TOP STORIES")
    top = [
        ("Estonia shuts Russia crossings",
         "Estonia closed all its road crossings with Russia after months of sabotage and border incidents it blames on Moscow.",
         "Aerotech News - 7 Dec"),
        ("Benin: army claims power, govt holds on",
         "The government says it is still in control after soldiers announced on state TV that they had taken power.",
         "CBC World Report - 7 Dec"),
        ("Hamas military chief killed, IDF says",
         "Israel says its overnight strike in Gaza killed Hamas's military chief.",
         "BBC News - 6 Dec"),
        ("Fort Hood attacker executed",
         "The U.S. military executed Nidal Hasan by firing squad at Fort Hood, Texas, on Saturday.",
         "BBC News - 6 Dec"),
        ("Israel government deadline tonight",
         "Gadi Eisenkot must tell President Herzog by midnight Sunday he has formed a government, or ask for 14 more days.",
         "While You Were Out - 6 Dec"),
    ]
    for head, body, tg in top:
        ry = story(d, rail_x, ry, rail_w, head, body, tg, head_size=14, body_size=11.5)
        d.line([rail_x, ry - 5, rail_x + rail_w, ry - 5], fill=(210, 202, 188), width=1)

    y = max(lead_bottom, ry + 4)
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 6

    # ---------- Three columns ----------
    col_w = (cw - 36) // 3
    cols_x = [x0, x0 + col_w + 18, x0 + 2 * (col_w + 18)]

    world = [
        ("Zelenskyy: air defence 'not enough'",
         "Ukraine's push for more interceptors has produced results that are 'not enough', the president said Monday.",
         "Aerotech News - 7 Dec"),
        ("U.S. strike sinks alleged drug vessel",
         "Southern Command says a lethal strike on a vessel in the Caribbean killed six.",
         "Aerotech News - 7 Dec"),
        ("Iran readies plans vs U.S. blockade",
         "Tehran has drawn up operational plans to counter a U.S. blockade, a Revolutionary Guards navy official said.",
         "Aerotech News - 7 Dec"),
        ("Bethlehem tree lit again",
         "For the first time since the Gaza war began, the Christmas tree in Manger Square has been lit.",
         "CBC World Report - 7 Dec"),
        ("Air Transat pilots serve strike notice",
         "Pilots have issued a 72-hour strike notice, raising holiday travel fears.",
         "CBC World Report - 7 Dec"),
    ]
    money = [
        ("OECD lifts world growth outlook",
         "Global GDP growth is now seen at 3.2% in 2026 and 3.3% in 2027-28, on U.S. resilience and AI investment.",
         "OECD via UbuntuSAFA - 6 Dec"),
        ("India raises repo rate to 6%",
         "The Reserve Bank of India lifted its benchmark rate while raising its FY27 growth forecast to 7.5%.",
         "UbuntuSAFA Briefing - 6 Dec"),
        ("U.S. lost 6,000 jobs in November",
         "Employers cut 6,000 jobs, 'essentially unchanged', against expectations of about 90,000 gained.",
         "Reuters / BLS - 6 Dec"),
        ("Record El Niño confirmed",
         "WMO says the 2026/27 El Niño has set Pacific temperature records (+3.6°C forecast) into March 2027.",
         "WMO via UbuntuSAFA - 6 Dec"),
        ("Fed decision due Wednesday",
         "Markets expect a rate rise at the 8-9 December meeting; November inflation data lands Thursday.",
         "Reuters / BLS - 6 Dec"),
    ]
    sport = [
        ("Verstappen wins Abu Dhabi GP",
         "Max Verstappen overtook Oscar Piastri on the penultimate lap for a record sixth Abu Dhabi victory.",
         "Pakistan Point - 6 Dec"),
        ("Dunne takes Formula 2 crown",
         "Ireland's Alex Dunne won the F2 championship after Tsolov's turn-one crash in Abu Dhabi.",
         "Sky Sports - 6 Dec"),
        ("PSG ease past Toulouse",
         "Paris Saint-Germain won 2-0 away in Ligue 1 behind an early own goal and a Ferran Torres strike.",
         "UbuntuSAFA Briefing - 6 Dec"),
        ("Meru Thunders chase down 155",
         "Meru Thunders beat London Giants by 7 wickets in the Super 90 League in Nairobi.",
         "Khel Now - 6 Dec"),
        ("Tonight: Seahawks v Cowboys",
         "NFL Week 13 closes Monday night in Seattle, 5:15 PM PST.",
         "Sportradar - 7 Dec"),
    ]

    cy = [section_head(d, cols_x[0], y, col_w, "WORLD"),
          section_head(d, cols_x[1], y, col_w, "MONEY"),
          section_head(d, cols_x[2], y, col_w, "SPORT")]
    for i, items in enumerate([world, money, sport]):
        for head, body, tg in items:
            cy[i] = story(d, cols_x[i], cy[i], col_w, head, body, tg, head_size=13.5, body_size=11)
    y = max(cy) + 2
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 6

    # ---------- Briefs (two columns of short items) ----------
    y = section_head(d, x0, y, cw, "BRIEFS")
    briefs = [
        ("Trump renames forest for John Wayne", "San Bernardino National Forest renamed after the actor.", "BBC - 6 Dec"),
        ("Billie Holiday pardoned", "Trump posthumously pardons the jazz legend.", "BBC - 6 Dec"),
        ("Surfer killed by shark", "A surfer died in an attack in eastern Australia.", "BBC - 6 Dec"),
        ("Huang grilled in Senate", "Nvidia chief said 'I do not recall' 250+ times.", "BBC - 6 Dec"),
        ("MI6: Russia sabotage campaign", "Chief accuses Moscow of sabotage and cyber attacks.", "BBC - 6 Dec"),
        ("Uganda halts refugee status", "No new status for Eritreans, Somalis, Ethiopians.", "CBC - 7 Dec"),
    ]
    half = (len(briefs) + 1) // 2
    bw = (cw - 18) // 2
    by = [y, y]
    for i, (head, body, tg) in enumerate(briefs):
        col = 0 if i < half else 1
        bx = x0 if col == 0 else x0 + bw + 18
        by[col] = story(d, bx, by[col], bw, head, body, tg, head_size=12.5, body_size=10.5)
    y = max(by) + 2

    # ---------- Background strip ----------
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 6
    y = section_head(d, x0, y, cw, "BACKGROUND - EARLIER THIS WEEK")
    back = [
        ("Buffett buried in Omaha",
         "Died 1 December at 96; buried in Omaha this week.",
         "While You Were Out - 6 Dec"),
        ("Ebola deaths in Congo top 6,000",
         "The death toll in Congo's Ebola outbreak has passed 6,000.",
         "While You Were Out - 6 Dec"),
        ("Canada to miss 2030 climate target",
         "PM Carney says Canada will miss its 2030 climate target.",
         "While You Were Out - 6 Dec"),
        ("F-16 down near Hormuz",
         "A U.S. F-16 went down Friday near Oman; friendly fire is being investigated.",
         "While You Were Out - 6 Dec"),
    ]
    bw2 = (cw - 54) // 4
    byy = y
    for i, (head, body, tg) in enumerate(back):
        bx = x0 + i * (bw2 + 18)
        byy = max(byy, story(d, bx, y, bw2, head, body, tg, head_size=11.5, body_size=9.5))
    y = byy + 6

    # Footer
    d.line([x0, H - 30, x1, H - 30], fill=RED, width=1)
    d.text((x0, H - 24), "THE WORLD TODAY - Monday 7 December 2026 - sources named on every story; background items labelled.",
           font=font(SANS, 10), fill=GRAY)
    d.text((x1 - 170, H - 24), "One page. One day.", font=font(SANS_B, 10), fill=INK)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, format="PNG", optimize=True)
    print(f"wrote {out_path} {img.size[0]}x{img.size[1]} {os.path.getsize(out_path)} bytes")


if __name__ == "__main__":
    main()
