#!/bin/sh
cd /tmp/w65
until grep -q COLA_FIN q.log && grep -q G1FIN g1.log; do sleep 10; done
for k in s27 s28; do /opt/rt/bin/python -u comp.py $k >> fin.log 2>&1; done
echo TODO_LISTO >> fin.log
