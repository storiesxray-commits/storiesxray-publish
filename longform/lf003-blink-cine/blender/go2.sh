cd /tmp/b; if ! pgrep -f filmall.py >/dev/null; then rm -f V/*.tmp.mp4 V/*.lock; for i in 1 2; do nohup setsid python3 filmall.py >> filmall$i.log 2>&1 < /dev/null & sleep 6; done; fi
ls V/*.mp4 | grep -vc tmp; tail -qn 1 filmall1.log filmall2.log | cut -c1-80; date +%T
