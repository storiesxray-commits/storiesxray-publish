from kit import *
boot(); s=scene((2240,1260),32,3)
# crust: dark basalt plates, glowing cracks
m=mat('lava',rough=.8); t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); w=N(t,'ShaderNodeTexNoise',Scale=.10,Detail=6.); L(tc.outputs['Object'],w.inputs['Vector']); mv=N(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); L(w.outputs['Color'],mv.inputs[0]); mv.inputs[1].default_value=(9,9,0); L(tc.outputs['Object'],mv.inputs[2])
def cracks(sc,wd):
    v=N(t,'ShaderNodeTexVoronoi',Scale=sc,feature='DISTANCE_TO_EDGE'); L(mv.outputs[0],v.inputs['Vector']); r=N(t,'ShaderNodeMapRange'); L(v.outputs['Distance'],r.inputs['Value']); r.inputs['From Max'].default_value=wd; r.inputs['To Min'].default_value=1; r.inputs['To Max'].default_value=0; r.interpolation_type='SMOOTHSTEP'; return r.outputs[0],v
a,v1=cracks(.085,.085); c,v2=cracks(.42,.05); big=N(t,'ShaderNodeTexNoise',Scale=.03,Detail=3.); L(tc.outputs['Object'],big.inputs['Vector']); mk=N(t,'ShaderNodeMapRange'); L(big.outputs['Fac'],mk.inputs['Value']); mk.inputs['From Min'].default_value=.42; mk.inputs['From Max'].default_value=.62
mu=N(t,'ShaderNodeMath',operation='MULTIPLY'); L(c,mu.inputs[0]); L(mk.outputs[0],mu.inputs[1]); mx=N(t,'ShaderNodeMath',operation='MAXIMUM'); L(a,mx.inputs[0]); L(mu.outputs[0],mx.inputs[1])
r=ramp(t,mx.outputs[0],[(0,(0,0,0)),(.25,(.10,.004,0)),(.6,(1,.10,.006)),(1,(1,.52,.12))]); L(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.4
n=N(t,'ShaderNodeTexNoise',Scale=1.6,Detail=12.,Roughness=.7); L(tc.outputs['Object'],n.inputs['Vector']); r2=ramp(t,n.outputs['Fac'],[(.3,(.006,.005,.005)),(.75,(.06,.045,.04))]); L(r2.outputs[0],b.inputs['Base Color']); bp=N(t,'ShaderNodeBump',Strength=.9,Distance=.5); ad=N(t,'ShaderNodeMath',operation='SUBTRACT'); L(n.outputs['Fac'],ad.inputs[0]); L(mx.outputs[0],ad.inputs[1]); L(ad.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
terrain('g',-140,140,-6,300,700,lambda x,y:2.2*fbm(x*.05,y*.05)+1.0*fbm(x*.3,y*.3,5,True)-1.6+np.clip((y-150)/150,0,1)**2*22*fbm(x*.02+3,y*.02,6,True),m)
rk=rock('rk',[(.3,(.004,.003,.003)),(.7,(.05,.03,.025))],.25,1.,.7,1.5)
terrain('mt',-900,900,300,900,500,lambda x,y:np.clip((y-330)/250,0,1)*210*fbm(x*.006+1,y*.006,8,True,.55)**1.6-6,rk)
terrain('fg1',-26,-3.2,2,16,200,lambda x,y:-1.2+7*np.clip((-x-4)/14,0,1)**.8*(.35+fbm(x*.35,y*.35,7,True)),rk)
terrain('fg2',4.4,30,3,19,200,lambda x,y:-1.4+5.5*np.clip((x-5)/16,0,1)*(.3+fbm(x*.33+8,y*.33,7,True)),rk)
# newborn Moon, 20x closer => ~10 degrees wide
mo=mat('moon',rough=1); t=mo.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; tc=N(t,'ShaderNodeTexCoord'); im=N(t,'ShaderNodeTexImage'); im.image=bpy.data.images.load(TX+'planets/moon_1024.jpg'); L(tc.outputs['UV'],im.inputs[0]); hv=N(t,'ShaderNodeHueSaturation',Value=1.15); hv.inputs['Saturation'].default_value=0; L(im.outputs[0],hv.inputs['Color']); mm=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mm.inputs['Factor'].default_value=1; mm.inputs['B'].default_value=(1,.62,.45,1); L(hv.outputs[0],mm.inputs['A']); L(mm.outputs['Result'],b.inputs['Base Color'])
nz=N(t,'ShaderNodeTexNoise',Scale=3.2,Detail=9.,Roughness=.6,Distortion=.8); L(tc.outputs['Object'],nz.inputs['Vector']); vo=N(t,'ShaderNodeTexVoronoi',Scale=.0095,feature='DISTANCE_TO_EDGE'); nv=N(t,'ShaderNodeTexNoise',Scale=.006,Detail=8.); L(tc.outputs['Object'],nv.inputs['Vector']); mv=N(t,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); L(nv.outputs['Color'],mv.inputs[0]); mv.inputs[1].default_value=(170,170,170); L(tc.outputs['Object'],mv.inputs[2]); L(mv.outputs[0],vo.inputs['Vector']); r=ramp(t,vo.outputs['Distance'],[(0,(1,.20,.03)),(.018,(.35,.03,0)),(.07,(.02,.001,0)),(.2,(0,0,0))]); L(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.55
bn=N(t,'ShaderNodeBump',Strength=1.,Distance=14.); L(hv.outputs[0],bn.inputs['Height']); L(bn.outputs[0],b.inputs['Normal'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=1500*math.tan(math.radians(7.2))*3,location=(1050,4350,1500)); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(mo); o.rotation_euler=(1.2,.3,.6)
world([(0,(.05,.008,.002)),(.50,(.34,.062,.014)),(.545,(.15,.026,.010)),(.64,(.034,.009,.009)),(.85,(.007,.004,.008)),(1,(.004,.003,.006))],1.,[((-.55,1,.02),(1.5,.42,.10),40)],.5)
sun((78,0,-62),3.2,(1,.80,.62),.02)
light((0,60,3),40000,(1,.25,.05),12); light((-9,9,1.0),900,(1,.28,.06),1.5); light((11,11,.6),900,(1,.28,.06),1.5)
fogify(900,(.30,.055,.012),30,.75,('moon','lava')); cam((0,-2,2.6),(3.5,60,11.5),27)
if __name__=='__main__': out('/tmp/b/molten')
