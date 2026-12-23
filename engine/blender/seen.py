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

def phone(msg="I miss you.", seen="Seen 11:42 PM", es=1.0):
    """returns (root, dots): chat screen built from real geometry so it stays razor sharp in macro"""
    root = empty("phone"); K = []
    fr = mat("phframe", (.05, .052, .058), .25, metal=1.0); K.append(slab("body", .76, 1.56, .115, 0, .08, fr)); K[-1].modifiers.new("b", "BEVEL").width = .012
    K.append(slab("glassb", .735, 1.535, .105, .0801, .0815, mat("phblack", (.004, .004, .005), .06, coat=1)))
    K.append(slab("screen", .70, 1.50, .09, .0816, .0820, glow("scr", (.010, .015, .026), 1.0 * es)))
    wh = glow("uiw", (.92, .95, 1.0), 1.5 * es); gy = glow("uig", (.42, .48, .56), .9 * es); z = .0832
    K.append(cyl("ava", (-.235, .60, .0826), .058, .0012, glow("uia", (.85, .45, .30), .9 * es))); K.append(text("A", (-.235, .60, z + .0008), .062, wh))
    K.append(text("Alex", (-.15, .618, z), .062, wh, align="LEFT")); K.append(text("active now", (-.15, .562, z), .036, gy, F5, align="LEFT")); K.append(slab("rule", .66, .002, .0009, .0822, .0826, gy, (0, .515, 0)))
    K.append(slab("bubO", .36, .10, .046, .0822, .0828, glow("uib", (.10, .13, .19), 1.0 * es), (-.13, .36, 0))); K.append(text("home safe?", (-.13, .36, z), .050, wh, F5))
    K.append(slab("bubI", .22, .10, .046, .0822, .0828, glow("uic", (.05, .24, .55), 1.1 * es), (.20, .225, 0))); K.append(text("yes :)", (.20, .225, z), .050, wh, F5))
    K.append(slab("bubM", .42, .13, .058, .0822, .0828, bpy.data.materials["uic"], (.105, .02, 0))); K.append(text(msg, (.105, .02, z), .068, wh, F7))
    sn = text(seen, (.305, -.085, z), .044, glow("uis", (.72, .80, .90), 1.3 * es), F5, align="RIGHT", name="seen"); K.append(sn)
    K.append(slab("field", .60, .095, .045, .0822, .0827, glow("uif", (.055, .07, .10), 1.0 * es), (0, -.64, 0))); K.append(text("Message", (-.25, -.64, z), .042, gy, F5, align="LEFT"))
    D = [slab("bubT", .20, .10, .046, .0822, .0828, bpy.data.materials["uib"], (-.21, -.20, 0))] + [cyl("dot", (-.26 + k * .05, -.20, .0832), .013, .001, wh) for k in range(3)]
    for o in K + D: o.parent = root
    return root, D

def dots(D, n, fps, on, off):
    """typing indicator: swells in, the three dots bounce in turn, gives up"""
    base = [o.location.copy() for o in D]
    for f in range(0, n + 2):
        t = (f - 1) / fps; a = ss(on, on + .22, t) * (1 - ss(off, off + .22, t)); a = max(a, .0001)
        for k, o in enumerate(D): b = base[k]; kf(o, f, scale=(a, a, 1), location=(b.x, b.y + (.014 * max(0, math.sin((t - k * .16) * 7.5)) if k else 0), b.z if a > .01 else -.2))

def duvet(m, size=(9, 9), seed=3, amp=1.0):
    rg = random.Random(seed); W = [(rg.uniform(0, math.pi), rg.uniform(1.0, 2.6), rg.uniform(0, 6), rg.uniform(.03, .085)) for _ in range(9)]
    def h(x, y):
        z = 0
        for a, k, p, q in W: u = x * math.cos(a) + y * math.sin(a); z += q * (1 - abs(math.sin(u * k + p + .5 * math.sin(u * 1.3 + y)))) ** 1.6
        d = math.hypot(x / 1.0, y / 1.35); return amp * z * min(1, max(0, (d - 1.05) / .7)) ** 1.2 - .02
    return xrb.drape("duvet", size, (0, 0, 0), m, h, res=(190, 190), thick=.04)

def cam_path(cam, tgt, n, fps, A, B, t0=-.6, t1=None, focus=None):
    """one continuous eased move A -> B; A, B = (camera, target)"""
    t1 = t1 if t1 else n / fps + .8
    for f in range(0, n + 2): u = ease(((f - 1) / fps - t0) / (t1 - t0)); kf(cam, f, location=Vector(A[0]).lerp(Vector(B[0]), u)); kf(tgt, f, location=Vector(A[1]).lerp(Vector(B[1]), u))

def bedroom():
    xrb.world((.004, .007, .016), 1.0); cl = xrb.fabric("sheet", (.20, .23, .30), 90, .05, .5); duvet(cl)
    # room behind: headboard, bedside table with a clock and a glass, window with city bokeh
    wd = xrb.wood_grain("wood", (.10, .05, .025), (.22, .12, .06), 1.2, .35, .3); box("head", (0, 6.6, .75), (12, .5, 1.5), wd, .08); w = mat("wallr", (.045, .055, .085), .85, bump=.05, bscale=3); box("wall", (0, 9, 6), (40, .3, 24), w, 0)
    box("pane", (-.6, 8.75, 5.4), (8.4, .05, 8.2), glow("pane", (.05, .085, .16), .55), 0); box("night", (5.6, 4.6, .3), (2.2, 2.0, 2.4), wd, .06); cyl("glassw", (5.2, 4.3, 2.05), .33, 1.1, mat("glassm", (.7, .8, .9), .05, trans=.9, coat=1)); box("clock", (6.0, 4.5, 1.85), (1.3, .6, .7), M("clk", (.01, .01, .012), .3), .08); text("11:42", (6.0, 4.19, 1.85), .42, glow("led", (1.0, .16, .06), 4), rot=(math.pi / 2, 0, 0))
    rg = random.Random(8); cols = [(1, .6, .28), (1, .75, .5), (.5, .7, 1), (1, .25, .2)]
    for k in range(46): sphere("bk", (rg.uniform(-4.6, 3.4), 8.6, rg.uniform(1.7, 9)), rg.uniform(.05, .12), glow(f"bk{k}", rg.choice(cols), rg.uniform(3, 9)), seg=12)
    for x in (-4.8, -.6, 3.6): box("wf", (x, 8.4, 5.4), (.20, .2, 8.4), wd, .02)
    box("sill", (-.6, 8.4, 1.3), (8.8, .5, .25), wd, .03); xrb.area((-6, 7.5, 7), (math.radians(55), 0, math.radians(-150)), 520, (.35, .52, 1.0), 5, name="moon")

def anim_bed(fps, n):
    """0-6.2: the message, Seen, the dots that come and go; the camera sinks toward the screen"""
    bedroom(); p, D = phone(es=1.0); p.location = (0, 0, .10); p.rotation_euler = (math.radians(4), 0, math.radians(-7)); dots(D, n, fps, .55, 2.35)
    xrb.area((0, -.1, .55), (0, 0, 0), 2.6, (.55, .74, 1.0), .7, "RECTANGLE", 1.4, "spill").rotation_euler = (math.pi, 0, 0); xrb.area((0, 0, 3.2), (0, 0, 0), 16, (.5, .7, 1.0), 2.5, name="top")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=36, fstop=None); cam.data.dof.use_dof = True; cam.data.dof.focus_object = bpy.data.objects["seen"]; cam.data.dof.aperture_fstop = .42
    cam_path(cam, tgt, n, fps, ((.75, -2.9, 1.75), (-.1, 1.15, .62)), ((.14, -1.15, 1.75), (.06, -.02, .1))); return dict(exposure=.75, bounces=4)

# ------------------------------------------------------------------ the typewriter
LINES = ["they hate me", "it was too much", "they're laughing", "it's over"]
def page_y(z): return 1.10 + .30 * max(0, (z - 1.90) / 5.07) ** 1.5 - .012       # letters lie on the sheet
def typewriter():
    bd = mat("twb", (.018, .035, .040), .28, coat=.8, bump=.05, bscale=60); ch = M("chrome2", (.75, .76, .78), .15, metal=1.0); bk = mat("twk", (.01, .01, .011), .4); G = empty("tw")
    prof = [(-2.05, .05), (-2.05, .36), (-1.75, .50), (-.42, .98), (-.30, 1.30), (.15, 1.50), (.62, 1.46), (.70, 1.22), (1.45, 1.22), (1.75, .95), (1.80, .05)]; N = len(prof)
    V = [(x, y, z) for x in (-2.15, 2.15) for y, z in prof]; F = [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)]
    sh_ = mesh("shell", V, F, [bd]); bv = sh_.modifiers.new("b", "BEVEL"); bv.width = .10; bv.segments = 5; bv.limit_method = "ANGLE"; bv.angle_limit = .35
    for p_ in sh_.data.polygons: p_.use_smooth = True
    well = box("well", (0, -.02, 1.44), (1.3, .5, .10), mat("wellm", (.004, .004, .005), .6), .04, rot=(math.radians(22), 0, 0)); P = []
    keys = []
    for r, (y, z, cnt) in enumerate(((-1.70, .60, 9), (-1.36, .73, 10), (-1.02, .86, 10), (-.68, .99, 9))):
        for c in range(cnt):
            x = (c - (cnt - 1) / 2) * .36 + (.09 if r % 2 else 0); kr = empty("k", (x, y, z)); cap = cyl("cap", (0, 0, .10), .125, .05, bk, verts=32); rim = torus("rim", (0, 0, .10), .13, .014, ch, seg=32, ms=8); st = rod("stem", (0, 0, .08), (0, .10, -.30), .02, ch, 8); tx = text("QWERTYUIOPASDFGHJKLZXCVBNM1234567890,."[(r * 10 + c) % 38], (0, 0, .127), .12, M("ink", (.75, .73, .66), .6))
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
        V += [(-1.55, y, z), (1.55, y, z)]
    for i in range(m_): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    sh = mesh("page", V, F, [pp], sm=True)
    for o in (roll_, lv, rail, sh): o.parent = carr
    return keys, carr, bar

def anim_writer(fps, n):
    """6.2-11.45: it types on its own; every line is a worse ending"""
    xrb.world((.002, .003, .006), 1.0); box("desk", (0, 0, -.1), (30, 20, .2), xrb.wood_grain("deskw", (.06, .03, .016), (.13, .07, .035), .8, .3, .5), 0)
    keys, carr, bar = typewriter(); ink = mat("inkr", (.02, .018, .018), .8); T0, rate = .12, 15.0; q = 0; W = []; ev = []
    for li, s in enumerate(LINES):
        t0 = T0 + sum(len(x) for x in LINES[:li]) / rate + li * .27; tx = text("", (0, 0, 0), .30, ink, F5, name=f"line{li}")
        for k in range(len(s)): ev.append((t0 + k / rate, li, k))
        W.append((t0, s))
    # each typed letter is its own object that switches on under the hammer; the sheet climbs one line per ending
    L = []; pitch = .172
    for t, li, k in ev:
        s = LINES[li]
        if s[k] == " ": continue
        o = text(s[k], ((k - (len(s) - 1) / 2) * pitch, 1.0, 2.12), .28, ink, F5, rot=(math.pi / 2 - .05, 0, 0), name="ch"); o.parent = carr; L.append((o, t, li, k))
    adv = lambda t, li: sum(ss(W[j][0] + len(W[j][1]) / rate + .02, W[j + 1][0] - .02, t) for j in range(li, len(W) - 1)) if li < len(W) - 1 else 0
    page = bpy.data.objects["page"]
    for f in range(0, n + 2):
        t = (f - 1) / fps; li = max([j for j in range(len(W)) if t >= W[j][0] - .2] or [0]); s = LINES[li]; k = (t - W[li][0]) * rate; k = max(0, min(len(s), k)); x = -((k - (len(s) - 1) / 2) * pitch)
        if li > 0: b = ss(W[li][0] - .24, W[li][0] - .02, t); x0 = -((len(LINES[li-1]) - (len(LINES[li-1]) - 1) / 2) * pitch); x = x0 + (((len(s) - 1) / 2) * pitch - x0) * b if t < W[li][0] else x
        kf(carr, f, location=(x, 0, 0))
        for o, to, l2, kk in L: a = adv(t, l2); on = t >= to; kf(o, f, location=((kk - (len(LINES[l2]) - 1) / 2) * pitch, page_y(2.12 + .42 * a), 2.12 + .42 * a)); o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
    rg = random.Random(4); hit = {}
    for t, li, k in ev: hit.setdefault(rg.randrange(len(keys)) if LINES[li][k] != " " else -1, []).append(t)
    for i, K in list(enumerate(keys)) + [(-1, bar)]:
        z = K.location.z
        for f in range(0, n + 2): t = (f - 1) / fps; d = max([math.exp(-((t - h) / .035) ** 2) for h in hit.get(i, [])] or [0]); kf(K, f, location=(K.location.x, K.location.y, z - .11 * d))
    xrb.spot((-2.6, -1.0, 6.4), (math.radians(14), math.radians(-24), 0), 1500, (1.0, .78, .50), 62, .8, .4, "desk lamp"); xrb.area((5, 3.5, 3.5), (math.radians(70), 0, math.radians(120)), 120, (.35, .55, 1.0), 3, name="cool"); xrb.area((0, -6, 5), (math.radians(50), 0, 0), 60, (1, .85, .7), 4, name="fill")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=34, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, .95, 2.2)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .7
    cam_path(cam, tgt, n, fps, ((2.4, -7.4, 5.0), (0, .1, 1.9)), ((-.5, -4.6, 3.9), (0, .8, 2.65))); return dict(exposure=.25, bounces=4)

# ------------------------------------------------------------------ NO vs the sealed envelope
def anim_letters(fps, n):
    """11.45-18.1: a clear NO lies still; the sealed one trembles and glows from inside"""
    xrb.world((.002, .004, .008), 1); box("table", (0, 0, -.1), (40, 40, .2), mat("tbl", (.030, .040, .052), .55, bump=.05, bscale=6), 0); pp = mat("paperL", (.74, .71, .63), .8, bump=.04, bscale=30); fl = mat("paperF", (.62, .59, .51), .8, bump=.04, bscale=30)
    A = empty("A"); K = [slab("card", 2.0, 1.36, .04, .02, .06, pp)]; red = mat("redink", (.42, .012, .012), .6); stamp = empty("stampR", (0, 0, 0)); tx = text("NO", (0, 0, .066), 1.0, red); K.append(tx)
    for o in K: o.parent = A
    A.location = (-.15, -1.55, 0); A.rotation_euler = (0, 0, math.radians(8))
    B = empty("B"); em = mat("insideglow", (.5, .35, .15), .5, emit=(1.0, .55, .18), es=5); Q = [slab("env", 2.3, 1.5, .03, .02, .14, pp), slab("gl", 2.2, 1.4, .02, .141, .143, em)]
    V = [(-1.12, .74, .15), (1.12, .74, .15), (0, -.16, .19)]; Q.append(mesh("flap", V + [(x, y, z + .02) for x, y, z in V], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], [fl]))
    for sx in (-1, 1): Q.append(mesh("side", [(sx * 1.12, .70, .146), (sx * 1.12, -.74, .146), (sx * .04, -.10, .16)], [(0, 1, 2) if sx > 0 else (0, 2, 1)], [pp]))
    Q.append(mesh("bot", [(-1.12, -.74, .150), (1.12, -.74, .150), (0, .02, .170)], [(0, 1, 2)], [fl])); seal = cyl("seal", (0, -.12, .215), .19, .05, mat("wax", (.30, .015, .02), .3, coat=.7), verts=40); Q.append(seal); Q.append(text("?", (0, -.12, .243), .24, mat("waxd", (.12, .005, .008), .4)))
    for o in Q: o.parent = B
    # the stamp comes down on 'A clear no' (13.45 s film -> 2.0 s here), then everything about A is still
    st = empty("stamp"); S = [cyl("handle", (0, 0, 1.15), .20, .9, xrb.wood_grain("hand", (.16, .07, .03), (.30, .15, .07), 3, .3, .6)), sphere("knobs", (0, 0, 1.68), .29, bpy.data.materials["hand"]), box("blk", (0, 0, .42), (1.5, .85, .5), M("stk", (.05, .05, .055), .4), .05), box("rubr", (0, 0, .12), (1.42, .78, .12), mat("rubred", (.35, .02, .02), .6), .02)]
    for o in S: o.parent = st
    st.rotation_euler = (0, 0, math.radians(8)); HIT = 2.55; pl = xrb.point((.35, 1.35, .75), 6, (1, .55, .2), .3, "pulse")
    for f in range(0, n + 2):
        t = (f - 1) / fps; dn = ss(HIT - .42, HIT, t); up = ss(HIT + .28, HIT + 1.15, t); kf(st, f, location=(-.15 + 3.2 * up, -1.55 - .8 * up, .07 + 2.6 * (1 - dn) + 2.8 * up)); tx.hide_render = t < HIT; tx.keyframe_insert("hide_render", frame=f)
        g = ss(2.9, 4.4, t); kf(B, f, location=(.25 + .012 * g * math.sin(t * 47), 1.35 + .010 * g * math.sin(t * 53 + 1), .012 * g * abs(math.sin(t * 31))), rotation_euler=(.010 * g * math.sin(t * 41), .012 * g * math.sin(t * 37 + 2), math.radians(-6) + .016 * g * math.sin(t * 29)))
        e = .5 + g * (1.0 + .28 * math.sin(t * 5.2)); s_ = em.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; s_.default_value = 9 * e; s_.keyframe_insert("default_value", frame=f); pl.data.energy = 30 * e; pl.data.keyframe_insert("energy", frame=f)
    xrb.spot((-3.2, -2.4, 6.5), (math.radians(8), math.radians(-26), 0), 1500, (.85, .92, 1.0), 62, .8, .5, "key"); xrb.area((-2, -7, 6), (math.radians(48), 0, 0), 120, (1.0, .88, .76), 4, name="fill"); xrb.area((4, 4, 3), (math.radians(70), 0, math.radians(135)), 90, (.35, .55, 1.0), 3, name="rim")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=34, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .9
    cam_path(cam, tgt, n, fps, ((-1.1, -6.4, 6.2), (0, -.7, .1)), ((1.0, -4.9, 6.6), (.05, .05, .1)))
    for f in range(0, n + 2): kf(fo, f, location=(0, -1.5 + 2.8 * ss(3.0, 4.6, (f - 1) / fps), .1))
    return dict(exposure=.55, bounces=4)

# ------------------------------------------------------------------ the experiment
def coin(name="coin", r=.62):
    g = mat("gold", (.80, .52, .16), .20, metal=1.0, bump=.03, bscale=40); P = [cyl("c", (0, 0, 0), r, .075, g, verts=128), torus("ce", (0, 0, .034), r * .93, .022, g, seg=96, ms=10), torus("ce2", (0, 0, -.034), r * .93, .022, g, seg=96, ms=10)]
    for k in range(90): a = 2 * math.pi * k / 90; P.append(box("reed", (r * math.cos(a), r * math.sin(a), 0), (.016, .012, .07), g, 0, rot=(0, 0, a)))
    g2 = mat("gold2", (.98, .80, .42), .38, metal=1.0); P += [cyl("in", (0, 0, 0), r * .84, .079, mat("goldm", (.42, .24, .06), .5, metal=1.0), verts=96), text("YES", (0, 0, .042), r * .72, g2, ext=.014), text("NO", (0, 0, -.042), r * .92, g2, ext=.014, rot=(math.pi, 0, 0))]; return join(P, name)

def spin(o, f, t, loc, r, w=17.0, lean=.10):
    """a coin spinning on its edge: fast turn + slow precession lean, touching the surface at its lowest point"""
    a = w * t; l = lean + .035 * math.sin(t * 1.9); kf(o, f, location=(loc[0] + .10 * math.sin(t * .9), loc[1] + .07 * math.sin(t * 1.27 + 1), loc[2] + r * math.cos(l)), rotation_euler=(math.pi / 2 - l, 0, a))

def gauge(name, loc):
    """an instrument with a dial and a needle (stress)"""
    R = empty(name, loc); bz = M("bez", (.10, .105, .115), .3, metal=1.0); K = [box("gb", (0, .28, 0), (1.9, .5, 1.62), mat("gbox", (.09, .10, .105), .5, bump=.04, bscale=80), .10), cyl("gf", (0, .02, .02), .70, .04, mat("gface", (.78, .75, .66), .6, emit=(.9, .8, .6), es=.22), rot=(math.pi / 2, 0, 0), verts=96), torus("gr", (0, 0, .02), .72, .045, bz, rot=(math.pi / 2, 0, 0), seg=96)]
    tk, rd = M("tk", (.03, .03, .03), .6), M("tkr", (.55, .03, .02), .6)
    for k in range(21): a = math.radians(210 - 12 * k); c, s = math.cos(a), math.sin(a); L_ = .13 if k % 5 == 0 else .07; K.append(rod("t", (.60 * c, -.005, .02 + .60 * s), ((.60 - L_) * c, -.005, .02 + (.60 - L_) * s), .011 if k % 5 == 0 else .006, rd if k > 14 else tk, 6))
    K.append(text("STRESS", (0, -.004, -.30), .15, tk, F7, rot=(math.pi / 2, 0, 0)))
    for o in K: o.parent = R
    N_ = empty(name + "_n"); q = rod("ndl", (0, -.03, -.10), (0, -.03, .54), .014, rd, 8); q.parent = N_; h = cyl("nh", (0, -.03, 0), .055, .04, bz, rot=(math.pi / 2, 0, 0)); h.parent = N_; N_.parent = R; N_.location = (0, 0, .02); return R, N_

T8 = 18.05
def anim_lab(fps, n):
    """18.05-35.0: left, a shock that is certain; right, a 50-50 that never lands. The needles tell which one is worse."""
    xrb.world((.004, .006, .010), 1); box("bench", (0, 0, -.1), (30, 14, .2), mat("bench", (.035, .045, .050), .55, coat=.0, bump=.03, bscale=20), 0); box("wallb", (0, 5.2, 5), (40, .3, 14), mat("wl", (.05, .065, .075), .8, bump=.08, bscale=2), 0)
    # finger electrodes: cuffs with coiled leads running to each side's box
    cu, wr = M("cuff", (.02, .02, .022), .5), M("lead", (.35, .02, .02), .4); bx = mat("bx", (.10, .115, .12), .45, bump=.05, bscale=90)
    G1, N1 = gauge("g1", (-1.35, 1.7, 1.05)); G2, N2 = gauge("g2", (1.35, 1.7, 1.05))
    lampm = mat("lampred", (.25, .01, .01), .15, emit=(1, .03, .015), es=6, coat=1); box("lb", (-1.35, -.55, .20), (1.35, 1.1, .40), bx, .06); cyl("lring", (-1.35, -.55, .42), .36, .06, M("bez", (.10, .105, .115), .3, metal=1.0)); lens = sphere("lampL", (-1.35, -.55, .45), .30, lampm, (1, 1, .85)); pl = xrb.point((-1.35, -.75, 1.05), 20, (1, .05, .03), .25, "lampl")
    plate = cyl("plate", (1.35, -.55, .06), .98, .12, bx, verts=96); torus("pr", (1.35, -.55, .125), .93, .02, M("mint", MINT, .4, emit=MINT, es=3), seg=96, ms=8); c = coin()
    for s, x in ((-1, -1.35), (1, 1.35)):
        tube("w", [(x - .3, .02, .1), (x - .55, .55, .05), (x - .45, 1.05, .05), (x - .3, 1.45, .3)], .030, wr); tube("w2", [(x + .3, .02, .1), (x + .5, .5, .05), (x + .5, 1.0, .05), (x + .3, 1.45, .3)], .030, cu)
    wt = glow("lbl", (.92, .95, 1.0), 1.2); text("100%", (-1.35, -1.50, .20), .46, wt, rot=(math.radians(42), 0, 0)); text("50 / 50", (1.35, -1.86, .20), .46, wt, rot=(math.radians(42), 0, 0))
    F = lambda T: 1 + (T - T8) * fps; es = lampm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(0, n + 2):
        T = T8 + (f - 1) / fps; t = T; on = ss(21.2, 21.6, T); es.default_value = .15 + 6.5 * on; es.keyframe_insert("default_value", frame=f); pl.data.energy = 26 * on; pl.data.keyframe_insert("energy", frame=f)
        spin(c, f, t, (1.35, -.55, .12), .62, w=11.0 + 0 * t)
        a1 = 98 - 60 * ss(21.4, 22.4, T) + 18 * ss(23.2, 25.0, T) + 14 * ss(30.6, 31.8, T) + 1.6 * math.sin(T * 3.1)              # certain: jumps, then settles low
        k = ss(23.4, 24.8, T); k2 = ss(30.5, 31.3, T); a2 = 98 - 70 * k - 82 * k2 + (3 + 9 * k + 5 * k2) * (math.sin(T * 9.7) * .6 + math.sin(T * 15.1 + 1) * .4)   # uncertain: climbs and never rests
        kf(N1, f, rotation_euler=(0, math.radians(-a1), 0)); kf(N2, f, rotation_euler=(0, math.radians(-a2), 0))
    xrb.area((-3.5, -3.5, 5.5), (math.radians(38), 0, math.radians(-40)), 420, (1.0, .86, .70), 5, name="key"); xrb.area((4, -2, 4.5), (math.radians(45), 0, math.radians(55)), 230, (.45, .68, 1.0), 4, name="cool"); xrb.area((0, 4.6, 5), (math.radians(-30), 0, 0), 150, (.5, .8, .9), 5, name="back")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=30, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .9
    P = [((0, -9.9, 4.8), (0, .1, .75)), ((-1.35, -5.6, 2.8), (-1.35, -.05, .66)), ((1.35, -5.6, 2.8), (1.35, -.05, .66)), ((0, -8.8, 3.6), (0, .3, .75)), ((2.5, -5.4, 3.1), (1.42, -.15, .62))]
    def at(T, i): v = Vector(P[0][i]); return v.lerp(Vector(P[1][i]), ease((T - 18.9) / 3.0)).lerp(Vector(P[2][i]), ease((T - 21.9) / 2.9)).lerp(Vector(P[3][i]), ease((T - 24.9) / 3.4)).lerp(Vector(P[4][i]), ease((T - 29.6) / 4.6))
    for f in range(0, n + 2): T = T8 + (f - 1) / fps; kf(cam, f, location=at(T, 0) + Vector((0, .05 * (T - T8), 0))); kf(tgt, f, location=at(T, 1)); kf(fo, f, location=at(T, 1))
    return dict(exposure=.3, bounces=4)

# ------------------------------------------------------------------ back to the screen
T12 = 38.2          # clip start on the film clock; inner times below are written from 39.05
def anim_glass(fps, n):
    """39.05-54.8: the coin spins on the glass, on top of Seen; guesses settle around the phone like snow; it all empties to one blank bubble"""
    bedroom(); p, D = phone(es=1.0); p.location = (0, 0, .10); c = coin(r=.62); c.scale = (.34,) * 3
    dots(D, n, fps, 8.80, 10.30)
    xrb.area((0, -.1, .55), (0, 0, 0), 2.4, (.55, .74, 1.0), .7, "RECTANGLE", 1.4, "spill").rotation_euler = (math.pi, 0, 0); xrb.area((0, 0, 3.2), (0, 0, 0), 18, (.6, .76, 1.0), 2.5, name="top"); xrb.area((-2, 2.2, 1.6), (math.radians(-60), 0, math.radians(-140)), 14, (1, .75, .45), 1.2, name="coinrim")
    pp = mat("slip", (.80, .77, .68), .85); ink = mat("inks", (.02, .018, .018), .8); rg = random.Random(11); G = ["they hate me", "I said too much", "they're with someone", "they showed everyone", "it's over", "they're laughing", "I ruined it", "they never cared", "they're mad"]
    slot = [(-.77, .52), (.78, .30), (-.78, -.28), (.78, -.42), (-.60, 1.02), (.58, 1.00), (-.68, -.95), (.70, -1.02), (0, 1.36)]
    for i, (g, (x, y)) in enumerate(zip(G, slot)):
        s = empty("slip"); b = slab("sl", .70, .15, .01, 0, .006, pp); tx = text(g, (0, 0, .0075), .072, ink, F5); b.parent = tx.parent = s; t0 = 3.35 + i * .30; rz = rg.uniform(-.4, .4); ph = rg.uniform(0, 6)
        for f in range(0, n + 2):
            t = (f - 1) / fps - .85; u = max(0, min(1, (t - t0) / 1.9)); e = 1 - (1 - u) ** 2; q = 1 - e; go = ss(9.6 + i * .05, 11.0 + i * .05, t)      # they fall like paper, later blow away
            kf(s, f, location=(x + .30 * q * math.sin(ph + u * 7) + go * go * (3.6 if x >= 0 else -3.6), y + .15 * q + .4 * go, .13 + 2.6 * q + 1.2 * go), rotation_euler=(.7 * q * math.sin(u * 9 + ph) + 1.2 * go, .8 * q * math.cos(u * 8 + ph), rz + q * 1.2 + go))
    bl = slab("blank", .40, .13, .058, .0822, .0830, glow("blank", (.30, .34, .40), .5), (-.12, -.20, 0)); bl.parent = p; em = bpy.data.materials["blank"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(0, n + 2):
        t = (f - 1) / fps - .85; spin(c, f, t + 39.05, (.16, -.10, .184), .211, w=11.0); go = ss(8.9, 9.9, t); l = c.location.copy(); kf(c, f, location=(l.x, l.y, l.z + 2.4 * go * go))
        a = ss(11.9, 12.7, t); kf(bl, f, scale=(max(a, .001), max(a, .001), 1), location=(-.12, -.20, 0 if a > .01 else -.3)); em.default_value = .5 + .12 * math.sin(t * 2.6); em.keyframe_insert("default_value", frame=f)
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=36, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .5
    P = [((.70, -1.75, 1.05), (.10, .02, .20)), ((.10, -1.9, 4.2), (0, .10, .1)), ((-.06, -1.0, 1.55), (-.02, -.10, .16))]
    def at(t, i): return Vector(P[0][i]).lerp(Vector(P[1][i]), ease((t + 2.6) / 8.8)).lerp(Vector(P[2][i]), ease((t - 5.6) / 11.2))
    for f in range(0, n + 2): t = (f - 1) / fps - .85; kf(cam, f, location=at(t, 0)); kf(tgt, f, location=at(t, 1)); kf(fo, f, location=at(t, 1))
    return dict(exposure=.75, bounces=4)
