#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 28 November 2026.

A one-day world news front page, drawn from scratch with the Python
standard library only. No network, no clock, no randomness: two runs
write byte-identical PNG files.

Layout (1024x1024, warm paper):
  masthead  -> navy band, title + gold date line
  lead      -> Afghanistan school blast, full width, pictogram left
  grid 3x2  -> Ukraine / Gulf / Gaza / Taiwan / Victoria / Spain
  also today-> navy strip with six short briefs
  footer    -> date line repeated small
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
PAPER2 = (238, 232, 216)
INK = (20, 26, 36)
NAVY = (16, 36, 62)
NAVY2 = (24, 52, 86)
GOLD = (201, 162, 39)
GOLD_LT = (226, 190, 92)
RED = (172, 32, 32)
TEAL = (18, 96, 92)
GREY = (110, 112, 116)
LINE = (196, 188, 168)
WHITE = (255, 255, 255)
CREAM = (250, 247, 238)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, written as strings, top row first.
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
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("10001", "10010", "00010", "00100", "01000", "10010", "10001"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def glyph(ch):
    return FONT.get(ch, ("00000",) * 7)


def text_w(s, scale):
    """Pixel width of s at the given scale (6 units per char cell)."""
    return len(s) * 6 * scale


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=2):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = math.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
                if abs(d - r) <= t / 2.0:
                    self.set(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        """Filled triangle via scanline over its bounding box."""
        minx = min(x0, x1, x2)
        maxx = max(x0, x1, x2)
        miny = min(y0, y1, y2)
        maxy = max(y0, y1, y2)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(xx, yy, c)

    def star(self, cx, cy, r, c, n=12):
        """Starburst: n rays out of a centre point."""
        for k in range(n):
            ang = 2 * math.pi * k / n
            self.line(cx, cy, int(cx + r * math.cos(ang)),
                      int(cy + r * math.sin(ang)), c, 3)

    def char(self, x, y, ch, scale, c):
        rows = glyph(ch)
        for r in range(7):
            row = rows[r]
            for col in range(5):
                if row[col] == "1":
                    self.fill(x + col * scale, y + r * scale,
                              scale, scale, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            if ch == " ":
                cx += 6 * scale
                continue
            self.char(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        """Centred text."""
        self.text(cx - text_w(s.upper(), scale) // 2, y, s, scale, c)

    def para(self, x, y, s, max_w, scale, c, lh=None):
        """Wrapped paragraph; returns y just below the last line."""
        if lh is None:
            lh = 9 * scale
        for ln in wrap(s.upper(), max_w, scale):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# --------------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    row_bytes = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        start = y * row_bytes
        raw += cv.px[start:start + row_bytes]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# --------------------------------------------------------------- pictograms
# Small geometric scenes, one per story. All coordinates are relative
# to a (cx, cy) centre and a unit u so each icon scales cleanly.

def icon_school(cv, cx, cy, u, c):
    # Schoolhouse with a blast starburst above the roof.
    w = 22 * u
    h = 12 * u
    x0 = cx - w // 2
    y0 = cy - h // 2 + 3 * u
    cv.tri(x0 - 2 * u, y0, x0 + w // 2, y0 - 7 * u,
           x0 + w + 2 * u, y0, c)
    cv.fill(x0, y0, w, h, c)
    cv.fill(cx - 2 * u, y0 + 5 * u, 4 * u, 7 * u, PAPER)
    cv.fill(x0 + 3 * u, y0 + 2 * u, 4 * u, 4 * u, PAPER)
    cv.fill(x0 + w - 7 * u, y0 + 2 * u, 4 * u, 4 * u, PAPER)
    cv.star(cx + 13 * u, cy - 13 * u, 9 * u, RED, 10)
    cv.disc(cx + 13 * u, cy - 13 * u, 3 * u, RED)


def icon_drone(cv, cx, cy, u, c):
    # Quad-rotor drone seen from above, over a dashed front line.
    cv.fill(cx - 8 * u, cy - 2 * u, 16 * u, 4 * u, c)
    cv.fill(cx - 2 * u, cy - 8 * u, 4 * u, 16 * u, c)
    cv.disc(cx, cy, 4 * u, c)
    for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8)):
        cv.ring(cx + dx * u, cy + dy * u, 4 * u, c, 2)
        cv.line(cx + dx * u - 5 * u, cy + dy * u,
                cx + dx * u + 5 * u, cy + dy * u, c, 2)
    for k in range(7):
        cv.fill(cx - 30 * u + k * 9 * u, cy + 16 * u, 5 * u, 2 * u, RED)


def icon_missile(cv, cx, cy, u, c):
    # Interceptor arc meeting a diagonal missile; a shield below.
    cv.line(cx - 14 * u, cy + 10 * u, cx + 2 * u, cy - 12 * u, c, 3)
    cv.tri(cx + 2 * u, cy - 12 * u, cx + 8 * u, cy - 2 * u,
           cx - 2 * u, cy - 4 * u, RED)
    cv.line(cx - 16 * u, cy + 4 * u, cx - 8 * u, cy + 12 * u, c, 3)
    cv.line(cx - 4 * u, cy + 14 * u, cx + 4 * u, cy + 14 * u, c, 3)
    cv.line(cx + 4 * u, cy + 14 * u, cx + 12 * u, cy + 6 * u, c, 3)
    cv.disc(cx + 14 * u, cy + 2 * u, 3 * u, GOLD)


def icon_medics(cv, cx, cy, u, c):
    # Medical cross inside a ring, on a stretcher line.
    cv.ring(cx, cy - 2 * u, 13 * u, c, 3)
    cv.fill(cx - 3 * u, cy - 10 * u, 6 * u, 16 * u, RED)
    cv.fill(cx - 8 * u, cy - 5 * u, 16 * u, 6 * u, RED)
    cv.line(cx - 18 * u, cy + 14 * u, cx + 18 * u, cy + 14 * u, c, 3)


def icon_ballot(cv, cx, cy, u, c):
    # Ballot box with a tick above it.
    cv.fill(cx - 12 * u, cy - 2 * u, 24 * u, 14 * u, c)
    cv.fill(cx - 12 * u, cy - 2 * u, 24 * u, 3 * u, NAVY2)
    cv.fill(cx - 3 * u, cy - 2 * u, 6 * u, 2 * u, PAPER)
    cv.line(cx - 10 * u, cy - 8 * u, cx - 2 * u, cy + 2 * u, RED, 3)
    cv.line(cx - 2 * u, cy + 2 * u, cx + 14 * u, cy - 14 * u, RED, 3)


def icon_parliament(cv, cx, cy, u, c):
    # Parliament building: pediment, columns, steps.
    cv.tri(cx - 16 * u, cy - 8 * u, cx, cy - 18 * u,
           cx + 16 * u, cy - 8 * u, c)
    for k in range(4):
        cv.fill(cx - 14 * u + k * 8 * u, cy - 6 * u, 3 * u, 14 * u, c)
    cv.fill(cx - 18 * u, cy + 8 * u, 36 * u, 3 * u, c)
    cv.fill(cx - 20 * u, cy + 12 * u, 40 * u, 3 * u, c)
    cv.disc(cx, cy - 1 * u, 2 * u, GOLD)


def icon_flag_vote(cv, cx, cy, u, c):
    # Ballot box with three stripes (a flag) behind it.
    cv.fill(cx - 18 * u, cy - 14 * u, 36 * u, 5 * u, RED)
    cv.fill(cx - 18 * u, cy - 9 * u, 36 * u, 5 * u, GOLD)
    cv.fill(cx - 18 * u, cy - 4 * u, 36 * u, 5 * u, NAVY2)
    cv.fill(cx - 10 * u, cy - 2 * u, 20 * u, 14 * u, c)
    cv.fill(cx - 10 * u, cy - 2 * u, 20 * u, 3 * u, NAVY2)
    cv.line(cx - 8 * u, cy - 8 * u, cx - 2 * u, cy + 2 * u, RED, 3)
    cv.line(cx - 2 * u, cy + 2 * u, cx + 10 * u, cy - 12 * u, RED, 3)


ICONS = {
    "school": icon_school,
    "drone": icon_drone,
    "missile": icon_missile,
    "medics": icon_medics,
    "ballot": icon_ballot,
    "parliament": icon_parliament,
    "flag_vote": icon_flag_vote,
}


# ------------------------------------------------------------------- layout
def masthead(cv):
    cv.fill(0, 0, W, 118, NAVY)
    cv.hline(0, 118, W, GOLD, 4)
    cv.text_c(W // 2, 20, "THE WORLD IN ONE DAY", 5, WHITE)
    cv.text_c(W // 2, 76, "SATURDAY 28 NOVEMBER 2026", 3, GOLD_LT)
    cv.hline(24, 108, 130, GOLD, 2)
    cv.hline(W - 154, 108, 130, GOLD, 2)


def lead(cv, x, y, w, h):
    cv.fill(x, y, w, h, CREAM)
    cv.frame(x, y, w, h, NAVY, 3)
    # Pictogram panel on the left.
    pw = 250
    cv.fill(x + 3, y + 3, pw - 6, h - 6, PAPER2)
    cv.vline(x + pw, y + 3, h - 6, LINE, 2)
    icon_school(cv, x + pw // 2, y + h // 2 + 6, 3, NAVY)
    cv.text_c(x + pw // 2, y + h - 30, "ASADABAD, KUNAR", 1, GREY)
    # Text on the right.
    tx = x + pw + 20
    tw = w - pw - 40
    cv.text(tx, y + 18, "AFGHANISTAN - KUNAR", 2, RED)
    yy = y + 48
    for ln in wrap("BLAST BESIDE SCHOOL KILLS SEVEN PUPILS",
                   tw, 3):
        cv.text(tx, yy, ln, 3, INK)
        yy += 30
    yy += 6
    yy = cv.para(tx, yy,
                 "An explosives depot beside a middle school in "
                 "Asadabad explodes. About 100 are hurt.",
                 tw, 2, INK, lh=20)
    cv.hline(tx, y + h - 26, tw, LINE, 2)
    cv.text(tx, y + h - 20, "AP - REUTERS, SATURDAY MORNING", 1, GREY)


def card(cv, x, y, w, h, kicker, headline, deck, icon, kcol=RED):
    cv.fill(x, y, w, h, CREAM)
    cv.frame(x, y, w, h, NAVY, 2)
    # Icon strip at the top of the card.
    ih = 76
    cv.fill(x + 2, y + 2, w - 4, ih, PAPER2)
    icy = y + 2 + ih // 2 + (6 if icon == "school" else 0)
    ICONS[icon](cv, x + w // 2, icy, 2, NAVY)
    cv.hline(x + 2, y + 2 + ih, w - 4, LINE, 2)
    yy = y + 2 + ih + 12
    cv.text(x + 14, yy, kicker, 2, kcol)
    yy += 24
    for ln in wrap(headline, w - 28, 2):
        cv.text(x + 14, yy, ln, 2, INK)
        yy += 22
    yy += 4
    cv.para(x + 14, yy, deck, w - 28, 2, INK, lh=19)


def also_today(cv, x, y, w, h):
    cv.fill(x, y, w, h, NAVY)
    cv.text(x + 16, y + 12, "ALSO TODAY", 2, GOLD_LT)
    cv.hline(x + 16, y + 36, w - 32, GOLD, 2)
    briefs = [
        ("MYANMAR", "Army air strike on a village school kills at "
         "least 30, opposition says."),
        ("UNITED STATES", "United Fidelity Bank shut - the biggest US "
         "bank failure since April 2024. FDIC cost $1.83bn."),
        ("KENYA", "Doomsday cult leader Paul Mackenzie guilty of "
         "the manslaughter of 123 followers."),
        ("PERU", "Air force helicopter crashes in the VRAEM valley "
         "on a rescue mission. Eight killed."),
        ("UGANDA", "Africa's first trial of an mRNA vaccine against "
         "the Bundibugyo strain of Ebola begins."),
        ("BLACK FRIDAY", "Shoppers turn to AI to hunt the best deals "
         "as the holiday season opens."),
    ]
    col_w = (w - 32) // 3
    for i, (kick, txt) in enumerate(briefs):
        bx = x + 16 + (i % 3) * col_w
        by = y + 48 + (i // 3) * 44
        cv.text(bx, by, kick, 2, GOLD_LT)
        cv.para(bx, by + 20, txt, col_w - 18, 1, WHITE, lh=12)


def build():
    cv = Canvas(W, H, PAPER)
    masthead(cv)
    lead(cv, 24, 130, W - 48, 192)
    gx, gy = 24, 334
    cw = (W - 48 - 2 * 16) // 3
    ch = 252
    cards = [
        ("UKRAINE", "RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
         "Moscow says 1,246 drones downed overnight. Kyiv "
         "offers a Black Sea ceasefire.",
         "drone"),
        ("THE GULF", "MISSILE OVER RIYADH SHOT DOWN",
         "Saudi defences destroy a Houthi missile over "
         "Riyadh, the third in 72 hours.",
         "missile"),
        ("GAZA", "TWO MSF STAFF KILLED IN GAZA CITY",
         "Two charity guards die in a strike outside a Gaza "
         "clinic. Israel confirms it.",
         "medics"),
        ("TAIWAN", "TAIWAN VOTES AS CHINA SENDS WARPLANES",
         "Local elections in 22 cities and counties as China "
         "flies 33 warplanes nearby.",
         "ballot"),
        ("AUSTRALIA", "LIBERALS END 12 YEARS OF LABOR RULE",
         "Landslide in Victoria. Jess Wilson set to be the "
         "first woman premier elected by voters.",
         "parliament"),
        ("SPAIN", "SPAIN VOTES ON SUNDAY AS RIGHT LEADS",
         "Snap vote looms as the People's Party leads. "
         "Fourteen migrants die off the Canary Islands.",
         "flag_vote"),
    ]
    for i, (kick, head, deck, icon) in enumerate(cards):
        cx = gx + (i % 3) * (cw + 16)
        cy = gy + (i // 3) * (ch + 12)
        card(cv, cx, cy, cw, ch, kick, head, deck, icon)
    also_today(cv, 24, 862, W - 48, 148)
    cv.text_c(W // 2, 1014, "THE WORLD IN ONE DAY - SATURDAY 28 NOVEMBER 2026",
              1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
