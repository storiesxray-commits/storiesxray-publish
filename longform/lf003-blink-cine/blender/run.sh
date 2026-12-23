cd /tmp/b
# a job counts as done only when the render says so (E006)
while read -r k rest; do grep -qxF "$k $rest" done_$1 2>/dev/null && continue
 for try in 1 2 3; do
  if [ $k = pl ]; then python3 pl.py $rest; else python3 anim2.py $rest; fi 2>&1 | grep --line-buffered -E "^PL|^F |^DONE|Error|Killed" | grep --line-buffered -v CUEW > last.log; cat last.log | tail -3
  if grep -qE "^PL|^DONE" last.log; then echo "$k $rest" >> done_$1; break; fi
 done; done < $1
echo ALLDONE
