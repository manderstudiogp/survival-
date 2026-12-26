"""Dec 26 f: trailkit.glb: things along the trails. python3 -I trailkit.py <out dir>   tr_gate (you walk under it), tr_board (map goes at z .075), tr_post + tr_arrow (points to +x, words at z +-.045), tr_bench, tr_cairn, tr_stop (parking log), tr_lamp"""
import sys,json,numpy as np
src=open(__file__.replace('trailkit','naturekit')).read();y=open(__file__.replace('trailkit','yardkit')).read()
exec(src.split("# fallen giants")[0]);exec(y[y.index("WO,WD,WL="):y.index("m=M('yard_tower')")]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','trailkit.glb')
ST=hx(0x9a9486);MO=hx(0x7a8a42);DK=hx(0x5a3f2a);R=np.random.default_rng(7)
def stone(m,c,r,k=1):m.blob(c,r,ST*k*R.uniform(.85,1.08),7,top=MO if R.random()<.45 else None,jit=.18,rows=4)
m=M('tr_gate')
for s in(-1,1):
    m.tube([V(s*1.62,-.4,0),V(s*1.6,1.4,.02),V(s*1.52,2.75,0)],[.17,.145,.13],WD,7,cap=WL,moss=.55,jit=.08);stone(m,V(s*1.75,.05,.2),V(.24,.17,.2));stone(m,V(s*1.45,.04,-.22),V(.2,.14,.17));m.tube([V(s*1.52,2.0,0),V(s*1.02,2.55,0)],[.06,.06],WO,6,cap=WL)
m.tube([V(-2.15,2.62,.02),V(0,2.72,-.02),V(2.15,2.6,.02)],[.13,.14,.125],WO,8,cap=WL,moss=.7,jit=.09)
for s in(-1,1):m.tube([V(s*.72,2.62,0),V(s*.72,2.4,.02)],[.018,.018],DK,4)
m.box(V(0,2.2,.01),V(.98,.21,.035),WO*1.05,jit=.03)
m=M('tr_board')
for s in(-1,1):post(m,V(s*.86,-.4,0),V(s*.84,2.15,0),.075);stone(m,V(s*.95,.03,.12),V(.17,.12,.15))
m.box(V(0,1.35,.0),V(.80,.58,.03),WO*.92,jit=.015)
for yy in(.74,1.96):m.box(V(0,yy,.03),V(.86,.045,.05),WD,jit=.05)
for s in(-1,1):
    for i in range(5):
        a=i/5;b=(i+1)/5;z=lambda t:s*(.52*(1-t));Y=lambda t:2.12+.34*t;q=[V(-1.08,Y(a),z(a)),V(1.08,Y(a),z(a)),V(1.08,Y(b)+.02,z(b)),V(-1.08,Y(b)+.02,z(b))]
        for k in range(6):u,v=k/6,(k+1)/6;m.quad(q[0]*(1-u)+q[1]*u,q[0]*(1-v)+q[1]*v,q[3]*(1-v)+q[2]*v,q[3]*(1-u)+q[2]*u,RF*R.uniform(.82,1.12),V(0,0,0))
m=M('tr_post');m.tube([V(0,-.4,0),V(.01,1,0),V(0,2.0,0)],[.075,.068,.06],WD,7,cap=WL,jit=.07);stone(m,V(.14,.02,.06),V(.17,.12,.15));stone(m,V(-.1,.02,.12),V(.14,.1,.12));stone(m,V(-.02,.01,-.15),V(.15,.1,.13))
m=M('tr_arrow');q=[V(-.30,-.115,0),V(.72,-.125,0),V(.90,0,0),V(.72,.125,0),V(-.32,.12,0),V(-.26,0,0)];F=V(0,0,.036)
for i in range(6):
    a,b=q[i],q[(i+1)%6];m.quad(a+F,b+F,b-F,a-F,WD*R.uniform(.9,1.1),V(.2,0,0));c=V(.25,0,0);m.tri(a+F,b+F,c+F,WL*R.uniform(.97,1.03),c-F);m.tri(a-F,b-F,c-F,WL*R.uniform(.97,1.03),c+F)
m=M('tr_bench')
for s in(-1,1):m.tube([V(s*.62,.0,-.2),V(s*.62,.0,.24)],[.17,.17],WD,7,cap=WL);post(m,V(s*.72,.2,-.2),V(s*.76,.98,-.36),.05)
m.tube([V(-1.05,.30,.04),V(0,.31,.03),V(1.05,.30,.04)],[.2,.21,.2],WO,8,cap=WL,jit=.07);m.box(V(0,.47,.03),V(.98,.035,.2),WL*.97,jit=.02);m.tube([V(-1.0,.86,-.33),V(1.0,.87,-.33)],[.075,.075],WO,7,cap=WL);m.tube([V(-.95,.66,-.28),V(.95,.66,-.28)],[.055,.055],WO,6,cap=WL)
m=M('tr_cairn')
for i,(r,h) in enumerate(((.34,.13),(.27,.33),(.2,.5),(.14,.64),(.08,.74))):stone(m,V(R.uniform(-.03,.03),h-.03,R.uniform(-.03,.03)),V(r,r*.42,r*.86),1.05-.03*i)
m=M('tr_stop');m.tube([V(-1.15,.13,0),V(0,.14,0),V(1.15,.13,0)],[.15,.16,.15],WO*.92,8,cap=WL,moss=.6,jit=.09)
m=M('tr_lamp');m.tube([V(0,-.4,0),V(.02,1.1,0),V(0,2.0,0)],[.07,.06,.055],WD,7,cap=WL);m.tube([V(-.05,1.86,0),V(.4,1.95,0)],[.035,.03],WO,6,cap=WL);m.tube([V(.36,1.94,0),V(.36,1.78,0)],[.012,.012],DK,4);m.box(V(.36,1.75,0),V(.11,.025,.11),DK,jit=.02);m.box(V(.36,1.49,0),V(.11,.025,.11),DK,jit=.02);m.box(V(.36,1.62,0),V(.078,.1,.078),GLW,jit=0)
for a in(-1,1):
    for b in(-1,1):m.tube([V(.36+a*.095,1.5,b*.095),V(.36+a*.095,1.74,b*.095)],[.012,.012],DK,4)
stone(m,V(.1,.02,.08),V(.16,.11,.14))
exec(TAIL)
