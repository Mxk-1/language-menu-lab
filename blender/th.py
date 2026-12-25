"""泰国：郑王庙、金色佛塔、佛殿，湄南河上的长尾船。用法：Blender -b --factory-startup -P th.py -- 输出目录 [采样数] [图层,图层]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

STUCCO = mat("stucco", (222, 214, 198), .85, .12, .5); STUCCO2 = mat("stucco2", (188, 178, 162), .88, .14, .6); JADE = mat("jade", (66, 140, 118), .4); ROSE = mat("rose", (206, 110, 108), .45); SAFF = mat("saffron", (232, 172, 62), .45); COBALT = mat("cobalt", (66, 104, 164), .4)
GILT = mat("gilt", (226, 162, 40), .3, .08, .6, .35); GILT2 = mat("gilt2", (188, 122, 28), .4, .1, .6, .3); TILE = mat("tile", (214, 92, 34), .5, .14, 1.4); TILEG = mat("tilegreen", (32, 112, 74), .45, .12, 1.4); RUBY = mat("ruby", (150, 30, 40), .5); WALL = mat("wall", (238, 234, 226), .8, .04, .5); ROOM = mat("room", (52, 34, 28), .9)
KARST = mat("karst", (150, 162, 158), .95, .2, .1); JUNGLE = mat("jungle", (86, 134, 84), .9, .3, .3); JUNGLE2 = mat("jungle2", (116, 158, 96), .9, .25, .3); PALM = mat("palm", (62, 126, 52), .6, .2, .5); PALM2 = mat("palm2", (104, 158, 62), .6, .2, .5); TRUNK = mat("trunk", (150, 122, 94), .9, .22, 1)
BOUG = mat("bougainvillea", (222, 58, 130), .7, .15, 1); QUAY = mat("quay", (196, 186, 168), .9, .14, .4); TEAK = mat("teak", (142, 74, 40), .5, .2, .7); TEAK2 = mat("teak2", (96, 48, 28), .6, .2, .7); FOAM = mat("foam", (236, 244, 246), .5)
SKIN = mat("skin", (170, 112, 76), .7); STRAW = mat("straw", (232, 204, 140), .8); SHIRT = mat("shirt", (52, 98, 170), .7); SHIRT2 = mat("shirt2", (240, 236, 226), .7)
GLOW = [mat("glow%d" % i, c, .8) for i, c in enumerate(((255, 150, 48), (255, 178, 84), (252, 204, 130), (246, 222, 172)))]
for m, k in zip(GLOW, (.9, .55, .3, .12)):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value; b.inputs["Emission Strength"].default_value = k

# 折角方形：高棉式塔身的平面，四角各退三级
STEP = [(1, .45), (.86, .45), (.86, .66), (.66, .66), (.66, .86), (.45, .86), (.45, 1)]
REDENT = [p for q in range(4) for p in [(a * math.cos(q * math.pi / 2) - b * math.sin(q * math.pi / 2), a * math.sin(q * math.pi / 2) + b * math.cos(q * math.pi / 2)) for a, b in STEP]]


def prang(x, y, h, w):
    """高棉式塔：三级台座、佛龛、玉米状塔身、金色三叉顶。h 总高，w 底边半宽。"""
    rows, tone = [], []
    def go(z, q, c=0): rows.append((h * z, w * q)); tone.append(c)
    z = 0
    for z0, z1, q0, q1 in ((0, .12, 1, .86), (.12, .225, .78, .66), (.225, .32, .58, .48)):   # 台座，彩瓷一圈圈
        n = 6
        for k in range(n):
            t = k / n; q = q0 + (q1 - q0) * t; a = z0 + (z1 - z0) * t; b = (z1 - z0) / n
            go(a, q * 1.035, 1 if k % 2 else 2); go(a + b * .45, q * 1.035, 0); go(a + b * .45, q * .97, 0); go(a + b, q * .97, 0)
        go(z1, q1 * 1.1, 0); go(z1 + .008, q1 * 1.1, 0)
    for a, q in ((.335, .4), (.35, .4), (.35, .36), (.47, .345), (.47, .4), (.485, .41), (.485, .37)): go(a, q)
    n = 11
    for k in range(n):   # 塔身
        t = k / n; q = .37 * (1 - t ** 2.6) ** .62 * (1 + .1 * math.sin(math.pi * t)); a = .49 + .4 * t; b = .4 / n
        go(a, q * 1.05, 1 if k % 3 == 1 else 2 if k % 3 else 0); go(a + b * .5, q * 1.05, 0); go(a + b * .5, q * .93, 0); go(a + b * .98, q * .92, 0)
    go(.895, .06)
    colours = {1: (1, 2, 0), 2: (3, 0, 4)}
    loft(x, y, REDENT, rows, [STUCCO, JADE, ROSE, SAFF, COBALT, STUCCO2], lambda i, j: colours[tone[j]][i % 3] if tone[j] else (5 if j % 4 == 2 else 0))
    for dx, dy in ((0, -1), (-1, 0), (1, 0)):   # 佛龛
        q = w * .37; a, b = x + dx * q, y + dy * q; s = w * .13
        box(a - s, a + s, b - s, b + s, h * .34, h * .45, STUCCO, .1); loft(a, b, ngon(4, math.pi / 4), [(h * .45, s * 1.6), (h * .475, s * 1.1), (h * .5, s * .7), (h * .55, s * .12)], [ROSE, SAFF], lambda i, j: j % 2)
        if dy: box(a - s * .55, a + s * .55, b - s - .12, b - s, h * .345, h * .43, ROOM, 0); box(a - s * .22, a + s * .22, b - s - .3, b - s - .1, h * .345, h * .4, GILT, .05)
    top = h * .89; loft(x, y, ngon(10), [(top, w * .06), (top + h * .02, w * .07), (top + h * .11, .12)], GILT)
    for a in (-1, 1):
        for k, q in enumerate((.055, .035)): z = top + h * (.03 + k * .032); limb([(x, y, z, .28), (x + a * w * q, y, z + h * .006, .24), (x + a * w * q * 1.15, y, z + h * .035, .06)], GILT)


def prangs(): prang(183, 78, 56, 13); prang(231, 74, 52, 12); prang(208, 96, 96, 25)


def chedi():
    """锡兰式金塔：方台、覆钟、方匣、相轮。"""
    x, y = 149, 56
    loft(x, y, REDENT, [(0, 13), (2.4, 13), (2.4, 12), (5, 11.6), (5, 12.2), (6.4, 12.2), (6.4, 10.8), (9, 10.4), (9, 11), (10.2, 11), (10.2, 9.6)], [GILT, GILT2], lambda i, j: 1 if j % 4 == 2 else 0)
    rows = []
    for k in range(4): z = 10.2 + k * 1.7; q = 9.6 - k * .55; rows += [(z, q - .5), (z + .3, q), (z + 1.1, q), (z + 1.4, q - .5)]
    rows += [(17 + z, q) for q, z in curve([(7.6, 0), (7.4, 1), (6.6, 4), (6, 8), (5.4, 11), (4.2, 13), (2.6, 13.8)], 5, False)]; loft(x, y, ngon(56), rows, GILT, smooth=True)
    loft(x, y, REDENT, [(30.6, 3.2), (31, 3.7), (33.6, 3.7), (34, 4.2), (34.8, 4.2)], [GILT, GILT2], lambda i, j: j == 1)
    for k in range(8): a = k * math.pi / 4; cyl(x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), 34.8, 37.4, .3, GILT, 8)
    rows = [(37.2, 2.6)]
    for k in range(17): z = 37.4 + k * 1.05; q = 2.6 * (1 - k / 18.5); rows += [(z, q * .82), (z + .25, q), (z + .75, q), (z + 1, q * .82)]
    rows += [(56, .3), (62, .12)]; loft(x, y, ngon(24), rows, GILT); ball(x, y, 62.4, .5, .5, .6, GILT)
    for a in (-1, 1): loft(x + a * 10.5, y - 9, ngon(12), [(9, 1.5), (11, 1.5), (13, 1), (14, 1.1), (20, .1)], GILT)


def temple():
    """佛殿：三叠橙瓦绿边的屋顶，金色山墙和翘角。按正面朝前建好，再整体转个角度。"""
    x, y, before = 169, 14, set(bpy.data.objects); L = 46
    box(x - 15, x + 15, y - 3, y + L + 2, 0, 1.6, QUAY); box(x - 13.6, x + 13.6, y - 1.6, y + L + 1, 1.6, 3.2, WALL); box(x - 9, x + 9, y + 6, y + L - 5, 3.2, 18.6, WALL)
    for s in (-1, 1):   # 侧廊柱和窗
        for k in range(8): b = y + .6 + k * (L - 2) / 7; box(x + s * 12 - .7, x + s * 12 + .7, b - .7, b + .7, 3.2, 17.4, WALL, .15); box(x + s * 12 - 1, x + s * 12 + 1, b - 1, b + 1, 16.4, 17.4, GILT, .1); box(x + s * 12 - 1, x + s * 12 + 1, b - 1, b + 1, 3.2, 4.2, GILT, .1)
        for k in range(5): b = y + 10 + k * 6.4; box(x + s * 9 - .3, x + s * 9 + .3, b - 1.5, b + 1.5, 6, 14.4, GILT, .1); box(x + s * 9.3 - .15, x + s * 9.3 + .15, b - .95, b + .95, 6.6, 13.4, ROOM, 0)
    for s in (-1, -.34, .34, 1): box(x + s * 11.4 - .8, x + s * 11.4 + .8, y - .6, y + 1, 3.2, 19 if abs(s) < 1 else 17, WALL, .15); box(x + s * 11.4 - 1.1, x + s * 11.4 + 1.1, y - .9, y + 1.3, 15.8, 17, GILT, .1)
    box(x - 2.4, x + 2.4, y + 5.6, y + 6, 3.2, 14, GILT, .1); box(x - 1.6, x + 1.6, y + 5.3, y + 5.6, 3.2, 12.8, RUBY, 0)
    for inset, lift in ((0, 0), (6.5, 4.2), (13, 8.4)):   # 越往里越高
        a, b = y - 3 + inset, y + L + 3 - inset; hip = 34 + lift
        for s in (-1, 1):
            upper = [(0, 0), (2.6, -5.4), (5.6, -9.6), (9.4, -12.8)]; lower = [(8.4, -13.4), (11, -15.8), (15.4, -18.2)]
            for prof in (upper, lower) if inset == 0 else (upper,):
                sm = curve(prof, 4, False); n = len(sm)
                for lo, hi, da, m, up in ((0, n, 0, TILEG, 0), (0, n - 3, 1.7, TILE, .16)):   # 绿边在下，橙瓦盖中间
                    part = sm[lo:hi]; vs = [(x + s * u, v, hip + w + up) for v in (a + da, b - da) for u, w in part]; c = len(part)
                    mesh("roof", vs, [(i, i + 1, c + i + 1, c + i) for i in range(c - 1)], m, True, .5)
                edge = [(x + s * u, a - .1, hip + w + .3) for u, w in sm]; tube(edge, .42, GILT); tube([(p[0], b + .1, p[2]) for p in edge], .42, GILT)
                for k in range(1, n - 1, 2): u, w = sm[k]; limb([(x + s * u, a - .1, hip + w + .4, .26), (x + s * (u + .5), a - .1, hip + w + 1.3, .05)], GILT)
                u, w = sm[-1]
                for v in (a, b): limb([(x + s * (u - .6), v, hip + w + .2, .4), (x + s * (u + 1), v, hip + w + .1, .36), (x + s * (u + 1.7), v, hip + w + 1.3, .26), (x + s * (u + 1.3), v, hip + w + 2.7, .05)], GILT)
        tube([(x, a, hip + .3), (x, b, hip + .3)], .45, GILT)
        for v, d in ((a, -1), (b, 1)): limb([(x, v - d * .6, hip + .2, .5), (x, v + d * .4, hip + 1.8, .42), (x, v + d * 1.5, hip + 3, .32), (x, v + d * .8, hip + 5, .2), (x, v + d * 1.5, hip + 7, .04)], GILT)   # 翘角
        tri = [(0, -.8), (2.4, -5.8), (5.2, -9.8), (8.6, -12.8)]; pts = [(x + u, a + .7, hip + w) for u, w in tri] + [(x - u, a + .7, hip + w) for u, w in tri[:0:-1]]
        mesh("pediment", pts, [tuple(range(len(pts)))], RUBY)
        for q, d, m in ((.72, .35, GILT), (.5, .2, JADE), (.3, .05, GILT)): c = hip - 8.6; mesh("carving", [(x + (p[0] - x) * q, a + d, c + (p[2] - c) * q) for p in pts], [tuple(range(len(pts)))], m)
    box(x - 9.4, x + 9.4, y - 2.4, y - 1.8, 19.4, 21.2, GILT, .1); box(x - 13, x + 13, y - 1.6, y + L + 1.4, 14.6, 15.6, WALL, .1)
    turn(set(bpy.data.objects) - before, x, y + 8, -38)


def palm(x, y, h, lean, s=1):
    """椰子树。"""
    pts = [(x + lean * (k / 10) ** 1.7, y, h * k / 10) for k in range(11)]; tube(pts, .62 * s, TRUNK); cyl(x, y, -1, 1.4, 1.1 * s, TRUNK, 12); tx, _, tz = pts[-1]
    for m, turns in ((PALM, range(0, 13, 2)), (PALM2, range(1, 13, 2))):
        vs, fs = [], []
        for k in turns:
            a = k * 2 * math.pi / 13 + random.uniform(-.15, .15); R = random.uniform(8.6, 10.6) * s; rise = random.uniform(.25, .75); ca, sa = math.cos(a), math.sin(a); spine = []
            for j in range(15): t = j / 14; spine.append((tx + ca * R * t, y + sa * R * t * .8, tz + R * (rise * t * 1.3 - 1.15 * t * t)))
            for j in range(1, 14):
                p, q = spine[j], spine[j + 1]; w = 2.9 * s * math.sin(math.pi * min(1, .12 + j / 15)) ** .7
                for side in (-1, 1): i = len(vs); ox, oy = -sa * side * w, ca * side * w; vs += [p, q, (q[0] + ox * .9 + ca * .8, q[1] + oy * .9 + sa * .8, q[2] - w * .62), (p[0] + ox + ca * .5, p[1] + oy + sa * .5, p[2] - w * .7)]; fs.append((i, i + 1, i + 2, i + 3))
        mesh("fronds", vs, fs, m)
    for k in range(4): a = k * 1.6; ball(tx + math.cos(a) * 1.1 * s, y + math.sin(a) * 1.1 * s - .4, tz - 1.1 * s, .85 * s, .85 * s, s, TEAK, 12, 8)


def hills():
    """南部的石灰岩孤峰：崖壁陡，顶上长满树。"""
    at = hill([(134, 36, 17, 3.4), (163, 56, 20, 3.6), (118, 20, 14, 3), (228, 46, 24, 3.4), (193, 40, 22, 3)], 170, 40, 84, 262, KARST, 2.4)
    for _ in range(420):
        px, t = random.uniform(108, 236), random.uniform(.12, 1); x, y, z = at(px, t); k = random.uniform(1.3, 2.7)
        if z > 5 and random.random() < .35 + .65 * t: foliage(x, y - 1, z + k * .3, k * 1.2, k, k, 110, k * .2, (JUNGLE, JUNGLE2))
    low = hill([(150, 13, 60, 2), (220, 15, 60, 2)], 126, 30, 84, 262, JUNGLE, .4)
    for _ in range(150): x, y, z = low(random.uniform(106, 236), random.uniform(.2, .95)); k = random.uniform(1.4, 2.6); foliage(x, y, z + k * .6, k, k, k, 150, k * .18, (JUNGLE, JUNGLE2))
    N = 50; back = lambda x: 134 * min(1, max(0, (x - 98) / 22)); mesh("ground", [(96 + 162 * i / N, -5 + (back(96 + 162 * i / N) + 5) * t, 0) for t in (0, 1) for i in range(N + 1)], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], GRASS)


def front():
    N = 60; prof = lambda x: 1.2 * min(1, max(0, (x - 100) / 20)) ** .7 - 5 * max(0, 1 - (x - 98) / 14)
    mesh("bank", [(98 + 144 * i / N, y, prof(98 + 144 * i / N) * k + dz) for y, k, dz in ((-6, 1, -8), (-5.4, 1, -.6), (-3, 1, 0), (8, 1, 0)) for i in range(N + 1)], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(3) for i in range(N)], GRASS, True)
    box(140, 240, -7.4, -5.6, -9, 1.2, QUAY, .15); box(139.6, 240, -7.8, -5.2, 1.2, 1.9, WALL, .1)
    for k in range(13): a = 141 + k * 7.6; box(a - .6, a + .6, -7.4, -6, 1.9, 4.6, WALL, .1); loft(a, -6.7, ngon(10), [(4.6, .7), (5.1, .75), (5.8, .3), (6.6, .05)], GILT)
    for z in (2.8, 3.9): box(141, 240, -6.9, -6.5, z, z + .35, WALL, 0)
    palm(133, 0, 30, -4, .95); palm(139, 6, 23, 3.4, .85); palm(224, -1, 27, 3, .9); palm(118.5, 0, 11, -2, .6)
    for a, k in ((112, 1.7), (122, 2.2), (128, 2), (147, 2.1), (158, 1.7), (199, 2.3), (208, 1.9), (217, 2.4), (230, 2)):
        foliage(a, -2.4, 1.6 + k * .5, k * 1.25, k, k, 420, .42, (LEAF, LEAF2)); foliage(a + .2, -3, 2 + k * .6, k * 1.1, k * .8, k * .85, 90, .5, (BOUG, BOUG))


def boat():
    """长尾船，往右开：船头高高翘起，扎着彩带；船尾一根长杆带着螺旋桨。"""
    x0, L, y, g = 22, 58, -20, 5.2; N = 40; half = lambda s: 3.7 * math.sin(math.pi * min(1, .16 + s * .9)) ** .6 * (1 - max(0, (s - .72) / .28) ** 1.6 * .93); top = lambda s: g + 3 + 13 * max(0, (s - .6) / .4) ** 2.1 + 1.6 * max(0, (.16 - s) / .16); low = lambda s: g - 1 + 14.4 * max(0, (s - .7) / .3) ** 1.7
    vs = [(x0 + L * s, y + v * half(s), low(s) + (top(s) - low(s)) * h) for s in [i / N for i in range(N + 1)] for v, h in ((-1, 1), (-.86, .45), (-.5, .05), (0, 0), (.5, .05), (.86, .45), (1, 1), (.8, .8), (-.8, .8))]
    mesh("hull", vs, [(i * 9 + k, (i + 1) * 9 + k, (i + 1) * 9 + (k + 1) % 9, i * 9 + (k + 1) % 9) for i in range(N) for k in range(9)] + [tuple(range(9)), tuple(range(N * 9, N * 9 + 9))[::-1]], TEAK, True)
    side = lambda h, d=.08: [(x0 + L * i / N, y - half(i / N) * (1 - .14 * (1 - h) / .55) - d, low(i / N) + (top(i / N) - low(i / N)) * h) for i in range(N + 1)]
    tube(side(1), .32, TEAK2); tube(side(.8), .17, SAFF); tube(side(.66), .17, JADE); tube(side(.5), .17, ROSE)
    bx, bz = x0 + L * .955, top(.955)   # 船头彩带
    for k, m in enumerate((BOUG, SAFF, JADE, RUBY, SHIRT2)): a = k * .55 - 1.1; tube([(bx - .3 + math.cos(t) * .85 - k * .5, y + math.sin(t) * .85, bz - .4 - k * .75) for t in [q * math.pi / 8 for q in range(17)]], .4, m); limb([(bx - k * .5, y - .9, bz - .6 - k * .7, .34), (bx + a, y - 1.5, bz - 4 - k * .3, .3), (bx + a * 1.5 - .8, y - 1.6, bz - 7 - (k % 2) * 1.4, .1)], m)
    # 船篷
    for a in (x0 + 15, x0 + 24, x0 + 33):
        for b in (-2.9, 2.9): cyl(a, y + b, g + 2, g + 10.6, .22, TEAK2, 8)
    n = 16; vs = [(a, y + 4 * math.cos(math.pi * k / n), g + 10.4 + 1.7 * math.sin(math.pi * k / n)) for a in [x0 + 12.5 + q * 1.15 for q in range(21)] for k in range(n + 1)]
    for t, m in ((0, SHIRT), (1, SHIRT2)): mesh("awning", vs, [(q * (n + 1) + k, q * (n + 1) + k + 1, (q + 1) * (n + 1) + k + 1, (q + 1) * (n + 1) + k) for q in range(20) if q // 2 % 2 == t for k in range(n)], m)
    tube([(x0 + 12.5, y - 4, g + 10.3), (x0 + 35.6, y - 4, g + 10.3)], .2, SAFF)
    def person(a, z, shirt, hat):
        limb([(a, y - .6, z, 1.25), (a, y - .6, z + 2.2, 1.15), (a, y - .6, z + 3.5, .5)], shirt); ball(a, y - .6, z + 4.6, .85, .85, 1, SKIN)
        if hat: loft(a, y - .6, ngon(20), [(z + 4.9, 2.1), (z + 5, 2.1), (z + 6.5, .1)], STRAW)
        else: ball(a, y - .6, z + 5, .92, .92, .8, DARK)
    person(x0 + 18.5, g + 2.6, ROSE, True); person(x0 + 23.5, g + 2.6, SHIRT2, False); person(x0 + 29, g + 2.6, SAFF, True); person(x0 + 6.4, g + 3.4, SHIRT, True); limb([(x0 + 6.6, y - 1.8, g + 6.4, .4), (x0 + 5, y - 2, g + 5.6, .35), (x0 + 3.8, y - 1.6, g + 6.2, .3)], SHIRT)
    box(x0 + .6, x0 + 3.4, y - 1.2, y + 1.2, g + 4.2, g + 6.4, DARK, .3); box(x0 + .9, x0 + 2.8, y - 1.5, y - 1.1, g + 4.8, g + 5.8, RUBY, .1); limb([(x0 + 1, y - .6, g + 5, .34), (x0 - 8, y - .8, g + 1.8, .24), (x0 - 14, y - 1, g - .6, .2)], HUB)
    # 水花
    for _ in range(46): t = random.random(); ball(x0 - 14 + random.gauss(0, 2.2), y - 1 + random.gauss(0, 1), g - .4 + abs(random.gauss(0, 1.3)), *[random.uniform(.18, .6)] * 3, FOAM, 8, 6)
    tube([(x0 + L * s, y - half(s) - .5 - .3 * math.sin(s * 40), g - .25 + .14 * math.sin(s * 55)) for s in [i / 60 * .8 for i in range(61)]], .34, FOAM)


def sky(x, z, r):
    """天灯：上圆下敞的纸灯，火光从底下透上来。"""
    rows = [(z + b * r, a * r) for a, b in curve([(.62, -1.25), (.74, -.6), (.9, .3), (.96, .8), (.84, 1.2), (.5, 1.42), (.05, 1.48)], 5, False)]; n = len(rows)
    loft(x, 0, [(a * (1 + .02 * math.cos(8 * k * math.pi / 24)), b * (1 + .02 * math.cos(8 * k * math.pi / 24))) for k, (a, b) in enumerate(ngon(48))], rows, GLOW, lambda i, j: min(3, int(j / n * 4.4)), smooth=True)
    tube([(x + .62 * r * math.cos(a), .62 * r * math.sin(a), z - 1.25 * r) for a in [k * math.pi / 12 for k in range(25)]], .13, TEAK); ball(x, -.2, z - 1.1 * r, r * .16, r * .16, r * .26, GLOW[0])


render({"hills": (hills, 8), "prang": (prangs, 8), "chedi": (chedi, 8), "temple": (temple, 8), "front": (front, 8), "boat": (boat, 0),
        "sky0": (lambda: sky(112, 100, 4.4), 0), "sky1": (lambda: sky(170, 104, 3.1), 0), "sky2": (lambda: sky(137, 87, 3.6), 0)})
