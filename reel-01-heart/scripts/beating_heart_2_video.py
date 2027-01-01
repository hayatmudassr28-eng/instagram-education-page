# Beating heart, step 2: joins the frames in fr/ into a video with sound.
# 8 beats at 60 bpm, 24 fps, 1080x1920, slow push-in, glow pulse, synthesised lub-dub
import numpy as np, subprocess, wave
from PIL import Image, ImageFilter
W,H,F,B=1080,1920,24,8
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
fr={i:Image.open(f"fr/{i:03d}.png").convert("RGBA").resize((1080,1500),Image.LANCZOS) for i in range(18)}
def glow(im):
    s=Image.new("RGBA",(1080,1920)); s.paste(im,(0,210)); return s
L={i:glow(im) for i,im in fr.items()}
G={i:np.asarray(im.resize((270,480)).filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BICUBIC)).astype('f')/255 for i,im in L.items()}
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H*1.3)/.8,0,1)[...,None]
bg=np.array([16,40,84])*(1-r)**1.4+np.array([3,5,14])
C={}
for i,im in L.items():
    t=i/24; v=float(ss(t,.2,.4)*(1-ss(t,.48,.72)))
    g=G[i]; o=bg*(1+.35*v)+g[...,:3]*g[...,3:]*255*(.45+.55*v)
    a=np.asarray(im).astype('f'); al=a[...,3:]/255; C[i]=Image.fromarray(np.clip(o*(1-al)+a[...,:3]*al,0,255).astype('uint8'))
sr=44100; n=sr*B; au=np.zeros(n); rng=np.random.default_rng(1)
def thump(at,f,d,g):
    t=np.arange(int(sr*.3))/sr; s=np.sin(2*np.pi*(f*t+14*np.exp(-t*30)/30*-1))*np.exp(-t/d)*np.minimum(t/.006,1); s+=.35*np.sin(2*np.pi*f*2*t)*np.exp(-t/(d*.6))*np.minimum(t/.006,1)
    k=int(at*sr); m=min(len(s),n-k); au[k:k+m]+=g*s[:m]
for b in range(B): thump(b+.22,58,.055,.8); thump(b+.52,78,.035,.5)
with wave.open("hb.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(au*.8,-1,1)*32767).astype('<i2').tobytes())
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i hb.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart /home/user/animation/heartbeat-test.mp4".split(),stdin=subprocess.PIPE)
for k in range(F*B):
    i=k%F; i=i if i<18 else 0; z=1+.04*ss(k/(F*B-1),0,1); w,h=W/z,H/z
    p.stdin.write(C[i].resize((W,H),Image.BICUBIC,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2)).tobytes())
p.stdin.close(); print("ffmpeg",p.wait())
