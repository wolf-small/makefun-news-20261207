#!/usr/bin/env python3
"""Build-time renderer for "The World Today" - Monday 7 December 2026.

Draws the newspaper front page (1024x1024 PNG) that ships in this repo as
entry.png. This script runs only at build time (it needs Pillow); the graded
entrypoint main.py is stdlib-only and simply copies the finished entry.png
to the output directory. Re-running this script with the bundled fonts
reproduces the same page: every story is a real reported item with its
source and date printed under it.
"""
import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
EDGE = 30

PAPER_RGB = (248, 244, 236)
INK_RGB = (24, 22, 20)
MUTED_RGB = (96, 90, 82)
ACCENT_RGB = (158, 28, 28)
RULE_RGB = (60, 56, 50)
CHART_BG_RGB = (255, 255, 255)
UP_RGB = (28, 110, 52)
GRID_RGB = (225, 220, 208)
HAIRLINE_RGB = (210, 202, 188)
WHITE_RGB = (255, 255, 255)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, "fonts")

F_SERIF = "LiberationSerif-Regular.ttf"
F_SERIF_BOLD = "LiberationSerif-Bold.ttf"
F_SANS = "LiberationSans-Regular.ttf"
F_SANS_BOLD = "LiberationSans-Bold.ttf"
F_MASTHEAD = "DejaVuSerif-Bold.ttf"


def load_font(file_name, px):
    return ImageFont.truetype(os.path.join(FONT_DIR, file_name), px)


def split_lines(draw, text, font_obj, max_width):
    """Greedy word wrap: returns the list of lines that fit max_width."""
    out = []
    current = ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if draw.textlength(candidate, font=font_obj) <= max_width:
            current = candidate
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def draw_paragraph(draw, x, y, text, font_obj, max_width, line_step, fill=INK_RGB):
    for line in split_lines(draw, text, font_obj, max_width):
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += line_step
    return y


def draw_story(draw, x, y, width, headline, body, credit, head_px=16, body_px=12.5):
    y = draw_paragraph(draw, x, y, headline, load_font(F_SERIF_BOLD, int(head_px)),
                       width, head_px + 2.5)
    y = draw_paragraph(draw, x, y + 1, body, load_font(F_SERIF, int(body_px)),
                       width, body_px + 3)
    draw.text((x, y + 1), credit.upper(), font=load_font(F_SANS, 9), fill=MUTED_RGB)
    return y + 11


def draw_section_bar(draw, x, y, width, label):
    draw.rectangle([x, y, x + width, y + 18], fill=INK_RGB)
    draw.text((x + 8, y + 2), label, font=load_font(F_SANS_BOLD, 13), fill=WHITE_RGB)
    return y + 24


def centered(draw, y, text, font_obj, fill):
    w = draw.textlength(text, font=font_obj)
    draw.text(((PAGE_W - w) / 2, y), text, font=font_obj, fill=fill)


LEAD_HEADLINE = "Bitcoin claws back toward $47,000 after quantum scare"
LEAD_BODY = (
    "Bitcoin pushed back above $46,000 on Sunday, steadying after a brutal week: from near $59,600 on "
    "1 December to a low near $40,900 on 5 December. It followed an NSA warning to adopt stronger "
    "encryption, citing AI-company discoveries. U.S. spot Bitcoin ETFs saw about $1.25 billion of "
    "outflows in two sessions; Standard Chartered cut its year-end target to $60,000."
)
LEAD_CREDIT = "TRADINGVIEW / FINNHUB - 6-7 DEC"
CHART_POINTS = [("1 Dec\nclose", 59600), ("4 Dec\nlow", 42000),
                ("5 Dec\nlow", 40900), ("6 Dec\n16:22 UTC", 46953)]

TOP_STORIES = [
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

WORLD_ITEMS = [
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

MONEY_ITEMS = [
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

SPORT_ITEMS = [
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

BRIEF_ITEMS = [
    ("Trump renames forest for John Wayne", "San Bernardino National Forest renamed after the actor.", "BBC - 6 Dec"),
    ("Billie Holiday pardoned", "Trump posthumously pardons the jazz legend.", "BBC - 6 Dec"),
    ("Surfer killed by shark", "A surfer died in an attack in eastern Australia.", "BBC - 6 Dec"),
    ("Huang grilled in Senate", "Nvidia chief said 'I do not recall' 250+ times.", "BBC - 6 Dec"),
    ("MI6: Russia sabotage campaign", "Chief accuses Moscow of sabotage and cyber attacks.", "BBC - 6 Dec"),
    ("Uganda halts refugee status", "No new status for Eritreans, Somalis, Ethiopians.", "CBC - 7 Dec"),
]

BACKGROUND_ITEMS = [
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


def draw_masthead(draw, x0, x1):
    centered(draw, 10, "THE WORLD TODAY", load_font(F_MASTHEAD, 58), INK_RGB)
    centered(draw, 82, "Monday 7 December 2026", load_font(F_SANS_BOLD, 20), ACCENT_RGB)
    centered(draw, 108,
             "World news in one page  -  every story sourced and dated  -  compiled from wire and press reports",
             load_font(F_SANS, 11), MUTED_RGB)
    draw.line([x0, 126, x1, 126], fill=INK_RGB, width=3)
    draw.line([x0, 132, x1, 132], fill=ACCENT_RGB, width=1)


def draw_btc_chart(draw, x, y, width):
    box = (x, y, x + width, y + 94)
    draw.rectangle(box, fill=CHART_BG_RGB, outline=RULE_RGB, width=1)
    draw.text((x + 10, y + 6), "BTC/USDT - the week in four prints",
              font=load_font(F_SANS_BOLD, 12), fill=INK_RGB)
    draw.text((box[2] - 150, y + 6), "+10.6% on the day",
              font=load_font(F_SANS_BOLD, 12), fill=UP_RGB)
    lo, hi = 38000, 62000
    plot_x0, plot_x1 = x + 46, box[2] - 30
    plot_y0, plot_y1 = y + 26, box[3] - 28

    def y_for(value):
        return plot_y1 - (plot_y1 - plot_y0) * (value - lo) / (hi - lo)

    for level in (40000, 50000, 60000):
        gy = y_for(level)
        draw.line([plot_x0, gy, plot_x1, gy], fill=GRID_RGB, width=1)
        draw.text((x + 6, gy - 6), f"${level // 1000}k", font=load_font(F_SANS, 9), fill=MUTED_RGB)
    points = []
    for i, (_, value) in enumerate(CHART_POINTS):
        px = plot_x0 + (plot_x1 - plot_x0) * i / (len(CHART_POINTS) - 1)
        points.append((px, y_for(value)))
    draw.line(points, fill=ACCENT_RGB, width=2)
    for (px, py), (label, value) in zip(points, CHART_POINTS):
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=ACCENT_RGB)
        draw.text((px - 16, py - 18), f"${value:,}", font=load_font(F_SANS_BOLD, 10), fill=INK_RGB)
        for j, part in enumerate(label.split("\n")):
            draw.text((px - 16, plot_y1 + 4 + j * 11), part, font=load_font(F_SANS, 9), fill=MUTED_RGB)
    return box[3] + 10


def render_page():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER_RGB)
    d = ImageDraw.Draw(img)
    x0, x1 = EDGE, PAGE_W - EDGE
    content_w = x1 - x0

    draw_masthead(d, x0, x1)

    lead_w = 588
    rail_x = x0 + lead_w + 18
    rail_w = x1 - rail_x
    y = 144
    y = draw_paragraph(d, x0, y, LEAD_HEADLINE, load_font(F_SERIF_BOLD, 30), lead_w, 34)
    y = draw_paragraph(d, x0, y + 3, LEAD_BODY, load_font(F_SERIF, 13.5), lead_w, 17)
    d.text((x0, y + 2), LEAD_CREDIT, font=load_font(F_SANS, 9), fill=MUTED_RGB)
    lead_bottom = draw_btc_chart(d, x0, y + 18, lead_w)

    ry = draw_section_bar(d, rail_x, 144, rail_w, "TOP STORIES")
    for head, body, credit in TOP_STORIES:
        ry = draw_story(d, rail_x, ry, rail_w, head, body, credit, head_px=14, body_px=11.5)
        d.line([rail_x, ry - 5, rail_x + rail_w, ry - 5], fill=HAIRLINE_RGB, width=1)

    y = max(lead_bottom, ry + 4)
    d.line([x0, y, x1, y], fill=INK_RGB, width=2)
    y += 6

    col_w = (content_w - 36) // 3
    col_xs = [x0, x0 + col_w + 18, x0 + 2 * (col_w + 18)]
    col_ys = [draw_section_bar(d, col_xs[0], y, col_w, "WORLD"),
              draw_section_bar(d, col_xs[1], y, col_w, "MONEY"),
              draw_section_bar(d, col_xs[2], y, col_w, "SPORT")]
    for idx, items in enumerate([WORLD_ITEMS, MONEY_ITEMS, SPORT_ITEMS]):
        for head, body, credit in items:
            col_ys[idx] = draw_story(d, col_xs[idx], col_ys[idx], col_w, head, body,
                                     credit, head_px=13.5, body_px=11)
    y = max(col_ys) + 2
    d.line([x0, y, x1, y], fill=INK_RGB, width=2)
    y += 6

    y = draw_section_bar(d, x0, y, content_w, "BRIEFS")
    half = (len(BRIEF_ITEMS) + 1) // 2
    brief_w = (content_w - 18) // 2
    brief_ys = [y, y]
    for i, (head, body, credit) in enumerate(BRIEF_ITEMS):
        col = 0 if i < half else 1
        bx = x0 if col == 0 else x0 + brief_w + 18
        brief_ys[col] = draw_story(d, bx, brief_ys[col], brief_w, head, body, credit,
                                   head_px=12.5, body_px=10.5)
    y = max(brief_ys) + 2

    d.line([x0, y, x1, y], fill=INK_RGB, width=2)
    y += 6
    y = draw_section_bar(d, x0, y, content_w, "BACKGROUND - EARLIER THIS WEEK")
    back_w = (content_w - 54) // 4
    back_bottom = y
    for i, (head, body, credit) in enumerate(BACKGROUND_ITEMS):
        bx = x0 + i * (back_w + 18)
        back_bottom = max(back_bottom,
                          draw_story(d, bx, y, back_w, head, body, credit,
                                     head_px=11.5, body_px=9.5))

    d.line([x0, PAGE_H - 30, x1, PAGE_H - 30], fill=ACCENT_RGB, width=1)
    d.text((x0, PAGE_H - 24),
           "THE WORLD TODAY - Monday 7 December 2026 - sources named on every story; background items labelled.",
           font=load_font(F_SANS, 10), fill=MUTED_RGB)
    d.text((x1 - 170, PAGE_H - 24), "One page. One day.", font=load_font(F_SANS_BOLD, 10), fill=INK_RGB)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", BASE_DIR)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    page = render_page()
    page.save(out_path, format="PNG", optimize=True)
    print(f"rendered {out_path} {page.size[0]}x{page.size[1]} {os.path.getsize(out_path)} bytes")


if __name__ == "__main__":
    main()
