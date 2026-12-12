#!/usr/bin/env python3
"""The Fridge at 3 A.M. — the cake is being interrogated.

One frame, one joke: a cake with a huge slice missing sweats under the
fridge bulb while a milk-carton detective and a pickle cop close in,
and the frosting-covered fork tiptoes away behind it.

Drawn entirely with PIL primitives at 2x and downscaled to 1024x1024.
Writes /output/entry.png (falls back to ./entry.png if /output is absent).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024
INK = (24, 28, 52)         # outline colour everywhere


def X(v):
    return v * S


def box(x0, y0, x1, y1):
    return [X(x0), X(y0), X(x1), X(y1)]


def pts(seq):
    return [(X(x), X(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (10, 16, 38))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # ---- primitives (all coords in 1024-space) ----
    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=7):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=X(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=7):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, width=7):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=X(rad),
                                 fill=fill, outline=outline,
                                 width=X(width) if outline else 1)

    def poly(self, seq, fill, outline=INK, width=7):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=X(width), joint="curve")

    def line(self, seq, fill=INK, width=9):
        self.d.line(pts(seq), fill=fill, width=X(width), joint="curve")
        for x, y in (seq[0], seq[-1]):
            self.circle(x, y, width / 2, fill, outline=None)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, width=8):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=X(width))

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=INK, width=7):
        self.d.pieslice(box(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=X(width) if outline else 1)

    def text(self, x, y, s, size, fill, anchor="mm"):
        for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
            if os.path.exists(path):
                font = ImageFont.truetype(path, X(size))
                break
        else:
            font = ImageFont.load_default()
        self.d.text((X(x), X(y)), s, font=font, fill=fill, anchor=anchor,
                    stroke_width=X(3), stroke_fill=INK)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def fridge(c):
    """Dark kitchen, open fridge interior, shelves, bulb, clock at 3:00."""
    # vertical gradient backdrop (dark kitchen)
    for y in range(H):
        t = y / H
        c.d.line([(0, X(y)), (X(W), X(y))],
                 fill=lerp((7, 11, 30), (20, 28, 62), t))
    # fridge body / door frame
    c.rrect(38, 26, 986, 998, 42, (196, 216, 232))
    c.rrect(66, 54, 958, 970, 30, (38, 62, 102))
    # interior back wall, lighter toward the bulb
    for y in range(54, 970):
        t = (y - 54) / 916
        col = lerp((74, 116, 160), (30, 50, 92), t)
        c.d.line([(X(66), X(y)), (X(958), X(y))], fill=col)
    c.rrect(66, 54, 958, 970, 30, (0, 0, 0, 0), width=8)
    # cold mist pooling at the bottom
    mist = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    for cx, cy, r in [(220, 930, 190), (520, 955, 230), (820, 930, 190),
                      (380, 905, 150), (680, 905, 150)]:
        md.ellipse(box(cx - r, cy - r // 3, cx + r, cy + r // 3),
                   fill=(190, 225, 255, 42))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), mist)
                .convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # back shelf with watching jars (silhouettes + eyes only)
    c.rrect(92, 322, 932, 344, 10, (150, 190, 220))
    for jx, jw, jh, col in [(128, 84, 150, (52, 84, 120)),
                            (238, 66, 112, (62, 96, 128)),
                            (716, 70, 122, (58, 90, 124)),
                            (816, 92, 160, (50, 80, 118))]:
        c.rrect(jx, 344 - jh, jx + jw, 344, 16, col)
        c.rrect(jx + 8, 344 - jh - 18, jx + jw - 8, 344 - jh + 6, 8,
                (40, 66, 98))
        ey = 344 - jh + 52
        for ex in (jx + jw * 0.36, jx + jw * 0.64):
            c.circle(ex, ey, 9, (235, 245, 255), outline=None)
            c.circle(ex, ey + 3, 4.5, INK, outline=None)
    # egg carton audience, back centre
    c.rrect(408, 282, 616, 344, 14, (96, 118, 148))
    for i in range(4):
        ex = 448 + i * 44
        c.ellipse(ex - 19, 232, ex + 19, 300, (240, 234, 218))
        c.circle(ex - 7, 264, 4, INK, outline=None)
        c.circle(ex + 7, 264, 4, INK, outline=None)
        c.circle(ex, 278, 5, (120, 70, 60), outline=None)   # little gasp
    # main shelf the interrogation happens on
    c.rrect(80, 800, 944, 830, 12, (168, 204, 232))
    c.rrect(80, 830, 944, 846, 8, (110, 150, 192), outline=None)
    # lower shelf hint with crisper drawer
    c.rrect(120, 884, 904, 946, 16, (52, 82, 122))
    c.rrect(430, 900, 594, 920, 10, (140, 180, 214))
    # wall clock: exactly 3:00
    c.circle(862, 148, 62, (245, 248, 252))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.line([(862 + 46 * math.sin(a), 148 - 46 * math.cos(a)),
                (862 + 54 * math.sin(a), 148 - 54 * math.cos(a))],
               width=5)
    c.line([(862, 148), (862, 108)], width=9)          # minute hand up
    c.line([(862, 148), (898, 148)], width=11)         # hour hand on 3
    c.circle(862, 148, 8, (220, 60, 70), outline=None)
    # fridge bulb, top centre-left
    c.rrect(452, 54, 572, 86, 12, (120, 150, 184))
    c.circle(512, 112, 34, (255, 240, 170))


def spotlight(c):
    """Harsh interrogation cone from the bulb onto the cake."""
    cone = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon(pts([(478, 118), (546, 118), (780, 812), (244, 812)]),
               fill=(255, 238, 165, 96))
    cd.ellipse(box(512 - 120, 112 - 120, 512 + 120, 112 + 120),
               fill=(255, 242, 180, 90))
    cone = cone.filter(ImageFilter.GaussianBlur(X(18)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), cone)
                .convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.circle(512, 112, 34, (255, 244, 185))            # bulb back on top
    c.circle(500, 100, 11, (255, 255, 240), outline=None)


def shadow(c, cx, cy, rx, ry=22):
    c.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, (16, 28, 56, 120),
              outline=None)


def eyes(c, x1, x2, y, r, look_dx=0, look_dy=0, lid=0.0):
    for ex in (x1, x2):
        c.ellipse(ex - r, y - r * 1.25, ex + r, y + r * 1.25,
                   (255, 255, 255))
        c.circle(ex + look_dx, y + look_dy, r * 0.48, INK, outline=None)
        c.circle(ex + look_dx + r * 0.16, y + look_dy - r * 0.18,
                 r * 0.15, (255, 255, 255), outline=None)
        if lid:  # heavy eyelid line = stern / unimpressed
            c.line([(ex - r, y - r * lid), (ex + r, y - r * (lid + 0.25))],
                   width=8)


def cake(c):
    """The suspect: big layer cake, one slice gone, frosting on its face."""
    shadow(c, 512, 806, 235)
    # plate
    c.ellipse(292, 748, 732, 822, (228, 238, 248))
    c.ellipse(330, 758, 694, 812, (196, 216, 236), outline=None)
    # body: three sponge layers with jam lines
    body = [(348, 500), (676, 500), (676, 762), (348, 762)]
    c.poly(body, (250, 196, 150))
    for ly, col in [(560, (244, 170, 128)), (640, (250, 196, 150)),
                    (716, (244, 170, 128))]:
        c.d.rectangle(box(348, ly, 676, ly + 44), fill=col)
    for ly in (604, 684):
        c.d.rectangle(box(348, ly, 676, ly + 14), fill=(214, 72, 96))
    c.poly(body, (0, 0, 0, 0), width=8)
    # the missing slice: a wedge GONE from the front-right — dark void
    # where cake used to be, thin crumb walls along the two cut faces
    wedge = [(512, 512), (676, 560), (676, 762), (560, 762)]
    c.poly(wedge, (26, 40, 74))
    c.poly([(512, 512), (560, 762), (596, 762), (548, 526)],
           (250, 220, 180))                       # left cut face (crumb)
    c.poly([(512, 512), (676, 560), (676, 596), (540, 540)],
           (244, 206, 164))                       # top cut face (crumb)
    c.poly(wedge, (0, 0, 0, 0), width=8)
    # top icing with drips
    c.ellipse(336, 448, 688, 548, (255, 244, 250))
    for dx, dl in [(372, 46), (430, 66), (492, 40), (548, 58), (612, 38)]:
        c.rrect(dx, 492, dx + 34, 492 + dl, 16, (255, 244, 250),
                outline=None)
        c.arc(dx, 492 + dl - 30, dx + 34, 492 + dl + 4, 0, 180, width=6)
    c.arc(336, 448, 688, 548, 180, 360, width=8)
    # sprinkles
    for sx, sy, col, ang in [(420, 482, (230, 70, 90), 30),
                             (486, 468, (70, 160, 230), -20),
                             (556, 484, (90, 200, 120), 45),
                             (452, 508, (250, 180, 60), 10),
                             (600, 500, (170, 110, 230), -35)]:
        a = math.radians(ang)
        c.line([(sx - 11 * math.cos(a), sy - 11 * math.sin(a)),
                (sx + 11 * math.cos(a), sy + 11 * math.sin(a))],
               fill=col, width=8)
    # icing is gone over the missing slice too — notch it out along
    # the icing ellipse's own curve so it reads as a cut sector
    c.poly([(514, 496), (566, 464), (626, 464), (672, 482), (692, 506),
            (678, 564), (512, 514)], (26, 40, 74))
    c.poly([(514, 496), (548, 502), (540, 528), (512, 514)],
           (250, 220, 180))
    # cherry, knocked sideways
    c.line([(452, 452), (478, 408)], fill=(90, 60, 40), width=7)
    c.circle(448, 462, 30, (216, 40, 66))
    c.circle(436, 450, 9, (255, 170, 185), outline=None)
    # guilty face, eyes sliding toward the escaping fork (right)
    eyes(c, 424, 496, 622, 27, look_dx=13, look_dy=4)
    c.line([(390, 578), (450, 592)], width=10)    # worried brows
    c.line([(530, 592), (470, 578)], width=10)
    # wobbly mouth with a frosting smear across it
    wob = [(422 + i * 9, 692 + (7 if i % 2 else -7)) for i in range(9)]
    c.line(wob, width=8)
    c.ellipse(474, 672, 542, 706, (255, 214, 232), outline=None)
    c.ellipse(502, 690, 554, 716, (255, 214, 232), outline=None)
    c.circle(388, 668, 17, (250, 150, 160, 160), outline=None)  # blush
    # sweat drops flying
    for sx, sy, r in [(330, 540, 15), (306, 600, 12), (640, 420, 13),
                      (352, 470, 11)]:
        c.poly([(sx, sy - r * 1.7), (sx - r, sy + r * 0.6),
                (sx + r, sy + r * 0.6)], (140, 210, 250), width=5)
        c.circle(sx, sy + r * 0.35, r * 0.82, (140, 210, 250), width=5)
    # shrugging arms
    c.line([(352, 660), (292, 612), (262, 634)], width=15)
    c.line([(262, 634), (240, 606)], width=11)
    c.line([(262, 634), (236, 640)], width=11)
    # crumbs scattered toward the fork
    for cx, cy, r in [(700, 786, 11), (742, 796, 8), (660, 798, 7),
                      (780, 784, 6), (612, 790, 8)]:
        c.circle(cx, cy, r, (240, 196, 140), width=4)


def milk_detective(c):
    """Milk carton in a fedora, magnifying glass on the evidence."""
    shadow(c, 208, 806, 108)
    # carton body with folded top
    c.poly([(128, 470), (288, 470), (288, 800), (128, 800)],
           (248, 250, 252))
    c.poly([(128, 470), (168, 392), (248, 392), (288, 470)],
           (220, 234, 246))
    c.poly([(168, 392), (208, 352), (248, 392)], (248, 250, 252))
    c.d.rectangle(box(128, 640, 288, 800), fill=(64, 132, 216))
    c.poly([(128, 470), (288, 470), (288, 800), (128, 800)],
           (0, 0, 0, 0), width=8)
    c.circle(208, 716, 34, (255, 255, 255), outline=None)   # label badge
    c.poly([(208, 692), (196, 716), (220, 716)], (64, 132, 216),
           outline=None)
    c.ellipse(192, 710, 224, 740, (64, 132, 216), outline=None)
    # fedora
    c.ellipse(104, 372, 312, 420, (122, 84, 56))
    c.rrect(146, 300, 270, 392, 26, (146, 104, 68))
    c.d.rectangle(box(146, 356, 270, 384), fill=(70, 46, 32))
    c.rrect(146, 300, 270, 392, 26, (0, 0, 0, 0), width=7)
    # stern face, staring at the cake
    eyes(c, 176, 240, 536, 22, look_dx=10, lid=0.55)
    c.line([(148, 496), (198, 512)], width=10)
    c.line([(268, 496), (218, 512)], width=10)
    c.line([(182, 606), (234, 600)], width=9)               # flat mouth
    # arm holding the magnifying glass over a crumb on the plate's edge
    c.line([(286, 656), (330, 706)], width=16)
    c.line([(330, 706), (356, 732)], fill=(122, 84, 56), width=14)
    c.circle(392, 718, 44, (190, 230, 255, 110), width=11)
    c.arc(366, 686, 412, 732, 200, 290, fill=(255, 255, 255), width=8)
    c.circle(392, 724, 13, (240, 196, 140), width=5)   # the damning crumb
    # other arm akimbo
    c.line([(130, 640), (84, 700), (128, 738)], width=16)
    # exclamation of discovery
    c.text(322, 262, "!", 92, (255, 214, 64))


def pickle_cop(c):
    """Pickle in a police cap, arms crossed, unimpressed."""
    shadow(c, 812, 806, 96)
    # body: tall bumpy pickle
    c.rrect(742, 452, 882, 800, 68, (86, 168, 84))
    for bx, by in [(776, 520), (848, 560), (780, 640), (852, 700),
                   (812, 760), (770, 730)]:
        c.circle(bx, by, 10, (64, 140, 66), outline=None)
    c.rrect(742, 452, 882, 800, 68, (0, 0, 0, 0), width=8)
    # police cap, sitting ON the pickle
    c.pieslice(730, 392, 894, 516, 180, 360, (36, 58, 120))
    c.ellipse(722, 468, 902, 508, (28, 44, 96))
    c.circle(812, 438, 17, (255, 206, 64))
    c.text(812, 440, "*", 34, (255, 240, 190))
    # unimpressed face
    eyes(c, 780, 844, 548, 20, look_dx=-9, lid=0.7)
    c.line([(748, 510), (800, 522)], width=10)
    c.line([(876, 510), (824, 522)], width=10)
    c.arc(786, 586, 838, 626, 200, 340, width=9)            # frown
    # crossed arms
    c.line([(748, 656), (862, 716)], width=20)
    c.line([(876, 656), (762, 716)], width=20)
    c.circle(862, 716, 15, (86, 168, 84))
    c.circle(762, 716, 15, (86, 168, 84))
    # badge + belt
    c.circle(812, 764, 16, (255, 206, 64))
    c.d.rectangle(box(748, 782, 876, 800), fill=(36, 44, 72))


def fork_escape(c):
    """The real culprit: frosting on its tines, tiptoeing off right."""
    # handle leaning away, one foot raised mid-tiptoe
    c.line([(716, 648), (690, 788)], fill=(196, 208, 222), width=17)
    c.line([(690, 788), (662, 802)], fill=(196, 208, 222), width=13)
    c.line([(700, 744), (736, 770), (760, 758)],
           fill=(196, 208, 222), width=13)
    # fork head with four tines, tall enough to clear the cake's icing
    c.rrect(686, 540, 748, 660, 18, (214, 226, 238))
    for i in range(4):
        tx = 692 + i * 15
        c.rrect(tx, 452, tx + 10, 560, 4, (214, 226, 238), width=4)
    # frosting blobbed all over the tines
    c.ellipse(680, 444, 756, 502, (255, 214, 232), outline=None)
    c.ellipse(706, 492, 742, 532, (255, 214, 232), outline=None)
    c.circle(690, 500, 14, (255, 214, 232), outline=None)
    c.circle(718, 470, 9, (216, 40, 66), outline=None)   # cherry juice
    # guilty eyes glancing back at the cake
    eyes(c, 704, 732, 596, 12, look_dx=-6)
    c.arc(706, 618, 732, 638, 20, 160, width=6)


def vignette(c):
    v = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(v)
    vd.ellipse(box(-260, -200, W + 260, H + 260), fill=(0, 0, 0, 0),
               outline=(4, 8, 24, 190), width=X(300))
    v = v.filter(ImageFilter.GaussianBlur(X(90)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), v)
                .convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def main():
    c = Canvas()
    fridge(c)
    fork_escape(c)          # behind the cake's right edge, partly hidden
    cake(c)
    milk_detective(c)
    pickle_cop(c)
    spotlight(c)            # light wash over everyone, bulb redrawn on top
    vignette(c)
    out = c.img.resize((W, H), Image.LANCZOS)
    dest = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    if dest.startswith("/output"):
        os.makedirs("/output", exist_ok=True)
    out.save(dest, optimize=True)
    print(f"wrote {dest}: {out.size[0]}x{out.size[1]}, "
          f"{os.path.getsize(dest)} bytes")


if __name__ == "__main__":
    main()
