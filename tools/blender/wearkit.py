"""Dec 25: wearkit.glb: things the hiker wears, modelled in his rest pose (1.7 m, +z front). python3 -I wearkit.py <out dir>"""
import sys,json,numpy as np
src=open(__file__.replace('wearkit','naturekit')).read();exec(src.split("# fallen giants")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','wearkit.glb')
CV,LE,FU=hx(0x5f6f4a),hx(0x7a4f30),hx(0xd9cbb2);b=dict(jit=.03,tw=0)
m=M('wear_pack');m.box(V(0,1.12,-.235),V(.155,.19,.09),CV,jit=.03);m.box(V(0,1.29,-.24),V(.16,.045,.1),CV*.85,jit=.03);m.box(V(0,1.06,-.345),V(.1,.085,.035),CV*1.1,jit=.03)
for s in(-1,1):m.box(V(s*.08,1.17,-.333),V(.014,.13,.008),LE,jit=0);m.box(V(s*.185,1.05,-.235),V(.035,.075,.055),CV*.95,jit=.03);m.tube([V(s*.1,1.3,-.16),V(s*.115,1.305,.0),V(s*.12,1.2,.165),V(s*.13,1.0,.15),V(s*.15,.96,-.1)],[.022]*5,LE,5,jit=.02)
m.tube([V(-.24,1.395,-.25),V(.24,1.395,-.25)],[.068,.068],hx(0xb0563a),9,cap=hx(0xe6cfa0),jit=.04);[m.tube([V(s*.12,1.395,-.25),V(s*.12+.02,1.395,-.25)],[.074,.074],LE,9,jit=0) for s in(-1,1)]
m.tube([V(.2,.98,-.29),V(.2,.93,-.29)],[.012,.012],hx(0x3c3f45),4,jit=0);m.tube([V(.2,.93,-.29),V(.2,.91,-.29)],[.04,.045],hx(0x3c3f45),7,jit=0);m.blob(V(.2,.865,-.29),V(.036,.048,.036),V(1,.80,.36),7,rows=3,jit=0,tw=0);m.tube([V(.2,.82,-.29),V(.2,.805,-.29)],[.045,.042],hx(0x3c3f45),7,cap=hx(0x3c3f45),jit=0)
m=M('wear_scarf');RD=hx(0xb8402e);n=12
for i in range(2):
    P=[V(np.cos(k/n*6.2832)*(.158-.012*i),1.245+.045*i+.012*np.sin(k*2.1+i),np.sin(k/n*6.2832)*(.15-.008*i)+.02) for k in range(n+1)];m.tube(P,[.042]*(n+1),RD if i else RD*.86,6,jit=.05)
for k in range(5):y=1.21-k*.07;m.box(V(.075+.006*k,y,.2-.004*k),V(.045,.036,.013),(RD if k%2 else FU*.95),0,.05)
m=M('wear_furhat');m.blob(V(0,1.57,.01),V(.195,.135,.215),LE,10,rows=5,**b);m.tube([V(np.cos(k/12*6.2832)*.185,1.5,np.sin(k/12*6.2832)*.2+.015) for k in range(13)],[.052]*13,FU,6,jit=.12);m.blob(V(0,1.555,.205),V(.14,.075,.07),FU,8,rows=4,jit=.08,tw=0)
for s in(-1,1):m.blob(V(s*.185,1.4,.0),V(.04,.105,.075),FU*.97,7,rows=4,jit=.08,tw=0);m.tube([V(s*.185,1.31,.02),V(s*.16,1.23,.07)],[.01,.008],LE,4)
m=M('wear_widehat');H=hx(0xb08a52);n=14
for k in range(n):
    a,c=k/n*6.2832,(k+1)/n*6.2832;f=lambda t,r,y:V(np.cos(t)*r,y+.018*np.cos(t*2),np.sin(t)*r+.03);cc=H*R.uniform(.9,1.08)
    m.quad(f(a,.17,1.545),f(c,.17,1.545),f(c,.36,1.515),f(a,.36,1.515),cc,V(0,1.2,0));m.quad(f(a,.17,1.53),f(c,.17,1.53),f(c,.36,1.5),f(a,.36,1.5),cc*.6,V(0,3,0));m.quad(f(a,.19,1.54),f(c,.19,1.54),f(c,.15,1.7),f(a,.15,1.7),cc,V(0,1.6,0));m.tri(f(a,.15,1.7),f(c,.15,1.7),V(0,1.685,.03),cc*.95,V(0,1,0));m.quad(f(a,.194,1.545),f(c,.194,1.545),f(c,.186,1.58),f(a,.186,1.58),hx(0x5a3a2a),V(0,1.56,0))
m.leaf(V(.17,1.57,.1),1.2,.2,.03,1.0,hx(0xd8683a))
m=M('wear_poncho');n=14;C_=[hx(0x3f6f78),hx(0x3f6f78),hx(0xe2b04a),hx(0x3f6f78),hx(0xc9573a),hx(0x35606a)];ys=[1.285,1.2,1.08,1.03,.9,.86,.76];rs=[.125,.225,.3,.315,.352,.36,.385]
for i in range(6):
    for k in range(n):f=lambda t,i:V(np.cos(t)*rs[i]*1.06,ys[i]-(.05*abs(np.sin(t))*i/6),np.sin(t)*rs[i]*.86+.01+.012*np.sin(t*7)*i/6);a,c=k/n*6.2832,(k+1)/n*6.2832;m.quad(f(a,i),f(c,i),f(c,i+1),f(a,i+1),C_[i]*R.uniform(.9,1.08),V(0,ys[i],0))
exec(TAIL)
