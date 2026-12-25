"""Dec 25: yardkit.glb: things to build round camp (keys yard_*). python3 -I yardkit.py <out dir>"""
import sys,json,numpy as np
src=open(__file__.replace('yardkit','naturekit')).read();exec(src.split("# fallen giants")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','yardkit.glb')
WO,WD,WL=hx(0xa57a50),hx(0x7a5638),hx(0xc49a6a);PL=lambda:WO*R.uniform(.82,1.12);RF=hx(0x8f4a34);GLW=V(1,.80,.36);CY=V(.42,.92,1.0)
def post(m,a,b,r=.07,c=None):m.tube([a,b],[r,r*.92],WD if c is None else c,6,cap=WL,jit=.06)
def planks(m,cx,y,cz,w,d,n,ax='x',th=.035):
    for i in range(n):
        t=(i+.5)/n-.5
        if ax=='x':m.box(V(cx+t*w,y,cz),V(w/n*.47,th,d/2*R.uniform(.97,1.02)),PL())
        else:m.box(V(cx,y,cz+t*d),V(w/2*R.uniform(.97,1.02),th,d/n*.47),PL())
def ladder(m,x,z,y0,y1,dz):
    for s in(-1,1):post(m,V(x+s*.24,y0,z+dz),V(x+s*.24,y1+.7,z),.04)
    for i in range(int((y1-y0)/.32)+1):t=(i*.32)/(y1-y0+.7);m.tube([V(x-.25,y0+i*.32,z+dz*(1-t)),V(x+.25,y0+i*.32,z+dz*(1-t))],[.03,.03],WL,5)
def rail(m,x0,z0,x1,z1,y,h=.85):
    a,b=V(x0,y,z0),V(x1,y,z1);n=max(1,int(np.linalg.norm(b-a)/.55))
    for i in range(n+1):p=a+(b-a)*i/n;post(m,p,p+V(0,h,0),.035)
    for q in(.45,1):m.tube([a+V(0,h*q,0),b+V(0,h*q,0)],[.035,.035],WO,5)
def roof(m,cx,y,cz,w,d,h,c,n=5):
    for s in(-1,1):
        for i in range(n):
            a,b=i/n,(i+1)/n;x0,x1=s*w/2*(1-a),s*w/2*(1-b);q=[V(cx+x0,y+h*a,cz-d/2),V(cx+x0,y+h*a,cz+d/2),V(cx+x1,y+h*b+.03,cz+d/2),V(cx+x1,y+h*b+.03,cz-d/2)]
            for k in range(5):u,v=k/5,(k+1)/5;Q=[q[0]*(1-u)+q[1]*u,q[0]*(1-v)+q[1]*v,q[3]*(1-v)+q[2]*v,q[3]*(1-u)+q[2]*u];cc=c*R.uniform(.82,1.12);m.quad(*Q,cc,V(cx,y-3,cz));m.quad(*[p-V(0,.05,0) for p in Q],cc*.6,V(cx,y+9,cz))
    for z in(cz-d/2+.02,cz+d/2-.02):m.tri(V(cx-w/2,y,z),V(cx+w/2,y,z),V(cx,y+h,z),WO*.9,V(cx,y,cz))
m=M('yard_tower');T=3.2
for x in(-1,1):
    for z in(-1,1):post(m,V(x*1.15,-.3,z*1.15),V(x*.98,T+2.1,z*.98),.09)
for s in(-1,1):
    for ax in(0,1):
        for a,b in((-1,1),(1,-1)):p=lambda t,y:(V(t*1.08,y,s*1.08) if ax==0 else V(s*1.08,y,t*1.08));m.tube([p(a,.3),p(b,T-.3)],[.045,.045],WD,5)
planks(m,0,T,0,2.3,2.3,9);rail(m,-1.05,-1.05,1.05,-1.05,T);rail(m,-1.05,-1.05,-1.05,1.05,T);rail(m,1.05,-1.05,1.05,1.05,T);rail(m,-1.05,1.05,-.35,1.05,T);rail(m,.35,1.05,1.05,1.05,T);roof(m,0,T+2.05,0,2.7,2.6,.8,RF);ladder(m,0,1.12,0,T,.55)
m.tube([V(0,T+2.0,0),V(0,T+1.75,0)],[.015,.015],WD,4);m.blob(V(0,T+1.6,0),V(.11,.15,.11),GLW,6,rows=3,jit=.03,tw=0)
m=M('yard_treehouse');T=3.0;BK=hx(0x6d5743)
m.tube([V(0,-.4,0),V(.05,1.2,0),V(-.08,2.6,.05),V(.05,4.6,0),V(.3,6.0,.1)],[.62,.42,.38,.32,.2],BK,10,jit=.1)
for q in range(7):a=q*.9;m.tube([V(np.cos(a)*.35,.35,np.sin(a)*.35),V(np.cos(a)*.75,.06,np.sin(a)*.75),V(np.cos(a)*1.15,-.12,np.sin(a)*1.15)],[.2,.13,.05],BK*.9,5)
for q in range(4):a=q*1.57+.78;m.tube([V(np.cos(a)*.3,1.7,np.sin(a)*.3),V(np.cos(a)*1.3,T-.1,np.sin(a)*1.3)],[.09,.08],WD,6)
planks(m,0,T,0,3.0,3.0,11);rail(m,-1.4,-1.4,1.4,-1.4,T);rail(m,-1.4,-1.4,-1.4,1.4,T);rail(m,1.4,-1.4,1.4,1.4,T);rail(m,-1.4,1.4,-.35,1.4,T);rail(m,.35,1.4,1.4,1.4,T);ladder(m,0,1.48,0,T,.5)
for a,b in(((-1.3,-1.3),(1.3,-1.3)),((-1.3,-1.3),(-1.3,.3)),((1.3,-1.3),(1.3,.3))):
    n=7
    for i in range(n):u=(i+.5)/n;x,z=a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u;al=a[0]==b[0];m.box(V(x,T+.95,z),V(.03 if al else 1.3/n*.95,.92,.8/n*.95 if al else .03),PL())
roof(m,0,T+1.9,-.5,3.2,2.3,1.0,hx(0x5f7a4a));m.blob(V(.75,T+1.25,.25),V(.1,.14,.1),GLW,6,rows=3,jit=.03,tw=0)
for q in range(8):a=q*.785;r_=R.uniform(.8,1.7);m.blob(V(.25+np.cos(a)*r_,6.0+R.uniform(-.3,1.1),np.sin(a)*r_),V(.95,.62,.95)*R.uniform(.8,1.2),hx(R.choice([0xd0652a,0xe08a32,0xc9482c,0xe0a53c])),8,rows=4,jit=.2)
m=M('yard_smokehouse');[m.box(V(x,.12,z),V(.26,.14,.22),hx(0x8d8a80)*R.uniform(.85,1.1),R.uniform(-.2,.2)) for x in(-.55,0,.55) for z in(-.5,.5)]
for i in range(7):
    for sx in(-1,1):m.box(V(sx*.72,.42+i*.23,0),V(.05,.12,.66),PL())
    m.box(V(0,.42+i*.23,-.64),V(.72,.12,.05),PL())
    if not 1<=i<=5:m.box(V(0,.42+i*.23,.64),V(.72,.12,.05),PL())
    else:[m.box(V(sx*.52,.42+i*.23,.64),V(.2,.12,.05),PL()) for sx in(-1,1)]
planks(m,0,.28,0,1.4,1.25,6);roof(m,0,1.95,0,1.9,1.65,.62,RF);m.box(V(.35,2.5,-.2),V(.13,.35,.13),hx(0x8a5a48))
for y in(1.55,1.2):
    m.tube([V(-.68,y,.0),V(.68,y,.0)],[.02,.02],WD,4)
    for k in range(5):x=-.42+k*.21;m.blob(V(x,y-.17,0),V(.035,.13,.07),hx(0xb0592e)*R.uniform(.9,1.1),6,rows=4,jit=.03,tw=0);m.tri(V(x,y-.29,0),V(x,y-.38,.05),V(x,y-.38,-.05),hx(0x8a4526),V(1,y,0))
for k in range(5):m.blob(V(R.uniform(-.3,.3),.35,R.uniform(-.2,.2)),.08,hx([0x2a2522,0xd8552a][k%2]),5,rows=2)
m=M('yard_greenhouse');GS=hx(0xb7d8cf);w,d,h=1.25,1.7,1.5
for x in(-1,1):
    for z in(-1,0,1):post(m,V(x*w,-.1,z*d),V(x*w,h,z*d),.05,WL)
    for z in(-1,0,1):post(m,V(x*w,h,z*d),V(0,h+.75,z*d),.04,WL)
    m.tube([V(x*w,h,-d),V(x*w,h,d)],[.045,.045],WL,5);m.box(V(x*w,.22,0),V(.05,.24,d),PL())
m.tube([V(0,h+.75,-d),V(0,h+.75,d)],[.05,.05],WL,5);m.box(V(0,.22,-d),V(w,.24,.05),PL());[m.box(V(x*.85,.22,d),V(.4,.24,.05),PL()) for x in(-1,1)]
for x in(-1,1):
    for k in range(4):
        z0,z1=-d+k*d/2+.05,-d+(k+1)*d/2-.05;c=GS*R.uniform(.92,1.06)
        if k%2==0:m.quad(V(x*w,.5,z0),V(x*w,.5,z1),V(x*w,h-.05,z1),V(x*w,h-.05,z0),c,V(0,1,0))
        m.quad(V(x*w*.98,h+.05,z0),V(x*w*.98,h+.05,z1),V(x*.06,h+.74,z1),V(x*.06,h+.74,z0),c*1.04,V(0,0,0)) if k in(0,3) else None
for x in(-.75,.75):
    m.box(V(x,.3,0),V(.36,.16,1.45),WD);m.box(V(x,.44,0),V(.32,.04,1.4),hx(0x4a3626))
    for k in range(7):
        z=-1.2+k*.4;hh=R.uniform(.35,.75);m.tube([V(x,.46,z),V(x+.02,.46+hh,z)],[.015,.01],hx(0x4f7a34),4)
        for j in range(6):m.leaf(V(x,.5+hh*j/6,z),j*2.2+k,.2,.05,.3,hx([0x5f8f3c,0x79a84a][j%2]))
        [m.blob(V(x+R.uniform(-.1,.1),.5+hh*R.uniform(.3,.9),z+R.uniform(-.1,.1)),.045,hx([0xd0382a,0xe0862a][k%2]),5,rows=3,tw=0) for _ in range(3)]
m=M('yard_chimes');post(m,V(0,-.3,0),V(0,2.1,0),.06);m.tube([V(0,2.0,0),V(.3,2.15,0),V(.62,2.05,0)],[.045,.04,.03],WD,5);m.tube([V(.55,2.03,0),V(.55,1.85,0)],[.008,.008],WD,3);m.tube([V(.55,1.85,0),V(.55,1.82,0)],[.15,.15],WL,8,cap=WL)
for k in range(6):a=k*1.047;l=.35+.07*k;x,z=.55+.11*np.cos(a),.11*np.sin(a);m.tube([V(x,1.82,z),V(x,1.72,z)],[.005,.005],WD,3,jit=0);m.tube([V(x,1.72,z),V(x,1.72-l,z)],[.018,.018],hx(0xc9d3d6)*R.uniform(.9,1.05),6,jit=0)
m.tube([V(.55,1.82,0),V(.55,1.2,0)],[.005,.005],WD,3,jit=0);m.leaf(V(.55,1.2,0),1.57,.2,.06,-1.2,CY*V(.9,.9,.9))
m=M('yard_totem');y=0;C_=[hx(0x8a6a48),hx(0x9c7a52),hx(0x7a5c40)];m.tube([V(0,-.3,0),V(0,.2,0)],[.4,.36],hx(0x8d8a80),8)
for k in range(3):
    y0=.2+k*.72;m.tube([V(0,y0,0),V(0,y0+.36,0),V(0,y0+.7,0)],[.27,.31,.26],C_[k],8,cap=C_[k]*.8,jit=.05)
    for s in(-1,1):m.blob(V(s*.12,y0+.43,.27),V(.065,.065,.045),CY if k==2 else hx(0xf0e4c8),7,rows=3,jit=0,tw=0);(m.blob(V(s*.12,y0+.43,.31),V(.028,.028,.02),V(.08,.07,.07),5,rows=2,jit=0) if k<2 else None)
    if k==0:m.quad(V(-.14,y0+.17,.29),V(.14,y0+.17,.29),V(.1,y0+.24,.31),V(-.1,y0+.24,.31),hx(0xb0452e),V(0,y0,0))
    if k==1:m.tri(V(-.07,y0+.36,.29),V(.07,y0+.36,.29),V(0,y0+.22,.44),hx(0xe0a53c),V(0,y0+.4,0));[m.quad(V(s*.27,y0+.5,0),V(s*.85,y0+.66,-.05),V(s*.8,y0+.36,-.05),V(s*.27,y0+.2,0),hx(0x4c6a86)*R.uniform(.9,1.1),V(0,y0,-3)) for s in(-1,1)]
    if k==2:m.tube([V(0,y0+.34,.27),V(0,y0+.2,.38)],[.05,.075],hx(0x6f6a62),6,cap=hx(0x4a4642));[m.tri(V(s*.1,y0+.68,0),V(s*.26,y0+.64,0),V(s*.24,y0+.95,-.02),hx(0xc9482c),V(0,y0,-1)) for s in(-1,1)]
m=M('yard_watcher');ST=hx(0x9a958a);S2=hx(0x7f7b72);m.tube([V(0,-.2,0),V(0,.14,0)],[.52,.46],S2,9,cap=S2,jit=.05)
m.tube([V(0,.14,0),V(0,.4,0),V(0,.95,0),V(0,1.2,0),V(0,1.3,0)],[.26,.31,.29,.25,.14],ST,10,cap=ST,moss=.75,jit=.04)
for s in(-1,1):
    m.blob(V(s*.105,1.03,.25),V(.075,.075,.04),S2*.7,8,rows=3,jit=0,tw=0);m.blob(V(s*.105,1.03,.275),V(.045,.045,.03),CY,7,rows=3,jit=0,tw=0)
m.tube([V(0,.98,.27),V(0,.84,.33)],[.04,.06],S2,6);m.tube([V(-.28,.8,0),V(-.36,.55,.16),V(-.16,.5,.32)],[.08,.07,.06],ST,6);m.tube([V(.28,.8,0),V(.42,.68,.2),V(.4,.8,.42)],[.08,.07,.06],ST,6);m.tube([V(.4,.8,.42),V(.4,.7,.42)],[.012,.012],WD,4,jit=0);m.blob(V(.4,.57,.42),V(.085,.12,.085),GLW,6,rows=3,jit=.02,tw=0)
m=M('yard_hammock')
for s in(-1,1):post(m,V(s*1.55,-.3,0),V(s*1.75,1.5,0),.075);m.tube([V(s*1.55,.0,0),V(s*2.1,-.1,0)],[.05,.04],WD,5);[m.tube([V(s*1.7,1.3,0),V(s*1.05,.78,z)],[.012,.012],hx(0xd8c8a0),3,jit=0) for z in(-.38,-.13,.13,.38)]
N=10;f=lambda u,v:V(-1.05+2.1*u,.42+.36*(2*u-1)**2+.10*(2*v-1)**2,(v-.5)*.9*(.75+.25*np.sin(np.pi*u)))
for i in range(N):
    for j in range(4):c=[hx(0xc9573a),hx(0xe8d3a4),hx(0x4f7f86),hx(0xe0a53c)][(i//1)%4];m.quad(f(i/N,j/4),f((i+1)/N,j/4),f((i+1)/N,(j+1)/4),f(i/N,(j+1)/4),c*R.uniform(.92,1.05),V(0,-3,0))
m.blob(V(-.72,.72,0),V(.2,.08,.3),hx(0xf0e6cf),8,rows=4,jit=.05,tw=0)
exec(TAIL)
