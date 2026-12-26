cd /tmp/w69
for k in s35 s37 s25 s19; do /opt/rt/bin/python shots69.py run $k; done
/opt/rt/bin/python join69.py s35 s37 d25 s19
echo ALLDONE
