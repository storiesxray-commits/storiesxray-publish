"""Inspects a built Blender scene through its evaluated dependency graph (run it with the python that has bpy).
  python tools/cine/scene_audit.py <dir with the scene modules> <module.function> <seconds> <out.json> [args...]
Codes: BAD_TRANSFORM MISSING_IMAGE NO_MATERIAL CAMERA_INSIDE CAMERA_JUMP HORIZON_ROLL OUT_OF_FOCUS SUBJECT_LOST FLOATING_FEET FOOT_SLIDE FOOT_SUNK TWIN_SURFACES NO_LIGHT"""
import sys, json, math, importlib, os
import numpy as np
def audit(step, seconds, fps=12, max_people=14):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    F=[]; add=lambda c,s,f,m,o=None:F.append(dict(code=c,severity=s,frame=f,t=round(f/fps,2),object=o,msg=m)); sc=bpy.context.scene; n=max(1,int(round(seconds*fps)))
    for im in bpy.data.images:
        if im.source=="FILE" and not im.packed_file and im.users and not os.path.exists(bpy.path.abspath(im.filepath)): add("MISSING_IMAGE","critical",0,im.filepath,im.name)
    if not any(o.type=="LIGHT" for o in bpy.data.objects) and not sc.world: add("NO_LIGHT","critical",0,"no lights and no world")
    if callable(step): step(0.)
    bpy.context.view_layer.update()
    vis=lambda o:o.type=="MESH" and not o.hide_render and o.matrix_world.translation.y>-90
    for o in bpy.data.objects:
        if vis(o) and o.data and len(o.data.polygons) and not any(m for m in o.data.materials): add("NO_MATERIAL","major",0,"default grey surface",o.name)
    boxes={}
    for o in bpy.data.objects:
        if not vis(o) or len(o.data.vertices)<4: continue
        k=(o.data.name,)+tuple(round(x,3) for r in o.matrix_world for x in r)
        if k in boxes: add("TWIN_SURFACES","major",0,f"same mesh in the same place as {boxes[k]} (z-fighting)",o.name)
        boxes[k]=o.name
    cams=[]; feet={}
    find=lambda:[e for e in bpy.data.objects if e.type=="EMPTY" and e.matrix_world.translation.y>-90 and any(c.name.startswith("body") for c in e.children)][:max_people]
    people=find()
    for i in range(n+1):
        if callable(step): step(i/fps); bpy.context.view_layer.update(); people=find()     # some scenes rebuild their people in every frame
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); c=sc.camera.evaluated_get(dg); M=c.matrix_world.copy(); cams.append(([*M.translation],[*M.to_quaternion()],M))
        bad=[o.name for o in bpy.data.objects if not all(math.isfinite(x) for r in o.matrix_world for x in r)]
        if bad: add("BAD_TRANSFORM","critical",i,"transform is not finite",bad[0])
        for e in people:
            b=next(q for q in e.children if q.name.startswith("body")); me=b.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); W=np.array(b.matrix_world); P=co@W[:3,:3].T+W[:3,3]; low=P[:,2]<P[:,2].min()+.10*(P[:,2].max()-P[:,2].min())*.5; f=P[low]; k=f[:,2].argmin(); feet.setdefault(e.name,[]).append((f[k],f[f[:,2]<f[k,2]+.02].mean(0)))
    # camera path: position, velocity and acceleration measured on the evaluated matrices
    p=np.array([c[0] for c in cams]); v=np.diff(p,axis=0)*fps
    if len(v)>3:
        a=np.linalg.norm(np.diff(v,axis=0),axis=1); med=np.median(a)+1e-4
        for i in np.where((a>8*med)&(a>.25))[0]: add("CAMERA_JUMP","major",int(i)+1,f"camera speed changes {a[i]:.2f} m/s in one frame")
    for i,(_,_,M) in enumerate(cams):
        right=M.to_3x3()@Vector((1,0,0)); r=math.degrees(math.asin(max(-1,min(1,right.z))))
        if abs(r)>1.5: add("HORIZON_ROLL","minor",i,f"horizon tilted {r:.1f} degrees"); break
    dg=bpy.context.evaluated_depsgraph_get(); M=cams[-1][2]; o0=M.translation; d=(M.to_3x3()@Vector((0,0,-1))).normalized(); hit,loc,nor,_,ob,_=sc.ray_cast(dg,o0,d)
    if hit and (loc-o0).length<max(.02,sc.camera.data.clip_start*1.5): add("CAMERA_INSIDE","critical",n,"something touches the lens",ob.name)
    cd=sc.camera.data
    if hit and cd.dof.use_dof:
        fd=cd.dof.focus_distance if not cd.dof.focus_object else (cd.dof.focus_object.matrix_world.translation-o0).length; z=(loc-o0).length; N=cd.dof.aperture_fstop; f=cd.lens/1000; coc=abs(f*f*(z-fd)/(N*z*max(1e-6,fd-f)))*1000/cd.sensor_width*1920
        if coc>14: add("OUT_OF_FOCUS","major",n,f"centre of frame is {coc:.0f} px out of focus (focus {fd:.2f} m, subject {z:.2f} m)",ob.name)
    # feet: ground is the surface under each person, found without hitting the person
    for nm,L in feet.items():
        e=bpy.data.objects.get(nm)
        if e is None: continue
        own={c.name for c in e.children}; gap=[]
        for i,(lo,_) in enumerate(L[:1]+L[-1:]):
            s=Vector((lo[0],lo[1],lo[2]+.60)); z=None   # from knee height, ignoring the person: finds the floor even when a foot is sunk in it
            for _ in range(40):
                h,l,nn,_,ob,_=sc.ray_cast(dg,s,Vector((0,0,-1)))
                if not h: break
                if ob.name not in own and nn.z>.35 and not ob.name.startswith(("body","top","skirt","pants","shoe","hood","hair","cap","hr","bh","i.")): z=l.z; break
                s=l-Vector((0,0,.002))
            if z is not None: gap.append(lo[2]-z)
        if gap and max(gap)>.09: add("FLOATING_FEET","critical",0,f"feet {max(gap)*100:.0f} cm above the ground at {tuple(round(float(q),1) for q in L[0][0])}",nm)
        if gap and min(gap)<-.09: add("FOOT_SUNK","major",0,f"feet {-min(gap)*100:.0f} cm under the ground at {tuple(round(float(q),1) for q in L[0][0])}",nm)
    return dict(findings=F,stats=dict(frames=n+1,objects=len(bpy.data.objects),people_checked=len(people),camera_path_m=round(float(np.linalg.norm(v,axis=1).sum()/fps),3) if len(v) else 0,camera_speed_max=round(float(np.linalg.norm(v,axis=1).max()),3) if len(v) else 0,not_checked=["cloth against body","fingers against objects","foot slide on moving ground"]))
if __name__=="__main__":
    sys.path.insert(0,sys.argv[1]); mod,fn=sys.argv[2].split("."); m=importlib.import_module(mod); f=getattr(m,fn)(*sys.argv[5:]); r=audit(f,float(sys.argv[3])); json.dump(r,open(sys.argv[4],"w"),indent=1); print(sys.argv[2],sys.argv[5:],"|",len(r["findings"]),"findings",r["stats"]); [print("  ",q["severity"],q["code"],q["object"],q["msg"]) for q in r["findings"][:12]]
