"""Dec 22 f: LEAFKIT. Folded-paper broadleaf trees for autumn (maple, oak, birch, twin birch, young tree, old leaning tree), built from scratch.
   Crown = clumps of flat-folded paper (faceted balls, faces hidden inside a neighbour removed) with folded leaves standing off them; trunk and limbs = tapered tubes.
   uv.x says what a corner is: 0.25 leaf, 0.75 brown bark, 0.95 white birch bark. The game colours them (AUTUMN in index.html).
   Out: models/leafkit.glb (<name>, <name>_far) and models/leafimp.webp (8 views of each, 16 tiles a row).   python3 tools/blender/leafkit.py [preview]"""
import bpy,sys,os,math,json,numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));OUT=ROOT+'/models/';PRE='preview' in sys.argv
T=192   # tile size
def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=bpy.context.object;m=o.data
    v=np.array([p.co[:] for p in m.vertices]);f=[tuple(p.vertices) for p in m.polygons];bpy.data.objects.remove(o);return v,f
bpy.ops.wm.read_factory_settings(use_empty=True);ICO={1:ico(1),2:ico(2)}
class B:
    def __init__(s):s.v=[];s.f=[];s.u=[]
    def add(s,v,f,u):
        o=len(s.v);s.v+= [tuple(map(float,p)) for p in v];s.f+=[tuple(o+i for i in q) for q in f];s.u+=[u]*len(v)
def tube(b,pts,rad,n,u,rng):
    pts=[np.array(p,float) for p in pts];R=[]
    for i,p in enumerate(pts):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];d/=np.linalg.norm(d)+1e-9;a=np.cross(d,[0.3,0.9,0.1]);a/=np.linalg.norm(a);c=np.cross(d,a)
        w=rng.uniform(-.25,.25);R.append([p+(a*math.cos(k/n*2*math.pi+w)+c*math.sin(k/n*2*math.pi+w))*rad[i]*rng.uniform(.88,1.12) for k in range(n)])
    v=[q for r in R for q in r];f=[]
    for i in range(len(R)-1):
        for k in range(n):
            a=i*n+k;c=i*n+(k+1)%n;f+=[(a,c,c+n),(a,c+n,a+n)]
    v.append(pts[-1]);t=len(v)-1;f+=[((len(R)-1)*n+k,(len(R)-1)*n+(k+1)%n,t) for k in range(n)];b.add(v,f,u)
def leaf(b,p,out,size,rng):
    """one folded leaf: a pointed diamond creased along its middle"""
    out=out/np.linalg.norm(out);side=np.cross(out,rng.normal(size=3));side/=np.linalg.norm(side)+1e-9;up=np.cross(side,out)
    L=size*rng.uniform(.8,1.25);W=L*rng.uniform(.36,.5);fold=L*rng.uniform(.10,.2)
    v=[p-out*L*.12,p+out*L*.42+side*W-up*fold,p+out*L*.5+up*fold*.7,p+out*L*.42-side*W-up*fold,p+out*L]
    b.add(v,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],.25)
def tree(sp,seed,lod):
    rng=np.random.default_rng(seed);b=B();S=SPEC[sp];bark=.95 if S.get('birch') else .75;n=[7,5][lod]
    trunks=S['trunks'];cl=[]
    for ti,(base,path,r0) in enumerate(trunks):
        pts=[(0,0,-.35)]+path;pts=[np.array(base+(0,))+np.array(p) for p in pts];rad=[r0*1.5,r0*1.15]+[r0*(1-.8*i/(len(path)-1)) for i in range(1,len(path))];tube(b,pts,rad,n,bark,rng)
        if S.get('roots'):
            for k in range(S['roots']):
                a=k/S['roots']*6.283+rng.uniform(-.3,.3);d=np.array([math.cos(a),math.sin(a),0]);p=np.array(base+(0,));tube(b,[p+[0,0,r0*1.6],p+d*r0*1.5+[0,0,.12],p+d*r0*3.2+[0,0,-.22]],[r0*.6,r0*.42,r0*.12],4,bark,rng)
        TOP=pts
        for c in S['clumps']:
            if c.get('t',0)!=ti:continue
            cl.append(c)
    P=[];rs=np.random.default_rng(seed+5)
    for c in cl:
        p=np.array(c['p'],float)+rs.normal(size=3)*c.get('j',.12);P.append((p,c['r']*rs.uniform(.92,1.1),c.get('sq',.78)))
        tp=S['trunks'][c.get('t',0)];pts=[np.array(tp[0]+(0,))+np.array(q) for q in tp[1]]
        q=min(pts[1:],key=lambda q:np.linalg.norm((q-p)*[1,1,1.0])+(2 if q[2]>p[2]-.25 else 0))   # a limb from the trunk point below it
        if np.linalg.norm(p-q)>.7 and lod==0 or np.linalg.norm(p-q)>1.3:
            m=(p+q)/2+np.array([0,0,-.18]);tube(b,[q,m,p],[tp[2]*.42,tp[2]*.3,tp[2]*.12],[5,3][lod],bark,rng)
    for i,(p,r,sq) in enumerate(P):
        V,F=ICO[2 if lod==0 else 1];q=Matrix.Rotation(rng.uniform(0,6.28),3,'Z')@Matrix.Rotation(rng.uniform(-.5,.5),3,'X');v=V@np.array(q).T
        v=v*(r*rng.uniform(.84,1.14,size=(len(v),1)));v[:,2]*=sq;low=v[:,2]<0;v[low,2]*=.72;v=v+p
        inside=lambda x:any(((x-pp)/np.array([rr,rr,rr*ss])@((x-pp)/np.array([rr,rr,rr*ss])))<.62 for k,(pp,rr,ss) in enumerate(P) if k!=i)
        f=[t for t in F if not inside(v[list(t)].mean(0))];use=sorted({a for t in f for a in t});mp={a:k for k,a in enumerate(use)}
        b.add(v[use],[tuple(mp[a] for a in t) for t in f],.25)
        nl=int(S['leaves']*r*r*([1.7,.45][lod]))
        for k in range(nl):
            d=rng.normal(size=3);d/=np.linalg.norm(d);d[2]=d[2]*.8+.05;x=p+d*np.array([r,r,r*sq])*.93
            if inside(x+d*.1):continue
            leaf(b,x,d*[1,1,.7]+np.array([0,0,-.28])+rng.normal(size=3)*.22,S['ls']*([1,1.5][lod]),rng)
    return b
def ring(n,R,z,r,ph=0,**k):return [dict(p=(math.cos(ph+i/n*6.283)*R,math.sin(ph+i/n*6.283)*R,z),r=r,**k) for i in range(n)]
SPEC={
 'maple':dict(trunks=[((0,0),[(0,0,.3),(.05,.04,1.3),(-.06,.05,2.5),(.05,-.03,3.9),(0,0,5.6)],.27)],roots=5,leaves=34,ls=.46,
   clumps=ring(6,1.75,3.55,1.0,.2)+ring(5,1.35,4.95,1.08,.6)+ring(3,.75,6.2,.95,.1)+[dict(p=(0,0,7.0),r=.85),dict(p=(0,0,4.4),r=1.15)]),
 'oak':dict(trunks=[((0,0),[(0,0,.3),(.08,0,1.1),(-.05,.1,2.0),(.1,0,3.0),(0,.05,4.3)],.43)],roots=6,leaves=30,ls=.44,
   clumps=ring(7,2.55,3.3,1.05,.1,j=.2)+ring(5,1.75,4.5,1.15,.5,j=.2)+ring(3,.85,5.6,1.05,.9)+[dict(p=(0,0,4.0),r=1.3)]),
 'birch':dict(birch=1,trunks=[((0,0),[(0,0,.3),(.05,.02,1.6),(-.05,.06,3.2),(.06,-.02,4.9),(0,.04,6.5),(.02,0,7.6)],.17)],leaves=46,ls=.36,
   clumps=ring(3,.85,3.5,.66,.2)+ring(4,.95,4.6,.74,.9)+ring(3,.8,5.7,.72,.3)+ring(3,.5,6.8,.62,1.2)+[dict(p=(0,0,7.75),r=.52,sq=1.15)]),
 'birch_twin':dict(birch=1,trunks=[((-.12,0),[(0,0,.3),(-.2,.02,1.5),(-.5,.08,3.0),(-.75,.05,4.6),(-.9,.1,6.2)],.15),((.14,.05),[(0,0,.3),(.22,.05,1.4),(.5,0,2.8),(.7,-.05,4.1),(.8,0,5.2)],.13)],leaves=46,ls=.36,
   clumps=[dict(p=(-1.5,.2,3.7),r=.66),dict(p=(-.4,.7,4.1),r=.7),dict(p=(-1.2,-.6,4.9),r=.76),dict(p=(-.3,.1,5.4),r=.72),dict(p=(-1.4,.5,5.9),r=.64),dict(p=(-.95,.05,6.7),r=.6,sq=1.1),
     dict(p=(1.5,.2,3.3),r=.6,t=1),dict(p=(.6,-.7,3.7),r=.64,t=1),dict(p=(1.35,-.2,4.5),r=.7,t=1),dict(p=(.75,.5,5.0),r=.6,t=1),dict(p=(.85,0,5.75),r=.52,sq=1.1,t=1)]),
 'young':dict(trunks=[((0,0),[(0,0,.25),(.04,.02,.9),(-.05,0,1.8),(.03,.03,2.9),(0,0,3.8)],.1)],leaves=60,ls=.36,
   clumps=ring(4,.62,2.1,.55,.4)+ring(3,.6,3.0,.6,.9)+[dict(p=(.05,0,3.95),r=.55,sq=1.1)]),
 'elder':dict(trunks=[((0,0),[(0,0,.3),(.25,.05,1.0),(.75,.1,1.9),(1.05,0,3.0),(.9,-.15,4.2),(1.1,-.1,5.3)],.36)],roots=6,leaves=34,ls=.44,
   clumps=[dict(p=(2.5,.3,3.2),r=.95,sq=.55),dict(p=(-.75,.1,3.3),r=.9,sq=.55),dict(p=(1.4,1.5,3.9),r=.95,sq=.6),dict(p=(.9,-1.7,3.7),r=.98,sq=.6),dict(p=(2.3,-.7,4.7),r=.95,sq=.62),dict(p=(-.2,.7,4.8),r=.98,sq=.62),dict(p=(.4,-.6,5.7),r=.95,sq=.65),dict(p=(1.6,.3,6.0),r=1.0,sq=.65)])}
def obj(name,b,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(b.v,[],b.f);m.update();uv=m.uv_layers.new(name='UVMap')
    for l in m.loops:uv.data[l.index].uv=(b.u[l.vertex_index],.5)
    for p in m.polygons:p.use_smooth=True
    m.materials.append(mat);o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);return o
sc=bpy.context.scene;mat=bpy.data.materials.new('leafkit')
def shade(mt):
    mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();g=nt.nodes.new;out=g('ShaderNodeOutputMaterial');d=g('ShaderNodeBsdfDiffuse');uv=g('ShaderNodeUVMap');se=g('ShaderNodeSeparateXYZ');cr=g('ShaderNodeValToRGB')
    r=cr.color_ramp;r.interpolation='CONSTANT';r.elements[0].position=0;r.elements[0].color=(.55,.30,.08,1);r.elements[1].position=.5;r.elements[1].color=(.13,.075,.045,1);e=r.elements.new(.85);e.color=(.75,.72,.66,1)
    nt.links.new(uv.outputs[0],se.inputs[0]);nt.links.new(se.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],d.inputs[0]);nt.links.new(d.outputs[0],out.inputs[0])
shade(mat);objs={};info={}
for i,sp in enumerate(SPEC):
    for lod in(0,1):
        b=tree(sp,40+i*7,lod);nm=sp+('_far' if lod else '');o=obj(nm,b,mat);objs[nm]=o;v=np.array(b.v)
        if not lod:
            H=v[:,2].max();W=2*np.abs(v[:,:2]).max();lf=np.array(b.u)<.5;info[sp]=dict(H=round(float(H),2),S=round(float(max(H*1.04,W*1.04)),2),crown=round(float(np.percentile(v[lf,2],2)),2),v=len(b.v),t=len(b.f))
        else:info[sp].update(fv=len(b.v),ft=len(b.f))
print(json.dumps(info))
# pictures: sun from the upper left behind the camera, soft sky, flat paper facets
for o in objs.values():
    for p in o.data.polygons:p.use_smooth=False
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN');l.energy=2.2;l.angle=.3;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
from PIL import Image,ImageFilter
def shot(sp,k,size):
    S=info[sp]['S'];a=k*math.pi/4;d=Vector((math.sin(a),-math.cos(a),0));cam.ortho_scale=S;mid=Vector((0,0,S*.48));co.location=mid+d*30;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    lo.rotation_euler=(-(d+Vector((-d.y,d.x,0))*-.5+Vector((0,0,1.1)))).to_track_quat('-Z','Y').to_euler()
    for n,o in objs.items():o.hide_render=n!=sp
    sc.render.resolution_x=sc.render.resolution_y=size;sc.render.filepath='/tmp/lk.png';bpy.ops.render.render(write_still=True);return Image.open('/tmp/lk.png').convert('RGBA')
if PRE:
    im=Image.new('RGBA',(420*3,420*2),(120,150,150,255))
    for i,sp in enumerate(SPEC):t=shot(sp,1,420);im.paste(t,(i%3*420,i//3*420),t)
    im.convert('RGB').save('/home/claude/work/lk.jpg',quality=90);sys.exit()
A=Image.new('RGBA',(16*T,3*T))
for i,sp in enumerate(SPEC):
    for k in range(8):
        t=shot(sp,k,T);j=i*8+k;c=t.copy();rgb=t.convert('RGB')
        acc=t.copy()   # spread the colour outwards under the clear pixels, so edges don't darken
        for _ in range(4):
            g=acc.filter(ImageFilter.GaussianBlur(3));ga=np.array(g).astype(float);aa=ga[...,3:]/255+1e-4;fill=np.clip(ga[...,:3]/1.0,0,255);cur=np.array(acc);m=cur[...,3]<8
            cur[m,:3]=fill[m];cur[m,3]=np.where(ga[m,3]>2,255,0);acc=Image.fromarray(cur)
        n=np.array(acc);n[...,3]=np.array(t)[...,3];A.paste(Image.fromarray(n),(j%16*T,j//16*T))
A.save(OUT+'leafimp.webp',quality=88,method=6,exact=True)
for o in objs.values():
    for p in o.data.polygons:p.use_smooth=True
sc.collection.objects.unlink(lo);sc.collection.objects.unlink(co)
for o in objs.values():o.hide_render=False
bpy.ops.export_scene.gltf(filepath=OUT+'leafkit.glb',export_format='GLB',export_yup=True,export_normals=True,export_texcoords=True,export_materials='PLACEHOLDER',export_animations=False)
json.dump(info,open('/home/claude/work/leafinfo.json','w'))
