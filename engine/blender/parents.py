"""xr064 'You've probably already used up most of your time with your parents.' (ATUS family time by age; Fredrickson &
Carstensen 1990: anticipated endings make people choose family, 35% -> 80%). Blender-first, real animation, no human figures.
Units: 1 = 10 cm (phone 0.76 x 1.56, kitchen table top at z = 0). Motif: an hourglass whose top you cannot see.
  call      0-6.75     a phone ringing on a night kitchen table: Mom. Nobody picks up -> Missed call
  table     6.75-14.95 the family table in afternoon light, a wall clock racing; then it empties and goes cold
  days      14.95-25.2 thirty years as calendar tiles; ten warm days a year; the 300 gather and don't fill one year
  dark      25.2-32.6  the hourglass on the table: the bottom full, the top lost in the dark (under the brand sting)
  study     32.6-45.9  two glass tubes and 100 marbles: family 35 / someone else 65; a moving box arrives; 80 / 20
  sand      45.9-53.8  the camera rises up the hourglass: light finds the top; almost empty
  back      53.8-57.84 the phone again: Calling Mom... and it is picked up out of frame
"""
import bpy, math, random, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb
from xrb import mat, empty, tube
from crossing import M, box, sphere, cyl, torus, rod, mesh, join, link, kf, ease, ss, MINT
from seen import text, glow, slab, F5, F7

def wood2(name, c1, c2, scale=1.0, rough=.42, coat=.15):
    """long-grain wood: noise stretched along the planks (streaks, no rings, no bands -> no moire or zigzag) + fine fibre"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2 * scale, .06 * scale, 2.2 * scale)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .62; nz.inputs["Distortion"].default_value = .6
    m2 = nt.nodes.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value = (9 * scale, .25 * scale, 9 * scale)
    fz = nt.nodes.new("ShaderNodeTexNoise"); fz.inputs["Scale"].default_value = 6; fz.inputs["Detail"].default_value = 8
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "FLOAT"; mx.inputs["Factor"].default_value = .3
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = .32; ramp.color_ramp.elements[1].position = .68
    ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], nz.inputs["Vector"]); L(tc.outputs["Object"], m2.inputs["Vector"]); L(m2.outputs["Vector"], fz.inputs["Vector"])
    L(nz.outputs["Fac"], mx.inputs[2]); L(fz.outputs["Fac"], mx.inputs[3]); L(mx.outputs[0], ramp.inputs["Fac"]); L(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough - .08; rr.inputs["To Max"].default_value = rough + .1; L(fz.outputs["Fac"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .03; L(fz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = coat; return m

def lin(a, b, x): return max(0.0, min(1.0, (x - a) / (b - a)))

def camkeys(fps, cam, tgt, fo, K):
    """smooth camera: keys only at the given times [(t, cam_loc, target_loc)], Bezier with auto-clamped handles (no bumps)"""
    for t, c, g in K:
        f = 1 + t * fps
        for o, v in ((cam, c), (tgt, g), (fo, g)): o.location = Vector(v); o.keyframe_insert("location", frame=f)
    for o in (cam, tgt, fo):
        for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

# ------------------------------------------------------------------ the phone (incoming call / calling)
def call_phone(mode="in", es=1.0):
    """mode in: incoming call from Mom (accept + decline), missed: missed call, out: Calling Mom... (end button).
    returns root and a dict of animatable parts. Screen built from geometry (sharp in macro)."""
    root = empty("phone"); K = []; P = {}
    fr = mat("phframe", (.62, .60, .58), .22, metal=1.0); K.append(slab("body", .76, 1.56, .115, 0, .08, fr)); K[-1].modifiers.new("b", "BEVEL").width = .012
    K.append(slab("glassb", .735, 1.535, .105, .0801, .0815, mat("phblack", (.004, .004, .005), .06, coat=1)))
    bg = mat("callbg", (.02, .02, .03), .5, emit=(.030, .026, .034), es=1.0 * es); K.append(slab("screen", .70, 1.50, .09, .0816, .0820, bg))
    wh = glow("uiw", (.95, .95, .97), 1.6 * es); gy = glow("uig", (.62, .60, .60), 1.0 * es); z = .0832
    K.append(text("9:41", (-.27, .70, z), .036, wh, F7, align="LEFT")); K.append(slab("notch", .20, .045, .022, .0822, .0828, mat("nt", (0, 0, 0), .4), (0, .705, 0)))
    av = cyl("ava", (0, .40, .0826), .15, .0012, glow("uia", (.55, .42, .36), .6 * es), verts=64); K.append(av); K.append(text("M", (0, .40, z + .0008), .15, wh, F7))
    K.append(text("Mom", (0, .08, z), .135, wh, F7, name="momname"))
    sub = {"in": "", "missed": "Missed call", "out": "calling...", "conn": "00:01"}
    T = {k: text(v, (0, -.04, z), .060 if k in ("missed", "conn") else .048, glow("uir", (1.0, .42, .38), 1.4 * es) if k == "missed" else (glow("uicon", (.45, .95, .55), 1.4 * es) if k == "conn" else gy), F5, name="sub_" + k) for k, v in sub.items()}
    for k, o in T.items(): K.append(o); o.hide_render = k != mode
    P["sub"] = T
    ring = torus("ring", (0, .40, .0828), .17, .004, glow("uiring", (.95, .95, .97), 1.2 * es), seg=96, ms=6); K.append(ring); P["ring"] = ring
    red, green = glow("uired", (.95, .12, .10), .75 * es), glow("uigreen", (.10, .80, .25), .75 * es)
    def button(name, x, m, rot):
        b = empty(name); c = cyl(name + "c", (0, 0, .0826), .105, .0012, m, verts=64); c.parent = b
        h = handset(name + "h", wh); h.parent = b; h.rotation_euler = (0, 0, rot); h.location = (0, 0, .0834); b.location = (x, -.50, 0); return b
    P["decline"] = button("decline", -.2, red, math.radians(135)); P["accept"] = button("accept", .2, green, math.radians(0)); P["end"] = button("end", 0, red, math.radians(135))
    K += [P["decline"], P["accept"], P["end"]]
    for k in ("decline", "accept"):
        for c in P[k].children: c.hide_render = mode != "in"
    for c in P["end"].children: c.hide_render = mode != "out"
    for o in K: o.parent = root
    return root, P

def handset(name, m):
    """a classic handset glyph: two ear cups on an arc (flat, white)"""
    pts = []; n = 24
    for i in range(n + 1): a = math.radians(200 + 140 * i / n); pts.append((.042 * math.cos(a), .042 * math.sin(a) + .03, 0))
    o = tube(name, pts, .0085, m); o.data.bevel_resolution = 2
    for s in (0, -1):
        p = Vector(pts[s]); c = cyl(name + "cup", (p.x, p.y, 0), .016, .002, m, verts=24); c.scale = (1, .75, 1); c.parent = o; c.location = (p.x, p.y - .004, 0)
    return o

def set_mode(P, f, mode):
    for k, o in P["sub"].items(): o.hide_render = k != mode; o.keyframe_insert("hide_render", frame=f)
    for k in ("decline", "accept"):
        for c in P[k].children:
            c.hide_render = mode != "in"; c.keyframe_insert("hide_render", frame=f)
            for g in c.children: g.hide_render = mode != "in"; g.keyframe_insert("hide_render", frame=f)
    for c in P["end"].children:
        c.hide_render = mode not in ("out", "conn"); c.keyframe_insert("hide_render", frame=f)
        for g in c.children: g.hide_render = mode not in ("out", "conn"); g.keyframe_insert("hide_render", frame=f)

# ------------------------------------------------------------------ the night kitchen
def mug(loc, col=(.55, .12, .08)):
    g = empty("mug"); c = mat("mugc", col, .25, coat=.6); body = cyl("mugb", (0, 0, .48), .40, .96, c, verts=64); xrb.smooth(body)
    inner = cyl("mugi", (0, 0, .93), .36, .06, mat("coffee", (.03, .015, .008), .08, coat=1), verts=64); h = torus("mugh", (.46, 0, .5), .2, .05, c, rot=(math.pi / 2, 0, 0), seg=40, ms=12)
    for o in (body, inner, h): o.parent = g
    g.location = loc; return g

def keys(loc):
    g = empty("keys"); st = M("steel", (.7, .7, .72), .25, metal=1.0); r = torus("kr", (0, 0, .03), .22, .025, st, seg=48, ms=8); r.parent = g
    for k, (a, L) in enumerate(((.3, .62), (-.25, .55))):
        kk = empty("key"); b = box("kb", (0, 0, .02), (.20, .26, .03), M("brass", (.75, .55, .22), .3, metal=1.0), .02); bl = box("kbl", (0, .3, .02), (.07, L * .7, .018), b.data.materials[0], .005)
        b.parent = bl.parent = kk; kk.parent = g; kk.location = (.22 * math.cos(a + 1.6), .22 * math.sin(a + 1.6), 0); kk.rotation_euler = (0, 0, a)
    g.location = loc; return g

def kitchen(lamp=1.0):
    xrb.world((.004, .005, .009), 1.0)
    top = box("table", (0, 0, -.25), (60, 34, .5), wood2("tablew", (.11, .055, .028), (.24, .13, .065), 1.0), .04)
    wall = mat("kwall", (.10, .085, .07), .85, bump=.05, bscale=3); box("wall", (0, 24, 10), (90, .5, 40), wall, 0)
    box("pane", (-9, 23.6, 13), (14, .1, 14), glow("kpane", (.03, .05, .10), .6), 0)
    for x in (-16, -9, -2): box("wf", (x, 23.3, 13), (.5, .4, 14.5), M("frame", (.75, .72, .66), .5), .05)
    for zz in (6, 13, 20): box("wfh", (-9, 23.3, zz), (14.5, .4, .5), M("frame", (.75, .72, .66), .5), .05)
    rg = random.Random(5)
    for k in range(30): sphere("bk", (rg.uniform(-15, -3), 23.8, rg.uniform(7, 19)), rg.uniform(.12, .3), glow(f"kbk{k}", rg.choice([(1, .62, .3), (1, .8, .55), (.55, .7, 1)]), rg.uniform(2, 6)), seg=12)
    # counter and a fridge with a child's drawing on it (warm life in the background, out of focus)
    box("counter", (14, 19, -4), (24, 8, 9), M("cab", (.16, .18, .17), .45), .2); box("ctop", (14, 19, .55), (24.4, 8.4, .5), M("stone", (.30, .29, .27), .3, coat=.3), .05)
    fr = box("fridge", (-24, 18, 2), (11, 9, 26), M("fridgem", (.78, .78, .76), .3, coat=.4), .6)
    paper = mat("drawing", (.88, .86, .80), .8); box("drawp", (-24, 13.45, 6), (3.2, .05, 4.2), paper, 0)
    for c, (x, z_, r) in zip([(.9, .55, .05), (.15, .45, .85), (.85, .15, .2)], ((-24.8, 7.2, .55), (-23.3, 5.6, .7), (-24.4, 4.9, .45))): cyl("crayon", (x, 13.40, z_), r, .02, M("cray" + str(r), c, .7), rot=(math.pi / 2, 0, 0))
    box("magnet", (-24, 13.38, 8.05), (.5, .1, .5), M("mag", (.85, .2, .2), .3), .1)
    # pendant lamp over the table: the only warm light
    shade = mat("shade", (.08, .06, .05), .4, metal=.6); cyl("cord", (0, 2, 26), .03, 26, M("cordm", (.02, .02, .02), .5))
    bpy.ops.mesh.primitive_cone_add(radius1=3.2, radius2=.6, depth=2.4, location=(0, 2, 13.5), vertices=64); sh = bpy.context.object; sh.data.materials.append(shade); sh.modifiers.new("t", "SOLIDIFY").thickness = .06
    bb = sphere("bulb", (0, 2, 12.6), .55, glow("bulbm", (1, .78, .5), 6 * lamp)); bb.visible_glossy = False; sh.visible_glossy = False
    L = xrb.spot((0, 2, 12.3), (0, 0, 0), 6500 * lamp, (1.0, .76, .48), 70, .9, .6, "pendant"); L.visible_glossy = False; xrb.area((-9, 21, 13), (math.radians(-70), 0, 0), 60, (.35, .5, 1.0), 12, name="window")
    return L

def buzz(t, on):
    """phone vibration: bursts of 0.9 s every 1.7 s while on(t)"""
    if not on: return 0.0
    ph = t % 1.7; return 1.0 if ph < .9 else 0.0

def anim_call(fps, n):
    """0-6.75: 'Mom' is calling. It buzzes on the table and nobody picks up; at 6.1 s it becomes a missed call"""
    kitchen(); mug((-3.4, 4.0, 0)); keys((2.6, .9, 0)); p, P = call_phone("in"); p.rotation_euler = (0, 0, math.radians(-8))
    MISS = 6.1; ring = P["ring"]
    for f in range(0, n + 2):
        t = (f - 1) / fps; b = buzz(t, t < MISS - .15); w = b * math.sin(t * 2 * math.pi * 31)
        kf(p, f, location=(.006 * w, .004 * math.sin(t * 2 * math.pi * 23) * b, 0), rotation_euler=(0, 0, math.radians(-8) + .010 * w))
        u = (t % 1.1) / 1.1; s = 1 + .2 * u if t < MISS else 1.0; kf(ring, f, scale=(s, s, 1)); ring.hide_render = t >= MISS; ring.keyframe_insert("hide_render", frame=f)
        set_mode(P, f, "in" if t < MISS else "missed")
        a = ring.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; a.default_value = 1.2 * (1 - u) if t < MISS else 0; a.keyframe_insert("default_value", frame=f)
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=40, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .55
    A, B = ((.9, -3.0, 3.3), (0, .1, .05)), ((.25, -1.55, 2.55), (0, .02, .05))
    for f in range(0, n + 2):
        u = ease(((f - 1) / fps + .4) / (n / fps + 1.2)); kf(cam, f, location=Vector(A[0]).lerp(Vector(B[0]), u)); kf(tgt, f, location=Vector(A[1]).lerp(Vector(B[1]), u)); kf(fo, f, location=(0, .1, .08))
    return dict(exposure=.35, bounces=4)

def anim_back(fps, n):
    """53.8-57.84: same table, same phone as frame 0. Calling Mom... and on 55.95 it connects (green 00:01, then 00:02). Gentle push in."""
    kitchen(); mug((-3.4, 4.0, 0)); keys((2.6, .9, 0)); p, P = call_phone("out"); p.rotation_euler = (0, 0, math.radians(-8))
    CON = 2.15; c2 = text("00:02", (0, -.04, .0832), .060, bpy.data.materials["uicon"], F5, name="sub_conn2"); c2.parent = p; c1 = P["sub"]["conn"]
    for f in range(0, n + 2):
        t = (f - 1) / fps; set_mode(P, f, "out" if t < CON else "conn")
        c1.hide_render = not (CON <= t < CON + 1.0); c1.keyframe_insert("hide_render", frame=f); c2.hide_render = t < CON + 1.0; c2.keyframe_insert("hide_render", frame=f)
        e = P["sub"]["out"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; e.default_value = 1.0 * (.65 + .35 * math.sin(t * 4.5)); e.keyframe_insert("default_value", frame=f)
        ring = P["ring"]; u = (t % 1.1) / 1.1; kf(ring, f, scale=(1 + .2 * u, 1 + .2 * u, 1)) if t < CON else kf(ring, f, scale=(1, 1, 1)); ring.hide_render = t >= CON; ring.keyframe_insert("hide_render", frame=f)
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=40, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo", (0, .1, .08)); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .6
    A, B = ((.9, -3.0, 3.3), (0, .1, .05)), ((.3, -1.75, 2.65), (0, .05, .05))   # starts on frame 0's framing (raccord), ends close on 00:02
    for f in range(0, n + 2): u = ease(((f - 1) / fps + .2) / (n / fps + .4)); kf(cam, f, location=Vector(A[0]).lerp(Vector(B[0]), u)); kf(tgt, f, location=Vector(A[1]).lerp(Vector(B[1]), u))
    return dict(exposure=.35, bounces=4)

# ------------------------------------------------------------------ the family table
def plate(loc, m, r=1.3):
    g = empty("plate"); a = cyl("pl", (0, 0, .04), r, .08, m, verts=72); b = torus("plr", (0, 0, .09), r * .9, .07, m, seg=72, ms=10); c = cyl("plin", (0, 0, .085), r * .62, .01, m, verts=72)
    for o in (a, b, c): o.parent = g
    g.location = loc; return g

def glass(loc, h=1.5, r=.36, fill=.5, juice=None):
    g = empty("glass"); gm = M("glassm", (.9, .95, 1.0), .03, trans=1.0, coat=0)
    o = cyl("gl", (0, 0, h / 2), r, h, gm, verts=48); o.modifiers.new("t", "SOLIDIFY").thickness = -.03; o.parent = g
    if fill: lq = cyl("lq", (0, 0, h * fill / 2 + .03), r * .9, h * fill, M("juice" if juice else "water", juice or (.8, .9, 1.0), .05, trans=.9 if not juice else .3), verts=48); lq.parent = g
    g.location = loc; return g

def chair(loc, rz, wood):
    g = empty("chair"); P = [box("seat", (0, 0, -3.2), (4.4, 4.2, .35), wood, .08)]
    for sx in (-1.9, 1.9):
        for sy in (-1.8, 1.8): P.append(box("leg", (sx, sy, -5.35), (.35, .35, 4.3), wood, .05))
        P.append(box("post", (sx, 1.85, .4), (.35, .35, 7.2), wood, .05))
    for zz in (2.4, 3.6): P.append(box("rail", (0, 1.85, zz), (3.9, .3, .45), wood, .05))
    for o in P: o.parent = g
    g.location = loc; g.rotation_euler = (0, 0, rz); return g

def anim_table(fps, n):
    """6.75-14.95: four places in warm afternoon light, the wall clock racing through the hours.
    From 'Then you move out' (11.56 film = 4.81 here) the places are cleared one by one and the light goes cold by 'crashes' (13.69 = 6.94)."""
    xrb.world((.006, .007, .010), 1.0); wood = wood2("tbw", (.28, .16, .08), (.46, .29, .15), 1.0, .38, .3)
    box("table", (0, 0, -.25), (40, 18, .5), wood, .05)
    for sx in (-18, 18):
        for sy in (-7.5, 7.5): box("tleg", (sx, sy, -3.9), (1.0, 1.0, 7.2), wood, .05)
    cloth = xrb.fabric("runner", (.62, .14, .10), 140, .08, .5); box("runner", (0, 0, .02), (38, 4.5, .04), cloth, .01)
    box("floor", (0, 0, -7.5), (200, 200, .2), xrb.wood("floor", (.20, .12, .06), (.26, .16, .08), 7, .6), 0); wl = mat("dwall", (.55, .45, .34), .85, bump=.04, bscale=3); box("wall", (0, 20, 10), (120, .5, 60), wl, 0)
    box("winb", (-14, 19.6, 6), (16, .2, 18), glow("dwin", (1.0, .85, .62), .8), 0)
    for x in (-22, -14, -6): box("wf2", (x, 19.3, 6), (.6, .5, 18.6), M("frame2", (.9, .88, .82), .5), .05)
    # wall clock with racing hands
    cg = empty("clock"); cg.location = (12, 19.6, 13); cg.rotation_euler = (math.pi / 2, 0, 0)
    cyl("cface", (0, 0, 0), 3.2, .3, M("cfm", (.92, .90, .84), .6), verts=96).parent = cg; torus("crim", (0, 0, .15), 3.25, .22, M("crm", (.18, .10, .05), .4), seg=96, ms=10).parent = cg
    for k in range(12): a = 2 * math.pi * k / 12; b = box("tick", (2.7 * math.sin(a), 2.7 * math.cos(a), .18), (.14, .45 if k % 3 == 0 else .25, .04), M("ink2", (.05, .05, .05), .6), 0, rot=(0, 0, -a)); b.parent = cg
    hh = empty("hh"); hh.parent = cg; hh.location = (0, 0, .22); box("hhand", (0, .8, 0), (.22, 1.8, .05), M("ink2", (.05, .05, .05), .6), .02).parent = hh
    mh = empty("mh"); mh.parent = cg; mh.location = (0, 0, .26); box("mhand", (0, 1.2, 0), (.14, 2.6, .05), M("ink2", (.05, .05, .05), .6), .02).parent = mh
    china = mat("china", (.92, .91, .88), .25, coat=.5); kid = M("kidcup", (.15, .55, .85), .35, coat=.3)
    places = [(-12, -4.2), (0, -4.2), (12, -4.2), (-6, 4.6), (6, 4.6)]
    items = []
    for i, (x, y) in enumerate(places[:4]):
        g = empty(f"place{i}"); pl = plate((0, 0, 0), china); pl.parent = g
        fk = box("fork", (-2.0, 0, .05), (.18, 2.4, .05), M("steel", (.7, .7, .72), .25, metal=1.0), .02); fk.parent = g; kn = box("knife", (2.0, 0, .05), (.22, 2.6, .05), M("steel", (.7, .7, .72), .25, metal=1.0), .02); kn.parent = g
        if i == 1: c = cyl("sippy", (1.9, 2.0, .7), .42, 1.4, kid, verts=40); c.parent = g; l = cyl("lid", (1.9, 2.0, 1.45), .45, .14, M("lidm", (.95, .75, .15), .4), verts=40); l.parent = g
        else: gg = glass((1.9, 2.0, 0), juice=(.95, .55, .12) if i == 2 else None); gg.parent = g
        g.location = (x, y, 0); items.append(g)
    nb = empty("notebook"); box("nbk", (0, 0, .08), (3.4, 4.4, .16), M("nbcov", (.85, .35, .12), .5), .03).parent = nb; box("nbp", (.05, 0, .17), (3.2, 4.2, .02), M("nbpage", (.9, .88, .82), .8), 0).parent = nb
    nb.location = (-6, 4.0, 0); nb.rotation_euler = (0, 0, .25); items.append(nb)
    bowl = empty("bowlg"); b = cyl("bowl", (0, 0, .7), 2.2, 1.4, china, verts=72); b.modifiers.new("t", "SOLIDIFY").thickness = -.1; b.parent = bowl
    for k in range(6): a = k * 1.05; sphere("fruit", (1.1 * math.cos(a), 1.1 * math.sin(a), 1.3), .75, M(f"fr{k%3}", [(.85, .25, .1), (.95, .65, .1), (.45, .7, .15)][k % 3], .45, coat=.3)).parent = bowl
    bowl.location = (6, 4.6, 0); items.append(bowl)
    W = [wood]; ch = [chair((x, -9.8 + (0 if y < 0 else 19.6), 0), 0 if y > 0 else math.pi, wood) for x, y in places[:4]]
    # light: a sun through the window, warm, that sinks and turns blue when the house empties
    sun = xrb.area((-14, 18.5, 9), (math.radians(-62), 0, math.radians(180)), 16000, (1.0, .78, .50), 12, "RECTANGLE", 16, name="sun"); fill = xrb.area((10, -28, 18), (math.radians(55), 0, 0), 900, (1.0, .9, .8), 16, name="fill")
    blue = xrb.area((0, -10, 30), (0, 0, 0), 0, (.35, .5, 1.0), 30, name="dusk"); wm = bpy.data.materials["dwin"].node_tree.nodes["Principled BSDF"]
    OUT, CR = 4.81, 6.94
    order = [0, 4, 2, 5, 3]          # who leaves first (place 1 = the kid's place stays to the end, alone)
    for f in range(0, n + 2):
        t = (f - 1) / fps; hrs = 6.0 * t * (1 - .6 * ss(OUT, CR, t)); kf(mh, f, rotation_euler=(0, 0, -2 * math.pi * hrs)); kf(hh, f, rotation_euler=(0, 0, -2 * math.pi * hrs / 12 - 1.2))
        c = ss(OUT, CR + .2, t); sun.data.energy = 2600 * (1 - .85 * c); sun.data.keyframe_insert("energy", frame=f); fill.data.energy = 900 * (1 - .55 * c); fill.data.keyframe_insert("energy", frame=f)
        blue.data.energy = 500 * c; blue.data.keyframe_insert("energy", frame=f)
        wm.inputs["Emission Color"].default_value = (1 - .8 * c, .85 - .65 * c, .62 - .25 * c, 1); wm.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
    # clearing: each place lifts away upward (someone takes it) - eased, staggered
    base = {g.name: g.location.copy() for g in items}
    for j, i in enumerate(order):
        g = items[i]; b0 = base[g.name]
        for f in range(0, n + 2):
            t = (f - 1) / fps; u = ss(OUT + .15 + j * .36, OUT + 1.05 + j * .36, t); kf(g, f, location=(b0.x, b0.y + 3 * u, b0.z + 26 * u * u), rotation_euler=(0, 0, g.rotation_euler.z))
    for k, c in enumerate(ch):
        if k == 1: continue
        b0 = c.location.copy(); j = [0, 1, 2, 4][k] if k < 4 else 0
        for f in range(0, n + 2): t = (f - 1) / fps; u = ss(OUT + .3 + k * .3, OUT + 1.1 + k * .3, t); kf(c, f, location=(b0.x, b0.y + (2.2 if b0.y < 0 else -2.2) * u, b0.z))
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=32, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 1.6
    P = [((-20, -24, 14), (-4, 0, 1)), ((-6, -22, 11), (2, 2, 2)), ((2, -16, 9.5), (0, -2.5, .5))]
    def at(t, i): return Vector(P[0][i]).lerp(Vector(P[1][i]), ease((t + .4) / 5.2)).lerp(Vector(P[2][i]), ease((t - 4.6) / 4.2))
    for f in range(0, n + 2): t = (f - 1) / fps; kf(cam, f, location=at(t, 0)); kf(tgt, f, location=at(t, 1)); kf(fo, f, location=at(t, 1))
    return dict(exposure=.6, bounces=4)

# ------------------------------------------------------------------ thirty years of days
T3 = 14.95
def anim_days(fps, n):
    """14.95-25.2: 30 calendars (one per year, 14 x 26 day tiles). On 'ten days a year' ten tiles of each year light up warm;
    the camera rises to see all 30 years; on 'three hundred days' the 300 warm tiles fly up and pack into ONE year's grid,
    which they cannot fill (64 slots stay dark): 'not even one year'."""
    xrb.world((.002, .003, .006), 1.0)
    C, R, s, gap = 7, 53, 1.0, .22; NDAY = 365; bw, bd = C * (s + gap), R * (s + gap); BX, BY = 10, 3; pad = 4.0
    W, D = BX * (bw + pad), BY * (bd + pad); org = Vector((-W / 2 + pad / 2, -D / 2 + pad / 2, 0))
    dark = mat("tile", (.16, .17, .19), .5, coat=.2); warm = mat("warm", (.16, .17, .19), .5, emit=(1.0, .62, .30), es=0.0)
    rg = random.Random(64); V, F = [], []; lit = []
    def tilebox(cx, cy, h=.18):
        b = len(V); x0, x1, y0, y1 = cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2
        V.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)])
        F.extend([(b+4, b+5, b+6, b+7), (b, b+1, b+5, b+4), (b+1, b+2, b+6, b+5), (b+2, b+3, b+7, b+6), (b+3, b, b+4, b+7)])
    for yb in range(BY):
        for xb in range(BX):
            o = org + Vector((xb * (bw + pad), yb * (bd + pad), 0)); pick = set(rg.sample(range(NDAY), 10))
            for i in range(NDAY):
                cx, cy = o.x + (i % C) * (s + gap) + s / 2, o.y + (R - 1 - i // C) * (s + gap) + s / 2
                if i in pick: lit.append(((yb * BX + xb), Vector((cx, cy, 0))))
                else: tilebox(cx, cy)
    mesh("days", V, F, [dark])
    # block frames: a thin raised rim per year so each reads as one calendar
    rim = M("rim", (.11, .12, .13), .4, metal=.3)
    for yb in range(BY):
        for xb in range(BX):
            o = org + Vector((xb * (bw + pad), yb * (bd + pad), 0)); c = o + Vector((bw / 2 - gap / 2, bd / 2 - gap / 2, 0))
            for (dx, dy, sx, sy) in ((0, bd / 2 + .5, bw + 1.4, .25), (0, -bd / 2 - .5, bw + 1.4, .25), (bw / 2 + .5, 0, .25, bd + 1.4), (-bw / 2 - .5, 0, .25, bd + 1.4)):
                box("rim", (c.x + dx, c.y + dy, .12), (sx, sy, .24), rim, 0)
    box("floor", (0, 0, -.1), (W * 3, D * 3, .2), mat("dfloor", (.012, .013, .016), .7), 0)
    # target: one year's grid floating above the middle, outlined in X-Ray mint
    tgt_c = Vector((0, -D * .18, 18.0)); mint = M("mintl", MINT, .4, emit=MINT, es=4)
    slots = [tgt_c + Vector(((i % C) * (s + gap) - bw / 2 + s / 2, (R - 1 - i // C) * (s + gap) - bd / 2 + s / 2, 0)) for i in range(NDAY)]
    frame = empty("yearframe")
    for (dx, dy, sx, sy) in ((0, bd / 2 + .3, bw + .8, .12), (0, -bd / 2 - .3, bw + .8, .12), (bw / 2 + .3, 0, .12, bd + .8), (-bw / 2 - .3, 0, .12, bd + .8)):
        box("yf", (dx - gap / 2, dy - gap / 2, 0), (sx, sy, .08), mint, 0).parent = frame
    emp = mat("slot", (.012, .014, .016), .6); edge = mat("slotedge", (.02, .05, .05), .5, emit=MINT, es=.0); es_ = edge.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i in range(300, NDAY):     # an empty day: a dark recess with a thin mint outline
        c_ = slots[i] - tgt_c; o = box("es", (0, 0, 0), (s * .92, s * .92, .03), emp, 0); o.parent = frame; o.location = c_ + Vector((0, 0, -.06))
        for (dx, dy, sx, sy) in ((0, .47, .96, .05), (0, -.47, .96, .05), (.47, 0, .05, .96), (-.47, 0, .05, .96)):
            e_ = box("ee", (0, 0, 0), (sx, sy, .035), edge, 0); e_.parent = frame; e_.location = c_ + Vector((dx, dy, -.04))
    frame.location = tgt_c
    # the warm tiles: one object each, lighting at 'ten' (18.13), flying at 'three hundred' (21.4)
    order = sorted(range(len(lit)), key=lambda k: (lit[k][1] - tgt_c).length)
    TEN, FLY = 18.13 - T3, 21.25 - T3
    tiles = []
    for k, (yr, p) in enumerate(lit): o = box("lt", (0, 0, 0), (s, s, .18), warm, 0); o.location = p; tiles.append(o)
    wn = warm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; fr_s = []
    for f in range(0, n + 2):
        t = (f - 1) / fps; wn.default_value = .8 * ss(TEN - .1, TEN + .5, t); wn.keyframe_insert("default_value", frame=f); bc = warm.node_tree.nodes["Principled BSDF"].inputs["Base Color"]; q_ = ss(TEN - .1, TEN + .5, t); bc.default_value = (.16 + .74 * q_, .17 + .38 * q_, .19 + .06 * q_, 1); bc.keyframe_insert("default_value", frame=f)
        a = ss(FLY + 1.3, FLY + 2.2, t); kf(frame, f, scale=(max(a, .001),) * 3); es_.default_value = 1.2 * ss(23.4 - T3, 24.0 - T3, t) * (1 + .25 * math.sin(t * 6)); es_.keyframe_insert("default_value", frame=f)
    for j, k in enumerate(order):
        o = tiles[k]; p0 = lit[k][1]; p1 = slots[j]; d0 = FLY + .004 * j; d1 = d0 + 1.25
        mid = (p0 + p1) / 2 + Vector((0, 0, 6 + 4 * random.Random(j).random()))
        for f in range(0, n + 2):
            t = (f - 1) / fps; u = ss(d0, d1, t)
            q = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * mid + u * u * p1
            kf(o, f, location=q, rotation_euler=(math.sin(u * math.pi) * .9, 0, math.sin(u * math.pi) * 1.3 * (1 if j % 2 else -1)))
    xrb.area((0, -D * .4, 60), (math.radians(20), 0, 0), 30000, (.55, .65, .85), 90, name="top"); xrb.area((W, D, 25), (math.radians(-60), 0, math.radians(135)), 600, (.35, .5, 1.0), 30, name="rimL")
    pl = xrb.point((0, -D * .18, 22), 0, (1, .65, .35), 4, "glow")
    for f in range(0, n + 2): t = (f - 1) / fps; pl.data.energy = 1200 * ss(FLY + .8, FLY + 2.0, t); pl.data.keyframe_insert("energy", frame=f)
    tg = empty("aim"); cam = xrb.camera((0, 0, 0), tg, lens=30, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 2.8
    c0 = org + Vector((4 * (bw + pad) + bw / 2, 1 * (bd + pad) + bd / 2, 0))   # a middle year
    camkeys(fps, cam, tg, fo, [(-.2, c0 + Vector((-4, -26, 13)), c0 + Vector((0, 2, 0))),
                               (6.8, Vector((0, -112, 108)), Vector((0, -10, 2))), (10.5, Vector((0, -122, 118)), tgt_c + Vector((0, 1, -1)))])
    for t, L in ((-.2, 30), (7.0, 30), (10.5, 74)): cam.data.lens = L; cam.data.keyframe_insert("lens", frame=1 + t * fps)
    return dict(exposure=0.0, bounces=3)

# ------------------------------------------------------------------ the hourglass
def lathe(name, prof, m, seg=96, cap=True):
    V, F = [], []; N = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        for j in range(N - 1): a, b = i * N + j, ((i + 1) % seg) * N + j; F.append((a, b, b + 1, a + 1))
    if cap: V += [(0, 0, prof[0][1]), (0, 0, prof[-1][1])]; c0, c1 = len(V) - 2, len(V) - 1; F += [(((i + 1) % seg) * N, i * N, c0) for i in range(seg)] + [(i * N + N - 1, ((i + 1) % seg) * N + N - 1, c1) for i in range(seg)]
    return mesh(name, V, F, [m], sm=True)

def bulb_r(z, H=1.0, R=.62, neck=.045):
    """inner radius of the glass at height z (0 = neck, +-H = ends)"""
    u = min(1, abs(z) / H); return neck + (R - neck) * math.sin(min(1, u * 1.08) * math.pi / 2) ** 1.6 * (1 - .25 * max(0, u - .85) / .15)

def hourglass(level_top=.25, level_bot=.8):
    """returns root, top-sand cutter, bottom-sand cutter, mound, stream. Height 2.0 + caps (units: 10 cm -> ~26 cm)."""
    G = empty("hg"); H = 1.0
    gm = mat("hglass", (.95, .97, 1.0), .02, trans=1.0); gm.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.12; sand = mat("sand", (.78, .55, .30), .95, bump=.25, bscale=300, spec=.15)
    zs = [k / 40 * 2 * H - H for k in range(41)]; outer = [(bulb_r(z) + .03, z) for z in zs]
    g = lathe("glass", outer, gm, cap=False); g.modifiers.new("t", "SOLIDIFY").thickness = .010; g.parent = G; g.visible_shadow = False
    inner = [(bulb_r(z) * .985, z) for z in zs]
    top = lathe("sandtop", [p for p in inner if p[1] >= .02], sand); bot = lathe("sandbot", [p for p in inner if p[1] <= -.02], sand)
    cut_t = box("cutT", (0, 0, 0), (2, 2, 2), None, 0); cut_b = box("cutB", (0, 0, 0), (2, 2, 2), None, 0)
    for o, c in ((top, cut_t), (bot, cut_b)): md = o.modifiers.new("i", "BOOLEAN"); md.operation = "INTERSECT"; md.object = c; md.solver = "EXACT"; c.hide_render = True; c.hide_viewport = True; o.parent = G; c.parent = G
    bpy.ops.mesh.primitive_cone_add(radius1=.5, radius2=0, depth=.24, vertices=64); mound = bpy.context.object; mound.data.materials.append(sand); mound.parent = G; xrb.smooth(mound)
    stream = cyl("stream", (0, 0, 0), .014, 1, sand, verts=12); stream.parent = G
    for o in (bot, mound): o.visible_glossy = False     # its reflection inside the top bulb read as a blob (preflight r2)
    wd = xrb.wood_grain("hgwood", (.20, .09, .035), (.38, .20, .08), 4, .3, .6)
    for zc in (H + .09, -H - .09):
        cyl("cap", (0, 0, zc), .82, .14, wd, verts=96).parent = G; torus("capr", (0, 0, zc + (.07 if zc > 0 else -.07)), .80, .03, wd, seg=96, ms=10).parent = G
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k; P = []
        for j in range(13): z = -H + 2 * H * j / 12; P.append((.70 * math.cos(a), .70 * math.sin(a), z))
        post = cyl("post", (.70 * math.cos(a), .70 * math.sin(a), 0), .045, 2 * H, wd, verts=24); post.parent = G
        for zz in (-.93, .93): torus("pring", (.70 * math.cos(a), .70 * math.sin(a), zz), .055, .02, wd, seg=24, ms=8).parent = G
    return G, cut_t, cut_b, mound, stream

def sand_levels(f, cut_t, cut_b, mound, stream, top, bot, t):
    """top: sand surface height in the top bulb (>0), bot: surface height in the bottom bulb (<0)"""
    kf(cut_t, f, location=(0, 0, top - 1.0)); kf(cut_b, f, location=(0, 0, bot - 1.0))
    r = bulb_r(bot) * .95; kf(mound, f, location=(0, 0, bot + .12), scale=(r / .5, r / .5, 1))
    L = abs(bot + .2) + .02; kf(stream, f, location=(0, 0, (bot + .2) / 2 - .01 + .0), scale=(1 + .15 * math.sin(t * 40), 1 + .15 * math.cos(t * 37), max(.01, L)))

def hg_scene(lamp_top=0.0):
    kitchen(lamp=.25); G, ct, cb, mo, st = hourglass(); G.location = (0, 0, 1.23); G.scale = (1.25,) * 3
    for o in [o for o in bpy.data.objects if o.name.startswith("bk")]: bpy.data.objects.remove(o)   # window bokeh refracts through the glass as a blob (preflight r2)
    mug((-3.6, 3.4, 0)); xrb.area((3.2, 4, 3.0), (math.radians(-80), 0, math.radians(-38)), 14, (.55, .7, 1.0), 1.2, "RECTANGLE", 4, name="rimhg"); xrb.area((-3.2, 4, 3.0), (math.radians(-80), 0, math.radians(38)), 10, (1, .8, .6), 1.2, "RECTANGLE", 4, name="rimhg2")
    for L_ in bpy.data.objects:
        if L_.type == "LIGHT": L_.visible_transmission = False   # a lamp seen through the curved glass became a soft blob (preflight r2)
    return G, ct, cb, mo, st

def anim_dark(fps, n):
    """25.2-32.6: the bottom bulb, full and lit; the camera climbs a little but the top stays in the dark. (Brand sting over 27.8-31.1.)"""
    G, ct, cb, mo, st = hg_scene()
    low = xrb.spot((-2.5, -4.5, 1.0), (0, 0, 0), 260, (1, .72, .42), 13, .35, .2, "low"); low.rotation_euler = (Vector((0, 0, .62)) - low.location).to_track_quat("-Z", "Y").to_euler()
    for nm in ("rimhg", "rimhg2"): bpy.data.objects[nm].data.energy *= .25
    for f in range(0, n + 2): t = (f - 1) / fps; sand_levels(f, ct, cb, mo, st, .44 - .004 * t, -.42 + .002 * t, t)
    bpy.data.objects["pendant"].data.energy = 0; bpy.data.materials["bulbm"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    for L_ in bpy.data.objects:
        if L_.type == "LIGHT": L_.visible_transmission = False; L_.visible_glossy = L_.name.startswith("rimhg")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=50, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 1.0
    A, B = ((1.3, -5.2, .55), (0, 0, .55)), ((-.6, -5.6, 1.6), (0, 0, 1.55))
    for f in range(0, n + 2): u = ease(((f - 1) / fps + .3) / (n / fps + .6)); kf(cam, f, location=Vector(A[0]).lerp(Vector(B[0]), u)); kf(tgt, f, location=Vector(A[1]).lerp(Vector(B[1]), u)); kf(fo, f, location=(0, 0, .8 + .6 * u))
    return dict(exposure=.2, bounces=4)

def anim_sand(fps, n):
    """45.9-53.8: the camera rises up the hourglass; on 'Until it sees the end' (51.56 = 5.66 here) a light finds the top bulb: almost empty"""
    G, ct, cb, mo, st = hg_scene(); END = 5.66
    low = xrb.spot((-2.5, -4.5, 1.2), (math.radians(78), 0, math.radians(-30)), 220, (1, .72, .42), 22, .5, .2, "low")
    hi = xrb.spot((2.0, -2.6, 5.4), (0, 0, 0), 0, (1, .80, .55), 24, .6, .3, "reveal"); hi.rotation_euler = (Vector((0, 0, 1.75)) - hi.location).to_track_quat("-Z", "Y").to_euler(); hi.visible_glossy = False; low.visible_glossy = False
    bpy.data.objects["pendant"].data.energy = 0; bpy.data.materials["bulbm"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    for f in range(0, n + 2):
        t = (f - 1) / fps; sand_levels(f, ct, cb, mo, st, .30 - .008 * t, -.42 + .002 * t, t); hi.data.energy = 2600 * ss(END - .2, END + .9, t); hi.data.keyframe_insert("energy", frame=f)
    for L_ in bpy.data.objects:
        if L_.type == "LIGHT": L_.visible_transmission = False; L_.visible_glossy = L_.name.startswith("rimhg")
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=50, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 1.8
    camkeys(fps, cam, tgt, fo, [(-.4, (.9, -4.6, .75), (0, 0, .75)), (8.1, (.35, -4.8, 2.5), (0, 0, 1.8))])
    return dict(exposure=.2, bounces=4)

# ------------------------------------------------------------------ the study: 100 marbles
T5 = 32.6
def tube_glass(loc, h=6.2, r=.62):
    g = empty("tube"); gm = M("tglass", (.95, .97, 1.0), .02, trans=1.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(0, 0, h / 2 + .25), vertices=64, end_fill_type="NOTHING"); o = bpy.context.object; o.name = "tg"   # open top, FLAT shading (smooth + solidify renders black glass)
    o.data.materials.append(gm); o.modifiers.new("t", "SOLIDIFY").thickness = .05; o.parent = g; cyl("tgb", (0, 0, .27), r - .02, .05, gm, verts=64).parent = g
    cyl("tbase", (0, 0, .12), r + .3, .24, M("tbm", (.06, .065, .07), .3, metal=.6), verts=64).parent = g
    g.location = loc; return g

def moving_box(loc):
    g = empty("mbox"); cb = mat("card", (.52, .36, .20), .85, bump=.15, bscale=30); tp = mat("tape", (.60, .48, .30), .35, coat=.5)
    box("mb", (0, 0, 1.6), (4.8, 3.6, 3.2), cb, .04).parent = g; box("mtape", (0, 0, 3.21), (.9, 3.62, .02), tp, 0).parent = g; box("mtape2", (0, -1.81, 2.6), (.9, .02, 1.2), tp, 0).parent = g
    text("MOVING", (0, -1.82, 1.55), .78, M("marker", (.03, .03, .035), .6), F7, rot=(math.pi / 2, 0, 0)).parent = g
    g.location = loc; return g

def anim_study(fps, n):
    """32.6-45.9: young people choose: family (left tube, a knitted cardigan on the chair behind) or someone else (right tube, a leather jacket).
    100 marbles fall: 35 left, 65 right, landing with 'Only 35 percent' (36.85). A MOVING box slides in on 'moving across the country' (40.36).
    On '80 percent' (43.92) 45 marbles hop from right to left: 80 / 20. Mint level rings glow at the counts."""
    xrb.world((.004, .005, .008), 1.0); wood = wood2("stw", (.10, .05, .026), (.21, .115, .058), 1.0, .4, .25)
    box("table", (0, 0, -.25), (40, 22, .5), wood, .04); box("wall", (0, 26, 10), (120, .5, 60), mat("swall", (.06, .07, .085), .85, bump=.05, bscale=3), 0)
    box("floor", (0, 0, -7.5), (200, 200, .2), mat("sfloor", (.03, .028, .026), .6), 0)
    TL, TR = Vector((-2.4, -1.6, 0)), Vector((2.4, -1.6, 0)); tube_glass(TL); tube_glass(TR)
    r = .19; per = 4                                      # 4 marbles per layer (a loose stack)
    def slot(base, k): layer, q = divmod(k, per); a = q * math.pi / 2 + layer * .7; return base + Vector((.28 * math.cos(a), .28 * math.sin(a), .25 + .05 + r + layer * .27))
    cols = [(.95, .60, .22), (.80, .42, .20), (.92, .78, .55), (.70, .30, .16)]; marb = [M(f"marble{k}", c, .05, coat=1.0, trans=.35) for k, c in enumerate(cols)]
    rg = random.Random(35); seq = [0] * 35 + [1] * 65; rg.shuffle(seq)
    LAND = 36.6 - T5; START = .5; HOP = 43.75 - T5; BOX = 40.2 - T5
    cntL = cntR = 0; M_ = []
    for i, side in enumerate(seq):
        tland = START + (LAND - START) * (i / 99) ** .8
        if side == 0: p1 = slot(TL, cntL); cntL += 1
        else: p1 = slot(TR, cntR); cntR += 1
        o = sphere("m", (0, 0, 0), r, marb[i % 4], seg=24); M_.append((o, side, p1, tland, cntR - 1 if side else None))
    hop = [m for m in M_ if m[1] == 1 and m[4] >= 20]       # the top 45 of the right stack move left
    hop.sort(key=lambda m: -m[4])
    for o, side, p1, tl, kr in M_:
        p0 = p1 + Vector((0, 0, 12)); h = None
        if kr is not None and kr >= 20: j = hop.index((o, side, p1, tl, kr)); p2 = slot(TL, 35 + j); th = HOP + j * .026
        for f in range(0, n + 2):
            t = (f - 1) / fps; u = lin(tl - .55, tl, t); q = p0.lerp(p1, u * u)
            if kr is not None and kr >= 20:
                v = ss(th, th + .55, t); mid = (p1 + p2) / 2 + Vector((0, 0, 3.2)); q = q if v <= 0 else (1 - v) ** 2 * p1 + 2 * (1 - v) * v * mid + v * v * p2
            kf(o, f, location=q); o.hide_render = t < tl - .55; o.keyframe_insert("hide_render", frame=f)
    # mint level rings: 35 and 65 after the first count, 80 and 20 after the hop
    def lvl(k): return .25 + .05 + r + (k / per) * .27 + r * .6
    mint = M("mintr", MINT, .4, emit=MINT, es=0)
    rings = [(torus("lv", TL + Vector((0, 0, lvl(35))), .70, .02, mint, seg=64, ms=6), 36.85 - T5, HOP), (torus("lv", TR + Vector((0, 0, lvl(65))), .70, .02, mint, seg=64, ms=6), 36.85 - T5, HOP),
             (torus("lv", TL + Vector((0, 0, lvl(80))), .70, .02, mint, seg=64, ms=6), 43.92 - T5 + 1.2, 99), (torus("lv", TR + Vector((0, 0, lvl(20))), .70, .02, mint, seg=64, ms=6), 43.92 - T5 + 1.2, 99)]
    for o, a, b in rings:
        for f in range(0, n + 2): t = (f - 1) / fps; s_ = ss(a, a + .35, t) * (1 - ss(b, b + .3, t)); kf(o, f, scale=(max(s_, .001),) * 3)
    mint.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4
    for o, a, b in rings: o.visible_glossy = False; o.visible_transmission = False
    wl = xrb.spot((0, 2, 22), (0, 0, 0), 4000, (.55, .65, .85), 30, .9, 2, "wallpool"); wl.rotation_euler = (Vector((0, 26, 7)) - wl.location).to_track_quat("-Z", "Y").to_euler()
    card = mat("tag", (.86, .84, .78), .8); ink_ = M("tagink", (.04, .04, .05), .6)
    for c_, lbl in ((TL, "FAMILY"), (TR, "SOMEONE ELSE")): box("tagc", (c_.x, c_.y - 1.25, .03), (2.3 if len(lbl) < 8 else 3.2, .75, .04), card, .01); text(lbl, (c_.x, c_.y - 1.25, .055), .32, ink_, F7)
    mb = moving_box((0, 0, 0))
    for f in range(0, n + 2): t = (f - 1) / fps; u = ss(BOX, BOX + 1.1, t); kf(mb, f, location=(14 - 14 * u, 4.4, 0), rotation_euler=(0, 0, .35 * (1 - u)))
    xrb.spot((-4, -8, 16), (math.radians(28), 0, math.radians(-18)), 9000, (1, .80, .58), 46, .7, .5, "key"); bpy.data.objects["key"].visible_glossy = False; xrb.area((9, -4, 8), (math.radians(60), 0, math.radians(60)), 700, (.4, .6, 1.0), 6, name="cool"); xrb.area((0, 18, 14), (math.radians(-60), 0, 0), 1400, (1, .8, .6), 14, name="back"); bpy.data.objects["back"].visible_glossy = False; xrb.spot((0, 4, 18), (0, 0, 0), 1200, (1, .85, .7), 50, .8, .5, "chairs"); bpy.data.objects["chairs"].visible_glossy = False
    tgt = empty("aim"); cam = xrb.camera((0, 0, 0), tgt, lens=35, fstop=None); cam.data.dof.use_dof = True; fo = empty("fo"); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = 2.0
    camkeys(fps, cam, tgt, fo, [(-.2, (-1.5, -17, 11.0), (0, 2.5, 2.4)), (7.4, (1.4, -13.4, 8.8), (.4, .0, 2.7)), (13.5, (.2, -14.8, 9.0), (.1, -1.0, 3.1))])
    return dict(exposure=0.0, bounces=4)
