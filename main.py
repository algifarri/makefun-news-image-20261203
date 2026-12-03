#!/usr/bin/env python3
"""News-image entry: draws the world news of Thursday 3 December 2026 as one
front-page image, 1024x1024 PNG, to /output/entry.png.

Pure Python standard library: no network, no fonts, no files read. The picture
is drawn from scratch with an embedded 5x7 bitmap font and a tiny PNG encoder
(zlib + struct), so both grader runs write byte-identical output.

Stories shown (all from the morning news feeds of Thursday 3 December 2026):
  * Kim Jong-un in Beijing for his first state visit to China, meeting Xi
  * Washington Post: Iran used Starlink in attacks on U.S. forces
  * Russian strikes damage the German embassy in Kyiv; Rubio warns the war
    may spread beyond Ukraine
  * Israel approves a first International Stabilisation Force deployment
    to Gaza
  * A migrant boat capsizes off Mauritania; hundreds feared dead
  * Also today: tributes pour in for Warren Buffett (96) and Michael Caine
    (93), who died on 1 December; Spotify Wrapped 2026; Ford recalls
    700,000 cars
"""

import os
import struct
import zlib

W, H = 1024, 1024

# --- palette: a newspaper front page ---------------------------------------
CREAM = (246, 241, 229)
INK = (20, 20, 20)
RED = (166, 27, 27)
NAVY = (31, 56, 100)
BLUE = (37, 99, 235)
SKY = (147, 197, 253)
GOLD = (201, 162, 39)
GREY = (90, 86, 76)
WHITE = (255, 255, 255)
TEAL = (13, 148, 136)

# --- 5x7 bitmap font (uppercase, digits, punctuation) ----------------------
# Each glyph is 7 rows of 5 bits, written as strings of '#' and '.'.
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "•": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
}


def text_width(s, scale):
    """Pixel width of a string at the given font scale."""
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self._px(xx, yy, c)
                elif (r - 1) ** 2 <= d <= r * r:
                    self._px(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self._px(xx, yy, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercase text; unknown chars become spaces."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def paragraph(self, x, y, s, scale, max_w, c, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        lh = leading if leading is not None else 9 * scale
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, c)
            y += lh
        return y


# --- pictograms (simple flat vector scenes) --------------------------------

def draw_train(cv, x, y, w, h):
    """A high-speed train front, for the Beijing story."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 26, w, 26, GREY)
    for sx in range(x + 8, x + w - 8, 26):
        cv.fill_rect(sx, y + h - 18, 14, 4, INK)
    body_w, body_h = int(w * 0.52), int(h * 0.62)
    bx = x + (w - body_w) // 2
    by = y + int(h * 0.16)
    cv.fill_rect(bx, by, body_w, body_h, NAVY)
    cv.fill_rect(bx, by, body_w, 10, RED)
    cv.fill_rect(bx + 12, by + 22, body_w - 24, 26, SKY)
    cv.vline(bx + body_w // 2, by + 22, 26, NAVY, 4)
    cv.circle(bx + 22, by + body_h - 16, 7, GOLD)
    cv.circle(bx + body_w - 22, by + body_h - 16, 7, GOLD)
    cv.fill_rect(bx + 10, by + body_h - 8, body_w - 20, 4, GOLD)
    cv.line(x + 6, y + h - 26, bx + 8, by + body_h, INK, 3)
    cv.line(x + w - 6, y + h - 26, bx + body_w - 8, by + body_h, INK, 3)


def draw_satellite(cv, x, y, w, h):
    """A satellite beaming signals, for the Starlink story."""
    cv.fill_rect(x, y, w, h, (16, 24, 40))
    for i in range(40):
        px = x + (i * 37) % w
        py = y + (i * 53) % h
        cv.fill_rect(px, py, 2, 2, WHITE)
    cx, cy = x + w // 2, y + h // 2
    cv.fill_rect(cx - 58, cy - 14, 34, 28, BLUE)
    cv.fill_rect(cx + 24, cy - 14, 34, 28, BLUE)
    cv.fill_rect(cx - 22, cy - 22, 44, 44, GOLD)
    cv.fill_rect(cx - 10, cy - 8, 20, 16, INK)
    cv.line(cx - 58, cy, cx - 22, cy, WHITE, 3)
    cv.line(cx + 22, cy, cx + 58, cy, WHITE, 3)
    for r in (16, 28, 40):
        cv.circle(cx + 52, cy - 34, r, (120, 200, 255), filled=False)
    cv.circle(cx + 52, cy - 34, 5, RED)


def draw_embassy(cv, x, y, w, h):
    """A classical embassy building under a burst, for the Kyiv story."""
    cv.fill_rect(x, y, w, h, (232, 222, 200))
    bx, by = x + w // 2 - 62, y + h - 78
    cv.fill_rect(bx, by, 124, 64, WHITE)
    cv.rect(bx, by, 124, 64, INK, 2)
    cv.triangle([(bx - 8, by), (bx + 62, by - 26), (bx + 132, by)], RED)
    for cx in (bx + 14, bx + 44, bx + 74, bx + 104):
        cv.fill_rect(cx, by + 12, 12, 52, NAVY)
    cv.fill_rect(bx + 30, by + 44, 64, 20, INK)
    ex, ey = x + w - 52, y + 34
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 26, 12
        a = math.radians(ang)
        cv.line(ex, ey, ex + int(r1 * math.cos(a)), ey + int(r1 * math.sin(a)),
                GOLD, 4)
    cv.circle(ex, ey, 12, RED)
    cv.circle(ex, ey, 6, GOLD)


def draw_helmet(cv, x, y, w, h):
    """A blue peacekeeper helmet, for the Gaza force story."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 30, w, 30, (34, 120, 90))
    cx, cy = x + w // 2, y + h // 2 + 6
    cv.circle(cx, cy, 58, BLUE)
    cv.fill_rect(cx - 58, cy, 116, 8, NAVY)
    cv.fill_rect(cx - 86, cy + 4, 172, 12, BLUE)
    cv.fill_rect(cx - 86, cy + 16, 172, 4, NAVY)
    cv.circle(cx - 30, cy - 26, 10, WHITE)
    cv.circle(cx + 30, cy - 26, 10, WHITE)


def draw_boat(cv, x, y, w, h):
    """A small boat on rough waves, for the Mauritania story."""
    cv.fill_rect(x, y, w, h, (8, 42, 66))
    for i in range(30):
        px = x + (i * 41) % w
        py = y + (i * 29) % (h // 2)
        cv.fill_rect(px, py, 2, 2, WHITE)
    cx, cy = x + w // 2, y + h // 2 - 8
    cv.vline(cx, cy - 52, 56, INK, 4)
    cv.triangle([(cx, cy - 56), (cx, cy - 8), (cx + 44, cy - 8)], RED)
    cv.fill_rect(cx - 52, cy - 6, 104, 26, (150, 84, 32))
    cv.fill_rect(cx - 52, cy - 6, 104, 6, GOLD)
    for wx in range(x + 6, x + w - 6, 34):
        cv.line(wx, y + h - 34, wx + 16, y + h - 26, SKY, 3)
        cv.line(wx + 16, y + h - 26, wx + 32, y + h - 34, SKY, 3)
    cv.line(x + 6, y + h - 14, x + w - 6, y + h - 14, SKY, 3)


# --- the front page ----------------------------------------------------------

def panel(cv, x, y, w, h, kicker, headline, body, art):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 3)
    cv.fill_rect(x, y, w, 30, INK)
    cv.text(x + 12, y + 8, kicker, 2, WHITE)
    lines = wrap_text(headline, 4, w - 24)
    hy = y + 44
    for line in lines:
        cv.text(x + 12, hy, line, 4, INK)
        hy += 36
    content_y = hy + 8
    art_h = h - (content_y - y) - 12
    if art is not None:
        art(cv, x + w - 172, content_y, 160, art_h)
        cv.paragraph(x + 12, content_y, body, 2, w - 196, INK)
    else:
        cv.paragraph(x + 12, content_y, body, 2, w - 24, INK)


def build_canvas():
    cv = Canvas(W, H, CREAM)
    cv.rect(6, 6, W - 12, H - 12, INK, 3)
    cv.rect(14, 14, W - 28, H - 28, INK, 1)

    # Masthead.
    cv.text_center(W // 2, 34, "THE WORLD IN ONE PICTURE", 2, RED)
    cv.text_center(W // 2, 62, "THURSDAY 3 DECEMBER 2026", 6, INK)
    cv.hline(60, 116, W - 120, INK, 3)
    cv.hline(60, 122, W - 120, RED, 2)
    cv.text_center(W // 2, 132,
                   "THE DAY'S WORLD NEWS — EVERY STORY BELOW WAS REPORTED TODAY",
                   2, GREY)

    # Hero: Kim in Beijing.
    hx, hy, hw, hh = 28, 162, W - 56, 268
    cv.fill_rect(hx, hy, hw, hh, WHITE)
    cv.rect(hx, hy, hw, hh, INK, 3)
    cv.fill_rect(hx, hy, hw, 30, RED)
    cv.text(hx + 12, hy + 8, "ASIA  •  TOP STORY", 2, WHITE)
    draw_train(cv, hx + hw - 330, hy + 42, 306, 214)
    cv.text(hx + 16, hy + 48, "KIM IN BEIJING", 6, INK)
    cv.text(hx + 16, hy + 106, "FIRST STATE VISIT", 5, NAVY)
    cv.text(hx + 16, hy + 146, "TO CHINA", 5, NAVY)
    cv.paragraph(hx + 16, hy + 196,
                 "NORTH KOREA'S KIM JONG UN ARRIVES BY ARMOURED TRAIN "
                 "TO MEET XI JINPING.", 2, hw - 380, INK)

    # Row 2: Iran / Starlink and Kyiv.
    panel(cv, 28, 446, 474, 236, "MIDDLE EAST  •  TECH",
          "STARLINK AT WAR",
          "WASHINGTON POST: IRAN USED SPACEX STARLINK SATELLITES TO "
          "COORDINATE ATTACKS ON U.S. FORCES.", draw_satellite)
    panel(cv, 522, 446, 474, 236, "EUROPE  •  UKRAINE",
          "KYIV UNDER FIRE",
          "RUSSIAN STRIKES DAMAGE GERMANY'S EMBASSY IN KYIV. RUBIO WARNS "
          "THE WAR MAY SPREAD BEYOND UKRAINE.", draw_embassy)

    # Row 3: Gaza force and Mauritania boat.
    panel(cv, 28, 698, 474, 236, "MIDDLE EAST  •  GAZA",
          "GAZA FORCE APPROVED",
          "ISRAEL APPROVES A FIRST LIMITED DEPLOYMENT OF AN INTERNATIONAL "
          "STABILISATION FORCE TO GAZA.", draw_helmet)
    panel(cv, 522, 698, 474, 236, "AFRICA  •  MIGRATION",
          "BOAT DISASTER",
          "A MIGRANT BOAT CAPSIZES OFF MAURITANIA ON ITS WAY TO SPAIN. "
          "HUNDREDS ARE FEARED DEAD.", draw_boat)

    # Bottom strip: also today.
    sy = 950
    cv.fill_rect(28, sy, W - 56, 56, INK)
    cv.text(44, sy + 8,
            "ALSO TODAY: TRIBUTES POUR IN FOR BUFFETT, 96, AND CAINE, 93",
            2, WHITE)
    cv.text(44, sy + 30,
            "SPOTIFY WRAPPED 2026 IS HERE  •  FORD RECALLS 700,000 CARS",
            2, GOLD)
    return cv


# --- PNG encoding (stdlib only, deterministic) -------------------------------

def png_bytes(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw.extend(cv.buf[yy * cv.w * 3:(yy + 1) * cv.w * 3])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build_canvas())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
