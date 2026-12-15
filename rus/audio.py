"""Iliq hikoya musiqasi + SFX + diktor. python audio.py timeline.json narration.mp3 cues.json out.wav DUR"""
import json,subprocess,sys,wave,numpy as np
SR=44100;tl=json.load(open(sys.argv[1]));cues=json.load(open(sys.argv[3]));DUR=float(sys.argv[5]);N=int(DUR*SR);t=np.arange(N)/SR
rng=np.random.default_rng(7)
def hz(n):return 440*2**((n-69)/12)
def add(b,x,at):
    i=int(at*SR)
    if i<len(b):j=min(len(b),i+len(x));b[i:j]+=x[:j-i]
def env(n,a,d):tt=np.arange(n)/SR;return np.minimum(1,tt/a)*np.exp(-tt/d)
def pluck(f,d=1.6,g=.18):n=int(d*SR);tt=np.arange(n)/SR;return g*env(n,.004,.45)*(np.sin(2*np.pi*f*tt)+.35*np.sin(4*np.pi*f*tt)+.12*np.sin(6*np.pi*f*tt))
mus=np.zeros(N)
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bpm=96;beat=60/bpm;bar=4*beat
dark=(cues['dark'][0],cues['dark'][1])
k=0;st=0.
while st<DUR:
    ch=prog[k%4]
    for b in range(8):
        tb=st+b*beat/2
        if tb>=DUR:break
        n=ch[[0,1,2,1,0,2,1,2][b]]+12
        add(mus,pluck(hz(n),g=.10),tb)
    add(mus,pluck(hz(ch[0]-12),3.0,.16),st)
    # pad
    n=int(bar*SR*1.1);tt=np.arange(n)/SR;e=np.minimum(1,tt/.6)*np.minimum(1,(n/SR-tt)/.6)
    add(mus,.035*e*sum(np.sin(2*np.pi*hz(x)*tt+np.sin(2*np.pi*.3*tt)) for x in ch),st)
    st+=bar;k+=1
# 1995 qismida musiqa pasayadi, past dron
m=np.ones(N);i0,i1=int(dark[0]*SR),int(dark[1]*SR);ramp=int(.6*SR)
m[i0:i1]=.25;m[i0:i0+ramp]=np.linspace(1,.25,ramp);m[i1-ramp:i1]=np.linspace(.25,1,ramp);mus*=m
tt=np.arange(i1-i0)/SR;dr=.09*np.sin(2*np.pi*hz(33)*tt)*(np.minimum(1,tt/1)*np.minimum(1,(tt[-1]-tt)/1));add(mus,dr,dark[0])
sfx=np.zeros(N)
def noise(d):return rng.standard_normal(int(d*SR))
def lp(x,c):X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X/=np.sqrt(1+(f/c)**4);return np.fft.irfft(X,len(x))
for a in cues['whoosh']:
    x=lp(noise(.7),1800);n=len(x);tt=np.arange(n)/SR;add(sfx,.22*x*np.sin(np.pi*tt/tt[-1])**2,a-.35)
for a in cues['pop']:
    n=int(.18*SR);tt=np.arange(n)/SR;f=500+900*np.exp(-tt*30);add(sfx,.20*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*22),a)
for a in cues['chime']:
    for j,nn in enumerate([84,88,91]):add(sfx,pluck(hz(nn),1.2,.07),a+j*.06)
for a in cues['boom']:
    n=int(1.4*SR);tt=np.arange(n)/SR;add(sfx,.55*np.sin(2*np.pi*(45+60*np.exp(-tt*8))*tt)*np.exp(-tt*3)+.2*lp(noise(1.4),300)*np.exp(-tt*4),a)
f0,f1=cues['fire'];x=lp(noise(f1-f0),2500)*.05;crk=np.zeros(len(x))
for c in rng.integers(0,len(x)-400,int((f1-f0)*14)):crk[c:c+200]+=rng.standard_normal(200)*np.exp(-np.arange(200)/40)*.3
tt=np.arange(len(x))/SR;add(sfx,(x+crk)*np.minimum(1,tt/.5)*np.minimum(1,(tt[-1]-tt)/1),f0)
v=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",sys.argv[2],"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).astype(float)
voice=np.zeros(N);voice[:min(N,len(v))]=v[:N]
# ducking
envv=np.convolve(np.abs(voice),np.ones(2205)/2205,'same');duck=1-.55*np.clip(envv/.03,0,1)
out=voice*1.0+mus*duck*.9+sfx*.8
fo=int(1.5*SR);out[-fo:]*=np.linspace(1,0,fo)
out=np.clip(out/np.max(np.abs(out))*.95,-1,1)
with wave.open(sys.argv[4],'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
