"""Shorts audio: cinematic pulse, risers, impacts, ducking.  python audio.py timeline.json narration.mp3 out.wav"""
import json,subprocess,sys,wave,numpy as np
SR=44100;tl=json.load(open(sys.argv[1]));S={s['id']:s for s in tl['sections']}
DUR=tl['sections'][-1]['end']+1.6;N=int(DUR*SR);t=np.arange(N)/SR;rng=np.random.default_rng(5)
def hz(n):return 440*2**((n-69)/12)
def add(b,x,at):
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    if i>=len(b):return
    j=min(len(b),i+len(x));b[i:j]+=x[:j-i]
def lpf(x,c):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X/=np.sqrt(1+(f/c)**4);return np.fft.irfft(X,len(x))
mus=np.zeros(N)
# drone + pad (Am -> F -> C -> G, 4 s)
ch=[[45,52,57,60,64],[41,48,53,57,60],[48,55,60,64,67],[43,50,55,59,62]]
for k in range(int(DUR/4)+1):
    m=int(4.6*SR);tt=np.arange(m)/SR;x=sum(np.sin(2*np.pi*hz(n)*tt)+.5*np.sin(2*np.pi*hz(n)*1.003*tt) for n in ch[k%4])
    add(mus,x*np.minimum(1,tt/.4)*np.minimum(1,(4.6-tt)/.6)*.035,k*4)
mus=lpf(mus,1800)
# pulse arp 16ths after "go"
b=60/120
for i in range(int((DUR-S['go']['start'])/(b/4))):
    at=S['go']['start']+i*b/4;k=int(at/4)%4;n=ch[k][(i%4)+1]+12;m=int(.16*SR);tt=np.arange(m)/SR
    g=.05 if at<S['arrive']['start'] else .035
    add(mus,np.sign(np.sin(2*np.pi*hz(n)*tt))*np.exp(-tt*22)*g,at)
# kick on beats during journey+arrive
for at in np.arange(S['journey']['start'],S['cta']['start'],b):
    m=int(.4*SR);tt=np.arange(m)/SR;add(mus,np.sin(2*np.pi*np.cumsum(45+110*np.exp(-tt*28))/SR)*np.exp(-tt*8)*.5,at)
sfx=np.zeros(N)
def noise_sweep(at,d,f0,f1,g):
    m=int(d*SR);x=rng.standard_normal(m);X=np.fft.rfft(x);fr=np.fft.rfftfreq(m,1/SR)
    y=np.zeros(m);seg=m//24
    for s in range(24):
        c=f0+(f1-f0)*s/23;Xs=np.fft.rfft(x[s*seg:(s+1)*seg]);fs=np.fft.rfftfreq(seg,1/SR);Xs/=np.sqrt(1+(fs/c)**4);y[s*seg:(s+1)*seg]=np.fft.irfft(Xs,seg)
    add(sfx,y*np.sin(np.linspace(0,np.pi,m))**2*g,at)
def impact(at,g=.8):
    m=int(2.5*SR);tt=np.arange(m)/SR;add(sfx,np.sin(2*np.pi*np.cumsum(28+80*np.exp(-tt*5))/SR)*np.exp(-tt*1.8)*g,at)
    noise_sweep(at,.6,6000,300,.25)
def click(at):
    m=int(.05*SR);tt=np.arange(m)/SR;add(sfx,np.sin(2*np.pi*1900*tt)*np.exp(-tt*100)*.3,at)
impact(0.02,.9)
noise_sweep(S['go']['start']-.6,1.2,300,7000,.35); impact(S['go']['start'],.5)
noise_sweep(S['journey']['start'],S['arrive']['start']-S['journey']['start'],200,5000,.18)   # hyperspace rumble
noise_sweep(S['arrive']['start']-1.0,1.0,500,9000,.3); impact(S['arrive']['start'],1.0)
for i,n in enumerate([76,81,88]):
    m=int(1.2*SR);tt=np.arange(m)/SR;add(sfx,np.sin(2*np.pi*hz(n)*tt)*np.exp(-tt*3)*.12,S['cta']['start']+.3+i*.08)
click(S['cta']['start']+(DUR-S['cta']['start'])*.55)
v=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[2],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
voice=np.frombuffer(v,np.float32).astype(float);voice=np.pad(voice,(0,max(0,N-len(voice))))[:N]
env=np.sqrt(np.convolve(voice**2,np.ones(2205)/2205,'same'));duck=1-.5*np.clip(env/(env.max()*.25+1e-9),0,1);duck=np.convolve(duck,np.ones(4410)/4410,'same')
mix=(mus*duck+sfx)*np.clip((DUR-t)/1.2,0,1)+voice*1.15
mix=np.tanh(mix*1.2)/np.tanh(1.2);st=np.stack([mix,np.roll(mix,240)*.97],1);st/=np.abs(st).max()/.95
with wave.open(sys.argv[3],'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype('<i2').tobytes())
print('ok',round(DUR,2))
