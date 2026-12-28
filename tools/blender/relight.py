"""Dec 28 c: near-black patches of a baked picture get the colour of what is round them, in shade (push-pull fill), instead of black.
python3 relight.py kit [floor] [shade] [keep 0..1] : changes models/<kit>_color.webp once. Also: python3 relight.py detail -> models/paper_detail.webp (tileable paper grain, 1 m)"""
import sys,cv2,numpy as np
M='/home/claude/survival-/models/'
if sys.argv[1]=='detail':
    N=512;r=np.random.default_rng(4);a=np.zeros((N,N),'f4')
    for s,w in((8,.5),(16,.6),(32,.7),(64,.5),(128,.35)):g=r.normal(size=(s,s)).astype('f4');g=np.tile(g,(3,3));a+=w*cv2.resize(g,(N*3,N*3),interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N]
    a=a/a.std()*13+128;big=np.zeros((N*3,N*3),'f4')
    lay=np.zeros((N*3,N*3),'u1');neg=lay.copy()
    for i in range(1500):   # fibres, short and bent
        x,y=r.uniform(0,N,2);t=r.uniform(0,6.28);b=r.uniform(-.09,.09);L=r.integers(8,30);p=[]
        for k in range(L):p.append((x,y));x+=np.cos(t)*2.2;y+=np.sin(t)*2.2;t+=b
        p=np.array(p);T=lay if i%2 else neg
        for ox in(0,N,2*N):
            for oy in(0,N,2*N):cv2.polylines(T,[np.round((p+[ox,oy])*8).astype('i4')],False,int(r.integers(70,200)),1,cv2.LINE_AA,3)
    a+=(lay[N:2*N,N:2*N].astype('f4')-neg[N:2*N,N:2*N])*.17
    for i in range(26):     # soft creases: lighter on one side, darker on the other
        c=r.uniform(0,N,2);t=r.uniform(0,3.14);L=r.uniform(40,170);d=np.array([np.cos(t),np.sin(t)]);n=np.array([-d[1],d[0]]);s=np.zeros((N*3,N*3),'f4')
        for ox in(0,N,2*N):
            for oy in(0,N,2*N):
                o=c+[ox,oy];q=lambda e:tuple(np.round((o+d*L*e[0]+n*e[1])*8).astype(int).tolist());cv2.line(s,q((-.5,1.2)),q((.5,1.2)),1,2,cv2.LINE_AA,3);cv2.line(s,q((-.5,-1.2)),q((.5,-1.2)),-1,2,cv2.LINE_AA,3)
        a+=cv2.GaussianBlur(s,(0,0),1.1)[N:2*N,N:2*N]*15
    a=np.clip((a-a.mean())+128,0,255);cv2.imwrite(M+'paper_detail.webp',a.astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,82]);print('detail',a.std());sys.exit()
k=sys.argv[1];fl=float(sys.argv[2]) if len(sys.argv)>2 else 44;sh=float(sys.argv[3]) if len(sys.argv)>3 else .42;f=M+k+'_color.webp';A=cv2.imread(f,cv2.IMREAD_UNCHANGED);c=A[...,:3].astype('f4');l=c.max(2)
w=np.clip((l-fl*.9)/(fl*.5),0,1);P=[(c*w[...,None],w)]
while min(P[-1][1].shape)>8:
    a,b=P[-1];h,W=b.shape;P.append((cv2.resize(a,(W//2,h//2),interpolation=cv2.INTER_AREA),cv2.resize(b,(W//2,h//2),interpolation=cv2.INTER_AREA)))
fill=P[-1][0]/np.maximum(P[-1][1],1e-4)[...,None]
for a,b in P[-2::-1]:
    up=cv2.resize(fill,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR);s=np.clip(b*3,0,1)[...,None];fill=(a/np.maximum(b,1e-4)[...,None])*s+up*(1-s)
g=np.clip((fl-l)/(fl*.75),0,1)[...,None];r=np.random.default_rng(1);n=cv2.resize(r.random((l.shape[0]//16,l.shape[1]//16)).astype('f4'),(l.shape[1],l.shape[0]),interpolation=cv2.INTER_CUBIC)[...,None]
t=np.maximum(fill*sh*(.88+.24*n)+c*.35,c);o=c*(1-g)+t*g;print(k,l.shape,'dark share',round(float((l<24).mean()),3),'->',round(float((o.max(2)<24).mean()),3))
A=A.copy();A[...,:3]=np.clip(o,0,255).astype('u1');cv2.imwrite(f,A,[cv2.IMWRITE_WEBP_QUALITY,90])
