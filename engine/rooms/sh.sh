#!/bin/bash
# sh.sh out ids... : sheet of 5 moments per shot, one row per shot, 2 columns
cd /tmp/w65; o=$1; shift
for k in "$@"; do /opt/rt/bin/python comp.py --sheet out/n $k 2>&1 | grep -E "Error|error:" ; done
python3 - "$o" "$@" <<'P'
import sys,cv2,numpy as np
R=[cv2.imread(f'/tmp/w65/out/n_{k}.jpg') for k in sys.argv[2:]]
while len(R)%2:R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[1],cv2.resize(np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),None,fx=.66,fy=.66,interpolation=cv2.INTER_AREA))
P
