"""Dec 25: lifekit.glb: fox, raccoon, eagle, orca, salmon (faceted paper animals, +z forward, feet at y=0). python3 -I lifekit.py <out dir>"""
import sys,json,numpy as np
src=open(__file__.replace('lifekit','naturekit')).read();exec(src.split("BARK,DARK,WOOD,MOSS=")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','lifekit.glb')
BL=dict(jit=.03,tw=0)
def legs(m,x,zf,zb,h,r,c,foot):
    for sx in(-1,1):
        for z in(zf,zb):m.tube([V(sx*x,h,z),V(sx*x,h*.5,z+(.015 if z>0 else -.03)),V(sx*x,.03,z)],[r*1.25,r*.85,r*.7],c,6,jit=.03);m.blob(V(sx*x,.022,z+.018),V(r*.95,.024,r*1.5),foot,6,rows=2,**BL)
O,W_,B_=hx(0xd06a2c),hx(0xf3e9da),hx(0x2f2623)
m=M('fox');m.blob(V(0,.36,-.02),V(.105,.115,.25),O,9,O*1.06,rows=5,**BL);m.blob(V(0,.34,.17),V(.1,.12,.12),O*1.02,8,rows=4,**BL);m.blob(V(0,.27,.2),V(.065,.08,.08),W_,7,rows=3,**BL);m.tube([V(0,.40,.2),V(0,.5,.28)],[.075,.062],O,7,jit=.03)
m.blob(V(0,.545,.32),V(.085,.075,.09),O*1.05,8,rows=4,**BL);m.tube([V(0,.525,.37),V(0,.505,.47),V(0,.5,.5)],[.05,.028,.016],O,6,jit=.02);m.blob(V(0,.502,.505),.016,B_,5,rows=2,**BL)
for sx in(-1,1):m.blob(V(sx*.045,.51,.37),V(.04,.03,.06),W_,6,rows=3,**BL);m.blob(V(sx*.04,.565,.4),.013,B_,5,rows=2,**BL);b=V(sx*.05,.6,.3);t=V(sx*.075,.72,.285);m.tri(b+V(-.032,0,.01),b+V(.032,0,.01),t,O,V(0,.6,0));m.tri(b+V(-.032,0,-.012),b+V(.032,0,-.012),t,B_,V(0,.6,1))
legs(m,.058,.17,-.17,.3,.032,O*.95,B_);m.tube([V(0,.4,-.24),V(0,.38,-.36),V(0,.31,-.5),V(0,.27,-.6)],[.035,.07,.085,.06],O,7,jit=.04);m.tube([V(0,.27,-.6),V(0,.25,-.68),V(0,.25,-.72)],[.06,.035,.006],W_,7,jit=.03)
G=hx(0x7f7a74);m=M('raccoon');m.blob(V(0,.26,-.03),V(.13,.13,.21),G,9,G*1.05,rows=5,**BL);m.blob(V(0,.25,.13),V(.11,.115,.12),G,8,rows=4,**BL);m.blob(V(0,.38,.25),V(.105,.085,.09),G*1.12,9,rows=4,**BL);m.tube([V(0,.355,.31),V(0,.345,.375)],[.045,.022],W_,6,jit=.02);m.blob(V(0,.35,.385),.016,B_,5,rows=2,**BL)
for sx in(-1,1):m.blob(V(sx*.045,.385,.318),V(.042,.026,.022),B_,6,rows=3,**BL);m.blob(V(sx*.042,.392,.338),.010,V(.9,.88,.8),4,rows=2,**BL);m.blob(V(sx*.045,.42,.31),V(.035,.012,.02),W_,5,rows=2,**BL);m.blob(V(sx*.075,.46,.235),V(.03,.035,.014),G*.8,6,rows=3,**BL)
legs(m,.07,.13,-.15,.2,.036,G*.75,B_)
for i in range(6):a=i/6;z=-.22-.075*i;m.tube([V(0,.27-.02*i,z),V(0,.25-.02*i,z-.075)],[.055*(1-.35*a),.055*(1-.35*(a+.17))],(G*1.1 if i%2 else B_*1.2),7,jit=.02)
D=hx(0x4a382b);m=M('eagle');m.blob(V(0,0,0),V(.09,.085,.3),D,8,D*1.1,rows=5,**BL);m.blob(V(0,.03,.3),V(.065,.062,.085),W_,7,rows=4,**BL);m.tube([V(0,.025,.37),V(0,.0,.43)],[.026,.006],hx(0xf0b43a),5,jit=0)
for q in range(5):x=(q-2)*.05;m.leaf(V(0,0,-.24),-1.5708+x*4,.28,.05,0,W_*(.92+.04*(q%2)),0)
for sx in(-1,1):
    P=[V(0,.02,.12),V(sx*.45,.03,.2),V(sx*.95,.03,.1)];Q=[V(0,.02,-.12),V(sx*.45,.03,-.14),V(sx*.9,.03,-.16)]
    for i in range(2):m.quad(P[i],P[i+1],Q[i+1],Q[i],D*(1.05 if i else 1.15),V(0,-3,0));m.quad(P[i]-V(0,.02,0),P[i+1]-V(0,.02,0),Q[i+1]-V(0,.02,0),Q[i]-V(0,.02,0),D*.75,V(0,3,0))
    for k in range(6):a=k/5;b=P[2]*(1-a)+Q[2]*a;an=(.25-.75*a);d=V(sx*np.cos(an),0,np.sin(an));e=b+d*(.34-.1*a);w=V(-d[2],0,d[0])*.035;m.tri(b-w,b+w,e,D*.8,V(0,-3,0))
    for k in range(9):a=k/9;b=Q[0]*(1-a)+Q[2]*a;m.tri(b-V(.05,0,0),b+V(.05,0,0),b+V(sx*.02,0,-.13),D*(.85 if k%2 else .95),V(0,-3,0))
K_,WH=hx(0x1d2126),hx(0xf2f0ea);m=M('orca');sh=[(-2.6,.06,.08,.05),(-2.0,.16,.2,.02),(-1.1,.42,.48,0),(0,.62,.68,0),(1.0,.58,.62,0),(1.8,.42,.44,-.02),(2.35,.2,.22,-.05),(2.55,.04,.05,-.06)];n=12;Gs=[[V(np.cos(a)*w,np.sin(a)*h+y,z) for a in np.arange(n)*6.2832/n+.26] for z,w,h,y in sh]
for i in range(7):
    for k in range(n):q=[Gs[i][k],Gs[i][(k+1)%n],Gs[i+1][(k+1)%n],Gs[i+1][k]];c=sum(q)/4;belly=c[1]<-.22*(1-abs(c[2])*.2) and c[2]>-1.6;m.quad(*q,(WH if belly else K_)*R.uniform(.92,1.12),V(0,0,c[2]))
for sx in(-1,1):m.blob(V(sx*.45,.2,1.45),V(.07,.1,.24),WH,7,rows=3,**BL);m.quad(V(sx*.42,-.2,.95),V(sx*.48,-.22,.45),V(sx*1.1,-.6,.2),V(sx*1.15,-.55,.6),K_,V(0,2,0));m.quad(V(sx*.42,-.24,.95),V(sx*.48,-.26,.45),V(sx*1.1,-.63,.2),V(sx*1.15,-.58,.6),K_*.8,V(0,-9,0));m.quad(V(0,.07,-2.3),V(0,.07,-2.65),V(sx*.85,.1,-3.05),V(sx*.55,.1,-2.6),K_,V(0,-3,0));m.quad(V(0,.03,-2.3),V(0,.03,-2.65),V(sx*.85,.07,-3.05),V(sx*.55,.07,-2.6),WH*.9,V(0,3,0));m.quad(V(sx*.05,.6,.3),V(sx*.05,.58,-.45),V(0,1.55,-.62),V(0,1.6,-.45),K_*1.1,V(-sx,1,0));m.blob(V(sx*.3,.5,-.65),V(.16,.1,.32),hx(0x8a9096),6,rows=3,**BL)
RD,GN=hx(0xc8432f),hx(0x5f7a4a);m=M('salmon');sh=[(-.5,.02,.03),(-.3,.05,.1),(0,.08,.16),(.26,.07,.13),(.44,.045,.075),(.52,.01,.015)];Gs=[[V(np.cos(a)*w,np.sin(a)*h,z) for a in np.arange(6)*1.0472] for z,w,h in sh]
for i in range(5):
    for k in range(6):q=[Gs[i][k],Gs[i][(k+1)%6],Gs[i+1][(k+1)%6],Gs[i+1][k]];z=sum(x[2] for x in q)/4;y=sum(x[1] for x in q)/4;m.quad(*q,(GN if z>.3 else WH*.85 if y<-.06 else RD)*R.uniform(.9,1.1),V(0,0,z))
for a,b,d in((V(0,0,-.46),V(0,.17,-.7),V(0,-.15,-.68)),(V(0,.14,.08),V(0,.26,-.08),V(0,.12,-.16))):m.tri(a,b,d,RD*.8,V(-1,0,0));m.tri(a,b,d,RD*.75,V(1,0,0))
exec(TAIL)
