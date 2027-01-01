"""A tile of old stone for the crypt's walls and floor: R = how light, G B = relief (which way the surface leans). Repeats every 2 m. -> models/stonetile.webp"""
import numpy as np,cv2
S=1024;rg=np.random.default_rng(8)
def noise(f,o=6,g=.52):
    r=np.zeros((S,S));a=1;t=0
    for i in range(o):
        n=f*2**i
        if n>S//2:break
        q=rg.random((n,n));q=np.pad(q,2,mode='wrap');z=cv2.resize(q,None,fx=S/n,fy=S/n,interpolation=cv2.INTER_CUBIC);p=int(2*S/n);r+=a*z[p:p+S,p:p+S];t+=a;a*=g
    return r/t
def vor(n,warp):
    P=rg.random((n,2));Q=np.concatenate([P+[i,j] for i in(-1,0,1) for j in(-1,0,1)]);y,x=np.mgrid[0:S,0:S]/S;w1,w2=noise(6)-.5,noise(6)-.5;X=x+w1*warp;Y=y+w2*warp;d1=np.full((S,S),9.);d2=d1.copy()
    for q in Q:
        if -.35<q[0]<1.35 and -.35<q[1]<1.35:d=np.hypot(X-q[0],Y-q[1]);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));d1=np.where(m,d,d1)
    return d2-d1
n=noise(4);f=noise(24,5,.6);c=vor(11,.22);c2=vor(34,.2);mk=np.clip((noise(3)-.47)*9,0,1);ck=1-(1-np.clip(c/.010,0,1))*mk;ck2=1-(1-np.clip(c2/.006,0,1))*np.clip((noise(4)-.55)*9,0,1)*.7;pit=np.clip((noise(40,3)-.66)*7,0,1)
h=n*1.1+f*.55-.28*(1-cv2.GaussianBlur(ck,(0,0),1.6))-.14*(1-ck2)-.22*pit;v=.55+.95*(n-.5)+.75*(f-.5);v*=.42+.58*ck;v*=.66+.34*ck2;v*=1-.35*pit
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*26;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*26
o=np.stack([np.clip(.5+gy*.5,0,1),np.clip(.5+gx*.5,0,1),np.clip(v,0,1)],2);cv2.imwrite('models/stonetile.webp',(o*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite('/tmp/st.png',(np.clip(v,0,1)*255).astype('u1'))
