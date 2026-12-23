cd /tmp/b; pgrep -f "run.sh jobs7" >/dev/null || { rm -f f/*/*.tmp.exr; nohup setsid bash run.sh jobs7.txt >> jobs7.log 2>&1 < /dev/null & }
sleep 1; tail -n 1 last.log; for d in tennis under monk rain wave fish germs plague cell; do echo -n "$d $(ls f/$d 2>/dev/null | grep -vc tmp)  "; done; date +%T
