import sys,cv2,subprocess
sys.path.insert(0,'/home/claude/r/engine/flesh'); from smooth import resample
H='/home/claude/r/videos/xr075-no-cashier/hyperframes/'
def rd(p):
    c=cv2.VideoCapture(p)
    while True:
        k,f=c.read()
        if not k:return
        yield f

def wr(n): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-g','30','-pix_fmt','yuv420p',H+n+'.mp4'],stdin=-1)
J=[('m03a',0,143),('m03b',140,120),('m03c',258,323),('m04a',578,148)]; W_={}
for i,f in enumerate(resample(rd('/home/claude/pl/man.mp4'),60*.722,60,728)):
    for n,a,c in J:
        if a<=i<a+c:
            if n not in W_: W_[n]=wr(n)
            W_[n].stdin.write(f.tobytes())
for w in W_.values(): w.stdin.close(); w.wait()
