"""Reads the titles back from the finished picture (OCR) at phone size. Codes: TEXT_UNREADABLE TEXT_CUT TEXT_TOO_SHORT TEXT_ON_CUT"""
import subprocess, re, difflib
import numpy as np, cv2
def grab(path,t): b=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",path,"-frames:v","1","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout; return cv2.imdecode(np.frombuffer(b,np.uint8),1)
def audit(path, titles, shots, fps, phone_w=844):
    """titles: [{t0,t1,text,box:[x0,y0,x1,y1] in 0..1}]"""
    F=[]; seen=0
    try: import pytesseract
    except Exception: return dict(findings=[],stats=dict(status="NO VERIFICABLE: no OCR here"))
    norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower().replace("×","x"))
    for q in titles:
        d=q["t1"]-q["t0"]; add=lambda c,s,m:F.append(dict(code=c,severity=s,t=round(q["t0"],2),msg=f"{q['text']}: {m}"))
        need=.35+.055*len(q["text"].replace(" ",""))
        if d<min(need,1.4) and not q.get("beat"): add("TEXT_TOO_SHORT","major",f"on screen {d:.2f} s, needs {need:.2f}")
        x0,y0,x1,y1=q["box"]
        if x0<.02 or x1>.98 or y0<.02 or y1>.97: add("TEXT_CUT","critical","leaves the safe area")
        best=0
        for k in(.5,.7,.4):
            im=grab(path,q["t0"]+d*k)
            if im is None: continue
            im=cv2.resize(im,(phone_w,int(phone_w*im.shape[0]/im.shape[1])),interpolation=3); H,W=im.shape[:2]; c=im[max(0,int(y0*H)-6):int(y1*H)+6,max(0,int(x0*W)-10):int(x1*W)+10]
            if c.size==0: continue
            c=cv2.resize(c,None,fx=4,fy=4,interpolation=2); lo=c.min(2)   # white and mint are both bright in their darkest channel
            for g in(255-lo,cv2.threshold(lo,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1],255-cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)):
                for psm in("6","7"):
                    s=norm(pytesseract.image_to_string(g,config=f"--psm {psm}")); w=norm(q["text"]); best=max(best,difflib.SequenceMatcher(None,s,w).ratio() if w not in s else 1.)
                    if best>.85: break
                if best>.85: break
            if best>.85: break
        seen+=1; q["ocr"]=round(best,2)
        if best<.6: add("TEXT_UNREADABLE","major",f"OCR at phone size only matches {best:.0%} (look at it)")
    return dict(findings=F,stats=dict(titles=seen,ocr_ok=sum(q.get("ocr",0)>=.6 for q in titles)))
