# Cover builder for Reel 01. Needs hi/000.png and Sora.ttf.
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
h=Image.open("hi/000.png").convert("RGBA"); h=h.crop(h.getchannel("A").point(lambda v:255 if v>25 else 0).getbbox())
hh=950; h=h.resize((int(h.width*hh/h.height),hh),Image.LANCZOS); X,Y=(W-h.width)//2,690
yy,xx=np.mgrid[0:H,0:W].astype('f'); r=np.clip(np.hypot((xx-W/2)/W,(yy-1150)/H*1.25)/.85,0,1)[...,None]
bg=np.array([20,50,108])*(1-r)**1.4+np.array([3,5,14])
L=Image.new("RGBA",(W,H)); L.paste(h,(X,Y)); p=np.asarray(L).astype('f'); a=p[...,3:]/255; pm=Image.fromarray((p[...,:3]*a).astype('uint8'))
o=bg+np.asarray(pm.filter(ImageFilter.GaussianBlur(60))).astype('f')*.75+np.random.default_rng(1).random((H,W,1))*1.5
o=o*(1-a)+p[...,:3]*1.06*a
# SA node spark: same spot as in the Reel (sprite 212,372 of 720x1000)
full=Image.open("hi/000.png").getchannel("A").point(lambda v:255 if v>25 else 0).getbbox(); k=hh/(full[3]-full[1]); sx,sy=X+(424-full[0])*k,Y+(744-full[1])*k
d=np.hypot(xx-sx,yy-sy)[...,None]; c=np.array([90,215,255])
o+=np.exp(-(d/13)**2)*255+c*(np.exp(-(d/34)**2)*.9+np.exp(-d/75)*.45)+c*np.exp(-((d-62)/3)**2)*.55
im=Image.fromarray(np.clip(o,0,255).astype('uint8')).convert("RGBA")
def F(s,w): f=ImageFont.truetype("Sora.ttf",s); f.set_variation_by_axes([w]); return f
f=F(100,800); f2=F(24,400)
sh=Image.new("RGBA",(W,H)); ds=ImageDraw.Draw(sh); T=[("Your heart doesn't",(255,246,238)),("need your brain",(120,220,255)),("to beat.",(255,246,238))]
for i,(t,_) in enumerate(T): ds.text((W/2,345+i*118),t,font=f,fill=(0,0,0,220),anchor="mm")
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); D=ImageDraw.Draw(im)
for i,(t,q) in enumerate(T): D.text((W/2,345+i*118),t,font=f,fill=q,anchor="mm")
print("widest line",max(f.getlength(t) for t,_ in T))
D.text((W/2,1735),"3D model: BodyParts3D © DBCLS, CC BY-SA 2.1 JP, modified",font=f2,fill=(150,170,205),anchor="mm")
im=im.convert("RGB"); im.save("/home/user/reels/reel-01-cover.png")
# check: full, grid crop 3:4, and phone-size thumbnail
g=im.crop((0,240,1080,1680)); C=Image.new("RGB",(1300,960),(40,40,40)); C.paste(im.resize((540,960),Image.LANCZOS),(0,0)); C.paste(g.resize((540,720),Image.LANCZOS),(560,0)); C.paste(g.resize((130,173),Image.LANCZOS),(1130,0)); C.save("cc.png")
