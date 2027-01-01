import numpy as np,json,re
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;SEG=[('g',0,100),(0,0,112),(1,0,100),('g',100,152),(2,0,90),(3,0,46),(4,0,144),(5,0,122)];OF={0:20,1:6,2:40};LEN=[(b-a)/24 for _,a,b in SEG];TT=np.r_[0,np.cumsum(LEN)]
def at(k,s):
    for (q,a,b),z in zip(SEG,TT):
        o=OF.get(k,0)/24
        if q==k and a/24<=s-o<b/24:return z+s-o-a/24
    return -1
ST=[0,TT[-1]];N=int(ST[-1]*SR);t=np.arange(N)/SR;r=np.random.default_rng(4)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
out=np.zeros((N,2))
def add(x,at,g=1,p=0):
    i=int(at*SR);
    if i<0 or i>=N:return
    n=min(len(x),N-i);out[i:i+n,0]+=x[:n]*g*np.sqrt((1-p)/2*1.0+.0)*1.2;out[i:i+n,1]+=x[:n]*g*np.sqrt((1+p)/2)*1.2
w=r.standard_normal(N);lfo=.6+.4*np.sin(t*.55+1)*np.sin(t*.23)
wind=bp(w,180,520)*.11*lfo+bp(w,700,1300)*.018*(lfo**2);add(wind,0,1,-.2);add(np.roll(wind,9000),0,1,.3)
dr=(np.sin(2*np.pi*41*t)+.6*np.sin(2*np.pi*43.3*t)+.25*np.sin(2*np.pi*61.5*t))*.05*(.6+.4*np.sin(t*.8));add(dr,0)
def thud(f=62,d=.28,br=.5):
    n=int(d*SR*1.6);q=np.arange(n)/SR;return np.sin(2*np.pi*(f*q+18*np.exp(-q*22)/22*-1))*np.exp(-q*14)*.5+lp(r.standard_normal(n),900)*np.exp(-q*26)*br
def crack(n=6,sp=.05):
    L=int((n*sp+.12)*SR);x=np.zeros(L)
    for i in range(n):
        a=int((i*sp+r.random()*sp*.7)*SR);m=int(.012*SR);f=900+r.random()*1700;q=np.arange(m)/SR;x[a:a+m]+=np.sin(2*np.pi*f*q)*np.exp(-q*420)*(.5+r.random()*.5)
    return x
S=[q for q in json.loads([l for l in open('/home/claude/work/w3film.log') if l.startswith('[[')][0])]
gain={0:.35,1:.5,2:.6,3:.95,4:.6,5:.4}
for k,a,fr,v in S:
    if a<=0.05:continue
    add(thud(74 if fr else 58,br=.35+.1*(v>3)),at(k,a),gain[k]*(1.15 if v>3 else 1),r.random()*.5-.25)
for a,g in((.8,.35),(1.9,.5),(2.3,.35)):add(crack(9,.045),at(1,a),g*.35)
for a in(5.45,5.85):add(thud(70,br=.6),at('g',a),.8)
for a in(.5,.95,1.35):add(thud(90,br=.5),at('g',a),.16)
add(voice(1.8,46,58,.16,21),0) if 0 else None
add(crack(12,.06),at('g',4.65),.13);add(crack(8,.05),at('g',3.2),.10)
def voice(d,f0,f1,g,seed,am=.22,br=.35):
    """one long breath through a big throat: smooth pitch arch, soft rasp, no stutter"""
    n=int(d*SR);q=np.arange(n)/SR;u=q/d;rr=np.random.default_rng(seed);arch=np.sin(np.pi*np.clip(u*1.02,0,1))**.8;wob=lp(rr.standard_normal(n),3);wob/=np.abs(wob).max()
    f=(f0+(f1-f0)*arch)*(1+.05*wob+.018*np.sin(2*np.pi*5.2*q));ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(ph*h+h*h*.7)/h**.85 for h in range(1,15));x+=.5*np.sin(ph*.5)
    ns=rr.standard_normal(n);rasp=lp(np.abs(rr.standard_normal(n)),30);rasp=rasp/rasp.mean();x=x*(1-am+am*rasp)
    F1=330+260*arch;y=np.zeros(n)
    for a,b,w in((90,300,.9),(300,760,1.),(760,1500,.55),(1900,3100,.16)):y+=bp(x,a,b)*w
    y=y/np.abs(y).max()+br*(bp(ns,500,1800)*arch+.4*bp(ns,2200,4200)*arch)
    e=np.sin(np.pi/2*np.clip(q/(d*.20),0,1))**1.5*np.cos(np.pi/2*np.clip((q-d*.58)/(d*.42),0,1))**1.6;return np.tanh(y*1.3*e)*g
a4=at(4,1.25);add(voice(3.9,62,128,.66,3),a4,1,-.1);add(voice(3.7,93,190,.34,8,.15),a4+.06,1,.2);add(voice(3.9,31,58,.50,12,.3),a4,1,0);add(voice(3.0,250,520,.07,14,.1,.8),a4+.35,1,.3)
add(voice(1.9,40,50,.20,21),at('g',5.1),1,0);add(voice(1.7,44,54,.20,5),at(1,2.9),1,.1);add(voice(1.7,58,92,.34,6),at(3,.55),1,.2);add(voice(1.8,38,44,.15,9),at(5,1.9),1,-.2)
n=int(3.4*SR);q=np.arange(n)/SR;ir=r.standard_normal((n,2))*np.exp(-q*1.7)[:,None];ir=np.c_[lp(ir[:,0],2600),lp(ir[:,1],2600)];ir/=np.sqrt((ir**2).sum(0))
wet=np.c_[fftconvolve(out[:,0],ir[:,0])[:N],fftconvolve(out[:,1],ir[:,1])[:N]];mixd=out+wet*.50
f=np.clip(t/1.2,0,1)*np.clip((ST[-1]-t)/1.6,0,1);mixd*=f[:,None];mixd=np.tanh(mixd/np.abs(mixd).max()*1.5)*.82;wavfile.write('snd.wav',SR,(mixd*32767).astype('i2'));print('ok',len(S))
