# frames -> the clips the film uses (the race is cut into five pieces)
import subprocess,os,sys
F={'s05':('s05',10.7,17),'s09':('s09',27.4,31.95),'s12a':('s12',38.85,40.9),'s12b':('s12b',40.9,42.9),'s12c':('s12',42.9,45.4),'s12d':('s12d',45.4,47.0),'s12e':('s12',47.0,47.95),'s13':('s13',47.95,50.5),'s16':('s16',58.55,62.2),'s18':('s18',66.95,69.5),'s19':('s19',69.5,75.25),'s23':('s23',79.85,82.1)}
D='/home/claude/storiesxray-publish/videos/xr073-year-shorter/hyperframes/'
for o in sys.argv[1:] or F:
    s,a,b=F[o];i0=round(a*60);n=round(b*60)-i0;m=[i for i in range(i0,i0+n) if not os.path.exists(f'hi/{s}/{i:05d}.jpg')]
    if m: print(o,'missing',len(m));continue
    subprocess.run(f'ffmpeg -v error -y -framerate 60 -start_number {i0} -i hi/{s}/%05d.jpg -frames:v {n} -vf tpad=stop_mode=clone:stop=4,scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {D}{o}.mp4'.split(),check=True);print(o,n)
