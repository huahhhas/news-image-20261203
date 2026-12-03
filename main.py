#!/usr/bin/env python3
"""news-image-20261203: sum up Thursday 3 December 2026 world news in one
1024x1024 PNG newspaper front page. Standard library only, fully
deterministic (no randomness, no time, no network). Run: python3 main.py
Writes /output/entry.png and a local copy entry.png next to this file.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink. Uppercase only; text is
# upper-cased before drawing.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}
UNKNOWN = ("11111", "10001", "10001", "10001", "10001", "10001", "11111")

# ---------------------------------------------------------------- colours
PAPER   = (247, 242, 231)
INK     = (22, 22, 28)
NAVY    = (18, 33, 61)
NAVY2   = (28, 52, 92)
RED     = (178, 34, 34)
DARKRED = (122, 20, 20)
GOLD    = (201, 162, 39)
TEAL    = (14, 116, 118)
TEALDK  = (8, 74, 76)
SAFFRON = (214, 110, 26)
GREEN   = (34, 120, 60)
BLUE    = (30, 80, 140)
WHITE   = (255, 255, 255)
GREY    = (120, 118, 110)
LGREY   = (210, 205, 192)
SKY     = (186, 214, 228)
WAVE    = (24, 130, 160)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=2):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # scanline fill
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx_, cy_) = ys
        def interp(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy_ + 1):
            if y < by:
                xa, xb = interp(y, (ax, ay), (bx, by)), interp(y, (ax, ay), (cx_, cy_))
            else:
                xa, xb = interp(y, (bx, by), (cx_, cy_)), interp(y, (ax, ay), (cx_, cy_))
            self.hline(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, c)

    def semicircle(self, cx, cy, r, c):
        # upper half disc
        for yy in range(cy - r, cy + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

# ---------------------------------------------------------------- text
def text_width(s, scale):
    return (len(s) * 6 - 1) * scale

def draw_text(cv, x, y, s, color, scale=2):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, UNKNOWN)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx

def draw_centered(cv, cx, y, s, color, scale=2):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, color, scale)

def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- illustrations
def draw_train_scene(cv, x, y, w, h):
    """Beijing: armoured train arriving under a red-gold sky, skyline behind."""
    cv.fill_rect(x, y, w, h, (246, 226, 205))
    # sun
    cv.circle(x + w - 70, y + 34, 26, GOLD)
    cv.ring(x + w - 70, y + 34, 32, GOLD, 3)
    # skyline: Temple of Heaven style roofs + towers
    cv.fill_rect(x + 12, y + h - 78, 60, 46, NAVY2)
    cv.triangle(x + 8, y + h - 78, x + 76, y + h - 78, x + 42, y + h - 104, DARKRED)
    cv.fill_rect(x + 88, y + h - 62, 34, 30, NAVY2)
    cv.fill_rect(x + 88, y + h - 70, 34, 8, DARKRED)
    cv.fill_rect(x + 132, y + h - 70, 26, 38, NAVY2)
    cv.triangle(x + 128, y + h - 70, x + 162, y + h - 70, x + 145, y + h - 92, DARKRED)
    cv.fill_rect(x + w - 150, y + h - 66, 40, 34, NAVY2)
    cv.fill_rect(x + w - 150, y + h - 74, 40, 8, GOLD)
    # ground
    cv.fill_rect(x, y + h - 32, w, 32, (214, 196, 168))
    # rails
    cv.hline(x, y + h - 26, w, INK, 3)
    cv.hline(x, y + h - 14, w, INK, 3)
    for tx in range(x + 6, x + w - 6, 26):
        cv.vline(tx, y + h - 26, 12, INK, 3)
    # armoured train: engine + 2 cars
    ty = y + h - 78
    cv.fill_rect(x + 180, ty, 220, 52, DARKRED)
    cv.fill_rect(x + 180, ty, 220, 10, RED)
    cv.fill_rect(x + 180, ty + 52, 220, 4, INK)
    # engine cab window + star
    cv.fill_rect(x + 356, ty + 10, 34, 22, SKY)
    cv.fill_rect(x + 192, ty + 12, 20, 20, GOLD)
    draw_text(cv, x + 195, ty + 14, "*", GOLD, 3)
    # passenger windows
    for wx in range(x + 222, x + 350, 30):
        cv.fill_rect(wx, ty + 12, 20, 20, SKY)
        cv.vline(wx + 10, ty + 12, 20, NAVY, 2)
    # wheels
    for wx in (x + 210, x + 260, x + 310, x + 360):
        cv.circle(wx, y + h - 24, 9, INK)
        cv.circle(wx, y + h - 24, 4, GREY)
    # speed lines
    cv.hline(x + 20, ty + 8, 130, RED, 3)
    cv.hline(x + 40, ty + 22, 110, RED, 3)

def draw_buffett_scene(cv, x, y, w, h):
    """Omaha skyline at dusk, gold circle, respectful silhouette, big 96."""
    cv.fill_rect(x, y, w, h, NAVY)
    # stars
    for sx, sy in ((30, 18), (90, 10), (150, 24), (w - 40, 14), (w - 110, 22),
                   (60, 44), (w - 70, 48)):
        cv.fill_rect(x + sx, y + sy, 3, 3, WHITE)
    # skyline
    heights = (46, 70, 54, 84, 62, 40, 74, 50)
    bx = x + 8
    for i, hh in enumerate(heights):
        bw = 44 if i % 2 == 0 else 34
        cv.fill_rect(bx, y + h - 30 - hh, bw, hh, NAVY2)
        for wy in range(y + h - 30 - hh + 8, y + h - 34, 14):
            for wx in range(bx + 6, bx + bw - 6, 12):
                cv.fill_rect(wx, wy, 5, 6, GOLD)
        bx += bw + 6
    cv.fill_rect(x, y + h - 30, w, 30, (12, 22, 42))
    # gold sun / halo + silhouette
    cx = x + w // 2
    cv.circle(cx, y + 52, 40, GOLD)
    cv.circle(cx, y + 52, 16, INK)          # head
    cv.semicircle(cx, y + 108, 34, INK)     # shoulders
    # "96" tribute, on a solid dark plaque so it stays legible
    cv.fill_rect(x + 10, y + 8, 92, 46, (12, 22, 42))
    draw_text(cv, x + 16, y + 12, "96", WHITE, 5)

def draw_quake_scene(cv, x, y, w, h):
    """Aleutian Islands: mountains, cracked ground, big tsunami waves."""
    cv.fill_rect(x, y, w, h, SKY)
    # mountains
    cv.triangle(x + 10, y + 70, x + 150, y + 70, x + 80, y + 8, (90, 110, 130))
    cv.triangle(x + 120, y + 70, x + 300, y + 70, x + 210, y + 2, (70, 92, 114))
    cv.triangle(x + 196, y + 22, x + 224, y + 22, x + 210, y + 2, WHITE)
    cv.triangle(x + 66, y + 26, x + 94, y + 26, x + 80, y + 8, WHITE)
    # cracked ground (zigzag)
    cv.fill_rect(x, y + 70, w, h - 70, (226, 206, 178))
    for i in range(6):
        x0 = x + i * 76
        cv.line(x0, y + 70, x0 + 30, y + 88, INK, 3)
        cv.line(x0 + 30, y + 88, x0 + 52, y + 74, INK, 3)
    # waves: stacked arcs (kept inside the 128px scene)
    for row, wy in enumerate((y + 88, y + 100, y + 112)):
        for wx in range(x, x + w, 44):
            for t in range(0, 45, 3):
                yy = wy + int(4 * math.sin(t / 44.0 * 3.14159))
                cv.fill_rect(wx + t, yy, 3, 4, WAVE if row < 2 else TEAL)
    # warning triangle with !
    tx, ty = x + w - 92, y + 8
    cv.triangle(tx, ty + 56, tx + 64, ty + 56, tx + 32, ty, (255, 196, 0))
    cv.border(tx - 2, ty - 2, 68, 62, INK, 1)
    draw_text(cv, tx + 26, ty + 22, "!", INK, 4)

def draw_parliament_scene(cv, x, y, w, h):
    """New Delhi parliament: tricolour stripe, seat count, dome, base."""
    cv.fill_rect(x, y, w, h, (238, 228, 205))
    # tricolour stripe at top
    cv.fill_rect(x, y, w, 8, SAFFRON)
    cv.fill_rect(x, y + 8, w, 8, WHITE)
    cv.fill_rect(x, y + 16, w, 8, GREEN)
    # seat count, centred: 790 -> 850
    total = text_width("790 -> 850", 4)
    nx = x + (w - total) // 2
    draw_text(cv, nx, y + 30, "790", NAVY, 4)
    draw_text(cv, nx + text_width("790 ", 4), y + 30, "->", RED, 4)
    draw_text(cv, nx + text_width("790 -> ", 4), y + 30, "850", RED, 4)
    # pillars flanking the dome
    cx = x + w // 2
    for px in (cx - 118, cx + 102):
        cv.fill_rect(px, y + 76, 16, 20, WHITE)
        cv.fill_rect(px - 3, y + 72, 22, 5, WHITE)
    # central dome with gold finial
    cv.semicircle(cx, y + 96, 30, SAFFRON)
    cv.circle(cx, y + 64, 3, GOLD)
    # base block with windows
    cv.fill_rect(x + 30, y + 96, w - 60, 26, (196, 176, 140))
    cv.fill_rect(x + 30, y + 96, w - 60, 4, (160, 140, 104))
    for i in range(8):
        wx = x + 52 + i * 46
        cv.fill_rect(wx, y + 104, 16, 12, NAVY2)

# ---------------------------------------------------------------- panels
def draw_panel(cv, x, y, w, h, kicker, band, scene, head1, head2, body):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, INK, 3)
    cv.fill_rect(x + 3, y + 3, w - 6, 42, band)
    draw_text(cv, x + 14, y + 15, kicker, WHITE, 2)
    scene(cv, x + 8, y + 53, w - 16, 128)
    draw_text(cv, x + 14, y + 193, head1, INK, 3)
    draw_text(cv, x + 14, y + 220, head2, RED, 3)
    lines = wrap(body, 37)
    yy = y + 254
    for ln in lines[:4]:
        draw_text(cv, x + 14, yy, ln, INK, 2)
        yy += 20

# ---------------------------------------------------------------- PNG writer
def chunk(typ, data):
    return (struct.pack('>I', len(data)) + typ + data +
            struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff))

def save_png(path, cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- build page
def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.border(8, 8, W - 16, H - 16, INK, 4)
    # ---- masthead ----
    cv.fill_rect(12, 12, W - 24, 150, NAVY)
    cv.fill_rect(12, 12, W - 24, 6, GOLD)
    cv.fill_rect(12, 156, W - 24, 6, GOLD)
    draw_centered(cv, W // 2, 34, "THE WORLD TODAY", WHITE, 8)
    draw_centered(cv, W // 2, 108, "THURSDAY  -  3 DECEMBER 2026", GOLD, 3)
    cv.hline(12, 168, W - 24, RED, 5)
    draw_centered(cv, W // 2, 182, "WORLD NEWS IN ONE PAGE  -  FOUR STORIES THAT SHAPED THE DAY", INK, 2)
    # ---- story grid ----
    px, py, pw, ph = 24, 208, 476, 348
    draw_panel(cv, px, py, pw, ph, "CHINA - DIPLOMACY", DARKRED, draw_train_scene,
               "KIM ARRIVES IN", "BEIJING BY TRAIN",
               "Kim Jong Un rolls into Beijing by armoured train to meet Xi "
               "Jinping on his first state visit to China in 15 years.")
    draw_panel(cv, px + pw + 24, py, pw, ph, "USA - OBITUARY", NAVY2, draw_buffett_scene,
               "BUFFETT DIES", "AT 96",
               "Warren Buffett, the legendary investor and Berkshire Hathaway "
               "chairman, dies aged 96. Tributes pour in worldwide.")
    draw_panel(cv, px, py + ph + 8, pw, ph, "ALASKA - DISASTER", TEALDK, draw_quake_scene,
               "7.5 QUAKE HITS", "ALASKA - WARNING",
               "A magnitude 7.5 earthquake strikes near Alaska's Aleutian "
               "Islands. A tsunami warning is issued for coastal areas.")
    draw_panel(cv, px + pw + 24, py + ph + 8, pw, ph, "INDIA - PARLIAMENT", SAFFRON, draw_parliament_scene,
               "LOK SABHA PASSES", "DELIMITATION BILL",
               "India's Lok Sabha passes the Delimitation Bill, raising "
               "parliament seats from 790 to 850 in a landmark reform.")
    # ---- word of the year strip ----
    cv.fill_rect(24, 920, 976, 44, GOLD)
    cv.border(24, 920, 976, 44, INK, 2)
    draw_centered(cv, W // 2, 933, "OXFORD WORD OF THE YEAR 2026:  'SLOPAGANDA'", INK, 2)
    # ---- footer ----
    cv.hline(24, 978, 976, INK, 3)
    draw_centered(cv, W // 2, 988, "THE WORLD TODAY - THURSDAY 3 DECEMBER 2026 - WORLD NEWS IN ONE IMAGE", INK, 2)
    return cv

def main():
    cv = build()
    os.makedirs('/output', exist_ok=True)
    save_png('/output/entry.png', cv)
    here = os.path.dirname(os.path.abspath(__file__))
    save_png(os.path.join(here, 'entry.png'), cv)
    print("wrote /output/entry.png and entry.png (1024x1024)")

if __name__ == '__main__':
    main()
