/* xr063 s09-s10 (and s22, s28, s30): the chat built as a place. Her sentence is a block of lit glass; under it, where a reply should be, the
   wall opens into a dark shaft. A stone with 'No.' falls into it (free fall) and fits. Ray-marched WebGL2, pure function of time.
   GAP.init(canvas, aa); GAP.draw({cam, aim, fov, slab: height of the stone above its seat, dust: s since the impact (<0 = not yet), t}) */
(function () {
  const VS = `#version 300 es
in vec2 a; void main(){ gl_Position = vec4(a,0.,1.); }`;
  const FS = `#version 300 es
precision highp float;
#define AA __AA__
out vec4 O;
uniform vec2 R; uniform vec3 CAM, AIM; uniform float FOV, SLAB, DUST, T, WARM, TILT; uniform vec3 LK; uniform sampler2D TX;      // TX: r = sentence, g = 'No.' height, b = 'No.' soft
const vec3 MINT=vec3(.24,.80,.70);
float h1(vec3 p){ p=fract(p*.3183099+vec3(.71,.113,.419)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z); }
const mat3 M3=mat3(.0,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fbm(vec3 p,int o){ float a=.5,s=0.; for(int i=0;i<7;i++){ if(i>=o)break; s+=a*n3(p); p=M3*p*2.03; a*=.5; } return s; }
float rbox(vec3 p,vec3 b,float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
const vec3 GB=vec3(1.30,.36,.17), GC=vec3(.18,.74,.20);            // glass sentence
const vec3 SB=vec3(1.33,.60,.42), SC=vec3(0.,-.55,-.57);           // the stone, seated
float slot(vec3 p){ return rbox(p-vec3(0.,-.55,-1.0),vec3(1.38,.625,2.6),.07); }
float shaft(vec3 p){ return rbox(p-vec3(0.,1.0,-1.66),vec3(1.38,6.5,1.55),.07); }
float wall(vec3 p,int o){ float d=p.z; float w=max(d,-min(slot(p),shaft(p))); if(o>3&&abs(w)<.05) w+=.010*(fbm(p*vec3(1.6,1.6,1.),o)-.5)+.0010*n3(p*60.); return w; }
vec2 uvS(vec3 p){ return vec2((p.x/1.33+1.)*.5,(p.y/.60+1.)*.25+.0); }
vec3 loc(vec3 p){ vec3 q=p-SC-vec3(0.,SLAB,0.); float c=cos(TILT),n=sin(TILT); return vec3(c*q.x+n*q.y,-n*q.x+c*q.y,q.z); }   // the stone's own frame: a guess jams a few degrees askew
float stone(vec3 p,int o){ vec3 q=loc(p); float d=rbox(q,SB,.055); if(abs(d)<.08){ d+=.034*(fbm(q*vec3(2.6,3.4,2.6)+4.,o)-.5)+(o>5?.012*(fbm(q*17.,3)-.5):0.); if(o>3&&q.z>.30){ float e=texture(TX,uvS(q)).b; d+=.050*smoothstep(.15,.85,e); } } return d; }
float glass(vec3 p){ return rbox(p-GC,GB,.17); }
float solid(vec3 p,int o,out int m){ float a=wall(p,o),b=stone(p,o); m=a<b?0:1; return min(a,b); }
float shadow(vec3 o,vec3 l,float mx){ float t=.02,r=1.; int m; for(int i=0;i<40;i++){ float h=min(solid(o+l*t,2,m),glass(o+l*t)+.02); r=min(r,7.*h/t); t+=clamp(h,.015,.25); if(r<.005||t>mx)break; } r=clamp(r,0.,1.); return r*r*(3.-2.*r); }
vec3 shade(vec3 p,vec3 n,vec3 rd,int m){ vec3 al; float gl=.10; if(m==0){ float f=fbm(p*vec3(3.,3.,2.),5); al=mix(vec3(.030,.040,.052),vec3(.062,.078,.095),f); gl=.16; } else { vec3 s=loc(p),q=s+SC; float f=fbm(q*4.+2.,6),g=fbm(q*26.,4),st=fbm(vec3(q.x*1.6,q.y*6.,q.z*1.6)+3.,5),cr=abs(n3(q*vec3(2.1,3.4,2.1)+1.9*vec3(fbm(q*5.,4)))-.5); al=mix(vec3(.225,.185,.15),vec3(.50,.43,.35),smoothstep(.38,.62,f*.72+st*.28)); al*=.48+1.05*g; al*=1.-.70*exp(-cr*70.)*smoothstep(.46,.60,n3(q*2.3+7.)); al*=.80+.42*n3(q*74.)*n3(q*41.+5.)*1.6; if(s.z>.30) al=mix(al,vec3(.86,.80,.68),smoothstep(.45,.62,texture(TX,uvS(s)).g)*.92); }
  vec3 L=LK-p; float ld=length(L); L/=ld; float k=max(dot(n,L),0.)*shadow(p+n*.01,L,ld)*15./(ld*ld); vec3 c=al*vec3(1.,.70,.44)*k*1.9*WARM; vec3 hv=normalize(L-rd); c+=vec3(1.,.72,.45)*gl*pow(max(dot(n,hv),0.),30.)*k;
  { vec3 g=vec3(clamp(p.x,GC.x-1.12,GC.x+1.12),GC.y-.26,GC.z)-p; float gd=length(g); vec3 u=g/gd; c+=al*MINT*max(dot(n,u)*.75+.25,0.)*1.25/(gd*gd+.16); c+=MINT*gl*pow(max(dot(n,normalize(u-rd)),0.),18.)*.40/(gd*gd+.3); }                          // the sentence is a lamp
  int j; float ao=0.,s=1.; for(int i=1;i<6;i++){ float h=.03*float(i*i)*.6; ao+=(h-min(solid(p+n*h,3,j),1.))*s; s*=.6; } c*=clamp(1.-2.1*ao,.03,1.); c+=al*vec3(.10,.14,.22)*.10; float dk=smoothstep(-.35,-2.3,p.z); return c*(1.-.985*dk); }
vec3 trace(vec3 ro,vec3 rd,float t0,int steps){ float t=t0; int m=0; vec3 p; bool hit=false; for(int i=0;i<140;i++){ if(i>=steps)break; p=ro+rd*t; float d=solid(p,4,m); if(d<.0006*t){hit=true;break;} t+=d*.8; if(t>14.)break; } if(!hit) return vec3(.001,.002,.003); p=ro+rd*t; int k; vec2 e=vec2(.0010*t,0.); float d0=solid(p,7,k); vec3 n=normalize(vec3(solid(p+e.xyy,7,k)-d0,solid(p+e.yxy,7,k)-d0,solid(p+e.yyx,7,k)-d0)); return shade(p,n,rd,m); }
vec3 dust(vec3 ro,vec3 rd,vec2 fc){ vec3 c=vec3(0.); for(int l=0;l<4;l++){ float z=1.1-.42*float(l); float t=(z-ro.z)/rd.z; if(t<.3) continue; vec3 p=ro+rd*t; float after=DUST>0.?1.:0.; vec2 q=p.xy; q.y+=T*(.15+.05*float(l)); q.x+=.05*sin(T*.7+q.y*3.+float(l)); vec2 g=floor(q/.21),f=fract(q/.21)-.5; float r=h1(vec3(g,float(l)*7.)); if(r>.62){ vec2 o=(vec2(h1(vec3(g,1.+float(l))),h1(vec3(g,2.+float(l))))-.5)*.7; float s=.010+.022*fract(r*31.); float w=smoothstep(s*2.6,0.,length(f-o)); c+=mix(vec3(1.,.74,.48),MINT,step(.80,r))*w*.20*smoothstep(1.7,.2,length(p.xy-vec2(-.2,-.25))); } }
  if(DUST>0.){ float t=(.10-ro.z)/rd.z; vec3 p=ro+rd*t; float a=1.-exp(-DUST*7.); for(int s=0;s<2;s++){ float sg=s==0?-1.:1.; vec2 q=p.xy-vec2(sg*(.55+.95*a),-1.12+.20*a); float b=fbm(vec3(q*4.2+vec2(sg*DUST*.8,-DUST*.6),DUST*.9+float(s)*9.),5); float w=exp(-dot(q*vec2(1.05,3.3-1.2*a),q*vec2(1.05,3.3-1.2*a))*2.2); c+=vec3(.78,.62,.48)*w*smoothstep(.34,.80,b)*.34*exp(-DUST*1.5); } } return c; }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
vec3 render(vec3 ro,vec3 rd,vec2 fc){ float t=0.; int m; bool g=false; vec3 p; for(int i=0;i<110;i++){ p=ro+rd*t; float d=glass(p), s=solid(p,2,m); if(d<.0008){g=true;break;} if(s<.0008) break; t+=min(d,s)*.9; if(t>14.)break; }
  if(!g) return trace(ro,rd,max(t-.05,.0),140)+dust(ro,rd,fc);
  vec2 e=vec2(.0015,0.); float d0=glass(p); vec3 n=normalize(vec3(glass(p+e.xyy)-d0,glass(p+e.yxy)-d0,glass(p+e.yyx)-d0)); float fr=.04+.96*pow(1.-max(dot(n,-rd),0.),5.); vec3 r2=refract(rd,n,1./1.32); float tt=.02,th=0.; vec3 q; for(int i=0;i<40;i++){ q=p+r2*tt; float d=-glass(q); if(d<.0008) break; tt+=max(d,.004); } th=tt;
  // frosted glass: its own light, thicker = deeper colour, letters sit 6 cm inside
  vec3 lp=p+r2*clamp((p.z-(GC.z+.08))/max(-r2.z,.08),0.,.4); vec2 uv=vec2((lp.x-GC.x)/1.30*.5+.5,.5+((lp.y-GC.y)/.36*.5+.5)*.5); float tx=(abs(lp.x-GC.x)<1.3&&abs(lp.y-GC.y)<.36)?texture(TX,uv).r:0.;
  vec3 body=MINT*(.085+.40*exp(-pow((p.y-GC.y+.34)/.20,2.))+.10*exp(-pow((p.y-GC.y-.34)/.08,2.))+.05*n3(p*vec3(3.,9.,3.))); vec3 c=mix(trace(q,normalize(r2+.05*vec3(n3(q*40.)-.5,n3(q*41.+3.)-.5,0.)),.03,60)*vec3(.35,.95,.85),body,.72); c=mix(c,vec3(.93,1.,.97)*1.25,tx*.97);
  vec3 L=normalize(LK-p); c+=vec3(1.,.80,.58)*pow(max(dot(n,normalize(L-rd)),0.),90.)*.10*smoothstep(.03,.30,1.-abs(n.z))+fr*vec3(.10,.17,.22)+MINT*fr*.8; float ed=1.-abs(n.z); c+=MINT*.42*pow(ed,1.6); return c+dust(ro,rd,fc); }
void main(){ vec3 acc=vec3(0.); vec3 w=normalize(AIM-CAM),u=normalize(cross(w,vec3(0,1,0))),v=cross(u,w); float f=1./tan(FOV*.5); for(int s=0;s<AA*AA;s++){ vec2 o=(vec2(s%AA,s/AA)+.5)/float(AA); vec2 px=gl_FragCoord.xy-.5+o; vec2 q=(2.*px-R)/R.y; acc+=aces(render(CAM,normalize(q.x*u+q.y*v+f*w),px)*1.05); } O=vec4(pow(acc/float(AA*AA),vec3(1./2.2)),1.); }`;
  let gl, pr, U = {}, W, H;
  const cache = {};
  function sheet(MSG, SAY, LOW) {   // text drawn once with the brand font: sentence (top half, r), 'No.' sharp (g) and blurred (b) for the carving (bottom half)
    const S = 1024, mk = (fn) => { const c = document.createElement("canvas"); c.width = c.height = S; const x = c.getContext("2d"); x.fillStyle = "#000"; x.fillRect(0, 0, S, S); x.fillStyle = "#fff"; x.textAlign = "center"; x.textBaseline = "middle"; fn(x); return x.getImageData(0, 0, S, S).data; };
    const F = '700 PXpx "C2","Space Grotesk",sans-serif', msg = mk((x) => { x.save(); x.translate(512, 262); x.scale(.70, 1.27); const W_ = MSG.split(" "), hi = W_.findIndex((w) => w.length > 1 && w === w.toUpperCase()); x.textAlign = "left"; const fs = (i) => F.replace("PX", hi < 0 ? 208 : i === hi ? 236 : 150); let wd = 0; const ws = W_.map((w, i) => { x.font = fs(i); const m = x.measureText(w).width; wd += m + (i ? 52 : 0); return m; }); const k = Math.min(1, 1290 / wd); x.scale(k, k); let u = -wd / 2; W_.forEach((w, i) => { x.font = fs(i); x.fillStyle = hi < 0 || i === hi ? "#fff" : "#8a8a8a"; x.fillText(w, u, 0); u += ws[i] + 52; }); x.fillStyle = "#fff"; x.textAlign = "center"; x.restore(); }), no = (b) => mk((x) => { x.save(); x.translate(512, LOW ? 852 : 786); x.scale(.62, 1.38 * .5 * 1.38); if (LOW) x.scale(.76, .76); if (b) x.filter = `blur(${b}px)`; x.font = F.replace("PX", 470); const m = x.measureText(SAY).width, kk = Math.min(1, 1420 / m); x.scale(kk, kk); x.fillText(SAY, 0, 0); x.restore(); }), a = no(0), b = no(5), out = new Uint8Array(S * S * 4);
    for (let i = 0; i < S * S; i++) { out[4 * i] = msg[4 * i]; out[4 * i + 1] = a[4 * i]; out[4 * i + 2] = b[4 * i]; out[4 * i + 3] = 255; } return out;
  }
  window.GAP = {
    init(cv, aa = 2) {
      W = cv.width; H = cv.height; gl = cv.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false }); pr = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS.replace("__AA__", aa)]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }
      gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const a = gl.getAttribLocation(pr, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0); for (const n of ["R", "CAM", "AIM", "FOV", "SLAB", "DUST", "T", "WARM", "LK", "TILT"]) U[n] = gl.getUniformLocation(pr, n);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1024, 1024, 0, gl.RGBA, gl.UNSIGNED_BYTE, sheet("Are we okay?", "No.")); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    },
    draw(o) {
      const key = (o.msg || "Are we okay?") + "|" + (o.say || "No.") + (o.low ? "low" : ""); if (GAP.key !== key) { GAP.key = key; cache[key] = cache[key] || sheet(o.msg || "Are we okay?", o.say || "No.", o.low); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1024, 1024, 0, gl.RGBA, gl.UNSIGNED_BYTE, cache[key]); }
      gl.viewport(0, 0, W, H); gl.uniform2f(U.R, W, H); gl.uniform3f(U.CAM, ...o.cam); gl.uniform3f(U.AIM, ...o.aim); gl.uniform1f(U.FOV, o.fov || .7); gl.uniform1f(U.SLAB, o.slab); gl.uniform1f(U.DUST, o.dust); gl.uniform1f(U.T, o.t); gl.uniform1f(U.WARM, o.warm ?? 1); gl.uniform1f(U.TILT, o.tilt || 0); gl.uniform3f(U.LK, ...(o.lk || [-2.9, 2.6, 3.6]));   // the lamp can travel: hours passing
      gl.enable(gl.SCISSOR_TEST); const n = 120; for (let y = 0; y < H; y += n) { gl.scissor(0, y, W, n); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); } gl.disable(gl.SCISSOR_TEST);
    },
    /* s09, film clock: free fall (0.42 s) that lands on 'no' (14.25), one small bounce of 2 cm */
    s09(t) { const HIT = 14.25, sm = (a, b) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10); }, k = sm(12.6, 15.6), d = t - HIT; let y = d < 0 ? 9.81 * d * d * 1.0 : (d < .10 ? .02 * 4 * (d / .10) * (1 - d / .10) : 0);
      const j = d > 0 ? .012 * Math.exp(-d * 13) * Math.sin(d * 75) : 0; return { cam: [-1.15 + .95 * k, -1.35 + .55 * k + j, 7.3 - 1.0 * k], aim: [.06, .16 - .22 * k + j, 0], fov: .80, slab: Math.min(y, 3), dust: d, t }; },
  };
})();
