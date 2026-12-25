#!/bin/sh
cd /tmp/w65
for pass in 1 2; do for n in B_K3 A_K4 B_K4 A_TOP B_TOP C2E C1 W1 H1 F1 G1 C2H A_K2 B_K2 B_DOLL; do /opt/rt/bin/python -u shots.py $n >> q.log 2>&1; done; done
echo COLA_FIN >> q.log
