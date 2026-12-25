import cv2,glob,numpy as np,sys
for k in sorted(glob.glob('/tmp/w69/fr/*')):
    prev=None;bad=[]
    for p in sorted(glob.glob(k+'/*.jpg')):
        f=cv2.imread(p,0);s=cv2.resize(f,(135,240),interpolation=cv2.INTER_AREA).astype('f4')
        z=(cv2.erode((s<3).astype(np.uint8),np.ones((9,9)))>0)
        if prev is not None:
            d=np.abs(s-prev);q=(cv2.erode((d>26).astype(np.uint8),np.ones((5,5)))>0).sum()
            if (z&(prev>14)).any() or (q>25 and k[-3:] not in('g09','g11','g16','g17','s19','s21','s29')):bad.append((p[-8:-4],int(q)))
        prev=s
    print(k[-3:],len(glob.glob(k+'/*.jpg')),bad[:12])
