#!/bin/sh
cd /tmp/w65
until grep -q COLA_FIN q.log && grep -q G1FIN g1.log; do sleep 10; done
for k in s29 s12 s15 s17 s18 s22 s27 s28 s31 s37; do /opt/rt/bin/python -u comp.py $k >> fin.log 2>&1; done
echo TODO_LISTO >> fin.log
