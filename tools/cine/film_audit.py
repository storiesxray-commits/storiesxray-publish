"""Inspects the EXPORTED film, every frame. Findings carry frame, time and shot, so one shot can be repaired and re-rendered alone.
Codes: FRAMES_MISSING BLACK_UNEXPECTED FROZEN DUPLICATES EXPOSURE_JUMP FLICKER CUT_UNPLANNED CUT_MISSING CAMERA_JERK EDGE_BAND SOFT_FRAME DECODE_ERROR"""
import subprocess, json, math
import numpy as np, cv2

def _probe(path):
    o = json.loads(subprocess.check_output(["ffprobe","-v","error","-count_packets","-show_entries","stream=codec_type,codec_name,width,height,avg_frame_rate,nb_read_packets,pix_fmt,duration","-show_entries","format=duration,size,bit_rate","-of","json",path]))
    v = next(s for s in o["streams"] if s["codec_type"]=="video"); n,d = map(int,v["avg_frame_rate"].split("/"))
    return dict(fps=n/d, w=v["width"], h=v["height"], n=int(v["nb_read_packets"]), dur=float(o["format"]["duration"]), size=int(o["format"]["size"]), codec=v["codec_name"], audio=any(s["codec_type"]=="audio" for s in o["streams"]))

def audit(path, shots, black_ok=(), w=384, h=216):
    """shots: list of {id,start_f,end_f,place,transition('cut'|'dissolve'|'blink'|'continuous'),dissolve_f}. black_ok: [(a,b)] seconds where black is intended"""
    pr = _probe(path); fps = pr["fps"]; F = []
    def add(code, sev, f, msg, **k): s = shot(f); F.append(dict(code=code, severity=sev, frame=int(f), t=round(f/fps,2), shot=s["id"] if s else None, place=s["place"] if s else None, msg=msg, **k))
    starts = [s["start_f"] for s in shots]
    def shot(f): i = int(np.searchsorted(starts, f, "right"))-1; return shots[i] if 0<=i<len(shots) else None
    p = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","gray","-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    edge=[]; lum=[]; dif=[]; sh=[]; mv=[]; prev=None; pf=None; cor=[]; win=cv2.createHanningWindow((w,h),cv2.CV_32F)
    while True:
        b = p.stdout.read(w*h)
        if len(b)<w*h: break
        g = np.frombuffer(b,np.uint8).reshape(h,w); gf = g.astype(np.float32); lum.append(gf.mean()); edge.append(max((float(np.median(gf[:,a]-gf[:,b])) if (gf[:,a]>14).mean()>.7 and gf[:,b].mean()<.3*gf[:,a].mean() else 0.) for a,b in((8,0),(-9,-1)))); sh.append(cv2.Laplacian(gf,cv2.CV_32F).var())
        if prev is None: dif.append(0.); mv.append((0,0,1)); cor.append(1.)
        else:
            dif.append(cv2.absdiff(g,prev).mean()); (dx,dy),r = cv2.phaseCorrelate(pf,gf,win); mv.append((dx,dy,r))
            a=cv2.resize(prev,(48,27),interpolation=3).astype(np.float32).ravel(); c=cv2.resize(g,(48,27),interpolation=3).astype(np.float32).ravel(); a-=a.mean(); c-=c.mean(); cor.append(float(a@c/(np.linalg.norm(a)*np.linalg.norm(c)+1e-3)) if max(a.std(),c.std())>1.5 else 1.)
        prev=g; pf=gf
    err = p.stderr.read().decode()[:300]; p.wait(); n=len(lum); lum=np.array(lum); dif=np.array(dif); sh=np.array(sh); mv=np.array(mv); cor=np.array(cor)
    if err: add("DECODE_ERROR","critical",0,err)
    want = max(s["end_f"] for s in shots)
    if abs(n-want)>1: add("FRAMES_MISSING","critical",min(n,want)-1,f"{n} frames in the file, {want} planned")
    trans=np.zeros(n,bool); planned={}
    for s in shots:
        a=s["start_f"]; tr=s["transition"]
        if tr=="dissolve": trans[a:a+s.get("dissolve_f",8)+2]=True
        elif tr=="blink": trans[max(0,a-12):a+12]=True; planned[a]=1
        elif tr=="cut": planned[a]=1; trans[max(0,a-1):a+2]=True
    def runs(m,k):
        o=[]; i=0
        while i<n:
            if m[i]:
                j=i
                while j<n and m[j]: j+=1
                if j-i>=k: o.append((i,j))
                i=j
            else: i+=1
        return o
    okb=np.zeros(n,bool)
    for a,b in black_ok: okb[max(0,int(a*fps)-3):int(b*fps)+3]=True
    for a,b in runs((lum<4)&~okb,2): add("BLACK_UNEXPECTED","critical",a,f"{b-a} black frames")
    for a,b in runs((dif<.02)&(lum>=4)&~okb,int(.5*fps)): add("FROZEN","critical",a,f"picture frozen for {(b-a)/fps:.2f} s")
    dup=(dif<.005)&(lum>=4)&~okb
    if dup.sum()>n*.02: add("DUPLICATES","major",int(np.argmax(dup)),f"{int(dup.sum())} exact duplicates")
    for a,b in runs((np.array(edge)>9)&~okb,4): add("EDGE_BAND","critical",a,f"black band at the side of the frame for {(b-a)/fps:.1f} s")
    d1=np.abs(np.diff(lum,prepend=lum[0])); blink=np.zeros(n,bool)
    for i in range(n): # lids opening and closing are drawn on purpose
        s=shot(i); blink[i]=bool(s and any(a-2<=i<=b+2 for a,b in s.get("lids",[])))
    for a,b in runs((d1>14)&~trans&~okb&~blink,1): add("EXPOSURE_JUMP","major",a,f"brightness jumps {d1[a]:.0f}/255 in one frame")
    # flicker: brightness that goes up and down on alternate frames
    dl=np.diff(lum,prepend=lum[0]); alt=(np.sign(dl)!=np.sign(np.roll(dl,1)))&(np.abs(dl)>1.6)&(np.abs(np.roll(dl,1))>1.6)&~trans&~blink&~okb
    for a,b in runs(np.convolve(alt,np.ones(12),"same")>=8,6): add("FLICKER","major",a,f"brightness flickers for {(b-a)/fps:.1f} s")
    cut=np.where((cor<.55)&~blink)[0]
    for f in cut:
        if not trans[f] and not okb[f]: add("CUT_UNPLANNED","critical",f,f"picture changes abruptly (similarity {cor[f]:.2f}) where no cut is planned")
    # camera: velocity between frames must not spike inside a take
    v=mv[:,:2]*(1920/w); ok=(mv[:,2]>.35)&~trans&~blink&~okb
    med=np.stack([np.array([np.median(v[max(0,i-3):i+4,k]) for i in range(n)]) for k in(0,1)],1); j=np.linalg.norm(v-med,axis=1); J=(j>9)&ok
    def confirmed(f):
        """repeated patterns (nets, windows, lashes) fool the correlation: the jump is real only if it explains the picture better than the smooth motion does"""
        b=subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,(f-1)/fps):.4f}","-i",path,"-frames:v","2","-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
        if len(b)<2*w*h: return True
        A,B=np.frombuffer(b,np.uint8)[:2*w*h].reshape(2,h,w).astype(np.float32); q=w/1920
        def err(m): W=cv2.warpAffine(A,np.float32([[1,0,m[0]*q],[0,1,m[1]*q]]),(w,h)); return np.abs(W-B)[12:-12,12:-12].mean()
        return err(v[f])<.85*err(med[f])
    for a,b in runs(J,1):
        if confirmed(a): add("CAMERA_JERK","major",a,f"camera jumps {j[a]:.0f} px in one frame")
    for s in shots:
        a,b=s["start_f"]+int(.5*fps),s["end_f"]-3
        if b-a<10: continue
        m=np.median(sh[a:b])
        for x,y in runs((sh<m*.45)&(np.arange(n)>=a)&(np.arange(n)<b)&~blink&~trans,3): add("SOFT_FRAME","minor",x,f"{y-x} frames much softer than the rest of the shot")
    q=[f["frame"] for f in F if f["code"]=="CAMERA_JERK"]
    return dict(file=path, probe=pr, frames_inspected=n, findings=F, stats=dict(cam_speed_px_per_frame_p95=round(float(np.percentile(np.linalg.norm(v[ok],axis=1),95)),2) if ok.any() else None, camera_measurable_share=round(float(ok.mean()),3), mean_luma=round(float(lum.mean()),1), planned_cuts=sum(s["transition"]=="cut" for s in shots), dissolves=sum(s["transition"]=="dissolve" for s in shots), continuous=sum(s["transition"]=="continuous" for s in shots), blinks=sum(s["transition"]=="blink" for s in shots)))
