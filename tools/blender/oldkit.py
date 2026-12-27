"""oldkit: an ancient place, block by block (Dec 26 u). Every piece is built twice: a light copy for the game and a chipped, cracked, mossy one whose
colours, corner shadows and bumps are baked onto it. python3 tools/blender/oldkit.py <outdir> [piece ...]   -> piece .npz + pictures;  python3 oldkit.py pack <outdir>"""
import sys,os,math,random,numpy as np
OUT=sys.argv[2] if sys.argv[1]=='pack' else sys.argv[1];os.makedirs(OUT,exist_ok=True)
NAMES=['gate','wall','corner','pillar','stub','steps','floor','altar','blocks'];S=1024
def build():
    import bpy,bmesh
    from mathutils import Matrix,Vector,Euler,noise
    R=random.Random();U=lambda a,b:R.uniform(a,b)
    ST=[(.36,.34,.30),(.42,.395,.34),(.31,.305,.28),(.39,.35,.285),(.34,.34,.32)]
    class P:
        def __init__(s):s.bm=bmesh.new();s.col=s.bm.verts.layers.float_color.new('Col');s.kind=s.bm.faces.layers.int.new('k')
        def _in(s,g,M,col,k):
            tag=[]
            m={v:s.bm.verts.new(M@v.co) for v in g.verts}
            for v in m.values():v[s.col]=(*col,1)
            for f in g.faces:
                n=s.bm.faces.new([m[v] for v in f.verts]);n[s.kind]=k;n.material_index=k
            g.free()
        def block(s,x,y,z,sx,sy,sz,rz=0,rx=0,ry=0,j=.03,b=.045,k=0,col=None):
            g=bmesh.new();bmesh.ops.create_cube(g,size=1)
            for v in g.verts:v.co=Vector((v.co.x*sx+U(-j,j),v.co.y*sy+U(-j,j),v.co.z*sz+U(-j,j)*.7))
            if R.random()<.35:   # a knocked-off corner
                v=R.choice(list(g.verts));v.co*=U(.72,.88)
            bmesh.ops.bevel(g,geom=g.edges[:],offset=min(b*U(.8,1.5),min(sx,sy,sz)*.25),segments=1,profile=.5,affect='EDGES')
            t=R.choice(ST);q=U(.86,1.12);s._in(g,Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4(),col or tuple(c*q for c in t),k)
        def drum(s,x,y,z,r0,r1,h,n=11,rz=0,rx=0,ry=0):
            g=bmesh.new();bmesh.ops.create_cone(g,cap_ends=True,segments=n,radius1=r0,radius2=r1,depth=h)
            for v in g.verts:v.co+=Vector((U(-.02,.02),U(-.02,.02),U(-.015,.015)))
            bmesh.ops.bevel(g,geom=[e for e in g.edges if len(e.link_faces)==2 and any(len(f.verts)>5 for f in e.link_faces)],offset=.035,segments=1,affect='EDGES')
            t=R.choice(ST);q=U(.9,1.1);s._in(g,Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4(),tuple(c*q for c in t),0)
        def moss(s,x,y,z,r,h=.35):
            g=bmesh.new();bmesh.ops.create_icosphere(g,subdivisions=1,radius=1)
            for v in g.verts:v.co=Vector((v.co.x*r*U(.8,1.2),v.co.y*r*U(.8,1.2),v.co.z*r*h*U(.8,1.3)))
            c=R.choice([(.20,.22,.045),(.27,.27,.05),(.34,.29,.05),(.42,.20,.035)]);s._in(g,Matrix.Translation((x,y,z))@Euler((U(-.2,.2),U(-.2,.2),U(0,6))).to_matrix().to_4x4(),c,1)
        def line(s,pts,M,w=.05,d=.03):   # a carved, glowing line
            for a,b in zip(pts,pts[1:]):
                a,b=Vector((*a,0)),Vector((*b,0));e=b-a;l=e.length+w*.6;g=bmesh.new();bmesh.ops.create_cube(g,size=1);T=Matrix.Translation((a+b)/2)@Matrix.Rotation(math.atan2(e.y,e.x),4,'Z')@Matrix.Diagonal((l,w,d,1));s._in(g,M@T,(.10,.62,.95),2)
    def wallrun(p,x0,x1,top,y=0,th=.62,rz=0,hole=None,h=.42,z0=-.80,org=(0,0)):
        """rows of blocks from x0 to x1; top(x) = height there"""
        ca,sa=math.cos(rz),math.sin(rz);row=0;z=z0;last=[]
        while z<3.4:
            x=x0+(0 if row%2 else -.24);
            while x<x1:
                w=min(U(.62,1.12),x1-x+.1);cx=x+w/2
                if cx-w*.3>x0-.05 and z+h*.6<top(cx) and not(hole and hole[0]<cx<hole[1] and hole[2]<z+h/2<hole[3]):
                    a=max(x0,x);e=min(x1,x+w);mx=(a+e)/2;edge=z+h*1.7>top(mx)
                    q=.05 if edge else .015;p.block(org[0]+mx*ca-y*sa+U(-q,q)*.4,org[1]+mx*sa+y*ca+U(-q,q),z+h/2,e-a-.012,th*U(.93,1.05),h-.010,rz+U(-q,q),U(-q,q)*.6,U(-q,q)*.8)
                    if edge and z>.1:last.append((org[0]+mx*ca,org[1]+mx*sa,z+h))
                x+=w
            z+=h;row+=1
        for t in last:
            if R.random()<.75:p.moss(t[0]+U(-.15,.15),t[1]+U(-.18,.18),t[2]+.0,U(.12,.26),.32)
    def make(n):
        R.seed('old'+n);p=P()
        if n=='wall':
            wallrun(p,-2.2,2.2,lambda x:2.75-.3*abs(math.sin(x*3))-max(0,x-.1)*1.0,hole=(-.62,.30,.85,2.05))
            p.block(-.16,-.03,.86,1.25,.80,.16)
            for x,y,z in((1.7,.65,.12),(2.3,.35,.14),(1.1,-.7,.1),(2.25,-.4,.1)):p.block(x,y,z,U(.42,.6),U(.35,.5),.32,U(0,3),U(-.3,.3),U(-.3,.3))
            for k in range(7):p.moss(U(-2.1,2.2),R.choice([-.36,.36]),U(-.03,.05),U(.16,.3),.45)
        elif n=='corner':
            wallrun(p,0,2.5,lambda x:1.95-x*.52-.2*abs(math.sin(x*4)),y=0,org=(-1.0,-1.0));wallrun(p,.33,2.3,lambda x:1.75-x*.66-.15*abs(math.sin(x*5)),rz=math.pi/2,org=(-1.0,-1.0))
            for x,y in((.4,.1),(1.3,-.2),(-.2,1.1)):p.block(x,y,.12,U(.4,.6),U(.35,.5),.3,U(0,3),U(-.3,.3),U(-.3,.3))
            for k in range(6):p.moss(U(-1,1.3),-1+R.choice([-.36,.36]),.02,U(.14,.28),.45)
        elif n in('pillar','stub','gate'):
            def col(x,y,H,cap,s=1):
                p.block(x,y,-.28,1.0*s,1.0*s,.9);p.block(x,y,.24,.86*s,.86*s,.17);z=.33;k=0
                while z<H-.1:
                    h=min(U(.46,.6),H-z);r=.36*s*(1-.05*z);p.drum(x+U(-.02,.02),y+U(-.02,.02),z+h/2,r,r*.985,h-.012,rz=U(0,1));z+=h
                if cap:p.drum(x,y,z+.09,.33*s,.46*s,.18);p.block(x,y,z+.28,1.02*s,1.02*s,.2)
                return z+(.38 if cap else 0)
            if n=='pillar':
                t=col(0,0,2.75,1)
                for k in range(5):p.moss(U(-.35,.35),U(-.35,.35),t,U(.13,.26),.35)
                a=[(-.0,.22),(.12,.1),(0,-.02),(-.12,.1),(0,.22)];M=Matrix.Translation((0,-.355,1.62))@Matrix.Rotation(math.pi/2,4,'X');p.line(a,M);p.line([(0,-.02),(0,-.3)],M);p.line([(-.13,-.16),(0,-.28),(.13,-.16)],M)
            elif n=='stub':
                t=col(-.7,0,1.15,0)
                p.moss(-.7,.05,t,.26,.3);p.drum(.55,.25,.24,.35,.34,.56,rx=math.pi/2,rz=.5);p.drum(1.25,-.05,.22,.34,.33,.52,rx=math.pi/2,rz=.75);p.drum(1.9,-.5,.2,.33,.32,.5,rx=math.pi/2+.2,rz=1.2);p.block(2.55,-.9,.1,.92,.92,.2,.4,.25,.12)
                for x,y in((.5,.2),(1.2,0)):p.moss(x,y,.56,.2,.35)
            else:
                t=col(-1.35,0,2.45,1);col(1.35,0,2.45,1);p.block(.02,0,t+.20,3.95,.82,.44,j=.05,rx=0,ry=.012);p.block(-.35,0,t+.55,2.3,.7,.28,ry=.012)
                for k in range(9):p.moss(U(-1.9,1.9),U(-.3,.3),t+(.70 if k<5 else .43),U(.15,.32),.34)
                M=Matrix.Translation((.02,-.415,t+.20))@Matrix.Rotation(math.pi/2,4,'X')
                for x in(-1.2,-.6,0,.6,1.2):
                    q=R.randrange(4);A=[[(-.1,-.12),(0,.12),(.1,-.12)],[(-.1,.12),(-.1,-.1),(.1,-.1),(.1,.05)],[(0,.13),(0,-.13)],[(-.1,.1),(.1,.1),(-.1,-.1),(.1,-.1)]][q];p.line([(a+x,b) for a,b in A],M,.045)
                    if q==2:p.line([(x-.1,.03),(x+.1,.03)],M,.045)
                for s_ in(-1,1):
                    for k in range(4):p.moss(s_*1.35+U(-.55,.55),R.choice([-.5,.5]),.0,U(.15,.28),.5)
        elif n=='steps':
            for k in range(5):
                x=-1.35
                while x<1.3:
                    w=min(U(.7,1.15),1.35-x);p.block(x+w/2,.42*k-.85+.05,.155*k-.22,w-.012,.62,.62,U(-.012,.012),U(-.02,.02),U(-.02,.02));x+=w
            for s_ in(-1,1):
                for k in range(3):p.block(s_*1.62,-.75+k*.75,.16+.24*k-.3,.46,.72,1.0,U(-.03,.03),0,U(-.03,.03))
                p.block(s_*1.62,1.15,.62,.56,.56,.95)
                for k in range(3):p.moss(s_*1.55+U(-.1,.1),-.7+k*.75,.36+.24*k,U(.14,.25),.35)
            for k in range(6):p.moss(U(-1.2,1.2),.42*(k%4)-1.1,.155*(k%4)+.02-.06,U(.08,.16),.4)
        elif n=='floor':
            p.drum(0,0,-.13,.62,.62,.34,n=14)
            for r0,r1,m in((.66,1.42,8),(1.46,2.35,13)):
                for k in range(m):
                    if R.random()<.12:continue
                    a0,a1=(k+.03)/m*6.283,(k+.97)/m*6.283;am=(a0+a1)/2;g=bmesh.new();vs=[];z=U(-.035,.03)
                    for zz in(-.34,.045+z):
                        for a,r in((a0,r0),(a1,r0),(a1,r1*U(.96,1.04)),(am,r1*1.01),(a0,r1*U(.96,1.04))):vs.append(g.verts.new((math.cos(a)*r,math.sin(a)*r,zz+U(-.012,.012))))
                    g.faces.new(vs[4::-1]);g.faces.new(vs[5:]);[g.faces.new((vs[i],vs[(i+1)%5],vs[5+(i+1)%5],vs[5+i])) for i in range(5)];bmesh.ops.bevel(g,geom=g.edges[:],offset=.028,segments=1,affect='EDGES');bmesh.ops.recalc_face_normals(g,faces=g.faces[:]);t=R.choice(ST);q=U(.86,1.1);p._in(g,Matrix.Identity(4),tuple(c*q for c in t),0)
                    if R.random()<.5:p.moss(math.cos(a0)*(r1-.2),math.sin(a0)*(r1-.2),.03,U(.09,.2),.3)
            M=Matrix.Translation((0,0,.045));p.line([(.05*math.exp(.155*i*.62)*math.cos(i*.62),.05*math.exp(.155*i*.62)*math.sin(i*.62)) for i in range(24)],M,.045);p.line([(math.cos(a)*.555,math.sin(a)*.555) for a in np.linspace(0,6.283,15)],M,.035)
        elif n=='altar':
            p.block(0,0,-.2,2.3,1.35,.62);p.block(-.62,0,.42,.42,.8,.72);p.block(.62,0,.42,.42,.8,.72);p.block(0,.05,.42,.86,.5,.7);p.block(0,0,.90,2.05,1.08,.26);p.drum(.45,.05,1.10,.2,.28,.16,n=10)
            M=Matrix.Translation((0,-.205,.43))@Matrix.Rotation(math.pi/2,4,'X');p.line([(math.cos(a)*.2,math.sin(a)*.2) for a in np.linspace(0,6.283,11)],M,.045);p.line([(0,.2),(0,-.2)],M,.04);p.line([(-.17,-.1),(.17,.1)],M,.04)
            for k in range(6):p.moss(U(-.95,.3),U(-.45,.45),1.02,U(.12,.25),.3)
            for k in range(5):p.moss(U(-1.1,1.1),R.choice([-.62,.62]),.1,U(.12,.24),.4)
        elif n=='blocks':
            for k in range(8):
                a=k*2.4;r=.25+.16*k;p.block(math.cos(a)*r,math.sin(a)*r,.13+(.27 if k<2 else 0),U(.45,.75),U(.38,.55),U(.3,.4),U(0,3),U(-.35,.35),U(-.35,.35))
                if k%2:p.moss(math.cos(a)*r,math.sin(a)*r,.32,U(.14,.24),.35)
        return p.bm
    for n in (sys.argv[2:] or NAMES):
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;w=bpy.data.worlds.new('w');sc.world=w
        bm=make(n);bmesh.ops.triangulate(bm,faces=bm.faces[:]);me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free()
        def mat(name,fn):
            m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');t.links.new(e.outputs[0],o.inputs[0]);L=t.links
            def N(ty,inp={},**k):
                q=t.nodes.new(ty)
                for a,b in k.items():setattr(q,a,b)
                for a,b in inp.items():
                    if hasattr(b,'is_output'):L.new(b,q.inputs[a])
                    else:q.inputs[a].default_value=b
                return q
            L.new(fn(N),e.inputs[0]);return m
        ma=lambda N,op,a,b:N('ShaderNodeMath',{0:a,1:b},operation=op).outputs[0]
        def ramp(N,x,a,b):return N('ShaderNodeMapRange',{0:x,1:a,2:b},interpolation_type='SMOOTHSTEP').outputs[0]
        def mixc(N,f,a,b,bt='MIX'):q=N('ShaderNodeMix',data_type='RGBA',blend_type=bt);
        def mixc(N,f,a,b,bt='MIX'):
            q=N('ShaderNodeMix',{},data_type='RGBA',blend_type=bt)
            for i,v in((0,f),(6,a),(7,b)):
                if hasattr(v,'is_output'):q.id_data.links.new(v,q.inputs[i])
                else:q.inputs[i].default_value=v
            return q.outputs[2]
        def ao(N,c,d,k):
            a=N('ShaderNodeAmbientOcclusion',{'Distance':d},samples=8).outputs[1];return mixc(N,1.0,c,N('ShaderNodeCombineColor',{0:ma(N,'POWER',a,k*.85),1:ma(N,'POWER',a,k),2:ma(N,'POWER',a,k*1.12)}).outputs[0],'MULTIPLY')
        def stone(N):
            co=N('ShaderNodeTexCoord').outputs[3];c=N('ShaderNodeAttribute',attribute_name='Col').outputs[0];n1=N('ShaderNodeTexNoise',{'Vector':co,'Scale':1.7,'Detail':5}).outputs[0];n2=N('ShaderNodeTexNoise',{'Vector':co,'Scale':9,'Detail':6,'Roughness':.65}).outputs[0];n3=N('ShaderNodeTexNoise',{'Vector':co,'Scale':3.1,'Detail':3}).outputs[0]
            c=mixc(N,ramp(N,n1,.35,.65),c,mixc(N,1.0,c,(1.18,1.13,1.02,1),'MULTIPLY'));c=mixc(N,ma(N,'MULTIPLY',ramp(N,n2,.42,.68),.55),c,mixc(N,1.0,c,(.66,.63,.60,1),'MULTIPLY'))
            v=N('ShaderNodeTexVoronoi',{'Vector':N('ShaderNodeVectorMath',{0:co,1:N('ShaderNodeTexNoise',{'Vector':co,'Scale':5}).outputs[1]},operation='ADD').outputs[0],'Scale':2.0},feature='DISTANCE_TO_EDGE').outputs[0];c=mixc(N,ma(N,'MULTIPLY',ma(N,'SUBTRACT',1.0,ramp(N,v,.0,.022)),.62),c,(.12,.10,.085,1))
            li=N('ShaderNodeTexNoise',{'Vector':co,'Scale':5.5,'Detail':8,'Roughness':.7}).outputs[0];c=mixc(N,ma(N,'MULTIPLY',ramp(N,li,.60,.66),.75),c,(.66,.63,.50,1))
            nz=N('ShaderNodeSeparateXYZ',{0:N('ShaderNodeNewGeometry').outputs[1]}).outputs[2];zz=N('ShaderNodeSeparateXYZ',{0:N('ShaderNodeNewGeometry').outputs[0]}).outputs[2]
            mk=ma(N,'ADD',ma(N,'MULTIPLY',nz,.30),ma(N,'ADD',n3,ma(N,'MULTIPLY',n2,.35)));mk=ramp(N,ma(N,'SUBTRACT',mk,ma(N,'MULTIPLY',ramp(N,zz,.0,.9),.10)),.70,.90)
            c=mixc(N,mk,c,mixc(N,ramp(N,n1,.45,.62),(.20,.22,.05,1),(.38,.24,.045,1)));c=mixc(N,ma(N,'MULTIPLY',ma(N,'SUBTRACT',1.0,ramp(N,zz,-.1,.38)),.45),c,(.17,.14,.08,1));return ao(N,c,.55,1.25)
        def moss(N):
            co=N('ShaderNodeTexCoord').outputs[3];c=N('ShaderNodeAttribute',attribute_name='Col').outputs[0];n=N('ShaderNodeTexNoise',{'Vector':co,'Scale':16,'Detail':5,'Roughness':.7}).outputs[0];return ao(N,mixc(N,ramp(N,n,.35,.65),mixc(N,1.0,c,(.55,.55,.5,1),'MULTIPLY'),mixc(N,1.0,c,(1.5,1.4,1.2,1),'MULTIPLY')),.3,1.0)
        def glow(N):return N('ShaderNodeRGB').outputs[0]
        MS=[mat('stone',stone),mat('moss',moss),mat('glow',glow)];MS[2].node_tree.nodes['Color' if 'Color' in MS[2].node_tree.nodes else 'RGB'].outputs[0].default_value=(.10,.62,.95,1)
        for m in MS:me.materials.append(m)
        hi=bpy.data.objects.new('hi',me);sc.collection.objects.link(hi)
        lo=bpy.data.objects.new('lo',me.copy());sc.collection.objects.link(lo)
        # the chipped copy
        s1=hi.modifiers.new('s','SUBSURF');s1.subdivision_type='SIMPLE';s1.levels=s1.render_levels=3;tx=bpy.data.textures.new('a','CLOUDS');tx.noise_scale=.32;tx.noise_depth=4;d=hi.modifiers.new('d','DISPLACE');d.texture=tx;d.strength=.055;d.mid_level=.5;d.texture_coords='LOCAL'
        tx=bpy.data.textures.new('b','CLOUDS');tx.noise_scale=.07;tx.noise_depth=2;d=hi.modifiers.new('e','DISPLACE');d.texture=tx;d.strength=.016;d.mid_level=.5;d.texture_coords='LOCAL'
        lm=bpy.data.materials.new('lo');lm.use_nodes=True;lo.data.materials.clear();lo.data.materials.append(lm);lo.data.polygons.foreach_set('material_index',[0]*len(lo.data.polygons))
        bpy.context.view_layer.objects.active=lo;lo.select_set(True);hi.select_set(False);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');lo.data.uv_layers.new(name='u') if not lo.data.uv_layers else 0;bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0035);bpy.ops.object.mode_set(mode='OBJECT')
        t=lm.node_tree.nodes.new('ShaderNodeTexImage');lm.node_tree.nodes.active=t;b=sc.render.bake;b.use_selected_to_active=True;b.cage_extrusion=.05;b.max_ray_distance=.11;b.margin=6;hi.select_set(True);px={}
        gm=bpy.data.meshes.new('g');gm.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);
        for ty,k in(('EMIT','color'),('NORMAL','normal')):
            im=bpy.data.images.new(k,S,S,float_buffer=False);im.colorspace_settings.name='sRGB' if k=='color' else 'Non-Color';t.image=im;sc.cycles.samples=8 if k=='color' else 2;bpy.ops.object.bake(type=ty,use_selected_to_active=True,cage_extrusion=.05,max_ray_distance=.11,margin=6);im.filepath_raw=OUT+'/'+n+'_'+k+'.png';im.file_format='PNG';im.save()
        def dump(o):
            m=o.data;m.calc_loop_triangles();L=np.array([l for t_ in m.loop_triangles for l in t_.loops]);vi=np.array([l.vertex_index for l in m.loops])[L];co=np.array([v.co for v in m.vertices])[vi];uv=np.array([q.uv for q in m.uv_layers.active.data])[L]
            f=co.reshape(-1,3,3);nn=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;ln=np.array([c.normal for c in m.corner_normals] if hasattr(m,'corner_normals') and len(m.corner_normals) and hasattr(m.corner_normals[0],'normal') else [c.vector for c in m.corner_normals])[L]
            V=np.c_[co[:,0],co[:,2],-co[:,1],ln[:,0],ln[:,2],-ln[:,1],uv[:,0],1-uv[:,1]].round(5);q,inv=np.unique(V,axis=0,return_inverse=True);return q.astype(np.float32),inv.ravel()
        a=dump(lo);bpy.ops.object.select_all(action='DESELECT');dc=lo.modifiers.new('x','DECIMATE');dc.ratio=.26;dc.delimit={'UV'};lo.select_set(True);bpy.context.view_layer.objects.active=lo;bpy.ops.object.modifier_apply(modifier='x');f=dump(lo)
        np.savez(OUT+'/'+n+'.npz',v=a[0],i=a[1],fv=f[0],fi=f[1]);print(n,len(a[1])//3,len(f[1])//3,flush=True)
def pack():
    import cv2,json,struct
    C=np.zeros((3*S,3*S,3),np.uint8);NM=np.zeros((3*S//2,3*S//2,3),np.uint8);bv=[];acc=[];ms=[];nd=[];geo=b''
    def add(a,t):
        nonlocal geo
        geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
    for q,n in enumerate(NAMES):
        x,y=q%3*S,q//3*S;C[y:y+S,x:x+S]=cv2.imread(f'{OUT}/{n}_color.png');NM[y//2:(y+S)//2,x//2:(x+S)//2]=cv2.resize(cv2.imread(f'{OUT}/{n}_normal.png'),(S//2,S//2),interpolation=cv2.INTER_AREA);Z=np.load(f'{OUT}/{n}.npz')
        for vk,ik,suf in(('v','i',''),('fv','fi','_far')):
            V=Z[vk];I=Z[ik].astype('<u2' if len(V)<65535 else '<u4');A=[];uv=(V[:,6:8]*S+[x,y])/(3*S)
            for a,ty in((V[:,:3],'VEC3'),(V[:,3:6],'VEC3'),(uv.astype(np.float32),'VEC2')):
                a=np.ascontiguousarray(a);e=dict(bufferView=add(a,34962),componentType=5126,count=len(a),type=ty)
                if not A:e.update(min=a.min(0).tolist(),max=a.max(0).tolist())
                acc.append(e);A.append(len(acc)-1)
            acc.append(dict(bufferView=add(I,34963),componentType=5123 if I.dtype==np.dtype('<u2') else 5125,count=I.size,type='SCALAR'));nd.append(dict(mesh=len(ms),name='old_'+n+suf));ms.append(dict(name='old_'+n+suf,primitives=[dict(attributes=dict(POSITION=A[0],NORMAL=A[1],TEXCOORD_0=A[2]),indices=len(acc)-1,material=0)]))
    from PIL import Image
    Image.fromarray(C[...,::-1]).save('models/oldkit_color.webp',quality=82,method=5);Image.fromarray(NM[...,::-1]).save('models/oldkit_normal.webp',quality=80,method=5)
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb
    j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nd))))],nodes=nd,meshes=ms,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri='oldkit_color.webp'),dict(uri='oldkit_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1),doubleSided=True)])
    packglb.wr('models/oldkit.glb',j,geo);packglb.glb('models/oldkit.glb')
pack() if sys.argv[1]=='pack' else build()
