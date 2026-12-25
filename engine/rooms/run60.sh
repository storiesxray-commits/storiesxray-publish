#!/bin/bash
# resumable, two workers: takes to real 60, then every shot
cd /tmp/w65
R="s23 s04 s39 s33 s32 s20 s05 s02 s29a s30 s19a s38 s03 s08 s08b s17a s10 s25 s35 s36"
C=$(/opt/rt/bin/python comp.py --list | awk 'NF==3{print $1}')
do1(){ k=$1; f=done60/$k; [ -e $f ] && return; mkdir lock_$k 2>/dev/null || return
 case $k in r_*) /opt/fv/bin/python real.py ${k#r_} ;; *) /opt/rt/bin/python comp.py $k;; esac >log60_$k 2>&1 && touch $f; rmdir lock_$k; echo "$(date +%T) $k" >>run60.log; }
export -f do1
for d in lock_*; do rmdir $d 2>/dev/null; done
for k in $R; do echo r_$k; done | xargs -P2 -I{} bash -c 'do1 {}'
for k in $C; do echo $k; done | xargs -P2 -I{} bash -c 'do1 {}'
echo FIN60 >>run60.log
