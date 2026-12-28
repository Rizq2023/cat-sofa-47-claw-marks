#!/usr/bin/env python3
"""47 Claw Marks, Zero Confessions.

One picture, drawn entirely by this program with the Python standard
library only: an orange cat sits formally beside the sofa it swears it
never touched, while a trail of foam paw prints, a trailing thread and
a cat-shaped dent in the cushion tell the other story.
"""
import math
import os
import random
import struct
import zlib

W, H = 1600, 1200
rng = random.Random(47047)
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            if alpha >= 1.0:
                px[i], px[i + 1], px[i + 2] = color
            else:
                px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
                px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
                px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color, alpha)


def line(x0, y0, x1, y1, color, width=3, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color, alpha)


def curve(points, color, width=3, alpha=1.0):
    # Catmull-Rom through the control points.
    pts = [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(25):
            t = s / 25
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
            ellipse(x, y, width / 2, width / 2, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color, alpha)


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


# ---------------------------------------------------------------- room
WALL = (238, 222, 196)
WALL_D = (222, 203, 172)
rect(0, 0, W, 800, WALL)
for x in range(0, W, 64):                      # wallpaper stripes
    rect(x, 0, x + 30, 800, WALL_D, 0.35)
rect(0, 760, W, 800, shade(WALL_D, 0.88))      # skirting shadow line
rect(0, 790, W, 806, (250, 244, 230))          # skirting board
for y in range(806, H, 56):                    # floor planks
    tone = 0.92 + 0.10 * ((y // 56) % 3) / 2
    rect(0, y, W, y + 56, shade((176, 128, 84), tone))
    rect(0, y, W, y + 3, (128, 88, 54))
    for _ in range(46):                        # wood grain
        gx, gy = rng.randrange(W), y + rng.randrange(6, 52)
        line(gx, gy, gx + rng.randrange(30, 130), gy + rng.randrange(-2, 3),
             shade((176, 128, 84), tone * 0.82), 2, 0.5)
# rug with a woven border pattern
rrect(120, 900, 1500, 1170, 60, (146, 62, 58))
rrect(160, 930, 1460, 1145, 45, (168, 80, 66))
rrect(230, 975, 1390, 1110, 35, (196, 128, 92))
for x in range(190, 1440, 52):
    poly([(x, 952), (x + 18, 970), (x, 988), (x - 18, 970)], (238, 214, 170), 0.8)
    poly([(x, 1100), (x + 18, 1118), (x, 1136), (x - 18, 1118)], (238, 214, 170), 0.8)
for _ in range(2600):                          # rug pile speckle
    blend(rng.randrange(140, 1480), rng.randrange(915, 1160),
          shade((168, 80, 66), rng.uniform(0.8, 1.2)))

# tilted picture frame: the household's other suspect, a fish
poly([(1180, 90), (1470, 130), (1440, 360), (1150, 320)], (104, 72, 44))
poly([(1200, 115), (1448, 150), (1422, 338), (1174, 303)], (196, 220, 226))
ellipse(1310, 228, 86, 40, (240, 150, 70))
poly([(1388, 228), (1440, 192), (1440, 264)], (240, 150, 70))
ellipse(1262, 216, 9, 9, (40, 40, 48))
for bx, by in ((1216, 168), (1244, 140), (1406, 300)):
    ellipse(bx, by, 13, 13, (255, 255, 255), 0.55)
line(1180, 90, 1310, 40, (90, 90, 90), 3)      # hanging wire, one side slack
line(1470, 130, 1310, 40, (90, 90, 90), 3, 0.45)

# wall clock, stopped at the moment of the crime
ellipse(180, 210, 92, 92, (250, 248, 240))
ellipse(180, 210, 92, 92, (90, 70, 52), 0.0)
for a in range(12):
    t = a * math.pi / 6
    line(180 + 72 * math.sin(t), 210 - 72 * math.cos(t),
         180 + 84 * math.sin(t), 210 - 84 * math.cos(t), (70, 60, 52), 5)
line(180, 210, 180 + 44, 210 - 30, (50, 44, 40), 8)
line(180, 210, 180 - 12, 210 - 66, (50, 44, 40), 6)
ellipse(180, 210, 9, 9, (180, 60, 52))

# ---------------------------------------------------------------- sofa
SOFA = (38, 110, 104)
SOFA_L = (56, 138, 128)
SOFA_D = (26, 82, 78)
FOAM = (246, 238, 214)
ellipse(560, 1010, 520, 46, (0, 0, 0), 0.18)   # ground shadow
rrect(110, 330, 1010, 720, 70, SOFA_D)         # back frame
rrect(140, 350, 540, 640, 55, SOFA)            # left back cushion
rrect(565, 350, 965, 640, 55, SOFA_L)          # right back cushion
rrect(140, 620, 540, 800, 45, SOFA_L)          # left seat
rrect(565, 620, 965, 800, 45, SOFA)            # right seat (the crime scene)
rrect(70, 500, 230, 860, 60, SOFA)             # left arm
rrect(890, 500, 1050, 860, 60, SOFA_D)         # right arm
rrect(110, 790, 1010, 880, 30, SOFA_D)         # base
for lx in (170, 940):                          # legs
    poly([(lx, 880), (lx + 34, 880), (lx + 26, 950), (lx + 6, 950)], (92, 62, 38))
for x0, y0, x1, y1 in ((140, 350, 540, 640), (565, 350, 965, 640),
                       (140, 620, 540, 800), (565, 620, 965, 800),
                       (70, 500, 230, 860), (890, 500, 1050, 860)):
    for _ in range(900):                       # woven fabric speckle
        blend(rng.randrange(x0, x1), rng.randrange(y0, y1),
              shade(SOFA, rng.uniform(0.75, 1.35)))
    for bx in range(x0 + 70, x1 - 40, 130):    # cushion buttons
        ellipse(bx, (y0 + y1) // 2, 8, 8, SOFA_D, 0.7)
# piping seams
for x0, y0, x1, y1 in ((140, 350, 540, 640), (565, 350, 965, 640),
                       (140, 620, 540, 800), (565, 620, 965, 800)):
    line(x0 + 18, y0 + 16, x1 - 18, y0 + 16, SOFA_L, 4, 0.8)
    line(x0 + 18, y1 - 16, x1 - 18, y1 - 16, SOFA_D, 4, 0.8)

# --- the evidence -------------------------------------------------------
# cat-shaped dent pressed into the right seat cushion
DENT = shade(SOFA, 0.62)
ellipse(745, 712, 150, 52, DENT, 0.85)         # body hollow
ellipse(618, 688, 52, 44, DENT, 0.85)          # head hollow
poly([(592, 660), (600, 618), (628, 650)], DENT, 0.85)   # ear hollows
poly([(632, 652), (652, 616), (660, 656)], DENT, 0.85)
curve([(880, 730), (950, 700), (962, 648)], DENT, 26, 0.8)  # tail groove
for _ in range(240):                           # orange fur inside the dent
    fx = rng.gauss(745, 110)
    fy = rng.gauss(705, 34)
    line(fx, fy, fx + rng.randrange(-14, 15), fy + rng.randrange(-4, 5),
         (232, 138, 52), 3, 0.85)

def slash(x, y, length, angle, width=13):
    """One claw rip: pale foam core, dark torn edges, stuffing puffs."""
    dx, dy = math.cos(angle) * length, math.sin(angle) * length
    line(x, y, x + dx, y + dy, shade(SOFA_D, 0.62), width + 5)
    line(x, y, x + dx, y + dy, FOAM, width)
    line(x, y, x + dx, y + dy, (255, 252, 240), max(2, width - 7))
    for s in range(1, 7):                      # frayed threads across the rip
        t = s / 7
        fx, fy = x + dx * t, y + dy * t
        spread = rng.randrange(8, 18)
        line(fx - spread, fy + rng.randrange(-4, 5),
             fx + spread, fy + rng.randrange(-4, 5), FOAM, 3, 0.85)
    ellipse(x + dx * 0.5, y + dy * 0.5, width * 0.9, width * 1.6, FOAM, 0.9)

# 47 claw marks in all: big rips on the right arm and seat, small scores
# fanning across both cushions.
marks = 0
for i in range(5):                             # the famous five, right arm
    slash(918 + i * 24, 540 + i * 6, 215, math.radians(96), 11)
    marks += 1
for i in range(4):                             # seat rips beside the dent
    slash(600 + i * 30, 648, 128, math.radians(88), 9)
    marks += 1
for i in range(4):                             # back cushion scores
    slash(700 + i * 26, 400, 150, math.radians(80), 10)
    marks += 1
while marks < 47:                              # the rest, everywhere
    x = rng.randrange(180, 1000)
    y = rng.randrange(380, 800)
    slash(x, y, rng.randrange(34, 90), math.radians(rng.randrange(55, 120)), 4)
    marks += 1
# stuffing escaping and settling
for _ in range(38):
    cx = rng.gauss(800, 210)
    cy = rng.gauss(720, 130)
    ellipse(cx, cy, rng.randrange(8, 26), rng.randrange(6, 16), FOAM, 0.92)
for _ in range(50):
    ellipse(rng.gauss(700, 330), rng.gauss(985, 55),
            rng.randrange(7, 22), rng.randrange(5, 12), FOAM, 0.9)
# orange fur over everything the cat "never" touched
for _ in range(340):
    fx, fy = rng.randrange(120, 1040), rng.randrange(360, 870)
    line(fx, fy, fx + rng.randrange(-16, 17), fy + rng.randrange(-5, 6),
         (232, 138, 52), 3, 0.8)

# the cat-shaped dent, redrawn over the foam so its silhouette reads:
# a darker hollow exactly the shape of the cat sitting beside it
ellipse(745, 712, 152, 54, shade(SOFA, 0.62), 0.8)
ellipse(618, 686, 54, 46, shade(SOFA, 0.62), 0.8)
poly([(592, 658), (600, 614), (630, 648)], shade(SOFA, 0.62), 0.8)
poly([(632, 650), (654, 612), (662, 654)], shade(SOFA, 0.62), 0.8)
curve([(880, 732), (952, 700), (964, 644)], shade(SOFA, 0.62), 24, 0.75)
curve([(600, 668), (700, 656), (830, 664), (892, 700)],
      shade(SOFA, 0.45), 6, 0.8)
for _ in range(90):
    fx = rng.gauss(745, 105)
    fy = rng.gauss(705, 30)
    line(fx, fy, fx + rng.randrange(-14, 15), fy + rng.randrange(-4, 5),
         (232, 138, 52), 3, 0.85)

# toppled cushion on the floor, clawed side up
poly([(250, 940), (560, 905), (620, 1010), (310, 1055)], SOFA_L)
poly([(250, 940), (560, 905), (575, 945), (268, 982)], SOFA)
for i in range(4):
    slash(330 + i * 52, 945 - i * 4, 74, math.radians(72), 11)
for _ in range(160):
    fx, fy = rng.randrange(270, 600), rng.randrange(915, 1040)
    line(fx, fy, fx + rng.randrange(-14, 15), fy + rng.randrange(-4, 5),
         (232, 138, 52), 3, 0.8)
# fallen mug and remote: collateral damage
ellipse(700, 1062, 40, 26, (206, 84, 70))
ellipse(700, 1062, 28, 17, (120, 74, 44))
curve([(738, 1048), (772, 1052), (770, 1080), (736, 1078)], (206, 84, 70), 9)
ellipse(640, 1096, 66, 13, (120, 74, 44), 0.55)   # spilt tea
rrect(820, 1030, 920, 1066, 12, (44, 46, 54))
for bx in range(838, 908, 18):
    ellipse(bx, 1048, 6, 6, (150, 156, 168))

# foam paw-print trail: from the sofa, across the rug, to the suspect
def paw(x, y, s, color, alpha=0.95):
    ellipse(x, y, 17 * s, 14 * s, color, alpha)
    for ox, oy in ((-19, -15), (-7, -21), (7, -21), (19, -15)):
        ellipse(x + ox * s, y + oy * s, 7 * s, 9 * s, color, alpha)

trail = [(905, 985), (985, 1035), (1055, 990), (1125, 1045),
         (1190, 1005), (1245, 1055)]
for i, (tx, ty) in enumerate(trail):
    paw(tx, ty, 1.5 - i * 0.08, FOAM, 0.95)

# ---------------------------------------------------------------- the cat
# Sitting formally on the rug beside the sofa, facing the judge.
CX = 1330
ellipse(CX, 1085, 215, 34, (0, 0, 0), 0.20)
ORANGE = (238, 146, 56)
ORANGE_D = (205, 108, 34)
CREAM = (255, 240, 218)
# tail curled neatly around the front paws, tip still dusty with foam
curve([(CX + 150, 1020), (CX + 225, 1075), (CX + 90, 1118),
       (CX - 90, 1118), (CX - 185, 1085)], ORANGE, 46)
curve([(CX + 150, 1020), (CX + 225, 1075), (CX + 90, 1118),
       (CX - 90, 1118), (CX - 185, 1085)], ORANGE_D, 46, 0.25)
for tx, ty in ((CX + 205, 1052), (CX + 150, 1096), (CX - 150, 1100)):
    line(tx - 14, ty - 16, tx + 12, ty + 18, ORANGE_D, 13, 0.85)
ellipse(CX - 188, 1082, 26, 20, FOAM, 0.9)     # foam on the tail tip
# haunches and upright body
ellipse(CX - 128, 990, 92, 105, ORANGE)
ellipse(CX + 128, 990, 92, 105, ORANGE)
poly([(CX - 138, 1060), (CX - 118, 800), (CX - 60, 720),
      (CX + 60, 720), (CX + 118, 800), (CX + 138, 1060)], ORANGE)
ellipse(CX, 900, 128, 185, ORANGE)
ellipse(CX, 925, 82, 140, CREAM)               # white chest bib
for i in range(5):                             # flank stripes
    line(CX - 128, 830 + i * 46, CX - 78, 846 + i * 46, ORANGE_D, 13, 0.8)
    line(CX + 128, 830 + i * 46, CX + 78, 846 + i * 46, ORANGE_D, 13, 0.8)
# front legs together, paws side by side like a defendant
for side in (-1, 1):
    rrect(CX + side * 58 - 30, 905, CX + side * 58 + 30, 1085, 28, ORANGE)
    ellipse(CX + side * 58, 1088, 44, 26, CREAM)
    for toe in (-18, 0, 18):
        line(CX + side * 58 + toe, 1072, CX + side * 58 + toe, 1096,
             shade(CREAM, 0.82), 4)
# foam still clinging to the right paw, thread running back to the sofa
for _ in range(16):
    ellipse(CX + 58 + rng.randrange(-36, 37), 1082 + rng.randrange(-16, 17),
            rng.randrange(6, 14), rng.randrange(5, 10), FOAM, 0.95)
curve([(CX + 40, 1075), (1150, 1010), (1040, 930), (985, 800), (962, 700)],
      SOFA_L, 5)
curve([(CX + 52, 1088), (1180, 1045), (1062, 962), (1005, 845)],
      shade(SOFA_L, 0.8), 4, 0.85)
# head: big, round, turned a few degrees toward the viewer
HY = 615
poly([(CX - 128, HY - 62), (CX - 148, HY - 196), (CX - 44, HY - 128)], ORANGE)
poly([(CX + 128, HY - 62), (CX + 148, HY - 196), (CX + 44, HY - 128)], ORANGE)
poly([(CX - 118, HY - 84), (CX - 130, HY - 168), (CX - 62, HY - 118)],
     (246, 178, 168))
poly([(CX + 118, HY - 84), (CX + 130, HY - 168), (CX + 62, HY - 118)],
     (246, 178, 168))
ellipse(CX, HY, 162, 142, ORANGE)
ellipse(CX - 96, HY + 62, 74, 58, ORANGE)      # cheeks
ellipse(CX + 96, HY + 62, 74, 58, ORANGE)
for i, ox in enumerate((-52, -18, 18, 52)):    # forehead tabby M
    line(CX + ox, HY - 132, CX + ox * 0.8, HY - 92, ORANGE_D, 11, 0.85)
for side in (-1, 1):                           # cheek stripes
    for i in range(3):
        line(CX + side * 150, HY + 6 + i * 30, CX + side * 104,
             HY + 18 + i * 30, ORANGE_D, 10, 0.75)
# the face of complete innocence: huge eyes, straight at the judge
for side in (-1, 1):
    ex = CX + side * 66
    ellipse(ex, HY - 18, 40, 46, (255, 255, 255))
    ellipse(ex, HY - 14, 31, 38, (86, 168, 92))
    ellipse(ex, HY - 12, 17, 27, (24, 26, 30))
    ellipse(ex - 11, HY - 34, 10, 13, (255, 255, 255))
    ellipse(ex + 13, HY + 8, 5, 7, (255, 255, 255), 0.9)
    curve([(ex - 42, HY - 58), (ex, HY - 72), (ex + 42, HY - 58)],
          ORANGE_D, 7, 0.8)                    # raised innocent brows
ellipse(CX, HY + 62, 62, 44, CREAM)            # muzzle
poly([(CX - 17, HY + 38), (CX + 17, HY + 38), (CX, HY + 58)], (232, 120, 128))
curve([(CX, HY + 58), (CX - 4, HY + 74), (CX - 26, HY + 80)], (150, 84, 70), 5)
curve([(CX, HY + 58), (CX + 4, HY + 74), (CX + 26, HY + 80)], (150, 84, 70), 5)
for side in (-1, 1):                           # whiskers, all present
    for i, dy in enumerate((-8, 8, 24)):
        curve([(CX + side * 52, HY + 52 + dy // 2),
               (CX + side * 150, HY + 40 + dy),
               (CX + side * 228, HY + 34 + dy * 2)], (255, 252, 246), 4, 0.9)
# a single tuft of sofa foam on the forehead, unnoticed
ellipse(CX + 34, HY - 118, 17, 12, FOAM, 0.95)
ellipse(CX + 52, HY - 108, 11, 9, FOAM, 0.9)
# fur texture, kept clear of the eyes and muzzle so the innocent
# face stays clean and readable at thumbnail size
for _ in range(900):
    a = rng.uniform(0, math.tau)
    r = math.sqrt(rng.random())
    fx = CX + math.cos(a) * r * 150
    fy = HY + math.sin(a) * r * 132
    if abs(fx - (CX - 66)) < 52 and abs(fy - (HY - 18)) < 58:
        continue
    if abs(fx - (CX + 66)) < 52 and abs(fy - (HY - 18)) < 58:
        continue
    if abs(fx - CX) < 74 and fy > HY + 24:
        continue
    line(fx, fy, fx + rng.randrange(-9, 10), fy + rng.randrange(4, 12),
         shade(ORANGE, rng.uniform(0.9, 1.08)), 3, 0.4)
for _ in range(700):
    fx = CX + rng.gauss(0, 105)
    fy = rng.uniform(760, 1060)
    if abs(fx - CX) < 70 and fy > 820:
        continue
    line(fx, fy, fx + rng.randrange(-8, 9), fy + rng.randrange(4, 12),
         shade(ORANGE, rng.uniform(0.9, 1.08)), 3, 0.38)
# redraw the clean face over any stray strokes
for side in (-1, 1):
    ex = CX + side * 66
    ellipse(ex, HY - 18, 40, 46, (255, 255, 255))
    ellipse(ex, HY - 14, 31, 38, (86, 168, 92))
    ellipse(ex, HY - 12, 17, 27, (24, 26, 30))
    ellipse(ex - 11, HY - 34, 10, 13, (255, 255, 255))
    ellipse(ex + 13, HY + 8, 5, 7, (255, 255, 255), 0.9)
ellipse(CX, HY + 62, 62, 44, CREAM)
poly([(CX - 17, HY + 38), (CX + 17, HY + 38), (CX, HY + 58)], (232, 120, 128))
curve([(CX, HY + 58), (CX - 4, HY + 74), (CX - 26, HY + 80)], (150, 84, 70), 5)
curve([(CX, HY + 58), (CX + 4, HY + 74), (CX + 26, HY + 80)], (150, 84, 70), 5)

# soft window light from the left, gentle vignette
for y in range(H):
    for x in range(0, W, 4):
        light = 1.06 - 0.16 * (x / W) - 0.10 * abs(y - 560) / H
        i = (y * W + x) * 3
        for c in range(3):
            for k in range(4):
                j = i + k * 3 + c
                if j < len(px):
                    px[j] = max(0, min(255, int(px[j] * light)))


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get(
        "ENTRY_OUT") or os.getcwd()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.getcwd()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print(f"wrote {path} ({size} bytes, {marks} claw marks, "
          f"zero confessions)")


if __name__ == "__main__":
    main()
