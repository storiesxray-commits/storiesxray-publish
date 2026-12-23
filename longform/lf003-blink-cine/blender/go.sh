cd /tmp/b; pgrep -f "run.sh jobs6" >/dev/null || { rm -f f/*/*.tmp.exr; nohup setsid bash run.sh jobs6.txt >> jobs6.log 2>&1 < /dev/null & }
pgrep -f filmall.py >/dev/null || { rm -f V/*.tmp.mp4; nohup setsid nice -n 12 python3 filmall.py >> filmall.log 2>&1 < /dev/null & }
sleep 1; ls V | wc -l; tail -n 1 filmall.log | cut -c1-80; tail -n 1 jobs6.log; ls f/arctic f/warriors f/temple 2>/dev/null | grep -c exr
