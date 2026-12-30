"""Dec 29 g: pondkit.glb: what lives in and round the ponds and falls near camp. python3 pondkit.py <out dir> [preview.png]
Paper-cut like popkit: every face its own colour. lotus_0 (open), lotus_1 (buds), pads, iris, cattail, wfern, bankmoss, koi_0..2, dfly"""
import bpy,sys,math,random
from mathutils import Vector as V
src=open(__file__.replace('pondkit','popkit')).read();OUT=sys.argv[1];PRE=sys.argv[2] if len(sys.argv)>2 else None
exec(src[src.index("import bpy"):src.index("def feather(")].replace("PRE=sys.argv[2] if len(sys.argv)>2 else None","PRE=PRE").replace("random.Random(11)","random.Random(29)"))
G1,G2,G3=hx(0x5f8a4a),hx(0x7ea452),hx(0x46713f);cs,sn=math.cos,math.sin;j=lambda c,a=.07:mul(c,R.uniform(1-a,1+a))
def pad(m,x,z,r,y,ph,c):
    n=11;cut=.34;P=[]
    for i in range(n+1):
        a=ph+cut/2+(math.tau-cut)*i/n;k=r*R.uniform(.95,1.05);P.append(V((x+cs(a)*k,y+.012*r+R.uniform(0,.05)*r,z+sn(a)*k)))
    C=V((x+cs(ph)*r*.12,y,z+sn(ph)*r*.12))
    for i in range(n):
        a,b=P[i],P[i+1];q=lambda p:C+(p-C)*.8;m.add([C,q(b),q(a)],j(c));m.add([q(a),q(b),b,a],j(mix(c,hx(0xb4763c),.45 if i%4==0 else .12)))
def petal(m,o,a,l,w,up,c1,c2,cup=.35):
    d=V((cs(a),0,sn(a)));e=V((-d.z,0,d.x));A=o+d*l*.45*cs(up)+V((0,l*.45*sn(up),0));T=o+d*l*cs(up*(1+cup))+V((0,l*sn(min(1.5,up*(1+cup))),0))
    m.add([o,A+e*w,T],j(c1,.04));m.add([o,T,A-e*w],j(mix(c1,c2,.35),.04))
def bloom(m,x,y,z,s,c1,c2,op):
    o=V((x,y,z))
    for ring,(n,l,up) in enumerate(((9,.17,.35*op),(8,.145,.75*op+.1),(6,.11,1.15*op+.15))):
        for i in range(n):petal(m,o+V((0,.008*ring,0)),i/n*math.tau+ring*.35+R.uniform(-.06,.06),l*s,.036*s,min(1.45,up),mix(c1,c2,ring*.25),c2)
    for i in range(6):a=i/6*math.tau;m.add([o+V((0,.03*s,0)),o+V((cs(a)*.03*s,.055*s,sn(a)*.03*s)),o+V((cs(a+1.05)*.03*s,.055*s,sn(a+1.05)*.03*s))],j(hx(0xe9b53c)))
def stem(m,P,r,c,K=4):
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]
        for k in range(K):
            p,q=k/K*math.tau,(k+1)/K*math.tau;f=lambda o,t,rr:o+V((cs(t)*rr,0,sn(t)*rr));ra=r*(1-.4*i/len(P));rb=r*(1-.4*(i+1)/len(P));m.add([f(a,p,ra),f(a,q,ra),f(b,q,rb),f(b,p,rb)],j(c))
def blade(m,x,z,h,w,a,lean,c):
    d=V((cs(a),0,sn(a)));e=V((-d.z,0,d.x));p=V((x,0,z));N=4;pr=None
    for i in range(N+1):
        t=i/N;q=p+V((0,h*t*(1-.18*lean*t),0))+d*h*lean*t*t*.6;ww=w*(1-t**2.2)
        if pr:
            a0,w0=pr
            if ww<1e-4:m.add([a0-e*w0,a0+e*w0,q],j(c))
            else:m.add([a0-e*w0,a0+e*w0,q+e*ww,q-e*ww],j(c))
        pr=(q,ww)
PK,PW,WH=hx(0xe88fae),hx(0xf6d3dd),hx(0xfaf3ea)
for n,c1,c2,k in(('lotus_0',PK,PW,2),('lotus_1',WH,hx(0xf7e3c0),1)):
    m=M(n)
    for i in range(6):a=i/6*math.tau+R.uniform(-.3,.3);d=.18+.24*(i%3)/2+.12;pad(m,cs(a)*d,sn(a)*d,R.uniform(.15,.25),.004*(i%4),R.uniform(0,6),(G1,G2,G3)[i%3])
    for i in range(k):a=2.4*i+.5;stem(m,[V((cs(a)*.12,-.05,sn(a)*.12)),V((cs(a)*.13,.06+.05*i,sn(a)*.13))],.012,G2);bloom(m,cs(a)*.13,.06+.05*i,sn(a)*.13,1.25-.25*i,c1,c2,1)
    a=4.2;stem(m,[V((cs(a)*.2,-.05,sn(a)*.2)),V((cs(a)*.21,.15,sn(a)*.21))],.01,G2);bloom(m,cs(a)*.21,.15,sn(a)*.21,.62,c1,c2,1.9)
    m.done()
m=M('pads')
for i in range(8):a=i*2.4;d=.13*math.sqrt(i)*1.25;pad(m,cs(a)*d,sn(a)*d,R.uniform(.10,.21),.003*(i%5),R.uniform(0,6),(G2,G1,G3,mix(G2,hx(0xc98a44),.4))[i%4])
m.done()
VI,VL,YE=hx(0x6a5bc0),hx(0x9c8fe0),hx(0xf0c04a)
m=M('iris')
for i in range(16):a=R.uniform(0,6.28);d=R.uniform(0,.16);blade(m,cs(a)*d,sn(a)*d,R.uniform(.42,.78),.022,a+R.uniform(-.7,.7),R.uniform(.1,.6),(G1,G2,G3)[i%3])
for i in range(5):
    a=i/5*math.tau+.3;x,z,h=cs(a)*.10,sn(a)*.10,R.uniform(.62,.86);stem(m,[V((x,0,z)),V((x*1.2,h*.6,z*1.2)),V((x*1.5,h,z*1.5))],.009,G2);o=V((x*1.5,h,z*1.5))
    for q in range(3):
        b=q/3*math.tau+a;petal(m,o,b,.13,.040,-.35,VI,VL,.6);petal(m,o,b+1.05,.12,.030,1.05,VL,VI,.2);e=V((cs(b),0,sn(b)));m.add([o+V((0,.012,0)),o+e*.05+V((-.008*e.z,.004,.008*e.x)),o+e*.05+V((.008*e.z,.004,-.008*e.x))],YE)
m.done()
m=M('cattail');BR=hx(0x7a4a2b)
for i in range(22):a=R.uniform(0,6.28);d=R.uniform(0,.22);blade(m,cs(a)*d,sn(a)*d,R.uniform(.7,1.35),.020,a,R.uniform(.1,.55),(G1,G2,hx(0x9aa552))[i%3])
for i in range(6):
    a=i*2.4;d=.05+.025*i;h=R.uniform(1.05,1.5);p=V((cs(a)*d,0,sn(a)*d));t=p*1.6+V((0,h,0));stem(m,[p,p*1.3+V((0,h*.6,0)),t],.010,G2);r=.030;L=.20
    pr=None
    for y,k in((0,.3),(.02,1),(L*.5,1.06),(L-.02,1),(L,.3)):
        rg=[t+V((cs(b/6*math.tau)*r*k,y,sn(b/6*math.tau)*r*k)) for b in range(6)]
        if pr:
            for b in range(6):m.add([pr[b],pr[(b+1)%6],rg[(b+1)%6],rg[b]],j(BR,.12))
        pr=rg
    stem(m,[t+V((0,L,0)),t+V((0,L+.11,0))],.006,hx(0xb79a62))
m.done()
m=M('wfern')
for i in range(11):
    a=i/11*math.tau+R.uniform(-.2,.2);L=R.uniform(.42,.66);d=V((cs(a),0,sn(a)));e=V((-d.z,0,d.x));P=[d*L*t*.95+V((0,L*(1.05*t-1.0*t*t)*1.1,0)) for t in[k/8 for k in range(9)]];c=(G2,G1,mix(G2,hx(0xb8b04a),.3))[i%3]
    for k in range(8):
        p,q=P[k],P[k+1];w=.115*math.sin(math.pi*min(1,(k+.9)/9))**.8*(L/.55)
        for s in(-1,1):m.add([p,q,q*.55+p*.45+e*s*w+d*w*.35-V((0,w*.28,0))],j(c if s>0 else mul(c,.84)))
m.done()
m=M('bankmoss')
for i in range(5):
    a=i*2.5;d=.0 if i==0 else R.uniform(.16,.34);r=R.uniform(.12,.24);x,z=cs(a)*d,sn(a)*d;K=8;rg=lambda f,y:[V((x+cs(k/K*math.tau)*r*f*R.uniform(.9,1.1),y,z+sn(k/K*math.tau)*r*f*R.uniform(.9,1.1))) for k in range(K)];A,B,T=rg(1,-.02),rg(.72,r*.42),V((x,r*.58,z));c=(hx(0x6f8f3f),hx(0x87a247),hx(0x5b7d3b))[i%3]
    for k in range(K):m.add([A[k],A[(k+1)%K],B[(k+1)%K],B[k]],j(c,.1));m.add([B[k],B[(k+1)%K],T],j(mul(c,1.12),.08))
m.done()
def koi(n,base,sp,seed):
    r=random.Random(seed);m=M(n);Z=[-.20,-.14,-.05,.05,.13,.19,.215];W=[.012,.028,.052,.058,.045,.025,.0];K=8;pr=None
    for z,w in zip(Z,W):
        rg=[V((cs(k/K*math.tau)*w,sn(k/K*math.tau)*w*1.05,z)) for k in range(K)]
        if pr:
            for k in range(K):
                t=(k+.5)/K*math.tau;c=base if sn(t)<-.2 or r.random()>.48 else sp
                if w<1e-6:m.add([pr[k],pr[(k+1)%K],V((0,0,z))],j(c))
                else:m.add([pr[k],pr[(k+1)%K],rg[(k+1)%K],rg[k]],j(c))
        pr=rg
    f=mix(base,sp,.5)
    for s in(-1,1):m.add([V((0,0,-.19)),V((s*.035,.012,-.31)),V((0,0,-.27))],f);m.add([V((s*.045,-.02,.08)),V((s*.13,-.03,.02)),V((s*.05,-.02,.03))],mix(base,WH,.4));m.add([V((s*.026,.022,.165)),V((s*.024,.020,.180)),V((s*.020,.031,.172))],hx(0x201a18))
    m.add([V((0,.05,.06)),V((0,.095,-.01)),V((0,.045,-.07))],f);m.done()
koi('koi_0',WH,hx(0xd9562c),1);koi('koi_1',hx(0xe8963a),hx(0xf3c56a),2);koi('koi_2',WH,hx(0x3a3a40),5)
m=M('dfly');BL=hx(0x2f8fa8)
for i in range(7):
    z0,z1=.05-i*.024,.05-(i+1)*.024;r=(.012,.014,.008,.007,.006,.006,.005)[i]
    for k in range(5):p,q=k/5*math.tau,(k+1)/5*math.tau;m.add([V((cs(p)*r,sn(p)*r,z0)),V((cs(q)*r,sn(q)*r,z0)),V((cs(q)*r,sn(q)*r,z1)),V((cs(p)*r,sn(p)*r,z1))],BL if i%2 else mul(BL,1.3))
for s in(-1,1):
    for z,b in((.022,.02),(-.004,-.03)):m.add([V((s*.008,.012,z)),V((s*.065,.018,z+b+.014)),V((s*.125,.018,z+b*1.3)),V((s*.07,.018,z+b-.014))],hx(0xd8eef2))
m.done()
for o in bpy.data.objects:print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions])
bpy.ops.export_scene.gltf(filepath=OUT+'/pondkit.glb',export_format='GLB',export_yup=True,export_normals=True,export_texcoords=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='PLACEHOLDER',export_animations=False)
if PRE:
    a=src.index("    mt=bpy.data.materials.new('p')");code='\n'.join(l[4:] for l in src[a:].splitlines())
    b,c=code.index("pos={"),code.index("for o in bpy.data.objects:\n    o.data.materials.clear")
    N_=[o.name for o in bpy.data.objects];code=code[:b]+"pos={n:(-1.35+.68*(i%5),.75-.95*(i//5),(3 if 'koi' in n else 6 if n=='dfly' else 1.05)*.72) for i,n in enumerate(N_)}\n"+code[c:]
    exec(code.replace("(.32,.33,.14,1)","(.10,.20,.19,1)").replace("l.energy=3.5","l.energy=2.4"))
