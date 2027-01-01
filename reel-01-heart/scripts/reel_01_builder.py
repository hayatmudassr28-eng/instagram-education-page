# Reel 01 builder. Needs fr/ (from beating_heart_1_frames.py), hi/000.png, Sora.ttf and vo.json.
import numpy as np, json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HP="hi/000.png" if os.path.exists("hi/000.png") else None
W,H,F=1080,1920,30
J=json.load(open("vo.json")); D=J["D"]; T={x["n"]:(x["s"],x["e"]) for x in J["T"]}
def ss(x,a,b):
    t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
# ---- beats: (start, duration)
BE=[]; t=-.15
while t<T["why"][0]-.6: BE.append((t,1.0)); t+=1.0
sq=T["squeeze"][0]+.05
t=T["brain"][0]-.1; b0=T["brain"][0]
for d in (.8,.55,.45,.45): BE.append((t,d)); t+=d
while t<D+1: BE.append((t,1.05)); t+=1.05
def phase(t):
    a,b=T["atria"]
    if a<=t<T["vent"][0]: return .17*ss(t,a,b+.3)
    if T["vent"][0]<=t<sq: return .17+.02*ss(t,T["vent"][0],sq)
    if sq<=t<b0-.1: return min(.19+(t-sq)/1.25,.75)
    for s,d in BE:
        if s<=t<s+d and not(T["why"][0]<=t<a): return min((t-s)/d,.75)
    return 0.
def vent(p): return ss(p,.2,.4)*(1-ss(p,.48,.72))
# ---- camera keys: time, scale, focus(sprite), screen pos
K=[(0,1.15,(375,465),(540,760)),(T["why"][1]+.15,1.10,(375,465),(540,770)),(T["sa"][0]+1.5,2.15,(238,410),(540,740)),(T["fire"][1],2.3,(232,402),(540,740)),
   (T["atria"][0]+.9,1.36,(365,480),(540,755)),(T["vent"][1],1.4,(370,490),(540,755)),(T["squeeze"][0]+.4,1.18,(375,465),(540,760)),(T["exam"][0]-.5,1.14,(375,465),(540,760)),(T["exam"][0]+.25,.74,(375,465),(540,590)),(D,.78,(375,465),(540,590))]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=ss(t,a[0],b[0]); L=lambda p,q:p+(q-p)*u
            return L(a[1],b[1]),(L(a[2][0],b[2][0]),L(a[2][1],b[2][1])),(L(a[3][0],b[3][0]),L(a[3][1],b[3][1]))
    return K[-1][1:]
def f32(im): return np.asarray(im).astype('f')
fr=[]
for i in range(18):
    a=f32(Image.open(f"fr/{i:03d}.png").convert("RGBA")); a[...,:3]*=a[...,3:]/255; fr.append(a)
hi=f32((Image.open(HP) if HP else Image.open("fr/000.png").resize((1440,2000))).convert("RGBA")); hi[...,:3]*=hi[...,3:]/255; hi=Image.fromarray(hi.astype('uint8'))
yy,xx=np.mgrid[0:H,0:W].astype('f'); 
SA=(212,372); AV=(318,545)
am=Image.new("L",(720,1000)); d=ImageDraw.Draw(am); d.polygon([(110,340),(240,345),(330,400),(480,380),(585,520),(520,540),(330,560),(150,640),(115,820),(70,620)],fill=255); am=am.filter(ImageFilter.GaussianBlur(22))
def cr(P,n=60):
    P=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,e=[np.array(q,float) for q in P[i-1:i+3]]
        for u in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3))
    return o
PA=[cr([AV,(400,590),(470,655),(540,750),(592,850),(645,775),(655,665)]),cr([AV,(400,590),(445,690),(500,810),(495,868),(400,838),(290,782),(190,715)])]
IN=[cr([SA,(250,450),AV]),cr([SA,(330,420),(450,425),(535,450)])]
ft=lambda s,w: (lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype("Sora.ttf",s))
F1,F2,F3,F4,FH=ft(72,700),ft(44,600),ft(30,400),ft(24,400),ft(92,800)
CAP=[("hook",["Your heart doesn't|need your brain|to beat."]),("transplant",["A transplanted heart","has its nerves cut,","and it still beats."]),("why",["Here's why."]),
("sa",["High in the","right atrium","sits a tiny patch","of cells, called","the SA node."]),("fire",["It makes its own","electrical signal,","about 60 to 100","times a minute."]),
("atria",["The signal spreads","across the atria,"]),("av",["pauses at","the AV node,"]),("vent",["then races down","into the ventricles."]),("squeeze",["And they squeeze."]),("brain",["Your brain just","adjusts the speed."])]
KEY=("SA node","AV node","electrical","squeeze","brain","still beats","speed")
C=[]
for n,cs in CAP:
    a,b=T[n]; tot=sum(map(len,cs)); u=a
    for c in cs: v=u+(b-a)*len(c)/tot; C.append((u,v,c,n)); u=v
C=[(a,(C[i+1][0] if i+1<len(C) and C[i+1][0]-b<.5 else b+.3),c,n) for i,(a,b,c,n) in enumerate(C)]
def text(im,xy,s,f,fill,anchor="mm"):
    sh=Image.new("RGBA",im.size); ImageDraw.Draw(sh).text((xy[0],xy[1]+4),s,font=f,fill=(0,0,0,210),anchor=anchor); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)) if f.size>40 else sh)
    ImageDraw.Draw(im).text(xy,s,font=f,fill=fill,anchor=anchor)
def fade(im,a):
    im.putalpha(im.getchannel("A").point(lambda v:int(v*a))); return im
def frame(t):
    s,fo,po=cam(t); p=phase(t); v=vent(p); st=T["why"][0]+.4<=t<T["atria"][0]
    if st: sp,k=hi,2
    else:
        q=p*24; i=min(int(q),17); j=min(i+1,17); u=q-i; sp=Image.fromarray((fr[i]*(1-u)+fr[j]*u if i<17 else fr[17]*max(0,1-u)+fr[0]*min(1,u)).astype('uint8')); k=1
    inv=lambda k:(k/s,0,k*(fo[0]-po[0]/s),0,k/s,k*(fo[1]-po[1]/s))
    a=f32(sp.transform((W,H),Image.AFFINE,inv(k),Image.BICUBIC))
    dim=1-.52*ss(t,T["sa"][0]+.3,T["sa"][0]+1.1)*(1-ss(t,sq-.1,sq+.25))
    r=np.clip(np.hypot((xx-W/2)/W,(yy-po[1])/H*1.25)/.85,0,1)[...,None]
    bg=(np.array([15,38,82],'f')*(1-r)**1.4*(1+.35*v)+np.array([3,5,14],'f'))
    gl=f32(sp.transform((135,240),Image.AFFINE,tuple(c*8 if n in(0,1,3,4) else c for n,c in enumerate(inv(k))),Image.BILINEAR).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BICUBIC))[...,:3]; gl=255*(gl/255)**1.5*1.4+np.random.default_rng(int(t*1000)).random((H,W,1),'f')*1.2
    o=bg+gl*(.35+.45*v)*dim; o=o*(1-a[...,3:]/255)+a[...,:3]*dim*(1+.10*v)
    # ---- electrical signal
    S=lambda P:((P[0]-fo[0])*s+po[0],(P[1]-fo[1])*s+po[1])
    if T["sa"][0]+.9<t<sq+.5:
        hw,hh=W//2,H//2; c=Image.new("L",(hw,hh)); dr=ImageDraw.Draw(c); out=1-ss(t,sq,sq+.5)
        def dot(P,R,b):
            x,y=S(P); x/=2;y/=2; R=R*s/2; dr.ellipse((x-R,y-R,x+R,y+R),fill=int(255*min(b,1)))
        on=ss(t,T["sa"][0]+1.2,T["sa"][0]+2.0); pl=0
        fs=T["fire"][0]
        if t>=fs-.1 and t<T["atria"][0]: 
            z=((t-fs+.1)%.9)/.9; pl=np.exp(-z*4); x,y=S(SA)
            R=(12+75*z)*s/2; dr.ellipse((x/2-R,y/2-R,x/2+R,y/2+R),outline=int(200*(1-z)**1.5),width=4)
        dot(SA,9*(1+.35*pl),on*(.75+.25*pl)*(1-.5*ss(t,*T["av"])))
        def path(P,u,wd,b=1):
            n=int(len(P)*u)
            if n>1:
                q=[tuple(np.array(S(z))/2) for z in P[:n]]; dr.line(q,fill=int(170*b),width=max(1,int(wd*s/2)),joint="curve"); dot(P[n-1],wd*1.1,1.*b*(u<1)+.6*b)
        fa=1-ss(t,T["vent"][0],T["vent"][0]+.5)
        for P in IN: path(P,ss(t,T["atria"][0]+.1,T["atria"][1]+.05),5,fa)
        ah=ss(t,T["atria"][1]-.05,T["av"][0]+.35)
        if ah>0: dot(AV,10*(1+.2*np.sin((t-T["av"][0])*9)),ah)
        for P in PA: path(P,ss(t,T["vent"][0],T["vent"][1]+.1)**.8 if t>T["vent"][0] else 0,6)
        c1=c.filter(ImageFilter.GaussianBlur(1.2)); c2=c.filter(ImageFilter.GaussianBlur(9)); c3=c.filter(ImageFilter.GaussianBlur(28))
        up=lambda q:f32(q.resize((W,H),Image.BILINEAR))[...,None]/255
        col=np.array([90,215,255],'f'); o=o+out*(up(c1)*np.array([225,250,255],'f')+up(c2)*col*1.5+up(c3)*col*1.7)
        ua=ss(t,T["atria"][0],T["atria"][1]+.3)
        if 0<ua<1:
            m=f32(am.transform((W,H),Image.AFFINE,inv(1),Image.BILINEAR))/255*(a[...,3]/255); x,y=S(SA); dd=np.hypot(xx-x,yy-y)/s; R=ua*400
            wv=np.exp(-((dd-R)/45)**2)+.28*(dd<R); o=o+(m*wv)[...,None]*col*.75*(1-ss(ua,.8,1))
    im=Image.fromarray(np.clip(o,0,255).astype('uint8')).convert("RGBA")
    # ---- labels
    def label(P,tt,sub,a,b,dx,dy):
        al=ss(t,a,a+.3)*(1-ss(t,b-.25,b))
        if al<=0:return
        L=Image.new("RGBA",(W,H)); x,y=S(P); X,Y=x+dx,y+dy; dr=ImageDraw.Draw(L); w=max(F2.getlength(tt),F3.getlength(sub))+56
        x0=min(max(X,50),W-60-w); dr.line((x,y,x0+30 if dx>0 else x0+w-30,Y),fill=(190,240,255,220),width=3); dr.rounded_rectangle((x0,Y-54,x0+w,Y+58),24,fill=(6,16,38,225),outline=(110,215,255,255),width=2)
        dr.text((x0+28,Y-20),tt,font=F2,fill=(255,255,255,255),anchor="lm"); dr.text((x0+28,Y+28),sub,font=F3,fill=(150,215,245,255),anchor="lm"); im.alpha_composite(fade(L,al))
    label(SA,"SA node","natural pacemaker",T["sa"][1]-.9,T["atria"][0]+.05,170,-190)
    label(AV,"AV node","brief pause",T["av"][0]+.35,T["vent"][0]+.35,190,-330)
    # ---- captions
    for a,b,c,n in C:
        if a<=t<b:
            f=FH if n=="hook" else F1; pop=1 if a==0 else .92+.08*ss(t,a,a+.1); L=Image.new("RGBA",(W,360))
            ls=c.split("|"); [text(L,(W//2,180+(k-(len(ls)-1)/2)*102),q,f,(120,220,255,255) if n!="hook" and any(k in c for k in KEY) else (255,246,238,255)) for k,q in enumerate(ls)]
            if pop<.999: L=L.resize((int(W*pop),int(360*pop)),Image.BICUBIC)
            im.alpha_composite(L,((W-L.width)//2,(1490 if n=="hook" else 1430)-L.height//2))
    # ---- question card
    e=T["exam"][0]
    if t>=e:
        L=Image.new("RGBA",(W,H)); text(L,(W//2,1000),"EXAM QUESTION",F2,(120,220,255,255)); im.alpha_composite(fade(L,ss(t,e+.15,e+.4)))
        q0=T["q"][0]; L=Image.new("RGBA",(W,H)); text(L,(W//2,1090),"Why does the signal",ft(62,700),(255,246,238,255)); text(L,(W//2,1168),"pause at the AV node?",ft(62,700),(255,246,238,255)); im.alpha_composite(fade(L,ss(t,q0,q0+.3)))
        for j,(l,x) in enumerate((("A","So the ventricles can fill"),("B","So the heart can rest"))):
            a0=q0+1.7+j*.45; al=ss(t,a0,a0+.3)
            if al>0:
                L=Image.new("RGBA",(W,H)); dr=ImageDraw.Draw(L); y=1255+j*125; dr.rounded_rectangle((130,y,W-130,y+104),30,fill=(10,24,54,235),outline=(110,215,255,255),width=2); dr.ellipse((150,y+17,220,y+87),fill=(255,112,88,255)); dr.text((185,y+52),l,font=F2,fill="white",anchor="mm"); dr.text((250,y+52),x,font=ft(42,600),fill="white",anchor="lm"); im.alpha_composite(fade(L,al))
        L=Image.new("RGBA",(W,H)); ImageDraw.Draw(L).text((W//2,1540),"3D model: BodyParts3D © DBCLS, CC BY-SA 2.1 JP, modified  ·  AI voice",font=F4,fill=(165,185,215,255),anchor="mm"); im.alpha_composite(fade(L,ss(t,q0,q0+.4)))
    return im.convert("RGB")
if __name__=="__main__":
    if sys.argv[1]=="test":
        ts=[float(x) for x in sys.argv[2].split(",")]; S_=Image.new("RGB",(270*4,480*((len(ts)+3)//4)))
        for i,t in enumerate(ts): S_.paste(frame(t).resize((270,480),Image.LANCZOS),(i%4*270,i//4*480))
        S_.save("rt.png")
    else:
        g,G=int(sys.argv[1]),int(sys.argv[2]); N=int(D*F); a,b=N*g//G,N*(g+1)//G
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 18 -preset fast -threads 1 -pix_fmt yuv420p seg/{g}.mp4".split(),stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n/F).tobytes())
        p.stdin.close(); p.wait()
r'''VOICE SCRIPT (vo.py)
from kokoro_onnx import Kokoro
import numpy as np, soundfile as sf, json
k=Kokoro("kokoro.onnx","voices-v1.0.bin")
S=[("hook","Your heart doesn't need your brain to beat.",.35),
("transplant","A transplanted heart has its nerves cut, and it still beats.",.3),
("why","Here's why.",.3),
("sa","High in the right atrium sits a tiny patch of cells called the S.A. node.",.25),
("fire","It makes its own electrical signal, about sixty to a hundred times a minute.",.35),
("atria","The signal spreads across the atria,",.15),
("av","pauses at the A.V. node,",.45),
("vent","then races down into the ventricles.",.2),
("squeeze","And they squeeze.",.45),
("brain","Your brain just adjusts the speed.",.4),
("exam","Exam question.",.2),
("q","Why does the signal pause at the A.V. node?",.35),
("cta","Comment A, or B.",1.6)]
out=[];T=[];t=0;r=24000
for i,(n,x,g) in enumerate(S):
    P=k.tokenizer.phonemize(x,"en-us").replace("ˈɛs.ˈeɪ.","ˌɛsˈeɪ").replace("ˈeɪ.vˈiː.","ˌeɪvˈiː")
    a,r=k.create(P,voice="am_michael",speed=1.08,lang="en-us",is_phonemes=True)
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(nz[0]-400,0):nz[-1]+1200]
    ph=P
    T.append(dict(n=n,s=round(t,3),e=round(t+len(a)/r,3))); print(T[-1],ph)
    out+= [a,np.zeros(int(g*r),a.dtype)]; t+=len(a)/r+g
sf.write("vo.wav",np.concatenate(out),r); json.dump(dict(T=T,D=t),open("vo.json","w")); print("total",t)
'''
