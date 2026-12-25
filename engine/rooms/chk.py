import subprocess,glob,os,json,numpy as np
s=json.load(open('/home/claude/storiesxray-publish/videos/xr065-deja-vu-layout/hyperframes/shots.json'))
for i,x in enumerate(s):
    e=s[i+1]['start'] if i+1<len(s) else 119.595;p=f"cut/{x['id']}.mp4"
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=108:192','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    v=np.frombuffer(b,np.uint8).reshape(-1,192,108).astype('f4');d=np.abs(np.diff(v,axis=0)).mean((1,2));n=len(v)
    r=[]
    for j in range(2,len(d)-2):
        m=np.median(np.r_[d[max(0,j-4):j],d[j+1:j+5]])
        if d[j]>1.0 and d[j]>2.0*m:r.append((j,round(float(d[j]),1),round(float(m),1)))
    rep=float((d[1:-2]<.02).mean())
    print(x['id'],n,round((e-x['start'])*60),'CORTO' if n<round((e-x['start'])*60) else '','rep%.2f'%rep,r[:4])
