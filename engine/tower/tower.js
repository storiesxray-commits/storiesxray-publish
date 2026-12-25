import * as T from 'three';
import {RoundedBoxGeometry as RB} from './jsm/geometries/RoundedBoxGeometry.js';
import {HDRLoader} from './jsm/loaders/HDRLoader.js';
const W=+(new URLSearchParams(location.search).get('w')||1080), H=Math.round(W*16/9);
const cv=document.getElementById('c'); cv.width=W; cv.height=H;
const R=new T.WebGLRenderer({canvas:cv,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
R.setSize(W,H,false); R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap; R.toneMapping=T.NoToneMapping;
const S=new T.Scene(), cam=new T.PerspectiveCamera(24,W/H,.1,40);
const tl=new T.TextureLoader(), tex=(f,srgb,rx=1,ry=1)=>new Promise(r=>tl.load('tex/'+f,t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=2;if(srgb)t.colorSpace=T.SRGBColorSpace;r(t);}));
async function wood(n,o={}){const [a,b,c]=await Promise.all([tex(n+'_Diffuse.jpg',1),tex(n+'_nor_gl.jpg'),tex(n+'_Rough.jpg')]);
  return new T.MeshStandardMaterial({map:a,normalMap:b,roughnessMap:c,roughness:.82,normalScale:new T.Vector2(.7,.7),...o});}
const hdr=await new HDRLoader().loadAsync('tex/christmas_photo_studio_04.hdr'); hdr.mapping=T.EquirectangularReflectionMapping;
const pm=new T.PMREMGenerator(R); S.environment=pm.fromEquirectangular(hdr).texture; S.environmentIntensity=.5; S.environmentRotation=new T.Euler(0,2.2,0);
const M={frame:await wood('black_walnut_veneer_02',{color:0x8f7a70}),door:await wood('european_walnut_veneer_04',{color:0xb79c86}),table:await wood('dark_wooden_planks',{color:0x94796a}),
  inner:new T.MeshStandardMaterial({color:0x1a120d,roughness:.95}),
  brass:new T.MeshStandardMaterial({color:0xd9a953,metalness:1,roughness:.28})};
// UVs in world size so that the grain has the same scale on every piece, each piece cut from another place of the plank
const scan={value:-9},scanHi={value:-9};
const xr=new T.ShaderMaterial({uniforms:{a:scanHi,b:scan,g:{value:1}},transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,side:T.DoubleSide,
 vertexShader:'varying vec3 n,v,w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*normal);v=normalize(cameraPosition-p.xyz);gl_Position=projectionMatrix*viewMatrix*p;}',
 fragmentShader:'uniform float a,b,g;varying vec3 n,v,w;void main(){if(w.y>b||w.y<a)discard;float f=pow(1.-abs(dot(normalize(n),v)),3.);gl_FragColor=vec4(vec3(.16,.80,.70)*(f*.75+.010)*g,1.);}'});
for(const k of ['frame','door','inner','brass'])M[k].onBeforeCompile=q=>{q.uniforms.sa=scanHi;q.uniforms.sb=scan;q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying float wy;').replace('#include <project_vertex>','#include <project_vertex>\nwy=(modelMatrix*vec4(transformed,1.)).y;');q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying float wy;uniform float sa,sb;').replace('#include <map_fragment>','if(wy<sb&&wy>sa)discard;\n#include <map_fragment>');};
const xrays=[];const ghost=o=>{const g=new T.Mesh(o.geometry,xr);g.visible=false;g.renderOrder=5;o.add(g);xrays.push(g);return o;};
let seed=7; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
function box(w,h,d,m,r=.006,s=.55,vert=true){const g=new RB(w,h,d,2,Math.min(r,w/2.2,h/2.2,d/2.2)),p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv,ox=rnd(),oy=rnd();
  for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),ax=Math.abs(n.getX(i)),ay=Math.abs(n.getY(i)),az=Math.abs(n.getZ(i));let a,b;
    if(az>=ax&&az>=ay){a=x;b=y;}else if(ax>=ay){a=z;b=y;}else{a=x;b=z;} if(vert)[a,b]=[b,a]; u.setXY(i,ox+a/s,oy+b/s);}
  const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;return m===M.table?o:ghost(o);}
// paper: fibre noise painted once
function paper(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');fn(x,w,h);const d=x.getImageData(0,0,w,h);for(let i=0;i<d.data.length;i+=4){const n=(rnd()-.5)*13;d.data[i]+=n;d.data[i+1]+=n;d.data[i+2]+=n;}x.putImageData(d,0,0);
  x.globalAlpha=.07;for(let k=0;k<w*h/900;k++){x.strokeStyle=rnd()>.5?'#fff':'#000';x.beginPath();const a=rnd()*w,b=rnd()*h,q=rnd()*6.3;x.moveTo(a,b);x.lineTo(a+Math.cos(q)*14,b+Math.sin(q)*14);x.stroke();}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t;}
export const TH=1.62, OW=.36, Y0=.115;            // opening: height, width, floor
const skyT=paper(512,2048,(x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0d1b3f');g.addColorStop(.55,'#1c3a68');g.addColorStop(1,'#3b6a8f');x.fillStyle=g;x.fillRect(0,0,w,h);
  for(let k=0;k<120;k++){x.fillStyle=`rgba(255,240,205,${.35+.6*rnd()})`;const a=rnd()*w,b=rnd()*h*.9,r=1.5+rnd()*3.2;x.beginPath();for(let j=0;j<8;j++){const q=j*Math.PI/4,s=j%2?r*.42:r*1.5;x.lineTo(a+Math.cos(q)*s,b+Math.sin(q)*s);}x.fill();}});
const moonT=paper(512,512,(x,w)=>{x.fillStyle='#fff3d2';x.fillRect(0,0,w,w);for(const [a,b,r,k] of [[170,190,62,.16],[330,150,38,.12],[300,330,80,.15],[150,350,34,.13],[395,270,28,.12],[235,95,22,.1],[90,260,24,.1],[250,235,20,.1]]){x.fillStyle=`rgba(120,92,58,${k*2.3})`;x.beginPath();x.arc(a,b,r,0,7);x.fill();x.strokeStyle=`rgba(90,66,36,${k*1.9})`;x.lineWidth=4;x.beginPath();x.arc(a-3,b-3,r,2.6,5.2);x.stroke();}});
function cloudShape(w,h,bumps){const s=new T.Shape();s.moveTo(-w/2,0);s.lineTo(w/2,0);for(let k=0;k<bumps;k++){const x1=w/2-(k+1)*w/bumps,r=w/bumps/2;const hh=h*(.55+.45*Math.sin((k+1)*2.3)**2);s.bezierCurveTo(x1+2*r,hh,x1,hh,x1,k==bumps-1?0:hh*.35);}return s;}
export class Tower{
  constructor({side=1,w=OW}={}){this.g=new T.Group();this.side=side;this.leaves=[];this.divs=[];const F=.05,D=.20,g=this.g,add=(o,x,y,z)=>{o.position.set(x,y,z);g.add(o);return o;};
    this.w=w; this.woods=[];
    const post=x=>add(box(F,TH+.03,D,M.frame,.008),x,Y0+TH/2,0);post(-w/2-F/2);post(w/2+F/2);
    add(box(w+2*F+.07,.045,D+.07,M.frame,.012,.55,false),0,Y0+TH+.03,0);add(box(w+2*F+.03,.03,D+.03,M.frame,.01,.55,false),0,Y0+TH+.066,0);
    add(box(w+2*F+.08,.07,D+.08,M.frame,.012,.55,false),0,.035,0);add(box(w+2*F+.03,.045,D+.03,M.frame,.01,.55,false),0,.09,0);
    this.sky=add(new T.Mesh(new T.PlaneGeometry(w,TH),new T.MeshStandardMaterial({map:skyT,color:0x777777,roughness:1,emissive:0xffffff,emissiveMap:skyT,emissiveIntensity:.42})),0,Y0+TH/2,-D/2+.012);
    for(const x of [-1,1]){const p=add(new T.Mesh(new T.PlaneGeometry(D-.01,TH),M.inner),x*(w/2-.0005),Y0+TH/2,0);p.rotation.y=-x*Math.PI/2;p.receiveShadow=true;}
    const cm=[0x274d78,0x355f88,0x9fb6c6];
    [[.12,.055,0],[.42,.05,1],[.78,.045,0],[1.12,.05,1],[1.42,.04,0]].forEach(([y,h,c],i)=>{const o=add(new T.Mesh(new T.ExtrudeGeometry(cloudShape(w*.62,h,4),{depth:.003,bevelEnabled:false}),new T.MeshStandardMaterial({color:cm[c],roughness:1})),(i%2?1:-1)*w*.2,Y0+y,-D/2+.028+.012*(i%2));o.castShadow=o.receiveShadow=true;});
    this.moon=new T.Group();const disc=new T.Mesh(new T.CylinderGeometry(.088,.088,.007,72),[new T.MeshStandardMaterial({color:0xfff0cf,emissive:0xffe2a8,emissiveIntensity:.5}),new T.MeshStandardMaterial({map:moonT,emissive:0xffffff,emissiveMap:moonT,emissiveIntensity:.78,roughness:1,color:0x555555}),new T.MeshStandardMaterial({color:0xfff0cf})]);
    disc.rotation.x=Math.PI/2;disc.castShadow=false;disc.rotation.y=Math.PI/2;this.moon.add(disc);
    const hc=document.createElement('canvas');hc.width=hc.height=256;const hx=hc.getContext('2d'),hg=hx.createRadialGradient(128,128,20,128,128,128);hg.addColorStop(0,'rgba(255,220,150,.40)');hg.addColorStop(.4,'rgba(170,190,230,.12)');hg.addColorStop(1,'rgba(120,160,220,0)');hx.fillStyle=hg;hx.fillRect(0,0,256,256);
    this.halo=new T.Mesh(new T.PlaneGeometry(.44,.44),new T.MeshBasicMaterial({map:new T.CanvasTexture(hc),transparent:true,depthWrite:false,blending:T.AdditiveBlending}));this.halo.position.z=-.006;this.moon.add(this.halo);
    this.ml=new T.PointLight(0xffdfae,.11,1.0,1.6);this.ml.position.z=.045;this.moon.add(this.ml);g.add(this.moon);this.setMoon(0);
    const cc=document.createElement('canvas');cc.width=cc.height=128;const cx=cc.getContext('2d');cx.filter='blur(9px)';cx.fillStyle='rgba(0,0,0,.95)';cx.fillRect(22,22,84,84);const cs=new T.Mesh(new T.PlaneGeometry(.86,.52),new T.MeshBasicMaterial({map:new T.CanvasTexture(cc),transparent:true,depthWrite:false}));cs.rotation.x=-Math.PI/2;cs.position.y=.002;g.add(cs);
    this.doorsG=new T.Group();g.add(this.doorsG);}
  setMoon(k){const r=.088;this.moon.position.set(Math.sin(k*5.2)*.028,Y0+r*.9+(TH-1.9*r)*k,-.052);}
  layout(edges,labels){ // edges 0..1 from bottom to top, incl. 0 and 1
    this.doorsG.clear();this.leaves=[];const w=this.w,z=.088,t=.017;
    for(let i=0;i<edges.length-1;i++){const y0=Y0+edges[i]*TH,h=(edges[i+1]-edges[i])*TH-.007,p=new T.Group(),s=this.side;p.position.set(s*(w/2-.002),y0+.0035+h/2,z);
      const leaf=box(w-.002,h,t,M.door,.005,.5);leaf.position.set(-s*(w-.002)/2,0,0);p.add(leaf);
      const fr=.026,ih=h-2*fr,iw=w-.002-2*fr;if(ih>.03)for(const zz of [1,-1]){const pan=box(iw,ih,.008,M.frame,.0035,.5);pan.position.set(-s*(w-.002)/2,0,zz*(t/2+.0012));p.add(pan);}
      const kn=new T.Mesh(new T.SphereGeometry(.0095,24,16),M.brass);kn.position.set(-s*(w-.022),0,t/2+.013);kn.castShadow=true;p.add(kn);const st=new T.Mesh(new T.CylinderGeometry(.004,.006,.012,16),M.brass);st.rotation.x=Math.PI/2;st.position.set(-s*(w-.022),0,t/2+.005);p.add(st);
      for(const e of h>.2?[-1,1]:[0]){const hi=new T.Mesh(new T.CylinderGeometry(.0052,.0052,Math.min(.04,h*.4),16),M.brass);hi.position.set(.002,e*(h/2-.05),t/2);hi.castShadow=true;p.add(hi);}
      if(labels&&labels[i]){const c=document.createElement('canvas');c.width=512;c.height=160;const x=c.getContext('2d');x.font='700 118px SGr';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#f0c477';x.letterSpacing='14px';x.fillText(labels[i],256,86);const tt=new T.CanvasTexture(c);tt.colorSpace=T.SRGBColorSpace;tt.anisotropy=2;
        const lm=new T.Mesh(new T.PlaneGeometry(.272,.085),new T.MeshStandardMaterial({map:tt,transparent:true,metalness:.7,roughness:.35,emissive:0xffc46a,emissiveMap:tt,emissiveIntensity:.22}));lm.position.set(-s*(w-.002)/2,0,t/2+.0062);p.add(lm);}
      this.doorsG.add(p);this.leaves.push({p,h,y0:edges[i],y1:edges[i+1]});
      if(i){const dv=box(w,.0075,.165,M.frame,.002,.5,false);dv.position.set(0,y0,-.006);this.doorsG.add(dv);this.divs.push(dv);}}}
  open(i,a){this.leaves[i].p.rotation.y=this.side*a;}
}

// ---- set
const table=box(5,.08,2.6,M.table,.01,1.5,false);table.position.set(0,-.04,1.2);table.scale.z=2.1;S.add(table);
const key=new T.SpotLight(0xffd2a0,40,12,.42,.8,1.7);key.position.set(-2.1,3.1,2.9);key.target.position.set(0,.8,0);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.camera.near=1;key.shadow.camera.far=8;key.shadow.bias=-.0004;key.shadow.normalBias=.006;S.add(key,key.target);
const rim=new T.SpotLight(0xffa24d,30,10,.6,.9,1.7);rim.position.set(2.2,2.2,-1.9);rim.target.position.set(0,.8,0);S.add(rim,rim.target);
const cool=new T.DirectionalLight(0x8fb8ff,.18);cool.position.set(2,1.5,3);S.add(cool);
const bgT=new T.Texture();
await new Promise(r=>{const f=new FontFace('SGr','url(SpaceGrotesk-700.ttf)');f.load().then(x=>{document.fonts.add(x);r();});});
// accumulation: n passes per frame, each with its own light, pixel and time: soft shadows, smooth edges and real motion blur in one go
const opt={type:T.HalfFloatType,colorSpace:T.LinearSRGBColorSpace};
const A=new T.WebGLRenderTarget(W,H,{...opt,samples:0}),B=new T.WebGLRenderTarget(W,H,{...opt,depthBuffer:false});
const q=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{t:{value:A.texture},k:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t;uniform float k;varying vec2 u;void main(){gl_FragColor=texture2D(t,u)*k;}',blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,depthTest:false,depthWrite:false,transparent:true}));
const bw=W/6|0,bh=H/6|0,B1=new T.WebGLRenderTarget(bw,bh,{...opt,depthBuffer:false}),B2=new T.WebGLRenderTarget(bw,bh,{...opt,depthBuffer:false});
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',nd={depthTest:false,depthWrite:false};
const br=new T.Mesh(q.geometry,new T.ShaderMaterial({uniforms:{t:{value:B.texture},p:{value:new T.Vector2(1/W,1/H)}},vertexShader:VS,fragmentShader:'uniform sampler2D t;uniform vec2 p;varying vec2 u;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++)s+=min(max(texture2D(t,u+p*(vec2(i,j)*1.5-2.25)).rgb-.72,0.),1.5);gl_FragColor=vec4(s/16.,1.);}',...nd}));
const bl=new T.Mesh(q.geometry,new T.ShaderMaterial({uniforms:{t:{value:null},d:{value:new T.Vector2()}},vertexShader:VS,fragmentShader:'uniform sampler2D t;uniform vec2 d;varying vec2 u;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float g=exp(-float(i*i)*.018);s+=texture2D(t,u+d*float(i)).rgb*g;w+=g;}gl_FragColor=vec4(s/w,1.);}',...nd}));
const f=new T.Mesh(q.geometry,new T.ShaderMaterial({uniforms:{t:{value:B.texture},b:{value:B1.texture},g:{value:null},gv:{value:1.0},e:{value:1.0},v:{value:.42}},vertexShader:VS,fragmentShader:`uniform sampler2D t,b,g;uniform float e,v,gv;varying vec2 u;
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec4 a=texture2D(t,u);vec2 q=(u-.5)*vec2(.95,1.05);float vg=1.-v*smoothstep(.12,.52,dot(q,q)*1.6);vec3 c=pow(aces(a.rgb*e*vg*1.12),vec3(1./2.2));vec3 bl=pow(aces(texture2D(b,u).rgb*.55),vec3(1./2.2));vec3 bg=texture2D(g,u).rgb*gv*mix(1.,vg,step(gv,.999));c=c+bg*(1.-clamp(a.a,0.,1.));c=1.-(1.-c)*(1.-bl*.55);gl_FragColor=vec4(c,1.);}`,...nd}));
const sb=new T.Scene(),sl=new T.Scene();sb.add(br);sl.add(bl);
const o2=new T.OrthographicCamera(-1,1,1,-1,0,1),sq=new T.Scene();sq.add(q);const sf=new T.Scene();sf.add(f);
const hal=(i,b)=>{let r=0,g=1;i++;while(i){g/=b;r+=g*(i%b);i=Math.floor(i/b);}return r;};
let last=null;
window.X={xr,scan,scanHi,TW:{},xray(on){xrays.forEach(g=>g.visible=on);},T,S,cam,Tower,key,rim,cool,M,TH,Y0,OW,rnd,paper,box,table,f,R,moonT,skyT,cloudShape,ghost,
 async bg(url){if(!url||url===last)return;last=url;const im=new Image();im.src=url;await im.decode();const t=new T.Texture(im);t.generateMipmaps=false;t.minFilter=T.LinearFilter;t.needsUpdate=true;const o=f.material.uniforms.g.value;f.material.uniforms.g.value=t;if(o)o.dispose();},
 render(t,n,set,shutter=.5/60){R.autoClear=true;R.setRenderTarget(B);R.setClearColor(0,0);R.clear();const kp=key.position.clone();
  for(let i=0;i<n;i++){set(t+((i+.5)/n-.5)*shutter);const a=hal(i,2)*6.283,r=Math.sqrt(hal(i,3))*.2;key.position.set(kp.x+Math.cos(a)*r,kp.y+Math.sin(a)*r,kp.z);
   cam.setViewOffset(W,H,hal(i,2)-.5,hal(i,3)-.5,W,H);R.autoClear=true;if(i)R.shadowMap.autoUpdate=(i%2==0);R.setRenderTarget(A);R.render(S,cam);R.shadowMap.autoUpdate=true;q.material.uniforms.k.value=1/n;R.autoClear=false;R.setRenderTarget(B);R.render(sq,o2);}
  key.position.copy(kp);R.autoClear=true;R.setRenderTarget(B1);R.render(sb,o2);bl.material.uniforms.t.value=B1.texture;bl.material.uniforms.d.value.set(1/bw,0);R.setRenderTarget(B2);R.render(sl,o2);bl.material.uniforms.t.value=B2.texture;bl.material.uniforms.d.value.set(0,1/bh);R.setRenderTarget(B1);R.render(sl,o2);R.setRenderTarget(null);R.render(sf,o2);},
 grab(q=.95){return cv.toDataURL('image/jpeg',q);}};
await import('./shots.js'); window.READY=true;
