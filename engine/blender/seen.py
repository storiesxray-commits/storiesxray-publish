"""xr063 'They saw your message. They didn't reply.' (uncertainty and stress, de Berker 2016). Blender-first, real animation.
Units: 1 = 10 cm for the phone world (phone 0.74 x 1.52), table props share it. Motif: a coin that never lands = 50-50.
  bed      - a phone on a rumpled duvet at night, the only light; 'Seen'; typing dots that appear and give up
  writer   - a typewriter hammering on its own in the dark: the endings the brain writes
  letters  - a stamped NO, finished and still, next to a sealed envelope that will not stop trembling
  lab      - the experiment: a certain shock (steady red lamp) and a 50-50 (spinning coin), a stress needle for each
  glass    - macro of the phone: the coin spinning on the word Seen; the pages; at last the blank bubble
"""
import bpy, math, random, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb
from xrb import mat, empty, tube
from crossing import M, box, sphere, cyl, torus, rod, mesh, join, loft, link, kf, ease, ss, MINT
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
F5, F7 = (ROOT + f"/assets/fonts/SpaceGrotesk-{w}.ttf" for w in (500, 700))

def text(s, loc, size, m, font=F7, rot=(0, 0, 0), align="CENTER", ext=0.0, name="txt"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = ext
    cu.font = bpy.data.fonts.load(font, check_existing=True); cu.materials.append(m); o = link(bpy.data.objects.new(name, cu)); o.location = loc; o.rotation_euler = rot; return o

def glow(name, col, es): return mat(name, tuple(c * .2 for c in col), .5, emit=col, es=es)

def slab(name, w, h, r, z0, z1, m, loc=(0, 0, 0)):
    """rounded rectangle prism (phone body, chat bubbles)"""
    P = []; n = 10
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    N = len(P); V = [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P]; F = [tuple(range(N))[::-1], tuple(range(N, 2*N))] + [(i, (i+1) % N, N + (i+1) % N, N + i) for i in range(N)]
    o = mesh(name, V, F, [m]); o.location = loc; return o

def scrm(es):
    m = glow("scr", (.006, .010, .020), 1.0 * es); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.001, .001, .002, 1); b.inputs["Specular IOR Level"].default_value = .55; b.inputs["Roughness"].default_value = .07; return m

def phone(msg="I miss you.", seen="Seen 11:42 PM", es=1.0):
    """returns (root, dots): chat screen built from real geometry so it stays razor sharp in macro"""
    root = empty("phone"); K = []
    fr = mat("phframe", (.05, .052, .058), .25, metal=1.0); K.append(slab("body", .76, 1.56, .115, 0, .08, fr)); K[-1].modifiers.new("b", "BEVEL").width = .012
    K.append(slab("glassb", .735, 1.535, .105, .0801, .0815, mat("phblack", (.004, .004, .005), .06, coat=1)))
    K.append(slab("screen", .70, 1.50, .09, .0816, .0820, scrm(es)))
    wh = glow("uiw", (.92, .95, 1.0), 1.5 * es); gy = glow("uig", (.42, .48, .56), .9 * es); z = .0832
    K.append(cyl("ava", (-.235, .60, .0826), .058, .0012, glow("uia", (.85, .45, .30), .9 * es))); K.append(text("A", (-.235, .60, z + .0008), .062, wh))
    K.append(text("Alex", (-.15, .620, z), .070, wh, align="LEFT")); K.append(text("active now", (-.15, .556, z), .044, gy, F5, align="LEFT")); K.append(slab("rule", .66, .004, .0018, .0822, .0826, gy, (0, .515, 0)))
    K.append(slab("bubO", .36, .10, .046, .0822, .0828, glow("uib", (.085, .11, .16), 1.0 * es), (-.13, .36, 0))); K.append(text("home safe?", (-.13, .36, z), .050, wh, F5))
    K.append(slab("bubI", .22, .10, .046, .0822, .0828, glow("uic", (.012, .115, .62), 1.25 * es), (.20, .225, 0))); K.append(text("yes :)", (.20, .225, z), .050, wh, F5))
    K.append(slab("bubM", .47, .15, .066, .0822, .0828, bpy.data.materials["uic"], (.08, .03, 0))); K.append(text(msg, (.08, .03, z), .077, wh, F7))
    sn = text(seen, (.305, -.098, z), .060, glow("uis", (.92, .95, 1.0), 1.5 * es), F7, align="RIGHT", name="seen"); K.append(sn)
    K.append(slab("field", .60, .095, .045, .0822, .0827, glow("uif", (.055, .07, .10), 1.0 * es), (0, -.64, 0))); K.append(text("Message", (-.25, -.64, z), .042, gy, F5, align="LEFT"))
    D = [slab("bubT", .20, .10, .046, .0822, .0828, bpy.data.materials["uib"], (-.21, -.235, 0))] + [cyl("dot", (-.26 + k * .05, -.235, .0832), .013, .001, wh) for k in range(3)]
    UI.extend(K[3:] + D)
    for o in K + D: o.parent = root
    return root, D

def dots(D, n, fps, on, off):
    """typing indicator: swells in, the three dots bounce in turn, gives up"""
    base = [o.location.copy() for o in D]
    for f in range(0, n + 2):
        t = (f - 1) / fps; a = ss(on, on + .22, t) * (1 - ss(off, off + .22, t)); a = max(a, .0001)
        for k, o in enumerate(D): b = base[k]; kf(o, f, scale=(a, a, 1), location=(b.x, b.y + (.014 * max(0, math.sin((t - k * .16) * 7.5)) if k else 0), b.z if a > .01 else -.2))

def baked(name, m, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), thick=0.0):
    """cloth solved once by cloth_bake.py (real folds), loaded as a static mesh"""
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", name + ".npz")); me = bpy.data.meshes.new(name); V = d["v"].copy()
    if name == "bed": u = np.clip((np.hypot(V[:, 0] / .75, V[:, 1] / 1.2) - 1) / .55, 0, 1); V[:, 2] *= 1 + 2.0 * u * u * (3 - 2 * u)      # deeper folds away from the phone
    me.from_pydata(V.tolist(), [], d["f"].tolist()); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.scale = scale; o.rotation_euler = rot
    
    if name == "bed": sm_ = o.modifiers.new("sm", "SMOOTH"); sm_.factor = .5; sm_.iterations = 3       # cotton, not foil
    md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = 1; return o, V

UI_OCCLUDERS = ("body", "glassb", "screen", "coin", "sl")
UI = []      # phone chat and slip texts: rendered in a separate full-resolution pass (anim.py XRB_PASS=ui), never through the denoiser
SHEET = None
def sheet_z(x, y, r=.05):
    """highest fold under a point (props rest on the cloth, never float)"""
    d = np.hypot(SHEET[:, 0] - x, SHEET[:, 1] - y); return float(SHEET[d < r, 2].max())
PZ = 0.0   # height of the phone on the sheet, set by bedroom()

def revolve_(name, prof, m, seg=64):
    """lathe a (radius, z) profile"""
    V, F, N = [], [], len(prof)
    for i in range(seg): a = 2 * math.pi * i / seg; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        for j in range(N - 1): F.append((i * N + j, ((i + 1) % seg) * N + j, ((i + 1) % seg) * N + j + 1, i * N + j + 1))
    return mesh(name, V, F, [m], sm=True)

def crumple(loc, r):
    """a paper ball: sharp facets and creases from nested cell noise"""
    from mathutils import noise
    o = sphere("crumple", loc, 1.0, M("crump", (.74, .70, .60), .9), seg=72); sd = Vector((loc[0] * 3.1, loc[1] * 2.3, loc[0] + loc[1]))
    for v in o.data.vertices:
        q = v.co + sd; k = 0
        for f, a in ((1.3, .34), (2.7, .13)): d = noise.voronoi(q * f)[0]; k += a * min(1.0, (d[1] - d[0]) * 1.6)
        v.co *= (.70 + .62 * k)
    for p in o.data.polygons: p.use_smooth = False
    o.scale = (r, r, r * .88); return o

def cam_path(cam, tgt, n, fps, A, B, t0=-.6, t1=None, focus=None):
    """one continuous eased move A -> B; A, B = (camera, target)"""
    t1 = t1 if t1 else n / fps + .8
    for f in range(0, n + 2): u = ease(((f - 1) / fps - t0) / (t1 - t0)); kf(cam, f, location=Vector(A[0]).lerp(Vector(B[0]), u)); kf(tgt, f, location=Vector(A[1]).lerp(Vector(B[1]), u))

def bedroom():
    global SHEET, PZ
    xrb.world((.004, .007, .016), 1.0); cl = xrb.fabric("sheet", (.24, .27, .34), 150, .03, .35); _, SHEET = baked("bed", cl)
    f = SHEET[(abs(SHEET[:, 0]) < .34) & (abs(SHEET[:, 1]) < .72), 2]; PZ = float(np.percentile(f, 60)) - .012
    pw = xrb.fabric("pcase", (.42, .45, .52), 170, .03, .35)
    baked("pillow", pw, (-1.45, 4.35, .22), (1.15, 1.1, 1.75), (math.radians(16), math.radians(3), math.radians(5))); baked("pillow", pw, (1.75, 4.5, .20), (1.15, 1.1, 1.75), (math.radians(20), math.radians(-4), math.radians(-7)))
    # room behind: headboard, bedside table with a lamp that is off, window with the city out of focus
    wd = xrb.wood_grain("wood", (.10, .05, .025), (.17, .09, .045), 1.0, .35, .3); hb = xrb.fabric("hbf", (.10, .085, .10), 120, .05, .5)
    for k in range(-3, 4): box("head", (k * 1.72, 6.35, .95), (1.70, .55, 2.3), hb, .16)
    box("wall", (0, 9, 6), (40, .3, 24), mat("wallr", (.045, .055, .085), .85, bump=.05, bscale=3), 0); box("matt", (0, 0, -.62), (8.0, 11, 1.2), cl, .1)
    box("pane", (-.6, 8.75, 5.4), (8.4, .05, 8.2), glow("pane", (.03, .055, .12), .38), 0)
    rg = random.Random(8); cols = [(1, .45, .14), (1, .62, .28), (.35, .6, 1), (1, .16, .09), (1, .55, .2)]
    for k in range(120): sphere("bk", (rg.uniform(-4.7, 3.5), 8.6 - rg.random() * .15, 1.4 + 5.2 * rg.random() ** 1.7), rg.uniform(.030, .085), glow(f"bk{k}", rg.choice(cols), rg.uniform(1.5, 6)), seg=12)
    for x in (-4.8, -.6, 3.6): box("wf", (x, 8.4, 5.4), (.16, .2, 8.4), wd, .02)
    box("sill", (-.6, 8.4, 1.3), (8.8, .5, .25), wd, .03); xrb.area((-6, 6.0, 5.2), (math.radians(62), 0, math.radians(-132)), 190, (.32, .48, 1.0), 4.5, name="moon").visible_glossy = False

def phone_lights():
    """the phone is the key light: it washes the folds next to it and dies out"""
    xrb.area((0, -.1, PZ + .50), (0, 0, 0), 3.4, (.55, .74, 1.0), .7, "RECTANGLE", 1.4, "spill").rotation_euler = (math.pi, 0, 0)
    xrb.area((0, 0, PZ + 1.15), (0, 0, 0), 8.5, (.42, .64, 1.0), .8, "RECTANGLE", 1.5, "pool").visible_glossy = False      # falls off within a phone's length

def anim_bed(fps, n):
    """0-6.2: the message, Seen, the dots that come and go; the camera sinks toward the screen"""
    bedroom(); p, D = phone(es=1.0); dots(D, n, fps, .55, 2.35); p.location = (0, 0, PZ); p.rotation_euler = (0, 0, math.radians(-7)); phone_lights()
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=36, fstop=None); cam.data.dof.use_dof = True; cam.data.dof.focus_object = bpy.data.objects["seen"]; cam.data.dof.aperture_fstop = .62
    cam_path(cam, tgt, n, fps, ((.62, -1.80, 1.46), (-.03, .24, .16)), ((-.16, -.80, 1.52), (.06, .04, .06)), t0=-2.0, t1=n / fps + 1.4); return dict(exposure=.75, bounces=4)

# ------------------------------------------------------------------ the typewriter
LINES = ["they hate me", "I ruined it", "they laughed", "it's over"]
def page_y(z): return 1.10 + .30 * max(0, (z - 1.90) / 5.07) ** 1.5 - .012       # letters lie on the sheet
def typewriter():
    bd = mat("twb", (.018, .035, .040), .28, coat=.8, bump=.05, bscale=60); ch = M("chrome2", (.75, .76, .78), .15, metal=1.0); bk = mat("twk", (.01, .01, .011), .4); G = empty("tw")
    prof = [(-2.05, .05), (-2.05, .36), (-1.75, .50), (-.42, .98), (-.30, 1.30), (.15, 1.50), (.62, 1.46), (.70, 1.22), (1.45, 1.22), (1.75, .95), (1.80, .05)]; N = len(prof)
    V = [(x, y, z) for x in (-2.15, 2.15) for y, z in prof]; F = [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)]
    sh_ = mesh("shell", V, F, [bd]); bv = sh_.modifiers.new("b", "BEVEL"); bv.width = .10; bv.segments = 5; bv.limit_method = "ANGLE"; bv.angle_limit = .35
    for p_ in sh_.data.polygons: p_.use_smooth = True
    # the basket: a fan of type bars around the printing point; one of them flies up with every letter
    box("well", (0, .30, 1.47), (1.9, .62, .05), mat("wellm", (.004, .004, .005), .6), .02, rot=(math.radians(8), 0, 0)); steel = mat("steelb", (.42, .43, .45), .32, metal=1.0); fan = []
    for k in range(27):
        a = math.radians(200 + 140 * k / 26); q = Vector((.86 * math.cos(a), .62 + .56 * math.sin(a), 1.53)); e = Vector((.40 * math.cos(a), .66 + .22 * math.sin(a), 1.60)); fan += [rod("tb", q, e, .012, steel, 6), box("slug", e, (.045, .07, .06), steel, .008, rot=(0, 0, a))]
    join(fan, "fan"); guide = join([box("g1", (s * .15, .90, 1.99), (.035, .03, .22), steel, .008) for s in (-1, 1)] + [box("g2", (0, .90, 1.885), (.34, .03, .03), steel, .008)], "guide"); rib = box("ribbon", (0, .93, 1.95), (.62, .012, .08), mat("rib", (.012, .010, .012), .8), 0)
    keys = []
    for r, (y, z, cnt) in enumerate(((-1.70, .60, 9), (-1.36, .73, 10), (-1.02, .86, 10), (-.68, .99, 9))):
        for c in range(cnt):
            x = (c - (cnt - 1) / 2) * .36 + (.09 if r % 2 else 0); kr = empty("k", (x, y, z)); cap = cyl("cap", (0, 0, .10), .125, .05, bk, verts=32); rim = torus("rim", (0, 0, .10), .13, .014, ch, seg=32, ms=8); st = rod("stem", (0, 0, .08), (0, .10, -.30), .02, ch, 8); tx = text(("ZXCVBNM,.", "ASDFGHJKL;", "QWERTYUIOP", "234567890")[r][c], (0, 0, .127), .12, M("ink", (.75, .73, .66), .6))
            for o in (cap, rim, st, tx): o.parent = kr
            keys.append(kr)
    bar = box("space", (0, -1.95, .50), (1.9, .16, .07), bk, .03)
    carr = empty("carr"); roll_ = cyl("platen", (0, 1.05, 1.62), .27, 4.4, mat("rub2", (.015, .015, .016), .7), rot=(0, math.pi / 2, 0)); 
    for s in (-1, 1): k = cyl("knob", (s * 2.38, 1.05, 1.62), .24, .26, bk, rot=(0, math.pi / 2, 0)); k.parent = carr
    lv = tube("lever", [(-2.2, .95, 1.75), (-2.5, .6, 1.95), (-2.75, .3, 2.0)], .035, ch); rail = box("rail", (0, 1.3, 1.45), (4.5, .12, .16), ch, .02)
    pp = mat("paper", (.80, .77, .68), .85, bump=.03, bscale=20); V, F = [], []; m_ = 26
    for i in range(m_ + 1):
        u = i / m_; a = math.radians(-60 + 150 * min(1, u / .22)); 
        y, z = (1.05 - .285 * math.cos(math.radians(100 * u / .22)) , 1.62 + .285 * math.sin(math.radians(100 * u / .22))) if u < .22 else (1.05 + .05 + .30 * ((u - .22) / .78) ** 1.5, 1.62 + .28 + (u - .22) * 6.5)
        V += [(-1.28, y, z), (1.28, y, z)]
    for i in range(m_): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    sh = mesh("page", V, F, [pp], sm=True)
    for o in (roll_, lv, rail, sh): o.parent = carr
    return keys, carr, bar, steel

def anim_writer(fps, n):
    """6.2-11.45: it types on its own; every line is a worse ending"""
    xrb.world((.002, .003, .006), 1.0); box("desk", (0, 0, -.1), (30, 20, .2), xrb.wood_grain("deskw", (.06, .03, .016), (.13, .07, .035), .8, .3, .5), 0)
    keys, carr, bar, steel = typewriter(); ink = mat("inkr", (.02, .018, .018), .8); T0, rate = .12, 12.5; q = 0; W = []; ev = []
    for li, s in enumerate(LINES):
        t0 = T0 + sum(len(x) for x in LINES[:li]) / rate + li * .27; tx = text("", (0, 0, 0), .30, ink, F5, name=f"line{li}")
        for k in range(len(s)): ev.append((t0 + k / rate, li, k))
        W.append((t0, s))
    # each typed letter is its own object that switches on under the hammer; the sheet climbs one line per ending
    L = []; pitch = .166
    for t, li, k in ev:
        s = LINES[li]
        if s[k] == " ": continue
        o = text(s[k], ((k - (len(s) - 1) / 2) * pitch, 1.0, 2.12), .28, ink, F5, rot=(math.pi / 2 - .05, 0, 0), name="ch"); o.parent = carr; o.visible_shadow = False; L.append((o, t, li, k))
    adv = lambda t, li: sum(ss(W[j][0] + len(W[j][1]) / rate + .02, W[j + 1][0] - .02, t) for j in range(li, len(W) - 1)) if li < len(W) - 1 else 0
    xs = []
    for f in range(0, n + 2):
        t = (f - 1) / fps; li = max([j for j in range(len(W)) if t >= W[j][0] - .2] or [0]); s = LINES[li]; k = (t - W[li][0]) * rate; k = max(0, min(len(s), k)); x = -((k - (len(s) - 1) / 2) * pitch)
        if li > 0: b = ss(W[li][0] - .24, W[li][0] - .02, t); x0 = -((len(LINES[li-1]) - (len(LINES[li-1]) - 1) / 2) * pitch); x = x0 + (((len(s) - 1) / 2) * pitch - x0) * b if t < W[li][0] else x
        xs.append(x); kf(carr, f, location=(x, 0, 0))
        for o, to, l2, kk in L: a = adv(t, l2); on = t >= to; kf(o, f, location=((kk - (len(LINES[l2]) - 1) / 2) * pitch, page_y(2.12 + .42 * a), 2.12 + .42 * a)); o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
    hs = []
    for q in range(5):      # five type bars take turns; each swings from the basket to the paper and falls back
        a = math.radians(232 + 19 * q); e = empty("ham", (.62 * math.cos(a), .66 + .40 * math.sin(a), 1.56)); hs.append((e, a))
        for o in (rod("hb", (0, 0, 0), (0, 0, .62), .014, steel, 8), box("hs", (0, .02, .62), (.07, .07, .11), steel, .01)): o.parent = e
    for f in range(0, n + 2):
        t = (f - 1) / fps
        for q, (e, a) in enumerate(hs):
            d = max([math.exp(-((t - h) / .040) ** 2) for i, (h, li, k) in enumerate(ev) if i % 5 == q and LINES[li][k] != " "] or [0])
            tip = Vector((0, .955, 2.12)) - e.location; flat = Vector((-.55 * math.cos(a), -.30 * math.sin(a), .10)); v = flat.normalized().lerp(tip.normalized(), d); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = v.to_track_quat("Z", "Y"); e.keyframe_insert("rotation_quaternion", frame=f); kf(e, f, scale=(1, 1, tip.length / .64 if d > .02 else .8))
    # around it: crumpled drafts, a desk lamp, a window at night
    for (x, y, r) in ((-2.9, -2.5, .42), (2.95, -2.7, .36), (3.3, -1.2, .46), (-3.3, -.6, .40), (-3.0, 1.7, .5), (3.4, 1.9, .5), (1.9, -3.4, .33), (-1.7, -3.5, .30)): crumple((x, y, r * .74), r)
    lm = mat("lampsh", (.02, .10, .08), .3, coat=.6); brass = mat("brass", (.55, .36, .12), .3, metal=1.0)
    cyl("lbase", (-3.5, 3.6, .08), .75, .16, brass); tube("larm", [(-3.5, 3.6, .1), (-3.6, 3.7, 2.6), (-3.2, 3.4, 4.4), (-2.6, 3.0, 4.75)], .06, brass); sh2 = cyl("lshade", (-2.4, 2.9, 4.55), .62, .55, lm, rot=(math.radians(20), math.radians(-14), 0)); sphere("bulb", (-2.36, 2.8, 4.26), .26, glow("bulbm", (1.0, .66, .30), 3.0)); xrb.point((-2.3, 2.7, 3.9), 45, (1.0, .66, .32), .25, "bulbl")
    box("wallw", (0, 9.0, 6), (40, .3, 16), mat("wallwm", (.030, .034, .042), .9, bump=.06, bscale=2), 0); box("panew", (1.6, 8.8, 6.0), (6.4, .05, 7.0), glow("panewm", (.03, .055, .12), .45), 0)
    for x in (-1.6, 1.6, 4.8): box("fw", (x, 8.7, 6.0), (.18, .1, 7.2), mat("fwm%d" % x, (.03, .02, .015), .5), .02)
    rb = random.Random(3)
    for k in range(60): sphere("bk", (rb.uniform(-1.4, 4.6), 8.62, 2.7 + 5 * rb.random() ** 1.6), rb.uniform(.035, .08), glow(f"bw{k}", rb.choice([(1, .45, .14), (1, .62, .28), (.35, .6, 1), (1, .16, .09)]), rb.uniform(1.5, 5)), seg=10)
    for k in range(9): box("book", (-6.0 + k * .33 + .0 * k, 6.4, 1.1 + .12 * (k % 3)), (.28, 1.5, 2.2 + .24 * (k % 3)), mat(f"bkc{k}", [(.12, .03, .025), (.03, .06, .09), (.10, .08, .04)][k % 3], .7), .03)
    rg = random.Random(4); hit = {}
    for t, li, k in ev: hit.setdefault(rg.randrange(len(keys)) if LINES[li][k] != " " else -1, []).append(t)
    for i, K in list(enumerate(keys)) + [(-1, bar)]:
        z = K.location.z
        for f in range(0, n + 2): t = (f - 1) / fps; d = max([math.exp(-((t - h) / .035) ** 2) for h in hit.get(i, [])] or [0]); kf(K, f, location=(K.location.x, K.location.y, z - .11 * d))
    xrb.spot((-2.6, -1.0, 6.4), (math.radians(14), math.radians(-24), 0), 1500, (1.0, .78, .50), 62, .8, .4, "desk lamp"); xrb.area((5, 3.5, 3.5), (math.radians(70), 0, math.radians(120)), 120, (.35, .55, 1.0), 3, name="cool"); xrb.area((0, -6, 5), (math.radians(50), 0, 0), 60, (1, .85, .7), 4, name="fill")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=34, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, .95, 2.2)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .7
    CX = [0.0] * (n + 2)
    for f in range(0, n + 2):      # the camera follows the carriage slowly, so a whole line is always in frame
        CX[f] = sum(bpy.data.objects["carr"].animation_data.action and xs[min(n + 1, max(0, f + d))] * math.exp(-(d / 32) ** 2) for d in range(-90, 91)) / sum(math.exp(-(d / 32) ** 2) for d in range(-90, 91))
    A, B = ((2.0, -7.9, 5.1), (0, .1, 2.0)), ((-.25, -5.5, 4.5), (0, .85, 2.62))
    for f in range(0, n + 2):
        u = ease(((f - 1) / fps + .6) / (n / fps + 1.4)); c = Vector(A[0]).lerp(Vector(B[0]), u); g = Vector(A[1]).lerp(Vector(B[1]), u); kf(cam, f, location=(c.x + .55 * CX[f], c.y, c.z)); kf(tgt, f, location=(g.x + .72 * CX[f], g.y, g.z))
    return dict(exposure=.35, bounces=4)

# ------------------------------------------------------------------ NO vs the sealed envelope
def anim_letters(fps, n):
    """11.45-18.1: the stamp takes ink and gives a clear NO that lies still; the sealed one trembles and glows from inside"""
    xrb.world((.002, .004, .008), 1); dw = xrb.wood_grain("deskL", (.045, .022, .012), (.085, .045, .022), .35, .62, 0); box("table", (0, 0, -.1), (40, 40, .2), dw, 0)
    pp = mat("paperL", (.74, .71, .63), .85, bump=.10, bscale=22); fl = mat("paperF", (.66, .63, .55), .85, bump=.10, bscale=22)
    A = empty("A"); K = [slab("card", 2.1, 1.42, .03, .0, .022, pp)]; tx = text("NO", (0, 0, .0245), 1.0, M("redink", (.42, .012, .012), .75)); K.append(tx)
    for o in K: o.parent = A
    rn = bpy.data.materials["redink"].node_tree; ns_ = rn.nodes.new("ShaderNodeTexNoise"); ns_.inputs["Scale"].default_value = 26; ns_.inputs["Detail"].default_value = 5; rp = rn.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .24; rp.color_ramp.elements[1].position = .40
    rp.color_ramp.elements[0].color = (.60, .20, .16, 1); rp.color_ramp.elements[1].color = (.40, .010, .010, 1); rn.links.new(ns_.outputs["Fac"], rp.inputs["Fac"]); rn.links.new(rp.outputs["Color"], rn.nodes["Principled BSDF"].inputs["Base Color"])      # real ink: not quite even
    CA = Vector((-.28, -1.45, 0)); A.location = CA; A.rotation_euler = (0, 0, math.radians(8))
    # the envelope: thin paper, a flap, light leaking out of its seams
    B = empty("B"); em = mat("insideglow", (.5, .35, .15), .5, emit=(1.0, .50, .14), es=5); Q = [slab("env", 2.3, 1.5, .02, .0, .05, pp), slab("gl", 2.2, 1.4, .02, .051, .053, em)]
    V = [(-1.13, .74, .062), (1.13, .74, .062), (.10, -.15, .098), (-.10, -.15, .098)]; Q.append(mesh("flap", V + [(x, y, z + .010) for x, y, z in V], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [fl]))
    for sx in (-1, 1): Q.append(mesh("side", [(sx * 1.13, .70, .056), (sx * 1.13, -.74, .056), (sx * .04, -.10, .072)], [(0, 1, 2) if sx > 0 else (0, 2, 1)], [pp]))
    Q.append(mesh("bot", [(-1.13, -.745, .060), (1.13, -.745, .060), (0, .02, .082)], [(0, 1, 2)], [fl])); wx = mat("wax", (.30, .012, .018), .32, coat=.7, bump=.15, bscale=9)
    seal = sphere("seal", (0, -.12, .105), .25, wx, (1, 1, .22), 64); Q.append(seal)
    for v in seal.data.vertices: a = math.atan2(v.co.y, v.co.x); v.co *= 1 + .07 * math.sin(a * 3 + 1) + .05 * math.sin(a * 5) + .02 * math.sin(a * 9)
    Q += [torus("sealr", (0, -.12, .150), .165, .018, wx), text("?", (0, -.12, .172), .27, mat("waxd", (.55, .05, .05), .3, coat=.7), ext=.012)]
    for o in Q: o.parent = B
    # the stamp: ink pad (11.6-12.7 s), then the card on 'no' (14.0 s), then it is laid down out of frame
    st = empty("stamp"); hw = xrb.wood_grain("hand", (.20, .085, .035), (.27, .125, .055), .8, .28, .7); rub = mat("rubred", (.32, .015, .015), .55)
    prof = [(.0, 0), (.30, .0), (.30, .06), (.17, .16), (.13, .34), (.15, .60), (.27, .86), (.31, 1.06), (.27, 1.24), (.14, 1.35), (.0, 1.38)]; from_roul = revolve_("handle", prof, hw); from_roul.location = (0, 0, .50); ss_ = from_roul.modifiers.new("s", "SUBSURF"); ss_.levels = ss_.render_levels = 2
    S = [from_roul, box("blk", (0, 0, .32), (1.55, .90, .36), hw, .05), cyl("ferr", (0, 0, .53), .32, .07, mat("brassL", (.55, .36, .12), .28, metal=1.0)), box("rubr", (0, 0, .10), (1.48, .82, .10), M("rubk", (.05, .012, .012), .7), .01)]
    for d_ in (tn := text("NO", (0, 0, .025), 1.0, rub, ext=.024, rot=(0, math.pi, 0)),): S.append(d_)
    for o in S: o.parent = st
    PD = Vector((2.05, -2.62, 0)); tin = mat("tin", (.03, .035, .04), .35, metal=.6); box("padb", PD + Vector((0, 0, .07)), (2.1, 1.35, .14), tin, .05, rot=(0, 0, math.radians(-10))); box("pad", PD + Vector((0, 0, .145)), (1.85, 1.12, .05), mat("padm", (.20, .008, .010), .8, bump=.3, bscale=60), .02, rot=(0, 0, math.radians(-10)))
    HIT = 2.76; pl = xrb.point((.35, 1.30, .55), 6, (1, .50, .16), .3, "pulse")
    def stamp_at(t):
        a, b = ss(.55, .85, t), ss(.98, 1.42, t); mv, dn = ss(1.10, 2.16, t), ss(HIT - .30, HIT, t); up, aw = ss(HIT + .32, HIT + 1.0, t), ss(HIT + .50, HIT + 1.75, t)
        ink = Vector((PD.x, PD.y, .17)); hov = 1.15 * (1 - a) + 1.15 * b; p = ink + Vector((0, 0, hov)); q = CA + Vector((0, 0, .024 + 1.32 * (1 - dn) + .10 * ss(HIT - .42, HIT - .28, t) * (1 - dn)))
        r = p.lerp(q, mv); r.z += .35 * math.sin(math.pi * mv); r.z += 1.25 * up; return r + Vector((3.9 * aw, -1.5 * aw, .5 * aw)), math.radians(-10 + 18 * mv - 26 * aw)
    for f in range(0, n + 2):
        t = (f - 1) / fps; r, az = stamp_at(t); kf(st, f, location=r, rotation_euler=(0, 0, az)); tx.hide_render = t < HIT; tx.keyframe_insert("hide_render", frame=f)
        g = ss(2.9, 4.4, t); kf(B, f, location=(.25 + .010 * g * math.sin(t * 47), 1.30 + .008 * g * math.sin(t * 53 + 1), .010 * g * abs(math.sin(t * 31))), rotation_euler=(.008 * g * math.sin(t * 41), .010 * g * math.sin(t * 37 + 2), math.radians(-6) + .014 * g * math.sin(t * 29)))
        e = .45 + g * (1.0 + .28 * math.sin(t * 5.2)); s_ = em.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; s_.default_value = 7 * e; s_.keyframe_insert("default_value", frame=f); pl.data.energy = 26 * e; pl.data.keyframe_insert("energy", frame=f)
    # the desk of someone who has waited a long time: a pile of sealed letters, a pen, string, a cup
    rg = random.Random(6)
    for k in range(7): o = slab("pile", 2.3, 1.5, .02, 0, .05, pp if k % 2 else fl); o.location = (-2.55 + rg.uniform(-.08, .08), 2.55 + rg.uniform(-.08, .08), .052 * k); o.rotation_euler = (0, 0, math.radians(14 + rg.uniform(-5, 5)))
    for z in (.374,): tube("str", [(-3.75, 2.28, z), (-2.55, 2.56, z + .02), (-1.35, 2.86, z)], .018, M("twine", (.35, .24, .12), .9)); tube("str2", [(-2.75, 3.32, z), (-2.55, 2.56, z + .03), (-2.36, 1.80, z)], .018, M("twine", (.35, .24, .12), .9))
    bk = M("penb", (.012, .014, .02), .18, coat=1); gd = M("peng", (.70, .46, .16), .25, metal=1.0); rod("pen", (-1.9, -3.55, .10), (-.35, -3.95, .10), .085, bk); rod("pcap", (-.35, -3.95, .10), (.42, -4.15, .10), .098, bk); rod("pring", (-.37, -3.945, .10), (-.30, -3.963, .10), .102, gd); rod("pclip", (-.25, -3.97, .205), (.36, -4.13, .205), .014, gd, 8)
    cup = revolve_("cup", [(.0, .06), (.42, .06), (.52, .12), (.62, .55), (.66, 1.0), (.62, 1.0), (.57, .55), (.46, .18), (.0, .16)], mat("cupm", (.10, .16, .17), .3, coat=.6)); cup.location = (2.7, 3.0, 0); cyl("tea", (2.7, 3.0, .78), .60, .01, mat("team", (.06, .022, .008), .08, coat=1)); sc_ = revolve_("saucer", [(0, .02), (.55, .02), (.92, .13), (.95, .15), (.92, .17), (.55, .065), (0, .06)], bpy.data.materials["cupm"]); sc_.location = (2.7, 3.0, 0); cup.location.z = .04
    xrb.spot((-3.2, -2.0, 6.5), (math.radians(8), math.radians(-26), 0), 1350, (1.0, .80, .56), 70, .9, .5, "key"); xrb.area((-2, -7, 6), (math.radians(48), 0, 0), 60, (.75, .85, 1.0), 4, name="fill"); xrb.area((4.5, 5, 3.5), (math.radians(66), 0, math.radians(138)), 150, (.35, .55, 1.0), 3, name="rim")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=34, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .8
    cam_path(cam, tgt, n, fps, ((-.8, -6.9, 6.0), (.86, -1.35, .25)), ((1.45, -3.9, 5.5), (.0, .10, .1)), t0=-1.3, t1=n / fps + 1.3)
    for f in range(0, n + 2): kf(fo, f, location=(.4, -1.7 + 3.0 * ss(3.0, 4.6, (f - 1) / fps), .1))
    return dict(exposure=.55, bounces=4)

# ------------------------------------------------------------------ the experiment
def coin(name="coin", r=.62):
    g = mat("gold", (.80, .52, .16), .20, metal=1.0, bump=.03, bscale=40); P = [cyl("c", (0, 0, 0), r, .075, g, verts=128), torus("ce", (0, 0, .034), r * .93, .022, g, seg=96, ms=10), torus("ce2", (0, 0, -.034), r * .93, .022, g, seg=96, ms=10)]
    for k in range(90): a = 2 * math.pi * k / 90; P.append(box("reed", (r * math.cos(a), r * math.sin(a), 0), (.016, .012, .07), g, 0, rot=(0, 0, a)))
    g2 = mat("gold2", (.98, .80, .42), .38, metal=1.0); P += [cyl("in", (0, 0, 0), r * .84, .079, mat("goldm", (.72, .40, .10), .42, metal=1.0), verts=96), text("YES", (0, 0, .042), r * .72, g2, ext=.014), text("NO", (0, 0, -.042), r * .92, g2, ext=.014, rot=(0, math.pi, 0))]; return join(P, name)

def spin(o, f, t, loc, r, w=17.0, lean=.10):
    """a coin spinning on its edge: fast turn + slow precession lean, touching the surface at its lowest point"""
    a = w * t; l = lean + .035 * math.sin(t * 1.9); kf(o, f, location=(loc[0] + .10 * math.sin(t * .9), loc[1] + .07 * math.sin(t * 1.27 + 1), loc[2] + r * math.cos(l)), rotation_euler=(math.pi / 2 - l, 0, a))

def gauge(name, loc):
    """an instrument with a dial and a needle (stress)"""
    R = empty(name, loc); bz = M("bez", (.10, .105, .115), .3, metal=1.0); K = [box("gb", (0, .28, 0), (1.9, .5, 1.62), mat("gbox", (.09, .10, .105), .5, bump=.04, bscale=80), .10), cyl("gf", (0, .02, .02), .70, .04, mat("gface", (.78, .75, .66), .6, emit=(.9, .8, .6), es=.22), rot=(math.pi / 2, 0, 0), verts=96), torus("gr", (0, 0, .02), .72, .045, bz, rot=(math.pi / 2, 0, 0), seg=96), box("gbase", (0, .28, -.93), (2.05, .62, .24), mat("gbase", (.045, .05, .055), .45, coat=.3), .05)] + [cyl("scr", (sx * .84, .02, sz * .70 + .0), .045, .03, bz, rot=(math.pi / 2, 0, 0), verts=20) for sx in (-1, 1) for sz in (-1, 1)]
    tk, rd = M("tk", (.03, .03, .03), .6), M("tkr", (.55, .03, .02), .6)
    for k in range(21): a = math.radians(210 - 12 * k); c, s = math.cos(a), math.sin(a); L_ = .13 if k % 5 == 0 else .07; K.append(rod("t", (.60 * c, -.005, .02 + .60 * s), ((.60 - L_) * c, -.005, .02 + (.60 - L_) * s), .011 if k % 5 == 0 else .006, rd if k > 14 else tk, 6))
    K.append(text("STRESS", (0, -.004, -.30), .15, tk, F7, rot=(math.pi / 2, 0, 0)))
    for o in K: o.parent = R
    N_ = empty(name + "_n"); q = rod("ndl", (0, -.03, -.10), (0, -.03, .54), .014, rd, 8); q.parent = N_; h = cyl("nh", (0, -.03, 0), .055, .04, bz, rot=(math.pi / 2, 0, 0)); h.parent = N_; N_.parent = R; N_.location = (0, 0, .02); return R, N_

T8 = 18.05
def organic(objs, name, vox=.05):
    """separate primitives melted into one soft body (voxel remesh + smoothing)"""
    o = join(objs, name); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = vox; r.use_smooth_shade = True; k = o.modifiers.new("k", "SMOOTH"); k.factor = .5; k.iterations = 7; return o

def sitter(x, y, m, h=1.0, hair=0):
    """a person waiting in a chair behind frosted glass: only a soft silhouette (hair, head, shoulders, forearms on the armrests)"""
    R = empty("sit", (x, y, 0)); H = empty("sith", (0, 0, 2.42 * h)); H.parent = R
    K = [sphere("sh", (0, -.03, .42), .33, m, (.86, .98, 1.14)), sphere("shair", (0, .05, .52), .36, m, (.94, 1.0, 1.0)), cyl("snk", (0, .03, .02), .155, .5, m)]
    if hair == 1: K += [sphere("lg", (sx * .20, .12, .16), .24, m, (.85, .9, 1.7)) for sx in (-1, 1)]
    if hair == 2: K += [sphere("bun", (0, .16, .92), .17, m)]
    hd = organic(K, "shead", .045); hd.parent = H; z = 2.12 * h; E = [sphere("chest", (0, .02, z - .02), .42, m, (1.02, .62, .62), 24)]
    for r_, zz, w in ((.44, -.8, 1.0), (.44, -.3, 1.0), (.44, .3, 1.0), (.45, .8, 1.0), (.46, 1.25, 1.06), (.44, 1.7, 1.18)): E.append(sphere("tr", (0, 0, zz), r_, m, (w, .68, 1.0), 24))
    for sx in (-1, 1): E += [sphere("dl", (sx * .47, 0, z - .03), .20, m, seg=20), rod("tz", (sx * .10, .03, z + .24), (sx * .44, 0, z + .05), .15, m, 14), rod("ua", (sx * .50, 0, z - .06), (sx * .60, -.06, 1.34), .135, m, 14), rod("fa", (sx * .60, -.06, 1.34), (sx * .52, -.85, 1.12), .115, m, 14), sphere("elb", (sx * .60, -.06, 1.34), .15, m, seg=16), sphere("hnd", (sx * .50, -.92, 1.12), .13, m, seg=16), sphere("kn", (sx * .30, -1.0, .72), .24, m, seg=20), rod("th", (sx * .28, 0, .70), (sx * .30, -1.0, .72), .23, m, 14)]
    bd = organic(E, "sbody", .06); bd.parent = R; return R, H

LX = 1.12      # the two stations sit at x = -LX and +LX
def plate_label(s, loc, w):
    """an engraved, back-lit label on the front of a station"""
    e = empty("lab", loc); K = [slab("lbp", w, .44, .05, 0, .03, mat("lbp", (.012, .014, .016), .35, coat=.4)), text("SHOCK", (0, .125, .036), .125, glow("lbl2", MINT, 1.3), ext=.002), text(s, (0, -.065, .036), .27, glow("lbl", (.92, .95, 1.0), 1.1), ext=.004)]
    for o in K: o.parent = e
    e.rotation_euler = (math.radians(90), 0, 0); return e

def anim_lab(fps, n):
    """18.05-35.0: people wait behind the glass; left, a shock that is certain; right, a 50-50 that never lands. The needles tell which is worse."""
    xrb.world((.004, .006, .010), 1); box("bench", (0, -.6, -.1), (30, 9.0, .2), mat("bench", (.030, .038, .042), .50, bump=.03, bscale=20), .04)
    wl = mat("wl", (.05, .065, .075), .8, bump=.08, bscale=2); fr = mat("wfr", (.03, .035, .04), .35, metal=.7)
    # observation window: four people waiting, backlit through frosted glass
    WY = 5.0; box("wt", (0, WY, 8.7), (40, .3, 6.0), wl, 0); box("wbt", (0, WY, .55), (40, .3, 3.3), wl, 0)
    for s_ in (-1, 1): box("ws", (s_ * 13.45, WY, 3.95), (20, .3, 3.49), wl, 0)
    for z in (2.20, 5.67): box("wfh", (0, WY - .12, z), (7.0, .22, .14), fr, .02)
    for x in (-3.43, 0, 3.43): box("wfv", (x, WY - .12, 3.93), (.12, .22, 3.5), fr, .02)
    box("back", (0, WY + 5.5, 4), (16, .1, 9), glow("backl", (.15, .35, .40), .30), 0); dk = mat("sil", (.012, .016, .018), .9); SIT = []
    for k, x in enumerate((-2.55, -.88, .92, 2.60)): R_, H_ = sitter(x, WY + 2.3 + .15 * (k % 2), dk, 1 + .05 * ((k * 7) % 3 - 1), (0, 1, 0, 2)[k]); R_.location.z = .80; R_.rotation_euler = (0, (.05, -.04, .02, -.06)[k], (.25, -.18, .10, -.30)[k]); SIT.append((R_, H_, k))
    fg = mat("frost", (.80, .95, .96), .42, trans=1.0); fg.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.12; box("frost", (0, WY + .05, 3.5), (6.9, .02, 4.3), fg, 0)
    cu, wr = M("cuff", (.02, .02, .022), .5), M("lead", (.35, .02, .02), .4); bx = mat("bx", (.085, .10, .105), .45, bump=.05, bscale=90); bz = M("bez", (.10, .105, .115), .3, metal=1.0); bs = mat("brs", (.62, .42, .16), .25, metal=1.0)
    G1, N1 = gauge("g1", (-LX, 1.35, 1.05)); G2, N2 = gauge("g2", (LX, 1.35, 1.05))
    lampm = mat("lampred", (.30, .004, .004), .18, emit=(1, .004, .002), es=6, coat=1); box("lb", (-LX, -.75, .24), (1.70, 1.25, .48), bx, .06); cyl("lring", (-LX, -.65, .50), .40, .07, bz, verts=96); sphere("lampL", (-LX, -.65, .52), .335, lampm, (1, 1, .90)); pl = xrb.point((-LX, -.95, 1.25), 20, (1, .04, .02), .25, "lampl")
    plate = cyl("plate", (LX, -.75, .16), .92, .32, bx, verts=128); plate.modifiers.new("b", "BEVEL").width = .03; box("pfr", (LX, -1.46, .20), (1.36, .44, .40), bx, .04); torus("pr", (LX, -.75, .322), .84, .016, M("mint", MINT, .4, emit=MINT, es=2.2), seg=128, ms=8); c = coin()
    plate_label("100%", (-LX, -1.385, .24), 1.12); plate_label("50-50", (LX, -1.70, .235), 1.25)
    # the shock: two brass posts between the stations, one short blue arc on 'electric shock'
    for s_ in (-1, 1): cyl("post", (s_ * .20, .35, .50), .035, 1.0, bs, verts=24); sphere("pball", (s_ * .20, .35, 1.05), .085, bs, seg=32); cyl("pfoot", (s_ * .20, .35, .03), .11, .06, bz, verts=32)
    am = mat("arcm", (.3, .6, 1), .5, emit=(.10, .36, 1.0), es=9); ah = mat("arch", (.1, .3, 1), .5, emit=(.05, .22, 1.0), es=2.2, alpha=.35); rq = random.Random(12); AR = []
    for k in range(6):
        pts = [(-.13 + .26 * j / 8, .35 + (rq.uniform(-.05, .05) if 0 < j < 8 else 0), 1.08 + .30 * math.sin(math.pi * j / 8) + (rq.uniform(-.06, .06) if 0 < j < 8 else 0)) for j in range(9)]; g_ = tube("arch", pts, .045, ah); g_.visible_shadow = False; a_ = tube("arc", pts, .013, am); AR.append((a_, g_))
    al = xrb.point((0, .05, 1.35), 0, (.25, .50, 1.0), .05, "arcl")
    for s_, x in ((-1, -LX), (1, LX)):
        tube("w", [(x - .45, -.15, .1), (x - .62, .25, .04), (x - .55, .75, .04), (x - .45, 1.10, .16)], .030, wr); tube("w2", [(x + .45, -.15, .1), (x + .58, .30, .04), (x + .55, .75, .04), (x + .45, 1.10, .16)], .030, cu)
    # cables run from the stations to the window, a clipboard with the ratings and a pencil lie in front
    for x, m_, q in ((-.75, wr, .3), (-.95, cu, .1), (.80, wr, -.2), (1.0, cu, -.4)): tube("long", [(x, 1.95, .12), (x + q, 2.5, .04), (x + q * 1.6, 3.2, .04), (x * 1.4, 3.85, .04), (x * 1.45, 3.95, -1.0)], .032, m_)
    cb = empty("clip", (-.35, -3.05, .0)); sheetm = mat("shp", (.72, .72, .68), .85); inkm = mat("shi", (.04, .045, .05), .8); K = [slab("cbd", 1.75, 1.30, .05, 0, .035, mat("cbdm", (.10, .055, .028), .6)), slab("shpp", 1.58, 1.12, .01, .036, .044, sheetm), box("clipm", (-.80, 0, .07), (.16, .46, .07), bz, .02), text("HOW STRESSED ARE YOU?", (.05, .40, .0455), .092, inkm)]
    for r_ in range(4):
        y_ = .19 - .17 * r_; K.append(text(f"{r_ + 1}", (-.62, y_, .0455), .075, inkm, F5)); K.append(box("ln", (.08, y_, .0450), (1.10, .006, .001), inkm, 0))
        for j in range(6): K.append(box("tkm", (-.47 + .22 * j, y_, .0450), (.006, .035, .001), inkm, 0))
    for o in K: o.parent = cb
    cb.rotation_euler = (0, 0, math.radians(7)); rod("pencil", (.95, -2.75, .055), (1.55, -3.55, .055), .045, mat("pnc", (.50, .22, .02), .4, coat=.4), 6)
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.visible_transmission = False
    es = lampm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(0, n + 2):
        T = T8 + (f - 1) / fps; t = T; on = ss(21.7, 22.1, T); es.default_value = .03 + .62 * on; es.keyframe_insert("default_value", frame=f); pl.data.energy = 16 * on; pl.data.keyframe_insert("energy", frame=f)
        hot = 20.60 <= T < 21.55; j = int((T - 20.6) * 15) % 6 if hot else -1
        for i, pr_ in enumerate(AR):
            for o in pr_: o.hide_render = i != j; o.keyframe_insert("hide_render", frame=f)
        al.data.energy = (9 + 2 * math.sin(T * 31)) * ss(20.55, 20.75, T) * (1 - ss(21.35, 21.6, T)); al.data.keyframe_insert("energy", frame=f)
        for R_, H_, k in SIT:      # they breathe, look down, shift: people waiting
            kf(R_, f, scale=(1 + .006 * math.sin(T * 1.6 + k * 2), 1 + .01 * math.sin(T * 1.6 + k * 2), 1 + .004 * math.sin(T * 1.6 + k * 2))); kf(H_, f, rotation_euler=(.10 + .10 * math.sin(T * .55 + k * 1.7), .07 * math.sin(T * .43 + k * 2.6), .35 * math.sin(T * .37 + k * 1.3)))
        spin(c, f, t, (LX, -.75, .32), .62, w=9.0)
        a1 = 98 - 48 * ss(21.7, 22.7, T) + 26 * ss(30.6, 32.0, T) + 2.2 * math.sin(T * 3.1)              # certain: jumps, then settles low
        k = ss(24.6, 25.9, T); k2 = ss(30.5, 31.3, T); a2 = 98 - 48 * k - 104 * k2 + (1.5 + 2 * k + 11 * k2) * (math.sin(T * 9.7) * .6 + math.sin(T * 15.1 + 1) * .4)   # uncertain: climbs and never rests
        kf(N1, f, rotation_euler=(0, math.radians(-a1), 0)); kf(N2, f, rotation_euler=(0, math.radians(-a2), 0))
    xrb.area((-3.5, -3.5, 5.5), (math.radians(38), 0, math.radians(-40)), 330, (1.0, .80, .58), 3.5, name="key"); xrb.area((4, -2, 4.5), (math.radians(45), 0, math.radians(55)), 170, (.45, .68, 1.0), 3, name="cool"); xrb.area((0, 2.4, 8.6), (math.radians(-12), 0, 0), 210, (.5, .85, .9), 3.2, name="back")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=32, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 1.1
    P = [((-.35, -9.3, 4.1), (0, .4, 1.55)), ((-LX - .25, -6.0, 2.6), (-LX + .10, -.05, .95)), ((LX + .25, -6.0, 2.6), (LX - .10, -.05, .98)), ((0, -8.6, 3.5), (0, .2, 1.25)), ((LX + .95, -5.4, 2.7), (LX + .02, .05, 1.0))]
    def at(T, i): v = Vector(P[0][i]); return v.lerp(Vector(P[1][i]), ease((T - 18.7) / 4.2)).lerp(Vector(P[2][i]), ease((T - 22.9) / 2.7)).lerp(Vector(P[3][i]), ease((T - 25.8) / 3.0)).lerp(Vector(P[4][i]), ease((T - 29.6) / 4.6))
    for f in range(0, n + 2):
        T = T8 + (f - 1) / fps; v = at(T, 0); kf(cam, f, location=v + Vector((.05 * math.sin(T * .5), .04 * (T - T8), 0))); kf(tgt, f, location=at(T, 1)); w_ = 1 - ss(18.7, 20.9, T); kf(fo, f, location=(0, .2 + .9 * w_, 1))
    return dict(exposure=.35, bounces=5)

# ------------------------------------------------------------------ back to the screen
T12 = 38.2          # clip start on the film clock; inner times below are written from 39.05
def anim_glass(fps, n):
    """39.05-54.8: the coin spins on the glass, on top of Seen; guesses settle around the phone like snow; it all empties to one blank bubble"""
    bedroom(); p, D = phone(es=1.0); p.location = (0, 0, PZ); phone_lights(); c = coin(r=.62); c.scale = (.34,) * 3
    dots(D, n, fps, 8.80, 10.30)
    xrb.area((-2, 2.2, 1.6), (math.radians(-60), 0, math.radians(-140)), 14, (1, .75, .45), 1.2, name="coinrim").visible_glossy = False
    for (x, y, z), en in (((1.3, -2.1, 1.5), 60), ((-1.6, -1.2, 1.1), 26)):      # narrow beams that only find the coin
        d_ = Vector((-.13, -.49, PZ + .30)) - Vector((x, y, z)); L_ = xrb.spot((x, y, z), d_.to_track_quat("-Z", "Y").to_euler(), en, (1, .80, .52), 13, .9, .25, "coinkey")
    pp = mat("slip", (.86, .78, .62), .85); ink = mat("inks", (.02, .018, .018), .8); rg = random.Random(11); G = ["they hate me", "I said too much", "they're with someone", "they told everyone", "it's over", "they're laughing", "I ruined it", "they never cared", "I'm too much", "they moved on", "was it a joke?", "they lied", "I sound needy", "never again", "they're bored of me", "it's my fault"]
    slot = [(-.80, .46), (.80, .30), (-.84, -.16), (.86, -.26), (-.56, .98), (.60, .96), (-.72, -.66), (.70, -.82), (-.20, -1.02), (.88, .62), (-.92, .74), (.40, -1.20), (-.66, -1.22), (.92, .02), (-.90, .16), (.98, -.56)]
    for i, (g, (x, y)) in enumerate(zip(G, slot)):
        s = empty("slip"); W_, H_ = .055 + .0455 * len(g), .165; cu_ = rg.uniform(.28, .42) * rg.choice((1, 1, -.35)); fz = lambda x_: cu_ * x_ * x_ - (cu_ * (W_ / 2) ** 2 if cu_ < 0 else 0)      # a strip of paper: thin, slightly curled
        N_ = 18; b = mesh("sl", [(-W_ / 2 + W_ * k / N_, yy, fz(-W_ / 2 + W_ * k / N_)) for k in range(N_ + 1) for yy in (-H_ / 2, H_ / 2)], [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(N_)], [pp], sm=True); b.modifiers.new("t", "SOLIDIFY").thickness = .002
        t_ = text(g, (0, 0, 0), .088, ink, F7); bpy.context.view_layer.update(); me_ = bpy.data.meshes.new_from_object(t_.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t_); tx = link(bpy.data.objects.new("sltx", me_)); wd_ = max(v.co.x for v in me_.vertices) - min(v.co.x for v in me_.vertices)
        for v in me_.vertices: v.co.x *= min(1, (W_ - .06) / wd_); v.co.z = fz(v.co.x) + .0025
        me_.materials.clear(); me_.materials.append(ink); UI.append(tx); b.parent = tx.parent = s; t0 = 3.05 + i * .30; rz = rg.uniform(-.26, .26); ph = rg.uniform(0, 6); zr = (.006 if i > 7 else 0) + max(sheet_z(x + dx * math.cos(rz), y + dx * math.sin(rz), .09) for dx in (-.33, -.16, 0, .16, .33)) + .004
        for f in range(0, n + 2):
            t = (f - 1) / fps - .85; u = max(0, min(1, (t - t0) / 1.7)); e = 1 - (1 - u) ** 2; q = 1 - e; go = ss(9.6 + (i % 8) * .05, 11.0 + (i % 8) * .05, t)      # they fall like paper, later blow away
            kf(s, f, location=(x + (1.5 if x >= 0 else -1.5) * q + .16 * q * math.sin(ph + u * 7) + go * go * (3.6 if x >= 0 else -3.6), y + .15 * q + .4 * go, zr + .85 * q + .9 * go), rotation_euler=(.32 * q * math.sin(u * 9 + ph) + 1.2 * go, .38 * q * math.cos(u * 8 + ph), rz + q * 1.2 + go))
    bl = slab("blank", .42, .15, .066, .0822, .0830, glow("blank", (.62, .68, .76), .5), (-.11, -.235, 0)); bl.parent = p; UI.append(bl); em = bpy.data.materials["blank"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(0, n + 2):
        t = (f - 1) / fps - .85; spin(c, f, t + 39.05, (-.13, -.49, PZ + .0835), .211, w=9.0); go = ss(9.7, 11.0, t); l = c.location.copy(); kf(c, f, location=(l.x + 3.9 * go * go, l.y + .5 * go * go, l.z + .10 * math.sin(math.pi * min(1, go * 1.6))))      # the same gust takes the coin and the guesses
        a = ss(13.75, 14.35, t); kf(bl, f, scale=(max(a, .001), max(a, .001), 1), location=(-.11, -.235, 0 if a > .01 else -.3)); em.default_value = .5 + .12 * math.sin(t * 2.6); em.keyframe_insert("default_value", frame=f)
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=36, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .8
    P = [((.80, -1.62, 1.58), (-.08, -.07, .12)), ((-.62, -2.05, 3.75), (0, .02, .1)), ((.02, -1.02, 1.72), (.0, .10, .08))]
    def at(t, i): return Vector(P[0][i]).lerp(Vector(P[1][i]), ease((t + 2.2) / 8.2)).lerp(Vector(P[2][i]), ease((t - 6.0) / 11.0))
    for f in range(0, n + 2): t = (f - 1) / fps - .85; kf(cam, f, location=at(t, 0)); kf(tgt, f, location=at(t, 1)); kf(fo, f, location=at(t, 1))
    return dict(exposure=.75, bounces=4)
