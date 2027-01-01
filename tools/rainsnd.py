"""rain made from the first recording of the game (audio/rain.mp3 of Dec 9), no computer noise: light = the recording itself, cleaned; heavy = many takes of it at once, plus big drops close by"""
import subprocess,numpy as np,wave
from scipy.signal import butter,sosfiltfilt,resample_poly
sr=44100;r=np.random.default_rng(3)
b=subprocess.run(['ffmpeg','-v','error','-i','/tmp/hist/rain_old.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(b,'f4').reshape(-1,2).astype(float);x=x[int(.05*sr):-int(.08*sr)]
hp=lambda y,f,k='highpass',o=2:sosfiltfilt(butter(o,f,k,fs=sr,output='sos'),y,axis=0)
x=hp(x,260);x/=np.sqrt((x**2).mean())
def loop(y,X):
    n=len(y)-X;w=np.sin(np.linspace(0,np.pi/2,X))[:,None];z=y[:n].copy();z[:X]=z[:X]*w+y[n:]*w[::-1];return z
def save(y,f,lv,kb):
    y=y/np.sqrt((y**2).mean())*10**(lv/20);y=np.tanh(y*1.05)/1.05
    with wave.open('/tmp/r.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/r.wav','-b:a',kb,f],check=True)
def take(n,p,q):
    y=resample_poly(x,p,q,axis=0);k=int(np.ceil((n+sr)/len(y)))+1;y=loop(y,sr//2);y=np.concatenate([y]*k);i=r.integers(0,len(y)-n);y=y[i:i+n]
    return y[:,::-1] if r.random()<.5 else y
L=22*sr;X=2*sr;N=L+X
# light rain: two takes, so the 12 s loop can not be recognised
save(loop(take(N,1,1)+.7*take(N,21,20),X),'/home/claude/survival-/audio/rain.mp3',-25,'112k')
h=np.zeros((N,2))
for p,q,g in((1,1,1),(20,21,1),(19,18,.9),(9,10,.9),(8,7,.7),(5,6,.8),(21,23,.9),(25,24,.8)):h+=g*take(N,p,q)
h/=np.sqrt((h**2).mean());h=hp(h,300);h=h-.35*hp(h,6500)          # a little softer on top: less hiss, more patter
# big drops on leaves, wood and canvas close to you: short, dull, each its own place and pitch
d=np.zeros((N,2))
for i in range(1500):
    a=min(r.pareto(2.2)*.35,2.6);n=int(sr*r.uniform(.006,.022));t=np.arange(n*3)/sr;f=r.uniform(380,2600);e=np.exp(-t*sr/n*1.6)*np.clip(t/.0006,0,1)
    s=(np.sin(2*np.pi*f*t*(1-.15*t*40))*.55+r.normal(size=len(t))*.45)*e*a;pan=r.uniform(.15,.85);k=r.integers(0,N-len(t));d[k:k+len(t),0]+=s*np.sqrt(1-pan);d[k:k+len(t),1]+=s*np.sqrt(pan)
d=hp(d,250);d=sosfiltfilt(butter(1,4200,'lowpass',fs=sr,output='sos'),d,axis=0);d/=np.sqrt((d**2).mean())
y=h/np.sqrt((h**2).mean())+.62*d
# level: even, no slow breathing (that is what made it the sea)
k=int(.9*sr);en=np.sqrt(np.convolve((y**2).mean(1),np.ones(k)/k,'same'));y=y/(en/en.mean())[:,None]
save(loop(y,X),'/home/claude/survival-/audio/rain_heavy.mp3',-22,'128k')
