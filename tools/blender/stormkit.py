"""Dec 26 j: stormkit.glb: what a storm throws about. python3 -I stormkit.py <out dir>   bough_0..2 (broken boughs lying along x, leaves on), tuft (a ball of leaves and twigs that rolls along)"""
import sys,json,numpy as np
src=open(__file__.replace('stormkit','naturekit')).read();y=open(__file__.replace('stormkit','yardkit')).read()
exec(src.split("# fallen giants")[0]);exec(y[y.index("WO,WD,WL="):y.index("m=M('yard_tower')")]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','stormkit.glb')
R=np.random.default_rng(11);BK=hx(0x6b4a35);IN=hx(0xe2b985)
def leaf(m,p,d,s,c):
    d=d/np.linalg.norm(d);u=np.cross(d,V(0,1,0));n=np.linalg.norm(u);u=u/n if n>1e-3 else V(1,0,0);a=p;t=p+d*s;l=p+d*s*.5+u*s*.3+V(0,.05*s,0);r=p+d*s*.5-u*s*.3+V(0,.05*s,0);far=V(0,9,0)
    for f in(p-far,p+far):m.tri(a,l,t,c,f);m.tri(a,t,r,c*.88,f)
def bough(name,L,cols,seed):
    g=np.random.default_rng(seed);m=M(name);P=[V(-L*.5+L*i/5,.16+.05*g.normal(),.10*g.normal()) for i in range(6)];rr=np.linspace(.13,.03,6)
    m.tube(P,list(rr),BK,7,cap=IN,jit=.1)
    for k in range(4):
        a=k/4*6.28;m.tube([P[0]+V(-.02,.06*np.cos(a),.06*np.sin(a)),P[0]+V(-.14-.1*g.random(),.09*np.cos(a),.09*np.sin(a))],[.03,.004],IN,4)
    for i in range(1,6):
        for s in(-1,1):
            q=P[i];d=V(.5+.3*g.random(),.25*g.random()+.05,s*(.7+.3*g.random()));l=(.75-.09*i)*(.8+.4*g.random());e=q+d*l;m.tube([q,q+d*l*.5+V(0,.05,0),e],[.035,.024,.01],BK,5)
            for j in range(7):
                t=.35+.65*g.random();dd=d+g.normal(size=3)*.55;leaf(m,q+d*l*t,dd,.2+.13*g.random(),hx(cols[g.integers(len(cols))])*g.uniform(.85,1.1))
bough('bough_0',2.6,(0xb8461f,0xd87a2a,0xc65a24),3);bough('bough_1',2.1,(0x5f7a3c,0x79914a,0x8a9a4e),5);bough('bough_2',1.7,(0xd8a03a,0xe0b650,0xc4822c),8)
m=M('tuft')
for i in range(12):
    a=R.normal(size=3);a/=np.linalg.norm(a);b=R.normal(size=3);b/=np.linalg.norm(b);m.tube([a*.24,(a+b)*.16,b*.24],[.008,.012,.006],BK,4)
for i in range(34):
    a=R.normal(size=3);a/=np.linalg.norm(a);leaf(m,a*.15,a+R.normal(size=3)*.7,.13+.06*R.random(),hx((0xb8461f,0xd8a03a,0xc65a24,0x9a7a3a)[R.integers(4)])*R.uniform(.85,1.1))
exec(TAIL)
