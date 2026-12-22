cd /tmp/b
while read -r k rest; do grep -qxF "$k $rest" done_$1 2>/dev/null && continue
 if [ $k = pl ]; then python3 pl.py $rest; else python3 anim2.py $rest; fi 2>&1 | grep -E "^PL|^F|^DONE|Error|Killed" | grep -v CUEW; echo "$k $rest" >> done_$1; done < $1
echo ALLDONE
