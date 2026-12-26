#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Draws one wordless western-duel picture with the Python standard library
only (no Pillow, no network): a round robot vacuum in a tilted cowboy hat,
side brush hovering like a gunslinger's hand, faces one lone striped sock
standing its ground on a living-room rug at high noon.
Writes /output/entry.png (1024x1024), falling back to ./entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor for anti-aliasing
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


def _span(y, x0, x1, col):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0); x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col):
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), col)


def poly(pts, col):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), col)


def line(x1, y1, x2, y2, w, col):
    """Thick line as a capsule-ish polygon."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
    ellipse(x1, y1, w / 2, w / 2, col)
    ellipse(x2, y2, w / 2, w / 2, col)


def arc(cx, cy, rx, ry, a0, a1, w, col, steps=40):
    px = py = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        if px is not None:
            line(px, py, x, y, w, col)
        px, py = x, y


def ring(cx, cy, rx, ry, w, col):
    arc(cx, cy, rx, ry, 0, 360, w, col, steps=72)


# ---------------------------------------------------------------- palette
WALL   = C("#f3dfba"); WALL_D = C("#e8cda0"); TRIM = C("#b98a5a")
WOOD   = C("#9a6a42"); WOOD_D = C("#7d5433"); WOOD_L = C("#b07f52")
RUG    = C("#c1553b"); RUG_D  = C("#9c3f2a"); RUG_C = C("#e8c98f")
INK    = C("#2b2118")
VAC    = C("#2e4a52"); VAC_L  = C("#4a707c"); VAC_T = C("#7fa8b3")
HAT    = C("#8a5a33"); HAT_D  = C("#6e4525"); HAT_B = C("#5a3820")
SOCK   = C("#f2ead8"); SOCK_D = C("#d9cdb2"); RED = C("#c93b3b")
CREAM  = C("#fff6e0"); DUST = C("#e6d3ac"); GOLD = C("#f2b33d")
SUN    = C("#ffd95e"); SKY = C("#ffe9b0"); GREEN = C("#5d8a4a")


def background():
    # wall with warm gradient bands + high-noon window in the middle
    for i in range(64):
        t = i / 63
        col = tuple(int(WALL[j] + (WALL_D[j] - WALL[j]) * t) for j in range(3))
        rect(0, i * 10, W, 10, col)
    # window: arched, sun dead centre like high noon over the duel
    rect(412, 60, 200, 300, TRIM)
    rect(428, 76, 168, 268, SKY)
    ellipse(512, 150, 52, 52, SUN)
    ellipse(512, 150, 66, 66, C("#ffe28a"))
    ellipse(512, 150, 52, 52, SUN)
    for a in range(0, 360, 30):                      # sun rays
        r = math.radians(a)
        line(512 + 74 * math.cos(r), 150 + 74 * math.sin(r),
             512 + 96 * math.cos(r), 150 + 96 * math.sin(r), 7, GOLD)
    rect(504, 76, 16, 268, TRIM)                     # mullions
    rect(428, 200, 168, 14, TRIM)
    poly([(412, 60), (356, 60), (376, 380), (412, 380)], C("#a04a38"))  # curtains
    poly([(612, 60), (668, 60), (648, 380), (612, 380)], C("#a04a38"))
    rect(0, 600, W, 16, TRIM)                        # baseboard
    # framed desert picture, left (wordless western hint)
    rect(96, 120, 190, 140, HAT_D); rect(110, 134, 162, 112, C("#f7d9a0"))
    ellipse(228, 176, 26, 26, SUN)
    poly([(110, 246), (170, 196), (220, 246)], C("#c98a52"))
    poly([(180, 246), (238, 206), (272, 246)], C("#b5763f"))
    # cactus in a pot, right — the saloon plant
    poly([(852, 470), (946, 470), (930, 560), (868, 560)], C("#b05a38"))
    rect(884, 330, 30, 150, GREEN)
    ellipse(899, 330, 15, 18, GREEN)
    line(884, 400, 852, 400, 22, GREEN); line(852, 400, 852, 356, 22, GREEN)
    line(914, 430, 944, 430, 22, GREEN); line(944, 430, 944, 386, 22, GREEN)
    for x, y in [(892, 360), (906, 410), (894, 450), (852, 380), (944, 410)]:
        ellipse(x, y, 4, 4, C("#3f6634"))
    # wooden floor with planks
    rect(0, 616, W, H - 616, WOOD)
    for i, y in enumerate(range(648, H, 52)):
        rect(0, y, W, 5, WOOD_D)
        for x in range((i * 173) % 340, W, 340):
            rect(x, y - 47, 5, 47, WOOD_D)
    rect(0, 616, W, 8, WOOD_L)


def rug():
    ellipse(512, 838, 500, 168, RUG_D)               # drop edge
    ellipse(512, 826, 500, 168, RUG)
    ring(512, 826, 462, 148, 10, RUG_C)
    ring(512, 826, 408, 124, 7, RUG_D)
    # diamond pattern across the rug
    for cx in range(150, 920, 128):
        for cy, s in [(760, 26), (826, 32), (892, 26)]:
            t = 1 - ((cx - 512) / 430) ** 2 - ((cy - 826) / 140) ** 2
            if t > 0.05:
                poly([(cx, cy - s * 0.55), (cx + s, cy),
                      (cx, cy + s * 0.55), (cx - s, cy)], RUG_C)
    # fringe at the front edge
    for x in range(70, 960, 26):
        t = 1 - ((x - 512) / 500) ** 2
        if t > 0:
            y = 826 + 168 * math.sqrt(t)
            line(x, y - 4, x - 4, y + 22, 6, RUG_C)


def shadow(cx, cy, rx, ry):
    ellipse(cx, cy, rx, ry, C("#8a3524"))
    ellipse(cx, cy, rx * 0.8, ry * 0.8, C("#7e2f20"))


def cowboy_hat(cx, cy, s, tilt=0):
    """Hat centred at (cx,cy), scale s (~1 = vacuum size)."""
    def rot(x, y):
        a = math.radians(tilt)
        return (cx + x * math.cos(a) - y * math.sin(a),
                cy + x * math.sin(a) + y * math.cos(a))
    brim = [rot(150 * s * math.cos(math.radians(a)),
                40 * s * math.sin(math.radians(a))) for a in range(0, 360, 6)]
    poly(brim, HAT)
    brim2 = [rot(150 * s * math.cos(math.radians(a)),
                 40 * s * math.sin(math.radians(a)) - 7 * s)
             for a in range(180, 361, 6)]
    poly(brim2 + [rot(150 * s, 0), rot(-150 * s, 0)], HAT_D)
    crown = [rot(-78 * s, -6 * s), rot(-66 * s, -92 * s), rot(-30 * s, -112 * s),
             rot(0, -96 * s), rot(30 * s, -112 * s), rot(66 * s, -92 * s),
             rot(78 * s, -6 * s)]
    poly(crown, HAT)
    band = [rot(-76 * s, -26 * s), rot(76 * s, -26 * s),
            rot(78 * s, -4 * s), rot(-78 * s, -4 * s)]
    poly(band, HAT_B)
    ellipse(*rot(0, -15 * s), 13 * s, 10 * s, GOLD)  # sheriff-ish buckle


def vacuum():
    cx, cy = 292, 668
    shadow(cx + 14, cy + 118, 228, 46)
    # dust puffs kicked up behind (left), already revving
    for x, y, r in [(70, 726, 30), (98, 762, 38), (60, 792, 26), (128, 802, 30)]:
        ellipse(x, y, r, r * 0.66, C("#d9bd8a"))
        ellipse(x - r * 0.3, y - r * 0.25, r * 0.5, r * 0.34, DUST)
    # body: squat round disc in perspective, flatter than it is wide
    ellipse(cx, cy + 74, 222, 84, C("#1f343b"))       # underside / bumper shadow
    ellipse(cx, cy + 44, 222, 88, VAC)                # main shell
    ellipse(cx, cy + 20, 210, 76, VAC_L)              # top deck
    ellipse(cx - 40, cy + 2, 122, 42, VAC_T)          # sheen
    ring(cx, cy + 44, 222, 88, 6, C("#16262c"))       # bumper seam
    ring(cx - 66, cy + 16, 104, 44, 6, VAC)           # dustbin lid outline
    ellipse(cx - 178, cy + 116, 28, 20, C("#16262c"))  # drive wheel, tucked under
    ellipse(cx - 178, cy + 116, 12, 9, VAC_T)
    # front bumper band facing the sock (right side)
    arc(cx, cy + 40, 208, 94, -38, 52, 26, C("#243f47"))
    for a in range(-30, 50, 16):                      # bumper sensor dots
        r = math.radians(a)
        ellipse(cx + 208 * math.cos(r), cy + 40 + 94 * math.sin(r), 7, 7, GOLD)
    # lidar turret with one glaring sensor eye
    ellipse(cx - 118, cy - 52, 52, 30, VAC)
    ellipse(cx - 118, cy - 66, 46, 24, VAC_L)
    ellipse(cx - 118, cy - 66, 20, 12, C("#16262c"))
    ellipse(cx - 110, cy - 68, 6, 5, RED)             # recording-light glare
    # face on the front deck: narrowed eyes locked on the sock
    for ex in (cx + 52, cx + 122):
        ellipse(ex, cy - 6, 27, 21, CREAM)
        ellipse(ex + 13, cy - 4, 11, 13, INK)         # pupils hard right
        ellipse(ex + 17, cy - 9, 4, 4, CREAM)
    line(cx + 22, cy - 38, cx + 80, cy - 22, 13, INK)   # angry brows
    line(cx + 152, cy - 38, cx + 96, cy - 22, 13, INK)
    arc(cx + 88, cy + 44, 34, 16, 200, 340, 9, INK)     # grim flat mouth
    # power button + dustbin seam details
    ellipse(cx - 30, cy - 44, 15, 9, GOLD)
    arc(cx - 60, cy + 2, 90, 40, 130, 250, 5, VAC)
    # cowboy hat, tilted low over the eyes
    cowboy_hat(cx - 6, cy - 78, 1.06, tilt=-7)
    # side brush at the front corner: bristles fanned like a gun hand,
    # hovering clear of the body so the "draw" reads at thumbnail size
    bx, by = cx + 196, cy + 108
    arc(bx + 8, by - 4, 82, 50, -64, 44, 7, DUST)       # spin whoosh
    arc(bx + 8, by - 4, 100, 62, -48, 28, 6, C("#d9bd8a"))
    for a in range(-78, 82, 16):
        r = math.radians(a)
        line(bx, by, bx + 62 * math.cos(r), by + 44 * math.sin(r), 10,
             C("#e08a1e"))
        ellipse(bx + 62 * math.cos(r), by + 44 * math.sin(r), 9, 9, GOLD)
    ellipse(bx, by, 30, 18, C("#16262c"))
    ellipse(bx, by, 13, 9, GOLD)
    # sweat bead of tension
    poly([(cx + 168, cy - 96), (cx + 182, cy - 64), (cx + 154, cy - 64)],
         C("#7fc4d8"))
    ellipse(cx + 168, cy - 62, 14, 12, C("#7fc4d8"))


def sock():
    # one lone sock standing upright, toe pointed at the vacuum (left)
    shadow(748, 842, 150, 34)
    # leg tapers to an ankle, heel bulges at the back (right), and the
    # foot runs long and low toward the vacuum with a rounded toe
    body = [(702, 392), (804, 392), (806, 540), (798, 652), (822, 716),
            (816, 778), (768, 812), (648, 816), (600, 800), (582, 762),
            (592, 724), (640, 702), (706, 690), (700, 540)]
    poly([(x + 10, y + 8) for x, y in body], SOCK_D)    # shade offset
    poly(body, SOCK)
    # lumpy stubborn bumps down the leg
    for x, y, r in [(702, 500, 18), (805, 545, 16), (704, 612, 15)]:
        ellipse(x, y, r, r * 1.25, SOCK)
    # heel patch, curved around the back of the ankle
    poly([(798, 652), (822, 716), (816, 778), (768, 812), (748, 760),
          (752, 690)], SOCK_D)
    arc(806, 724, 26, 58, -70, 80, 5, C("#c4b28e"))     # heel stitching
    # ankle stripes, classic athletic sock
    poly([(702, 656), (800, 656), (802, 676), (704, 676)], RED)
    poly([(704, 682), (802, 682), (806, 696), (706, 694)], GOLD)
    # fabric fold lines so the leg reads as cloth, not a ghost
    arc(728, 596, 20, 34, 100, 260, 5, SOCK_D)
    arc(782, 620, 16, 28, -80, 80, 5, SOCK_D)
    # toe cap: small, rounded, planted, tapping at the vacuum
    poly([(640, 816), (600, 800), (582, 762), (592, 724), (640, 702),
          (652, 700), (652, 814)], RED)
    ellipse(604, 762, 28, 44, RED)
    arc(628, 758, 34, 56, 110, 250, 5, CREAM)           # toe stitching
    poly([(652, 700), (684, 698), (684, 814), (652, 814)], GOLD)
    poly([(684, 698), (700, 696), (700, 814), (684, 814)], RED)
    arc(584, 716, 54, 42, 150, 255, 7, DUST)             # toe-tap motion
    arc(584, 716, 80, 62, 160, 245, 6, DUST)
    # cuff: solid red, one cream stripe, one gold stripe
    rect(696, 378, 114, 74, RED)
    rect(696, 408, 114, 15, CREAM)
    rect(696, 434, 114, 11, GOLD)
    for x in range(708, 804, 16):                       # ribbing, top band only
        rect(x, 378, 5, 28, C("#a82e2e"))
    ellipse(753, 378, 57, 15, C("#a82e2e"))             # cuff opening
    ellipse(753, 378, 42, 10, C("#7e2121"))
    # face: chin up, eyes narrowed at the vacuum (pupils hard left)
    for ex in (726, 782):
        ellipse(ex, 512, 24, 27, CREAM)
        ellipse(ex - 11, 514, 10, 14, INK)
        ellipse(ex - 15, 508, 4, 4, CREAM)
    line(700, 472, 748, 488, 12, INK)                   # defiant brows
    line(808, 472, 762, 488, 12, INK)
    arc(754, 566, 26, 13, 20, 160, 8, INK)              # smug little smirk
    ellipse(700, 552, 15, 10, C("#f0b8a0"))             # cheeks
    ellipse(808, 552, 15, 10, C("#f0b8a0"))
    # arms akimbo: folded fabric arms, fists on hips
    line(702, 596, 646, 648, 26, SOCK)
    line(646, 648, 700, 700, 26, SOCK)
    ellipse(646, 648, 17, 17, SOCK_D)
    line(810, 596, 866, 648, 26, SOCK)
    line(866, 648, 812, 700, 26, SOCK)
    ellipse(866, 648, 17, 17, SOCK_D)
    # tiny cowboy hat perched on the cuff, tilted in defiance
    cowboy_hat(742, 356, 0.52, tilt=9)
    # sweat bead, mirroring the vacuum
    poly([(648, 452), (662, 484), (634, 484)], C("#7fc4d8"))
    ellipse(648, 486, 14, 12, C("#7fc4d8"))


def middle():
    # dashed stare-down line running eye to eye, spark where gazes collide
    x1, y1, x2, y2 = 452, 644, 688, 528
    for i in range(6):
        t = 0.06 + i * 0.155
        line(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
             x1 + (x2 - x1) * (t + 0.08), y1 + (y2 - y1) * (t + 0.08), 8, INK)
    sx, sy = 570, 586
    ellipse(sx, sy, 10, 10, RED)                        # spark at centre
    for a in range(0, 360, 45):
        r = math.radians(a)
        line(sx + 16 * math.cos(r), sy + 16 * math.sin(r),
             sx + 36 * math.cos(r), sy + 36 * math.sin(r), 7, GOLD)
    # tumbleweed rolling through the foreground of the duel ground
    tx, ty = 512, 902
    shadow(tx, ty + 36, 62, 13)
    import random
    rng = random.Random(7)
    for _ in range(52):
        a = rng.uniform(0, 2 * math.pi)
        r1, r2 = rng.uniform(6, 24), rng.uniform(28, 46)
        line(tx + r1 * math.cos(a), ty + r1 * math.sin(a) * 0.82,
             tx + r2 * math.cos(a + 0.5), ty + r2 * math.sin(a + 0.5) * 0.82,
             4, C("#8a683c"))
    ring(tx, ty, 45, 37, 4, C("#75552e"))
    for i in range(4):                                  # its dust trail
        ellipse(tx - 62 - i * 30, ty + 30 - i * 4, 12 - i * 2, 7 - i, DUST)
    # scattered crumbs / dust motes in the noon light
    for x, y, r in [(512, 470, 6), (452, 520, 5), (574, 512, 5),
                    (512, 700, 7), (440, 860, 8), (600, 880, 7)]:
        ellipse(x, y, r, r, DUST)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, px):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    rug()
    middle()
    vacuum()
    sock()
    px = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        n = write_png(path, px)
    except OSError:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")
        n = write_png(path, px)
    print(f"wrote {path} {W}x{H} {n} bytes")


if __name__ == "__main__":
    main()
