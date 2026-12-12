"""The Fridge at 3 A.M.: one PNG drawn with the standard library only.

Scene: the leftovers hold a meeting around a pickle-jar table, the milk
stands guard with a celery spear, and the cake pretends its missing slice
never happened. A tiny 5x7 bitmap font carries the few words.
"""

import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

FONT = {
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E], "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "D": [0x7F, 0x41, 0x41, 0x22, 0x1C], "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
    "G": [0x3E, 0x41, 0x49, 0x49, 0x7A], "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
    "I": [0x00, 0x41, 0x7F, 0x41, 0x00], "L": [0x7F, 0x01, 0x01, 0x01, 0x01],
    "M": [0x7F, 0x20, 0x10, 0x20, 0x7F], "N": [0x7F, 0x10, 0x08, 0x04, 0x7F],
    "O": [0x3E, 0x41, 0x41, 0x41, 0x3E], "P": [0x7F, 0x48, 0x48, 0x48, 0x30],
    "R": [0x7F, 0x48, 0x4C, 0x4A, 0x39], "S": [0x26, 0x49, 0x49, 0x49, 0x32],
    "T": [0x40, 0x40, 0x7F, 0x40, 0x40], "U": [0x7E, 0x01, 0x01, 0x01, 0x7E],
    "V": [0x7C, 0x02, 0x01, 0x02, 0x7C], "W": [0x7E, 0x01, 0x0E, 0x01, 0x7E],
    "Y": [0x70, 0x08, 0x07, 0x08, 0x70], "Z": [0x61, 0x51, 0x49, 0x45, 0x43], "3": [0x22, 0x49, 0x49, 0x49, 0x36],
    ".": [0x00, 0x00, 0x01, 0x01, 0x00], "!": [0x00, 0x00, 0x5F, 0x00, 0x00],
    "?": [0x20, 0x40, 0x4D, 0x48, 0x30], " ": [0, 0, 0, 0, 0],
}


ROWS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    " ": ["....."] * 7,
}


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, rgb)


def line(x0, y0, x1, y1, rgb, thick=5):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        ellipse(x, y, thick // 2, thick // 2, rgb)


def text(x, y, s, rgb, scale=4):
    for ch in s.upper():
        glyph = ROWS.get(ch, ROWS[" "])
        for row, line_ in enumerate(glyph):
            for col, mark in enumerate(line_):
                if mark == "#":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, rgb)
        x += 6 * scale


def eyes(cx, cy, gap=26, r=9, look=4):
    for dx in (-gap, gap):
        ellipse(cx + dx, cy, r + 5, r + 7, (255, 255, 255))
        ellipse(cx + dx + look, cy + 2, r - 3, r - 2, (25, 25, 35))


def bubble(x, y, w, words, scale=4):
    rect(x, y, x + w, y + 88, (255, 252, 240))
    rect(x, y, x + w, y + 4, (40, 40, 55))
    rect(x, y + 84, x + w, y + 88, (40, 40, 55))
    rect(x, y, x + 4, y + 88, (40, 40, 55))
    rect(x + w - 4, y, x + w, y + 88, (40, 40, 55))
    line(x + 40, y + 88, x + 20, y + 118, (255, 252, 240), 10)
    text(x + 16, y + 10, words, (35, 35, 50), scale)


def draw():
    # Night kitchen around the open fridge.
    rect(0, 0, W, H, (16, 20, 42))
    for sx, sy in [(60, 70), (940, 90), (120, 900), (900, 930), (500, 40)]:
        ellipse(sx, sy, 4, 4, (210, 220, 255))
    # Fridge shell and glowing interior.
    rect(112, 48, 912, 976, (196, 208, 220))
    rect(140, 76, 884, 948, (238, 246, 250))
    rect(140, 76, 884, 150, (255, 240, 190))          # lamp glow band
    ellipse(820, 108, 40, 18, (255, 214, 90))          # fridge lamp
    text(452, 88, "3 A.M.", (70, 60, 30), 5)
    for shelf_y in (392, 648, 900):                    # glass shelves
        rect(150, shelf_y, 874, shelf_y + 14, (170, 205, 220))
        rect(150, shelf_y, 874, shelf_y + 4, (230, 248, 255))

    # --- Top shelf: the cake pretending nothing happened.
    ellipse(300, 356, 150, 34, (210, 220, 230))        # plate
    rect(180, 268, 420, 356, (250, 226, 238))          # cake body
    rect(180, 268, 420, 300, (244, 150, 190))          # frosting
    rect(180, 316, 420, 330, (244, 180, 205))          # filling stripe
    for cx in (215, 275, 335, 390):                    # cherries
        ellipse(cx, 262, 15, 15, (205, 30, 60))
    # The missing slice: a wedge cut out of the right side.
    for i in range(90):
        rect(420 - i, 268 + i // 2, 424, 356 - i // 3, (238, 246, 250))
    eyes(268, 322, gap=30, look=-6)                    # looking away
    line(238, 352, 300, 352, (120, 60, 90), 6)         # flat innocent mouth
    bubble(470, 168, 330, "I WAS ALWAYS", 4)
    text(486, 210, "THIS SHAPE.", (35, 35, 50), 4)
    # Jam jar witness, saying nothing.
    rect(700, 252, 800, 392, (180, 40, 70))
    rect(692, 228, 808, 254, (120, 30, 50))
    ellipse(750, 322, 34, 44, (235, 120, 140))
    eyes(750, 318, gap=20, r=7, look=6)

    # --- Middle shelf: leftovers' meeting around a pickle-jar table.
    rect(412, 512, 612, 648, (120, 160, 90))           # pickle jar table
    rect(404, 488, 620, 514, (90, 120, 70))            # jar lid / tabletop
    for px_ in (450, 510, 570):                        # pickles inside
        ellipse(px_, 580, 20, 52, (95, 140, 70))
    rect(452, 440, 572, 490, (255, 252, 240))          # tiny agenda card
    text(468, 446, "AGENDA:", (35, 35, 50), 3)
    text(468, 468, "HUMAN", (35, 35, 50), 3)
    # Pizza slice chairing the meeting.
    for i in range(150):
        rect(196 + i // 3, 470 + i, 330 - i // 3, 474 + i, (245, 190, 90))
    rect(196, 452, 330, 478, (205, 140, 70))           # crust
    for cx, cy in [(245, 510), (285, 555), (258, 600)]:
        ellipse(cx, cy, 17, 17, (190, 60, 50))         # pepperoni
    eyes(263, 528, gap=24, r=8)
    line(240, 560, 288, 560, (120, 70, 30), 6)
    line(330, 540, 420, 500, (245, 190, 90), 14)       # pointing arm
    # Noodle bowl taking minutes.
    ellipse(760, 612, 108, 40, (90, 130, 200))
    rect(652, 560, 868, 614, (110, 155, 220))
    ellipse(760, 560, 108, 30, (250, 225, 150))        # noodles
    for nx in (700, 745, 790, 825):
        ellipse(nx, 552, 22, 12, (240, 205, 110))
    eyes(760, 592, gap=28, r=8, look=-5)
    line(868, 580, 930, 500, (160, 110, 60), 8)         # chopstick pen
    bubble(150, 408, 300, "HE OPENS US", 4)
    text(166, 450, "AT 3 A.M.!", (35, 35, 50), 4)

    # --- Bottom shelf: milk on guard duty, eggs asleep.
    rect(212, 700, 332, 900, (250, 250, 252))          # milk carton
    for i in range(60):                                # carton roof
        rect(212 + i, 700 - i, 332 - i, 704 - i, (90, 150, 220))
    rect(212, 790, 332, 850, (90, 150, 220))           # label band
    text(220, 806, "MILK", (255, 255, 255), 5)
    eyes(272, 742, gap=26, r=8, look=7)                # scanning
    line(246, 772, 300, 772, (60, 60, 80), 6)
    line(352, 640, 352, 900, (110, 180, 90), 16)       # celery spear
    ellipse(352, 622, 26, 34, (140, 205, 110))
    line(332, 820, 352, 780, (240, 240, 245), 14)      # guard arm
    bubble(400, 700, 310, "NO ONE", 4)
    text(416, 742, "SNACKS TONIGHT", (35, 35, 50), 3)
    # Egg carton with sleepy eggs.
    rect(560, 828, 860, 900, (196, 170, 140))
    for ex in (615, 695, 775):
        ellipse(ex, 812, 42, 52, (252, 246, 235))
        line(ex - 22, 812, ex - 6, 812, (90, 80, 70), 5)   # closed eyes
        line(ex + 6, 812, ex + 22, 812, (90, 80, 70), 5)
        ellipse(ex, 836, 8, 6, (230, 170, 120))
    text(770, 716, "Z Z Z", (120, 140, 190), 5)
    # A brave carrot hiding behind the eggs.
    for i in range(110):
        rect(872 - i // 4, 790 + i, 896 - i // 4, 794 + i, (240, 130, 50))
    ellipse(884, 772, 30, 22, (90, 170, 90))
    eyes(884, 826, gap=12, r=6, look=-5)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"))
    print(f"entry.png: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
