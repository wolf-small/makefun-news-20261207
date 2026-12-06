#!/usr/bin/env python3
"""Render the Monday 7 December 2026 front page (1024x1024) with Pillow.

Build-time only: run locally to produce entry.png. The shipped main.py
never imports this file; it only copies the pre-rendered entry.png.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (155, 28, 28)
NAVY = (27, 58, 95)
GREY = (90, 90, 90)
RULE = (60, 60, 60)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_MAST = font("DejaVuSerif-Bold.ttf", 56)
F_DATE = font("LiberationSans-Bold.ttf", 17)
F_KICK = font("LiberationSans-Bold.ttf", 14)
F_LEAD_H = font("LiberationSerif-Bold.ttf", 29)
F_LEAD_B = font("LiberationSerif-Regular.ttf", 15)
F_SEC = font("LiberationSans-Bold.ttf", 15)
F_H = font("LiberationSerif-Bold.ttf", 14)
F_B = font("LiberationSerif-Regular.ttf", 10)
F_SRC = font("LiberationSans-Regular.ttf", 9)
F_BRIEF_H = font("LiberationSans-Bold.ttf", 12)
F_BRIEF_B = font("LiberationSans-Regular.ttf", 11)
F_FOOT = font("LiberationSans-Regular.ttf", 10)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, x, y, text, fnt, max_w, fill=INK, leading=4):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + leading
    return y


def story(draw, x, y, w, head, body, src):
    y = draw_text(draw, x, y, head, F_H, w, INK, 1)
    y = draw_text(draw, x, y, body, F_B, w, (35, 35, 35), 1)
    y = draw_text(draw, x, y, src, F_SRC, w, GREY, 1)
    return y + 3


def section_bar(draw, x, y, w, label, color):
    draw.rectangle([x, y, x + w, y + 22], fill=color)
    draw.text((x + 8, y + 3), label, font=F_SEC, fill=(255, 255, 255))
    return y + 28


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    inner = W - 2 * M

    # --- Masthead ---
    d.rectangle([M, 14, W - M, 18], fill=INK)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 24), title, font=F_MAST, fill=INK)
    sub = "Monday 7 December 2026  ·  World news in one page  ·  Wire to 00:15 UTC"
    sw = d.textlength(sub, font=F_DATE)
    d.text(((W - sw) / 2, 96), sub, font=F_DATE, fill=RED)
    d.rectangle([M, 122, W - M, 125], fill=INK)
    d.rectangle([M, 128, W - M, 129], fill=INK)

    # --- Lead story ---
    y = 138
    d.text((M, y), "LEAD STORY  ·  PAKISTAN", font=F_KICK, fill=RED)
    y += 20
    y = draw_text(d, M, y, "Eight hostages killed in attack on Pakistan copper-gold mine",
                  F_LEAD_H, 640, INK, 3)
    lead_body = ("Insurgents attacked the Reko Diq copper-gold project and killed eight "
                 "hostages; the operator suspended work at the mine. A huge car bomb was "
                 "used, a regional minister said.")
    y = draw_text(d, M, y + 2, lead_body, F_LEAD_B, 640, (30, 30, 30), 4)
    y = draw_text(d, M, y, "Sources: Dawn, 5 Dec 23:30 UTC; The New York Times, 6 Dec 2026.",
                  F_SRC, 640, GREY, 2)
    # Lead illustration: mine mountains + sun (simple scene, right of lead text)
    ix, iy, iw, ih = 692, 138, 304, 132
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(233, 224, 198), outline=INK, width=2)
    d.ellipse([ix + 218, iy + 14, ix + 262, iy + 58], fill=(214, 148, 42))
    d.polygon([(ix + 8, iy + ih - 8), (ix + 90, iy + 52), (ix + 172, iy + ih - 8)], fill=(122, 94, 58))
    d.polygon([(ix + 110, iy + ih - 8), (ix + 200, iy + 70), (ix + 296, iy + ih - 8)], fill=(94, 72, 44))
    d.rectangle([ix + 70, iy + ih - 34, ix + 130, iy + ih - 8], fill=(40, 40, 40))
    d.rectangle([ix, iy + ih - 20, ix + iw, iy + ih], fill=(18, 18, 18))
    d.text((ix + 8, iy + ih - 16), "Reko Diq mine, Balochistan", font=F_SRC, fill=(255, 255, 255))
    y = max(y, iy + ih) + 10
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 10

    # --- Top stories strip (2x2) ---
    d.text((M, y), "TOP STORIES OVERNIGHT", font=F_KICK, fill=NAVY)
    y += 20
    col_w = (inner - 16) // 2
    tops = [
        ("Tankers ablaze near Hormuz as Gulf shipping crisis deepens",
         "Iran said five tankers were on fire near the Strait of Hormuz; crew safety and oil routes are exposed.",
         "Source: Anadolu, 5 Dec; Horizon, 6 Dec 2026."),
        ("Russian strikes kill 12 in Ukraine; dam and crossing hit",
         "Strikes damaged the Kaniv dam area and a Dnipro crossing; Zaporizhzhia wounded were put at 29–40.",
         "Source: Interfax-Ukraine, 5 Dec; Objective Daily News, 6 Dec."),
        ("US carries out first military execution since 1961",
         "Former major Nidal Hasan was executed by firing squad at Fort Hood, Texas, the Army said.",
         "Source: Stars and Stripes, 5 Dec; NYT, 6 Dec 2026."),
        ("Israel: Hamas chief reported killed; coalition deadline looms",
         "Israel said it killed Hamas's military chief in Gaza as Gadi Eisenkot raced a midnight deadline to form a government.",
         "Source: Horizon, 6 Dec; NYT, 6 Dec 2026."),
    ]
    top_y = y
    for i, (h, b, s) in enumerate(tops):
        cx = M + (i % 2) * (col_w + 16)
        cy = top_y + (i // 2) * 76
        story(d, cx, cy, col_w, h, b, s)
    y = top_y + 156
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 10

    # --- Three columns ---
    c3 = (inner - 24) // 3
    xs = [M, M + c3 + 12, M + 2 * (c3 + 12)]
    world = [
        ("Drone hits Riyadh's Faisaliah Tower",
         "A drone struck the 267m tower a day after Houthis named it a target; no claim yet.",
         "Reuters via Objective Daily News, 6 Dec."),
        ("Gambia count narrows to a contest",
         "At 89.6% reporting Barrow led Darboe 39.1% to 35.2%; no winner declared.",
         "Alkamba Times via Objective Daily News, 6 Dec."),
        ("China–Philippines clash at sea",
         "Manila said China fired a water cannon at a Philippine ship in the latest row.",
         "Inquirer, 5 Dec; SimpleLife, 6 Dec."),
        ("Estonia shuts Russia border for six months",
         "Tallinn closed crossings after suspected sabotage on a defence firm.",
         "Briefing reports, 6 Dec 2026."),
        ("MI6 chief warns conflicts are merging",
         "Britain's spy chief urged stronger AI safeguards and said 600,000+ Russian troops killed.",
         "BBC, 5 Dec; Guardian Australia, 6 Dec."),
        ("Papua toll 62; Channel deaths; Bargny grief",
         "Indonesia put Papua deaths at 62; three migrants died in the Channel in two days.",
         "Horizon, 6 Dec 2026."),
    ]
    money = [
        ("Bitcoin claws back toward $45,000 after quantum scare",
         "BTC slid below $41,000, then recovered to $43,500–$45,000 on 6 Dec as OpenAI and Anthropic calmed crypto fears. Over $2bn in longs were liquidated.",
         "TradingView/CryptoBriefing, 6 Dec 12:39 UTC."),
        ("S&P 500 ends week down 1.47%",
         "Friday's close was stated whole at 7,297.07, down 1.47%, before futures reopened.",
         "Objective Daily News, 6 Dec."),
        ("Mercedes deal keeps German plants",
         "Mercedes-Benz and staff agreed a package to retain all German sites, linked to concessions.",
         "Company release, 5 Dec; Reuters."),
        ("India raises repo rate to 6%",
         "The RBI lifted its repo rate 50bp to 6% to address inflation.",
         "RBI decision reported 7 Dec 2026."),
        ("Lagarde named to lead World Economic Forum",
         "Outgoing ECB president Christine Lagarde was named WEF chief, if the ECB agrees.",
         "One Turn economy wire, 6 Dec."),
        ("AI-assisted hack hits Interac; US jobs fall",
         "Interac said <8,000 people were exposed; US employers cut 6,000 jobs in November.",
         "100.ca, 6 Dec; One Turn, 5 Dec."),
    ]
    sport = [
        ("Verstappen steals Abu Dhabi finale on penultimate lap",
         "Max Verstappen passed Oscar Piastri on lap 57 to win the F1 season finale; champion Kimi Antonelli took third on 442 points.",
         "Formula1.com classification, 6 Dec."),
        ("Australia's teen social ban hits 1.5m accounts",
         "Meta said 1.5 million under-16 accounts were removed in the ban's first year.",
         "ABC News, 6 Dec 2026."),
        ("Gaia releases 2-billion-star map",
         "ESA's Gaia released half its 11-year dataset, mapping about 2 billion stars.",
         "Science wire summary, 6 Dec."),
        ("Schumer to retire; Billie Holiday pardoned",
         "Senator Chuck Schumer will not seek another term in 2028; Trump posthumously pardoned Billie Holiday.",
         "NYT, 6 Dec; wire summary, 6 Dec."),
        ("India U19 women sweep England 5–0",
         "India beat England by seven wickets in Surat to complete a 5–0 T20 series win.",
         "Sports headlines, 7 Dec 2026."),
        ("Surfer killed in NSW shark attack",
         "A surfer in his 20s died in a shark attack on the NSW South Coast.",
         "Sydney Morning Herald, 6 Dec."),
    ]
    yy = section_bar(d, xs[0], y, c3, "WORLD", NAVY)
    for h, b, s in world:
        yy = story(d, xs[0], yy, c3, h, b, s)
    yy2 = section_bar(d, xs[1], y, c3, "MONEY & TECH", RED)
    # tiny BTC sparkline under first money story
    for idx, (h, b, s) in enumerate(money):
        yy2 = story(d, xs[1], yy2, c3, h, b, s)
        if idx == 0:
            pts = [(xs[1], yy2), (xs[1] + 60, yy2 - 4), (xs[1] + 120, yy2 + 14),
                   (xs[1] + 180, yy2 + 18), (xs[1] + 240, yy2 + 8), (xs[1] + c3 - 4, yy2 - 2)]
            d.line(pts, fill=RED, width=3)
            d.text((xs[1], yy2 + 20), "BTC: $76k Nov high → <$41k → ~$45k", font=F_SRC, fill=GREY)
            yy2 += 36
    yy3 = section_bar(d, xs[2], y, c3, "SPORT & SCIENCE", (40, 90, 50))
    for h, b, s in sport:
        yy3 = story(d, xs[2], yy3, c3, h, b, s)
    y = max(yy, yy2, yy3) + 4
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 10

    # --- Briefs digest ---
    d.text((M, y), "IN BRIEF — MONDAY WIRE & AHEAD TODAY (7 DEC)", font=F_KICK, fill=INK)
    y += 20
    briefs = [
        ("Monday data:", "Euro-area Q3 GDP (3rd est.), Japan GDP, BoE's Bailey speaks, Canada by-elections. Newsquawk, 7 Dec."),
        ("NWT briefing:", "Health officials brief MLAs Monday on child-care oversight. 100.ca, 7 Dec."),
        ("BoJ watch:", "Japan's central bank seen lifting policy rate 1.25% → 1.5% on 17–18 Dec. Reports, 7 Dec."),
        ("Rome meeting:", "Marine Le Pen and Giorgia Meloni to meet in Rome on cooperation. Headlines, 7 Dec."),
        ("MH370:", "Search for missing MH370 resumes, families say. Wire reports, 6–7 Dec."),
        ("El Niño:", "WMO warns record El Niño (+3.6°C anomaly) persists to Mar 2027. Briefing, 6 Dec."),
    ]
    bw = (inner - 16) // 2
    for i, (h, b) in enumerate(briefs):
        cx = M + (i % 2) * (bw + 16)
        cy = y + (i // 2) * 30
        txt = h + " " + b
        lines = wrap(d, txt, F_BRIEF_B, bw)
        d.text((cx, cy), "• " + lines[0], font=F_BRIEF_B, fill=INK)
        if len(lines) > 1:
            d.text((cx + 12, cy + 14), lines[1], font=F_BRIEF_B, fill=INK)
    y = y + 3 * 30 + 6
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 8
    foot = ("Every story above is a real reported story; source and date are named with each item. "
            "Stories dated 5–6 Dec are overnight wire into Monday 7 Dec 2026 (UTC).  ·  29 items on one page.")
    y = draw_text(d, M, y, foot, F_FOOT, inner, GREY, 3)

    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    if size > 1048576:  # 1 MiB gate: quantize and re-save
        img.quantize(colors=128).convert("RGB").save(OUT, format="PNG", optimize=True)
        size = os.path.getsize(OUT)
    print(f"wrote {OUT} ({size} bytes)")


if __name__ == "__main__":
    main()
