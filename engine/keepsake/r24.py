import sys,cv2;sys.argv=['x','none'];sys.path[:0]=['/tmp/w69','/home/claude/repo/engine/flesh'];import smooth,patch69 as P
c=cv2.VideoCapture('/tmp/w69/clips/r24x_24.mp4');F=[]
while 1:
    ok,f=c.read()
    if not ok:break
    F.append(f)
w=P.wr('/tmp/w69/clips/r24x.mp4')
for f in smooth.resample(iter(F),24,60,int(1.97*60)+1):w.stdin.write(f.tobytes())
w.stdin.close();w.wait();print('ok')
