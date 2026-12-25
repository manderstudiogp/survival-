"""Dec 24: forest floor pieces in folded paper -> mosskit.glb (vertex colours, light and dark only: the game tints them with the ground under them). python3 -I mosskit.py <out dir>
leaf_* raised leaves like the ground picture's, clover_* , moss_* cushions, blade_* short grass, twig_* sticks (own brown), sprig_* little ferns"""
import sys,json,numpy as np
r=np.random.default_rng(3);K={}
def new(n):K[n]=dict(P=[],C=[],N=[]);return K[n]
def tri(k,a,b,c,col,up=.6):
    a,b,c=map(np.asarray,(a,b,c));n=np.cross(b-a,c-a);l=np.linalg.norm(n)
    if l<1e-12:return
    n=n/l
    if n[1]<0:b,c=c,b;n=-n
    n=n*(1-up)+np.array([0,1,0])*up;n/=np.linalg.norm(n);k['P']+=[a,b,c];k['N']+=[n]*3;k['C']+=[tuple(np.clip(np.array(col,float),0,1.0))]*3
def leaf(k,p,a,L,w,tilt,fold,s,tint=(1,1,1)):
    u=np.array([np.cos(a)*np.cos(tilt),np.sin(tilt),np.sin(a)*np.cos(tilt)]);v=np.array([-np.sin(a),0,np.cos(a)]);p=np.array(p,float);m=p+u*L*.5;t=np.array(tint)*s;e=p+u*L+np.array([0,-.01,0])
    l=m+v*w+np.array([0,fold,0]);q=m-v*w+np.array([0,fold,0]);c=m-np.array([0,fold*.25,0])
    tri(k,p,l,c,t);tri(k,l,e,c,t*.96);tri(k,p,c,q,t*.8);tri(k,q,c,e,t*.76)
for v in range(4):
    k=new(f'leaf_{v}')
    for i in range(11):
        d=.34*np.sqrt(r.random());b=r.uniform(0,6.28);leaf(k,(d*np.cos(b),.012+.045*r.random()*(1-d),d*np.sin(b)),r.uniform(0,6.28),r.uniform(.11,.19),r.uniform(.034,.056),r.uniform(-.1,.8),r.uniform(.008,.034),r.uniform(.62,1))
for v in range(2):
    k=new(f'clover_{v}')
    for i in range(8):
        d=.26*np.sqrt(r.random());b=r.uniform(0,6.28);x,z=d*np.cos(b),d*np.sin(b);h=r.uniform(.06,.16);s=r.uniform(.7,1);a0=r.uniform(0,6.28)
        tri(k,(x-.011,-.01,z),(x+.011,-.01,z),(x+.004,h,z),(.8,.86,.7),.9);tri(k,(x,-.01,z-.011),(x,-.01,z+.011),(x,h,z+.004),(.7,.76,.62),.9)
        for q in range(3):
            a=a0+q*2.094;L=r.uniform(.05,.075);u=np.array([np.cos(a),.12,np.sin(a)]);w=np.array([-np.sin(a),0,np.cos(a)]);o=np.array([x,h,z]);e=o+u*L;l=e+w*L*.55+u*L*.12+[0,.008,0];g=e-w*L*.55+u*L*.12+[0,.008,0];tri(k,o,l,e,(s*.92,s,s*.85));tri(k,o,e,g,(s*.76,s*.86,s*.7))
for v in range(3):
    k=new(f'moss_{v}');R=(.2,.28,.16)[v];H=(.1,.14,.11)[v];n=9;rings=[(1,.0),(.72,.62),(.38,.93)];G=[]
    for f,h in rings:G.append([np.array([R*f*np.cos(a)*(1+.16*r.uniform(-1,1)),H*h*(1+.22*r.uniform(-1,1))-(.015 if h==0 else 0),R*f*np.sin(a)*(1+.16*r.uniform(-1,1))]) for a in np.linspace(0,6.283,n,endpoint=False)+r.random()])
    top=np.array([0,H*1.04,0])
    for j in range(2):
        for i in range(n):
            a,b,c,d=G[j][i],G[j][(i+1)%n],G[j+1][i],G[j+1][(i+1)%n];s=(.5,.74)[j];tri(k,a,b,c,[s*r.uniform(.88,1.1)]*3,.35);tri(k,b,d,c,[s*r.uniform(.95,1.2)]*3,.35)
    for i in range(n):tri(k,G[2][i],G[2][(i+1)%n],top,[r.uniform(.82,1)]*3,.35)
    for i in range(9):
        a=r.uniform(0,6.28);d=R*r.uniform(.1,.8);y=H*(1-(d/R)**2)*.95;p=np.array([d*np.cos(a),y,d*np.sin(a)]);w=.007;tri(k,p+[w,0,0],p-[w,0,0],p+[r.uniform(-.01,.01),r.uniform(.025,.05),r.uniform(-.01,.01)],(1,1,.86),.8)
for v in range(3):
    k=new(f'blade_{v}')
    for i in range(11):
        d=.1*np.sqrt(r.random());b=r.uniform(0,6.28);x,z=d*np.cos(b),d*np.sin(b);h=r.uniform(.13,.3);a=r.uniform(0,6.28);w=r.uniform(.011,.019);o=r.uniform(.02,.09);u=np.array([np.cos(a),0,np.sin(a)]);q=np.array([-u[2],0,u[0]]);p=np.array([x,0,z]);m=p+u*o*.35+[0,h*.6,0];e=p+u*o+[0,h,0];s=r.uniform(.72,1)
        tri(k,p-q*w,p+q*w,m+q*w*.8,(s*.62,)*3,.85);tri(k,p-q*w,m+q*w*.8,m-q*w*.8,(s*.68,)*3,.85);tri(k,m-q*w*.8,m+q*w*.8,e,(s,)*3,.85)
def stick(k,a,b,w,c):
    a,b=np.array(a,float),np.array(b,float);u=b-a;u/=np.linalg.norm(u);v=np.cross(u,[0,1,0]);v/=np.linalg.norm(v);t=np.array([0,w*1.3,0])
    tri(k,a+v*w,b+v*w*.6,b+t*.7,np.array(c)*.8,.2);tri(k,a+v*w,b+t*.7,a+t,np.array(c)*.86,.2);tri(k,a-v*w,a+t,b+t*.7,np.array(c)*1.06,.2);tri(k,a-v*w,b+t*.7,b-v*w*.6,c,.2)
for v in range(3):
    k=new(f'twig_{v}');c=[(.46,.33,.24),(.52,.40,.30),(.38,.29,.23)][v];L=(.24,.18,.13)[v];stick(k,(-L,.004,0),(L*.15,.012,.02),.011,c);stick(k,(L*.15,.012,.02),(L,.006,-.03),.009,c);stick(k,(0,.012,.018),(L*.35,.03,.12),.006,c)
    if v<2:stick(k,(-L*.4,.01,.005),(-L*.1,.022,-.09),.006,c)
for v in range(2):
    k=new(f'sprig_{v}')
    for f in range(5):
        a=f*1.257+r.uniform(-.2,.2);u=np.array([np.cos(a),0,np.sin(a)]);q=np.array([-u[2],0,u[0]]);L=r.uniform(.13,.2);pr=np.zeros(3)
        for i in range(1,6):
            t=i/5;p=u*L*t+np.array([0,.11*np.sin(t*2.3),0]);w=.034*(1.15-t);s=.72+.28*t;tri(k,pr,pr+q*w+u*.012+[0,-.006,0],p,(s*.95,s,s*.9),.7);tri(k,pr,p,pr-q*w+u*.012+[0,-.006,0],(s*.76,s*.82,s*.72),.7);pr=p
g=b'';bv=[];ac=[];ms=[]
for n,k in K.items():
    A=[]
    for a,ty in((np.array(k['P'],np.float32),'VEC3'),(np.array(k['N'],np.float32),'VEC3'),(np.array(k['C'],np.float32),'VEC3')):bv.append(dict(buffer=0,byteOffset=len(g),byteLength=a.nbytes,target=34962));ac.append(dict(bufferView=len(bv)-1,componentType=5126,count=len(a),type=ty,**(dict(min=a.min(0).tolist(),max=a.max(0).tolist()) if not A else {})));A.append(len(ac)-1);g+=a.tobytes()
    ms.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=A[0],NORMAL=A[1],COLOR_0=A[2]))]));print(n,len(k['P'])//3,end=' ')
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(mesh=i,name=m['name']) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(g))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);open(sys.argv[1]+'/mosskit.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(g)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(g).to_bytes(4,'little')+b'BIN\0'+g)
