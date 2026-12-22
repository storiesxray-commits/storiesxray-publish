from people import *
boot(); H=di("mpfb.services.humanservice","HumanService"); h=human(gender=1.); a=H.add_builtin_rig(h,"default"); bpy.context.view_layer.update()
Ht=1.72; best=[]
base={b.name:b.matrix.copy() for b in a.pose.bones}
for up in(28,36):
  for f in(0,14,26):
    for bd in(-10,15,40):
      for z in(50,80,105):
        for b in a.pose.bones: b.matrix_basis.identity()
        bpy.context.view_layer.update(); limb(a,'R',up,f,bd); rot(a,'lowerarm01.R','z',z); w=a.matrix_world@a.pose.bones['wrist.R'].head; t=a.matrix_world@a.pose.bones['finger3-3.R'].tail; e=a.matrix_world@a.pose.bones['lowerarm01.R'].head; best.append((round((t-Vector((.05,-.17,1.27))).length+(w-Vector((-.10,-.16,1.24))).length,3),up,f,bd,z,[round(q,2) for q in w],[round(q,2) for q in t]))
for b in sorted(best)[:4]: print(b)
