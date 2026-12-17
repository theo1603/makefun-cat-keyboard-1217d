#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame comedy drawn with Pillow only: a cat sprawled across an
oversized keyboard, caught mid-typing, staring at the viewer with
wide innocent eyes while one paw stays planted on the keys and the
monitor behind glows with the gibberish it just typed.

Deterministic: no network, no randomness, no clock. Writes
/output/entry.png (1024x1024).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

SS = 2            # supersampling factor for smooth edges
W = H = 1024


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(seq):
    return [(s(x), s(y)) for x, y in seq]


# Palette
BG_TOP = (24, 34, 64)
BG_BOT = (13, 18, 38)
DESK = (122, 78, 52)
DESK_D = (94, 58, 38)
FRAME = (26, 30, 46)
SCREEN = (168, 240, 216)
SCREEN_D = (120, 214, 196)
INK = (28, 84, 84)
INK2 = (44, 128, 116)
RED = (232, 76, 76)
CAT = (245, 158, 66)
CAT_D = (214, 116, 40)
CAT_L = (255, 205, 140)
CREAM = (255, 240, 218)
PINK = (244, 130, 140)
KEY = (238, 240, 248)
KEY_D = (196, 202, 220)
KB = (52, 58, 84)
KB_D = (36, 40, 62)
OUT = (52, 32, 26)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def squiggle(d, x, y, length, amp, color, width, phase=0.0, waves=7):
    seq = []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        seq.append((x + length * t,
                    y + amp * math.sin(phase + t * waves * 2 * math.pi)))
    d.line(pts(seq), fill=color, width=int(s(width)), joint="curve")


def star(d, cx, cy, r, color):
    seq = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.38
        seq.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts(seq), fill=color)


def main():
    img = Image.new("RGB", (s(W), s(H)), BG_BOT)
    d = ImageDraw.Draw(img, "RGBA")

    # Background gradient
    for y in range(H):
        d.line([(0, s(y)), (s(W), s(y))], fill=lerp(BG_TOP, BG_BOT, y / H))

    # Monitor glow halo
    glow = Image.new("RGBA", (s(W), s(H)), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(40, -80, 984, 560), fill=(110, 230, 200, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(s(60)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- Monitor -------------------------------------------------
    d.rounded_rectangle(box(96, 52, 928, 486), radius=s(28), fill=FRAME)
    d.rounded_rectangle(box(122, 78, 902, 438), radius=s(16), fill=SCREEN)
    # screen sheen
    d.polygon(pts([(122, 438), (420, 78), (610, 78), (310, 438)]),
              fill=(255, 255, 255, 46))
    # window dots (no text anywhere)
    for i, c in enumerate([(240, 100, 100), (250, 200, 90), (110, 210, 140)]):
        cx = 158 + i * 38
        d.ellipse(box(cx - 11, 96, cx + 11, 118), fill=c)
    d.line(pts([(140, 132), (884, 132)]), fill=SCREEN_D, width=int(s(4)))

    # Gibberish: chaotic abstract stroke clusters the cat "typed"
    # (deterministic pseudo-variation from a fixed seed table)
    seed = [7, 3, 11, 5, 13, 2, 17, 4, 19, 6, 23, 8, 29, 9, 31, 12]
    si = 0
    for row_i, y in enumerate((168, 208, 248, 288, 328, 368)):
        x = 158
        end = 158 + [560, 690, 470, 700, 590, 420][row_i]
        while x < end:
            v = seed[si % len(seed)]; si += 1
            kind = v % 4
            ln = 26 + (v * 7) % 58
            c = RED if v % 9 == 0 else (INK if v % 3 else INK2)
            if kind == 0:
                squiggle(d, x, y, ln, 4 + v % 7, c, 7, phase=v, waves=2 + v % 3)
            elif kind == 1:  # jittered dash cluster
                for k in range(3):
                    dy = ((v + k * 5) % 3 - 1) * 8
                    d.line(pts([(x + k * 24, y + dy),
                                (x + k * 24 + 16, y + dy)]),
                           fill=c, width=int(s(8)))
            elif kind == 2:  # slash cluster
                for k in range(3):
                    d.line(pts([(x + k * 18, y + 11), (x + k * 18 + 13, y - 11)]),
                           fill=c, width=int(s(7)))
                ln = 52
            else:  # dot row
                for k in range(4):
                    cx = x + k * 17
                    d.ellipse(box(cx - 5, y - 5, cx + 5, y + 5), fill=c)
                ln = 62
            x += ln + 16 + (v % 5) * 7
    # one frantic oversized line + red wavy underline, cursor after it
    squiggle(d, 560, 408, 196, 14, INK, 12, phase=0.9, waves=4)
    squiggle(d, 560, 428, 196, 5, RED, 5, phase=0.0, waves=8)
    d.rounded_rectangle(box(772, 390, 800, 426), radius=s(4), fill=INK)
    # monitor stand
    d.polygon(pts([(462, 486), (562, 486), (592, 548), (432, 548)]), fill=FRAME)
    d.rounded_rectangle(box(392, 540, 632, 566), radius=s(12), fill=FRAME)

    # ---- Desk ----------------------------------------------------
    d.rectangle(box(0, 596, W, H), fill=DESK)
    d.rectangle(box(0, 596, W, 618), fill=DESK_D)
    for yy in (700, 812, 924):
        d.line(pts([(0, yy), (W, yy + 10)]), fill=(DESK_D + (120,)),
               width=int(s(5)))

    # ---- Keyboard (oversized, slight perspective) ----------------
    kb = [(70, 668), (954, 668), (1006, 1004), (18, 1004)]
    d.polygon(pts([(x, y + 22) for x, y in kb]), fill=KB_D)
    d.polygon(pts(kb), fill=KB)
    # key grid
    key_colors = [KEY, KEY, KEY, (255, 214, 150), KEY, (178, 226, 255)]
    for row in range(4):
        t0 = row / 4
        y_top = 692 + row * 76
        kh = 58
        inset = 96 - row * 10
        cols = 11
        kw = (W - 2 * inset) / cols
        for col in range(cols):
            x = inset + col * kw
            c = key_colors[(row * 3 + col * 7) % len(key_colors)]
            d.rounded_rectangle(box(x + 5, y_top, x + kw - 5, y_top + kh),
                                radius=s(10), fill=c)
            d.rounded_rectangle(box(x + 5, y_top + kh - 12, x + kw - 5,
                                    y_top + kh), radius=s(6), fill=KEY_D)
    # spacebar row hinted under the cat
    d.rounded_rectangle(box(300, 986, 724, 1018), radius=s(12), fill=KEY)

    # ---- Cat body sprawled across the keyboard -------------------
    # tail curling up on the right, tip flicking
    tail = [(800, 760), (892, 720), (930, 612), (916, 500), (862, 440)]
    d.line(pts(tail), fill=CAT, width=int(s(64)), joint="curve")
    d.line(pts(tail), fill=CAT, width=int(s(64)), joint="curve")
    for (tx, ty) in [(918, 560), (896, 486)]:
        d.line(pts([(tx - 30, ty + 14), (tx + 26, ty - 18)]), fill=CAT_D,
               width=int(s(16)))
    d.ellipse(box(828, 404, 898, 474), fill=CAT)
    d.line(pts([(838, 452), (888, 424)]), fill=CAT_D, width=int(s(15)))

    # soft shadow where the loaf squashes the keyboard
    sh = Image.new("RGBA", (s(W), s(H)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(box(280, 760, 920, 940), fill=(10, 10, 24, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(s(26)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # body loaf
    d.ellipse(box(300, 560, 880, 880), fill=CAT)
    # back stripes
    for i, x in enumerate((560, 640, 720)):
        d.arc(box(x - 46, 566 + i * 8, x + 46, 700), start=200, end=340,
              fill=CAT_D, width=int(s(17)))
    # hind paw dangling off the right of the keyboard
    d.ellipse(box(762, 796, 878, 886), fill=CAT)
    for dx in (-18, 0, 18):
        d.line(pts([(852, 841 + dx), (874, 841 + dx)]), fill=CAT_D,
               width=int(s(6)))

    # ---- Head: huge, front-left, staring at viewer ---------------
    hx, hy, hr = 372, 520, 196
    # ears (left upright, right flopped in guilt)
    d.polygon(pts([(hx - 168, hy - 96), (hx - 196, hy - 268),
                   (hx - 52, hy - 172)]), fill=CAT)
    d.polygon(pts([(hx - 152, hy - 122), (hx - 172, hy - 226),
                   (hx - 82, hy - 158)]), fill=PINK)
    d.polygon(pts([(hx + 66, hy - 176), (hx + 226, hy - 196),
                   (hx + 168, hy - 70)]), fill=CAT)
    d.polygon(pts([(hx + 96, hy - 160), (hx + 196, hy - 176),
                   (hx + 156, hy - 96)]), fill=PINK)
    # head
    d.ellipse(box(hx - hr, hy - hr * 0.88, hx + hr, hy + hr * 0.88), fill=CAT)
    # muzzle / chin cream
    d.ellipse(box(hx - 118, hy + 44, hx + 118, hy + 176), fill=CREAM)
    # forehead stripes
    for dx in (-62, 0, 62):
        d.line(pts([(hx + dx, hy - 158), (hx + dx * 0.8, hy - 104)]),
               fill=CAT_D, width=int(s(16)))
    # cheek stripes
    for sgn in (-1, 1):
        for i in range(2):
            yy = hy + 6 + i * 40
            d.line(pts([(hx + sgn * 188, yy), (hx + sgn * 138, yy + 12)]),
                   fill=CAT_D, width=int(s(13)))

    # Wide innocent eyes locked on the viewer
    for sgn in (-1, 1):
        ex = hx + sgn * 82
        ey = hy - 28
        d.ellipse(box(ex - 56, ey - 64, ex + 56, ey + 64), fill=(255, 255, 255))
        d.ellipse(box(ex - 40, ey - 50, ex + 40, ey + 50), fill=(70, 160, 90))
        d.ellipse(box(ex - 17, ey - 34, ex + 17, ey + 34), fill=(24, 24, 30))
        d.ellipse(box(ex - 30, ey - 44, ex - 2, ey - 16), fill=(255, 255, 255))
        d.ellipse(box(ex + 8, ey + 14, ex + 26, ey + 32), fill=(255, 255, 255))
        # raised guilty eyebrows
        d.arc(box(ex - 58, ey - 108, ex + 58, ey - 44), start=200, end=340,
              fill=OUT, width=int(s(11)))
    # nose + tiny flat "wasn't me" mouth
    d.polygon(pts([(hx - 26, hy + 62), (hx + 26, hy + 62), (hx, hy + 92)]),
              fill=PINK)
    d.line(pts([(hx, hy + 92), (hx, hy + 108)]), fill=OUT, width=int(s(7)))
    squiggle(d, hx - 44, hy + 122, 88, 6, OUT, 8, phase=0.4, waves=2)
    # whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-14, 12, 38)):
            d.line(pts([(hx + sgn * 96, hy + 74 + dy * 0.4),
                        (hx + sgn * 252, hy + 52 + dy)]),
                   fill=(255, 255, 255, 220), width=int(s(6)))
    # blush
    for sgn in (-1, 1):
        d.ellipse(box(hx + sgn * 150 - 34, hy + 66, hx + sgn * 150 + 34,
                      hy + 104), fill=(244, 130, 140, 110))
    # sweat drop of denial
    d.polygon(pts([(hx + 196, hy - 150), (hx + 224, hy - 92),
                   (hx + 168, hy - 92)]), fill=(140, 210, 255))
    d.ellipse(box(hx + 166, hy - 108, hx + 226, hy - 58), fill=(140, 210, 255))
    d.ellipse(box(hx + 182, hy - 98, hx + 200, hy - 76), fill=(255, 255, 255))

    # ---- Raised paw: palm-out "wasn't me" denial gesture --------
    d.line(pts([(612, 726), (700, 596)]), fill=CAT, width=int(s(84)))
    for (tx, ty) in [(672, 500), (720, 482), (768, 500)]:
        d.ellipse(box(tx - 30, ty - 30, tx + 30, ty + 30), fill=CAT)
    d.ellipse(box(642, 482, 798, 636), fill=CAT)
    for (tx, ty) in [(672, 504), (720, 488), (768, 504)]:
        d.ellipse(box(tx - 17, ty - 15, tx + 17, ty + 15), fill=PINK)
    d.ellipse(box(686, 536, 754, 602), fill=PINK)
    # denial wave arcs beside the raised paw
    for (x0, y0, x1, y1) in [(600, 470, 628, 498), (584, 540, 620, 540),
]:
        d.line(pts([(x0, y0), (x1, y1)]), fill=(255, 214, 90),
               width=int(s(10)))

    # ---- Front paw planted on the keys (foreground, huge) --------
    # tapered leg from body down to paw
    d.polygon(pts([(468, 712), (566, 724), (548, 886), (452, 878)]), fill=CAT)
    d.line(pts([(492, 760), (478, 856)]), fill=CAT_D, width=int(s(13)))
    # pressed keys sunk and glowing around the paw
    for (kx, ky) in [(368, 900), (584, 900), (368, 962), (584, 962)]:
        d.rounded_rectangle(box(kx, ky, kx + 88, ky + 46), radius=s(10),
                            fill=(255, 190, 120))
    # paw seen from above, squashing the keys: toe bumps at front edge
    d.ellipse(box(404, 830, 604, 1002), fill=CAT)
    for (tx, ty) in [(448, 966), (504, 982), (560, 966)]:
        d.ellipse(box(tx - 34, ty - 30, tx + 34, ty + 30), fill=CAT)
    d.arc(box(424, 846, 584, 972), start=200, end=340, fill=CAT_D,
          width=int(s(13)))
    d.line(pts([(462, 862), (458, 898)]), fill=CAT_D, width=int(s(12)))
    d.line(pts([(546, 862), (550, 898)]), fill=CAT_D, width=int(s(12)))
    for dx in (-56, 0, 56):
        d.line(pts([(504 + dx, 936), (504 + dx, 982)]), fill=CAT_D,
               width=int(s(8)))
    # little claws gripping the key edges
    for (tx, ty) in [(448, 992), (504, 1006), (560, 992)]:
        d.polygon(pts([(tx - 9, ty - 12), (tx + 9, ty - 12), (tx, ty + 10)]),
                  fill=CREAM)
    # impact arcs around the planted paw
    for (x0, y0, x1, y1) in [(356, 852, 388, 884), (620, 852, 652, 884),
                             (340, 916, 376, 916), (632, 916, 668, 916)]:
        d.line(pts([(x0, y0), (x1, y1)]), fill=(255, 214, 90),
               width=int(s(10)))

    # Keys popping off from the impact
    flying = [(330, 812, -24), (656, 792, 18), (706, 892, 34), (282, 924, -38)]
    for kx, ky, ang in flying:
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)

        def rot(dx, dy, kx=kx, ky=ky, ca=ca, sa=sa):
            return (kx + dx * ca - dy * sa, ky + dx * sa + dy * ca)

        side = [rot(dx, dy + 14) for dx, dy in
                [(-38, -26), (38, -26), (38, 26), (-38, 26)]]
        d.polygon(pts(side), fill=KEY_D)
        top = [rot(dx, dy) for dx, dy in
               [(-38, -26), (38, -26), (38, 26), (-38, 26)]]
        d.polygon(pts(top), fill=KEY)
        face = [rot(dx * 0.68, dy * 0.62) for dx, dy in
                [(-38, -26), (38, -26), (38, 26), (-38, 26)]]
        d.polygon(pts(face), fill=(255, 255, 255))
        d.line(pts([rot(-14, 4), rot(-4, -6), rot(6, 4), rot(15, -5)]),
               fill=INK2, width=int(s(6)), joint="curve")
    for (sx, sy, r) in [(356, 740, 24), (676, 720, 28), (748, 830, 20),
                        (250, 852, 18)]:
        star(d, sx, sy, r, (255, 214, 90))

    # ---- Tipped coffee cup, right --------------------------------
    d.ellipse(box(852, 916, 1004, 974), fill=(90, 52, 30, 210))  # spill
    d.polygon(pts([(884, 838), (964, 862), (946, 934), (868, 910)]),
              fill=(240, 244, 250))
    d.polygon(pts([(884, 838), (964, 862), (957, 890), (878, 866)]),
              fill=(232, 76, 76))
    d.arc(box(928, 848, 1000, 922), start=300, end=130, fill=(240, 244, 250),
          width=int(s(14)))
    d.ellipse(box(856, 896, 906, 930), fill=(90, 52, 30))

    # ---- Mouse dangling by its cord, left -------------------------
    cord = [(196, 678), (152, 714), (124, 762), (114, 818), (98, 878)]
    d.line(pts(cord), fill=(30, 30, 40), width=int(s(7)), joint="curve")
    d.ellipse(box(52, 872, 142, 984), fill=(70, 78, 104))
    d.line(pts([(97, 878), (97, 930)]), fill=(40, 44, 62), width=int(s(6)))
    d.rounded_rectangle(box(88, 894, 106, 926), radius=s(8), fill=RED)

    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
