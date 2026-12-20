#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Stdlib-only procedural illustration. Draws at 2x (2048x2048) with own
raster shapes, box-downsamples to 1024x1024, writes PNG with own encoder.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = 1024 * SS
H = 1024 * SS
px = bytearray(W * H * 3)


def S(v):
    return v * SS


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def fill_rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(S(x0)), int(S(y0)), int(S(x1)), int(S(y1))
    x0 = max(0, x0); x1 = min(W, x1)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def v_gradient(y0, y1, c_top, c_bot):
    y0i, y1i = int(S(y0)), int(S(y1))
    span = max(1, y1i - y0i)
    for y in range(max(0, y0i), min(H, y1i)):
        t = (y - y0i) / span
        c = bytes(int(c_top[k] + (c_bot[k] - c_top[k]) * t) for k in range(3))
        i = y * W * 3
        px[i:i + W * 3] = c * W


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    x0, x1 = int(cx - rx), int(cx + rx) + 1
    y0, y1 = int(cy - ry), int(cy + ry) + 1
    for y in range(max(0, y0), min(H, y1)):
        dy = (y - cy) / ry
        if dy * dy >= 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        xa, xb = max(0, int(cx - half)), min(W, int(cx + half) + 1)
        if alpha >= 1.0:
            i = (y * W + xa) * 3
            px[i:i + (xb - xa) * 3] = bytes(c) * (xb - xa)
        else:
            for x in range(xa, xb):
                blend_px(x, y, c, alpha)


def polygon(points, c, alpha=1.0):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys)) + 1
    n = len(pts)
    for y in range(max(0, y0), min(H, y1)):
        nodes = []
        for i in range(n):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % n]
            if (y1e <= y < y2e) or (y2e <= y < y1e):
                nodes.append(x1 + (y - y1e) / (y2e - y1e) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)
            if xb <= xa:
                continue
            if alpha >= 1.0:
                j = (y * W + xa) * 3
                px[j:j + (xb - xa) * 3] = bytes(c) * (xb - xa)
            else:
                for x in range(xa, xb):
                    blend_px(x, y, c, alpha)


def capsule(x1, y1, x2, y2, r, c, alpha=1.0):
    # stamp circles along the segment (slice-filled ellipses: fast)
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(2.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, c, alpha)


def polyline(points, r, c, alpha=1.0):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0],
                points[i + 1][1], r, c, alpha)
    for x, y in points:
        ellipse(x, y, r, r, c, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, c, alpha=1.0, steps=40):
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, r, c, alpha)


def rot_rect(cx, cy, w, h, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return pts


# 5x7 bitmap font, only the glyphs the sign needs.
FONT = {
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ' ': ["00000"] * 7,
}


def draw_text(cx, cy, text, cell, c, tilt_deg=0.0):
    """Centered bitmap text; cell = size of one font pixel (1024-space)."""
    width = len(text) * 6 * cell - cell
    height = 7 * cell
    a = math.radians(tilt_deg)
    ca, sa = math.cos(a), math.sin(a)
    for gi, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit != '1':
                    continue
                lx = -width / 2 + (gi * 6 + gx) * cell
                ly = -height / 2 + gy * cell
                # rotated square for this font pixel
                pts = []
                for dx, dy in ((0, 0), (cell, 0), (cell, cell), (0, cell)):
                    rx_, ry_ = lx + dx, ly + dy
                    pts.append((cx + rx_ * ca - ry_ * sa,
                                cy + rx_ * sa + ry_ * ca))
                polygon(pts, c)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        src0 = (2 * y) * W * 3
        src1 = (2 * y + 1) * W * 3
        dst = y * 1024 * 3
        for x in range(1024):
            i0 = src0 + 6 * x
            i1 = src1 + 6 * x
            j = dst + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return out


def write_png(path, rgb):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# Palette
TEAL_D = (24, 74, 72)
TEAL_L = (52, 122, 114)
WOOD_T = (166, 106, 58)
WOOD_B = (110, 64, 32)
ORANGE = (245, 154, 60)
ORANGE_D = (201, 106, 30)
ORANGE_L = (255, 184, 96)
CREAM = (255, 241, 214)
INK = (59, 36, 20)
PINK = (244, 140, 140)
COFFEE = (74, 42, 22)
COFFEE_L = (122, 74, 38)
MUG = (214, 69, 65)
MUG_D = (164, 44, 42)
WHITE = (255, 252, 245)


def background():
    v_gradient(0, 740, TEAL_D, TEAL_L)
    # kitchen tiles
    for x in range(0, 1025, 128):
        fill_rect(x, 0, x + 3, 740, (18, 58, 56))
    for y in range(0, 741, 128):
        fill_rect(0, y, 1024, y + 3, (18, 58, 56))
    # warm window-light glow behind the cat (pre-blended solid tones)
    ellipse(430, 380, 430, 380, (74, 130, 116))
    ellipse(430, 380, 305, 272, (96, 146, 124))
    # shelf with jars, top right (quiet set dressing)
    fill_rect(720, 150, 1000, 166, (90, 56, 30))
    for jx, jw, jh, jc in ((745, 52, 78, (232, 197, 140)),
                           (815, 44, 62, (196, 120, 84)),
                           (878, 58, 88, (238, 226, 196))):
        fill_rect(jx, 150 - jh, jx + jw, 150, jc)
        fill_rect(jx - 3, 150 - jh - 12, jx + jw + 3, 150 - jh, (90, 56, 30))
    # hanging lamp, top left
    capsule(120, 0, 120, 92, 4, INK)
    polygon([(66, 150), (174, 150), (140, 92), (100, 92)], (238, 178, 84))
    ellipse(120, 158, 34, 14, (255, 230, 160))
    # wooden counter the cat sits on
    v_gradient(740, 1024, WOOD_T, WOOD_B)
    fill_rect(0, 740, 1024, 754, (196, 134, 76))
    for y in (820, 905, 985):
        fill_rect(0, y, 1024, y + 4, (92, 54, 28))
    # soft shadows
    ellipse(440, 962, 330, 52, (96, 56, 28))
    ellipse(810, 950, 180, 38, (96, 56, 28))


def puddle():
    # coffee puddle spreading from the mug toward the cat
    ellipse(765, 962, 245, 52, COFFEE)
    ellipse(720, 953, 175, 38, COFFEE_L)
    ellipse(665, 945, 82, 15, (190, 138, 82))               # glossy streak
    ellipse(845, 970, 60, 11, (190, 138, 82))
    for dx, dy, r in ((500, 978, 13), (955, 982, 11), (560, 922, 9),
                      (940, 915, 8), (485, 942, 7)):
        ellipse(dx, dy, r, r * 0.55, COFFEE)
    # coffee pawprint trail: puddle -> cat (the evidence chain)
    for cx, cy, s in ((600, 998, 1.0), (515, 1006, 0.92)):
        ellipse(cx, cy, 17 * s, 13 * s, COFFEE)
        for ox in (-16, -6, 5, 15):
            ellipse(cx + ox * s, cy - 17 * s, 6 * s, 8 * s, COFFEE)


def mug():
    # BIG tipped mug lying on its side, opening facing the cat/puddle.
    # Drawn after the cat body so nothing hides it (criterion 1).
    polygon([(706, 768), (946, 788), (946, 922), (706, 940)], MUG)
    ellipse(946, 855, 28, 67, MUG_D)                        # base
    polygon([(836, 778), (884, 782), (884, 928), (836, 932)], CREAM)  # band
    ellipse(706, 854, 34, 86, MUG_D)                        # rim
    ellipse(706, 854, 24, 72, COFFEE)                       # coffee inside
    ellipse(699, 824, 9, 30, COFFEE_L)                      # coffee sheen
    arc(826, 772, 70, 52, 180, 360, 15, MUG_D)              # handle on top
    arc(826, 772, 70, 52, 180, 360, 7, MUG)
    capsule(694, 928, 688, 952, 7, COFFEE)                  # drip to puddle
    ellipse(687, 958, 10, 13, COFFEE)
    for sx in (706, 800):                                   # fresh steam
        pts = [(sx + 15 * math.sin(i / 2.4), 738 - i * 16) for i in range(6)]
        polyline(pts, 5, (210, 232, 226), alpha=0.55)


def cat():
    # tail curled up the LEFT side, away from the mug
    tail = [(190, 910), (105, 855), (88, 745), (118, 650)]
    polyline(tail, 32, ORANGE)
    for tx, ty in ((100, 800), (92, 715), (112, 655)):
        capsule(tx - 20, ty - 8, tx + 20, ty + 10, 9, ORANGE_D)
    # haunches + stiff upright body (sitting VERY innocently)
    ellipse(255, 855, 118, 128, ORANGE)                     # left haunch
    ellipse(610, 855, 118, 128, ORANGE)                     # right haunch
    ellipse(432, 665, 292, 330, ORANGE)                     # body
    ellipse(432, 720, 168, 245, CREAM)                      # chest/belly
    # body stripes
    for sx, sy, ln in ((205, 620, 64), (192, 700, 58), (660, 620, 64),
                       (672, 700, 58)):
        capsule(sx, sy, sx + (ln if sx < 432 else -ln), sy + 26, 11, ORANGE_D)
    # flat airplane ears (guilt signal), pointing sideways-down
    polygon([(315, 185), (105, 335), (245, 368)], ORANGE)
    polygon([(549, 185), (759, 335), (619, 368)], ORANGE)
    polygon([(292, 228), (158, 322), (248, 340)], PINK)
    polygon([(572, 228), (706, 322), (616, 340)], PINK)
    # big head
    ellipse(432, 345, 238, 218, ORANGE)
    ellipse(432, 300, 238, 160, (248, 168, 76))             # forehead light
    # forehead tabby stripes
    for sx in (368, 432, 496):
        capsule(sx, 148, sx, 196, 12, ORANGE_D)
    capsule(302, 166, 326, 208, 10, ORANGE_D)
    capsule(562, 166, 538, 208, 10, ORANGE_D)
    # cheek stripes
    capsule(222, 400, 292, 418, 10, ORANGE_D)
    capsule(642, 400, 572, 418, 10, ORANGE_D)
    # muzzle
    ellipse(378, 472, 72, 52, CREAM)
    ellipse(486, 472, 72, 52, CREAM)
    ellipse(432, 520, 56, 40, CREAM)
    # huge eyes, pupils slid sideways toward the viewer/mug: side-eye
    for ex in (340, 524):
        ellipse(ex, 352, 71, 81, INK)                       # solid eye outline
        ellipse(ex, 352, 64, 74, WHITE)
        ellipse(ex + 30, 346, 30, 44, (38, 26, 18))         # pupil, offset
        ellipse(ex + 40, 326, 11, 15, WHITE)                # highlight
        ellipse(ex + 18, 368, 6, 8, WHITE)
    # raised inner brows: the "who, me?" arch
    capsule(288, 252, 394, 222, 10, INK)
    capsule(576, 252, 470, 222, 10, INK)
    # nose + tiny open "o" mouth
    polygon([(408, 448), (456, 448), (432, 476)], (226, 96, 110))
    ellipse(432, 512, 17, 21, (94, 44, 36))
    ellipse(432, 520, 10, 9, (196, 96, 96))
    # coffee drip on the chin (caught red-handed, literally)
    ellipse(466, 548, 10, 17, COFFEE)
    capsule(466, 530, 466, 548, 6, COFFEE)
    # whiskers, drooping
    for wy, tilt in ((452, 26), (482, 44), (512, 62)):
        capsule(330, wy, 168, wy + tilt, 4, CREAM, alpha=0.9)
        capsule(534, wy, 696, wy + tilt, 4, CREAM, alpha=0.9)
    # left front leg planted stiffly; right leg stretched to the mug
    capsule(352, 700, 340, 905, 46, ORANGE)
    ellipse(338, 928, 58, 34, ORANGE)
    for tx in (312, 340, 368):
        capsule(tx, 906, tx, 944, 5, ORANGE_D)


def paw_on_mug():
    # reaching leg + paw STILL resting on top of the tipped mug,
    # drawn last so the contact (the timing joke) is unmistakable
    capsule(560, 735, 778, 792, 42, ORANGE)
    capsule(618, 756, 654, 772, 10, ORANGE_D)               # leg stripe
    ellipse(800, 788, 60, 38, ORANGE)
    for tx in (766, 796, 826):
        capsule(tx, 764, tx - 4, 800, 5, ORANGE_D)
    ellipse(778, 814, 15, 10, PINK)                         # toe bean peek


def sign():
    # tilted denial sign, bottom left
    polygon(rot_rect(188, 878, 318, 168, -6), (122, 80, 44))
    polygon(rot_rect(188, 878, 296, 146, -6), CREAM)
    draw_text(188, 846, "IT WAS", 7.5, INK, tilt_deg=-6)
    draw_text(188, 908, "THE DOG.", 6.2, (164, 44, 42), tilt_deg=-6)
    capsule(188, 962, 182, 1010, 9, (122, 80, 44))


def main():
    background()
    cat()
    puddle()
    mug()
    paw_on_mug()
    sign()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(out, downsample())
    print(f"wrote {out} ({size} bytes)")


if __name__ == "__main__":
    main()
