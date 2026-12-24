# final encode in pieces, resumable; the glass rain (516-554 s) gets its own quality
cd /tmp/b; D=/tmp/b/enc_seg
python3 - > $D/list.txt <<'P'
B=[0,1200,3360,5760,8160,10560,12384,13290,15600,18000,19283]
for a,b in zip(B,B[1:]): print(a,b-a,45 if a==12384 else (41 if a==0 else 38))
P
while read -r a n q; do o=$D/s$(printf %05d $a).mp4; [ -f $o ] && continue
 ffmpeg -nostdin -v error -y -ss $(python3 -c "print(f'{max(0,$a/24-.001):.4f}')") -i master.mp4 -an -frames:v $n -c:v libsvtav1 -preset 6 -crf $q -g 240 -svtav1-params tune=0:film-grain=6:film-grain-denoise=1 -pix_fmt yuv420p10le -colorspace bt709 -color_primaries bt709 -color_trc bt709 $o.tmp.mp4 2>$D/err.log && mv $o.tmp.mp4 $o && echo $a $n $q $(stat -c %s $o) >> $D/done.txt
done < $D/list.txt
echo SEGS_DONE >> $D/done.txt
