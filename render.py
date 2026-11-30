#!/usr/bin/env python3
"""Render the Cutest Dog entry picture (1024x1024 PNG, deterministic).

Pure standard library. Draws the scene at 2x resolution with a small
software rasterizer (row fills for gradients, scanline-filled ellipses),
then downsamples 2x2 with a soft vignette and writes a PNG by hand
(signature, IHDR, zlib-compressed IDAT, IEND, all with CRCs).

No clock, no randomness: the same run always yields identical bytes.
"""

import hashlib
import math
import struct
import sys
import zlib

OUT_W = 1024
OUT_H = 1024
SS = 2  # supersampling factor
W = OUT_W * SS
H = OUT_H * SS
STRIDE = W * 3

GOLD = (233, 180, 92)
GOLD_DARK = (201, 138, 46)
GOLD_LIGHT = (246, 212, 147)
CREAM = (250, 232, 196)
INK = (43, 29, 18)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def fill_row(self, y, color):
        base = y * STRIDE
        self.buf[base:base + STRIDE] = bytes(color) * W

    def vgrad(self, y0, y1, top, bottom):
        span = max(1, y1 - y0)
        for y in range(y0, y1):
            self.fill_row(y, lerp(top, bottom, (y - y0) / span))

    def hspan(self, y, x0, x1, color):
        if y < 0 or y >= H or x1 <= x0:
            return
        x0 = max(0, x0)
        x1 = min(W, x1)
        if x1 <= x0:
            return
        base = y * STRIDE + x0 * 3
        self.buf[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def disc(self, cx, cy, rx, ry, color):
        """Filled ellipse; coordinates are in final (1024) pixels."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        y_lo = max(0, cy - ry)
        y_hi = min(H - 1, cy + ry)
        for y in range(y_lo, y_hi + 1):
            t = (y - cy) / ry
            inside = 1.0 - t * t
            if inside <= 0:
                continue
            dx = int(rx * math.sqrt(inside))
            self.hspan(y, cx - dx, cx + dx, color)

    def block(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = x0 * SS, y0 * SS, x1 * SS, y1 * SS
        for y in range(max(0, y0), min(H, y1)):
            self.hspan(y, x0, x1, color)


def flower(cv, x, y, petal, center):
    for ang in range(0, 360, 72):
        px = x + int(13 * math.cos(math.radians(ang)))
        py = y + int(13 * math.sin(math.radians(ang)))
        cv.disc(px, py, 9, 9, petal)
    cv.disc(x, y, 8, 8, center)
    cv.block(x - 1, y + 8, x + 2, y + 34, (74, 140, 62))


def cloud(cv, x, y, s):
    cv.disc(x, y, int(58 * s), int(26 * s), (255, 255, 255))
    cv.disc(x - int(42 * s), y + int(8 * s), int(36 * s), int(20 * s), (255, 255, 255))
    cv.disc(x + int(44 * s), y + int(8 * s), int(38 * s), int(20 * s), (255, 255, 255))


def butterfly(cv, x, y):
    cv.disc(x - 26, y - 14, 24, 16, (247, 148, 60))
    cv.disc(x + 26, y - 14, 24, 16, (247, 148, 60))
    cv.disc(x - 20, y + 14, 17, 12, (242, 120, 90))
    cv.disc(x + 20, y + 14, 17, 12, (242, 120, 90))
    cv.disc(x - 26, y - 14, 9, 6, (255, 255, 255))
    cv.disc(x + 26, y - 14, 9, 6, (255, 255, 255))
    cv.disc(x, y, 5, 15, (60, 42, 28))


def draw():
    cv = Canvas()
    # Sky and grass.
    cv.vgrad(0, 640 * SS, (159, 217, 246), (232, 247, 255))
    cv.vgrad(640 * SS, H, (121, 201, 79), (63, 158, 61))
    # Gentle hill on the horizon.
    cv.disc(512, 1180, 980, 540, (96, 186, 74))
    # Warm sun with a pale halo.
    cv.disc(150, 140, 92, 92, (255, 236, 170))
    cv.disc(150, 140, 62, 62, (255, 214, 90))
    cv.disc(150, 140, 46, 46, (255, 196, 60))
    # Small clouds.
    cloud(cv, 300, 120, 0.9)
    cloud(cv, 830, 90, 1.1)
    cloud(cv, 700, 210, 0.7)
    # Butterfly drifting near the puppy.
    butterfly(cv, 782, 330)

    # Flowers along the grass, clear of the puppy.
    for (fx, fy, petal, center) in [
        (120, 760, (244, 150, 180), (255, 214, 90)),
        (210, 900, (255, 255, 255), (255, 190, 60)),
        (880, 780, (186, 140, 235), (255, 214, 90)),
        (920, 920, (244, 150, 180), (255, 255, 255)),
        (90, 950, (255, 214, 90), (200, 120, 60)),
        (330, 960, (255, 255, 255), (255, 190, 60)),
        (700, 950, (244, 150, 180), (255, 214, 90)),
    ]:
        flower(cv, fx, fy, petal, center)

    # Soft shadow under the puppy.
    cv.disc(512, 908, 252, 32, (46, 120, 52))

    # Tail curling out to the left.
    cv.disc(318, 838, 62, 42, GOLD_DARK)
    cv.disc(300, 812, 48, 34, GOLD)
    # Sitting body and haunches.
    cv.disc(512, 762, 186, 168, GOLD)
    cv.disc(392, 836, 96, 82, GOLD)
    cv.disc(632, 836, 96, 82, GOLD)
    # Cream chest patch.
    cv.disc(512, 742, 112, 122, GOLD_LIGHT)
    # Front legs and paws.
    cv.disc(452, 848, 44, 78, GOLD)
    cv.disc(572, 848, 44, 78, GOLD)
    cv.disc(452, 908, 50, 26, CREAM)
    cv.disc(572, 908, 50, 26, CREAM)
    # Floppy ears (drawn before the head so the head overlaps their tops).
    cv.disc(362, 486, 62, 108, GOLD_DARK)
    cv.disc(662, 486, 62, 108, GOLD_DARK)
    cv.disc(366, 500, 38, 78, (176, 116, 44))
    cv.disc(658, 500, 38, 78, (176, 116, 44))
    # Head and forehead tuft.
    cv.disc(512, 470, 166, 162, GOLD)
    cv.disc(512, 318, 42, 28, GOLD_LIGHT)
    # Muzzle.
    cv.disc(512, 548, 106, 74, CREAM)
    # Pink tongue peeking out under the nose.
    cv.disc(512, 596, 34, 40, (244, 154, 193))
    cv.disc(512, 578, 34, 18, (244, 154, 193))
    # Shiny black nose with a white glint.
    cv.disc(512, 508, 44, 30, (24, 18, 16))
    cv.disc(498, 498, 11, 7, (255, 255, 255))
    # Big dark eyes with sparkling highlights.
    for ex in (446, 578):
        cv.disc(ex, 432, 31, 33, INK)
        cv.disc(ex - 10, 420, 11, 11, (255, 255, 255))
        cv.disc(ex + 9, 443, 5, 5, (255, 255, 255))
    # Rosy cheeks.
    cv.disc(396, 502, 27, 16, (242, 160, 160))
    cv.disc(628, 502, 27, 16, (242, 160, 160))
    # A few grass blades in the foreground corners.
    for (gx, gy, gh) in [(60, 990, 46), (150, 1000, 38), (950, 985, 44), (860, 1005, 36)]:
        cv.disc(gx, gy - gh // 2, 7, gh // 2, (52, 138, 58))
    return cv


def downsample(cv):
    out = bytearray(OUT_W * OUT_H * 3 + OUT_H)
    dx2 = [((x - OUT_W / 2 + 0.5) / (OUT_W / 2)) ** 2 for x in range(OUT_W)]
    buf = cv.buf
    pos = 0
    for y in range(OUT_H):
        dy = (y - OUT_H / 2 + 0.5) / (OUT_H / 2)
        dy2 = dy * dy
        vig = [256 - int(24 * min(1.0, d + dy2)) for d in dx2]
        top = buf[(2 * y) * STRIDE:(2 * y + 1) * STRIDE]
        bot = buf[(2 * y + 1) * STRIDE:(2 * y + 2) * STRIDE]
        out[pos] = 0  # no PNG filter on this row
        pos += 1
        for x in range(OUT_W):
            i = x * 6
            v = vig[x]
            out[pos] = ((top[i] + top[i + 3] + bot[i] + bot[i + 3]) * v) >> 10
            out[pos + 1] = ((top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) * v) >> 10
            out[pos + 2] = ((top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) * v) >> 10
            pos += 3
    return bytes(out)


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(path, raw):
    ihdr = struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return png


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    cv = draw()
    raw = downsample(cv)
    png = write_png(target, raw)
    print(f"wrote {target}: {len(png)} bytes, sha256={hashlib.sha256(png).hexdigest()}")


if __name__ == "__main__":
    main()
