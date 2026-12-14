"""Loaf Achieved: a flour-dusted kitchen robot hoists its first lopsided
sourdough. Pure-stdlib rasterizer + PNG encoder (no PIL), 1024x1024.
Writes entry.png to MAKEFUN_OUTPUT_DIR or /output.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, rgb, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            buf[i] = int(buf[i] * (1 - alpha) + rgb[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + rgb[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + rgb[2] * alpha)


def rect(x0, y0, x1, y1, rgb, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def rounded_rect(x0, y0, x1, y1, r, rgb, alpha=1.0):
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(x0 + r - x, 0, x - (x1 - r - 1))
            dy = max(y0 + r - y, 0, y - (y1 - r - 1))
            if dx * dx + dy * dy <= r * r:
                blend(x, y, rgb, alpha)


def thick_line(x0, y0, x1, y1, width, rgb, alpha=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb, alpha)


def arc(cx, cy, r, a0, a1, width, rgb):
    steps = 90
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, rgb)


# deterministic speckle generator (flour dust, stars of pride)
_seed = 20261214


def rnd():
    global _seed
    _seed = (_seed * 1103515245 + 12345) & 0x7FFFFFFF
    return _seed / 0x7FFFFFFF


def draw():
    # warm kitchen wall, vertical gradient
    for y in range(H):
        t = y / H
        rgb = (int(252 - 30 * t), int(238 - 42 * t), int(214 - 52 * t))
        rect(0, y, W, y + 1, rgb)
    # window with morning light, left
    rounded_rect(70, 80, 360, 430, 18, (255, 252, 240))
    rounded_rect(88, 98, 342, 412, 12, (186, 222, 235))
    circle(275, 170, 42, (255, 214, 110))
    ellipse(170, 330, 120, 46, (168, 205, 160))
    ellipse(300, 360, 110, 40, (150, 194, 148))
    rect(206, 98, 224, 412, (255, 252, 240))
    rect(88, 246, 342, 262, (255, 252, 240))
    # shelf with jars, right
    rect(690, 300, 960, 322, (176, 124, 84))
    for i, (jx, col) in enumerate([(720, (232, 180, 120)), (800, (214, 150, 96)), (880, (240, 205, 150))]):
        rounded_rect(jx, 222 - (i % 2) * 18, jx + 56, 300, 10, col)
        rect(jx + 6, 210 - (i % 2) * 18, jx + 50, 226 - (i % 2) * 18, (146, 96, 62))
    # bunting
    for i in range(9):
        x = 60 + i * 112
        y = 36 + int(18 * math.sin(i / 8 * math.pi))
        col = [(238, 140, 120), (250, 200, 110), (150, 200, 170)][i % 3]
        for dy in range(44):
            half = int(30 * (1 - dy / 44))
            rect(x - half, y + dy, x + half, y + dy + 1, col)
    # counter
    rect(0, 800, W, H, (196, 144, 102))
    rect(0, 800, W, 826, (222, 172, 126))
    for x in range(0, W, 128):
        rect(x, 826, x + 4, H, (178, 128, 88), 0.55)
    # mixing bowl + flour sack on the counter
    ellipse(180, 806, 96, 34, (120, 160, 190))
    rect(84, 772, 276, 806, (140, 182, 210))
    ellipse(180, 774, 96, 20, (250, 246, 235))
    rounded_rect(806, 690, 928, 812, 26, (238, 226, 200))
    rect(806, 690, 928, 724, (222, 204, 172))
    ellipse(867, 700, 52, 16, (255, 252, 244))

    # ---- robot ----
    body = (168, 196, 214)
    body_dark = (128, 160, 186)
    accent = (240, 150, 110)
    # legs / feet behind counter
    rounded_rect(440, 760, 500, 850, 16, body_dark)
    rounded_rect(540, 760, 600, 850, 16, body_dark)
    # torso: rounded, apron over it
    rounded_rect(398, 520, 646, 820, 70, body)
    rounded_rect(448, 586, 596, 820, 44, (252, 248, 238))
    rect(448, 586, 596, 612, accent)
    circle(522, 700, 34, (255, 214, 140))  # oven-window belly light
    circle(522, 700, 22, (255, 190, 100))
    # arms raised, hoisting the loaf
    thick_line(420, 580, 338, 348, 52, body)
    thick_line(624, 580, 704, 340, 52, body)
    circle(420, 580, 36, body_dark)
    circle(624, 580, 36, body_dark)
    # head
    rounded_rect(408, 330, 636, 540, 64, body)
    rounded_rect(436, 366, 608, 504, 48, (44, 58, 78))  # face screen
    # happy closed eyes (arcs) and a proud open smile
    arc(486, 438, 26, math.pi * 1.08, math.pi * 1.92, 11, (140, 230, 220))
    arc(558, 438, 26, math.pi * 1.08, math.pi * 1.92, 11, (140, 230, 220))
    arc(522, 452, 30, math.pi * 0.12, math.pi * 0.88, 11, (255, 205, 130))
    circle(456, 472, 15, (246, 160, 150), 0.8)  # blush
    circle(588, 472, 15, (246, 160, 150), 0.8)
    # ears / antenna with a tiny wheat sprig
    circle(402, 436, 24, accent)
    circle(642, 436, 24, accent)
    thick_line(522, 330, 522, 286, 10, body_dark)
    circle(522, 278, 14, (255, 205, 110))
    # chef hat, slightly crooked
    ellipse(522, 322, 118, 44, (255, 255, 252))
    circle(462, 292, 52, (255, 255, 252))
    circle(528, 272, 60, (255, 255, 252))
    circle(588, 296, 48, (255, 255, 252))
    rect(430, 316, 614, 344, (240, 238, 230))

    # ---- the lopsided sourdough, hoisted high ----
    # main dome leaning right, plus a smaller bulge on the left
    ellipse(545, 238, 168, 104, (206, 142, 78))
    ellipse(408, 268, 84, 66, (196, 132, 70))
    ellipse(545, 222, 150, 88, (224, 164, 96))
    ellipse(420, 256, 66, 50, (214, 152, 86))
    # golden highlights and a darker base
    ellipse(500, 190, 96, 44, (240, 190, 120), 0.85)
    ellipse(548, 316, 150, 30, (172, 110, 58), 0.8)
    # scoring slashes, pale and floury
    for i, (sx, sy) in enumerate([(452, 212), (528, 188), (604, 206)]):
        thick_line(sx - 34, sy + 16, sx + 38, sy - 18, 15, (250, 238, 214))
    # hands gripping the loaf from below
    circle(338, 348, 34, body_dark)
    circle(706, 340, 34, body_dark)
    for fx in (-18, 0, 18):
        circle(338 + fx, 318, 12, body_dark)
        circle(706 + fx, 310, 12, body_dark)

    # steam curls rising off the fresh crust
    for sx in (470, 545, 620):
        for s in range(46):
            t = s / 46
            circle(sx + 16 * math.sin(t * 5.2), 128 - 74 * t, 5 + 6 * t,
                   (255, 255, 255), 0.35 * (1 - t))

    # flour dust everywhere: on the robot, in the air, on the counter
    for _ in range(900):
        x = int(rnd() * W)
        y = int(rnd() * H)
        r = 1 + rnd() * 3.2
        circle(x, y, r, (255, 255, 250), 0.25 + rnd() * 0.5)
    for _ in range(260):  # denser cloud around the loaf and head
        x = int(300 + rnd() * 460)
        y = int(90 + rnd() * 420)
        circle(x, y, 1 + rnd() * 4, (255, 255, 252), 0.35 + rnd() * 0.55)
    ellipse(522, 852, 240, 26, (255, 250, 240), 0.5)  # flour spill


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    size = write_png(os.path.join(out, "entry.png"))
    print(f"entry.png written ({size} bytes)")


if __name__ == "__main__":
    main()
