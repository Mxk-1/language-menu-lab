"""俄罗斯：圣瓦西里大教堂、克里姆林宫的钟楼、雪地上的三套马车。用法：Blender -b --factory-startup -P ru.py -- 输出目录 [采样数] [图层,图层]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

BRICK = mat("brick", (176, 66, 48), .85, .14, .7); BRICK2 = mat("brick2", (150, 50, 40), .88, .14, .7); LIME = mat("lime", (236, 230, 218), .8, .05, .5); GLOOM = mat("gloom", (52, 34, 34), .95)
SNOW = mat("snow", (226, 235, 246), .8, .03, .15); SNOW2 = mat("snow2", (204, 219, 236), .85, .05, .2); COPPER = mat("copper", (58, 126, 98), .6, .15, .6); COPPER2 = mat("copper2", (40, 98, 78), .6, .15, .6)
BLUE = mat("blue", (44, 98, 178), .4); PALE = mat("pale", (234, 238, 242), .45); GREEN = mat("green", (42, 134, 78), .42); YELLOW = mat("yellow", (238, 190, 60), .42); CRIM = mat("crimson", (190, 40, 44), .42); TEAL = mat("teal", (50, 150, 156), .42)
GILT = mat("gilt", (230, 168, 46), .28, .05, .6, .4); STAR = mat("star", (214, 26, 34), .3); FIR = mat("fir", (38, 86, 62), .85, .2, .6); FIR2 = mat("fir2", (52, 104, 74), .85, .2, .6); BIRCH = mat("birch", (226, 224, 216), .8, .1, 1)
BAY = mat("bay", (124, 66, 38), .55, .12, .4); GREY = mat("grey", (206, 206, 208), .6, .1, .4); COAL = mat("coal", (50, 42, 42), .5, .1, .4); FUR = mat("fur", (112, 78, 56), .95, .25, 2); COAT = mat("coat", (36, 62, 116), .8); FACE = mat("face", (232, 184, 156), .7); LACQ = mat("lacquer", (184, 28, 36), .3); CARROT = mat("carrot", (236, 122, 40), .7)
ONION = [(.7, 0), (.84, .1), (.97, .32), (1, .55), (.93, .85), (.74, 1.14), (.5, 1.4), (.29, 1.65), (.15, 1.9), (.06, 2.15), (.03, 2.3)]


def side(x, y, r, a): c, s = math.cos(a), math.sin(a); return lambda u, z, d=0: (x + c * (r + d) - s * u, y + s * (r + d) + c * u, z)


def cross(x, y, z, h):
    ball(x, y, z, h * .13, h * .13, h * .13, GILT); w = max(.14, h * .035); box(x - w, x + w, y - w, y + w, z, z + h, GILT, 0)
    for q, u in ((.58, .24), (.8, .12)): box(x - h * u, x + h * u, y - w, y + w, z + h * q, z + h * q + w * 2, GILT, 0)
    tube([(x - h * .14, y, z + h * .4), (x + h * .14, y, z + h * .3)], w, GILT)


def onion(x, y, z, r, mats, kind, n=16):
    """洋葱顶。kind：swirl 斜条，stripe 直条，check 菱格，zig 折线，plain 素面。"""
    prof = curve(ONION, 4, False); m = n * 4; bump = .05 if kind != "plain" else 0
    outline = [(a * (1 + bump * abs(math.sin(math.pi * k / 4))), b * (1 + bump * abs(math.sin(math.pi * k / 4)))) for k, (a, b) in enumerate(ngon(m))]
    pick = {"swirl": lambda i, j: i // 4 % len(mats), "stripe": lambda i, j: i // 4 % len(mats), "plain": lambda i, j: 0,
            "check": lambda i, j: ((i + j) // 4 + (i - j) // 4) % 2, "zig": lambda i, j: (j + abs(i % 8 - 4)) // 4 % len(mats)}[kind]
    loft(x, y, outline, [(z + b * r, a * r) for a, b in prof], mats, pick, {"swirl": 2 * math.pi / m * .62}.get(kind, 0), kind == "plain"); cross(x, y, z + 2.3 * r, r * .95)


def gables(x, y, r, z, n, w, h, back=BRICK, turned=0.0):
    """一圈半圆或尖的小山花。"""
    for k in range(n):
        at = side(x, y, r, turned + 2 * math.pi * k / n)
        for q, d, m in ((1, .1, LIME), (.72, .3, back), (.4, .42, LIME)): mesh("gable", [at(-w * q, z, d)] + [at(w * q * math.cos(math.pi * (1 - i / 12)), z + h * q * math.sin(math.pi * i / 12) ** .8, d) for i in range(13)] + [at(w * q, z, d)], [tuple(range(15))], m)


def drum(x, y, r, z0, z1, n=8, m=BRICK, wins=True):
    """八角的塔身：白色线脚、转角、细长窗。"""
    t = math.pi / n; o = ngon(n, t); loft(x, y, o, [(z0, r), (z1, r)], m); ap = r * math.cos(t); half = r * math.sin(t)
    for z in (z0, z1 - 1): loft(x, y, o, [(z, r + .5), (z + 1, r + .5)], LIME)
    for a, b in o: cyl(x + a * r, y + b * r, z0, z1, .42, LIME, 8)
    if wins:
        for k in range(n):
            at = side(x, y, ap, 2 * math.pi * k / n); c, d = z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .72
            for q, dd, mm in ((.42, .12, LIME), (.25, .24, GLOOM)): w = half * q; mesh("window", [at(-w, c, dd), at(w, c, dd)] + [at(w * math.cos(math.pi * i / 8), d + w * 1.2 * math.sin(math.pi * i / 8), dd) for i in range(9)], [tuple(range(11))], mm)


def basil():
    cx, cy = 194, 46; full = 2 * math.pi; ring = lambda a, b: oval(cx, cy, a, b)
    # 底层两圈回廊
    n = 32; st = full / n; loft(cx, cy, [(a, b * .86) for a, b in ngon(64)], [(0, 33.5), (13, 33.5)], GLOOM)
    arched(ring(37, 32), [(k * st, (k + 1) * st, 0, 10.6, st * .33, 5.4, 0, 3.2) for k in range(n)], 1.6, BRICK, BRICK2)
    for k in range(n): u = k * st; p = ring(37, 32)(u, 0, -.1); cyl(p[0], p[1], 0, 10, .5, LIME, 8)
    band(ring(37, 32), 0, full, 9.8, 11, .7, 2, LIME); band(ring(37, 32), 0, full, 0, 1, .7, 2, LIME); o = [(a, b * .865) for a, b in ngon(64)]
    loft(cx, cy, o, [(11, 38.4), (11.7, 38.4), (15.4, 30)], SNOW, smooth=False); arched(ring(29.5, 25.5), [(k * st, (k + 1) * st, 14, 20.6, st * .3, 17.4, 15.4, 1.8) for k in range(n)], 1.2, LIME, BRICK2)
    loft(cx, cy, o, [(12, 28.4), (20, 28.4)], GLOOM); band(ring(29.5, 25.5), 0, full, 20.2, 21.2, .6, 2, BRICK); loft(cx, cy, o, [(21.2, 30.6), (21.8, 30.6), (24.6, 22)], SNOW)
    turned = math.radians(-72); R = 21.5
    big = [(0, 6.7, [BLUE, PALE], "swirl"), (1, 6.4, [GREEN, YELLOW], "swirl"), (2, 6.4, [CRIM, PALE], "zig"), (3, 6.7, [CRIM, GREEN], "check")]
    for k, r, mats, kind in big:
        a = turned + k * math.pi / 2; x, y = cx + R * math.cos(a), cy + R * .82 * math.sin(a); top = 41 if k in (0, 3) else 43
        drum(x, y, r, 14, 31); gables(x, y, r * .96, 31, 8, r * .4, 3.2); loft(x, y, ngon(8, math.pi / 8), [(31, r * .92), (34, r * .74)], BRICK2); gables(x, y, r * .74, 33.6, 8, r * .3, 2.4, GREEN, math.pi / 8)
        drum(x, y, r * .7, 34, top); onion(x, y, top, r * 1.12, mats, kind)
    small = [(0, 4.5, [YELLOW, GREEN], "check"), (1, 4.4, [TEAL, PALE], "stripe"), (2, 4.4, [BLUE, YELLOW], "zig"), (3, 4.6, [GREEN, PALE, CRIM], "swirl")]
    for k, r, mats, kind in small:
        a = turned + math.pi / 4 + k * math.pi / 2; q = R * 1.12; x, y = cx + q * math.cos(a), cy + q * .84 * math.sin(a)
        drum(x, y, r, 12, 22.4); gables(x, y, r * .97, 22.4, 8, r * .42, 2.4); loft(x, y, ngon(8, math.pi / 8), [(22.4, r * .9), (24.6, r * .72)], SNOW); drum(x, y, r * .68, 24.4, 30); onion(x, y, 30, r * 1.12, mats, kind, 12)
    # 正中的帐篷顶
    drum(cx, cy, 11, 14, 44); gables(cx, cy, 10.4, 44, 8, 4, 4.2); drum(cx, cy, 8.6, 45, 55); gables(cx, cy, 8.2, 55, 8, 3.1, 3.4, GREEN, 0); o8 = ngon(8, math.pi / 8)
    loft(cx, cy, o8, [(55 + 27 * t, 8.4 * (1 - t) + 2.1 * t) for t in [k / 12 for k in range(13)]], [BRICK, LIME], lambda i, j: j % 4 == 3)
    for a, b in o8: tube([(cx + a * 8.5, cy + b * 8.5, 55), (cx + a * 2.2, cy + b * 2.2, 82)], .36, LIME)
    gables(cx, cy, 5.4, 62, 8, 1.3, 2.4, GREEN); drum(cx, cy, 2.5, 82, 86.6); onion(cx, cy, 86.6, 3.3, [GILT], "plain", 12)
    # 正面的门廊
    x, y = cx - 14, cy - 34; box(x - 4.6, x + 4.6, y - 3, y + 6, 0, 9, BRICK, .1); box(x - 5, x + 5, y - 3.4, y + 6, 8.4, 9.4, LIME, .1); at = side(x, y, 3.05, -math.pi / 2)
    for q, d, m in ((3, .1, LIME), (2.2, .2, GLOOM)): mesh("door", [at(-q, 0, d), at(q, 0, d)] + [at(q * math.cos(math.pi * i / 12), 4.4 + q * math.sin(math.pi * i / 12), d) for i in range(13)], [tuple(range(15))], m)
    loft(x, y + 1, ngon(4, math.pi / 4), [(9.4, 6.6), (17.5, .5)], [COPPER, COPPER2], lambda i, j: i % 2); cross(x, y + 1, 17.6, 3)


def kremlin():
    x, y = 144, 84; sq = ngon(4, math.pi / 4)
    # 城墙和燕尾垛
    box(x, 246, y + 2, y + 6, 0, 17, BRICK, 0); box(x, 246, y + 1.6, y + 2, 13.4, 14.2, LIME, 0); box(x, 246, y + 1.4, y + 6.4, 16.6, 17.4, SNOW, .2)
    for k in range(24): a = x + 9 + k * 4.2; mesh("merlon", [(a + u, b, 17 + z) for b in (y + 2, y + 3.4) for u, z in ((-1.3, 0), (1.3, 0), (1.5, 5.4), (0, 3.8), (-1.5, 5.4))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], BRICK2)
    def stage(h, z0, z1, m=BRICK):
        box(x - h, x + h, y - h, y + h, z0, z1, m, .1)
        for s in (-1, 1): box(x + s * h - .55, x + s * h + .55, y - h - .3, y - h + .6, z0, z1, LIME, .05)
        box(x - h - .7, x + h + .7, y - h - .7, y + h + .7, z1 - .9, z1 + .3, LIME, .1)
    def pinnacles(h, z, t):
        for a, b in ((-1, -1), (1, -1), (-1, 1), (0, 1), (1, 1)): loft(x + a * h, y + b * h, sq, [(z, .8), (z + t * .45, .7), (z + t, .05)], LIME)
    stage(8.4, 0, 30); at = side(x, y, 8.4, -math.pi / 2)
    for q, d, m in ((4, .15, LIME), (3, .3, GLOOM)): mesh("gate", [at(-q, 0, d), at(q, 0, d)] + [at(q * math.cos(math.pi * i / 12), 9 + q * math.sin(math.pi * i / 12), d) for i in range(13)], [tuple(range(15))], m)
    for u in (-4.4, 0, 4.4): box(x + u - 1.3, x + u + 1.3, y - 8.7, y - 8.4, 18, 26, LIME, .05); box(x + u - .7, x + u + .7, y - 8.9, y - 8.6, 19, 25, BRICK2, 0)
    pinnacles(8.2, 30, 5.4); stage(6.2, 30, 45)
    for q, d, m in ((4.5, .2, GILT), (4, .35, GLOOM)): mesh("clock", [(x + q * math.cos(k * math.pi / 20), y - 6.2 - d, 38 + q * math.sin(k * math.pi / 20)) for k in range(40)], [tuple(range(40))], m)
    for k in range(12): a = k * math.pi / 6; tube([(x + q * math.cos(a), y - 6.7, 38 + q * math.sin(a)) for q in (3, 3.6)], .17, GILT)
    tube([(x, y - 6.75, 38), (x - 1.5, y - 6.75, 39.6)], .22, GILT); tube([(x, y - 6.75, 38), (x + 1.9, y - 6.75, 40.4)], .16, GILT)
    pinnacles(6, 45, 4); stage(4.7, 45, 52.5)
    for u in (-2.2, 2.2): box(x + u - 1.2, x + u + 1.2, y - 5, y - 4.7, 46.6, 50.6, GLOOM, 0)
    o8 = ngon(8, math.pi / 8); loft(x, y, o8, [(52.5, 4.6), (57, 3.7), (57, 4.1), (57.8, 4.1), (57.8, 3.6), (72, .55)], [COPPER, COPPER2], lambda i, j: i % 2)
    for a, b in o8: tube([(x + a * 3.7, y + b * 3.7, 57.8), (x + a * .6, y + b * .6, 72)], .16, GILT)
    ball(x, y, 72.4, .7, .7, .7, GILT); pts = [(x + (2.9 if k % 2 == 0 else 1.15) * math.sin(k * math.pi / 5), (2.9 if k % 2 == 0 else 1.15) * math.cos(k * math.pi / 5) + 75.8) for k in range(10)]
    mesh("star", [(a, y, b) for a, b in pts] + [(x, y - .9, 75.8), (x, y + .9, 75.8)], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)], STAR)
    # 墙后的黄色宫殿
    box(206, 250, y + 30, y + 50, 0, 32, mat("palace", (238, 206, 134), .85, .05, .5), .1); box(205, 250, y + 29, y + 51, 31, 33, LIME, .1); mesh("roof", [(205, y + 29, 33), (250, y + 29, 33), (250, y + 40, 39), (207, y + 40, 39)], [(0, 1, 2, 3)], COPPER)
    for k in range(8): box(209 + k * 4, 211 + k * 4, y + 29.6, y + 30, 23, 29, LIME, 0); box(209.4 + k * 4, 210.6 + k * 4, y + 29.4, y + 29.7, 23.6, 28.4, GLOOM, 0)


def fir(x, y, z, h, w):
    """压着雪的云杉。"""
    cyl(x, y, z - 1, z + h * .2, w * .12, BARK, 8); n = 5
    for k in range(n):
        t = k / n; q = w * (1 - t) ** .85 * 1.05; a = z + h * (.1 + .78 * t); b = h * .34 * (1 - t * .35); m = 22; turned = random.uniform(0, 6)
        o = [(math.cos(turned + 2 * math.pi * i / m) * (1 if i % 2 else .78) * random.uniform(.9, 1.06), math.sin(turned + 2 * math.pi * i / m) * (1 if i % 2 else .78)) for i in range(m)]
        loft(x, y, o, [(a, q), (a + b * .25, q * .72), (a + b, q * .06)], [FIR, FIR2], lambda i, j: i % 2)
        loft(x, y, [(p * random.uniform(.82, 1.02), r * random.uniform(.82, 1.02)) for p, r in o], [(a + b * .17, q * .84), (a + b * .32, q * .68), (a + b * 1.02, q * .05)], SNOW)


def hills():
    far = hill([(150, 34, 54, 1.8), (222, 44, 60, 1.7), (108, 22, 38, 1.8)], 190, 60, 84, 262, mat("far", (178, 198, 220), .95, .06, .05), .3); near = hill([(132, 18, 40, 1.9), (196, 24, 60, 1.9), (240, 28, 36, 1.8)], 120, 44, 84, 262, SNOW, .3)
    for _ in range(95): x, y, z = far(random.uniform(108, 236), random.uniform(.55, 1)); fir(x, y, z, random.uniform(6, 9), random.uniform(1.8, 2.5))
    for _ in range(80): x, y, z = near(random.uniform(106, 236), random.uniform(.2, 1)); fir(x, y, z, random.uniform(9, 14), random.uniform(2.6, 3.6))
    N = 50; back = lambda x: 120 * min(1, max(0, (x - 98) / 22)); mesh("ground", [(96 + 162 * i / N, -5 + (back(96 + 162 * i / N) + 5) * t, .8) for t in (0, 1) for i in range(N + 1)], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], SNOW)


def front():
    N = 90; prof = lambda x: (1.7 + .5 * math.sin(x * .21) + .3 * math.sin(x * .53)) * min(1, max(0, (x - 98) / 24)) ** .7
    mesh("snow", [(98 + 144 * i / N, y, prof(98 + 144 * i / N) * k + dz) for y, k, dz in ((-6, 0, -.5), (-5.7, .55, 0), (-4.6, .92, 0), (-3, 1, 0), (8, 1, 0)) for i in range(N + 1)], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(4) for i in range(N)], SNOW, True)
    for x, y, h, w in ((133, 3, 19, 5), (152.5, 4, 22, 5.6), (229, 2, 25, 6), (161, 0, 13, 3.6), (113, 1, 10, 2.9), (220, -1, 14, 3.8)): fir(x, y, 1, h, w)
    for x, h, s in ((140.5, 21, -1), (143.5, 17, 1)):   # 白桦
        limb([(x, 2, 0, .5), (x + s * .4, 2, h * .5, .4), (x + s * 1.2, 2, h, .1)], BIRCH)
        for k in range(8): z = h * (.12 + k * .1); box(x - .5, x + random.uniform(-.1, .3), 1.4, 1.6, z, z + .3, GLOOM, 0)
        for k in range(9): z = h * (.42 + k * .06); d = 1 if k % 2 else -1; q = h * .2 * (1 - k * .06); limb([(x + s * .5, 2, z, .16), (x + s * .6 + d * q * .6, 1.6, z + q * .75, .1), (x + s * .7 + d * q, 1.4, z + q * .8, .04)], BARK)
    # 雪人
    x, y = 123, -2; ball(x, y, 3.8, 3, 2.9, 2.7, SNOW, 28, 18); ball(x, y, 7.9, 2.15, 2.1, 2, SNOW, 28, 18); ball(x, y, 11, 1.55, 1.5, 1.5, SNOW, 28, 18); limb([(x + .2, y - 1.4, 11, .3), (x + 1, y - 3, 10.8, .04)], CARROT)
    for a, z in ((-.5, 11.5), (.6, 11.5), (0, 8.6), (.05, 7.4)): ball(x + a, y - (1.38 if z > 10 else 2.05), z, .2, .2, .22, COAL, 8, 6)
    tube([(x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), 9.6) for a in [k * math.pi / 12 for k in range(25)]], .42, CRIM); limb([(x + .9, y - 1.6, 9.5, .4), (x + 1.3, y - 2.3, 7.2, .42)], CRIM); loft(x, y, ngon(20), [(12.1, 1.5), (13, 1.45), (14, .9), (14.3, .1)], CRIM); cyl(x, y, 11.9, 12.6, 1.6, PALE, 20); ball(x, y, 14.6, .55, .55, .55, PALE)
    for s in (-1, 1): limb([(x + s * 1.9, y, 8.2, .16), (x + s * 3.8, y - .3, 9.8, .12), (x + s * 4.8, y - .4, 11.2, .05)], BARK)


def road():
    """压实的雪路，两道雪橇印。"""
    box(-6, 238, -30, -6, 1.5, 4.7, SNOW2, .1); N = 120
    for y0, y1, h in ((-7.8, -5.2, 1.1), (-31.4, -29, .7)): mesh("bank", [(-6 + 244 * i / N, y, 4.5 + k * h * (1 + .35 * math.sin(i * .5) + .2 * math.sin(i * 1.3))) for y, k in ((y0, 0), (y0 + .5, .8), ((y0 + y1) / 2, 1), (y1, .8)) for i in range(N + 1)], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(3) for i in range(N)], SNOW, True)
    box(-6, 238, -33, -30, -2, 5, SNOW, .3)
    for y in (-23.5, -15.5): box(-6, 238, y - .5, y + .5, 4.6, 4.76, mat("rut", (168, 188, 212), .9), 0)


def horse(x, y, g, m, mane, gait, turned=0):
    """奔跑的马，朝右。"""
    limb([(x - 5, y, g + 10.2, 1.5), (x - 3.6, y, g + 10.4, 2.5), (x, y, g + 9.8, 2.15), (x + 3.4, y, g + 10.1, 2.4), (x + 5, y, g + 10.8, 1.5)], m)
    limb([(x + 3.6, y, g + 10.8, 2), (x + 5.8, y + turned * .4, g + 13.6, 1.4), (x + 7.4, y + turned, g + 16, 1)], m); limb([(x + 6.9, y + turned, g + 16.4, .9), (x + 8.6, y + turned * 1.3, g + 15.6, .95), (x + 10.8, y + turned * 1.7, g + 14, .6), (x + 11.2, y + turned * 1.75, g + 13.7, .5)], m)
    for s in (-.45, .45): limb([(x + 7, y + turned + s, g + 17, .3), (x + 7, y + turned + s, g + 18.3, .05)], m); ball(x + 8.8, y + turned * 1.3 + s * 1.9, g + 15.9, .2, .2, .2, GLOOM, 8, 6)
    for k in range(9): t = k / 8; a, b = x + 2.8 + 4.2 * t, g + 12.6 + 4.6 * t; limb([(a, y + turned * t, b, .5), (a - 1.6, y + turned * t - .7, b - .3, .4), (a - 3, y + turned * t - .8, b - 1.5 + t * .9, .06)], mane)
    limb([(x - 5.4, y, g + 11.2, .5), (x - 8, y, g + 11.8, .8), (x - 11, y, g + 10, .7), (x - 12.8, y, g + 8.4, .06)], mane)
    poses = {0: ((4, 7.5, 6.6, 9.4, 4.2), (3.4, 5.6, 5.2, 6, 1.2), (-4, -6.6, 5.6, -9.6, 2.6), (-3.4, -3.6, 5, -6, .8)), 1: ((4, 7, 7.6, 7, 3.8), (3.4, 6.6, 5.4, 9.2, 2.2), (-4, -4.4, 5, -7.4, 1), (-3.4, -6.8, 6, -9.8, 3.8))}[gait]
    for k, (a, b, bz, c, cz) in enumerate(poses): d = -1.1 if k % 2 == 0 else 1.1; limb([(x + a, y + d, g + 9.4, 1.35), (x + (a + b) / 2, y + d, g + (9.4 + bz) / 2, .9), (x + b, y + d, g + bz, .58), (x + c, y + d, g + cz, .42)], m); ball(x + c + .2, y + d, g + cz - .3, .62, .5, .5, GLOOM, 10, 6)
    # 挽具
    tube([(x + 3.3 + .3 * math.sin(a), y + 2.55 * math.cos(a), g + 10.8 + 2.9 * math.sin(a)) for a in [k * math.pi / 14 for k in range(29)]], .3, LACQ); tube([(x - .2, y + 2.2 * math.cos(a), g + 9.8 + 2.25 * math.sin(a)) for a in [k * math.pi / 14 for k in range(29)]], .17, GILT)
    tube([(x + 10, y + turned * 1.6 - .8, g + 14.4), (x + 7, y + turned - 1, g + 15.4), (x + 1, y - 1.8, g + 12.6), (x - 9, y - 1.6, g + 12.8)], .11, GLOOM); tube([(x + 3.2, y - 2.5, g + 10), (x - 11, y - 2.2, g + 6.6)], .15, LACQ)


def troika():
    x, g = 46, 4.8
    horse(x + 25, -11, g + .3, GREY, PALE, 1, 1.4); horse(x + 18.5, -18, g, BAY, COAL, 0); horse(x + 11.5, -24.4, g, COAL, GLOOM, 1, -1.4)
    # 中间那匹头上的彩弓和铃铛
    arc = [(x + 22.5 + 3.6 * math.cos(a), -18 + 2.6 * math.cos(a), g + 12.4 + 9 * math.sin(a)) for a in [k * math.pi / 20 for k in range(21)]]; tube(arc, .55, LACQ)
    for k in range(2, 19, 2): ball(*[c + (0, 0, .1)[i] for i, c in enumerate(arc[k])], .68, .5, .5, YELLOW if k % 4 else TEAL, 10, 6)
    limb([(x + 22.5, -18, g + 21.2, .16), (x + 22.5, -18, g + 20.2, .7), (x + 22.5, -18, g + 19.4, .8)], GILT)
    for y in (-20.6, -15.4): tube([(x + 22.5, y, g + 11.4), (x + 8, y, g + 8), (x + 1, y, g + 5.4)], .3, LACQ)
    # 雪橇
    y0, y1 = -23.4, -12.6; body = curve([(-19.4, 13.6), (-20, 10), (-17.6, 6), (-12, 4.4), (-4, 4.6), (0, 7), (1.8, 10.6), (.4, 10.4), (-2.4, 7.8), (-7, 8), (-12, 9), (-15.6, 11.4), (-17.6, 14.4)]); slab(body, x, g, y0, y1, LACQ, .4)
    tube([(x + a, y0 - .1, g + b) for a, b in body + body[:1]], .24, GILT); tube([(x - 15 + 1.5 * math.cos(t) * (1 - t / 9), y0 - .15, g + 8 + 1.5 * math.sin(t) * (1 - t / 9)) for t in [k * .3 for k in range(28)]], .19, GILT); limb([(x - 13, y0 - .15, g + 6.8, .22), (x - 8, y0 - .15, g + 6, .2), (x - 3, y0 - .15, g + 6.6, .06)], GILT)
    for y in (y0 + .8, y1 - .8):
        limb([(x - 21, y, g + .7, .36), (x - 10, y, g + .35, .4), (x + 1, y, g + .5, .4), (x + 5, y, g + 2.6, .36), (x + 5.6, y, g + 6, .3), (x + 3.6, y, g + 7.4, .12)], GILT)
        for a in (-15, -4): tube([(x + a, y, g + .4), (x + a + .5, y, g + 4.8)], .28, GILT)
    def rider(a, z, coat, hat):
        limb([(x + a - .3, -19, z, 2), (x + a, -19, z + 3, 1.75), (x + a + .1, -19, z + 5, .9)], coat); ball(x + a + .3, -19, z + 6.6, 1.15, 1.1, 1.3, FACE); ball(x + a + .1, -19, z + 7.7, 1.5, 1.45, .95, hat, 18, 10); ball(x + a - .7, -19.6, z + 6.6, .8, .95, 1.1, hat, 12, 8); return x + a, z
    rider(-13.6, g + 8, FUR, FUR); a, z = rider(-3.6, g + 7.6, COAT, FUR); limb([(a, -20.6, z + 4, .7), (a + 2.2, -21, z + 2.6, .55), (a + 4.6, -20.4, z + 4, .42)], COAT); ball(a + 4.9, -20.3, z + 4.2, .5, .5, .5, GLOOM); tube([(a + 4.9, -20.3, z + 4.2), (x + 8, -20, g + 12.7)], .11, GLOOM)
    tube([(a - 2, -20.8, z + .8), (a + 1.6, -21.2, z + .8)], .3, YELLOW); ball(x - 9, -19, g + 8.2, 4.4, 4, 1.3, FUR, 20, 10)
    for _ in range(80): t = random.random(); ball(x - 20 - 9 * t + random.gauss(0, 1), random.uniform(-24, -12), g + abs(random.gauss(0, .7 + 1.4 * t)), *[random.uniform(.16, .5)] * 3, SNOW, 8, 6)
    for a, y in ((x + 5.4, -23), (x + 22, -24), (x + 26, -17), (x + 10, -18)):
        for _ in range(12): ball(a + random.gauss(-.6, .8), y + random.gauss(0, .5), g + abs(random.gauss(0, .9)), *[random.uniform(.14, .4)] * 3, SNOW, 8, 6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(60, -18, g)); o = bpy.context.object; o.scale = (110, 23, 1); o.is_shadow_catcher = True


render({"hills": (hills, 4), "kremlin": (kremlin, 4), "basil": (basil, 4), "front": (front, 4.5), "road": (road, 0), "troika": (troika, 0)})
