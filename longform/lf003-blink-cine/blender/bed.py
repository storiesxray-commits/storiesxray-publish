from kit import *
boot(); s=scene((1280,720),40,5)
wall=rock('wall',[(.3,(.10,.13,.19)),(.7,(.14,.18,.25))],1.5,.08,.9,.01); wd=rock('wd',[(.3,(.055,.024,.011)),(.7,(.13,.06,.028))],3.,.3,.35,.004)
t=wd.node_tree; [setattr(n.inputs['Scale'],'default_value',2.2) for n in t.nodes if n.type=='TEX_NOISE'][:0]
sheet=mat('sheet',(.20,.24,.33),.85,Sheen_Weight=.4); t=sheet.node_tree; tc=N(t,'ShaderNodeTexCoord'); f=N(t,'ShaderNodeTexNoise',Scale=260.); t.links.new(tc.outputs['Object'],f.inputs[0]); bp=N(t,'ShaderNodeBump',Strength=.2,Distance=.002); t.links.new(f.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
# room 4.6 wide, bed facing the far wall
Wy=3.7; ox0,ox1,oz0,oz1=-1.75,-.45,.95,2.15
def quad(a,b,c,d,m): return mesh('q',[a,b,c,d],[(0,1,2,3)],m,False)
quad((-2.6,Wy,0),(ox0,Wy,0),(ox0,Wy,2.8),(-2.6,Wy,2.8),wall); quad((ox1,Wy,0),(2.6,Wy,0),(2.6,Wy,2.8),(ox1,Wy,2.8),wall); quad((ox0,Wy,0),(ox1,Wy,0),(ox1,Wy,oz0),(ox0,Wy,oz0),wall); quad((ox0,Wy,oz1),(ox1,Wy,oz1),(ox1,Wy,2.8),(ox0,Wy,2.8),wall)
quad((-2.6,-2,0),(-2.6,Wy,0),(-2.6,Wy,2.8),(-2.6,-2,2.8),wall); quad((2.6,Wy,0),(2.6,-2,0),(2.6,-2,2.8),(2.6,Wy,2.8),wall); quad((-2.6,-2,2.8),(-2.6,Wy,2.8),(2.6,Wy,2.8),(2.6,-2,2.8),wall); quad((-2.6,-2,0),(2.6,-2,0),(2.6,Wy,0),(-2.6,Wy,0),wd); quad((-2.6,-2,0),(-2.6,-2,2.8),(2.6,-2,2.8),(2.6,-2,0),wall)
fr=mat('fr',(.30,.31,.33),.4)
for x in(ox0,ox1,(ox0+ox1)/2): box((x,Wy-.02,(oz0+oz1)/2),(.05,.09,oz1-oz0+.06),fr,0,.006)
for z in(oz0,oz1,(oz0+oz1)/2): box(((ox0+ox1)/2,Wy-.02,z),(ox1-ox0+.06,.08,.045),fr,0,.006)
box(((ox0+ox1)/2,Wy-.08,oz0-.04),(1.5,.2,.04),fr,0,.008)
# curtains
cur=mat('cur',(.16,.025,.035),.9,Sheen_Weight=.5,Transmission_Weight=.0)
for a,b in((-2.25,-1.62),(-.58,.02)):
    X=np.linspace(a,b,160); Z=np.linspace(.12,2.42,60); V=[(x,Wy-.13+.045*math.sin((x-a)*62+1.1*math.sin(z*2.))*(1-.25*z/2.4)+.012*math.sin(x*170+z*6),z) for z in Z for x in X]; F=[(j*160+i,j*160+i+1,(j+1)*160+i+1,(j+1)*160+i) for j in range(59) for i in range(159)]; mesh('c',V,F,cur)
box((-1.1,Wy-.13,2.44),(2.6,.03,.03),mat('rod',(.4,.3,.15),.3,Metallic=1.))
# city outside
bl=mat('bl',(.012,.016,.028),.9); t=bl.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; g=N(t,'ShaderNodeNewGeometry'); br=N(t,'ShaderNodeTexBrick',Scale=1.,offset=0.); br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(0,0,0,1); br.inputs['Mortar Size'].default_value=.9; br.inputs['Brick Width'].default_value=3.2; br.inputs['Row Height'].default_value=3.4; br.inputs['Bias'].default_value=-.25; sp=N(t,'ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); cb=N(t,'ShaderNodeCombineXYZ'); L(sp.outputs['X'],cb.inputs[0]); L(sp.outputs['Z'],cb.inputs[1]); L(cb.outputs[0],br.inputs['Vector']); r=ramp(t,br.outputs['Color'],[(.62,(0,0,0)),(.7,(1,.62,.26))]); L(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.6
random.seed(8)
for i in range(46): x=random.uniform(-190,60); y=random.uniform(150,300); h=random.uniform(18,75); box((x,y,h/2-28),(random.uniform(12,24),14,h),bl)
mo=mat('mo',(0,0,0),1.); t=mo.node_tree; im=N(t,'ShaderNodeTexImage'); im.image=bpy.data.images.load(TX+'planets/moon_1024.jpg'); t.links.new(im.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color']); t.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5; bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=13,location=(-255,900,205)); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(mo); o.rotation_euler=(0,0,-1.6)
# dresser
dx=1.05; box((dx,3.28,.42),(1.75,.62,.84),wd,0,.015); 
for i in(-1,1):
    for z in(.22,.58): box((dx+i*.42,2.965,z),(.78,.02,.31),wd,0,.01); bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=(dx+i*.42,2.94,z)); bpy.context.object.data.materials.append(mat('br',(.8,.55,.22),.25,Metallic=1.))
# vintage TV: walnut cabinet, bulged CRT, knobs, speaker, rabbit ears
cab=wd; tx,ty,tz=.95,3.22,1.20; plast=mat('pl',(.028,.026,.025),.35); chrome=mat('ch',(.75,.74,.7),.18,Metallic=1.)
box((tx,ty,tz),(.98,.52,.68),cab,0,.035); box((tx-.12,ty-.262,tz),(.70,.02,.575),plast,0,.03); box((tx+.36,ty-.262,tz),(.20,.02,.575),mat('pn',(.16,.13,.10),.4,Metallic=.6),0,.01)
crt=mat('crt',(.01,.012,.014),.08,Coat_Weight=1.,Coat_Roughness=.02); t=crt.node_tree; L=t.links.new; tc=N(t,'ShaderNodeTexCoord'); wn=N(t,'ShaderNodeTexWhiteNoise',noise_dimensions='2D'); sn=N(t,'ShaderNodeVectorMath',operation='SNAP'); sn.inputs[1].default_value=(.0055,1,.0042); g=N(t,'ShaderNodeNewGeometry'); L(g.outputs['Position'],sn.inputs[0]); sp=N(t,'ShaderNodeSeparateXYZ'); L(sn.outputs[0],sp.inputs[0]); cb=N(t,'ShaderNodeCombineXYZ'); L(sp.outputs['X'],cb.inputs[0]); L(sp.outputs['Z'],cb.inputs[1]); L(cb.outputs[0],wn.inputs['Vector']); r=ramp(t,wn.outputs['Value'],[(0,(.42,.49,.55)),(1,(.42,.49,.55))]); L(r.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color']); t.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.62
n=48; V=[];F=[]
for j in range(n+1):
    for i in range(n+1):
        u=-1+2*i/n; v=-1+2*j/n; q=(1-.055*v*v); e=(1-.055*u*u); V.append((tx-.12+u*.305*q,ty-.275-.045*(1-(u*u+v*v)/2),tz+v*.245*e))
for j in range(n):
    for i in range(n): k=j*(n+1)+i; F.append((k,k+1,k+n+2,k+n+1))
mesh('crt',V,F,crt)
for z,rr in((.17,.055),(.02,.055)):
    bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=.05,vertices=40,location=(tx+.36,ty-.29,tz+z),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(plast); q=o.modifiers.new('b','BEVEL'); q.width=.008; q.segments=3; box((tx+.36,ty-.32,tz+z+.02),(.008,.012,.05),chrome)
for k in range(7): box((tx+.36,ty-.274,tz-.12-k*.022),(.15,.008,.008),plast)
cu=bpy.data.curves.new('ant','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0042
for dxx in(-.34,.27): sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(tx-.05,ty,tz+.35,1); sp.points[1].co=(tx-.05+dxx,ty+.05,tz+.98,1)
link(bpy.data.objects.new('ant',cu)); cu.materials.append(chrome); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,location=(tx-.05,ty,tz+.335)); bpy.context.object.data.materials.append(plast)
# clock radio 11:58
box((1.66,3.12,.90),(.24,.13,.10),plast,.0,.015); fc=bpy.data.curves.new('tx','FONT'); fc.body='11:58'; fc.size=.075; fc.align_x='CENTER'; o=link(bpy.data.objects.new('t',fc)); o.location=(1.66,3.05,.876); o.rotation_euler=(math.pi/2,0,0); fc.materials.append(mat('led',(0,0,0),1.,Emission_Color=(1,.05,.02,1),Emission_Strength=9.))
# duvet with two knees, first person
def duv(x,y):
    z=.62+.20*np.exp(-((x+.27)**2/.030+(y-1.02)**2/.16))+.23*np.exp(-((x-.26)**2/.032+(y-1.10)**2/.17))+.07*np.exp(-((x+.2)**2/.03+(y-1.9)**2/.1))+.07*np.exp(-((x-.2)**2/.03+(y-1.95)**2/.1)); z+=.028*fbm(x*3.2+2,y*2.2,5,True)+.015*np.sin(x*21+5*fbm(x*2,y*2,3))*fbm(x*2+9,y*1.4,2); e=np.clip((np.abs(x)-.92)/.12,0,1); return z-e**1.5*.55-np.clip((y-2.15)/.1,0,1)**1.5*.5
terrain('duv',-1.12,1.12,-.6,2.28,420,duv,sheet)
world([(0,(.01,.015,.03)),(.5,(.05,.07,.12)),(.56,(.025,.04,.085)),(1,(.004,.008,.022))],1.,None,1.2)
l=light((tx-.12,ty-.40,tz),7.5,(.62,.80,1),.45,(0,.6,.8),'AREA'); l.data.shape='RECTANGLE'; l.data.size_y=.4; l.visible_camera=False
m=light((-1.25,Wy+.35,1.9),42,(.40,.56,1.),1.2,(.2,1.4,.5),'AREA'); m.visible_camera=False
light((2.35,1.9,1.35),9,(1,.50,.22),.16); f=light((0,1.2,2.75),7,(.40,.58,1.),3.,(0,1.2,0),'AREA'); f.visible_camera=False; f2=light((-.6,2.2,1.7),3.5,(.45,.6,1),1.4,(.2,3.7,1.4),'AREA'); f2.visible_camera=False
import os,json
from bpy_extras.object_utils import world_to_camera_view
shot=os.environ.get('SHOT','bed'); s.render.resolution_x,s.render.resolution_y=1920,1080; s.cycles.samples=40
C=cam((-.02,.02,1.17),(.10,3.2,1.17),23,4.,3.2) if shot=='bed' else cam((.42,1.72,1.27),(.80,3.0,1.215),35,2.8,1.35)
bpy.context.view_layer.update()
pts=[]
for a,b in [(u,-1) for u in np.linspace(-1,1,17)]+[(1,v) for v in np.linspace(-1,1,17)]+[(-u,1) for u in np.linspace(-1,1,17)]+[(-1,-v) for v in np.linspace(-1,1,17)]:
    q=world_to_camera_view(s,C,Vector((tx-.12+a*.305*(1-.055*b*b),ty-.275-.045*(1-(a*a+b*b)/2),tz+b*.245*(1-.055*a*a)))); pts.append((q.x,1-q.y))
json.dump(pts,open(f'/tmp/b/{shot}.json','w'))
if __name__=='__main__': out('/tmp/b/'+shot)
