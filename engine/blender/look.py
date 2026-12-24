"""xr062 eye macros: a real human eye (MakeHuman CC0 anatomy, engine/blender/eye_kit.py) with the crossing itself playing as
the reflection in the cornea (the frames of crossing:anim_k1), eye movements about the eyeball centre, pupil that dilates.
Needs MPFB in the Blender user extensions (git clone makehumancommunity/mpfb2 -> src/mpfb)."""
import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xrb, eye_kit
from crossing import ease, kf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
K1 = os.environ.get("XR062_K1", ROOT + "/out/anim/k1")

def _eye(fps, n, frames, gaze, dil, cam0, cam1, key, K1=K1, strength=1.0, S=.62, box=(.18, .72)):
    s, area = eye_kit.build(None, res=(1080, 1920), spp=8); C = Vector(s["C"]); R = s["R"]
    key(area)
    # the crossing reflected in the cornea: analytic mirror lookup (reflection vector -> plane in front of the eye -> frame of
    # k1), added as light on the cornea. Noise-free at 8 samples, moves with the eye and the camera like the real thing.
    im = bpy.data.images.load(f"{K1}/{frames(1):04d}.png"); w = S; h = S * (box[1] - box[0]) * 16 / 9; P0 = C + Vector((0, -.24, .012))
    co = bpy.data.objects["cornea"]; t = co.data.materials[0].node_tree; L = t.links.new; N = eye_kit.N
    tc = N(t, "ShaderNodeTexCoord"); ge = N(t, "ShaderNodeNewGeometry"); r = N(t, "ShaderNodeSeparateXYZ"); q = N(t, "ShaderNodeSeparateXYZ"); L(tc.outputs["Reflection"], r.inputs[0]); L(ge.outputs["Position"], q.inputs[0])
    def ma(op, x, y=None, z=None):
        o = N(t, "ShaderNodeMath", operation=op)
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if hasattr(v, "links"): L(v, o.inputs[i])
            else: o.inputs[i].default_value = v
        return o.outputs[0]
    k = ma("DIVIDE", ma("SUBTRACT", P0.y, q.outputs[1]), ma("MINIMUM", r.outputs[1], -.02))
    hx = ma("MULTIPLY_ADD", r.outputs[0], k, q.outputs[0]); hz = ma("MULTIPLY_ADD", r.outputs[2], k, q.outputs[2])
    u = ma("MULTIPLY_ADD", hx, -1 / w, .5 + P0.x / w); v_ = ma("MULTIPLY_ADD", hz, 1 / h, .5 - P0.z / h)
    edge = lambda x: ma("MULTIPLY", ma("SMOOTH_MIN", ma("MAXIMUM", ma("MULTIPLY", x, 6), 0), 1, .1), ma("SMOOTH_MIN", ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", 1, x), 6), 0), 1, .1))
    du = ma("MULTIPLY", ma("SUBTRACT", u, .5), 2.05); dv = ma("MULTIPLY", ma("SUBTRACT", v_, .5), 2.05); rr = ma("SQRT", ma("ADD", ma("MULTIPLY", du, du), ma("MULTIPLY", dv, dv)))   # a round, soft-edged reflection (the cornea is a dome)
    mk = N(t, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L(rr, mk.inputs["Value"]); mk.inputs["From Min"].default_value = .55; mk.inputs["From Max"].default_value = 1.0; mk.inputs["To Min"].default_value = 1; mk.inputs["To Max"].default_value = 0; mask = mk.outputs[0]
    cb = N(t, "ShaderNodeCombineXYZ"); L(u, cb.inputs[0]); L(ma("MULTIPLY_ADD", v_, box[1] - box[0], box[0]), cb.inputs[1])
    it = N(t, "ShaderNodeTexImage"); it.image = im; it.extension = "EXTEND"; L(cb.outputs[0], it.inputs[0]); em = N(t, "ShaderNodeEmission"); L(it.outputs[0], em.inputs[0]); sv = N(t, "ShaderNodeValue"); L(ma("MULTIPLY", mask, sv.outputs[0]), em.inputs[1])
    for f in range(0, n + 2): sv.outputs[0].default_value = strength((f - 1) / fps) if callable(strength) else strength; sv.outputs[0].keyframe_insert("default_value", frame=f)
    out = t.nodes["Material Output"]; old = out.inputs[0].links[0].from_socket; ad = N(t, "ShaderNodeAddShader"); L(old, ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0])
    def swap(sc, *a):
        p = f"{K1}/{frames(sc.frame_current):04d}.png"
        if im.filepath != p: im.filepath = p; im.reload()
    bpy.app.handlers.frame_change_pre.append(swap)
    piv = bpy.data.objects.new("piv", None); s.collection.objects.link(piv); piv.location = C
    for nme in ("sclera", "iris", "pupil", "cornea"):
        o = bpy.data.objects[nme]; o.parent = piv; o.matrix_parent_inverse = piv.matrix_basis.inverted()
    # pupil dilation: shape keys on iris (inner rim) and pupil disc
    for nme in ("iris", "pupil"):
        o = bpy.data.objects[nme]; o.shape_key_add(name="b"); k = o.shape_key_add(name="big"); Ri = R * .47
        for i, v in enumerate(o.data.vertices):
            x, z = v.co.x - C.x, v.co.z - C.z; r = math.hypot(x, z)
            if r > 1e-6: q = min(1, max(0, (r / Ri - .36) / .64)); g = 1 + .42 * (1 - q); k.data[i].co = Vector((C.x + x * g, v.co.y, C.z + z * g))
        for f in range(0, n + 2): k.value = dil((f - 1) / fps); k.keyframe_insert("value", frame=f)
    cam = s.camera; tgt = bpy.data.objects.new("aim", None); s.collection.objects.link(tgt); cam.rotation_euler = (0, 0, 0); tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    cam.data.lens = 100; cam.data.dof.focus_object = None; cam.data.dof.aperture_fstop = 15
    for f in range(0, n + 2):
        t = (f - 1) / fps; u = ease(max(0, min(1, (f - 1) / (n - 1))) * .85 + .15); u = (u - ease(.15)) / (1 - ease(.15)) if f > 0 else 0
        gx, gz = gaze(t); kf(piv, f, rotation_euler=(math.radians(-gz), 0, math.radians(gx)))
        c = Vector(cam0).lerp(Vector(cam1), u); kf(cam, f, location=C + c); kf(tgt, f, location=C + Vector((.001, -R, -.0012 + .001 * u)))
        cam.data.dof.focus_distance = c.length - R * .95; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    return dict(exposure=0.15, bounces=4)

def sac(keys):
    """gaze track: fixations joined by real saccades (45 ms), with a little drift"""
    def g(t):
        x, y = keys[0][1:]
        for t0, a, b in keys[1:]:
            u = max(0, min(1, (t - t0) / .05)); u = u * u * (3 - 2 * u); x += (a - x) * u; y += (b - y) * u
        return x + .25 * math.sin(t * 2.3), y + .18 * math.sin(t * 1.7 + 1)
    return g

def anim_what(fps, n):
    """5.3-9.45: the driver's eye, green light on the skin; on 'WHAT motorcycle?!' (2.9 s in) it hunts left and right."""
    def key(area): area((.10, -.20, .10), .06, .115, (1, .84, .70)); area((-.17, -.10, .05), .07, .085, (.45, .66, 1)); area((.16, -.06, -.02), .04, .010, (.2, 1, .55)); area((0, -.08, .17), .05, .03, (1, .72, .5))
    return _eye(fps, n, lambda f: min(159, 120 + int(f * 39 / n)), sac([(0, 1, 2), (1.25, -5, 1), (2.95, -17, 0), (3.35, 15, 1), (3.75, -9, -1)]), lambda t: ease((t - 2.8) / .7) * .9, (-.009, -.172, .005), (-.003, -.132, .002), key)

def anim_eyes_did(fps, n):
    """14.4-17.75: the motorcycle crosses in the reflection, right on the pupil: the eye did see it."""
    def key(area): area((.12, -.19, .10), .06, .10, (1, .84, .72)); area((-.17, -.10, .05), .07, .085, (.38, .62, 1)); area((.16, -.06, -.02), .05, .035, (1, .14, .07)); area((0, -.08, .17), .05, .025, (1, .72, .5))
    return _eye(fps, n, lambda f: max(1, min(100, f)), sac([(0, 0, 0)]), lambda t: .15 + .3 * ease(t / 3), (.007, -.162, .003), (.001, -.086, .001), key, K1=os.environ.get("XR062_REFL", ROOT + "/out/anim/refl"), strength=lambda t: 1.35 * (1 - .9 * ease((t - 2.55) / .8)), S=.60, box=(.20, .76))
