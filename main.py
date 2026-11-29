#!/usr/bin/env python3
"""news-image-20261128-v1: The World Today - Saturday 28 November 2026.

Draws a dense newspaper front page summing up the world news of
Saturday 28 November 2026 and writes it to /output/entry.png.

Pure standard library: the page is drawn pixel by pixel with an
embedded 5x7 bitmap font and encoded as PNG with zlib + struct.
No network, no randomness, no timestamps in the output - two runs
produce byte-identical files.

Layout: masthead, a UTC timeline strip, one lead story, and a
three-column grid of short stories. Every story happened or was
first reported on 28 November 2026, carries its source printed
directly underneath, and a CONFIRMED / CLAIM tag on its fact status.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, written for this entry. Each glyph is 7 rows of
# 5 characters ('#' would be ink; here '1' marks an ink pixel).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * char_width(scale) - scale


# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = color * (x1 - x0)
            self.pix[base:base + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch, BLANK)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            self.draw_char(ch, cx, y, scale, color)
            cx += char_width(scale)
        return cx

    def text_centered(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def wrap(self, s, max_width, scale):
        """Greedy word wrap; returns list of lines that fit max_width."""
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return out

# ------------------------------------------------------------- colours
PAPER = bytes((248, 244, 232))
WHITE = bytes((255, 255, 255))
INK = bytes((26, 26, 26))
NAVY = bytes((20, 33, 61))
RED = bytes((185, 28, 28))
GREY = bytes((90, 90, 90))
GREEN = bytes((22, 101, 52))
AMBER = bytes((146, 64, 14))
LEADBG = bytes((255, 255, 255))

# ------------------------------------------------------------- stories
# Every story happened or was first reported on Saturday 28 Nov 2026.
# Tag: CONFIRMED = reported as established fact; CLAIM = a party's
# claim, reported as such, not yet independently confirmed.
# Stories are listed in priority order; the layout trims from the
# end if the page ever runs out of room (it does not for this set).
LEAD = {
    "kicker": "GULF - RIYADH",
    "headline": "HOUTHIS STRIKE RIYADH AIRPORT AND REFINERY",
    "summary": (
        "Houthis claim strikes on Riyadh airport and Aramco's Jazan "
        "refinery. Saudi defences say they intercepted the missiles."
    ),
    "source": "REUTERS",
    "tag": "CLAIM",
}

# (kicker, headline, source, tag) - headlines kept to one line each.
STORIES = [
    ("MYANMAR - MAGWAY", "SCHOOL STRIKE KILLS 30", "REUTERS", "CLAIM"),
    ("GAZA - GAZA CITY", "STRIKE KILLS 2 MSF STAFF", "AL JAZEERA", "CONFIRMED"),
    ("GAZA - BRUSSELS", "EU DEMANDS GAZA AID ACCESS", "AL JAZEERA", "CONFIRMED"),
    ("ISRAEL - JERUSALEM", "NETANYAHU OFFERS ROTATION", "REUTERS", "CONFIRMED"),
    ("ISRAEL - TEL AVIV", "EISENKOT OFFERS TALKS NOW", "AL JAZEERA", "CONFIRMED"),
    ("UKRAINE - KYIV", "LIBYA STRIKE UNCOORDINATED", "REUTERS", "CONFIRMED"),
    ("RUSSIA - MOSCOW", "RUSSIA DOWNS 1,246 DRONES", "STANDARD TOPIC", "CLAIM"),
    ("RUSSIA - ROSTOV", "FIRE NEAR ROSTOV REFINERY", "KYIV INDEPENDENT", "CONFIRMED"),
    ("IRAN - TEHRAN", "IRAN 'USED STARLINK' VS US", "WASHINGTON POST", "CLAIM"),
    ("IRAN - TEHRAN", "IRAN 'DOWNS US DRONE'", "STANDARD TOPIC", "CLAIM"),
    ("IRAN - TEHRAN", "HORMUZ SHUT TO US SHIPS", "STANDARD TOPIC", "CLAIM"),
    ("IRAN - TEHRAN", "IRAN WARNS IRAQ OVER US", "REUTERS", "CONFIRMED"),
    ("SPAIN - MADRID", "FAR RIGHT EYES SPAIN POWER", "STANDARD TOPIC", "CONFIRMED"),
    ("SPAIN - CANARIES", "14 DEAD ON MIGRANT BOAT", "REUTERS", "CONFIRMED"),
    ("GREECE - CRETE", "2 DEAD, 41 SAVED OFF CRETE", "REUTERS", "CONFIRMED"),
    ("FRANCE - PARIS", "FRANCE MARCHES DRAW FEWER", "REUTERS", "CONFIRMED"),
    ("ALBANIA - TIRANA", "STUDENTS CLASH IN TIRANA", "REUTERS", "CONFIRMED"),
    ("TAIWAN - TAIPEI", "OPPOSITION WINS TAIPEI", "AL JAZEERA", "CONFIRMED"),
    ("TAIWAN - TAIPEI", "NUCLEAR VOTE IN TAIWAN", "HORIZON", "CONFIRMED"),
    ("AFGHANISTAN - KUNAR", "SCHOOL BLAST KILLS 10", "BBC", "CONFIRMED"),
    ("PERU - LIMA", "8 DIE IN HELICOPTER CRASH", "BBC", "CONFIRMED"),
    ("TURKEY - ISTANBUL", "OPPOSITION TV 'DESTROYED'", "BBC", "CLAIM"),
    ("FALKLANDS - LONDON", "FALKLANDS OIL BID REJECTED", "BBC", "CONFIRMED"),
    ("PARAGUAY - ASUNCION", "EX-MINISTER HELD OVER BANK", "AL JAZEERA", "CONFIRMED"),
    ("MEXICO - MEXICO CITY", "ALBANESE ARRIVES IN MEXICO", "REUTERS", "CONFIRMED"),
    ("COSTA RICA - SAN JOSE", "ALBANESE LEAVES COSTA RICA", "AL JAZEERA", "CONFIRMED"),
    ("INDIA - NEW DELHI", "INDIA-DENMARK 5-YEAR PLAN", "STANDARD TOPIC", "CONFIRMED"),
    ("SOUTH KOREA - SEOUL", "SEOUL EYES KIM CHINA TRIP", "STANDARD TOPIC", "CLAIM"),
    ("MARKETS - NEW YORK", "BEST WEEK SINCE 2008", "BARRON'S", "CONFIRMED"),
    ("MARKETS - NEW YORK", "ONLINE SALES HIT $13.1BN", "REUTERS", "CONFIRMED"),
    ("MARKETS - PARIS", "S&P CUTS FRANCE OUTLOOK", "S&P GLOBAL", "CONFIRMED"),
    ("MARKETS - LONDON", "SILVER JUMPS 10%, GOLD UP", "BARRON'S", "CONFIRMED"),
    ("TECH - SAN FRANCISCO", "OPENAI COUNTERSUES APPLE", "BBC", "CONFIRMED"),
    ("TECH - WALLDORF", "SAP WEIGHS 10,000 JOB CUTS", "GLOBAL ADVISORS", "CLAIM"),
    ("TECH - WASHINGTON", "AIR FORCE CLOUD 'HACKED'", "FRANCE 24", "CLAIM"),
    ("TECH - NEW YORK", "DELL UP 6.7% ON CHIP PAUSE", "YAHOO FINANCE", "CONFIRMED"),
    ("TECH - NEW YORK", "ANTHROPIC HOLDS NEAR $83", "SIMPLY WALL ST", "CONFIRMED"),
    ("CRYPTO - NEW YORK", "TRUMP TOKEN FALLS 50%", "REUTERS", "CONFIRMED"),
    ("BUSINESS - OSLO", "NORSE ATLANTIC BANKRUPT", "GLOBAL ADVISORS", "CONFIRMED"),
    ("BUSINESS - LONDON", "COKE HBC SEALS $2.6BN DEAL", "GLOBAL ADVISORS", "CONFIRMED"),
    ("US - IOWA", "IOWA WATER HAS NO LEAD", "REUTERS", "CONFIRMED"),
    ("US - NEW YORK", "AI SHOPPERS HUNT BARGAINS", "REUTERS", "CONFIRMED"),
    ("UK - LONDON", "DWP CONFIRMS CYBER ATTACK", "BBC", "CONFIRMED"),
    ("UK - LONDON", "CAMILLA PRAISES READING", "BBC", "CONFIRMED"),
    ("UK - LONDON", "KATE FILM ON CANCER FIGHT", "REUTERS", "CONFIRMED"),
    ("UK - LONDON", "'POISON SELLER' SAYS SORRY", "BBC", "CONFIRMED"),
    ("SPORT - MANCHESTER", "BRENTFORD ROUT MAN UTD 4-0", "BBC", "CONFIRMED"),
    ("SPORT - DUSSELDORF", "KABAYEL KEEPS WBC BELT", "REUTERS", "CONFIRMED"),
    ("SPORT - LOS ANGELES", "MEXICO REACH WORLD CUP", "REUTERS", "CONFIRMED"),
    ("SPORT - DOHA", "QATAR GP QUALIFYING DONE", "ESSENTIALLY SPORTS", "CONFIRMED"),
    ("SPORT - BOLOGNA", "GB FACE SPAIN IN DAVIS CUP", "ESSENTIALLY SPORTS", "CONFIRMED"),
    ("HEALTH - STOCKHOLM", "ADHD DIAGNOSES RE-ASSESSED", "BBC", "CONFIRMED"),
    ("HEALTH - KAMPALA", "UGANDA EBOLA VACCINE TRIAL", "AL JAZEERA", "CONFIRMED"),
    ("SUDAN - KHARTOUM", "KHARTOUM CLEAN-UP STARTS", "AL JAZEERA", "CONFIRMED"),
    ("HONDURAS - TEGUCIGALPA", "BUS CRASH KILLS 9", "REUTERS", "CONFIRMED"),
    ("US - WASHINGTON", "JETS CLIP WINGS AT REAGAN", "BBC", "CONFIRMED"),
    ("TECH - NEW YORK", "THE AI RACE TO CLONE GTA 6", "BBC", "CONFIRMED"),
    ("SPORT - ORLANDO", "BRONSON REED DIES AGED 38", "BBC", "CONFIRMED"),
    ("GERMANY - BERLIN", "INDIAN WORKERS AID GERMANY", "DW", "CONFIRMED"),
]

TIMELINE_HOURS = ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "24:00"]
TIMELINE_ZONES = ["ASIA WAKES", "EUROPE MIDDAY", "AMERICAS EVENING"]

# Layout constants (all in pixels).
MX = 28                      # page margin
CW = W - 2 * MX              # content width
GAP = 14                     # column gap
COL_W = (CW - 2 * GAP) // 3  # grid column width
GRID_TOP = 276
FOOTER_Y = 996
GRID_H = FOOTER_Y - GRID_TOP


def tag_box(cv, x, y, tag):
    color = GREEN if tag == "CONFIRMED" else AMBER
    w = text_width(tag, 1) + 10
    cv.rect(x, y, w, 13, color)
    cv.text(tag, x + 5, y + 3, 1, WHITE)
    return w


def story_height(cv, story):
    """Height in pixels of one grid story block at COL_W.

    Geometry (single source of truth, shared with draw_story):
    kicker row 7 + 1 gap, headline lines 14 each with a 2px gap
    between lines, 1 gap, source row 7, bottom gap 3.
    """
    _kicker, headline, _source, _tag = story
    lines = cv.wrap(headline, COL_W, 2)
    n = len(lines)
    return 8 + 14 * n + 2 * (n - 1) + 1 + 7 + 3


def flow_columns(cv, stories):
    """Split stories across 3 columns in order; trim from the end
    (lowest priority) while any column is taller than GRID_H."""
    stories = list(stories)
    while True:
        cols = [[], [], []]
        heights = [0, 0, 0]
        col = 0
        for st in stories:
            h = story_height(cv, st)
            if col < 2 and heights[col] + h > GRID_H and heights[col] > 0:
                col += 1
            cols[col].append(st)
            heights[col] += h
        if heights[2] <= GRID_H:
            return cols, heights
        stories = stories[:-1]
        if not stories:
            raise SystemExit("no stories fit the page")


def draw_story(cv, x, y, story):
    kicker, headline, source, tag = story
    lines = cv.wrap(headline, COL_W, 2)
    cv.text(kicker, x, y, 1, RED)
    tag_box(cv, x + COL_W - (text_width(tag, 1) + 10), y - 1, tag)
    hy = y + 8
    for i, ln in enumerate(lines):
        cv.text(ln, x, hy + i * 16, 2, INK)
    src_y = hy + (len(lines) - 1) * 16 + 14 + 1
    cv.text("SOURCE: " + source, x, src_y, 1, GREY)
    return y + story_height(cv, story)


def main():
    cv = Canvas(W, H, PAPER)
    cols, heights = flow_columns(cv, STORIES)
    n_grid = sum(len(c) for c in cols)
    n_total = n_grid + 1  # + lead story

    # ---- masthead
    y = 14
    cv.text_centered("THE WORLD TODAY", W // 2, y, 6, NAVY)
    y += 7 * 6 + 6
    cv.hline(MX, y, CW, RED, 4)
    y += 10
    cv.text_centered("SATURDAY 28 NOVEMBER 2026", W // 2, y, 3, RED)
    y += 7 * 3 + 6
    cv.text_centered("%d STORIES FROM ONE DAY - SOURCES AS SHOWN" % n_total,
                     W // 2, y, 1, GREY)

    # ---- UTC timeline strip
    strip_y = 112
    cv.rect(MX, strip_y, CW, 40, NAVY)
    cv.text("UTC", MX + 8, strip_y + 6, 2, WHITE)
    for i, hr in enumerate(TIMELINE_HOURS):
        hx = MX + 70 + i * (CW - 90) // 6
        cv.vline(hx, strip_y + 6, 28, WHITE, 1)
        cv.text(hr, hx - text_width(hr, 1) // 2, strip_y + 22, 1, WHITE)
    zone_w = (CW - 70) // 3
    for i, zn in enumerate(TIMELINE_ZONES):
        cv.text(zn, MX + 70 + i * zone_w + 8, strip_y + 6, 1,
                bytes((180, 200, 230)))

    # ---- lead story
    lead_y = 162
    lead_h = 108
    cv.rect(MX, lead_y, CW, lead_h, INK)
    cv.rect(MX + 1, lead_y + 1, CW - 2, lead_h - 2, LEADBG)
    lx = MX + 14
    ly = lead_y + 10
    cv.text(LEAD["kicker"], lx, ly, 2, RED)
    tag_box(cv, lx + CW - 28 - (text_width(LEAD["tag"], 1) + 10), ly - 2,
            LEAD["tag"])
    ly += 7 * 2 + 5
    for ln in cv.wrap(LEAD["headline"], CW - 28, 3)[:2]:
        cv.text(ln, lx, ly, 3, NAVY)
        ly += 7 * 3 + 3
    for ln in cv.wrap(LEAD["summary"], CW - 28, 2)[:2]:
        cv.text(ln, lx, ly, 2, INK)
        ly += 7 * 2 + 2
    cv.text("SOURCE: " + LEAD["source"], lx, ly + 2, 2, GREY)

    # ---- story grid: 3 columns, in order
    for ci, col in enumerate(cols):
        col_x = MX + ci * (COL_W + GAP)
        slot_y = GRID_TOP
        for st in col:
            slot_y = draw_story(cv, col_x, slot_y, st)

    # ---- footer
    cv.hline(MX, FOOTER_Y, CW, NAVY, 2)
    cv.text("ALL STORIES REPORTED ON SATURDAY 28 NOVEMBER 2026 - "
            "SOURCES AS SHOWN", MX, FOOTER_Y + 7, 1, GREY)
    cv.text("MAKE.FUN NEWS-IMAGE-20261128", MX + CW -
            text_width("MAKE.FUN NEWS-IMAGE-20261128", 1), FOOTER_Y + 7, 1,
            GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote %s (%d stories: 1 lead + %d grid, cols %d/%d/%d)" % (
        path, n_total, n_grid, len(cols[0]), len(cols[1]), len(cols[2])))


if __name__ == "__main__":
    main()
