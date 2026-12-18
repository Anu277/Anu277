"""Generate an original 8-bit sunset banner GIF for the GitHub profile README."""
import math
import sys

from PIL import Image

W, H, SCALE, N = 320, 80, 4, 64
OUT = sys.argv[1]

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    ">": ["10000", "11000", "11100", "11110", "11100", "11000", "10000"],
    " ": ["00000"] * 7,
}

C = {
    "sky": ["#140b2e", "#1f1240", "#2e1650", "#45195c", "#651f62", "#8e2a63", "#b93d5c", "#df5a4e", "#f2843f"],
    "star": "#fff6d5", "star_dim": "#8c7fb8",
    "sun_hi": "#ffe066", "sun_lo": "#ff8c42",
    "far": "#4b2163", "near": "#2a1340",
    "ground": "#1c0e2b", "ground_hi": "#3a1d4f", "ground_edge": "#ff9e4a",
    "text": "#ffffff", "shadow": "#2a0f3a", "sub": "#ffd166", "start": "#7ee8fa",
    "bot": "#9fb4ff", "bot_dark": "#4c5bd4", "eye": "#7ee8fa", "led": "#ff4f6d",
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def put(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = rgb(color)


def text(px, s, cx, y, color, scale=1, shadow=None):
    width = len(s) * 6 * scale - scale
    x0 = cx - width // 2
    for i, ch in enumerate(s):
        for gy, row in enumerate(FONT[ch]):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            x = x0 + i * 6 * scale + gx * scale + dx
                            yy = y + gy * scale + dy
                            if shadow:
                                put(px, x + scale, yy + scale, shadow)
                            put(px, x, yy, color)


def tri(t):
    t = t % 1.0
    return 1 - abs(2 * t - 1)


def far_h(x):  # period 32
    return 10 + 8 * tri(x / 32) + 2 * tri(x / 16 + 0.25)


def near_h(x):  # period 64
    return 6 + 2 * math.sin(2 * math.pi * x / 64) + 1.5 * math.sin(2 * math.pi * x / 32 + 1)


STARS = [((i * 73 + 11) % W, (i * 37 + 5) % 22, i % 4) for i in range(46)]

BOT = [
    "....L....",
    "....D....",
    ".BBBBBBB.",
    ".BDDDDDB.",
    ".BDEDEDB.",
    ".BDDDDDB.",
    ".BBBBBBB.",
    "..DBBBD..",
    "BBBBBBBBB",
    "B.BBBBB.B",
    "..BBBBB..",
]
LEGS = [["..B...B..", "..B...B.."], [".B.....B.", "B.......B"]]
BOT_COL = {"B": C["bot"], "D": C["bot_dark"], "E": C["eye"], "L": C["led"]}

GROUND_Y = 66
frames = []
for f in range(N):
    img = Image.new("RGB", (W, H))
    px = img.load()

    band = GROUND_Y / len(C["sky"])
    for y in range(GROUND_Y):
        b = min(int(y / band), len(C["sky"]) - 1)
        nxt = min(b + 1, len(C["sky"]) - 1)
        frac = y / band - b
        for x in range(W):
            use_next = frac > 0.75 and (x + y) % 2 == 0  # checkerboard dither between bands
            put(px, x, y, C["sky"][nxt if use_next else b])

    for sx, sy, ph in STARS:
        lit = ((f // 4) + ph) % 4
        if lit == 0:
            continue
        put(px, sx, sy, C["star"] if lit == 2 else C["star_dim"])
        if lit == 2 and ph == 1:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(px, sx + dx, sy + dy, C["star_dim"])

    sun_cx, sun_cy, r = 262, 42, 17
    for y in range(sun_cy - r, sun_cy + r + 1):
        rel = (y - (sun_cy - r)) / (2 * r)
        if rel > 0.45 and (y - sun_cy) % 4 == 0:  # retro sun stripes
            continue
        for x in range(sun_cx - r, sun_cx + r + 1):
            if (x - sun_cx) ** 2 + (y - sun_cy) ** 2 <= r * r:
                put(px, x, y, C["sun_hi"] if rel < 0.5 else C["sun_lo"])

    far_off = f * 0.5
    near_off = f
    for x in range(W):
        top = int(GROUND_Y - far_h(x + far_off))
        for y in range(top, GROUND_Y):
            put(px, x, y, C["far"])
        top = int(GROUND_Y - near_h(x + near_off))
        for y in range(top, GROUND_Y):
            put(px, x, y, C["near"])

    g_off = f * 2
    for y in range(GROUND_Y, H):
        for x in range(W):
            gx = x + g_off
            if y == GROUND_Y:
                col = C["ground_edge"] if (gx // 2) % 2 == 0 else C["sun_lo"]
            else:
                row = (y - GROUND_Y - 1) // 4
                brick = ((gx + (row % 2) * 8) % 16 == 0) or (y - GROUND_Y - 1) % 4 == 3
                col = C["ground_hi"] if brick else C["ground"]
            put(px, x, y, col)

    bx, by = 36, GROUND_Y - 26
    bob = 1 if (f // 4) % 2 else 0
    for yy, row in enumerate(BOT):
        for xx, ch in enumerate(row):
            if ch == "L" and (f // 8) % 2:
                ch = "D"
            if ch in BOT_COL:
                for d in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    put(px, bx + 2 * xx + d[0], by + 2 * yy - 2 * bob + d[1], BOT_COL[ch])
    for yy, row in enumerate(LEGS[(f // 4) % 2]):
        for xx, ch in enumerate(row):
            if ch == "B":
                for d in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    put(px, bx + 2 * xx + d[0], by + 2 * (len(BOT) + yy) - 2 * bob + d[1], C["bot_dark"])

    text(px, "ANURAG BHEEMANI", W // 2, 9, C["text"], scale=2, shadow=C["shadow"])
    text(px, "AI ENGINEER", W // 2, 30, C["sub"], shadow=C["shadow"])
    if (f // 8) % 2 == 0:
        text(px, "> PRESS START", W // 2, 44, C["start"], shadow=C["shadow"])

    frames.append(img.resize((W * SCALE, H * SCALE), Image.NEAREST))

palette_colors = []
for v in C.values():
    for h in (v if isinstance(v, list) else [v]):
        if rgb(h) not in palette_colors:
            palette_colors.append(rgb(h))
pal_img = Image.new("P", (1, 1))
flat = [c for col in palette_colors for c in col]
pal_img.putpalette(flat + [0] * (768 - len(flat)))
pframes = [fr.quantize(palette=pal_img, dither=Image.Dither.NONE) for fr in frames]
pframes[0].save(OUT, save_all=True, append_images=pframes[1:], duration=90, loop=0, optimize=False, disposal=1)
print(OUT)
