# frames -> the clips the film uses (the race is cut into five pieces)
import subprocess,os,sys
F={'s01':('s01',0,2.55),'s02':('s02',2.55,4.6),'s03':('s03',4.6,6.65),'s04':('s04h',6.65,10.7),'s05a':('s05',10.7,13.55),'s05b':('s05',13.55,14.75),'s05c':('s05',14.75,17),'s06':('s06h',17,19.9),'s07':('s07',19.9,23.3),'s10':('s10',31.95,35.2),'s12d':('s12d',45.4,47.2),'s12e':('s12',47.2,47.95),'s16':('s16',58.55,62.2),'s18':('s18',66.95,69.5),'s19':('s19',69.5,75.25),'s22':('s22',77.85,79.85),'s23':('s23h',79.85,82.1)}
D='/home/claude/storiesxray-publish/videos/xr073-year-shorter/hyperframes/'
for o in sys.argv[1:] or F:
    s,a,b=F[o];i0=round(a*60);n=round(b*60)-i0;m=[i for i in range(i0,i0+n) if not os.path.exists(f'hi/{s}/{i:05d}.jpg')]
    if m: print(o,'missing',len(m));continue
    subprocess.run(f'ffmpeg -v error -y -framerate 60 -start_number {i0} -i hi/{s}/%05d.jpg -frames:v {n} -vf tpad=stop_mode=clone:stop=4,scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {D}{o}.mp4'.split(),check=True);print(o,n)
