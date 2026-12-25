"""各国共用：材质、基本形体、树、山，以及统一的灯光、机位和分层渲染。1 个单位 = 菜单里的 1px，画面 232×124，底边是分隔线。"""
import math, random, sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out, samples, only = args[0], int(args[1]) if len(args) > 1 else 96, args[2].split(",") if len(args) > 2 else None
random.seed(7)
W, H, TILT = 232, 124, math.radians(7)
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


DARK = mat("dark", (52, 55, 60), .6); GOLD = mat("gold", (222, 168, 60), .45); TYRE = mat("tyre", (30, 30, 32), .8); HUB = mat("hub", (170, 174, 180), .35, metal=.6); LAMP = mat("lamp", (250, 226, 160), .3)
LEAF = mat("leaf", (62, 112, 48), .8, .3, .4); LEAF2 = mat("leaf2", (88, 138, 60), .8, .25, .4); PINE = mat("pine", (44, 92, 56), .8, .3, .5); PINE2 = mat("pine2", (70, 118, 66), .8, .25, .5)
BARK = mat("bark", (134, 82, 58), .9, .25, .8); GRASS = mat("grass", (92, 132, 62), .95, .2, .25)
ROCK = mat("rock", (150, 160, 166), .95, .2, .09); WHITE = mat("white", (228, 230, 232), .45); GLASS = mat("glass", (46, 66, 84), .15)
ROADM = mat("road", (120, 118, 114), .95, .08, .6); KERB = mat("kerb", (178, 174, 166), .9, .1, .5)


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


def loft(x, y, outline, rows, mats, pick=None, twist=0, smooth=False):
    """把一圈轮廓（单位大小的点）按 rows 里的 (高, 半径) 一层层叠起来。pick(i, j) 选第 j 层第 i 格的材质；twist 是每层转多少弧度。"""
    mats = mats if isinstance(mats, (list, tuple)) else [mats]; n = len(outline); vs = []
    for j, (z, q) in enumerate(rows): c, d = math.cos(twist * j), math.sin(twist * j); vs += [(x + q * (a * c - b * d), y + q * (a * d + b * c), z) for a, b in outline]
    parts = [[] for _ in mats]
    for j in range(len(rows) - 1):
        for i in range(n): parts[pick(i, j) if pick else 0].append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    parts[0].append(tuple(range((len(rows) - 1) * n, len(rows) * n)))
    for fs, m in zip(parts, mats):
        if fs: mesh("loft", vs, fs, m, smooth)


def ngon(n, turn=0.0): return [(math.cos(turn + 2 * math.pi * k / n), math.sin(turn + 2 * math.pi * k / n)) for k in range(n)]


def limb(points, m):
    """粗细会变的圆管，点是 (x, y, z, 半径)，中间自动圆滑。"""
    out, c = [], len(points)
    for i in range(c - 1):
        p = [points[min(c - 1, max(0, i + k))] for k in (-1, 0, 1, 2)]
        for t in [k / 6 for k in range(6)]: out.append([.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in range(4)])
    out.append(points[-1]); ob = tube([q[:3] for q in out], 1, m); ob.data.bevel_resolution = 4
    for sp, q in zip(ob.data.splines[0].points, out): sp.radius = max(.02, q[3])
    return ob


def turn(objects, x, y, deg):
    """一组物体绕 (x, y) 的竖轴转 deg 度。"""
    from mathutils import Matrix
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation((-x, -y, 0))
    for o in objects: o.matrix_world = m @ o.matrix_world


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


def render(layers):
    """layers：图层名 → (建模函数, 抬高多少)。每层单独渲染一张。"""
    built = {}
    for name, (make, lift) in layers.items():
        if only and name not in only: continue
        before = set(bpy.data.objects); make(); built[name] = [o for o in bpy.data.objects if o not in before]
        for o in built[name]: o.location.z += lift; o["off"] = o.hide_render
    for name in built:
        for other, obs in built.items():
            for o in obs: o.hide_render = other != name or bool(o["off"])
        r.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True)
