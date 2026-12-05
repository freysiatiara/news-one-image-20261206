#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday 6 December 2026.
Pure-stdlib Python program. Draws one 1024x1024 newspaper front page
summing up the world news of Sunday 6 December 2026 and writes it as a
PNG to /output/entry.png (see resolve_output() for the env overrides).
No network, no third-party packages: its own bitmap font, its own
procedural illustrations and its own PNG encoder.
"""
import os
import struct
import zlib

W, H = 1024, 1024
MAX_BYTES = 1048576

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (26, 24, 22)
SOFTINK = (74, 70, 66)
RED = (176, 32, 32)
DARKRED = (122, 20, 20)
NAVY = (28, 48, 84)
GOLD = (186, 138, 32)
TEAL = (22, 104, 102)
RULE = (26, 24, 22)
LIGHT = (238, 231, 218)
CARD = (255, 253, 247)
SKY = (168, 196, 224)
SKYDUSK = (232, 164, 96)
SEA = (52, 98, 140)
GREEN = (46, 110, 58)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, written fresh for this page.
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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "01100"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10001", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("10001", "10010", "00010", "00100", "01000", "10010", "10001"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "£": ("00110", "01000", "01000", "11110", "01000", "01000", "11111"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "~": ("00000", "00000", "01101", "10110", "00000", "00000", "00000"),
    "`": ("01000", "00100", "00000", "00000", "00000", "00000", "00000"),
    "^": ("00100", "01010", "00000", "00000", "00000", "00000", "00000"),
    "{": ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    "}": ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
}


def text_width(s, scale):
    """Width in pixels of s rendered at scale (advance 6*scale per char)."""
    return len(s) * 6 * scale


def wrap_text(s, scale, maxw):
    """Greedy word wrap; returns list of lines, each <= maxw pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_width(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                j = base + (xx - x0) * 3
                self.px[j], self.px[j + 1], self.px[j + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if abs(d - r) <= t / 2.0:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline interpolation
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = sorted([int(round(xa)), int(round(xb))])
            self.hline(lo, y, hi - lo + 1, c)

    def text(self, x, y, s, scale, color, bold=False):
        """Draw s at scale; returns pixel width. Unknown chars -> '?'."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1,
                                      y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_center(self, cx, y, s, scale, color, bold=False):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color, bold)

    def text_block(self, x, y, s, scale, color, maxw, bold=False,
                   leading=None):
        """Wrapped paragraph; returns y just past the last line."""
        lh = leading if leading is not None else 9 * scale
        for ln in wrap_text(s, scale, maxw):
            self.text(x, y, ln, scale, color, bold)
            y += lh
        return y


# -------------------------------------------------------------- PNG encoder
def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        start = yy * cv.w * 3
        raw.extend(cv.px[start:start + cv.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def resolve_output():
    if os.environ.get("ENTRY_OUTPUT"):
        return os.environ["ENTRY_OUTPUT"]
    for var in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        d = os.environ.get(var)
        if d:
            return os.path.join(d, "entry.png")
    return "/output/entry.png"


# ------------------------------------------------------- procedural scenes
# Every scene is drawn with plain shapes - no placeholder boxes, no
# external images. Each fits the (x, y, w, h) box it is given.

def scene_protest(cv, x, y, w, h):
    """Dusk sky over a Beirut street: skyline, low sun, marching crowd."""
    # sky bands
    for i in range(h):
        t = i / max(1, h)
        r = int(232 - 60 * t)
        g = int(164 - 30 * t)
        b = int(96 + 60 * t)
        cv.hline(x, y + i, w, (r, g, b))
    cv.disc(x + int(w * 0.72), y + int(h * 0.30), max(10, h // 6),
            (250, 214, 130))
    # skyline
    base = y + int(h * 0.62)
    heights = [0.42, 0.30, 0.52, 0.36, 0.46, 0.28, 0.40]
    bw = w // len(heights)
    for i, hh in enumerate(heights):
        bh = int(h * hh)
        cv.rect(x + i * bw + 2, base - bh, bw - 4, bh, (58, 44, 52))
        cv.rect(x + i * bw + bw // 2 - 1, base - bh - 8, 2, 8,
                (58, 44, 52))
    cv.rect(x, base, w, h - int(h * 0.62), (46, 36, 42))
    # crowd: rows of heads and shoulders
    for row in range(3):
        cy = base + 14 + row * 16
        for k in range(0, w - 8, 13):
            off = 6 if row % 2 else 0
            hx = x + k + off
            cv.disc(hx, cy, 5, (26, 24, 22))
            cv.rect(hx - 6, cy + 5, 12, 9, (26, 24, 22))
    # placards on sticks
    for px, py, pc in ((0.18, 0.66, RED), (0.52, 0.60, PAPER),
                       (0.84, 0.68, GOLD)):
        sx = x + int(w * px)
        sy = y + int(h * py)
        cv.vline(sx, sy, 34, (26, 24, 22), 2)
        cv.rect(sx - 14, sy - 16, 28, 16, pc)
        cv.border(sx - 14, sy - 16, 28, 16, INK, 1)


def scene_ship(cv, x, y, w, h):
    """A tanker at sea under a pale sun, with a blockade line of buoys."""
    cv.rect(x, y, w, int(h * 0.55), SKY)
    cv.disc(x + int(w * 0.78), y + int(h * 0.20), max(8, h // 7),
            (250, 226, 150))
    sea_y = y + int(h * 0.55)
    cv.rect(x, sea_y, w, h - int(h * 0.55), SEA)
    for i in range(3):
        wy = sea_y + 8 + i * 12
        cv.hline(x + (i * 17) % 30, wy, w - 40, (120, 170, 205), 2)
    # hull
    hy = sea_y + int(h * 0.12)
    cv.rect(x + int(w * 0.12), hy, int(w * 0.62), int(h * 0.16),
            (122, 20, 20))
    cv.tri(x + int(w * 0.74), hy, x + int(w * 0.74),
           hy + int(h * 0.16), x + int(w * 0.84), hy + int(h * 0.16),
           (122, 20, 20))
    cv.rect(x + int(w * 0.30), hy - int(h * 0.16), int(w * 0.10),
            int(h * 0.16), PAPER)
    cv.rect(x + int(w * 0.46), hy - int(h * 0.10), int(w * 0.08),
            int(h * 0.10), GOLD)
    # smoke
    cv.disc(x + int(w * 0.35), hy - int(h * 0.22), 5, (220, 220, 215))
    cv.disc(x + int(w * 0.38), hy - int(h * 0.28), 7, (220, 220, 215))
    # buoy chain
    for k in range(5):
        bx = x + int(w * (0.08 + k * 0.18))
        cv.disc(bx, sea_y + h - 12, 4, GOLD)
        cv.vline(bx, sea_y + h - 18, 6, INK, 1)


def scene_chart(cv, x, y, w, h):
    """Rising market line over bars, dollar green on paper."""
    cv.rect(x, y, w, h, (232, 240, 232))
    # bars
    vals = [0.30, 0.42, 0.38, 0.55, 0.50, 0.68, 0.62, 0.82]
    bw = w // (len(vals) + 1)
    base = y + h - 3
    for i, v in enumerate(vals):
        bh = int((h - 10) * v)
        cv.rect(x + 8 + i * bw, base - bh, bw - 6, bh, TEAL)
    # trend line
    pts = [(x + 8 + i * bw + (bw - 6) // 2,
            base - int((h - 10) * v) - 4) for i, v in enumerate(vals)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    for px, py in pts:
        cv.disc(px, py, 3, RED)
    cv.text(x + 6, y + 4, "$", 2, INK, bold=True)


def scene_globe(cv, x, y, w, h):
    """A warming globe: blue sphere, land patches, red heat band."""
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 2 - 4
    cv.disc(cx, cy, r, (70, 130, 190))
    cv.disc(cx - r // 3, cy - r // 4, r // 3, GREEN)
    cv.disc(cx + r // 3, cy + r // 4, r // 4, GREEN)
    cv.disc(cx + r // 5, cy - r // 2, r // 5, GREEN)
    cv.ring(cx, cy, r, NAVY, 3)
    cv.line(cx - r, cy, cx + r, cy, (200, 225, 240), 1)
    cv.line(cx, cy - r, cx, cy + r, (200, 225, 240), 1)
    # heat band across the equator
    cv.line(cx - r + 4, cy + 2, cx + r - 4, cy + 2, (220, 60, 40), 3)
    cv.disc(cx + r // 2, cy - r - 2, 4, (250, 200, 60))


def scene_parliament(cv, x, y, w, h):
    """A town hall with columns and a flag - local politics."""
    cv.rect(x, y, w, h, (226, 232, 240))
    base = y + h - 10
    cv.rect(x + int(w * 0.18), base - int(h * 0.55), int(w * 0.64),
            int(h * 0.55), (150, 148, 138))
    cv.tri(x + int(w * 0.14), base - int(h * 0.55),
           x + int(w * 0.86), base - int(h * 0.55),
           x + w // 2, base - int(h * 0.80), (122, 20, 20))
    for i in range(4):
        cx = x + int(w * (0.26 + i * 0.16))
        cv.rect(cx, base - int(h * 0.48), 6, int(h * 0.48), PAPER)
    cv.rect(x + w // 2 - 8, base - int(h * 0.30), 16, int(h * 0.30),
            (60, 44, 40))
    cv.vline(x + int(w * 0.86), base - int(h * 0.80), int(h * 0.80),
             INK, 2)
    cv.rect(x + int(w * 0.86), base - int(h * 0.80), 18, 11, RED)


def scene_coins(cv, x, y, w, h):
    """Stacks of gold coins and a banknote - pensions and money."""
    cv.rect(x, y, w, h, (238, 232, 210))
    for s, sh in ((0.20, 0.62), (0.48, 0.42), (0.72, 0.70)):
        bx = x + int(w * s)
        for k in range(4):
            cy = y + h - 8 - k * 7
            cv.rect(bx, cy - 5, 34, 5, GOLD)
            cv.hline(bx, cy - 5, 34, (150, 110, 20), 1)
    cv.rect(x + int(w * 0.55), y + 8, int(w * 0.38), 20, (120, 170, 110))
    cv.disc(x + int(w * 0.88), y + 18, 7, GOLD)
    cv.text(x + int(w * 0.58), y + 11, "1.2bn", 1, INK, bold=True)


def scene_dove(cv, x, y, w, h):
    """White dove over an olive branch - Gaza force mission."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.80), y + int(h * 0.22), 10, (250, 226, 150))
    # branch
    cv.line(x + 6, y + h - 8, x + w - 6, y + int(h * 0.55), GREEN, 3)
    for i in range(4):
        lx = x + 14 + i * (w - 28) // 4
        ly = y + h - 12 - i * (h - 30) // 4
        cv.disc(lx, ly - 4, 5, GREEN)
    # dove body
    bx, by = x + w // 2, y + int(h * 0.38)
    cv.disc(bx, by, 13, PAPER)
    cv.disc(bx + 12, by - 8, 6, PAPER)
    cv.tri(bx + 17, by - 10, bx + 17, by - 5, bx + 26, by - 7, GOLD)
    cv.tri(bx - 10, by + 2, bx - 26, by - 12, bx - 24, by + 10, PAPER)
    cv.tri(bx - 8, by - 4, bx - 24, by - 20, bx - 14, by - 2, PAPER)
    cv.disc(bx + 13, by - 10, 1, INK)


def scene_trade(cv, x, y, w, h):
    """Shipping containers and an up arrow - trade talks."""
    cv.rect(x, y, w, h, (228, 236, 242))
    cols = [RED, NAVY, TEAL, GOLD]
    for i, c in enumerate(cols):
        cx = x + 8 + i * ((w - 16) // 4)
        cw = (w - 16) // 4 - 4
        cv.rect(cx, y + h - 34, cw, 22, c)
        cv.vline(cx + cw // 2, y + h - 34, 22, PAPER, 1)
    cv.line(x + 10, y + h - 44, x + w - 12, y + 12, RED, 3)
    cv.tri(x + w - 12, y + 12, x + w - 26, y + 14, x + w - 12, y + 26,
           RED)
    cv.disc(x + 14, y + 14, 5, GOLD)


def scene_chip(cv, x, y, w, h):
    """A processor chip with pins - AI chips and the Senate."""
    cv.rect(x, y, w, h, (24, 30, 44))
    cx, cy = x + w // 2, y + h // 2
    s = h - 10
    cv.rect(cx - s // 2, cy - s // 2, s, s, (40, 52, 74))
    cv.border(cx - s // 2, cy - s // 2, s, s, GOLD, 2)
    cv.rect(cx - s // 6, cy - s // 6, s // 3, s // 3, GOLD)
    for i in range(4):
        px = cx - s // 2 + 6 + i * (s - 12) // 3
        cv.vline(px, y + 4, 8, GOLD, 2)
        cv.vline(px, y + h - 12, 8, GOLD, 2)
        py = cy - s // 2 + 6 + i * (s - 12) // 3
        cv.hline(x + 4, py, 8, GOLD, 2)
        cv.hline(x + w - 12, py, 8, GOLD, 2)


def scene_boat(cv, x, y, w, h):
    """A small boat on grey Channel waves."""
    cv.rect(x, y, w, h, (200, 208, 216))
    wy = y + int(h * 0.55)
    cv.rect(x, wy, w, h - int(h * 0.55), (90, 120, 150))
    for i in range(3):
        cv.hline(x + (i * 13) % 24, wy + 8 + i * 10, w - 30,
                 (180, 205, 225), 2)
    bx = x + w // 2 - 22
    cv.rect(bx, wy - 8, 44, 10, (90, 50, 40))
    cv.tri(bx, wy - 8, bx + 44, wy - 8, bx + 22, wy - 26, (90, 50, 40))
    cv.vline(bx + 22, wy - 34, 26, INK, 2)
    cv.rect(bx + 24, wy - 32, 14, 10, PAPER)


def scene_scales(cv, x, y, w, h):
    """Balanced scales - a court acquittal."""
    cv.rect(x, y, w, h, (238, 234, 222))
    cx, cy = x + w // 2, y + h // 2
    cv.vline(cx, cy - 18, 36, INK, 3)
    cv.hline(cx - 20, cy - 18, 40, INK, 3)
    cv.disc(cx, cy - 22, 3, GOLD)
    for sx in (cx - 20, cx + 20):
        cv.vline(sx, cy - 18, 12, INK, 1)
        cv.tri(sx - 10, cy - 6, sx + 10, cy - 6, sx, cy + 6, GOLD)
    cv.rect(cx - 12, cy + 14, 24, 4, INK)


def scene_flame(cv, x, y, w, h):
    """A gas flame over a pipeline - LNG energy."""
    cv.rect(x, y, w, h, (30, 38, 52))
    cx = x + w // 2
    cv.disc(cx, y + int(h * 0.55), 14, (240, 120, 30))
    cv.disc(cx, y + int(h * 0.48), 9, (250, 200, 60))
    cv.disc(cx, y + int(h * 0.42), 5, (250, 240, 160))
    cv.rect(x + 6, y + h - 14, w - 12, 6, (150, 150, 150))
    cv.rect(x + 6, y + h - 22, 10, 8, (150, 150, 150))
    cv.rect(x + w - 16, y + h - 22, 10, 8, (150, 150, 150))


def scene_ball(cv, x, y, w, h):
    """A football on green - derby day."""
    cv.rect(x, y, w, h, (64, 140, 74))
    cv.hline(x, y + h // 2, w, PAPER, 2)
    cx, cy = x + w // 2, y + h // 2
    r = max(8, h // 2 - 3)
    cv.disc(cx, cy, r, PAPER)
    cv.ring(cx, cy, r, INK, 2)
    cv.disc(cx, cy, max(2, r // 3), INK)
    k = int(r * 0.62)
    for dx, dy in ((-k, -k), (k, -k), (-k, k), (k, k), (0, -k)):
        cv.disc(cx + dx, cy + dy, 2, INK)
    cv.disc(x + 12, y + 12, 4, PAPER)
    cv.disc(x + w - 14, y + h - 12, 4, PAPER)


def scene_shield(cv, x, y, w, h):
    """A shield with a check - cyber defence."""
    cv.rect(x, y, w, h, (226, 232, 240))
    cx, cy = x + w // 2, y + h // 2
    cv.tri(cx - 16, cy - 14, cx + 16, cy - 14, cx, cy + 18, NAVY)
    cv.rect(cx - 16, cy - 14, 32, 12, NAVY)
    cv.line(cx - 8, cy, cx - 2, cy + 6, PAPER, 3)
    cv.line(cx - 2, cy + 6, cx + 10, cy - 8, PAPER, 3)
    for dx, dy in ((-24, -10), (24, -12), (-26, 10), (26, 8)):
        cv.disc(cx + dx, cy + dy, 2, RED)


def scene_flags(cv, x, y, w, h):
    """A row of summit flags - the G20."""
    cv.rect(x, y, w, h, (232, 236, 242))
    cols = [RED, NAVY, TEAL, GOLD, GREEN, (120, 60, 120)]
    fw = w // len(cols)
    for i, c in enumerate(cols):
        fx = x + i * fw + fw // 2
        cv.vline(fx, y + 8, h - 16, INK, 2)
        cv.rect(fx, y + 8, fw - 8, 14, c)
        cv.disc(fx + (fw - 8) // 2, y + 15, 3, PAPER)
    cv.rect(x + 8, y + h - 10, w - 16, 4, INK)


SCENES = {
    "protest": scene_protest, "ship": scene_ship, "chart": scene_chart,
    "globe": scene_globe, "parliament": scene_parliament,
    "coins": scene_coins, "dove": scene_dove, "trade": scene_trade,
    "chip": scene_chip, "boat": scene_boat, "scales": scene_scales,
    "flame": scene_flame, "ball": scene_ball, "shield": scene_shield,
    "flags": scene_flags,
}


# ------------------------------------------------------------- card helpers
def kicker_bar(cv, x, y, w, label, color):
    cv.rect(x, y, w, 20, color)
    cv.text(x + 5, y + 3, label, 2, PAPER, bold=True)


def source_line(cv, x, y, source):
    cv.text(x, y, source, 2, SOFTINK, bold=True)


# ------------------------------------------------------------------- stories
# All stories were verified against live reporting (Reuters / BBC /
# Bloomberg / WMO / Premier League) on the morning of 6 December 2026.
# Each card names its source and the date 6 December 2026.
LEAD = {
    "kicker": "LEBANON - MIDDLE EAST", "color": RED, "scene": "protest",
    "headline": "HEZBOLLAH VOWS MORE PROTESTS",
    "body": ("Hezbollah leader Naim Qassem said his group was launching "
             "a political campaign against Lebanon's government, "
             "vowing protests."),
    "source": "REUTERS - 6 DEC 2026",
}
SIDE = [
    {"kicker": "IRAN - UNITED STATES", "color": NAVY,
     "headline": "IRAN WARNS IT WILL ACT ON US BLOCKADE",
     "body": ("A Guards navy official said Iran will soon act on the US "
              "blockade after the June deal collapsed."),
     "source": "REUTERS - 6 DEC 2026"},
    {"kicker": "UNITED STATES - MARKETS", "color": TEAL,
     "headline": "FED SET FOR DECEMBER RATE RISE",
     "body": ("A 25-point Fed rise is priced for 9 Dec; the dollar hit "
              "a 19-month high."),
     "source": "REUTERS - 6 DEC 2026"},
]
GRID = [
    {"kicker": "CLIMATE", "color": TEAL, "scene": "globe",
     "headline": "EL NINO TO LAST INTO 2027",
     "body": ("The strongest El Nino on record will persist into 2027, "
              "the WMO says."),
     "source": "REUTERS - 6 DEC 2026"},
    {"kicker": "UNITED KINGDOM", "color": NAVY, "scene": "parliament",
     "headline": "MAYOR QUITS REFORM UK",
     "body": ("Hull mayor Luke Campbell quit Reform UK, blaming national "
              "politics."),
     "source": "BBC - 6 DEC 2026"},
    {"kicker": "MIDDLE EAST - ASIA", "color": RED, "scene": "dove",
     "headline": "GAZA FORCE: JAKARTA WAITS",
     "body": ("Indonesia awaits clarity on Israel's limited Gaza force "
              "mission."),
     "source": "REUTERS - 6 DEC 2026"},
    {"kicker": "ASIA - UNITED STATES", "color": NAVY, "scene": "trade",
     "headline": "INDIA-US TRADE TALKS GAIN",
     "body": ("India flagged positive signs from US trade talks in New "
              "Delhi this week."),
     "source": "REUTERS - 6 DEC 2026"},
    {"kicker": "TECHNOLOGY", "color": TEAL, "scene": "chip",
     "headline": "NVIDIA CHIEF FACES SENATE",
     "body": ("Nvidia chief Jensen Huang faces a Senate grilling over AI "
              "chip exports."),
     "source": "BBC - 6 DEC 2026"},
    {"kicker": "UNITED KINGDOM", "color": DARKRED, "scene": "coins",
     "headline": "MINERS WIN £1.2BN PAYOUT",
     "body": "The Chancellor confirmed a £1.2bn miners' pension cash move.",
     "source": "BBC - 6 DEC 2026"},
]
SPORT = [
    {"kicker": "SPORT", "color": RED, "scene": "ball",
     "headline": "DERBY DAY IN NORTH LONDON",
     "body": "Tottenham host Arsenal at 16:30 GMT today.",
     "source": "PREMIER LEAGUE 6 DEC"},
    {"kicker": "SPORT", "color": RED, "scene": "ball",
     "headline": "HULL STUN BOURNEMOUTH 2-0",
     "body": "Hull City won 2-0 away at Bournemouth.",
     "source": "PREMIER LEAGUE 6 DEC"},
    {"kicker": "MARKETS", "color": TEAL, "scene": "chart",
     "headline": "DOLLAR AT 19-MONTH HIGH",
     "body": "The dollar topped 160 yen; Brent $95.33.",
     "source": "REUTERS 6 DEC"},
]
ALSO = [
    {"kicker": "UNITED KINGDOM", "color": NAVY,
     "headline": "GIRL DIES IN CHANNEL BID", "source": "BBC - 6 DEC"},
    {"kicker": "ASIA", "color": TEAL,
     "headline": "EX-PM ACQUITTED OF SEDITION", "source": "REUTERS 6 DEC"},
    {"kicker": "ENERGY", "color": DARKRED,
     "headline": "ASIA LNG IMPORTS TO FALL", "source": "REUTERS 6 DEC"},
    {"kicker": "TECHNOLOGY", "color": NAVY,
     "headline": "AI ATTACKS: WHO SHOULD PAY?", "source": "REUTERS 6 DEC"},
    {"kicker": "UNITED STATES", "color": RED,
     "headline": "US SNUBS IMF AT G20 SUMMIT", "source": "REUTERS 6 DEC"},
]
FOOTER_BG = ("EARLIER THIS WEEK: Buffett dies at 96 - Caine dies at 93 "
             "- Blast kills 5 in Russia")
FOOTER_SRC = ("Sources: Reuters, BBC, Bloomberg, WMO, Premier League "
              "- 6 December 2026")


# -------------------------------------------------------------------- layout
def masthead(cv):
    cv.text_center(W // 2, 10, "THE WORLD TODAY", 6, INK, bold=True)
    cv.hline(14, 58, W - 28, RULE, 2)
    cv.text_center(W // 2, 64, "SUNDAY 6 DECEMBER 2026 - 17 STORIES - 8 REGIONS",
                   3, DARKRED, bold=True)
    cv.hline(14, 88, W - 28, RULE, 3)


def lead_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, CARD)
    cv.border(x, y, w, h, RULE, 1)
    kicker_bar(cv, x + 1, y + 1, w - 2, st["kicker"], st["color"])
    SCENES[st["scene"]](cv, x + 1, y + 21, w - 2, 150)
    hy = y + 177
    hl = wrap_text(st["headline"], 3, w - 20)
    assert len(hl) == 1, "lead headline must fit one line: %r" % st["headline"]
    cv.text(x + 10, hy, hl[0], 3, INK, bold=True)
    bl = wrap_text(st["body"], 2, w - 20)
    assert len(bl) <= 3, "lead body too long: %r" % st["body"]
    yy = hy + 27 + 6
    for ln in bl:
        cv.text(x + 10, yy, ln, 2, SOFTINK)
        yy += 18
    source_line(cv, x + 10, y + h - 22, st["source"])


def side_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, CARD)
    cv.border(x, y, w, h, RULE, 1)
    kicker_bar(cv, x + 1, y + 1, w - 2, st["kicker"], st["color"])
    hl = wrap_text(st["headline"], 2, w - 20)
    assert len(hl) <= 2, "side headline too long: %r" % st["headline"]
    yy = y + 27
    for ln in hl:
        cv.text(x + 10, yy, ln, 2, INK, bold=True)
        yy += 18
    bl = wrap_text(st["body"], 2, w - 20)
    assert len(bl) <= 3, "side body too long: %r" % st["body"]
    yy += 4
    for ln in bl:
        cv.text(x + 10, yy, ln, 2, SOFTINK)
        yy += 18
    source_line(cv, x + 10, y + h - 22, st["source"])


def grid_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, CARD)
    cv.border(x, y, w, h, RULE, 1)
    kicker_bar(cv, x + 1, y + 1, w - 2, st["kicker"], st["color"])
    SCENES[st["scene"]](cv, x + 1, y + 21, w - 2, 40)
    hy = y + 66
    hl = wrap_text(st["headline"], 2, w - 20)
    assert len(hl) == 1, "grid headline must fit one line: %r" % st["headline"]
    cv.text(x + 10, hy, hl[0], 2, INK, bold=True)
    bl = wrap_text(st["body"], 2, w - 20)
    assert len(bl) <= 3, "grid body too long: %r" % st["body"]
    yy = hy + 22
    for ln in bl:
        cv.text(x + 10, yy, ln, 2, SOFTINK)
        yy += 18
    source_line(cv, x + 10, y + h - 22, st["source"])


def sport_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, CARD)
    cv.border(x, y, w, h, RULE, 1)
    kicker_bar(cv, x + 1, y + 1, w - 2, st["kicker"], st["color"])
    SCENES[st["scene"]](cv, x + 1, y + 21, w - 2, 28)
    hy = y + 51
    hl = wrap_text(st["headline"], 2, w - 20)
    assert len(hl) == 1, "sport headline must fit one line: %r" % st["headline"]
    cv.text(x + 10, hy, hl[0], 2, INK, bold=True)
    bl = wrap_text(st["body"], 2, w - 20)
    assert len(bl) <= 2, "sport body too long: %r" % st["body"]
    yy = hy + 20
    for ln in bl:
        cv.text(x + 10, yy, ln, 2, SOFTINK)
        yy += 18
    source_line(cv, x + 10, y + h - 22, st["source"])


def also_item(cv, x, y, w, h, st):
    cv.text(x, y + 1, st["kicker"], 2, st["color"], bold=True)
    hl = wrap_text(st["headline"], 2, w)
    assert len(hl) <= 2, "also headline too long: %r" % st["headline"]
    yy = y + 19
    for ln in hl:
        cv.text(x, yy, ln, 2, INK, bold=True)
        yy += 18
    source_line(cv, x, y + h - 18, st["source"])


def footer(cv, y):
    cv.hline(14, y, W - 28, RULE, 2)
    cv.text(14, y + 8, FOOTER_BG, 2, SOFTINK)
    cv.text(14, y + 28, FOOTER_SRC, 2, SOFTINK)


def build_page():
    cv = Canvas(W, H, PAPER)
    masthead(cv)
    lead_card(cv, 14, 96, 560, 292, LEAD)
    side_card(cv, 586, 96, 424, 140, SIDE[0])
    side_card(cv, 586, 248, 424, 140, SIDE[1])
    cols = [(14, 324), (350, 324), (686, 324)]
    for i, st in enumerate(GRID[:3]):
        grid_card(cv, cols[i][0], 398, cols[i][1], 164, st)
    for i, st in enumerate(GRID[3:]):
        grid_card(cv, cols[i][0], 572, cols[i][1], 164, st)
    for i, st in enumerate(SPORT):
        sport_card(cv, cols[i][0], 746, cols[i][1], 132, st)
    ax = [14, 215, 416, 617, 818]
    aw = [191, 191, 191, 191, 192]
    for i, st in enumerate(ALSO):
        also_item(cv, ax[i], 888, aw[i], 72, st)
    footer(cv, 968)
    return cv


def main():
    # Validation guard: every story slot must be filled before rendering;
    # an empty list would silently leave a blank card on the page.
    assert LEAD and SIDE and GRID and SPORT and ALSO, \
        "story lists must be non-empty"
    cv = build_page()
    data = png_bytes(cv)
    out = resolve_output()
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)
    # Read-back guard: the file on disk must be a valid 1024x1024 PNG.
    with open(out, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "output is not a PNG"
    w_px, h_px = struct.unpack(">II", head[16:24])
    assert (w_px, h_px) == (W, H), \
        "PNG dimensions %dx%d != %dx%d" % (w_px, h_px, W, H)
    print("wrote %s (%d bytes, %dx%d)" % (out, len(data), W, H))
    if len(data) > MAX_BYTES:
        raise SystemExit("ERROR: PNG exceeds 1 MiB cap")


if __name__ == "__main__":
    main()
