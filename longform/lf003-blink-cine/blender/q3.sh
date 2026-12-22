cd /tmp/b
while ! grep -q Q2DONE q2.log; do sleep 5; done
python3 anim.py giza 0 4.35 12 1440 12
echo Q3DONE
