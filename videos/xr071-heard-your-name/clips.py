"""Trims every rendered clip to its shot (shots.json: clip_in) into hyperframes/<id>.mp4, 1080x1920, 60 fps. python3 clips.py"""
import json,os,glob,subprocess
V=os.path.dirname(os.path.abspath(__file__))+'/hyperframes'
for s in json.load(open(V+'/shots.json')):
    i=s['id'];C=glob.glob(f'/tmp/art/**/p_{i}.mp4',recursive=True)+[f'/tmp/w71/v_{i}.mp4',f'/tmp/w71/p_{i}.mp4',f'/tmp/w65/out/{i}60.mp4'];C=[c for c in C if os.path.exists(c)]
    if not C:print('MISSING',i);continue
    d=s['end']-s['start']+.04;subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s.get('clip_in',0)),'-i',C[0],'-vf','fps=60,tpad=stop_mode=clone:stop=4','-t',f'{d:.4f}','-an','-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',f'{V}/{i}.mp4'],check=True)
    L=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',C[0]]))-s.get('clip_in',0);print(i,'ok',round(s['end']-s['start'],2),'have',round(L,2),'' if L+.02>=s['end']-s['start'] else 'SHORT')
