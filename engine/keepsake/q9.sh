cd /tmp/w69
P=/opt/rt/bin/python
mkdir -p fr/wf; $P shots69.py fix wf $(seq -s, 58 -1 0)
$P shots69.py run dr
$P shots69.py run wm
$P shots69.py run s32
$P shots69.py run s32l
$P shots69.py run s33
$P shots69.py run s33l
$P shots69.py fix s04 $(seq -s, 57 161)
mv fr/x30 old2/x30; $P shots69.py run x30
echo Q9DONE
