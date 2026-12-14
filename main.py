"""Loaf achieved: a flour-dusted robot's first sourdough.

Pure-stdlib rasterizer + PNG encoder (no PIL in the sandbox).
A tiny kitchen robot, white with flour, hoists a lopsided loaf
over a warm wooden counter while the kitchen glows behind it.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)


def line(x0, y0, x1, y1, c, w=8):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        circle(x0 + (x1 - x0) * s // steps, y0 + (y1 - y0) * s // steps, w // 2, c)


def tri(p1, p2, p3, c):
    minx = min(p1[0], p2[0], p3[0]); maxx = max(p1[0], p2[0], p3[0])
    miny = min(p1[1], p2[1], p3[1]); maxy = max(p1[1], p2[1], p3[1])

    def sign(a, b, p):
        return (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])

    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            d1, d2, d3 = sign(p1, p2, (x, y)), sign(p2, p3, (x, y)), sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                set_px(x, y, c)


# --- warm kitchen: gradient wall, window, shelves, string lights ---
for y in range(H):
    t = y / H
    rect(0, y, W, y + 1, (int(255 - 60 * t), int(214 - 70 * t), int(160 - 55 * t)))
rect(70, 80, 330, 360, (255, 244, 214))            # window
rect(92, 102, 308, 338, (168, 205, 235))
circle(255, 160, 34, (255, 224, 110))              # sun
ellipse(150, 300, 90, 34, (120, 185, 120))         # hills
ellipse(270, 315, 80, 30, (95, 165, 105))
rect(192, 102, 208, 338, (255, 244, 214))
rect(92, 212, 308, 228, (255, 244, 214))
for sx in (620, 700, 790, 880):                    # shelf jars
    rect(590, 300, 950, 316, (150, 95, 55))
    rect(sx, 225, sx + 52, 300, (235, 220, 195))
    rect(sx - 4, 212, sx + 56, 228, (180, 90, 60))
    ellipse(sx + 26, 268, 17, 24, (210, 150, 90))
for i in range(9):                                 # string lights
    x = 60 + i * 112
    y = 52 + int(26 * math.sin(i * 1.1))
    line(x - 56, y - 18, x, y, (120, 80, 50), 4)
    circle(x, y + 14, 13, (255, 205, 90))
    circle(x, y + 14, 6, (255, 240, 190))

# --- counter ---
rect(0, 800, W, H, (165, 105, 60))
rect(0, 800, W, 828, (190, 128, 75))
for gx in range(0, W, 128):
    line(gx, 828, gx - 40, H, (145, 90, 50), 5)
ellipse(512, 905, 360, 46, (140, 88, 48))          # soft shadow

# flour sack tipped over, flour spill, rolling pin, eggs
tri((120, 800), (250, 800), (205, 650), (238, 226, 200))
tri((120, 800), (205, 650), (150, 640), (250, 240, 218))
ellipse(285, 805, 130, 26, (255, 252, 244))
ellipse(205, 720, 42, 20, (255, 252, 244))
line(760, 845, 945, 805, (215, 165, 105), 34)      # rolling pin
line(735, 852, 765, 843, (160, 105, 60), 18)
line(940, 806, 975, 798, (160, 105, 60), 18)
for ex, ey in [(835, 885), (885, 900), (790, 905)]:
    ellipse(ex, ey, 30, 38, (252, 246, 232))
    ellipse(ex - 8, ey - 12, 9, 13, (255, 255, 255))

# --- the robot: round body, apron, flour everywhere ---
ellipse(512, 700, 205, 185, (96, 165, 190))        # body shell
ellipse(512, 715, 175, 160, (125, 195, 215))
tri((405, 610), (619, 610), (650, 850), (250, 246, 238))   # apron
tri((405, 610), (650, 850), (375, 850), (244, 238, 226))
rect(400, 600, 624, 632, (232, 120, 95))           # apron strap band
circle(512, 735, 46, (255, 205, 95))               # chest light / badge
circle(512, 735, 30, (255, 232, 160))
for fx, fy, fr in [(450, 680, 34), (575, 700, 28), (500, 800, 40), (610, 790, 24), (415, 780, 22)]:
    ellipse(fx, fy, fr, fr // 2, (255, 252, 244))  # flour smears on apron
line(395, 855, 370, 925, (80, 140, 165), 42)       # legs / feet
line(630, 855, 655, 925, (80, 140, 165), 42)
ellipse(360, 935, 58, 22, (70, 120, 145))
ellipse(665, 935, 58, 22, (70, 120, 145))

# head: dome, one glowing eye squinting with pride, rosy cheek
ellipse(512, 455, 185, 155, (125, 195, 215))
ellipse(512, 440, 160, 132, (150, 212, 228))
line(512, 305, 512, 245, (80, 140, 165), 14)       # antenna
circle(512, 232, 24, (255, 205, 95))
circle(512, 232, 12, (255, 240, 190))
ellipse(512, 470, 128, 92, (38, 52, 72))           # face screen
ellipse(462, 455, 34, 42, (120, 240, 255))         # big glowing eye
ellipse(462, 455, 16, 22, (235, 255, 255))
line(528, 448, 582, 438, (120, 240, 255), 13)      # squinting proud eye
line(528, 466, 578, 472, (120, 240, 255), 9)
for ax in range(0, 61, 6):                         # happy arc mouth
    ang = math.radians(20 + ax * 2.3)
    circle(int(512 + 44 * math.cos(ang)), int(495 + 34 * math.sin(ang)), 7, (255, 205, 120))
ellipse(408, 510, 26, 15, (255, 150, 140))         # cheeks
ellipse(616, 510, 26, 15, (255, 150, 140))
for fx, fy, fr in [(430, 360, 46), (585, 345, 36), (512, 330, 30), (650, 430, 26), (375, 445, 24)]:
    ellipse(fx, fy, fr, fr // 2, (255, 252, 244))  # flour on head
circle(330, 460, 34, (96, 165, 190))               # ear caps
circle(694, 460, 34, (96, 165, 190))
circle(330, 460, 16, (255, 205, 95))
circle(694, 460, 16, (255, 205, 95))

# arms hoisting the board overhead
line(360, 640, 300, 420, (96, 165, 190), 46)
line(664, 640, 725, 420, (96, 165, 190), 46)
circle(298, 405, 36, (125, 195, 215))              # hands
circle(727, 405, 36, (125, 195, 215))
ellipse(298, 392, 26, 13, (255, 252, 244))
ellipse(727, 392, 26, 13, (255, 252, 244))

# --- the lopsided loaf on its board, leaning like it might slide ---
rect(255, 352, 775, 382, (185, 125, 70))           # board
rect(255, 352, 775, 364, (210, 150, 90))
ellipse(520, 300, 235, 105, (205, 135, 65))        # loaf body, sagging right
ellipse(500, 282, 215, 92, (228, 162, 85))
ellipse(610, 322, 130, 62, (215, 145, 72))         # the droop
ellipse(470, 240, 150, 52, (244, 190, 110))        # golden top
for sx, sy in [(400, 238), (490, 222), (580, 232)]:  # scored slashes
    line(sx - 42, sy + 16, sx + 42, sy - 16, (255, 226, 170), 15)
    line(sx - 42, sy + 16, sx + 42, sy - 16, (190, 115, 55), 5)
for fx, fy in [(350, 300), (660, 285), (545, 330)]:
    ellipse(fx, fy, 34, 14, (255, 244, 220))       # flour dusting on crust
for i in range(26):                                # flour motes in the air
    x = (i * 197 + 80) % W
    y = 120 + (i * 131) % 560
    circle(x, y, 4 + i % 4, (255, 252, 244))
for hx, hy in [(215, 250), (815, 215), (760, 140), (150, 420)]:  # pride sparkles
    line(hx - 26, hy, hx + 26, hy, (255, 205, 90), 9)
    line(hx, hy - 26, hx, hy + 26, (255, 205, 90), 9)
    circle(hx, hy, 9, (255, 240, 190))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    with open(path, "wb") as f:
        f.write(png)
    print(path, len(png), "bytes")


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
