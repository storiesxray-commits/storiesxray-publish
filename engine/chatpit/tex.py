from PIL import Image, ImageDraw, ImageFont
import numpy as np
F="../fonts/700.ttf"
def t(name,w,h,draw):
    im=Image.new("L",(w,h),0); draw(ImageDraw.Draw(im),w,h); np.asarray(im).tofile(name); im.save(name+".png")
def c(txt,s):
    def f(d,w,h): d.text((w/2,h/2),txt,font=ImageFont.truetype(F,s),fill=255,anchor="mm")
    return f
t("msg.raw",2048,640,c("Are we okay?",300))
t("seen.raw",1024,320,c("Seen",250))
def hd(d,w,h):
    d.ellipse((20,20,300,300),fill=130); d.text((160,160),"J",font=ImageFont.truetype(F,190),fill=255,anchor="mm")
    d.text((350,160),"Jamie",font=ImageFont.truetype(F,190),fill=255,anchor="lm")
t("head.raw",1024,320,hd)
