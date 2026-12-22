import bpy, sys, importlib, logging, numpy as np, os
def boot():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    try:
        bpy.context.preferences.extensions.repos
    except Exception as e: print(e)
    r=addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    print("enabled",bool(r))
def di(p,k):
    for a in list(sys.modules):
        if a.endswith(p): return getattr(importlib.import_module(a),k)
    raise ValueError(p)
def human(**kw):
    H=di("mpfb.services.humanservice","HumanService"); T=di("mpfb.services.targetservice","TargetService"); P=di("mpfb.entities.objectproperties","HumanObjectProperties")
    h=H.create_human(mask_helpers=False)
    for k,v in kw.items(): P.set_value(k,v,entity_reference=h)
    T.reapply_macro_details(h); return h
