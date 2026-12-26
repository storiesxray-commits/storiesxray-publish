cd /tmp/w69
P=/opt/rt/bin/python
rm -rf old2/dr old2/gW;mv fr/dr old2/dr
$P shots69.py run dr
$P shots69.py fix s04 $(seq -s, 44 161)
mv fr/gW old2/gW; $P globeshots.py run gW
$P join69.py dr s04 gW
echo Q11DONE
