import sys,cv2; import os; sys.path.insert(0,os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../flesh')); import smooth
c=cv2.VideoCapture(sys.argv[1]+'/daughter-surprising-mom-on-mothers-day-mwvuvsfvy5.mp4'); s=round(15.0*24); c.set(1,s)
def g():
    while 1:
        o,f=c.read()
        if not o: return
        yield f
n=0
for i,f in enumerate(smooth.resample(g(),24,60,216)): cv2.imwrite(f'pA/{i:04d}.jpg',f,[1,97]); n+=1
print(n)
