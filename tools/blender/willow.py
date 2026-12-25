"""Dec 24: a folded-paper weeping willow -> willowkit.glb (vertex colours, flat faces). COLOR alpha-free; uv.x = how much a point sways (0 trunk .. 1 strand tips). python3 -I willow.py <out dir>"""
import sys,json,numpy as np
r=np.random.default_rng(11);P=[];C=[];S=[]
def tri(a,b,c,col,s):P.extend([a,b,c]);C.extend([col]*3);S.extend(s)
def tube(pts,rad,n,col,sw):
    pts=np.array(pts,float);R=[]
    for i,p in enumerate(pts):
        t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,[0,0,1.] if abs(t[2])<.9 else [1.,0,0]);u/=np.linalg.norm(u);v=np.cross(t,u);R.append([p+rad[i]*(np.cos(a)*u+np.sin(a)*v) for a in np.linspace(0,2*np.pi,n,endpoint=False)+i*.35])
    for i in range(len(pts)-1):
        for k in range(n):
            a,b,c,d=R[i][k],R[i][(k+1)%n],R[i+1][k],R[i+1][(k+1)%n];f=.82+.34*r.random();q=tuple(np.array(col)*f);tri(a,b,c,q,[sw[i],sw[i],sw[i+1]]);f=.82+.34*r.random();q=tuple(np.array(col)*f);tri(b,d,c,q,[sw[i],sw[i+1],sw[i+1]])
BK=(.40,.31,.24);LF=[(.72,.80,.34),(.86,.84,.38),(.60,.72,.32),(.95,.82,.36),(.80,.76,.32)]
T=[np.array(p) for p in((0,-.4,0),(.06,.5,.03),(.22,1.3,.02),(.3,2.1,-.1),(.22,2.8,-.16))]
tube(T,[.52,.38,.3,.27,.24],8,BK,[0]*5)
for a in np.linspace(0,6.28,6,endpoint=False):tube([(.25*np.cos(a),.25,.25*np.sin(a)),(.6*np.cos(a+.1),.05,.6*np.sin(a+.1)),(1.05*np.cos(a+.2),-.3,1.05*np.sin(a+.2))],[.17,.11,.04],5,BK,[0]*3)
nb=19;BR=[]
for b in range(nb):
    a=b/nb*6.283*2.0+r.uniform(-.15,.15);up=1.5+r.uniform(-.2,.7)+(b%2)*.75;out=(2.5 if b%2==0 else 1.5)+r.uniform(-.25,.35);d=np.array([np.cos(a),0,np.sin(a)]);s0=T[4 if b%3 else 3]
    br=[s0+d*out*f+np.array([0,up*np.sin(f*2.55),0]) for f in np.linspace(0,1,7)];tube(br,np.linspace(.12,.025,7),5,BK,np.linspace(0,.15,7))
    BR.append(br)
    for k in range(17):
        f=.16+.84*(k+r.random())/17;i=min(5,int(f*6));p=br[i]+(br[i+1]-br[i])*(f*6-i);p=p+np.array([r.uniform(-.3,.3),0,r.uniform(-.3,.3)])*.8;L=min(p[1]-r.uniform(.35,1.5),r.uniform(1.8,3.9));n=max(5,int(L/.30));dr=d*r.uniform(.05,.35);col=np.array(LF[r.integers(5)])
        q=p.copy();
        for m in range(n):
            t=m/n;q2=q+np.array([0,-L/n,0])+dr*(1-t)*.12+r.normal(0,.02,3);w=.12*(1-.35*t);ang=r.uniform(0,6.28);u=np.array([np.cos(ang),0,np.sin(ang)]);v=np.array([-u[2],0,u[0]]);sw=.25+.75*t;c=np.clip(col*(.8+.35*r.random()),0,1);mid=(q+q2)/2
            tip=q2+np.array([0,-.09,0]);tri(q,mid+u*w+v*.03,tip,tuple(c),[sw]*3);tri(q,tip,mid-u*w+v*.03,tuple(np.clip(c*.86,0,1)),[sw]*3);q=q2
# tufts along the tops of the branches, so no bare wood shows from above
rr=np.random.default_rng(5)
for br in BR:
    for m in range(34):
        f=rr.uniform(.12,1);i=min(5,int(f*6));p=br[i]+(br[i+1]-br[i])*(f*6-i)+rr.normal(0,.13,3)+np.array([0,.07,0]);a=rr.uniform(0,6.28);u=np.array([np.cos(a),0,np.sin(a)]);v=np.array([-u[2],0,u[0]]);L=rr.uniform(.22,.42);w=L*.34;c=np.clip(np.array(LF[rr.integers(5)])*rr.uniform(.85,1.1),0,1);e=p+u*L+np.array([0,-L*.75,0]);mid=p+u*L*.45+np.array([0,.05,0])
        tri(p,mid+v*w,e,tuple(c),[.3]*3);tri(p,e,mid-v*w,tuple(np.clip(c*.86,0,1)),[.3]*3)
P=np.array(P,np.float32);C=np.clip(np.array(C),0,1).astype(np.float32);S=np.c_[np.array(S),np.zeros(len(S))].astype(np.float32);t=P.reshape(-1,3,3);N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];N=np.repeat(N,3,0)
# leaves are lit like a round crown so the tree reads as one mass
cr=P-np.array([.2,2.6,-.1]);cr/=np.maximum(np.linalg.norm(cr,axis=1),1e-6)[:,None];k=S[:,0]>.2;N[k]=N[k]*.35+cr[k]*.65;N[k]/=np.linalg.norm(N[k],axis=1)[:,None]
g=b'';bv=[];ac=[]
for a,ty in((P,'VEC3'),(N.astype(np.float32),'VEC3'),(C,'VEC3'),(S,'VEC2')):bv.append(dict(buffer=0,byteOffset=len(g),byteLength=a.nbytes,target=34962));ac.append(dict(bufferView=len(bv)-1,componentType=5126,count=len(a),type=ty,**(dict(min=a.min(0).tolist(),max=a.max(0).tolist()) if a is P else {})));g+=a.tobytes()
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='willow')],meshes=[dict(name='willow',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,COLOR_0=2,TEXCOORD_0=3))])],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(g))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);open(sys.argv[1]+'/willowkit.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(g)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(g).to_bytes(4,'little')+b'BIN\0'+g);print(len(P)//3,'tris',P.min(0),P.max(0))
