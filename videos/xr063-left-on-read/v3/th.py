import sys,numpy as np; sys.path.insert(0,"op")
from post import grade
from PIL import Image,ImageDraw,ImageFont
f=grade("op/fin3/h0021.f32",1080); f=np.clip(f*1.05,0,255)
for y in range(488,549):
    k=min(1,(y-488)/10,(548-y)/3)
    f[y,200:640]=f[y,200:640]*(1-k)+f[y-70,200:640]*1.25*k
im=Image.fromarray(np.clip(f,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
for t,y,s,c in(("STILL",196,150,(255,255,255)),("NO REPLY.",350,185,(134,232,219))):
    F=ImageFont.truetype("fonts/anton.ttf",s); b=d.textbbox((0,0),t,font=F); x=(1080-(b[2]-b[0]))/2-b[0]
    d.text((x+7,y+9-b[1]),t,font=F,fill=(5,8,10),stroke_width=9,stroke_fill=(5,8,10)); d.text((x,y-b[1]),t,font=F,fill=c,stroke_width=9,stroke_fill=(8,12,14))
im.save("thumb.jpg",quality=93,subsampling=0)
