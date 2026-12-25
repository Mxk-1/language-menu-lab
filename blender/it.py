"""意大利：斗兽场、比萨斜塔、佛罗伦萨大教堂。用法：Blender -b --factory-startup -P it.py -- 输出目录 [采样数] [图层,图层]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Matrix

TRAV = mat("travertine", (214, 196, 164), .9, .16, .3); TRAV2 = mat("travertine2", (196, 172, 136), .92, .18, .5); INNER = mat("inner", (164, 132, 100), .95, .2, .4); SHADE = mat("shade", (66, 46, 36), .95)
MARBLE = mat("marble", (226, 220, 208), .7, .07, .5); MARBLE2 = mat("marble2", (200, 192, 178), .75, .08, .6); VERDE = mat("verde", (62, 104, 88), .6); ROSA = mat("rosa", (200, 134, 116), .7)
TERRA = mat("terracotta", (188, 84, 48), .75, .22, 1.1); ROOF = mat("roof", (176, 92, 58), .8, .2, .8); PLASTER = mat("plaster", (226, 190, 132), .9, .08, .5)
FIELD = mat("field", (150, 158, 86), .95, .26, .07); FIELD2 = mat("field2", (120, 142, 74), .95, .26, .09); CYP = mat("cypress", (38, 78, 44), .85, .25, .8); CYP2 = mat("cypress2", (56, 98, 52), .85, .25, .8)
LEMON = mat("lemon", (248, 206, 40), .5); POT = mat("pot", (186, 98, 62), .8, .12, 1); ROSSO = mat("rosso", (204, 22, 26), .34); ROSSO.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .22; CHROME = mat("chrome", (214, 218, 222), .18, metal=.9)
SETTS = [mat("sett%d" % i, c, .9, .1, .8) for i, c in enumerate(((104, 100, 98), (122, 117, 113), (88, 86, 86)))]


def arched(place, bays, thick, m, inner=None):
    """一排拱券墙。place(u, z, d) 把展开的墙面贴到曲面上，d 是往里的深度；bays 里每个是 (u0, u1, z0, z1, 半宽, 起拱高, 窗台高, 拱高)。"""
    for back in (0, 1):
        vs, fs = [], []
        def quad(*pts): i = len(vs); vs.extend(place(*p) for p in pts); fs.append((i, i + 1, i + 2, i + 3))
        d = thick * back
        for u0, u1, z0, z1, half, spring, sill, rise in bays:
            c = (u0 + u1) / 2; a, b = c - half, c + half
            arc = [(a, sill), (a, spring)] + [(c - half * math.cos(math.pi * k / 10), spring + rise * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(b, spring), (b, sill)]
            quad((u0, z0, d), (a, z0, d), (a, z1, d), (u0, z1, d)); quad((b, z0, d), (u1, z0, d), (u1, z1, d), (b, z1, d))
            if sill > z0: quad((a, z0, d), (b, z0, d), (b, sill, d), (a, sill, d))
            for p, q in zip(arc[1:-1], arc[2:-1]): quad((p[0], p[1], d), (q[0], q[1], d), (q[0], z1, d), (p[0], z1, d))
            if not back:
                for p, q in zip(arc, arc[1:] + arc[:1]): quad((p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], thick), (p[0], p[1], thick))
        mesh("arches", vs, fs, (inner or m) if back else m)


def oval(cx, cy, a, b): return lambda u, z, d: (cx + (a - d) * math.cos(u), cy + (b - d) * math.sin(u), z)


def band(place, u0, u1, z0, z1, out, deep, m):
    """沿墙走的一圈线脚。"""
    n = max(2, int((u1 - u0) / .06)); vs = [place(u0 + (u1 - u0) * i / n, z, d) for i in range(n + 1) for z, d in ((z0, -out), (z1, -out), (z1, deep), (z0, deep))]
    mesh("band", vs, [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for i in range(n) for k in range(4)] + [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)], m)


def colosseum():
    cx, cy, a, b, n = 185, 36, 45, 31, 60; step = 2 * math.pi / n
    # 外圈四层，右边塌掉一截：越往上，留下的越短
    floors = [(0, 11, 49), (11, 21.5, 47), (21.5, 32, 45), (32, 41.5, 43)]
    out = oval(cx, cy, a, b); first = 6
    for f, (z0, z1, last) in enumerate(floors):
        h = z1 - z0; bays = []
        for k in range(first, last):
            u0, u1 = k * step, (k + 1) * step
            if f < 3: bays.append((u0, u1, z0, z1, step * .33, z0 + h * .5, z0 + (0 if f == 0 else h * .06), h * .24))
            else: bays.append((u0, u1, z0, z1, step * .13, z0 + h * (.52 if k % 2 else .5), z0 + h * .34, .02))
        arched(out, bays, 3.2, TRAV, INNER)
        for k in range(first, last + 1): x, y, _ = out(k * step, 0, -.15); cyl(x, y, z0 + .5, z1 - .9, .52 if f < 3 else .36, TRAV2, 10)
        band(out, first * step, last * step, z1 - 1.1, z1 - .1, .75, 3.2, TRAV2); band(out, first * step, last * step, z0 + (.0 if f else 0), z0 + .5, .45, .2, TRAV2)
    band(out, first * step, 43 * step, 41.3, 42.3, 1.1, 3.4, TRAV)
    band(out, first * step, 31 * step, 0, 32, -.1, .3, INNER)   # 后墙的拱洞后面垫一层，不然会透出菜单底色
    # 断口：砖砌的斜扶壁
    for (z0, z1, last), nxt in zip(floors, (47, 45, 43, 41.6)):
        u0, u1 = last * step, (last + 1.7) * step; p = [out(u, z, d) for d in (0, 3.2) for u, z in ((u0, z0), (u1, z0), (u0 + (u1 - u0) * .12, z1), (u0, z1))]
        mesh("stub", p, [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 4, 5, 1)], INNER)
    # 内圈：两层多一点，外圈塌掉的地方露出来
    ins = oval(cx, cy, a - 6.5, b - 6.5); arched(ins, [(k * step, (k + 1) * step, 0, 11, step * .32, 5.5, 0, 2.6) for k in range(n)], 3, TRAV2, INNER)
    arched(ins, [(k * step, (k + 1) * step, 11, 21.5, step * .32, 16.2, 11.6, 2.5) for k in range(n)], 3, TRAV2, INNER)
    band(ins, 0, 2 * math.pi, 10.3, 11.3, .6, 3, TRAV); band(ins, 0, 2 * math.pi, 20.7, 21.9, .6, 3, TRAV)
    random.seed(3)
    for k in range(42, 62):   # 残墙，高低不齐
        z = 21.8 + random.choice((1.2, 2.4, 3.6, 5)) * (1 if k < 56 else .6); band(ins, k * step, (k + 1) * step, 21.8, z, 0, 2.4, INNER)
    core = oval(cx, cy, a - 11, b - 11); arched(core, [(k * step, (k + 1) * step, 0, 17, step * .3, 9, 0, 2.2) for k in range(n)], 1, INNER, SHADE)
    band(oval(cx, cy, a - 13, b - 13), 0, 2 * math.pi, 0, 16, 0, 2, SHADE)
    band(oval(cx, cy, a + 2.6, b + 2.6), 0, 2 * math.pi, -1, .5, 0, 9, TRAV2)


def pisa():   # 位置靠右，左边要给第三行文字让位
    x, y, r = 137, 62, 7.2; before = set(bpy.data.objects); wall = lambda q: oval(x, y, q, q); full = 2 * math.pi
    # 底层是盲拱，中间六层是柱廊，顶上钟室小一圈
    cyl(x, y, 0, 11.2, r - .5, MARBLE, 60); n = 16
    arched(wall(r), [(k * full / n, (k + 1) * full / n, 0, 11, full / n * .38, 7, .6, 1.25) for k in range(n)], .5, MARBLE)
    for k in range(n): u = k * full / n; cyl(x + r * math.cos(u), y + r * math.sin(u), .4, 8, .34, MARBLE2, 10)
    z = 11; n = 26
    for f in range(6):
        cyl(x, y, z, z + 7.6, r - 1.9, MARBLE2, 48)
        arched(wall(r), [(k * full / n, (k + 1) * full / n, z + 4.4, z + 6.8, full / n * .37, z + 4.5, z + 4.4, .85) for k in range(n)], .55, MARBLE)
        for k in range(n): u = k * full / n; cyl(x + (r - .28) * math.cos(u), y + (r - .28) * math.sin(u), z + .5, z + 4.5, .23, MARBLE, 8)
        band(wall(r), 0, full, z - .35, z + .5, .45, 2.4, MARBLE); band(wall(r), 0, full, z + 6.6, z + 7.2, .15, 2, MARBLE); z += 7.1
    band(wall(r), 0, full, z - .4, z + .5, .6, 7, MARBLE); q = r - 1.7; n = 12
    cyl(x, y, z, z + 6.5, q - 1.6, SHADE, 32); arched(wall(q), [(k * full / n, (k + 1) * full / n, z, z + 7, full / n * .27, z + 4.1, z + .5, 1) for k in range(n)], .9, MARBLE)
    band(wall(q), 0, full, z + 6.6, z + 7.6, .45, q, MARBLE)
    lean = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(4.6), 4, "Y") @ Matrix.Translation((-x, -y, 0))
    for o in set(bpy.data.objects) - before: o.matrix_world = lean @ o.matrix_world


def duomo():
    x, y, R = 193, 100, 18.5; c8 = [math.radians(22.5 + 45 * k) for k in range(8)]
    box(x - 26, x + 20, y - 8, y + 20, 0, 33, MARBLE, .2)
    ring = lambda q, z: [(x + q * math.cos(u), y + q * math.sin(u), z) for u in c8]
    def prism(q0, z0, q1, z1, m): mesh("prism", ring(q0, z0) + ring(q1, z1), [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [tuple(range(8, 16))], m)
    # 鼓座：白绿大理石，每面一个圆窗
    prism(R, 24, R, 41, MARBLE); prism(R + .8, 40, R + 1.3, 41.6, MARBLE2); prism(R + .5, 28.6, R + .5, 29.4, VERDE)
    ap = R * math.cos(math.pi / 8); side = R * math.sin(math.pi / 8)
    for deg in (-90, -45, -135, 0, 180):
        a = math.radians(deg); nx, ny = math.cos(a), math.sin(a); at = lambda s, z, d: (x + nx * (ap + d) - ny * s, y + ny * (ap + d) + nx * s, z)
        for s0, s1, z0, z1 in ((-side * .86, side * .86, 38.6, 39.3), (-side * .86, side * .86, 30.4, 31.1), (-side * .86, -side * .77, 30.4, 39.3), (side * .77, side * .86, 30.4, 39.3)):
            mesh("frame", [at(s0, z0, .12), at(s1, z0, .12), at(s1, z1, .12), at(s0, z1, .12)], [(0, 1, 2, 3)], VERDE)
        for q, d, m in ((3.3, .2, MARBLE2), (2.6, .34, VERDE), (2.1, .46, SHADE)): mesh("oculus", [at(q * math.cos(k * math.pi / 16), 34.9 + q * math.sin(k * math.pi / 16), d) for k in range(32)], [tuple(range(32))], m)
    # 穹顶：尖拱曲线，八片红瓦，八条白肋
    rho = R * 1.62; prof = []
    for k in range(25): t = k / 24 * math.acos((rho - R + 3) / rho); prof.append((rho * math.cos(t) - (rho - R), 41.4 + rho * math.sin(t)))
    vs = [p for q, z in prof for p in ring(q, z)]; mesh("dome", vs, [(j * 8 + k, j * 8 + (k + 1) % 8, (j + 1) * 8 + (k + 1) % 8, (j + 1) * 8 + k) for j in range(24) for k in range(8)], TERRA)
    for u in c8: tube([(x + (q + .1) * math.cos(u), y + (q + .1) * math.sin(u), z) for q, z in prof], .62, MARBLE)
    for q, z in prof[2:-1:2]:   # 瓦的横缝
        p = ring(q + .02, z); tube(p + p[:1], .1, ROOF)
    top = prof[-1][1]; prism(3.9, top - .4, 3.9, top + .8, MARBLE); prism(2.3, top + .8, 2.1, top + 6.4, MARBLE2)
    for u in c8: cyl(x + 2.7 * math.cos(u), y + 2.7 * math.sin(u), top + .8, top + 6, .38, MARBLE, 10)
    prism(3.2, top + 6, 3.2, top + 6.8, MARBLE); prism(2.7, top + 6.8, .3, top + 11, MARBLE); ball(x, y, top + 11.8, 1.05, 1.05, 1.05, GOLD); box(x - .13, x + .13, y - .1, y + .1, top + 12.6, top + 15, GOLD, 0); box(x - .7, x + .7, y - .1, y + .1, top + 13.7, top + 14, GOLD, 0)
    # 乔托钟楼
    x, y, w = 222, 92, 5.4; flat = lambda u, z, d: (x + u, y - w + d, z); box(x - w + .9, x + w - .9, y - w + 1.2, y + w, 0, 72, SHADE, 0)
    for f, (z0, z1, k, half, spring) in enumerate(((0, 22, 1, .9, .55), (22, 34, 2, .85, .6), (34, 46, 2, .85, .6), (46, 72, 1, 2.3, .62))):
        span = 2 * w / k; arched(flat, [(-w + i * span, -w + (i + 1) * span, z0, z1, half, z0 + (z1 - z0) * spring, z0 + (z1 - z0) * .2, half * 1.35) for i in range(k)], 1, MARBLE)
        for s in (-1, 1): box(x + s * w - (0 if s > 0 else .3), x + s * w + (.3 if s > 0 else 0), y - w, y + w, z0, z1, MARBLE, 0)
        box(x - w - .5, x + w + .5, y - w - .5, y + w, z1 - .8, z1 + .1, MARBLE2, .1)
        for z, m in ((z0 + 1, VERDE), (z1 - 1.7, ROSA)): box(x - w + .8, x + w - .8, y - w - .1, y - w, z, z + .7, m, 0)
        for s in (-1, 1): box(x + s * (w - .85) - .28, x + s * (w - .85) + .28, y - w - .12, y - w, z0 + 2.2, z1 - 2.2, (ROSA, VERDE)[f % 2], 0)
    for s in (-1, 1): cyl(x + s * w, y - w, 0, 73, .95, MARBLE, 8)
    for i in (-.8, .8): box(x + i - .16, x + i + .16, y - w + .3, y - w + .7, 51, 62.5, MARBLE, 0)
    box(x - w - 1.5, x + w + 1.5, y - w - 1.5, y + w + 1.5, 72, 74.4, MARBLE, .3); box(x - w - 1.3, x + w + 1.3, y - w - 1.62, y - w - 1.5, 72.7, 73.4, VERDE, 0)


def cypress(x, y, z, h, w, n=900): foliage(x, y, z + h * .5, w, w, h * .52, n, max(.22, w * .24), (CYP, CYP2)); foliage(x, y, z + h * .3, w * 1.12, w * 1.12, h * .3, n // 2, max(.22, w * .24), (CYP, CYP2)); cyl(x, y, z - 1, z + 1, w * .22, BARK, 8)


def hills():
    far = hill([(150, 40, 60, 1.8), (214, 52, 66, 1.7), (104, 26, 40, 1.8)], 170, 70, 84, 262, mat("blue hills", (146, 164, 164), .95, .1, .03), .12)
    mid = hill([(168, 34, 52, 1.9), (238, 38, 46, 1.8), (120, 22, 40, 1.8)], 130, 46, 84, 262, FIELD, .5); near = hill([(128, 17, 42, 1.9), (200, 20, 60, 1.9)], 84, 36, 84, 262, FIELD2, .4)
    # 山脚到路边的地面，左边收窄，免得露出一条缝
    N = 50; back = lambda x: 88 * min(1, max(0, (x - 98) / 22))
    mesh('ground', [(96 + 162 * i / N, -5 + (back(96 + 162 * i / N) + 5) * t, 1) for t in (0, 1) for i in range(N + 1)], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], GRASS)
    for i in range(8): x, y, z = mid(133 + i * 4.1, .62 + .03 * math.sin(i)); cypress(x, y, z, 7.5 + (i % 3), 1.05, 260)
    for i in range(6): x, y, z = near(109 + i * 3.2, .8); cypress(x, y, z, 6.5 + (i % 2) * 1.4, .95, 260)
    x, y, z = mid(146, .97); x += 4   # 山头的农舍
    box(x - 5, x + 5, y, y + 6, z - 3, z + 5, PLASTER, .1); mesh("roof", [(x - 5.8, y - .8, z + 4.8), (x + 5.8, y - .8, z + 4.8), (x + 5.8, y + 3, z + 7.2), (x - 5.8, y + 3, z + 7.2), (x + 5.8, y + 6.8, z + 4.8), (x - 5.8, y + 6.8, z + 4.8)], [(0, 1, 2, 3), (3, 2, 4, 5)], ROOF, solid=.4)
    for s in (-3, 0, 3): box(x + s - .6, x + s + .6, y - .1, y, z + 1.2, z + 3.2, SHADE, 0)
    for _ in range(90): x, y, z = near(random.uniform(118, 236), random.uniform(.1, .9)); k = random.uniform(1, 1.6); foliage(x, y, z + k * .7, k, k, k * .9, 120, k * .18, (LEAF, LEAF2))


def lemon(x, y, r):
    """赤陶盆里的柠檬树。"""
    cyl(x, y, .4, 3.4, r * .52, POT, 20); cyl(x, y, 3.1, 3.9, r * .62, POT, 20); cyl(x, y, 3.6, 7, .35, BARK, 8); foliage(x, y, 7.4 + r * .8, r, r * .85, r, 1000, .5, (LEAF, LEAF2))
    for _ in range(11): a, u = random.uniform(-2.8, -.35), random.uniform(-.7, .8); q = math.sqrt(1 - u * u); ball(x + r * q * math.cos(a), y + r * .88 * q * math.sin(a), 7.4 + r * .8 + r * u, .6, .55, .72, LEMON, 10, 8)


def stone_pine(x, y, h, r):
    """罗马伞松：高杆，平平一把伞。"""
    tube([(x + math.sin(t * 2) * .8, y, h * t) for t in [k / 8 for k in range(9)]], .8, BARK)
    for dx, dz, q in ((0, 0, 1), (-.62, -.5, .62), (.62, -.6, .6), (0, 1.2, .62)):
        if dx: tube([(x + .8, y, h * .74), (x + .8 + dx * r * .7, y, h + dz - .6)], .4, BARK)
        foliage(x + .8 + dx * r, y, h + 1.2 + dz, r * q, r * q * .8, 2.3 * (.6 + q * .4), int(2000 * q), .5, (PINE, PINE2))


def front():
    N = 60; prof = lambda x: 1.5 * min(1, max(0, (x - 98) / 24)) ** .7
    mesh("grass", [(98 + 144 * i / N, y, prof(98 + 144 * i / N) * k + dz) for y, k, dz in ((-6, 0, -.5), (-5.6, .6, 0), (-3, 1, 0), (6, 1, 0)) for i in range(N + 1)], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(3) for i in range(N)], GRASS, True)
    stone_pine(152, 3, 19, 5.2); stone_pine(229, 2, 22, 6); cypress(144, 5, 1, 15, 1.6, 1400); cypress(219, 4, 1, 14, 1.5, 1300)
    for x, r in ((113, 2.9), (122.5, 3.3), (131.5, 2.8)): lemon(x, -2.5, r)
    for x in (107, 118, 127.5, 144, 154, 163, 172, 196, 205, 214, 225): foliage(x, -4, 1.5, 1.6, 1.3, 1.3, 220, .34, (LEAF, LEAF2))
    for x, y, h, r in ((180, -3, 2.2, 1.1), (187, -3.4, 1.6, 1.3)): cyl(x, y, .8, h + .8, r, TRAV, 18); cyl(x, y, h + .6, h + 1.2, r * 1.2, TRAV2, 18)   # 倒在草里的柱鼓


def road():
    """小石块铺的路。"""
    box(-6, 238, -30, -6, 1.5, 4.7, SETTS[2], .1); box(-6, 238, -7.4, -5, 4.4, 5.7, TRAV2, .15); box(-6, 238, -31, -29.6, 1.5, 5.1, TRAV2, .1); sets = [([], []) for _ in SETTS]
    for j in range(12):
        x = -6 - (j % 2) * 1.1
        while x < 238:
            w = random.uniform(1.9, 2.5); y = -29.4 + j * 1.84; vs, fs = random.choice(sets); i = len(vs); z = 4.86 + random.uniform(-.04, .06)
            vs += [(x + .1, y + .1, 4.6), (x + w - .1, y + .1, 4.6), (x + w - .1, y + 1.74, 4.6), (x + .1, y + 1.74, 4.6), (x + .25, y + .25, z), (x + w - .25, y + .25, z), (x + w - .25, y + 1.6, z), (x + .25, y + 1.6, z)]
            fs += [(i + 4, i + 5, i + 6, i + 7)] + [(i + a, i + (a + 1) % 4, i + 4 + (a + 1) % 4, i + 4 + a) for a in range(4)]; x += w
    for (vs, fs), m in zip(sets, SETTS): mesh("setts", vs, fs, m)
    for i in range(41): x = -6 + i * 6; box(x - .08, x + .08, -7.46, -5, 4.5, 5.74, INNER, 0)


def curve(points, n=8, closed=True):
    """过这些点的圆滑曲线。"""
    out, c = [], len(points)
    for i in range(c if closed else c - 1):
        p = [points[(i + k) % c] if closed else points[min(c - 1, max(0, i + k))] for k in (-1, 0, 1, 2)]
        for t in [k / n for k in range(n)]: out.append(tuple(.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in (0, 1)))
    return out if closed else out + [points[-1]]


def slab(outline, x0, z0, y0, y1, m, bevel=0):
    """侧面轮廓挤出成形。"""
    n = len(outline); ob = mesh("slab", [(x0 + x, y, z0 + z) for y in (y0, y1) for x, z in outline], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bool(bevel))
    if bevel: b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 5; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50); w = ob.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True
    return ob


def car():
    """法拉利 F40，往右开：楔形车身、高尾翼、车门和后轮前的进气口、腰上一道黑线。不做车标。"""
    x, g, y0, y1 = 40, 4.9, -25.5, -12.5; side = y0 - .03
    body = curve([(.9, 1.5), (.2, 3), (.35, 5.4), (1.4, 6.1), (5, 6.5), (9, 6.75), (14, 6.2), (20, 5.95), (24.5, 5.95), (27.6, 5.55), (31, 4.35), (33.6, 2.9), (34, 1.9), (33, 1.2), (26, 1), (8, 1)]); slab(body, x, g, y0, y1, ROSSO, .95)
    cab = curve([(4.6, 6.2), (9, 7.75), (12.6, 8.75), (15.4, 9), (17.6, 8.6), (20.6, 7.1), (23, 5.7), (13, 5.4)]); slab(cab, x, g, y0 + 1.7, y1 - 1.7, ROSSO, .9)
    for pts in ([(13.3, 6.3), (13.9, 8.1), (16.6, 8.15), (18.2, 7.5), (20.9, 6.05)], [(10.2, 6.75), (11.2, 7.75), (12.7, 8.05), (12.4, 6.5)]):
        slab(pts, x, g, y0 + 1.55, y0 + 2, GLASS); tube([(x + a, y0 + 1.55, g + b) for a, b in pts + pts[:1]], .1, DARK)
    slab([(17.9, 8.55), (22.6, 5.95), (23, 5.95), (18.3, 8.75)], x, g, y0 + 2.7, y1 - 2.7, GLASS)
    for k in range(5): a = 5.9 + k * 1.15; slab([(a, 6.75 + k * .36), (a + .75, 7.05 + k * .36), (a + .75, 7.22 + k * .36), (a, 6.92 + k * .36)], x, g, y0 + 3, y1 - 3, DARK)   # 引擎盖百叶
    # 尾翼
    for y in (y0 + .5, y1 - .9): slab([(.1, 5.6), (3.6, 6.1), (3, 8.5), (2.6, 9.15), (-.5, 9.25), (-.6, 8.5)], x, g, y, y + .45, ROSSO, .12)
    slab(curve([(-.7, 8.75), (-.5, 9.3), (1.2, 9.4), (3, 9.1), (2.8, 8.8), (1, 8.85)]), x, g, y0 + .5, y1 - .5, ROSSO, .1)
    # 腰线、门缝、进气口、下裙
    tube([(x + .5, side, g + 4), (x + 9, side, g + 4.05), (x + 20, side, g + 4), (x + 32.2, side + .5, g + 3.55)], .1, DARK)
    for seam in ([(12.7, 6.1), (12.4, 4), (13.1, 1.7)], [(21.6, 5.9), (22, 4), (21.6, 1.7)]): tube([(x + a, side, g + b) for a, b in seam], .06, DARK)
    slab([(14, 2.3), (17.4, 3.1), (14, 3.65)], x, g, side - .03, y0 + .3, SHADE); slab([(9.9, 4.5), (11.6, 4.7), (11.2, 6), (10.3, 6.1)], x, g, side - .03, y0 + .4, SHADE)
    box(x + 10.2, x + 23.4, y0 - .08, y1, g + .75, g + 1.45, DARK, .15); box(x + 31.4, x + 34.2, y0 + 1, y1 - 1, g + .7, g + 1.3, DARK, .15)
    slab([(28.2, 4.6), (30.9, 3.7), (31.5, 4.35), (28.6, 5.5)], x, g, y0 + .5, y0 + 3.2, LAMP, .1); box(x + 32.9, x + 34.05, y0 + .9, y0 + 2.6, g + 2.1, g + 2.7, LEMON, .15)
    for z in (3.2, 4.7): ball(x + .3, y0 + 1.7, g + z, .4, .75, .62, HEARTLIGHT)
    box(x + 23.7, x + 24.3, y0 - .1, y0 + .1, g + 4.5, g + 5.3, LEMON, .1); tube([(x + 20.8, y0 + 1.7, g + 6.3), (x + 20.6, y0 + .7, g + 6.6)], .15, ROSSO); box(x + 19.9, x + 21, y0 + .1, y0 + 1, g + 6.25, g + 7.05, ROSSO, .25)
    def disc(px, r, a, b, m):
        vs = [(x + px + r * math.cos(k * math.pi / 24), y, g + 2.6 + r * math.sin(k * math.pi / 24)) for y in (a, b) for k in range(48)]; mesh("wheel", vs, [tuple(range(48)), tuple(range(48, 96))[::-1]] + [(k, (k + 1) % 48, 48 + (k + 1) % 48, 48 + k) for k in range(48)], m)
    for px in (6.9, 27):   # 五辐轮
        for r, a, b, m in ((3.0, y0 - .06, y0 + .5, TYRE), (2.6, y0 - .3, y0 + 1.8, TYRE), (1.95, y0 - .42, y0 - .25, CHROME), (1.72, y0 - .46, y0 - .3, DARK)): disc(px, r, a, b, m)
        for k in range(5):
            a = math.pi / 2 + k * 2 * math.pi / 5; c, d = math.cos(a), math.sin(a); p = lambda r, w, y: (x + px + r * c - w * d, y, g + 2.6 + r * d + w * c)
            mesh("spoke", [p(.2, -.42, y0 - .62), p(1.8, -.24, y0 - .5), p(1.8, .24, y0 - .5), p(.2, .42, y0 - .62)], [(0, 1, 2, 3)], CHROME)
        disc(px, .42, y0 - .72, y0 - .5, CHROME)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(60, -18, g)); o = bpy.context.object; o.scale = (60, 23, 1); o.is_shadow_catcher = True


HEARTLIGHT = mat("taillight", (190, 20, 24), .3)
render({"hills": (hills, 4), "duomo": (duomo, 4), "pisa": (pisa, 4.5), "colosseum": (colosseum, 4.5), "front": (front, 4.5), "road": (road, 0), "car": (car, 0)})
