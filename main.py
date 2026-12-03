#!/usr/bin/env python3
"""Draw one picture summing up world news on Thursday 3 December 2026.

Stdlib only, no network, no clock, no randomness: the same bytes every run.
Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), 1024x1024.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---- palette -------------------------------------------------------------
NAVY = (15, 42, 74)
NAVY2 = (23, 58, 96)
GOLD = (212, 175, 55)
GOLD_L = (240, 205, 90)
PAPER = (250, 246, 236)
INK = (24, 24, 28)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
RED_D = (140, 20, 20)
TEAL = (14, 110, 110)
SAFFRON = (214, 110, 20)
GREEN = (34, 120, 60)
BLUE = (30, 90, 170)
GREY = (90, 96, 104)
LIGHT = (232, 228, 218)

# ---- 5x7 bitmap font (uppercase only; all labels are set in capitals) ---
_G = {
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
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_w(s, sc):
    return len(s) * 6 * sc - sc


def draw_text(px, x, y, s, sc, col):
    """Draw upper-case text at (x, y); returns width drawn."""
    cx = x
    for ch in s.upper():
        glyph = _G.get(ch, _G[" "])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    fill_rect(px, cx + c * sc, y + r * sc, sc, sc, col)
        cx += 6 * sc
    return cx - x - sc


def draw_center(px, cx, y, s, sc, col):
    draw_text(px, cx - text_w(s, sc) // 2, y, s, sc, col)


# ---- canvas ---------------------------------------------------------------
def new_canvas():
    return bytearray(W * H * 3)


def set_px(px, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = col


def fill_rect(px, x, y, w, h, col):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = col


def fill_circle(px, cx, cy, r, col):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(px, xx, yy, col)


def draw_line(px, x0, y0, x1, y1, col, thick=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        for a in range(thick):
            for b in range(thick):
                set_px(px, x + a, y + b, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def triangle(px, pts, col):
    (x0, y0), (x1, y1), (x2, y2) = pts
    ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
    for yy in range(ymin, ymax + 1):
        xs = []
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))):
            if ay == by:
                continue
            if min(ay, by) <= yy < max(ay, by):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        if len(xs) >= 2:
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                set_px(px, xx, yy, col)


def wrap(px, x, y, max_w, lines, sc, col, lh=None):
    """Draw pre-wrapped lines centred in a box starting at x with width max_w."""
    lh = lh or (9 * sc)
    for ln in lines:
        draw_center(px, x + max_w // 2, y, ln, sc, col)
        y += lh
    return y


# ---- pictograms ------------------------------------------------------------
def pic_train(px, x, y, w, h):
    # red carpet + armoured train arriving at the Great Hall
    fill_rect(px, x, y + h - 26, w, 26, RED_D)
    fill_rect(px, x, y + h - 26, w, 4, GOLD)
    # hall columns
    fill_rect(px, x + 14, y + 8, w - 28, 10, GOLD)
    for cx in range(x + 26, x + w - 20, 34):
        fill_rect(px, cx, y + 22, 10, 62, WHITE)
    # train body
    fill_rect(px, x + 30, y + 84, w - 60, 46, NAVY2)
    fill_rect(px, x + 30, y + 84, w - 60, 8, GOLD)
    for wx in range(x + 44, x + w - 50, 36):
        fill_rect(px, wx, y + 98, 22, 18, GOLD_L)
    fill_circle(px, x + 52, y + 138, 9, INK)
    fill_circle(px, x + w - 52, y + 138, 9, INK)
    draw_line(px, x + 10, y + 148, x + w - 10, y + 148, INK, 3)
    # two small flags
    draw_line(px, x + w - 34, y + 30, x + w - 34, y + 62, INK, 2)
    fill_rect(px, x + w - 34, y + 30, 26, 16, RED)
    draw_line(px, x + 18, y + 30, x + 18, y + 62, INK, 2)
    fill_rect(px, x + 18, y + 30, 26, 16, (30, 60, 160))


def pic_legends(px, x, y, w, h):
    # gold star (cinema) beside a dollar coin (investing)
    cx, cy, r = x + w // 4, y + h // 2, 52
    pts = []
    import math
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
    for k in range(10):
        triangle(px, [pts[k], pts[(k + 1) % 10], (cx, cy)], GOLD)
    fill_circle(px, x + 3 * w // 4, y + h // 2, 52, GOLD_L)
    fill_circle(px, x + 3 * w // 4, y + h // 2, 44, GOLD)
    draw_text(px, x + 3 * w // 4 - 18, y + h // 2 - 28, "$", 8, NAVY)
    # small black ribbon under both
    fill_rect(px, x + 20, y + h - 22, w - 40, 6, INK)


def pic_parliament(px, x, y, w, h):
    # parliament house: dome, columns, steps
    cx = x + w // 2
    fill_rect(px, cx - 90, y + 58, 180, 62, SAFFRON)
    for colx in range(cx - 82, cx + 82, 26):
        fill_rect(px, colx, y + 66, 12, 46, WHITE)
    fill_rect(px, cx - 100, y + 50, 200, 10, RED_D)
    # dome: narrow at the top, wide at the base
    for yy in range(46):
        half = int(6 + yy * 1.15)
        fill_rect(px, cx - half, y + 4 + yy, half * 2, 1, GREEN)
    fill_rect(px, cx - 4, y - 2, 8, 10, GOLD)
    fill_circle(px, cx, y - 2, 5, GOLD)
    fill_rect(px, x + 16, y + 120, w - 32, 10, SAFFRON)
    fill_rect(px, x + 8, y + 132, w - 16, 10, RED_D)
    # ballot box with tick
    fill_rect(px, x + w - 52, y + h - 46, 34, 30, WHITE)
    draw_line(px, x + w - 46, y + h - 30, x + w - 38, y + h - 22, GREEN, 4)
    draw_line(px, x + w - 38, y + h - 22, x + w - 24, y + h - 40, GREEN, 4)


def pic_capitol(px, x, y, w, h):
    # capitol dome + a files folder
    cx = x + w // 2 - 40
    fill_rect(px, cx - 70, y + 70, 140, 50, WHITE)
    for colx in range(cx - 62, cx + 62, 22):
        fill_rect(px, colx, y + 78, 10, 34, (165, 185, 210))
    for yy in range(40):
        half = int(6 + yy * 1.05)
        fill_rect(px, cx - half, y + 30 + yy, half * 2, 1, BLUE)
    fill_rect(px, cx - 3, y + 22, 6, 10, GOLD)
    fill_rect(px, cx - 78, y + 120, 156, 8, BLUE)
    # folder with papers
    fx, fy = x + w - 150, y + 84
    fill_rect(px, fx, fy, 110, 66, GOLD)
    fill_rect(px, fx + 8, fy - 14, 110, 66, WHITE)
    draw_line(px, fx + 18, fy + 2, fx + 100, fy + 2, INK, 2)
    draw_line(px, fx + 18, fy + 16, fx + 100, fy + 16, GREY, 2)
    draw_line(px, fx + 18, fy + 30, fx + 80, fy + 30, GREY, 2)
    draw_text(px, fx + 34, fy - 12, "FILES", 2, RED)


# ---- layout ----------------------------------------------------------------
PANELS = [
    {
        "kicker": "ASIA  *  DIPLOMACY", "accent": RED,
        "title": ["KIM IN BEIJING"],
        "sub": "FIRST STATE VISIT IN 44 YEARS",
        "body": ["KIM MEETS XI IN BEIJING, 1-3 DEC.", "21-GUN SALUTE AT THE GREAT HALL."],
        "pic": pic_train,
    },
    {
        "kicker": "OBITUARIES", "accent": (120, 90, 10),
        "title": ["TWO LEGENDS LOST"],
        "sub": "BUFFETT, 96  *  CAINE, 93",
        "body": ["BOTH DIED ON 1 DECEMBER.", "TRIBUTES POUR IN AROUND THE WORLD."],
        "pic": pic_legends,
    },
    {
        "kicker": "INDIA  *  POLITICS", "accent": SAFFRON,
        "title": ["A BIGGER PARLIAMENT"],
        "sub": "LOK SABHA VOTES 363-166",
        "body": ["HOUSE MAY GROW TO 850 SEATS.", "A THIRD OF SEATS FOR WOMEN."],
        "pic": pic_parliament,
    },
    {
        "kicker": "USA  *  POLITICS", "accent": BLUE,
        "title": ["EPSTEIN FILES BILL"],
        "sub": "HOUSE 419-4  *  SENATE PASSES",
        "body": ["BILL NOW ON PRESIDENT", "TRUMP'S DESK."],
        "pic": pic_capitol,
    },
]


def draw(px):
    fill_rect(px, 0, 0, W, H, PAPER)
    # masthead
    fill_rect(px, 0, 0, W, 196, NAVY)
    fill_rect(px, 0, 196, W, 6, GOLD)
    draw_center(px, W // 2, 22, "THE WORLD IN ONE PICTURE", 3, GOLD_L)
    draw_center(px, W // 2, 62, "3 DECEMBER 2026", 9, WHITE)
    draw_center(px, W // 2, 150, "THURSDAY  *  THE DAY'S BIGGEST STORIES", 3, GOLD_L)

    # 2 x 2 panels
    gx, gy, pw, ph, gap = 24, 222, 476, 348, 20
    for i, p in enumerate(PANELS):
        x = gx + (i % 2) * (pw + gap)
        y = gy + (i // 2) * (ph + gap)
        fill_rect(px, x, y, pw, ph, WHITE)
        fill_rect(px, x, y, pw, 4, p["accent"])
        # kicker strip
        fill_rect(px, x, y + 4, pw, 34, p["accent"])
        draw_center(px, x + pw // 2, y + 12, p["kicker"], 2, WHITE)
        # pictogram
        p["pic"](px, x + 28, y + 52, pw - 56, 158)
        # title + sub + body
        ty = y + 222
        for ln in p["title"]:
            draw_center(px, x + pw // 2, ty, ln, 4, INK)
            ty += 38
        draw_center(px, x + pw // 2, ty, p["sub"], 2, p["accent"])
        ty += 26
        for ln in p["body"]:
            draw_center(px, x + pw // 2, ty, ln, 2, INK)
            ty += 20

    # footer ticker
    fy = 938
    fill_rect(px, 0, fy, W, 86, NAVY)
    fill_rect(px, 0, fy, W, 4, GOLD)
    draw_center(px, W // 2, fy + 16,
                "ALSO TODAY: RUSSIA STRIKES UKRAINE RAIL HUBS", 2, WHITE)
    draw_center(px, W // 2, fy + 40,
                "STORM FLOODS HIT LOS ANGELES  *  INDIA V NEW ZEALAND TEST DRAWN", 2, GOLD_L)


# ---- PNG encoder ------------------------------------------------------------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    px = new_canvas()
    draw(px)
    data = encode_png(px)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
