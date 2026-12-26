cd /tmp/w69
P=/opt/rt/bin/python
$P join69.py s33 s32 s37
$P film.py run s01,r02,r03,h07,gA,v12,v13,gW,cal,sh,s30,r31,s32,s33,s35,r36,s37
until grep -q Q12DONE run14.log; do sleep 3; done
$P join69.py dr s04
$P film.py run s04,s05,wf,dr1,dr2,s27
echo Q13DONE
