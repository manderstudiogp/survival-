"""Dec 26 h: doorkit.glb: the ways into the caves and what beats inside. python3 -I doorkit.py <out dir>   cv_mouth (hill mouth, opens to +z), cv_root (gap between redwood roots, +z), cv_hatch (stone ring with a ladder), cv_ladder, cv_heart, cv_veins, cv_drop (sky at a cave end)"""
import sys,json,numpy as np
src=open(__file__.replace('doorkit','naturekit')).read();y=open(__file__.replace('doorkit','yardkit')).read()
exec(src.split("# fallen giants")[0]);exec(y[y.index("WO,WD,WL="):y.index("m=M('yard_tower')")]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','doorkit.glb')
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
import fast_simplification as fs
R=np.random.default_rng(12);DK=hx(0x5a3f2a);ST=hx(0x9a9486)
def lump(name,f,box,g,n,col):
    X,Y,Z=[np.arange(a,b,g) for a,b in box];A,B,C=np.meshgrid(X,Y,Z,indexing='ij');S=f(A,B,C).astype('f4');S[[0,-1]]=2;S[:,[0,-1]]=2;S[:,:,[0,-1]]=2
    V_,F,_,_=marching_cubes(S,0,spacing=(g,g,g));V_+=[X[0],Y[0],Z[0]];V_,F=fs.simplify(V_.astype('f4'),F.astype('i4'),target_reduction=1-n/len(F),agg=4);m=M(name)
    e=.05;s=lambda p:f(p[:,0],p[:,1],p[:,2])
    for t in F:
        a,b,c=V_[t].astype(float);N=np.cross(b-a,c-a);N/=np.linalg.norm(N)+1e-9;cc=(a+b+c)/3;pr=np.array([cc+N*e,cc-N*e])
        o=cc-N if np.ravel(s(pr))[0]>np.ravel(s(pr))[1] else cc+N;N=N if np.ravel(s(pr))[0]>np.ravel(s(pr))[1] else -N;m.tri(a,b,c,col(cc,N)*R.uniform(.92,1.08),o)
sm=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1));wv=lambda x,y,z:.20*np.sin(x*1.3+y*.9)+.18*np.sin(y*1.7+z*1.1+1)+.12*np.sin(z*2.3-x*1.9)
def hill(x,y,z):
    d=(np.sqrt((x/4.6)**2+(np.maximum(y,-9)/4.3)**2+((z+2.6)/3.9)**2)-1)*3.6+wv(x,y,z)
    for a,b,c,r in((-2.7,.4,.5,1.25),(2.8,.3,.6,1.35),(-3.7,.1,-.2,1.2),(3.6,.6,-.5,1.3),(-1.5,3.5,.1,1.0),(1.3,3.7,0,1.15),(2.2,-.1,1.6,.7),(-2.4,-.1,1.7,.65)):d=sm(d,np.sqrt((x-a)**2+(y-b)**2+(z-c)**2)-r+wv(x*2,y*2,z*2)*.4,.35)
    t=np.sqrt((x/1.0)**2+((y-1.05)*.78)**2)-1.62+wv(x*1.4,y,z)*.35;return np.maximum(-sm(-d,np.maximum(t,-(z+3.3)),.3),-y-.9)
def hc(p,n):
    ins=np.clip((.9-p[2])/3.2,0,1) if np.hypot(p[0],(p[1]-1.05)*.78)<2.15 and p[2]<1.6 else 0;c=hx(0x8d877c)*(1+.10*np.sin(p[1]*3+p[0]))
    if n[1]>.55 and not ins:c=c*.25+hx(0x6f8a3c)*.75
    elif n[1]>.2 and not ins:c=c*.6+hx(0x7a8a4a)*.4
    return c*(1-ins)**2.2*.95+.004
lump('cv_mouth',hill,((-6,6),(-1.2,5.6),(-6,3.6)),.22,1500,hc)
def root(x,y,z):
    d=(np.sqrt((x/2.5)**2+(np.maximum(y,-9)/3.0)**2+((z+1.6)/2.2)**2)-1)*2+wv(x*1.5,y*1.5,z*1.5)*.5
    for s in(-1,1):
        for a,b in((1.25,.95),(1.9,1.25)):
            t=np.clip(y/3.2,0,1);cx=s*(a*(1-t*t*.95)+.05);cz=b-1.0+(1-t)*.55;d=sm(d,np.sqrt((x-cx)**2+(z-cz)**2)*.85-(.34+.22*(1-t)),.3)
    t=np.sqrt((x/.98)**2+((y-.85)*.75)**2)-1.12;return np.maximum(-sm(-d,np.maximum(t,-(z+2.6)),.2),-y-.8)
def rc(p,n):
    ins=np.clip((.6-p[2])/1.9,0,1) if np.hypot(p[0],(p[1]-.85)*.75)<1.5 and p[2]<1.0 else 0;c=hx(0x8a4f34)*(1+.14*np.sin(p[0]*7+p[1]*1.5));c=c*.7+hx(0x6f8a3c)*.3 if n[1]>.7 else c;return c*(1-ins)**2.2+.004
lump('cv_root',root,((-3.4,3.4),(-1,4),(-4,2.4)),.15,900,rc)
m=M('cv_hatch')
for i in range(11):a=i/11*6.283;m.blob(V(np.cos(a)*1.0,.12,np.sin(a)*1.0),V(.34,.26,.30),ST*R.uniform(.8,1.08),7,top=hx(0x7a8a42) if i%3==0 else None,jit=.16,rows=4)
for i in range(12):a,b=i/12*6.283,(i+1)/12*6.283;m.tri(V(0,.16,0),V(np.cos(b)*.9,.16,np.sin(b)*.9),V(np.cos(a)*.9,.16,np.sin(a)*.9),V(.012,.011,.013),V(0,-3,0))
for s in(-1,1):m.tube([V(s*.27,.0,-.5),V(s*.27,1.35,-.62)],[.05,.045],WD,6,cap=WL)
for h_ in(.35,.68,1.0,1.28):m.tube([V(-.3,h_,-.53-h_*.06),V(.3,h_,-.53-h_*.06)],[.032,.032],WO,5,cap=WL)
m=M('cv_ladder')
for s in(-1,1):m.tube([V(s*.3,-.1,.0),V(s*.29,2.8,.05),V(s*.28,5.8,0)],[.06,.055,.05],WD,6,cap=WL,jit=.05)
for i in range(16):m.tube([V(-.33,.3+i*.35,.02),V(.33,.3+i*.35+R.uniform(-.02,.02),.02)],[.036,.036],WO,5,cap=WL)
def ht(x,y,z):
    d=99.
    for a,b,c,r in((-.62,.55,0,1.02),(.60,.62,.05,1.0),(0,-.05,.05,1.05),(0,-.75,.1,.78),(.05,-1.35,.12,.42),(-.15,1.35,-.1,.42),(.35,1.45,.05,.36)):d=sm(d,np.sqrt((x-a)**2+((y-b)*.92)**2+((z-c)*1.1)**2)-r,.45)
    return d+wv(x*2.2,y*2.2,z*2.2)*.22
def hcol(p,n):k=np.clip(.5+.5*np.sin(p[0]*4.1+2.2*np.sin(p[1]*2.7))*np.sin(p[1]*3.7+p[2]*3),0,1)**2.2;return np.array([1.,.20,.08])*(.62+.38*max(0,n[1]*.5+.5))*(1-k*.0)+np.array([.0,.26,.03])*k
lump('cv_heart',ht,((-2.2,2.2),(-2.3,2.3),(-1.8,1.8)),.12,900,hcol)
m=M('cv_veins')
for i in range(9):
    a=i/9*6.283+.2;P=[V(np.cos(a)*.55,2.0,np.sin(a)*.55)]
    for k,(r,h_) in enumerate(((1.0,1.0),(1.5,.35),(2.4,.06),(3.6,-.5),(5.0,-.72),(6.6,-.76))):b=a+np.sin(i*2.1+k*1.3)*.16;P.append(V(np.cos(b)*r,h_,np.sin(b)*r))
    m.tube(P,[.30,.26,.22,.17,.13,.09,.04],np.array([1.,.34,.14]),6)
m=M('cv_drop')
for i in range(10):
    for j in range(5):
        r0,r1=j/5,(j+1)/5;a,b=i/10*6.283,(i+1)/10*6.283;q=lambda r,t:V(np.cos(t)*r*2.4,1.7+np.sin(t)*r*2.6,0);c=lambda r:np.array([.80,.93,1.])*(1-r*r*.75);m.tri(q(r0,a),q(r1,a),q(r1,b),c((r0+r1)/2),V(0,1.7,-3));m.tri(q(r0,a),q(r1,b),q(r0,b),c((r0+r1)/2),V(0,1.7,-3))
exec(TAIL)
