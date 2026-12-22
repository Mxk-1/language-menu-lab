"""韩国，一次渲染所有图层。1 个单位 = 菜单里的 1px，画面 232×124，底边是分隔线。
用法：Blender -b --factory-startup -P ko.py -- 输出目录 [采样数] [图层,图层]"""
import math, random, sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out, samples, only = args[0], int(args[1]) if len(args) > 1 else 96, args[2].split(",") if len(args) > 2 else None
random.seed(7)
W, H, TILT = 232, 124, math.radians(7)
CX, CY = 183, 34
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, rough=.7, noise=0.0, scale=1.0, metal=0.0):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    lin = [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in color]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise:
        tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = 6
        co = nt.nodes.new("ShaderNodeTexCoord"); ramp = nt.nodes.new("ShaderNodeValToRGB")
        lo, hi = ramp.color_ramp.elements; lo.position, hi.position = .3, .7
        lo.color = (*[c * (1 - noise) for c in lin], 1); hi.color = (*[min(1, c * (1 + noise)) for c in lin], 1)
        nt.links.new(co.outputs["Object"], tex.inputs["Vector"]); nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


TILE = mat("tile", (62, 67, 75), .55, .22, .5); TILE_RIB = mat("rib", (112, 118, 127), .5, .15, .6)
RIDGE = mat("ridge", (212, 209, 200), .8, .06, .4); DARK = mat("dark", (52, 55, 60), .6)
RED = mat("red", (168, 48, 36), .55, .1, .5); WOOD = mat("wood", (120, 38, 30), .6)
GREEN = mat("green", (38, 128, 108), .55); TEAL = mat("teal", (60, 160, 150), .55); BLUE = mat("blue", (40, 84, 150), .55)
GOLD = mat("gold", (222, 168, 60), .45); LATTICE = mat("lattice", (66, 122, 96), .6); PAPER = mat("paper", (206, 190, 150), .9)
STONE = mat("stone", (192, 185, 172), .88, .16, .35); STONE2 = mat("stone2", (160, 153, 141), .85, .12, .5); ROOM = mat("room", (40, 24, 20), .9)


def mesh(name, verts, faces, m, smooth=False, solid=0):
    if solid:   # 厚度往下长，面必须朝上，否则会盖住瓦垄
        a, b, c = (verts[i] for i in faces[len(faces) // 2][:3])
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < 0: faces = [f[::-1] for f in faces]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if solid: mod = ob.modifiers.new("s", "SOLIDIFY"); mod.thickness = solid; mod.offset = -1
    return ob


def box(x0, x1, y0, y1, z0, z1, m, bevel=.12):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    ob = mesh("box", v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    if bevel: b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    return ob


def tube(points, r, m, flat=None):
    """沿一串点的圆管；flat=(宽, 高) 时是方脊。"""
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points): p.co = (*q, 1)
    if flat:
        w, h = flat; prof = bpy.data.curves.new("p", "CURVE"); ps = prof.splines.new("POLY"); ps.points.add(3); ps.use_cyclic_u = True
        for p, q in zip(ps.points, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))): p.co = (*q, 0, 1)
        cu.bevel_mode = "OBJECT"; cu.bevel_object = bpy.data.objects.new("p", prof); scene.collection.objects.link(cu.bevel_object); cu.bevel_object.hide_render = True
    else: cu.bevel_depth = r; cu.bevel_resolution = 2
    cu.use_fill_caps = True; cu.materials.append(m)
    ob = bpy.data.objects.new("c", cu); scene.collection.objects.link(ob); return ob


def cyl(x, y, z0, z1, r, m, n=20):
    v = [(x + r * math.cos(6.28319 * i / n), y + r * math.sin(6.28319 * i / n), z) for z in (z0, z1) for i in range(n)]
    ob = mesh("cyl", v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
    ob.data.polygons.foreach_set("use_smooth", [True] * n + [False] * 2); return ob


_balls = {}
def ball(x, y, z, sx, sy, sz, m, n=14, k=8):
    if (n, k) not in _balls:
        v = [(math.sin(math.pi * j / k) * math.cos(6.28319 * i / n), math.sin(math.pi * j / k) * math.sin(6.28319 * i / n), math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)]
        _balls[n, k] = v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)]
    v, f = _balls[n, k]; return mesh("ball", [(x + a * sx, y + b * sy, z + c * sz) for a, b, c in v], f, m, True)


class Roof:
    """歇山顶 / 下檐。v=0 在脊（或上层墙根），v=1 在檐口；屋面往里凹，四角起翘并外伸。
    gable 是歇山的山花半宽：v<vg 时正面宽度不变。"""
    def __init__(self, top, eave, z_top, z_eave, lift, vg=0.0):
        self.top, self.eave, self.zt, self.ze, self.lift, self.vg = top, eave, z_top, z_eave, lift, vg
    def half(self, v):
        s = 0 if v <= self.vg else (v - self.vg) / (1 - self.vg)
        return self.top[0] + (self.eave[0] - self.top[0]) * s, self.top[1] + (self.eave[1] - self.top[1]) * v
    def z(self, v, e):
        return self.ze + (self.zt - self.ze) * (1 - v) ** 1.45 + self.lift * abs(e) ** 3.2 * v ** 3
    def front(self, x, v, side=-1):
        w, d = self.half(v); e = max(-1, min(1, x / w)); return (CX + x, CY + side * (d + 1.1 * abs(e) ** 4 * v ** 3), self.z(v, e))
    def flank(self, y, v, side):
        w, d = self.half(v); e = max(-1, min(1, y / d)); return (CX + side * (w + 1.1 * abs(e) ** 4 * v ** 3), CY + y, self.z(v, e))
    def build(self, step=1.7):
        N, M = 48, 20
        for side in (-1, 1):
            v = [self.front((2 * i / N - 1) * self.half(j / M)[0], j / M, side) for j in range(M + 1) for i in range(N + 1)]
            f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]
            mesh("slope", v, f, TILE, True, .7)
            v = [self.flank((2 * i / N - 1) * self.half(t)[1], t, side) for j in range(M + 1) for t in [self.vg + (1 - self.vg) * j / M] for i in range(N + 1)]
            mesh("flank", v, f, TILE, True, .7)
        # 瓦垄：一条条顺着坡走，碰到斜脊为止；檐口各有一枚瓦当
        w1, d1 = self.eave
        def rib(point, limit, at):
            vs = [j / 24 for j in range(25) if limit(j / 24)]
            if len(vs) < 3: return
            pts = [point(at, t) for t in vs]; tube([(x, y, z + .18) for x, y, z in pts], .42, TILE_RIB)
            if vs[-1] == 1:
                x, y, z = pts[-1]; ball(x, y, z + .1, .5, .5, .5, DARK, 10, 6)
        n = int(w1 / step)
        for i in range(-n, n + 1): rib(lambda a, t: self.front(a, t), lambda t: abs(i * step) <= self.half(t)[0] - .3, i * step)
        n = int(d1 / step)
        for side in (-1, 1):
            for i in range(-n, n + 1): rib(lambda a, t: self.flank(a, t, side), lambda t: t >= self.vg and abs(i * step) <= self.half(t)[1] - .3, i * step)
        # 斜脊：抹白灰
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts = [self.front(sx * self.half(t)[0], t, sy) for t in [self.vg + (.96 - self.vg) * k / 16 for k in range(17)]]
                tube([(x, y, z + .7) for x, y, z in pts], .95, RIDGE); tube([(x, y, z + 1.65) for x, y, z in pts], .42, DARK)
        # 檐口下的椽子
        for i in range(-int(w1 / 1.5), int(w1 / 1.5) + 1):
            x = i * 1.5; a, b = self.front(x * .97, 1), self.front(x * .9, .62)
            tube([(a[0], a[1] + .7, a[2] - 1.05), (b[0], b[1], a[2] - .35)], .36, GREEN)


def storey(hw, hd, z0, z1, cols, doors):
    """一层：里面是暗的，外面红柱、绿格门，上头一条彩画。"""
    y = CY - hd; band = (z1 - z0) * (.26 if doors else .4)
    box(CX - hw + .6, CX + hw - .6, y + 1.4, CY + hd, z0, z1, ROOM, 0)
    xs = [CX - hw + 2 * hw * i / (cols - 1) for i in range(cols)]
    for x in xs: cyl(x, y, z0, z1, 1.05 if doors else .8, RED)
    for yy in (CY - hd / 3, CY + hd / 3):
        for s in (-1, 1): cyl(CX + s * hw, yy, z0, z1, .95, RED)
    top = z1 - band
    for a, b in zip(xs, xs[1:]):
        n = 4 if doors else 3; a, b = a + 1, b - 1; w = (b - a) / n
        for k in range(n):
            x0 = a + k * w; box(x0 + .1, x0 + w - .1, y + .55, y + 1.1, z0 + .3, top, LATTICE, .05)
            low = z0 + (top - z0) * (.32 if doors else .08); box(x0 + .38, x0 + w - .38, y + .4, y + .7, low, top - .5, PAPER, 0)
            for q in range(1, 3): xx = x0 + .38 + (w - .76) * q / 3; box(xx - .09, xx + .09, y + .28, y + .45, low, top - .5, LATTICE, 0)
            h = int((top - low) / 1.2)
            for q in range(1, h): zz = low + (top - .5 - low) * q / h; box(x0 + .38, x0 + w - .38, y + .28, y + .45, zz - .09, zz + .09, LATTICE, 0)
    # 额枋：青绿底，隔一段一块蓝、红、金
    box(CX - hw - .6, CX + hw + .6, y - .7, y + 1.2, top, top + band * .42, GREEN); box(CX - hw - .6, CX + hw + .6, y - .8, y - .5, top + band * .16, top + band * .26, GOLD, 0)
    n = int(hw * 2 / 3.1)
    for i in range(n): x = CX - hw + (i + .5) * 2 * hw / n; box(x - .5, x + .5, y - .85, y - .5, top + .1, top + band * .4, (BLUE, RED)[i % 2], 0)
    # 斗拱：三层往外挑
    n = int(hw * 2 / 2.5)
    for i in range(n + 1):
        x = CX - hw + i * 2 * hw / n
        for k, m in enumerate((TEAL, RED, GREEN)): z = top + band * (.45 + k * .19); s = .55 + k * .28; box(x - s, x + s, y - .7 - k * .95, y + 1, z, z + band * .15, m, .06)
        box(x - .22, x + .22, y - 3.3, y - 2.5, top + band * .8, top + band * .96, GOLD, .03)
    box(CX - hw - 1.4, CX + hw + 1.4, y - 2.2, CY + hd, z1 - band * .06, z1 + .2, WOOD, 0)


def terrace(hw, y0, z0, z1):
    """月台：石条砌，栏板和望柱，中间开口留台阶。"""
    box(CX - hw, CX + hw, y0, CY + (CY - y0), z0, z1, STONE, .2)
    rows = 2
    for r in range(rows):
        z = z0 + (z1 - z0) * r / rows
        for i in range(int(hw * 2 / 5) + 1):
            x = CX - hw + i * 5 + (r % 2) * 2.5
            if x < CX + hw - .3: box(x - .07, x + .07, y0 - .04, y0 + .1, z + .15, z + (z1 - z0) / rows - .1, STONE2, 0)
        box(CX - hw, CX + hw, y0 - .04, y0 + .1, z - .06, z + .08, STONE2, 0)
    box(CX - hw - .5, CX + hw + .5, y0 - .5, y0 + 1.5, z1 - .7, z1 + .1, STONE, .12)
    n = round((hw - 7) / 4.3)
    for s in (-1, 1):
        xs = [CX + s * (7 + (hw - 7.4) * i / n) for i in range(n + 1)]
        for x in xs:
            cyl(x, y0 + .5, z1, z1 + 3.1, .5, STONE, 12); ball(x, y0 + .5, z1 + 3.4, .62, .62, .62, STONE)
        a, b = min(xs), max(xs); tube([(a, y0 + .5, z1 + 2.1), (b, y0 + .5, z1 + 2.1)], .3, STONE); box(a, b, y0 + .4, y0 + .6, z1, z1 + .8, STONE2, 0)


def palace():
    terrace(46, 0, 0, 5); terrace(40, 7, 5, 10)
    for y0, z0 in ((-3.2, 0), (4, 5)):   # 台阶
        for k in range(6): box(CX - 5.6, CX + 5.6, y0 + k * .62, y0 + 4.2, z0 + k * 5 / 6, z0 + (k + 1) * 5 / 6, (STONE, STONE2)[k % 2], .05)
        for s in (-1, 1): mesh("rail", [(CX + s * 5.6 + d, y, z) for d in (0, s * .9) for y, z in ((y0 - .3, z0), (y0 + 4.2, z0), (y0 + 4.2, z0 + 5.7), (y0 - .3, z0 + .9))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], STONE)

    storey(30, 17, 10, 27, 6, True)
    Roof((24, 12.5), (41, 26), 38.5, 26.5, 3.2).build()
    storey(23.6, 12.2, 37, 46.5, 6, False)
    GABLE, PEAK = 20.5, 64.5
    top = Roof((GABLE, 0.01), (36, 22), PEAK, 46, 3.4, vg=.52); top.build()

    # 山花和正脊、垂脊
    for s in (-1, 1):
        x = CX + s * (GABLE - .9); pts = [top.front(s * GABLE, t, sy) for sy, ts in ((-1, [k / 10 * .52 for k in range(10, -1, -1)]), (1, [k / 10 * .52 for k in range(1, 11)])) for t in ts]
        mesh("gable", [(x, y, z - .3) for _, y, z in pts], [tuple(range(len(pts)))], WOOD)
        for sy in (-1, 1): tube([(a, b, c + .7) for a, b, c in [top.front(s * GABLE, k / 12 * .55, sy) for k in range(13)]], .95, RIDGE)
    sag = [(CX + (GABLE + .9) * (k / 12 - 1), CY, PEAK - .5 + 1.5 * abs(k / 12 - 1) ** 2.4) for k in range(25)]
    tube(sag, 0, RIDGE, (1.9, 2.9)); tube([(x, y, z + 3) for x, y, z in sag], .6, DARK)
    for s in (-1, 1): box(CX + s * (GABLE + .7) - 1, CX + s * (GABLE + .7) + 1, CY - .9, CY + .9, PEAK + .8, PEAK + 5.8, DARK, .5)



LEAF = mat("leaf", (62, 112, 48), .8, .3, .4); LEAF2 = mat("leaf2", (88, 138, 60), .8, .25, .4); PINE = mat("pine", (44, 92, 56), .8, .3, .5); PINE2 = mat("pine2", (70, 118, 66), .8, .25, .5)
BARK = mat("bark", (134, 82, 58), .9, .25, .8); GRASS = mat("grass", (92, 132, 62), .95, .2, .25); PINK = mat("pink", (232, 128, 172), .7, .12, 1); HEART = mat("heart", (178, 30, 78), .7)
ROCK = mat("rock", (150, 160, 166), .95, .2, .09); WHITE = mat("white", (228, 230, 232), .45); GLASS = mat("glass", (46, 66, 84), .15)
ROADM = mat("road", (120, 118, 114), .95, .08, .6); KERB = mat("kerb", (178, 174, 166), .9, .1, .5)
BUSB = mat("busblue", (28, 92, 190), .3); TYRE = mat("tyre", (30, 30, 32), .8); HUB = mat("hub", (170, 174, 180), .35, metal=.6); LAMP = mat("lamp", (250, 226, 160), .3)
SILKR = mat("silkred", (204, 44, 48), .5); SILKB = mat("silkblue", (36, 86, 176), .5)


def foliage(x, y, z, rx, ry, rz, n, size, mats):
    """一团叶子：小片散在椭球壳里，朝向随机。"""
    for m, part in zip(mats, (.62, .38)):
        vs, fs = [], []
        for _ in range(int(n * part)):
            u, a, r = random.uniform(-1, 1), random.uniform(0, 6.283), random.uniform(.72, 1.04) ; q = math.sqrt(1 - u * u)
            c = (x + rx * r * q * math.cos(a), y + ry * r * q * math.sin(a), z + rz * r * u)
            d = [random.gauss(0, 1) for _ in range(3)]; e = [random.gauss(0, 1) for _ in range(3)]
            ld = math.sqrt(sum(k * k for k in d)) or 1; d = [k / ld * size for k in d]; dot = sum(p * k for p, k in zip(e, d)) / size ** 2; e = [p - dot * k for p, k in zip(e, d)]; le = math.sqrt(sum(k * k for k in e)) or 1; e = [k / le * size * .7 for k in e]
            i = len(vs); vs += [tuple(c[k] + d[k] for k in range(3)), tuple(c[k] + e[k] for k in range(3)), tuple(c[k] - d[k] for k in range(3)), tuple(c[k] - e[k] for k in range(3))]; fs.append((i, i + 1, i + 2, i + 3))
        mesh("leaves", vs, fs, m)
    ball(x, y, z, rx * .82, ry * .82, rz * .82, mats[0], 16, 10)


def ridge(peaks, x, d):
    """山的高度：几座峰叠起来，沟壑用正弦拼的噪声。"""
    h = max(p[1] * max(0, 1 - (abs(x - p[0]) / p[2]) ** p[3]) for p in peaks)
    n = math.sin(x * .31 + d * .12) * .5 + math.sin(x * .73 - d * .21 + 1.3) * .28 + math.sin(x * 1.61 + d * .4) * .14
    return h, n


def hill(peaks, y, depth, x0, x1, m, rough):
    N, M = 220, 46; vs = []
    def at(x, t): h, n = ridge(peaks, x, t * 30); prof = math.sin(min(1, t) * math.pi / 2) ** .8; return (x, y + depth * t, h * prof + n * rough * prof * min(1, h / 20))
    for j in range(M + 1):
        for i in range(N + 1): vs.append(at(x0 + (x1 - x0) * i / N, j / M))
    mesh("hill", vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)], m, True)
    return at


def hills():
    far = hill([(207, 84, 58, 1.25), (168, 56, 46, 1.4), (240, 60, 40, 1.3)], 150, 70, 96, 262, ROCK, 2.4)
    near = hill([(127, 36, 44, 1.7), (178, 26, 50, 1.6), (232, 32, 44, 1.6)], 92, 40, 84, 262, mat("slope", (118, 142, 104), .95, .22, .12), 2)
    for f, n, lo, hi, s in ((far, 330, .05, .6, 1.5), (near, 330, .05, .97, 1.9)):
        for _ in range(n):
            x, y, z = f(random.uniform(98, 236), random.uniform(lo, hi)); k = s * random.uniform(.7, 1.25)
            if z > 3: foliage(x, y, z + k * .75, k, k, k * 1.12, 170, k * .17, (LEAF, LEAF2) if random.random() < .6 else (PINE, PINE2))


def tower():
    """南山塔，立在左边那座小山后面。"""
    x, y, b = 127, 140, 20
    for r0, r1, z0, z1, m in ((3.0, 2.0, 0, 36, WHITE), (2.2, 4.9, 36, 38.5, WHITE), (4.9, 4.9, 38.5, 40, GLASS), (5.2, 5.2, 40, 40.8, WHITE), (4.9, 4.9, 40.8, 42.6, GLASS), (5.3, 5.3, 42.6, 43.4, WHITE), (4.4, 4.4, 43.4, 45.2, GLASS), (4.7, 3.2, 45.2, 46.4, WHITE), (1.9, 1.7, 46.4, 50, WHITE), (2.3, 2.3, 50, 50.6, DARK), (1.1, .9, 50.6, 57, SILKR), (.9, .75, 57, 62, WHITE), (.7, .5, 62, 67, SILKR), (.35, .12, 67, 74, WHITE)):
        bpy.ops.mesh.primitive_cone_add(radius1=r0, radius2=r1, depth=z1 - z0, location=(x, y, b + (z0 + z1) / 2), vertices=48); o = bpy.context.object; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in o.data.polygons])
    for k in range(12): a = k * math.pi / 6; box(x + 4.95 * math.cos(a) - .12, x + 4.95 * math.cos(a) + .12, y + 4.95 * math.sin(a) - .12, y + 4.95 * math.sin(a) + .12, b + 38.5, b + 42.6, WHITE, 0)


def pine(x, y, h, lean, s=1):
    path = [(x + lean * math.sin(t * 2.3) * h * .16 + lean * t * h * .1, y, h * t) for t in [k / 14 for k in range(15)]]
    for k in range(14): tube(path[k:k + 2], (1.25 - .8 * k / 14) * s, BARK)
    for t, dx, r in ((.98, 0, 7.2), (.84, 6.5, 6), (.8, -6.6, 6.2), (.64, 8.2, 5), (.6, -8.4, 4.6)):
        px, _, pz = path[round(t * 14)]; cx = px + dx * s
        if dx: tube([(path[round(t * 14) - 2][0], y, path[round(t * 14) - 2][2]), (px + dx * s * .5, y, pz - 1.2 * s), (cx, y, pz - .5)], .42 * s, BARK)
        for ox, q in ((0, 1), (-.55, .66), (.58, .7)): foliage(cx + ox * r * s, y + random.uniform(-1.5, 1.5), pz + (1 - q) * -.8 + 1, r * q * s * .8, r * q * s * .7, 2.1 * s * (.7 + q * .3), int(1500 * q), .52 * s, (PINE, PINE2))


def hibiscus(x, y, r):
    foliage(x, y, r * .95, r, r * .8, r, 900, .5, (LEAF, LEAF2))
    for _ in range(int(r * 5)):
        a, u = random.uniform(-2.7, -.45), random.uniform(-.25, .95); q = math.sqrt(1 - u * u); c = (x + r * 1.05 * q * math.cos(a), y + r * .86 * q * math.sin(a), r * .95 + r * 1.05 * u); s = random.uniform(.75, 1)
        for k in range(5):
            b = k * 1.2566 + random.uniform(-.1, .1); ball(c[0] + .62 * s * math.cos(b), c[1] - .3, c[2] + .62 * s * math.sin(b), .56 * s, .2, .56 * s, PINK, 8, 6)
        ball(c[0], c[1] - .6, c[2], .3 * s, .3 * s, .3 * s, HEART, 8, 6)


def front():
    # 草坡，左边慢慢收低
    N = 60; prof = lambda x: 2.4 * min(1, max(0, (x - 92) / 26)) ** .7
    vs = [(92 + 150 * i / N, y, prof(92 + 150 * i / N) * k + dz) for y, k, dz in ((-6, 0, -.5), (-5.6, .6, 0), (-3, 1, 0), (8, 1, 0), (20, 1.1, 0)) for i in range(N + 1)]
    mesh("grass", vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(4) for i in range(N)], GRASS, True)
    # 宫墙：石砌，上头盖瓦
    x0, x1, y = 104, 137, 14; box(x0, x1, y, y + 3, 1, 10, STONE, .1)
    for r in range(5):
        i = x0 + (r % 2) * 1.6
        while i < x1 - 3: box(i + .12, i + 3.08, y - .22, y + .2, 2 + r * 1.55 + .1, 2 + r * 1.55 + 1.45, random.choice((STONE, STONE2, KERB)), .12); i += 3.2
    mesh("cap", [(x0 - 1, y - 2, 10.2), (x1, y - 2, 10.2), (x1, y + 1.5, 12.6), (x0 - 1, y + 1.5, 12.6), (x1, y + 5, 10.2), (x0 - 1, y + 5, 10.2)], [(0, 1, 2, 3), (3, 2, 4, 5)], TILE)
    for i in range(24): xx = x0 - .4 + i * 1.4; tube([(xx, y - 2.1, 10.35), (xx, y + 1.5, 12.75)], .34, TILE_RIB)
    tube([(x0 - 1.2, y + 1.5, 13), (x1, y + 1.5, 13)], .7, RIDGE)
    pine(131, 4, 34, 1); pine(229, 2, 27, -1, .8)
    for x, r in ((108, 3.4), (134, 4.2), (142, 3.2), (152, 2.6), (209, 2.8), (217, 3.8)): hibiscus(x, -3, r)
    for x in (99, 113, 127, 160, 168, 199, 225): foliage(x, -4, 1.9, 1.7, 1.4, 1.4, 220, .36, (LEAF, LEAF2))


def road():
    box(-6, 238, -30, -6, 1.5, 4.9, ROADM, .1); box(-6, 238, -7.4, -5, 4.6, 5.7, KERB, .15); box(-6, 238, -31, -29.6, 1.5, 5.0, KERB, .1)
    for i in range(18): x = -4 + i * 14; box(x, x + 7, -18.6, -17.4, 4.88, 4.95, WHITE, 0); 
    for i in range(41): x = -6 + i * 6; box(x - .08, x + .08, -7.46, -5, 4.7, 5.74, STONE2, 0)


def bus():
    """首尔的蓝色干线公交，往右开，车门朝着看的人。"""
    x0, x1, y0, y1, g = 38, 82, -24, -13, 4.9
    box(x0, x1, y0, y1, g + 1.5, g + 14.2, BUSB, .9); box(x0 + .8, x1 - .8, y0 + .8, y1 - .8, g + 14, g + 15.3, WHITE, .5); box(x0 + 7, x0 + 17, y0 + 2, y1 - 2, g + 15, g + 16.4, WHITE, .4)
    box(x0 + 1.5, x1 - .9, y0 - .08, y0 + .3, g + 7.2, g + 12.8, GLASS, .3); box(x1 - .4, x1 + .1, y0 + .8, y1 - .8, g + 5.5, g + 12.6, GLASS, .2)
    for x in (x0 + 7.6, x0 + 14, x0 + 27.4, x0 + 33.6): box(x - .22, x + .22, y0 - .14, y0, g + 7.2, g + 12.8, BUSB, 0)
    for a, b in ((x0 + 20.4, x0 + 25.6), (x1 - 6.2, x1 - 1.6)):   # 车门
        box(a, b, y0 - .16, y0 + .2, g + 2, g + 12.9, WHITE, .15); m = (a + b) / 2
        for p, q in ((a + .35, m - .15), (m + .15, b - .35)): box(p, q, y0 - .24, y0, g + 3, g + 12.4, GLASS, .1)
    box(x0 + .9, x1 - .9, y0 - .1, y0 + .2, g + 5.9, g + 6.4, WHITE, 0); box(x0 + 1.4, x0 + 13, y0 - .12, y0 + .2, g + 13.05, g + 13.9, LAMP, .05); box(x1 - .3, x1 + .12, y0 + 2, y1 - 2, g + 12.8, g + 13.9, LAMP, .05)
    for x in (x0 + 9, x1 - 10.4):
        bpy.ops.mesh.primitive_cylinder_add(radius=2.75, depth=.5, location=(x, y0 + .1, g + 2.3), rotation=(math.pi / 2, 0, 0), vertices=40); bpy.context.object.data.materials.append(DARK)
        for r, d, y, m in ((2.3, 2, y0 + .6, TYRE), (1.3, .3, y0 - .45, HUB), (.45, .3, y0 - .6, DARK)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=(x, y, g + 2.3), rotation=(math.pi / 2, 0, 0), vertices=36); bpy.context.object.data.materials.append(m)
    box(x1 - .2, x1 + .3, y0 + .8, y0 + 2.4, g + 3.2, g + 4.4, LAMP, .1); tube([(x1 - .6, y0 + .4, g + 12.6), (x1 + 1.2, y0 - .4, g + 12), (x1 + 1.3, y0 - .4, g + 10.4)], .22, DARK); box(x1 + .9, x1 + 1.7, y0 - .9, y0 + .1, g + 8.6, g + 10.6, DARK, .15)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(60, -18, g)); o = bpy.context.object; o.scale = (76, 23, 1); o.is_shadow_catcher = True


def lantern(x, z, r):
    """青纱灯笼：上红下蓝。"""
    def turned(rows, m):
        n = 48; vs = [(x + q * (1 + .035 * math.cos(12 * a)) * math.cos(a), q * (1 + .035 * math.cos(12 * a)) * math.sin(a), z + h) for h, q in rows for a in [k * 2 * math.pi / n for k in range(n)]]
        mesh("silk", vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)], m, True)
    shape = lambda t: r * (.62 + .38 * math.sin(math.pi * t) ** .7); half = r * 1.35
    turned([(half * (k / 10), shape(.5 + k / 20)) for k in range(11)], SILKR); turned([(-half * (k / 10), shape(.5 - k / 20)) for k in range(11)], SILKB)
    for s in (-1, 1): cyl(x, 0, z + s * half - .25, z + s * half + .25, r * .68, GOLD, 32)
    tube([(x, 0, z + half), (x, 0, z + half + r * .9)], .13, GOLD); tube([(x, 0, z - half), (x, 0, z - half - r * .5)], .13, GOLD); cyl(x, 0, z - half - r * 1.5, z - half - r * .5, r * .13, SILKR, 12)


LAYERS = {"hills": (hills, 4), "tower": (tower, 4), "palace": (palace, 4.5), "front": (front, 4.5), "road": (road, 0), "bus": (bus, 0),
          "lantern0": (lambda: lantern(108, 92, 4.6), 0), "lantern1": (lambda: lantern(153, 107, 3.6), 0), "lantern2": (lambda: lantern(225, 104, 3.2), 0)}

# 灯光、机位：正面、略俯视，和原来的几个国家一致
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.5; sun.data.angle = math.radians(5); sun.data.color = (1, .95, .87)
sun.rotation_euler = (math.radians(50), 0, math.radians(-50)); scene.collection.objects.link(sun)
world = bpy.data.worlds.new("w"); scene.world = world
if not world.node_tree: world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.86, .92, 1, 1); bg.inputs[1].default_value = .55
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = W; cam.data.clip_end = 2000; cam.rotation_euler = (math.pi / 2 - TILT, 0, 0)
up = H / 2; cam.location = (W / 2, -500 * math.cos(TILT) + up * math.sin(TILT), 500 * math.sin(TILT) + up * math.cos(TILT))

scene.render.engine = "CYCLES"; scene.cycles.samples = samples; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 5
prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "METAL"; prefs.get_devices()
for d in prefs.devices: d.use = d.type == "METAL"
scene.cycles.device = "GPU"
r = scene.render; r.resolution_x, r.resolution_y = 1624, 868; r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; 
scene.view_settings.view_transform = "Standard"

built = {}
for name, (make, lift) in LAYERS.items():
    if only and name not in only: continue
    before = set(bpy.data.objects); make(); built[name] = [o for o in bpy.data.objects if o not in before]
    for o in built[name]: o.location.z += lift; o["off"] = o.hide_render
for name in built:
    for other, obs in built.items():
        for o in obs: o.hide_render = other != name or bool(o["off"])
    r.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True)
