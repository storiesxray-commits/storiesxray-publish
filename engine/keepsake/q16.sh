cd /tmp/w69
P=/opt/rt/bin/python
rm -rf old2/wf old2/wm old2/sh; mv fr/wf old2/wf; mv fr/wm old2/wm; mv fr/sh old2/sh; mkdir -p fr/wf
$P shots69.py fix wf $(seq -s, 58 -1 0)
$P shots69.py run wm
$P shots69.py run sh
echo Q16DONE
