export CHROMIUM_WEBGL_RENDERER=swiftshader-llvm-fast
cd /home/claude/w73
for k in 1 2 3 4; do timeout 5400 python3 seq.py hi 1080 6 60 $@ 2>&1 | grep -v ReadPix; done
echo FIN
