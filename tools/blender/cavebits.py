"""Dec 27 m: the small things of the caves. python3 cavebits.py <out.glb> [picture.png]
bit_0-2 gravel, 3-5 stones, 6-9 crystal shards, 10-12 crystal clusters, 13 little mushrooms, 14 tall mushroom, 15 shelf mushrooms, 16 moss tuft, 17 fern,
18 standing stone, 19-20 hanging stones, 21 root loop, 22 leaf. y up, 1 = the size the cave gives it. COLOR = shade (r), UV = (0 foot .. 1 tip, what it is: 0 stone 1 crystal 2 cap 3 stem 4 plant 5 wood 6 leaf)"""
import bpy,bmesh,sys,math,random,json,struct,numpy as np
from mathutils import Vector,Matrix,Euler,noise
R=random.Random(5);OUT={}
def new():return bmesh.new()
def lay(bm):return bm.loops.layers.uv.verify()
def finish(name,bm,smooth=False):
    bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]) if False else None;OUT[name]=bm
def tag(bm,faces,kind,fn):
    u=lay(bm)
    for f in faces:
        for l in f.loops:l[u].uv=(max(0,min(1,fn(l.vert.co))),kind)
def crystal(bm,M,h,r,n=6,bev=.055):
    """one shard: a six sided prism that widens a little, a slanted point, soft edges"""
    b=new();tw=R.random()*6.28;rr=[1+R.uniform(-.16,.16) for _ in range(n)];ap=Vector((R.uniform(-.35,.35)*r,h,R.uniform(-.35,.35)*r));sh=h*R.uniform(.66,.80)
    ring=lambda y,k,sl=0:[b.verts.new((math.cos(tw+i*2*math.pi/n)*r*rr[i]*k,y+sl*math.cos(tw+i*2*math.pi/n+1),math.sin(tw+i*2*math.pi/n)*r*rr[i]*k)) for i in range(n)]
    a=ring(-.16*h,.98);c=ring(h*.40,1.0);d=ring(sh,.88,r*.42);t=b.verts.new(ap)
    for p,q in((a,c),(c,d)):
        for i in range(n):b.faces.new((p[i],q[i],q[(i+1)%n],p[(i+1)%n]))
    for i in range(n):b.faces.new((d[i],t,d[(i+1)%n]))
    if bev:
        b.normal_update();ed=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.35];bmesh.ops.bevel(b,geom=ed,offset=r*bev,segments=1,affect='EDGES',profile=.5)
    bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,1,lambda v:v.y/h);join(bm,b,M)
def join(bm,b,M):
    u0,u1=lay(b),lay(bm);mp={}
    for f in b.faces:
        vs=[]
        for v in f.verts:
            if v not in mp:mp[v]=bm.verts.new(M@v.co)
            vs.append(mp[v])
        try:g=bm.faces.new(vs)
        except ValueError:continue
        for l,k in zip(g.loops,f.loops):l[u1].uv=k[u0].uv
    b.free()
tilt=lambda az,t,x=0,z=0,y=0:Matrix.Translation((x,y,z))@Matrix.Rotation(az,4,'Y')@Matrix.Rotation(t,4,'X')
def stone(sub,sq,seed,rough=.24,bev=0):
    b=new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=.5)
    for v in b.verts:
        n=v.co.normalized();k=1+rough*noise.noise(n*1.7+Vector((seed*3.1,0,0)))*1.6+rough*.35*noise.noise(n*4+Vector((seed,5,0)));v.co=Vector((n.x*.5*k,n.y*.5*k*sq,n.z*.5*k*(.8+.3*((seed*7)%1))))
    # a few flat cuts, like broken rock
    for i in range(5):
        d=Vector((R.gauss(0,1),R.gauss(.3,.8),R.gauss(0,1))).normalized();m=max(v.co@d if False else v.co.dot(d) for v in b.verts)*R.uniform(.70,.86)
        for v in b.verts:
            q=v.co.dot(d)-m
            if q>0:v.co-=d*q
    bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,0,lambda v:v.y+.5);return b
def I(b):bm=new();lay(bm);join(bm,b,Matrix.Identity(4));return bm
for i in range(3):finish(f'bit_{i}',I(stone(1,[.55,.7,.45][i],i+.37)))
for i in range(3):finish(f'bit_{3+i}',I(stone(2,[.62,.8,.5][i],i+4.61,.3)))
# shards: straight, leaning pair, stub, slim one with children
bm=new();lay(bm);crystal(bm,tilt(0,.06),1,.17);finish('bit_6',bm)
bm=new();lay(bm);crystal(bm,tilt(.4,.20),1,.16);crystal(bm,tilt(3.2,.55,.05,-.04),.62,.13);finish('bit_7',bm)
bm=new();lay(bm);crystal(bm,tilt(0,.1),.62,.24,6);crystal(bm,tilt(2,.7,.1,-.03),.42,.13,5);finish('bit_8',bm)
bm=new();lay(bm);crystal(bm,tilt(1,.12),1.12,.115);crystal(bm,tilt(2.6,.5,.06,-.02),.55,.09,5);crystal(bm,tilt(5.1,.65,-.05,.05),.42,.08,5);finish('bit_9',bm)
for i,(n,big) in enumerate(((11,1.),(14,.86),(9,1.12))):
    bm=new();lay(bm);crystal(bm,tilt(R.random()*6,.08),big,.17)
    for k in range(n):
        az=k*2.399+R.uniform(-.3,.3);t=.28+.75*(k/n)**.8;q=.03+.18*(k/n);crystal(bm,tilt(az,t,math.sin(az)*q,math.cos(az)*q),big*R.uniform(.42,.86)*(1-.35*k/n),R.uniform(.065,.13),R.choice((5,6)),.055)
    join(bm,stone(1,.30,9.3+i,.3),Matrix.Translation((0,.02,0))@Matrix.Scale(.78,4));finish(f'bit_{10+i}',bm)
def lathe(prof,n,kind,M,bm,uvf,wob=0,sd=0):
    b=new();rows=[]
    for r,y in prof:rows.append([b.verts.new((math.cos(a*2*math.pi/n)*max(r,.0005)*(1+wob*math.sin(a*3+sd)),y,math.sin(a*2*math.pi/n)*max(r,.0005)*(1+wob*math.sin(a*2+sd)))) for a in range(n)])
    for p,q in zip(rows,rows[1:]):
        for i in range(n):b.faces.new((p[i],q[i],q[(i+1)%n],p[(i+1)%n]))
    bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,kind,uvf);join(bm,b,M)
def shroom(bm,x,z,h,r,lean,az,n=9,tall=False):
    M=tilt(az,lean,x,z);lathe([(r*.26,-.02),(r*.18,h*.35),(r*.15,h*.8),(r*.17,h)],6,3,M,bm,lambda v:v.y/h)
    ch=r*(1.25 if tall else .72);pr=[(r*.16,h*.97),(r*.86,h*.965),(r*1.0,h+ch*.08),(r*.92,h+ch*.38),(r*.66,h+ch*.72),(r*.32,h+ch*.94),(0,h+ch)]
    lathe(pr,n,2,M,bm,lambda v:(math.hypot(v.x,v.z)/r if v.y<h*.985 else 1.) if False else max(0,min(1,(v.y-h*.96)/(ch+.04*h))),.05,az)
bm=new();lay(bm)
for k,(x,z,h,r) in enumerate(((0,0,.17,.085),(.10,.05,.11,.06),(-.08,.07,.12,.065),(.03,-.11,.08,.05),(-.12,-.05,.06,.038))):shroom(bm,x,z,h,r,.16,k*1.9,8)
finish('bit_13',bm)
bm=new();lay(bm);shroom(bm,0,0,.46,.17,.10,.5,11,True);shroom(bm,.13,.05,.25,.085,.28,1.2,8,True);shroom(bm,-.10,.09,.16,.06,.3,5,7,True);finish('bit_14',bm)
bm=new();lay(bm)      # shelves: grow out of a wall (y = away from the wall)
for k,(x,z,r) in enumerate(((0,0,.20),(.15,.13,.14),(-.13,.17,.12),(.05,-.17,.11))):lathe([(0,.0),(r*.5,.02),(r,.045),(r*.92,.085),(r*.5,.11),(0,.115)],9,2,Matrix.Translation((x,-.02,z))@Matrix.Rotation(.3,4,'X')@Matrix.Diagonal((1,1,.72,1)),bm,lambda v,r=r:math.hypot(v.x,v.z)/r*.8,.06,k)
finish('bit_15',bm)
def blade(bm,az,ln,w,bend,kind=4,x=0,z=0,seg=3,fold=.25):
    b=new();L=[]
    for i in range(seg+1):
        t=i/seg;y=ln*math.sin(min(1.35,t*bend+.0001))/max(bend,.3)*.98 if bend>.3 else ln*t;d=ln*(1-math.cos(t*bend))/max(bend,.3);ww=w*(1-t)**.7*(1 if i<seg else 0)
        L.append([b.verts.new((-ww,y,d)),b.verts.new((0,y-ww*fold,d)),b.verts.new((ww,y,d))] if i<seg else [b.verts.new((0,y,d))])
    for p,q in zip(L,L[1:]):
        if len(q)==3:b.faces.new((p[0],p[1],q[1],q[0]));b.faces.new((p[1],p[2],q[2],q[1]))
        else:b.faces.new((p[0],p[1],q[0]));b.faces.new((p[1],p[2],q[0]))
    bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,kind,lambda v:v.y/max(ln,.01));join(bm,b,tilt(az,0,x,z))
bm=new();lay(bm)
for k in range(11):blade(bm,k*2.399,R.uniform(.12,.24),.020,R.uniform(.5,1.1),4,math.sin(k*2.4)*.05,math.cos(k*2.4)*.05,2)
finish('bit_16',bm)
bm=new();lay(bm)
for k in range(8):
    az=k*.785+R.uniform(-.2,.2);ln=R.uniform(.42,.6);bend=R.uniform(1.0,1.35);M0=tilt(az,0)
    pt=lambda t:Vector((0,ln*math.sin(t*bend)/bend,ln*(1-math.cos(t*bend))/bend+t*.10))
    b=new()
    for s in range(1,8):
        t=s/8;p=pt(t);q=pt(t+.07);lw=ln*.30*math.sin(math.pi*min(1,.18+t*.86))
        for sd in(-1,1):
            v=[b.verts.new(p),b.verts.new((sd*lw,(p.y+q.y)/2-lw*.25,(p.z+q.z)/2+lw*.25)),b.verts.new(q)];b.faces.new(v if sd<0 else v[::-1])
    tag(b,b.faces,4,lambda v:.25+v.length/ln*.8);join(bm,b,M0)
finish('bit_17',bm)
def spike(n,rows,r0,sd,flip):
    b=new();rr=[]
    for i in range(rows+1):
        t=i/rows;r=r0*(1-t)**1.25*(1+.18*math.sin(t*9+sd))+.012*(1-t);y=t*(1 if not flip else -1);rr.append([b.verts.new((math.cos(a*2*math.pi/n+t*.4)*r*(1+.14*math.sin(a*2+sd)),y,math.sin(a*2*math.pi/n+t*.4)*r*(1+.12*math.cos(a*3+sd)))) for a in range(n)])
    for p,q in zip(rr,rr[1:]):
        for i in range(n):
            f=(p[i],q[i],q[(i+1)%n],p[(i+1)%n]);b.faces.new(f if not flip else f[::-1])
    bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,0,lambda v:abs(v.y));return b
bm=new();lay(bm);join(bm,spike(7,5,.24,1,False),Matrix.Translation((0,-.05,0)));join(bm,spike(6,4,.15,2,False),Matrix.Translation((.2,-.05,.08))@Matrix.Scale(.5,4));join(bm,spike(6,3,.13,3,False),Matrix.Translation((-.13,-.05,.17))@Matrix.Scale(.34,4));finish('bit_18',bm)
bm=new();lay(bm);join(bm,spike(7,5,.17,1.4,True),Matrix.Translation((0,.1,0)));join(bm,spike(6,4,.13,2.2,True),Matrix.Translation((.2,.1,.05))@Matrix.Scale(.6,4));finish('bit_19',bm)
bm=new();lay(bm)
for k in range(6):q=.04+.05*k;join(bm,spike(5,3,.055,k,True),Matrix.Translation((math.sin(k*2.4)*q,.06,math.cos(k*2.4)*q))@Matrix.Scale(R.uniform(.35,1),4))
finish('bit_20',bm)
bm=new();lay(bm)       # a root that comes up and goes down again
b=new();rr=[]
for i in range(9):
    t=i/8;c=Vector((-.6+1.2*t,.26*math.sin(math.pi*t)-.06,.10*math.sin(t*6)));r=.075*(1.25-t*.7);rr.append([b.verts.new(c+Vector((0,math.cos(a*1.047)*r,math.sin(a*1.047)*r))) for a in range(6)])
for p,q in zip(rr,rr[1:]):
    for i in range(6):b.faces.new((p[i],p[(i+1)%6],q[(i+1)%6],q[i]))
bmesh.ops.triangulate(b,faces=b.faces[:]);tag(b,b.faces,5,lambda v:.5+v.y*2);join(bm,b,Matrix.Identity(4));finish('bit_21',bm)
bm=new();lay(bm);b=new();o=[(0,-.07),(.045,-.03),(.03,.0),(.062,.03),(.02,.045),(0,.085),(-.02,.045),(-.062,.03),(-.03,0),(-.045,-.03)];c=b.verts.new((0,.012,.0));vs=[b.verts.new((x,.028+.18*abs(x),z)) for x,z in o]
for i in range(10):b.faces.new((c,vs[(i+1)%10],vs[i]))
tag(b,b.faces,6,lambda v:1);join(bm,b,Matrix.Identity(4));finish('bit_22',bm)
# ---- soft shade from their own shape, normals (crystals and stones by face, the rest soft), write ----
from mathutils.bvhtree import BVHTree
dirs=[Vector((math.cos(a)*math.sqrt(1-y*y),y,math.sin(a)*math.sqrt(1-y*y))) for k in range(28) for y,a in[((1-(k+.5)/28*1.25),k*2.399)]]
res={}
for n,bm in OUT.items():
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update();T=BVHTree.FromBMesh(bm);u=bm.loops.layers.uv.verify();P,N,C,U=[],[],[],[];floor=not n in('bit_15','bit_19','bit_20')
    for f in bm.faces:
        kd=f.loops[0][u].uv.y
        for l in f.loops:
            nn=(l.vert.normal if kd in(2,3) else (f.normal*(.94 if kd==1 else .75)+l.vert.normal*(.06 if kd==1 else .25)).normalized() if kd in(0,1,5) else (f.normal*.3+Vector((0,.7,0))).normalized());co=l.vert.co*.92+f.calc_center_median()*.08;o=co+f.normal*.004;h=0;w=0
            for d in dirs:
                k=d.dot(f.normal)
                if k<=.05 and kd not in(4,6):continue
                k=max(k,.2);w+=k;q=o+d*.004
                if (floor and d.y<0 and q.y+d.y*.35<0) or T.ray_cast(q,d,.55)[0] is not None:h+=k
            a=1-.8*h/max(w,1e-6);P.append(l.vert.co[:]);N.append(nn[:]);C.append(a);U.append(l[u].uv[:])
    res[n]=(np.array(P,'<f4'),np.array(N,'<f4'),np.array(C),np.array(U,'<f4'));print(n,len(P)//3,end=' ')
bb=b'';bv=[];ac=[];me=[];nodes=[]
def ad(d,ty,ct,mm=False,nz=False):
    global bb
    bb+=b'\0'*(-len(bb)%4);bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=d.nbytes));e=dict(bufferView=len(bv)-1,componentType=ct,count=len(d),type=ty)
    if nz:e['normalized']=True
    if mm:e['min']=d.min(0).tolist();e['max']=d.max(0).tolist()
    ac.append(e);bb+=d.tobytes();return len(ac)-1
for n,(p,nn,c,u) in res.items():
    key=np.round(np.c_[p*2000,nn*50,u*200]).astype(int);_,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);cc=np.bincount(inv.ravel(),c)/np.bincount(inv.ravel());q=(np.clip(cc,0,1)*255).astype('u1');col=np.c_[q,q,q,np.full(len(q),255,'u1')]
    me.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=ad(p[i],'VEC3',5126,True),NORMAL=ad(nn[i],'VEC3',5126),COLOR_0=ad(np.ascontiguousarray(col),'VEC4',5121,nz=True),TEXCOORD_0=ad(u[i],'VEC2',5126)),indices=ad(inv.ravel().astype('<u2'),'SCALAR',5123),material=0)]));nodes.append(dict(mesh=len(me)-1,name=n))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=me,materials=[dict(name='bits')],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bb))]);h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4);bb+=b'\0'*(-len(bb)%4)
open(sys.argv[-1] if sys.argv[-1].endswith('.glb') else sys.argv[1],'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(bb))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(bb))+b'BIN\0'+bb);print('\nkB',len(bb)//1000)
