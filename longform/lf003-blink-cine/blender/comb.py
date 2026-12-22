from people import *
boot(); s=scene((1920,1080),40,4)
wool=cloth((.15,.055,.03)); lea=rock('lea',[(.3,(.035,.016,.008)),(.7,(.12,.06,.028))],14.,.5,.5,.004); brz=mat('brz',(.75,.45,.18),.28,Metallic=1.); ant=rock('ant',[(.3,(.52,.42,.28)),(.7,(.78,.68,.50))],25.,.25,.38,.0015); dk=mat('dk',(.05,.03,.015),.7)
# tunic torso: soft folded cylinder
n1,n2=260,200; V=[];F=[]
for j in range(n2):
    for i in range(n1):
        a=-1.5+3.0*i/(n1-1); z=-.32+.64*j/(n2-1); fold=.010*math.sin(a*17+2.5*math.sin(z*5))*(1-math.exp(-(z/.05)**2))+.006*math.sin(a*41+z*9); r=.19+fold+.03*max(0,-z)*1.2-.012*math.exp(-(z/.035)**2); V.append((math.sin(a)*r*1.12,-math.cos(a)*r,z))
for j in range(n2-1):
    for i in range(n1-1): k=j*n1+i; F.append((k,k+1,k+n1+1,k+n1))
mesh('t',V,F,wool)
def strap(z0,h,r,m,a0=-1.5,a1=1.5,th=.004):
    V=[];F=[]; n=120
    for i in range(n):
        a=a0+(a1-a0)*i/(n-1)
        for rr,z in((r,z0-h/2),(r+th,z0-h/2+.001),(r+th*1.25,z0),(r+th,z0+h/2-.001),(r,z0+h/2)): V.append((math.sin(a)*rr*1.12,-math.cos(a)*rr,z+.004*math.sin(a*3)))
    for i in range(n-1):
        for k in range(4): F.append((i*5+k,(i+1)*5+k,(i+1)*5+k+1,i*5+k+1))
    return mesh('s',V,F,m)
strap(0,.036,.183,lea); 
def tor(loc,R,r,m,rot=(math.pi/2,0,0),sc=(1,1,1)): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=16,location=loc,rotation=rot); o=bpy.context.object; o.scale=sc; o.data.shade_smooth(); o.data.materials.append(m); return o
tor((-.055,-.193,.0),.026,.0036,brz,sc=(1.,1.15,1)); box((-.040,-.199,.0),(.05,.004,.006),brz,.06,.0015)
for k in range(5): tor((.02+k*.0,-1,0),.001,.0005,brz)
# hanging thongs and comb with case ring
def cord(pts,r,m):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    cu.materials.append(m); return link(bpy.data.objects.new('c',cu))
cord([(.045,-.190,.02),(.047,-.204,-.004),(.046,-.206,-.03),(.052,-.206,-.050)],.0014,lea); cord([(.058,-.189,.02),(.058,-.204,-.004),(.057,-.206,-.03),(.053,-.206,-.050)],.0014,lea); tor((.0525,-.206,-.054),.0052,.0011,brz)
e=link(bpy.data.objects.new('comb',None)); P=[]
L=.108; n=60; 
def arch(x): return .0135*(1-(2*x/L)**2)**.6
for y in(-.0032,.0032):   # curved side plates
    V=[];F=[]
    for i in range(n+1):
        x=-L/2+L*i/n; t_=arch(x*.985)+.0032; 
        for yy,z in((y-.0016,0),(y-.0016,t_),(y+.0016,t_),(y+.0016,0)): V.append((x,yy,z))
    for i in range(n):
        for k in range(4): a=i*4+k; b=i*4+(k+1)%4; F.append((a,b,b+4,a+4))
    F+= [(0,3,2,1),(n*4,n*4+1,n*4+2,n*4+3)]; o=mesh('pl',V,F,ant); q=o.modifiers.new('b','BEVEL'); q.width=.0007; q.segments=2; P.append(o)
for i in range(47): x=-L/2+.004+(L-.008)*i/46; l=.030-.004*abs(2*x/L)**3; o=box((x,0,-l/2+.004),(.00125,.0026,l),ant,0,.0004); P.append(o)
for sgn in(-1,1): P.append(box((sgn*(L/2+.001),0,-.006),(.0065,.0028,.034),ant,0,.001))
for x in(-.045,-.027,-.009,.009,.027,.045): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0013,location=(x,-.0050,.0045)); o=bpy.context.object; o.data.materials.append(brz); P.append(o)
for x in(-.036,-.018,0,.018,.036): 
    for R in(.0030,.0015): o=tor((x,-.0049,.0068),R,.00028,dk); P.append(o)
for z in(.0014,.0122): pass
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0009); 
for o in P: o.parent=e
e.location=(.053,-.2085,-.0755); e.rotation_euler=(.10,.09,-.12)
# axe head and haft in soft focus behind, tucked in the belt
hf=cord([(-.125,-.172,.16),(-.118,-.188,0),(-.108,-.186,-.30)],.0115,rock('haft',[(.3,(.10,.05,.02)),(.7,(.26,.15,.07))],30,.4,.5,.002))
world([(0,(.05,.045,.04)),(.5,(.42,.32,.22)),(.6,(.22,.25,.28)),(1,(.05,.07,.10))],.35)
light((-.5,-.15,.16),7.5,(1,.62,.34),.12,(0,-.18,-.05),'AREA'); light((.55,-.55,.35),5.,(.50,.68,1),.3,(0,-.18,-.05),'AREA'); light((.18,-.62,-.05),1.6,(1,.92,.82),.25,(.04,-.2,-.07),'AREA')
cam((.075,-.62,-.035),(.040,-.2,-.052),70,2.8,.40)
if __name__=='__main__': out('/tmp/b/comb')
