cd /tmp/w69
P=/opt/rt/bin/python
$P shots69.py fix s04 $(seq -s, 86 119)
rm -rf old2/dr;mv fr/dr old2/dr;$P shots69.py run dr
echo Q12DONE
