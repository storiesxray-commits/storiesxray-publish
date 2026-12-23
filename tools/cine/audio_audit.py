"""Inspects the exported sound. Codes: AUDIO_MISSING LOUDNESS TRUE_PEAK CLIPPING VOICE_MASKED LONG_SILENCE LENGTH_MISMATCH FAST_SPEECH"""
import subprocess, re, json
import numpy as np
def _pcm(path, sr=24000, mono=True):
    """average of both channels (ffmpeg's own downmix adds 3 dB and would report clipping that is not there)"""
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",path,"-vn","-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
    return (x.mean(1) if mono else x), sr
def audit(path, sentences, voice=None, bed=None, video_dur=None, silence_ok=()):
    """sentences: [{t0,t1,words,who}] in film time; voice/bed: stems as rendered (same timeline)"""
    F=[]; add=lambda c,s,t,m:F.append(dict(code=c,severity=s,t=round(t,2),msg=m)); x,sr=_pcm(path)
    if len(x)<sr: return dict(findings=[dict(code="AUDIO_MISSING",severity="critical",t=0,msg="no sound")],stats={})
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",path,"-vn","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; e=e[e.rindex("Summary"):]
    I=float(re.search(r"I:\s+(-?[\d.]+) LUFS",e)[1]); L=float(re.search(r"LRA:\s+([\d.]+)",e)[1]); P=float(re.search(r"Peak:\s+(-?[\d.]+)",e)[1])
    if abs(I+14)>1: add("LOUDNESS","major",0,f"{I} LUFS (target -14 +-1)")
    if P>-1: add("TRUE_PEAK","critical",0,f"true peak {P} dBTP (max -1)")
    z,_=_pcm(path,48000,False); c=np.abs(z).max(1)>=.999
    if c.sum()>3: add("CLIPPING","critical",float(np.argmax(c))/48000,f"{int(c.sum())} clipped samples")
    if video_dur and abs(len(x)/sr-video_dur)>.25: add("LENGTH_MISMATCH","critical",0,f"sound {len(x)/sr:.2f} s, picture {video_dur:.2f} s")
    w=int(.1*sr); r=np.sqrt(np.convolve(x**2,np.ones(w)/w,"same"))[::w]; q=r<.0012; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*.1>1.2 and not any(a<=i*.1+.3 and j*.1-.3<=b for a,b in silence_ok): add("LONG_SILENCE","major",i*.1,f"{(j-i)*.1:.1f} s of silence")
            i=j
        else: i+=1
    m=[]; wps=[]
    if voice is not None and bed is not None:
        V,_=_pcm(voice); B,_=_pcm(bed)
        for s in sentences:
            a,b=int(s["t0"]*sr),int(s["t1"]*sr); v=V[a:b]; g=B[a:b]
            if len(v)<sr*.2: continue
            d=20*np.log10((np.sqrt((v**2).mean())+1e-9)/(np.sqrt((g**2).mean())+1e-9)); m.append(d)
            if d<3: add("VOICE_MASKED","critical" if d<0 else "major",s["t0"],f"voice only {d:.1f} dB over the rest: {s['words'][:50]}")
    for s in sentences:
        n=len(s["words"].split()); d=s["t1"]-s["t0"]
        if n>=6: wps.append(n/d); (n/d>3.9) and add("FAST_SPEECH","major",s["t0"],f"{n/d:.1f} words per second: {s['words'][:50]}")
    return dict(findings=F, stats=dict(lufs=I,lra=L,true_peak=P,voice_over_bed_median_db=round(float(np.median(m)),1) if m else None,voice_over_bed_min_db=round(float(min(m)),1) if m else None,words_per_second_max=round(max(wps),2) if wps else None,words_per_second_mean=round(float(np.mean(wps)),2) if wps else None))
