import numpy as np, soundfile as sf, sys
sys.argv=["x","none"]; import reel as R
sr=44100; vo,r=sf.read("vo.wav"); n=int(R.D*sr); t=np.arange(n)/sr
v=np.interp(t,np.arange(len(vo))/r,vo); a=np.zeros(n)
def thump(at,f,d,g):
    if at<0:return
    k=int(at*sr); m=min(int(sr*.3),n-k)
    if m<=0:return
    q=np.arange(m)/sr; a[k:k+m]+=g*(np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q))*np.exp(-q/d)*np.minimum(q/.006,1)
w=R.T["why"][0]
for s,d in R.BE: thump(s+.22*d,58,.055,.42); thump(s+.52*d,78,.035,.26)
thump(R.sq+.03*1.25,58,.055,.6); thump(R.sq+.33*1.25,78,.035,.38)
def ping(at,f,g,d=.18):
    k=int(at*sr); m=min(int(sr*.8),n-k); q=np.arange(m)/sr; a[k:k+m]+=g*np.sin(2*np.pi*f*q)*np.exp(-q/d)*np.minimum(q/.004,1)
x=R.T["fire"][0]-.1
while x<R.T["atria"][0]-.1: ping(x,880,.07); x+=.9
ping(R.T["atria"][0]+.1,880,.08); ping(R.T["av"][0]+.3,660,.09,.3); ping(R.T["vent"][0],990,.08)
pad=sum(np.sin(2*np.pi*f*t+p)*(1+.3*np.sin(2*np.pi*.07*t+p)) for f,p in((55,0),(82.4,1),(110,2),(164.8,3)))/4*.05*np.minimum(t/1.5,1)*np.minimum((R.D-t)/1.2,1)
sf.write("mix.wav",np.clip(v*.95+a*.75+pad,-1,1),sr)
