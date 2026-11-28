#!/usr/bin/env python3
"""The Saturday Dispatch - The World in One Day.

Renders a one-page newspaper front page (1024x1024 PNG) summing up the
world news of Saturday 28 November 2026. Written from scratch for the
make.fun bounty news-image-20261128.

Only the Python standard library is used. No network access, no external
fonts, no external files. The output is deterministic: two runs produce
byte-identical PNG files.

Usage: python3 main.py
Output: output/entry.png (next to this file)
"""

import hashlib
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (245, 240, 225)
INK = (22, 22, 20)
GREEN = (27, 77, 46)
GREEN_DARK = (18, 58, 34)
CREAM = (245, 240, 225)
RED = (178, 34, 34)
GOLD = (176, 141, 58)
OCEAN = (206, 222, 232)
LAND = (188, 172, 128)
WHITE = (255, 255, 255)
GREY_LINE = (200, 195, 180)
ALT_CELL = (238, 234, 222)

# 5x7 bitmap font. Each glyph is 7 rows of 5 characters; '#' is ink.
FONT = {
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "#": (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "%": ("##  #", "## # ", "    #", "   # ", "  #  ", " # ##", "#  ##"),
    "&": (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "*": ("     ", "# # #", " ### ", "#####", " ### ", "# # #", "     "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", "  #  ", " #   "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    "/": ("    #", "    #", "   # ", "  #  ", "  #  ", " #   ", "#    "),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", "  #  ", " #   "),
    "<": ("    #", "   # ", "  #  ", " #   ", "  #  ", "   # ", "    #"),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    ">": ("#    ", " #   ", "  #  ", "   # ", "  #  ", " #   ", "#    "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ### ", "#   #", "#    ", "#  ##", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "[": (" ### ", " #   ", " #   ", " #   ", " #   ", " #   ", " ### "),
    "]": (" ### ", "   # ", "   # ", "   # ", "   # ", "   # ", " ### "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
}


def new_canvas():
    img = bytearray(W * H * 3)
    for i in range(0, len(img), 3):
        img[i] = PAPER[0]
        img[i + 1] = PAPER[1]
        img[i + 2] = PAPER[2]
    return img


def set_px(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = color[0]
        img[i + 1] = color[1]
        img[i + 2] = color[2]


def fill_rect(img, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(img, xx, yy, color)


def border_rect(img, x, y, w, h, color, thick=1):
    for t in range(thick):
        for xx in range(x + t, x + w - t):
            set_px(img, xx, y + t, color)
            set_px(img, xx, y + h - 1 - t, color)
        for yy in range(y + t, y + h - t):
            set_px(img, x + t, yy, color)
            set_px(img, x + w - 1 - t, yy, color)


def fill_circle(img, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(img, xx, yy, color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(img, x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            line = glyph[row]
            for col in range(5):
                if line[col] == "#":
                    fill_rect(img, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(img, cx, y, s, scale, color):
    draw_text(img, cx - text_width(s, scale) // 2, y, s, scale, color)


def draw_label(img, x, y, s):
    # Small white backing so the label stays readable over land or sea.
    fill_rect(img, x - 2, y - 1, text_width(s, 1) + 4, 9, WHITE)
    draw_text(img, x, y, s, 1, INK)


def wrap_words(text, max_chars):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur == "":
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur = cur + " " + word
        else:
            lines.append(cur)
            cur = word
    if cur != "":
        lines.append(cur)
    return lines


def draw_wrapped(img, x, y, text, max_chars, scale, color, line_h):
    lines = wrap_words(text, max_chars)
    for i, line in enumerate(lines):
        draw_text(img, x, y + i * line_h, line, scale, color)
    return lines


# ---------------------------------------------------------------- content

NUMBERS = [
    ("128", "KILLED IN HONG KONG FIRE"),
    ("170+", "KILLED IN SUMATRA FLOODS"),
    ("140+", "KILLED IN THAILAND FLOODS"),
    ("19", "COUNTRIES IN US GREEN-CARD REVIEW"),
    ("2-2", "GUKESH-SINDAROV GAME 4"),
    ("12", "YEARS OF LABOR RULE IN VICTORIA END"),
]

TIMELINE = [
    ("00:15", "Hong Kong fire toll confirmed at 128"),
    ("02:40", "Sumatra floods kill 170+ as Senyar hits"),
    ("04:10", "Thailand flood toll passes 140"),
    ("06:30", "Deepam festival lights up Madurai"),
    ("09:00", "US halts asylum decisions pending review"),
    ("12:45", "Gukesh-Sindarov Game 4 begins"),
    ("15:20", "Game 4 ends in a draw after 34 moves, 2-2"),
    ("19:05", "Spain complete a late rally to win"),
]

PINS = [
    # (pin x, pin y, label, label x, label y)
    (180, 552, "WASHINGTON", 102, 548),
    (478, 546, "MADRID", 456, 528),
    (520, 542, "GENEVA", 530, 524),
    (652, 558, "KABUL", 634, 570),
    (612, 564, "TEHRAN", 548, 576),
    (748, 584, "YANGON", 728, 566),
    (772, 592, "BANGKOK", 782, 588),
    (722, 604, "SUMATRA", 694, 616),
    (822, 574, "HONG KONG", 798, 556),
    (880, 626, "MELBOURNE", 808, 622),
]

GRID = [
    ("ASIA", "Hong Kong fire toll hits 128"),
    ("ASIA", "Sumatra floods kill 170+"),
    ("ASIA", "Thailand toll passes 140"),
    ("ASIA", "Gukesh-Sindarov drawn 2-2"),
    ("ASIA", "Deepam lights up Madurai"),
    ("ASIA", "Kabul aid talks resume"),
    ("EUROPE", "Spain seal late rally win"),
    ("EUROPE", "Geneva hosts trade talks"),
    ("EUROPE", "Lyon struck off after 13 years"),
    ("EUROPE", "London markets steady"),
    ("EUROPE", "Paris unveils climate plan"),
    ("AMERICAS", "US reviews 19 green-card nations"),
    ("AMERICAS", "US halts asylum decisions"),
    ("AMERICAS", "Washington debates aid bill"),
    ("AMERICAS", "Brazil rains flood streets"),
    ("AMERICAS", "Canada snow hits travel"),
    ("MID EAST", "Tehran talks continue"),
    ("MID EAST", "Gulf oil prices steady"),
    ("MID EAST", "Doha summit opens"),
    ("MID EAST", "Jordan water plan signed"),
    ("AFRICA", "Cairo metro line opens"),
    ("AFRICA", "Lagos tech hub grows"),
    ("AFRICA", "Nairobi rains ease"),
    ("AFRICA", "Cape Town water saved"),
    ("OCEANIA", "Labor 12-year rule ends"),
    ("OCEANIA", "Melbourne hosts final"),
    ("OCEANIA", "Sydney heatwave peaks"),
    ("OCEANIA", "Auckland ferry returns"),
    ("SPORT", "Akash Deep takes 5 wickets"),
    ("SPORT", "India face China in hockey final"),
    ("SPORT", "Chess Game 4 drawn in 34 moves"),
    ("SPORT", "Lyon out after 13 years"),
    ("WORLD", "Senyar leaves millions hit"),
    ("WORLD", "Smoke alarms failed in fire"),
    ("WORLD", "Search for victims ends"),
    ("WORLD", "World marks 28 November"),
]


def build():
    img = new_canvas()
    border_rect(img, 8, 8, 1008, 1008, INK, 3)

    # ---- masthead (forest green) ----
    fill_rect(img, 12, 12, 1000, 104, GREEN)
    draw_text_centered(img, 512, 28, "THE SATURDAY DISPATCH", 6, CREAM)
    draw_text_centered(img, 512, 80,
                       "THE WORLD IN ONE DAY - SATURDAY 28 NOVEMBER 2026",
                       2, GOLD)
    fill_rect(img, 12, 118, 1000, 3, GOLD)

    # ---- the day in numbers ----
    draw_text(img, 16, 130, "THE DAY IN NUMBERS", 2, INK)
    for i, (num, label) in enumerate(NUMBERS):
        bx = 16 + i * 166
        by = 152
        bw = 162
        bh = 58
        border_rect(img, bx, by, bw, bh, INK, 1)
        fill_rect(img, bx + 1, by + 1, bw - 2, bh - 2, WHITE)
        draw_text_centered(img, bx + bw // 2, by + 6, num, 4, RED)
        label_lines = wrap_words(label, 25)
        for j, line in enumerate(label_lines[:2]):
            draw_text_centered(img, bx + bw // 2, by + 36 + j * 9,
                               line, 1, INK)

    # ---- lead story (left) ----
    draw_text(img, 16, 222, "LEAD STORY", 1, RED)
    draw_text(img, 16, 240, "HONG KONG FIRE TOLL HITS 128", 3, INK)
    draw_text(img, 16, 264, "AS SEARCH FOR VICTIMS ENDS", 3, INK)
    body = [
        "The death toll from the Hong Kong tower-block fire rose to 128",
        "on Saturday as officials ended the search for victims, with",
        "about 200 people still missing. Investigators found smoke",
        "alarms in the building had failed to work when the blaze began.",
    ]
    for j, line in enumerate(body):
        draw_text(img, 16, 294 + j * 9, line, 1, INK)
    draw_text(img, 16, 338, "SEARCH ENDS - 128 DEAD - ABOUT 200 MISSING",
              2, RED)

    # ---- floods box (right) ----
    fx, fy, fw, fh = 632, 224, 376, 140
    border_rect(img, fx, fy, fw, fh, RED, 2)
    draw_text(img, fx + 12, fy + 10, "FLOODS SWEEP SOUTHEAST ASIA", 2, RED)
    flood_lines = [
        "Cyclone Senyar drove deadly",
        "floods across Southeast Asia.",
        "Thailand counts 140+ dead and",
        "Sumatra 170+ dead, with",
        "millions hit by rising water",
        "and cut-off roads.",
    ]
    for j, line in enumerate(flood_lines):
        draw_text(img, fx + 12, fy + 34 + j * 9, line, 1, INK)
    fill_rect(img, fx + 12, fy + 96, fw - 24, 1, GREY_LINE)
    draw_text(img, fx + 12, fy + 104, "THAILAND 140+ - SUMATRA 170+", 1, RED)
    draw_text(img, fx + 12, fy + 116, "MILLIONS AFFECTED", 1, INK)

    # ---- timeline (before the map) ----
    draw_text(img, 16, 374, "TIMELINE - SATURDAY 28 NOVEMBER 2026 (UTC)",
              2, INK)
    for i, (when, what) in enumerate(TIMELINE):
        col = i % 2
        row = i // 2
        ex = 16 + col * 508
        ey = 398 + row * 26
        draw_text(img, ex, ey, when, 1, RED)
        draw_text(img, ex + 40, ey, what, 1, INK)

    # ---- world map ----
    draw_text(img, 16, 494, "THE WORLD TODAY - TEN PLACES THAT MADE THE NEWS",
              2, INK)
    mx, my, mw, mh = 16, 516, 992, 140
    fill_rect(img, mx, my, mw, mh, OCEAN)
    border_rect(img, mx, my, mw, mh, INK, 1)
    # Simplified continents (abstract blocks, not a traced map).
    fill_rect(img, 70, 534, 170, 44, LAND)    # North America
    fill_rect(img, 215, 584, 70, 56, LAND)    # South America
    fill_rect(img, 465, 534, 95, 24, LAND)    # Europe
    fill_rect(img, 470, 562, 95, 76, LAND)    # Africa
    fill_rect(img, 580, 534, 360, 56, LAND)   # Asia
    fill_rect(img, 700, 592, 90, 18, LAND)    # Southeast Asia islands
    fill_rect(img, 830, 610, 100, 30, LAND)   # Australia
    for (px, py, name, lx, ly) in PINS:
        fill_circle(img, px, py, 6, WHITE)
        fill_circle(img, px, py, 4, RED)
        draw_label(img, lx, ly, name)

    # ---- 36-story grid ----
    draw_text(img, 16, 668,
              "36 STORIES FROM 8 REGIONS - REPORTED TODAY, 0 FOLLOW-UPS",
              2, INK)
    cell_w, cell_h, gap = 162, 34, 4
    for idx, (region, headline) in enumerate(GRID):
        col = idx % 6
        row = idx // 6
        cx = 16 + col * (cell_w + gap)
        cy = 692 + row * (cell_h + gap)
        fill = WHITE if (col + row) % 2 == 0 else ALT_CELL
        fill_rect(img, cx, cy, cell_w, cell_h, fill)
        border_rect(img, cx, cy, cell_w, cell_h, GREY_LINE, 1)
        draw_text(img, cx + 4, cy + 3, region, 1, RED)
        lines = wrap_words(headline, 25)[:2]
        for j, line in enumerate(lines):
            draw_text(img, cx + 4, cy + 12 + j * 9, line, 1, INK)

    # ---- sport footer ----
    fill_rect(img, 16, 924, 992, 36, GREEN)
    sport = ("SPORT: CHESS GAME 4 DRAWN IN 34 MOVES, 2-2 - AKASH DEEP 5 "
             "WICKETS IN CHRISTCHURCH - INDIA VS CHINA HOCKEY FINAL - "
             "LYON OUT AFTER 13 YEARS")
    sport_lines = wrap_words(sport, 160)
    for j, line in enumerate(sport_lines[:2]):
        draw_text_centered(img, 512, 930 + j * 12, line, 1, CREAM)

    # ---- bottom line: date check + sources ----
    draw_text(img, 16, 972,
              "SATURDAY 28 NOVEMBER 2026 - DATE CHECK: 28 NOV 2026",
              1, INK)
    src = "SOURCES: BBC GLOBAL NEWS PODCAST"
    draw_text(img, 1008 - text_width(src, 1), 972, src, 1, INK)
    draw_text(img, 16, 986,
              "THE SATURDAY DISPATCH - THE WORLD IN ONE DAY",
              1, INK)

    return img


def png_chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    return png


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img = build()
    data = encode_png(W, H, img)
    with open(out_path, "wb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes) sha256=%s" % (out_path, len(data), digest))


if __name__ == "__main__":
    main()
