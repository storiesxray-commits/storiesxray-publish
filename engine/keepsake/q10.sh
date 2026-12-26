cd /tmp/w69
P=/opt/rt/bin/python
until grep -q Q9DONE run9.log; do sleep 5; done
rm -rf old2/gW; mv fr/gW old2/gW; $P globeshots.py run gW
$P join69.py wf wm dr s32 s33 s04 s30 gW
$P patch69.py takes r36
echo Q10DONE
