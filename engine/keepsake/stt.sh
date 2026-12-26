cd /tmp/w69
for a in "wf 17.3 18.4 20.3" "wm 43.5 45.6" "dr 85.4 87.4 89.6" "s32l 98 102.5" "s32 98 102.6" "s33 103 106.5 108.4"  "x30 91 94"; do echo $a; /opt/rt/bin/python shots69.py still $a 2>&1 | tail -2; done
echo STDONE
