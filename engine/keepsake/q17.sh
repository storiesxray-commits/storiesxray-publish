cd /tmp/w69
P=/opt/rt/bin/python
rm -rf fr/wf fr/wm; mkdir -p fr/wf
$P shots69.py fix wf $(seq -s, 58 -1 0)
$P shots69.py run wm
echo Q17DONE
