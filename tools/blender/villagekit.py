"""Dec 25 l: villagekit.glb: Watcher village (root house, toadstool house, stump house, plank-and-rope bridge, lantern string, pot, table, sign, lamp), 8 stop-motion flame frames, 6 splash frames.
python3 -I villagekit.py <models dir>. Colours with r>=.985,b<.4,g>.7 or b>=.985,r<.6 shine at night."""
src=open(__file__.replace('villagekit','naturekit')).read();exec(src.split("# fallen giants")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','villagekit.glb')
WN=np.array([.99,.715,.24]);CY=np.array([.45,.95,1.]);MS=[hx(c) for c in(0x7f9147,0x6c8440,0x93a352)];pk=lambda L:L[R.integers(len(L))];LG=hx(0x9c7448);RD=hx(0xc63f2f);CRM=hx(0xf0e2c2);ROPE=hx(0xc2a878);ST=hx(0x8d8a80)
def ringq(m,c,r0,r1,z,col,n=10,a0=0,a1=6.2832,out=V(0,0,-9)):
    for k in range(n):
        a,b=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n;f=lambda a,r:V(c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,z);m.quad(f(a,r0),f(b,r0),f(b,r1),f(a,r1),np.asarray(col)*R.uniform(.9,1.08),V(c[0],c[1],z)+out)
def door(m,x,y,z,r,col=0x7a4a28,ry=0):
    """round door facing +z at (x,y,z), r = radius"""
    n0=len(m.P);c=(0,0)
    for k in range(10):a,b=k*.62832,(k+1)*.62832;m.tri(V(0,0,.05),V(np.cos(a)*r,np.sin(a)*r,.02),V(np.cos(b)*r,np.sin(b)*r,.02),hx(col)*(1.08 if k%2 else .92),V(0,0,-9))
    ringq(m,c,r,r*1.22,.05,LG,12)
    for k in range(12):a,b=k*.5236,(k+1)*.5236;f=lambda a,z:V(np.cos(a)*r*1.22,np.sin(a)*r*1.22,z);m.quad(f(a,.05),f(b,.05),f(b,-.25),f(a,-.25),LG*.8,V(0,0,-.1))
    m.blob(V(r*.55,-.02,.075),r*.09,hx(0xe6b64a),5,rows=3,jit=0);ringq(m,(0,r*.32),0,r*.26,.062,WN,8);ringq(m,(0,r*.32),r*.26,r*.33,.066,DARK,8)
    _place(m,n0,x,y,z,ry)
def window(m,x,y,z,r,ry=0,col=WN):
    n0=len(m.P);
    for k in range(8):a,b=k*.7854,(k+1)*.7854;m.tri(V(0,0,.02),V(np.cos(a)*r,np.sin(a)*r,.02),V(np.cos(b)*r,np.sin(b)*r,.02),col,V(0,0,-9))
    ringq(m,(0,0),r,r*1.3,.04,LG,8);m.quad(V(-r,-.012,.035),V(r,-.012,.035),V(r,.012,.035),V(-r,.012,.035),DARK,V(0,0,-9));m.quad(V(-.012,-r,.035),V(.012,-r,.035),V(.012,r,.035),V(-.012,r,.035),DARK,V(0,0,-9))
    _place(m,n0,x,y,z,ry)
def _place(m,n0,x,y,z,ry):
    c,s=np.cos(ry),np.sin(ry)
    for i in range(n0,len(m.P)):p=m.P[i];m.P[i]=V(p[0]*c+p[2]*s+x,p[1]+y,-p[0]*s+p[2]*c+z);q=m.N[i];m.N[i]=V(q[0]*c+q[2]*s,q[1],-q[0]*s+q[2]*c)
def lantern(m,p,s=1,cy=False):
    p=np.asarray(p,float);m.tube([p+V(0,.05*s,0),p+V(0,.0,0)],[.02*s,.07*s],DARK,6,jit=0);m.tube([p,p-V(0,.14*s,0)],[.055*s,.06*s],CY if cy else WN,6,jit=0);m.tube([p-V(0,.14*s,0),p-V(0,.17*s,0)],[.07*s,.05*s],DARK,6,jit=0)
def steps(m,z0,n=3,w=.3):
    for i in range(n):m.blob(V(R.uniform(-.05,.05),.03,z0+i*.32),V(w*R.uniform(.8,1),.05,.13),ST*R.uniform(.85,1.1),7,rows=3,jit=.1)
def tufts(m,r,n):
    for _ in range(n):
        a=R.uniform(0,6.28);p=V(np.cos(a)*r*R.uniform(.9,1.15),0,np.sin(a)*r*R.uniform(.9,1.15))
        for k in range(4):b=k*1.57+a;d=V(np.cos(b),0,np.sin(b));m.tri(p-V(-d[2],0,d[0])*.03,p+V(-d[2],0,d[0])*.03,p+V(0,R.uniform(.16,.28),0)+d*.08,pk(MS)*R.uniform(.95,1.15),p-d)
# root house: a mossy mound held by old roots
m=M('vil_root');m.blob(V(0,.35,0),V(1.15,1.0,1.0),hx(0x6d5743),12,top=MS[0],rows=7,jit=.09,tw=.2)
for k in range(9):
    a=k*.698+.35
    if abs(((a-1.571+3.1416)%6.2832)-3.1416)<.5:continue
    m.tube([V(np.cos(a)*.35,1.28,np.sin(a)*.3),V(np.cos(a)*.95,.85+.1*np.sin(k*3),np.sin(a)*.85),V(np.cos(a)*1.25,.3,np.sin(a)*1.1),V(np.cos(a)*1.6,-.08,np.sin(a)*1.45)],[.13,.12,.1,.05],BARK,6,moss=.5,jit=.1)
for s in(-1,1):m.tube([V(s*.12,1.2,.62),V(s*.62,.98,.86),V(s*.62,.45,1.02),V(s*.8,-.06,1.2)],[.09,.11,.1,.06],BARK*1.05,6,moss=.4,jit=.08)
door(m,0,.42,.97,.4);window(m,-.88,.62,.62,.13,-.85);window(m,.88,.62,.62,.13,.85);m.tube([V(-.35,1.2,-.3),V(-.38,1.6,-.32),V(-.3,1.8,-.34)],[.1,.09,.07],BARK,6,cap=DARK);lantern(m,V(.5,.98,1.08),1);steps(m,1.3);tufts(m,1.35,8)
for k in range(3):m.shroom(V(-.95+.18*k,.0,1.05+.06*k),.16+.05*k,0xc63f2f)
# toadstool house
m=M('vil_shroom');m.tube([V(0,-.1,0),V(0,.3,0),V(.02,.8,0),V(.04,1.25,0)],[.62,.6,.5,.44],CRM,12,jit=.04);n=14;c=V(.05,1.2,0);rows=[(1.18,-.10),(1.3,.05),(1.12,.42),(.72,.74),(.28,.9)];G=[[c+V(np.cos(k*6.2832/n)*r*R.uniform(.97,1.03),y+R.uniform(-.02,.02),np.sin(k*6.2832/n)*r*R.uniform(.97,1.03)) for k in range(n)] for r,y in rows]
for i in range(4):
    for k in range(n):m.quad(G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k],RD*R.uniform(.88,1.12),c)
for k in range(n):m.tri(G[4][k],G[4][(k+1)%n],c+V(0,.96,0),RD*1.05,c);a=k*6.2832/n;b=(k+1)*6.2832/n;m.quad(G[0][k],G[0][(k+1)%n],c+V(np.cos(b)*.42,.02,np.sin(b)*.42),c+V(np.cos(a)*.42,.02,np.sin(a)*.42),CRM*(.9 if k%2 else .74),c+V(0,5,0))
for a,h,r in((.5,.3,.17),(1.7,.52,.13),(2.7,.25,.16),(3.9,.5,.15),(5.0,.28,.18),(1.15,.15,.1),(5.8,.62,.11),(4.5,.75,.09)):
    rr=np.interp(h,[-.1,.05,.42,.74,.9],[1.18,1.3,1.12,.72,.28]);p=c+V(np.cos(a)*rr,h,np.sin(a)*rr);m.blob(p,V(r,r*.7,r),CRM,7,rows=4,jit=.05)
door(m,0,.42,.6,.33,0x4f7d8b);window(m,.44,.85,.36,.1,.9);window(m,-.44,.85,.36,.1,-.9);m.tube([V(.6,1.7,-.3),V(.64,2.05,-.32)],[.09,.08],ST,6,cap=DARK);lantern(m,V(-.62,1.08,.72),1);steps(m,.95);tufts(m,.85,7)
# stump house with a leaf roof
m=M('vil_stump');m.tube([V(0,-.1,0),V(0,.35,0),V(.03,1.0,0),V(.02,1.75,0)],[.82,.66,.6,.63],BARK,13,moss=.75,jit=.08)
for k in range(8):a=k*.785+.4;(abs(a-1.571)>.45) and m.tube([V(np.cos(a)*.55,.35,np.sin(a)*.55),V(np.cos(a)*.95,.1,np.sin(a)*.95),V(np.cos(a)*1.2,-.08,np.sin(a)*1.2)],[.16,.12,.05],BARK*.9,6,moss=.3)
for i,(y,L,nn) in enumerate(((1.7,1.05,11),(1.95,.85,9),(2.2,.62,7))):
    for k in range(nn):a=k*6.2832/nn+i*.3;m.leaf(V(0,y+.28,0),a,L,.26,-.32,hx([0xd9822b,0xc65a28,0xe0a63a][(k+i)%3])*R.uniform(.92,1.08),.35)
m.tube([V(0,2.4,0),V(.03,2.75,0),V(.12,2.95,0)],[.05,.04,.02],BARK,5);door(m,0,.4,.66,.34,0x6b7d3a);window(m,0,1.25,.6,.14,0);window(m,.6,1.0,.1,.11,1.45,CY);window(m,-.6,1.2,.1,.11,-1.45)
lantern(m,V(.45,.95,.82),1);steps(m,1.0);tufts(m,1.0,6)
# bridge between two look-out platforms
m=M('vil_bridge');W_=2.6
for s in(-1,1):
    for z in(-.32,.32):m.tube([V(s*W_,-.3,z),V(s*W_,1.5,z),V(s*W_,2.25,z)],[.08,.07,.06],BARK,6)
    m.box(V(s*(W_+.02),1.5,0),V(.42,.04,.46),LG,jit=.03);m.quad(V(s*W_-.5,2.2,-.55),V(s*W_+.5,2.2,-.55),V(s*W_+.42,2.62,0),V(s*W_-.42,2.62,0),MS[1],V(s*W_,0,0));m.quad(V(s*W_-.5,2.2,.55),V(s*W_+.5,2.2,.55),V(s*W_+.42,2.62,0),V(s*W_-.42,2.62,0),MS[0],V(s*W_,0,0));lantern(m,V(s*W_,2.12,0),1.1,s<0)
    for k in range(7):m.box(V(s*(W_+.5),.12+k*.21,0),V(.02,.018,.17),LG*R.uniform(.85,1.1))
    for z in(-.18,.18):m.tube([V(s*(W_+.5),-.1,z),V(s*(W_+.5),1.6,z)],[.022,.02],LG,4)
sag=lambda x:1.5-.42*(1-(x/2.2)**2)
for k in range(17):x=-2.16+k*.27;m.box(V(x,sag(x),0),V(.1,.018,.3),LG*R.uniform(.8,1.12),tilt=.38*x/2.2)
for z in(-.31,.31):
    xs=np.linspace(-2.6,2.6,11);m.tube([V(x,sag(np.clip(x,-2.2,2.2))+.62,z) for x in xs],[.018]*11,ROPE,4,jit=0)
    for k in range(9):x=-2.1+k*.525;m.tube([V(x,sag(x),z),V(x,sag(x)+.62,z)],[.01,.01],ROPE,3,jit=0)
# lantern string between two crooked poles
m=M('vil_lights')
for s in(-1,1):m.tube([V(s*1.7,-.2,0),V(s*1.74,1.0,.04),V(s*1.62,1.9,0)],[.06,.05,.035],BARK,6)
xs=np.linspace(-1.62,1.62,13);y=lambda x:1.88-.38*(1-(x/1.62)**2);m.tube([V(x,y(x),0) for x in xs],[.01]*13,ROPE,3,jit=0)
for k in range(6):x=-1.3+k*.52;lantern(m,V(x,y(x)-.07,0),.72,k%3==1)
for k in range(7):x=-1.5+k*.5;m.leaf(V(x,y(x),0),1.57,.16,.06,-1.2,hx([0xd9822b,0x7f9147,0xc63f2f][k%3]))
# cooking pot, table, sign, lamp
m=M('vil_pot')
for k in range(9):a=k*.698;m.blob(V(np.cos(a)*.42,.05,np.sin(a)*.42),V(.12,.1,.1),ST*R.uniform(.8,1.1),6,rows=3)
for k in range(5):a=k*1.257;m.tube([V(np.cos(a)*.3,.03,np.sin(a)*.3),V(0,.17,0)],[.04,.03],BARK*.8,5)
m.blob(V(0,.07,0),V(.16,.07,.16),WN,6,rows=3);m.blob(V(0,.5,0),V(.3,.24,.3),hx(0x3b3f45),10,rows=5,jit=.03);ringq(m,(0,0),0,.001,0,DARK,3)
for k in range(9):a,b=k*.698,(k+1)*.698;m.tri(V(0,.72,0),V(np.cos(a)*.21,.7,np.sin(a)*.21),V(np.cos(b)*.21,.7,np.sin(b)*.21),hx(0xb5482e)*R.uniform(.9,1.1),V(0,0,0))
for s in(-1,1):m.tube([V(s*.5,-.1,0),V(s*.47,1.0,0)],[.035,.03],BARK,5)
m.tube([V(-.55,.98,0),V(.55,.98,0)],[.025,.025],BARK,5);m.tube([V(0,.98,0),V(0,.7,0)],[.008,.008],DARK,3,jit=0)
m=M('vil_table');m.blob(V(0,.36,0),V(.55,.05,.42),LG,11,rows=3,jit=.05);m.tube([V(0,-.05,0),V(0,.34,0)],[.2,.13],BARK,8)
for k,(x,z) in enumerate(((-.2,.05),(.12,-.12),(.25,.14))):
    m.tube([V(x,.4,z),V(x,.46,z)],[.05,.08],LG*1.2,7,jit=0)
    for q in range(4):m.blob(V(x+R.uniform(-.04,.04),.48,z+R.uniform(-.04,.04)),.03,[RD,hx(0x5b4a9c),hx(0xe8a02c)][k],5,rows=3)
for k in range(4):a=k*1.57+.6;m.shroom(V(np.cos(a)*.82,-.02,np.sin(a)*.72),.36,[0xc65a28,0xe0a63a][k%2])
m=M('vil_sign');m.tube([V(0,-.2,0),V(.02,.8,0),V(0,1.15,0)],[.06,.05,.04],BARK,6);m.box(V(0,.85,.05),V(.42,.2,.025),LG,tilt=.06);ringq(m,(0,.86),.09,.13,.085,DARK,12);ringq(m,(0,.86),0,.045,.086,CY,8);m.box(V(-.02,1.1,.03),V(.3,.03,.05),MS[0],tilt=.06)
m=M('vil_lamp');m.tube([V(0,-.1,0),V(.03,.45,0),V(0,.85,0)],[.07,.05,.045],CRM,7);n=9
for k in range(n):a,b=k*6.2832/n,(k+1)*6.2832/n;f=lambda a,r,y:V(np.cos(a)*r,y,np.sin(a)*r);m.quad(f(a,.3,.8),f(b,.3,.8),f(b,.2,1.0),f(a,.2,1.0),hx(0x3f9fae)*R.uniform(.9,1.1),V(0,.8,0));m.tri(f(a,.2,1.0),f(b,.2,1.0),V(0,1.08,0),hx(0x58bcc8),V(0,.8,0));m.tri(f(a,.3,.8),f(b,.3,.8),V(0,.84,0),CY,V(0,2,0));(k%3==0) and m.blob(f(a+.3,.26,.9),.035,CY,5,rows=3)
# flames: 8 hand-folded frames shown one after the other, like stop motion
def tongue(m,b,a,h,w,sw,lean,cb,ct,n=5):
    pr=[(0,.55),(.16,1),(.42,.86),(.7,.45),(1,.0)];G=[];d=V(np.cos(a),0,np.sin(a));e=V(-d[2],0,d[0])
    for t,r in pr:c=b+V(0,h*t,0)+d*(lean*t*t*h)+e*(sw*np.sin(t*4.2)*h*.16);G.append([c+w*r*(np.cos(k*6.2832/n+a)*V(1,0,0)+np.sin(k*6.2832/n+a)*V(0,0,1)) for k in range(n)])
    for i in range(4):
        for k in range(n):t=(i+.5)/4;m.quad(G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k],(cb*(1-t)+ct*t)*(1.0 if k%2 else .84),b+V(0,h*(i+.5)/4,0))
for f in range(8):
    m=M(f'fire_{f}');p=f/8*6.2832
    for k in range(7):a=k*.898+.3;s=np.sin(p+k*2.4);tongue(m,V(np.cos(a)*.17,.02,np.sin(a)*.17),a,[.5,.78,.42,.66,.36,.84,.55][k]+.17*s,.082+.01*s,np.sin(p+k*1.9),.06+.14*np.cos(p+k*1.3),V(1,.72,.24),V(.92,.24,.1),4)
    for k in range(4):a=k*1.571+.9;tongue(m,V(np.cos(a)*.07,.03,np.sin(a)*.07),a,.74+.24*np.sin(p+k*1.6+1),.085,np.sin(p+k*2.2+1),.05,V(1,.95,.5),V(1,.48,.15),4)
    for k in range(3):a=k*2.1;tongue(m,V(np.cos(a)*.05,.02,np.sin(a)*.05),a+p*.5,.5+.12*np.sin(p+k*3),.1,np.sin(p+k),0,V(1,1,.95),V(1,.95,.55),5)
    for k in range(3):   # torn-off licks
        t=(f/8+k/3)%1;h=.72+t*.62;s=(1-t)*.075+.01;a=k*2.1+f*.35;q=V(np.cos(a)*(.05+.1*t),h,np.sin(a)*(.05+.1*t));m.tri(q-V(s*.6,0,0),q+V(s*.6,0,0),q+V(.02,s*2.4,.01),V(1,.45,.14),q-V(0,0,1));m.tri(q-V(0,0,s*.6),q+V(0,0,s*.6),q+V(.01,s*2.2,0),V(.95,.34,.12),q-V(1,0,0))
# splash: heaps of folded foam that swell and sink where the fall lands, with drops thrown clear (x across the fall, z downstream), 6 frames
for f in range(6):
    m=M(f'splash_{f}');p=f/6;R=np.random.default_rng(700+f)
    for k in range(20):
        ph=(p+k*.381)%1;g=np.sin(np.pi*ph);x=-2.25+k*.237+.12*np.sin(k*7);z=.1+.24*np.sin(k*2.1)+.7*ph;r=(.10+.17*abs(np.sin(k*3.7)))*(.45+.75*g);m.blob(V(x,r*.25+.10*g,z),V(r*1.25,r*(.8 if ph<.6 else .5),r),hx(0xf1f8f7),6,rows=3,jit=.22,tw=.5)
    for k in range(22):
        ph=(p+k*.618)%1;a=np.sin(k*12.9);q=V(-2.2+4.4*((k*.37)%1)+a*.8*ph,.12+(.3+.75*((k*.73)%1))*4*ph*(1-ph),.25+(.5+abs(a))*ph);s_=.045*(1.2-ph);m.blob(q,V(s_,s_*1.3,s_),hx(0xf6fbfa),4,rows=2,jit=.1)
exec(TAIL)
