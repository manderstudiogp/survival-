import numpy as np, subprocess
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;L=16;X=2;N=sr*(L+X);r=np.random.default_rng(7)
def flt(x,k,f):return sosfilt(butter(2,f,k,fs=sr,output='sos'),x)
out=[]
common=r.normal(size=N)
for ch in range(2):
    w=.35*common+.94*r.normal(size=N)
    hiss=flt(w,'bandpass',[900,9000])*.30+flt(w,'bandpass',[250,1200])*.22
    roar=flt(r.normal(size=N),'lowpass',240)*.55
    # slow breathing
    t=np.arange(N)/sr;br=1+.10*np.sin(2*np.pi*t/L*2+ch)+.07*np.sin(2*np.pi*t/L*5+1)
    x=(hiss+roar)*br
    # thousands of single drops on leaves and ground
    n=5200;pos=r.integers(0,N-4000,n);am=r.pareto(2.6,n)*.05
    for p,a in zip(pos,am):
        f=r.uniform(700,5200);d=int(sr*r.uniform(.003,.014));tt=np.arange(d*4)/sr
        x[p:p+d*4]+=min(a,.5)*np.sin(2*np.pi*f*tt*(1+.5*np.exp(-tt*300)))*np.exp(-tt*sr/d)
    f=sr*X;w1=np.sin(np.linspace(0,np.pi/2,f));y=x[:sr*L].copy();y[:f]=y[:f]*w1+x[sr*L:sr*L+f]*w1[::-1]
    out.append(y)
y=np.stack(out,1);y*=.085/np.sqrt((y**2).mean());y=np.tanh(y*1.1)/1.1
import wave
with wave.open('/tmp/rh.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
subprocess.run('ffmpeg -v error -y -i /tmp/rh.wav -b:a 112k /home/claude/survival-/audio/rain_heavy.mp3',shell=True,check=True)
