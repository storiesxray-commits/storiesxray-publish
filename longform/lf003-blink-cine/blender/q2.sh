cd /tmp/b
while ! grep -q QDONE queue.log; do sleep 5; done
python3 eye2.py 0 /tmp/b/E00.exr 1920 24
for c in 30 60 85 100; do python3 eye2.py $(python3 -c "print($c/100)") /tmp/b/E$c.exr 1280 18; done
SHOT=bed python3 bed.py; SHOT=tv python3 bed.py; python3 molten.py
echo Q2DONE
