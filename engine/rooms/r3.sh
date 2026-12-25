cd /tmp/w65
do3(){ [ -e done3/$1 ] && return; /opt/rt/bin/python comp.py $1 > l3_$1 2>&1 && touch done3/$1; echo "$(date +%T) $1" >> r3.log; }
export -f do3
for k in ${@:-s01 s02 s03 s04 s05 s06 s08b s09 s10 s17a s16 s18 s19a s19 s20 s21 s22 s23 s24 s25 s26 s27 s28 s29a s29 s30 s32 s33 s34 s35 s36 s37 s38 s39}; do echo $k; done | xargs -P2 -I{} bash -c 'do3 {}'
echo FIN3 >> r3.log
