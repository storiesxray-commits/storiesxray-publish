/* xr063 s14-s17: the boulder of the experiment's game and what the X-ray finds inside (a coiled snake skeleton).
   Ray-marched in WebGL2, pure function of time: ROCK.init(canvas); ROCK.draw({cam:[x,y,z], aim:[x,y,z], fov, scan, tight, grow}).
   scan = x of the mint line in 0..1 of the width; everything left of it is seen through. */
(function () {
  const VS = `#version 300 es
in vec2 a; void main(){ gl_Position = vec4(a,0.,1.); }`;
  const FS = `#version 300 es
precision highp float; out vec4 O;
uniform vec2 R; uniform vec3 CAM, AIM; uniform float FOV, SCAN, TIGHT, SEED, FAIL, SPLIT, ZAP;
const vec3 MINT = vec3(.24,.80,.70); const vec3 SUN = normalize(vec3(-.90,.27,.02));
float h1(vec3 p){ p = fract(p*.3183099+vec3(.71,.113,.419)); p *= 17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*f*(f*(f*6.-15.)+10.);
  return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z); }
const mat3 M3 = mat3(.0,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fbm(vec3 p,int o){ float a=.5,s=0.; for(int i=0;i<8;i++){ if(i>=o) break; s+=a*n3(p); p=M3*p*2.03; a*=.5; } return s; }
float ridge(vec3 p,int o){ float a=.5,s=0.; for(int i=0;i<6;i++){ if(i>=o) break; s+=a*(1.-abs(2.*n3(p)-1.)); p=M3*p*2.1; a*=.5; } return s; }
float smax(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25; }
float smin(float a,float b,float k){ return -smax(-a,-b,k); }
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,-s,s,c); }
// ---- the boulder: a sphere cut by weathered planes, layered and cracked
float rockBase(vec3 p){
  vec3 q=(p-vec3(0.,.80,0.))/vec3(1.30,1.0,1.14); float d=length(q)-1.02;
  d=smax(d,dot(q,normalize(vec3(.55,.62,.55)))-.86,.16); d=smax(d,dot(q,normalize(vec3(-.72,.42,.52)))-.88,.14);
  d=smax(d,dot(q,normalize(vec3(.95,.10,.25)))-.90,.12); d=smax(d,dot(q,normalize(vec3(-.15,.98,-.1)))-.86,.20);
  d=smax(d,dot(q,normalize(vec3(-.30,-.10,.95)))-.90,.12); d=smax(d,dot(q,normalize(vec3(.25,-.25,.93)))-.92,.10); return d; }
float rock(vec3 p,int o){ float d=rockBase(p); if(d>.35) return d-.12;
  vec3 q=p*vec3(1.,1.35,1.)+SEED; d-=.17*(fbm(q*1.5,o)-.5); d-=.035*(ridge(q*3.3,max(o-2,1))-.55);
  float cr=abs(n3(q*vec3(1.1,2.3,1.1)+2.2*vec3(fbm(q*2.6,4)))-.5); d+=.030*exp(-cr*95.)*smoothstep(.42,.60,n3(q*1.7+4.)); return d; }
float ground(vec3 p,int o){ if(p.y>.55) return p.y-.32; float r=length(p.xz-vec2(0.,.0)); float h=.10*(n3(p*vec3(.55,0.,.55))-.5)+.018*sin(p.x*9.+3.*n3(p*1.3)+p.z*3.5)*smoothstep(1.2,2.6,r)*n3(p*.8+3.);
  h+=.10*exp(-pow((r-1.28)/.34,2.)); if(o>4) h+=.012*fbm(p*14.,3); return p.y-h; }
float pebbles(vec3 p){ if(p.y>.34) return p.y-.24; vec2 c=floor(p.xz/.42); float d=1e3; for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){ vec2 g=c+vec2(i,j); float s=h1(vec3(g,3.)); if(s<.55) continue; vec2 o=(g+.5+.32*(vec2(h1(vec3(g,1.)),h1(vec3(g,2.)))*2.-1.))*.42; if(length(o)<1.34) continue; float r=.02+.075*pow(s-.45,2.)*3.; vec3 k=p-vec3(o.x,r*.45,o.y); k.xz*=rot(s*40.); d=min(d,(length(k*vec3(1.,1.5,1.25))-r)*.62+.012*(n3(k*22.)-.5)); } return d; }
float world(vec3 p,int o,out int m){ float a=rock(p,o), b=ground(p,o), c=pebbles(p); m=0; float d=a; if(b<d){d=b;m=1;} if(c<d){d=c;m=2;} return d; }
// ---- the snake: one spine coiled in a cone, a pair of thin ribs on every vertebra, the skull resting on top
const float TURN=6.2831853; const float TH1=3.62*TURN;
vec3 spine(float th){ float u=th/TURN, k=smoothstep(2.75,3.62,u); float r=mix(.80-.148*u,.20,k)*(1.-.07*TIGHT), y=.15+.185*u+.30*k*k; return vec3(r*cos(th),y,r*sin(th)); }
float bodyR(float u){ return .118*smoothstep(-.02,.55,u)*(1.-.42*smoothstep(2.7,3.5,u)); }
vec2 coil(vec3 p){ float ph=atan(p.z,p.x); if(ph<0.) ph+=TURN; float best=1e3, mt=0.;
  for(int i=0;i<4;i++){ float th=ph+TURN*float(i); if(th>TH1) continue; float u=th/TURN; vec3 c=spine(th); float r=length(c.xz), a=bodyR(u);
    vec2 q=vec2(length(p.xz)-r,p.y-c.y); float dd=length(q); if(dd-a>.12){ best=min(best,dd-a-.02); continue; }
    float ds=r*TURN; float sp=.0375; float s=(.80*th-.5*.148*th*th/TURN)/sp+TIGHT*3.0; float f=(fract(s)-.5)*sp;      // arc length -> vertebra index
    vec3 l=vec3(f,q); // along, radial, up ; spine runs on the upper inside of the body
    vec3 v=l-vec3(0.,0.,a*.62); float vb=length(v*vec3(.72,1.,1.))-.0175*(.6+a*4.); vb=smin(vb,length(vec2(v.x*1.6,max(abs(v.z-.018)-.014,0.)))+abs(v.y)*.8-.0045,.008); // body + spine process
    float ar=atan(l.y,-(l.z-a*.02)); float arcR=a*(.92+.10*cos(ar)); float rr=length(vec2(l.y,l.z))-arcR; float lean=(3.1416-abs(ar))*.0090;       // ribs sweep back as they go down, open at the belly
    float rb=length(vec2(rr,l.x+lean-.012))-.0044*(1.-.45*smoothstep(1.4,.35,abs(ar))); rb=max(rb,(.42-abs(ar))*a); 
    if(vb<best){best=vb;mt=1.;} if(rb<best){best=rb;mt=2.;} }
  return vec2(best,mt); }
float ell(vec3 p,vec3 r){ float k0=length(p/r), k1=length(p/(r*r)); return k0*(k0-1.)/k1; }
float seg(vec3 p,vec3 a,vec3 b,float r1,float r2){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-mix(r1,r2,h); }
vec3 HP; mat3 HM;
void headFrame(){ vec3 e=spine(TH1), e2=spine(TH1-.12); vec3 f=normalize(vec3(.90,.06,.62)); HP=e+f*.19+vec3(0.,.100,0.); vec3 s=normalize(cross(vec3(0,1,0),f)); HM=mat3(s,cross(f,s),f); }
float skull(vec3 p){ vec3 q=(p-HP)*HM; if(length(q)>.62) return length(q)-.52; q*=1.0/2.05; vec3 m=vec3(abs(q.x),q.yz); // x side, y up, z forward (mirror)
  float d=ell(q-vec3(0.,.006,-.045),vec3(.036,.030,.072)); d=smin(d,ell(q-vec3(0.,.020,.030),vec3(.040,.015,.062)),.016); d=smin(d,ell(q-vec3(0.,.006,.108),vec3(.026,.017,.026)),.020);     // low braincase, flat brow, blunt snout
  d=smin(d,seg(m,vec3(.026,.026,.052),vec3(.046,.024,.012),.0085,.0080),.010);                                                                                                               // brow ridge over the eye
  d=smax(d,-ell(m-vec3(.046,.006,.044),vec3(.027,.0205,.030)),.006); d=smax(d,-ell(m-vec3(.017,.012,.128),vec3(.0045,.0035,.007)),.002); d=smax(d,-ell(q-vec3(0.,-.030,.02),vec3(.022,.020,.10)),.006);   // eye socket, nostrils, hollow palate
  d=min(d,seg(m,vec3(.045,.020,.012),vec3(.050,-.008,.006),.0062,.0046)); d=min(d,seg(m,vec3(.032,.000,-.076),vec3(.068,-.030,-.108),.0085,.0068));                                             // bone behind the eye, hinge
  d=smin(d,min(seg(m,vec3(.020,-.010,.118),vec3(.040,-.014,.088),.0085,.0078),seg(m,vec3(.040,-.014,.088),vec3(.056,-.016,.020),.0078,.0050)),.007);                                             // upper jaw
  float open=.40; vec3 j=m-vec3(.066,-.036,-.106); j.yz*=rot(-open); d=min(d,min(seg(j,vec3(0.),vec3(-.004,-.004,.125),.0080,.0068),seg(j,vec3(-.004,-.004,.125),vec3(-.056,.002,.212),.0068,.0048)));   // lower jaw, dropped open
  float z2=clamp(floor((j.z-.10)/.0135+.5),0.,7.)*.0135+.10; float jx=mix(-.003,-.050,clamp((z2-.120)/.085,0.,1.)); d=min(d,seg(j,vec3(jx,.002,z2),vec3(jx-.002,.019,z2-.009),.0030,.0004));
  float z3=clamp(floor((m.z-.02)/.0135+.5),0.,5.)*.0135+.02; float ux=mix(.055,.036,clamp((z3-.02)/.08,0.,1.)); d=min(d,seg(m,vec3(ux,-.018,z3),vec3(ux-.003,-.033,z3-.007),.0028,.0004));
  d=min(d,min(seg(m,vec3(.024,-.012,.112),vec3(.027,-.040,.120),.0062,.0044),seg(m,vec3(.027,-.040,.120),vec3(.026,-.070,.104),.0044,.0004)));                                                  // the fang
  return d*2.05; }
vec2 bones(vec3 p){ vec2 c=coil(p); float s=skull(p); return s<c.x?vec2(s,3.):c; }
vec3 sky(vec3 d){ float y=max(d.y,0.); vec3 c=mix(vec3(.46,.17,.06),vec3(.075,.085,.15),smoothstep(0.,.34,y)); c=mix(c,vec3(.022,.035,.075),smoothstep(.2,.9,y)); float s=max(dot(d,SUN),0.); return c*.50+vec3(1.,.50,.18)*(.32*pow(s,7.)+.25*pow(s,60.)); }
float shadow(vec3 o,vec3 d){ float t=.03,r=1.; for(int i=0;i<30;i++){ vec3 q=o+d*t; if(q.y>2.1) break; float h=min(rock(q,3),pebbles(q)); r=min(r,9.*h/t); t+=clamp(h,.03,.35); if(r<.005||t>6.) break; } r=clamp(r,0.,1.); return r*r*(3.-2.*r); }
vec3 stone(vec3 ro,vec3 rd){ float t=ro.y>2.1&&rd.y<0.?(2.1-ro.y)/rd.y:0.; if(rd.y>0.&&length(cross(rd,vec3(0.,.85,0.)-ro))>1.75) return sky(rd); int m=0; float d=1.; vec3 p; bool hit=false; for(int i=0;i<120;i++){ p=ro+rd*t; if(p.y>2.1&&rd.y>=0.) break; d=world(p,t>9.?2:4,m); if(d<.0010*t){hit=true;break;} t+=d*(m==0?.74:.90); if(t>24.) break; }
  if(!hit) return sky(rd); p=ro+rd*t; int k; float e=.0011*t; vec2 z=vec2(e,0.); int oc=t>9.?5:7; float c0=world(p,oc,k); vec3 n=normalize(vec3(world(p+z.xyy,oc,k)-c0,world(p+z.yxy,oc,k)-c0,world(p+z.yyx,oc,k)-c0));
  vec3 al; float ro_=1.; if(m==0){ vec3 q=p*vec3(1.,1.35,1.)+SEED; float f=fbm(q*3.2,6), g=fbm(q*17.,4); al=mix(vec3(.30,.185,.115),vec3(.52,.37,.25),smoothstep(.3,.7,f)); al*=.62+.75*g; float st=fbm(vec3(q.x*.8,q.y*7.,q.z*.8),4); al*=mix(.74,1.15,smoothstep(.35,.62,st)); float cr=abs(n3(q*vec3(1.1,2.3,1.1)+2.2*vec3(fbm(q*2.6,4)))-.5); al*=1.-.62*exp(-cr*80.)*smoothstep(.42,.60,n3(q*1.7+4.)); al=mix(al,vec3(.60,.50,.38)*.8,smoothstep(.55,.95,n.y)*.55*smoothstep(.4,.6,g)); al*=.86+.30*step(.80,h1(floor(q*95.))); }
  else if(m==1){ float g=fbm(p*vec3(3.,1.,3.),5); al=mix(vec3(.42,.27,.165),vec3(.56,.39,.25),g); al*=.80+.42*h1(floor(p*170.)); } else al=vec3(.33,.225,.155)*(.6+.8*n3(p*30.));
  float sh=shadow(p+n*.012,SUN), nl=max(dot(n,SUN),0.); float ao=0.,s=1.; for(int i=1;i<6;i++){ float h=.045*float(i*i)*.55; ao+=(h-world(p+n*h,4,k))*s; s*=.62; } ao=clamp(1.-1.9*ao,0.,1.);
  vec3 L=vec3(1.,.52,.22)*2.5*nl*sh+vec3(.13,.19,.34)*ao*(.45+.55*n.y)*.62+vec3(.50,.24,.11)*ao*max(-n.y*.5+.45,0.)*.22+vec3(.20,.42,.62)*pow(max(dot(n,normalize(vec3(.8,.35,-.6))),0.),2.)*.42*ao;
  vec3 c=al*L; vec3 hv=normalize(SUN-rd); c+=vec3(1.,.65,.38)*pow(max(dot(n,hv),0.),26.)*.10*sh; return mix(c,sky(normalize(vec3(rd.x,.03,rd.z))),1.-exp(-t*t*.0032)); }
// ---- seen through: a radiograph with depth. Stone = faint density; bone = lit form + thickness
vec3 xray(vec3 ro,vec3 rd){ vec3 c=vec3(.0045,.010,.013); float t=0.; vec3 p; float b=1e3; for(int i=0;i<90;i++){ p=ro+rd*t; b=rock(p,4); if(b<.002) break; t+=b*.8; if(t>16.) break; }
  int k; if(t<16.){ float e=.02; vec2 z=vec2(e,0.); vec3 n=normalize(vec3(rock(p+z.xyy,4)-b,rock(p+z.yxy,4)-b,rock(p+z.yyx,4)-b)); float fr=pow(1.-abs(dot(n,rd)),2.6); c+=MINT*(.30*fr+.007);
    float tt=t+.02, th=0., tf=0.; bool hit=false; vec3 hp; float mt=0.; for(int i=0;i<190;i++){ vec3 q=ro+rd*tt; if(rockBase(q)>.12&&tt>t+.25) break; vec2 h=bones(q); if(h.x<.0009&&!hit){hit=true;hp=q;tf=tt;mt=h.y;} float st=hit?max(abs(h.x),.006):h.x*.70; if(h.x<.002) th+=min(st,.02); tt+=clamp(st,.0012,.12); if(tt>t+3.2) break; }
    c+=MINT*.016*(1.-exp(-(tt-t)*1.1));
    if(hit){ float e2=.0012; vec2 y=vec2(e2,0.); float d0=bones(hp).x; vec3 n2=normalize(vec3(bones(hp+y.xyy).x-d0,bones(hp+y.yxy).x-d0,bones(hp+y.yyx).x-d0)); float dep=exp(-max(tf-t-.12,0.)*1.05);
      float key=max(dot(n2,normalize(vec3(-.55,.65,.55))),0.), rim=pow(1.-max(dot(n2,-rd),0.),2.); float ao=clamp(bones(hp+n2*.03).x/.03,0.,1.)*.6+.4; vec3 bc=mix(MINT,vec3(.80,1.,.95),.55*key+.35*rim);
      c+=bc*(mt>2.5?(.055+.42*key+.95*rim)*ao*ao:(.12+.62*key+.52*rim)*ao)*dep; if(ZAP>0.){ float wy=mix(.02,1.75,ZAP), a1=atan(hp.z,hp.x), n1=n3(vec3(a1*9.,hp.y*26.,ZAP*34.)); float cur=exp(-pow((hp.y-wy+.05*sin(a1*3.))/.085,2.))*(.35+1.5*n1*n1)+exp(-max(wy-hp.y,0.)*3.2)*step(hp.y,wy)*pow(n3(vec3(a1*16.,hp.y*44.,ZAP*60.)),5.)*2.2; c+=vec3(.62,.86,1.)*cur*1.5*dep; } c+=MINT*min(th*2.4,.22); } }
  else { float g=(0.05-ro.y)/rd.y; if(g>0.&&g<14.){ vec3 q=ro+rd*g; float r=length(q.xz); c+=MINT*.030*exp(-r*.42)*(.5+n3(q*3.)); } }
  return c; }
vec3 aces(vec3 x){ x*=.92; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ headFrame(); vec3 acc=vec3(0.); vec3 w=normalize(AIM-CAM), u=normalize(cross(w,vec3(0,1,0))), v=cross(u,w); float f=1./tan(FOV*.5);
  for(int s=0;s<AA*AA;s++){ vec2 o=(vec2(s%AA,s/AA)+.5)/float(AA); vec2 px=(gl_FragCoord.xy-.5+o); vec2 q=(2.*px-R)/R.y; vec3 rd=normalize(q.x*u+q.y*v+f*w); float lx=px.x/R.x-SCAN; vec2 fx=px;
    if(SPLIT>0.){ float side=px.x/R.x<SPLIT?0.:1.; float mid=side<.5?SPLIT*.5:(1.+SPLIT)*.5; q.x-=(2.*mid-1.)*R.x/R.y; rd=normalize(q.x*u+q.y*v+f*w); lx=side<.5?-1.:1.; }
    vec3 c=(lx<0.&&FAIL<.5)?xray(CAM,rd):stone(CAM,rd); if(FAIL>.5){ float near=exp(-abs(lx)*22.); vec3 sp=vec3(0.); for(int i=0;i<3;i++){ vec2 g=floor(px/vec2(2.5,3.)+float(i)*13.); float r=h1(vec3(g,floor(SCAN*160.)+float(i))); sp+=MINT*step(.955,r)*near; } c+=sp*1.9; }
    if(SPLIT>0.){ c+=mix(MINT,vec3(.85,1.,.97),.5)*smoothstep(.0030,.0008,abs(px.x/R.x-SPLIT))*1.8; } else { float g=lx<0.?exp(lx*26.)*.13:exp(-lx*60.)*.10; c+=MINT*g; c+=mix(MINT,vec3(.85,1.,.97),.5)*smoothstep(.0022,.0006,abs(lx))*2.2; } acc+=aces(c); }
  vec3 c=pow(acc/float(AA*AA),vec3(1./2.2)); O=vec4(c,1.); }`;
  let gl, pr, U = {}, W, H;
  window.ROCK = {
    init(cv, aa = 2) {
      W = cv.width; H = cv.height; gl = cv.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false }); pr = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS.replace("precision highp float;", `precision highp float;\n#define AA ${aa}\n`)]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }
      gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const a = gl.getAttribLocation(pr, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0); for (const n of ["R", "CAM", "AIM", "FOV", "SCAN", "TIGHT", "SEED", "FAIL", "SPLIT", "ZAP"]) U[n] = gl.getUniformLocation(pr, n);
    },
    draw(o) {
      gl.viewport(0, 0, W, H); gl.uniform2f(U.R, W, H); gl.uniform3f(U.CAM, ...o.cam); gl.uniform3f(U.AIM, ...o.aim); gl.uniform1f(U.FOV, o.fov || .6); gl.uniform1f(U.SCAN, o.scan); gl.uniform1f(U.TIGHT, o.tight || 0); gl.uniform1f(U.SEED, o.seed || 0); gl.uniform1f(U.FAIL, o.fail || 0); gl.uniform1f(U.SPLIT, o.split || 0); gl.uniform1f(U.ZAP, o.zap || 0);
      gl.enable(gl.SCISSOR_TEST); const n = 120; for (let y = 0; y < H; y += n) { gl.scissor(0, y, W, n); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); } gl.disable(gl.SCISSOR_TEST);
    },
    /* s14, film clock: the line crosses 21.75 -> 22.95, the camera goes round to the skull by 23.6 */
    s14(t) { const sm = (a, b) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10); }, k = sm(21.5, 24.3), az = -.42 + .62 * k, r = 5.7 - 2.5 * k; return { cam: [Math.sin(az) * r, 1.55 + .30 * k, Math.cos(az) * r], aim: [.02 * k, .74 + .22 * k, 0], fov: .62, scan: -.02 + 1.05 * sm(21.6, 23.05), tight: sm(21.8, 24.6), zap: t < 22.98 ? 0 : Math.min(1, (t - 22.98) / .92) }; },
  };
})();
