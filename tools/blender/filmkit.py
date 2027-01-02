# Jan 1 y: pieces for the film trailheads -> models/filmkit.glb. Big cracked boulders, a fallen mossy log, bare branches, leaf piles, stones, and a thick soft snow cap for each.
# uv: x = light in the hollows (0..1), y = moss / kind. Snow: x = thickness in metres (the shader lets it grow)
import bpy,bmesh,sys,math,json,struct,random,numpy as np
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
OUT=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True);KIT={}
def mesh(v,f):
    me=bpy.data.meshes.new('m');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);return o
def dec(o,n):
    k=len(o.data.polygons)
    bpy.context.view_layer.objects.active=o;t=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');k=len(o.data.polygons);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/k);bpy.ops.object.modifier_apply(modifier='d')
def arr(o):
    me=o.data;n=len(me.vertices);P=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',P);N=np.zeros(n*3,np.float32);me.vertices.foreach_get('normal',N);I=np.array([tuple(p.vertices) for p in me.polygons],np.uint32);return P.reshape(-1,3),N.reshape(-1,3),I
def ao(P,N,I,src=None,R=1.,K=40,ground=None):
    T=BVHTree.FromPolygons([tuple(p) for p in(src or (P,I))[0]],[tuple(map(int,t)) for t in(src or (P,I))[1]]);rng=random.Random(1);D=[]
    for i in range(K):
        u,a=(i+.5)/K,i*2.39996;z=u;r=math.sqrt(1-z*z);D.append((r*math.cos(a),r*math.sin(a),z))
    o=np.zeros(len(P),np.float32)
    for i,(p,n) in enumerate(zip(P,N)):
        n=Vector(n);p=Vector(p)+n*.012;w=h=0
        for d in D:
            d=Vector(d);c=d.dot(n)*.7+.3*max(d.z,0)+.05
            if c<=0:continue
            w+=c;q=T.ray_cast(p,d,R);
            if q[0] is None:h+=c
            else:h+=c*.55*min(1,q[3]/R)
        o[i]=h/max(w,1e-5)
    return o
def put(name,P,N,uv,I):KIT[name]=(P.astype(np.float32),N.astype(np.float32),uv.astype(np.float32),I.astype(np.uint32));print(name,len(P),len(I),P.min(0).round(2),P.max(0).round(2),flush=True)
fb=lambda p,s,o=4:noise.fractal(Vector(p)*s,1.,2.1,o,noise_basis='PERLIN_ORIGINAL')
def cap(name,P,N,I,thick,lo=.30):
    # the upward faces, lifted into a soft cushion; the rim is tucked into the stone
    nz=np.zeros(len(P));A=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);l=np.linalg.norm(A,axis=1)+1e-9;fz=A[:,2]/l;F=I[fz>lo]
    if not len(F):return
    u,ix=np.unique(F,return_inverse=True);F=ix.reshape(-1,3);Q=P[u].copy();bm=bmesh.new();vs=[bm.verts.new(q) for q in Q]
    for f in F:
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
    bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True);bm.verts.ensure_lookup_table();bm.verts.index_update();n=len(bm.verts);E=np.array([v.is_boundary for v in bm.verts]);X=np.array([v.co for v in bm.verts]);d=np.where(E,0,9.)
    ne=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    for _ in range(14):
        for i in range(n):
            for j in ne[i]:d[i]=min(d[i],d[j]+np.linalg.norm(X[i]-X[j]))
    t=thick*(1-np.exp(-d/(thick*1.1)));Y=X.copy()
    for _ in range(16):Y=np.array([X[i] if E[i] else Y[i]*.35+np.mean(Y[ne[i]],0)*.65 for i in range(n)])
    Y[:,2]=np.maximum(Y[:,2],X[:,2])+t;Y[E,2]-=.03
    F=np.array([[v.index for v in f.verts] for f in bm.faces]);G_=np.cross(Y[F[:,1]]-Y[F[:,0]],Y[F[:,2]]-Y[F[:,0]])[:,2]<0;F[G_]=F[G_][:,::-1];me=mesh([tuple(y) for y in Y],[tuple(map(int,f)) for f in F]);P2,N2,I2=arr(me);put(name,P2,N2,np.c_[t,np.zeros(n)],I2)
def boulder(name,seed,S,n,tris):
    rng=random.Random(seed);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1);V=np.array([v.co for v in bm.verts]);F=[[v.index for v in f.verts] for f in bm.faces];V*=np.array(S)
    for _ in range(n):   # big flat breaks
        d=np.array([rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,.55)]);d/=np.linalg.norm(d);e=np.linalg.norm(d*np.array(S))*rng.uniform(.58,.90);k=V@d-e;V-=np.outer(np.maximum(k,0)*.94,d)
    L=V/np.linalg.norm(V,axis=1,keepdims=True)
    o=Vector((seed*3.1,0,0))
    for i,p in enumerate(V):
        q=Vector(p)+o;ds,_=noise.voronoi(q*1.05+Vector((0,0,0))+noise.noise_vector(q*1.7)*.22);w=ds[1]-ds[0];cr=-.115*math.exp(-w*w*260);st=.045*(abs(((p[2]*2.6+noise.noise(q*.8)*.9)%1)-.5)*2-.5)
        V[i]=p+L[i]*(cr+st+fb(q,1.3)*.075+fb(q,5.)*.022)
    V[:,2]=V[:,2]-V[:,2].min()-.28*S[2];o_=mesh([tuple(v) for v in V],F);dec(o_,tris);P,N,I=arr(o_);a=ao(P,N,I,R=1.2);a*=np.clip(.55+P[:,2]*1.1,.5,1);ms=np.clip((N[:,2]-.25)*1.2+np.array([noise.noise(Vector(p)*1.4) for p in P])*.9,0,1);put(name,P,N,np.c_[a,ms],I);cap(name+'_snow',P,N,I,.24*max(S)**.5,.16)
boulder('boulder_a',3,(1.75,1.35,1.25),11,2600);boulder('boulder_b',8,(1.15,1.0,.85),9,1700);boulder('boulder_c',14,(1.0,.72,1.35),9,1500)
def log():
    rng=random.Random(5);V=[];F=[];NR,NS=70,40;L=4.6
    for i in range(NR+1):
        t=i/NR;x=(t-.5)*L;r=.34*(1-.22*t)*(1+.05*noise.noise(Vector((x*1.3,3,0))));cy=.10*math.sin(t*3.1)
        for k in range(NS):
            a=k/NS*6.28319;q=Vector((x*.55,math.cos(a)*1.0,math.sin(a)*1.0));g=abs(noise.noise(Vector((x*.35,math.cos(a)*3.2,math.sin(a)*3.2))))*.16+fb(q,3.)*.05;V.append((x+(rng.uniform(-.05,.05) if i in(0,NR) else 0),cy+math.cos(a)*r*(.92+g),.30+math.sin(a)*r*(.92+g)))
    for i in range(NR):
        for k in range(NS):a=i*NS+k;b=i*NS+(k+1)%NS;F.append((a,b,b+NS,a+NS))
    for e,i in((0,0),(1,NR)):
        b0=i*NS;prev=list(range(b0,b0+NS))
        for ring,(rr_,dx) in enumerate([(.80,.0),(.62,.10),(.35,.22)]):
            c=np.mean([V[j] for j in range(b0,b0+NS)],0);st=len(V)
            for j in range(NS):p=np.array(V[b0+j]);q=c+(p-c)*rr_;V.append((q[0]+(dx if e==0 else -dx),q[1],q[2]))
            cur=list(range(st,st+NS))
            for k in range(NS):f=(prev[k],cur[k],cur[(k+1)%NS],prev[(k+1)%NS]);F.append(f if e==0 else f[::-1])
            prev=cur
        F.append(tuple(prev[::-1] if e==0 else prev))
    o=mesh(V,F);m=o.data;bpy.context.view_layer.objects.active=o;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();dec(o,1900);P,N,I=arr(o);a=ao(P,N,I,R=.6)*np.clip(.45+P[:,2]*1.5,.4,1);ms=np.clip((N[:,2]-.05)*1.3+np.array([noise.noise(Vector(p)*1.8) for p in P])*.8,0,1);put('log',P,N,np.c_[a,ms],I);cap('log_snow',P,N,I,.17,.30)
log()
def branches(name,seed,cnt):
    rng=random.Random(seed);V=[];F=[]
    def tube(p,d,L,r,dep):
        NS=5;n=6;P=[Vector(p)];d=Vector(d).normalized()
        for i in range(n):d=(d+Vector((rng.uniform(-.24,.24),rng.uniform(-.24,.24),rng.uniform(-.14,.10)))).normalized();P.append(P[-1]+d*L/n);P[-1].z=max(P[-1].z,.012)
        b=len(V)
        for i,q in enumerate(P):
            e=(P[min(i+1,n)]-P[max(i-1,0)]).normalized();a=e.orthogonal().normalized();c=e.cross(a);R=r*(1-.8*i/n)+.002
            for k in range(NS):t=k/NS*6.28319;V.append(tuple(q+(a*math.cos(t)+c*math.sin(t))*R))
        for i in range(n):
            for k in range(NS):a=b+i*NS+k;c=b+i*NS+(k+1)%NS;F.append((a,c,c+NS,a+NS))
        if dep:
            for i in range(1,n):
                if rng.random()<.8:e=(P[i+1]-P[i]).normalized() if i<n else d;s=e.cross(Vector((0,0,1)))*(1 if i%2 else -1);tube(P[i],e+s*rng.uniform(.5,1.1)+Vector((0,0,rng.uniform(0,.35))),L*rng.uniform(.28,.5),r*.45,dep-1)
    for i in range(cnt):a=rng.uniform(0,6.28);tube((rng.uniform(-.5,.5),rng.uniform(-.5,.5),.03),(math.cos(a),math.sin(a),.05),rng.uniform(1.0,1.9),rng.uniform(.018,.034),2)
    o=mesh(V,F);P,N,I=arr(o);I=np.concatenate([I[:,[0,1,2]],I[:,[0,2,3]]]);put(name,P,N,np.c_[np.clip(.5+P[:,2]*3,.5,1),np.zeros(len(P))],I)
branches('sticks_a',2,3);branches('sticks_b',6,2)
MAP=[(0,.02),(.08,.18),(.16,.40),(.26,.26),(.36,.50),(.46,.30),(.58,.42),(.66,.20),(.82,.16),(1,0)];OVL=[(0,.02),(.15,.20),(.38,.30),(.65,.22),(1,0)]
def leaves(name,seed,n,R,h):
    rng=random.Random(seed);V=[];F=[];UV=[];NO=[]
    for i in range(n):
        r=R*rng.random()**.62;a=rng.uniform(0,6.28);z=h*math.exp(-(r/R)**2*3.2)*rng.uniform(.15,1)+.012;p=Vector((math.cos(a)*r,math.sin(a)*r,z));y=rng.uniform(0,6.28);up=Vector((rng.gauss(0,.35),rng.gauss(0,.35),1)).normalized();d=Vector((math.cos(y),math.sin(y),0));d=(d-up*d.dot(up)).normalized();s=d.cross(up);l=rng.uniform(.085,.15);o=MAP if rng.random()<.55 else OVL;c=rng.random();fo=rng.uniform(.25,.7);curl=rng.uniform(-.2,.35);sh=.45+.55*min(1,z/(h*.7+.01)) if h>.04 else 1
        for sg in(1,-1):
            b=len(V)
            for t,w in o:
                m=p+d*l*(t-.5)+up*l*curl*(t-.5)**2*2;V+=[tuple(m),tuple(m+s*sg*w*l+up*w*l*fo)];nn=(up-s*sg*fo).normalized();NO+=[nn,nn];UV+=[(sh,c)]*2
            for j in range(len(o)-1):q=b+j*2;F+=[(q,q+2,q+3),(q,q+3,q+1)] if sg<0 else [(q,q+3,q+2),(q,q+1,q+3)]
    put(name,np.array(V),np.array([tuple(q) for q in NO]),np.array(UV),np.array(F))
leaves('leaves_a',1,46,.75,.05);leaves('leaves_b',4,70,.55,.16)
def stones(name,seed,n):
    rng=random.Random(seed);V=[];F=[]
    for i in range(n):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);s=rng.uniform(.04,.15)*(1.6 if i<2 else 1);S=np.array([rng.uniform(.8,1.3),rng.uniform(.7,1.1),rng.uniform(.45,.75)])*s;X=np.array([v.co for v in bm.verts])
        for _ in range(6):d=np.array([rng.gauss(0,1) for _ in range(3)]);d/=np.linalg.norm(d);k=X@d-rng.uniform(.62,.85);X-=np.outer(np.maximum(k,0),d)
        r=.75*rng.random()**.6;a=rng.uniform(0,6.28);X=X*S+np.array([math.cos(a)*r,math.sin(a)*r,S[2]*.45]);b=len(V);V+=[tuple(x) for x in X];F+=[tuple(v.index+b for v in f.verts) for f in bm.faces]
    o=mesh(V,F);P,N,I=arr(o);put(name,P,N,np.c_[np.clip(.5+P[:,2]*5,.5,1),np.array([noise.noise(Vector(p)*3)*.5+.2 for p in P]).clip(0,1)],I)
stones('stones_a',3,11)
# old signposts: a hewn post and a split plank that points to +x (words stand at +-.042 from the middle, as on the first ones)
def plank(name,seed,pts,th,nx,ny,tris,snow,rough=.006):
    # pts: outline in x,z (z up); a grid cut by it, thick, grooves along the grain, cracks at the ends
    rng=random.Random(seed);from matplotlib.path import Path
    P=Path(pts);x0,x1=min(p[0] for p in pts),max(p[0] for p in pts);z0,z1=min(p[1] for p in pts),max(p[1] for p in pts);X=np.linspace(x0,x1,nx);Z=np.linspace(z0,z1,ny);V=[];F=[];ID={}
    E=np.array(pts+[pts[0]]);
    def edge(x,z):
        d=9.
        for a,b in zip(E[:-1],E[1:]):t=np.clip(np.dot([x-a[0],z-a[1]],b-a)/max(np.dot(b-a,b-a),1e-9),0,1);q=a+(b-a)*t;d=min(d,math.hypot(x-q[0],z-q[1]))
        return d
    for sd in(0,1):
        for j,z in enumerate(Z):
            for i,x in enumerate(X):
                ins=P.contains_point((x,z),radius=1e-6);d=edge(x,z);xx,zz=x,z
                if not ins:
                    b=None
                    for a_,b_ in zip(E[:-1],E[1:]):t=np.clip(np.dot([x-a_[0],z-a_[1]],b_-a_)/max(np.dot(b_-a_,b_-a_),1e-9),0,1);q=a_+(b_-a_)*t;k=math.hypot(x-q[0],z-q[1]);b=(k,q) if b is None or k<b[0] else b
                    xx,zz=b[1];d=0
                r=th*(1-.55*math.exp(-d*d/(.012**2)))-abs(noise.noise(Vector((xx*2.2+seed,zz*26,sd*5.))))*rough;e=min(xx-x0,x1-xx);cr=noise.noise(Vector((xx*1.1,zz*11+seed*3,7.)));
                if abs(cr)<.045 and e<.22:r-=.018*(1-e/.22)
                w=.004*noise.noise(Vector((xx*9,zz*9,sd)));ID[sd,j,i]=len(V);V.append((xx+w,(r if sd==0 else -r),zz+w))
    for sd in(0,1):
        for j in range(ny-1):
            for i in range(nx-1):
                q=(ID[sd,j,i],ID[sd,j,i+1],ID[sd,j+1,i+1],ID[sd,j+1,i]);F.append(q if sd==1 else q[::-1])
    rim=[(0,i) for i in range(nx)]+[(j,nx-1) for j in range(1,ny)]+[(ny-1,i) for i in range(nx-2,-1,-1)]+[(j,0) for j in range(ny-2,0,-1)]
    for a_,b_ in zip(rim,rim[1:]+rim[:1]):F.append((ID[0,a_[0],a_[1]],ID[0,b_[0],b_[1]],ID[1,b_[0],b_[1]],ID[1,a_[0],a_[1]]))
    o=mesh(V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0015);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();dec(o,tris);P2,N,I=arr(o);a=ao(P2,N,I,R=.08);put(name,P2,N,np.c_[np.clip(a*1.1,.3,1),np.clip((N[:,2]-.4)*.9+noise_(P2)*.5,0,1)],I)
    if snow:
        # a soft ridge of snow along the upper edge
        n=26;xs=np.linspace(x0+.05,x1-.07,n);W=[];G_=[];T=[]
        for i,x in enumerate(xs):
            top=max([z for z in np.linspace(z0,z1,80) if P.contains_point((x,z))] or [z1]);h=.045*(1-abs(i/(n-1)*2-1)**6)*(.8+.35*noise.noise(Vector((x*6,seed,0))))
            for k in range(7):t=k/6*math.pi;c=math.cos(t);q=math.sin(t);W.append((x,c*(th+.012),top-.012+q*h));T.append(q*h)
        for i in range(n-1):
            for k in range(6):a=i*7+k;G_.append((a,a+1,a+8,a+7))
        o=mesh(W,G_);P3,N3,I3=arr(o);fl=N3[:,2].mean()<0;I3=np.concatenate([I3[:,[0,1,2]],I3[:,[0,2,3]]]);put(name+'_snow',P3,-N3 if fl else N3,np.c_[T,np.zeros(len(T))],I3[:,::-1] if fl else I3)
noise_=lambda P:np.array([noise.noise(Vector(p)*6) for p in P])
plank('sign_arrow',3,[(-.33,-.105),(-.30,-.02),(-.34,.03),(-.31,.118),(.30,.128),(.70,.120),(.735,.155),(.905,.0),(.735,-.150),(.70,-.118),(.10,-.128)],.037,72,18,820,1)
def post():
    V=[];F=[];NR,NS=34,20;rng=random.Random(9);top=1.98
    for i in range(NR+1):
        t=i/NR;z=-.25+t*(top+.25);r=.082*(1-.10*t)+.02*math.exp(-max(z,0)*9)
        for k in range(NS):a=k/NS*6.28319;c,s=math.cos(a),math.sin(a);m=max(abs(c),abs(s));rr_=r*(.55/m+.45*1.06)*(1+.06*noise.noise(Vector((c*2.,s*2.,z*.8))))-abs(noise.noise(Vector((c*7,s*7,z*.9))))*.010;zz=z+(.0 if i<NR else .05*(c*.5+.2));V.append((c*rr_,s*rr_,zz))
    for i in range(NR):
        for k in range(NS):a=i*NS+k;b=i*NS+(k+1)%NS;F.append((a,b,b+NS,a+NS))
    F.append(tuple(range(NR*NS,NR*NS+NS)));o=mesh(V,F);dec(o,900);P,N,I=arr(o);put('sign_post',P,N,np.c_[np.clip(.55+P[:,2]*.8,.5,1),np.clip(.9-P[:,2]*2.2+noise_(P)*.5,0,1)*.9],I)
    W=[];T=[];G=[];n=9;m=14
    for i in range(n):
        q=i/(n-1)*math.pi/2
        for k in range(m):a=k/m*6.28319;r=.108*math.cos(q)*(1+.08*math.sin(a*3));h=.10*math.sin(q);W.append((math.cos(a)*r,math.sin(a)*r,top-.005+h+(.05*(math.cos(a)*.5+.2)*math.cos(q))));T.append(h+.01)
    for i in range(n-1):
        for k in range(m):a=i*m+k;b=i*m+(k+1)%m;G.append((a,b,b+m,a+m))
    o=mesh(W,G);P,N,I=arr(o);I=np.concatenate([I[:,[0,1,2]],I[:,[0,2,3]]]);put('sign_post_snow',P,N,np.c_[T,np.zeros(len(T))],I)
post()
# glb (y up)
buf=b'';acc=[];bv=[];ms=[];nd=[]
def add(a,t):
    global buf
    buf+=b'\0'*(-len(buf)%4);bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=t));buf+=a.tobytes();return len(bv)-1
for k,(P,N,U,I) in KIT.items():
    R=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]].astype('<f4');p=R(P);b=len(acc);I=I.astype('<u4').ravel()
    acc+=[dict(bufferView=add(p,34962),componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),dict(bufferView=add(R(N),34962),componentType=5126,count=len(p),type='VEC3'),dict(bufferView=add(U.astype('<f4'),34962),componentType=5126,count=len(p),type='VEC2'),dict(bufferView=add(I,34963),componentType=5125,count=len(I),type='SCALAR')]
    ms.append(dict(name=k,primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3)]));nd.append(dict(name=k,mesh=len(ms)-1))
buf+=b'\0'*(-len(buf)%4);j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nd))))],nodes=nd,meshes=ms,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(buf))])).encode();j+=b' '*(-len(j)%4)
open(OUT,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf);print('glb',28+len(j)+len(buf))
np.savez_compressed('/home/claude/film/kit.npz',**{k+'_'+n:a for k,v in KIT.items() for n,a in zip('pnui',v)})
