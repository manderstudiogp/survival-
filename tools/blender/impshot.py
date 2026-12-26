"""pictures of trees from 8 sides (impostors) with the game's versions: python3 impshot.py <out.webp> <kit glb> <color.jpg> version,...   version = mesh:sy:sxz:twist:lean:amp:phase"""
import bpy,sys,json,math,numpy as np
from PIL import Image,ImageFilter
O,G,CJ=sys.argv[1:4];VS=[v.split(':') for v in sys.argv[4].split(',')];T=int(sys.argv[5]) if len(sys.argv)>5 else 192
d=open(G,'rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);b=d[28+k:]
def acc(i):
    q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];c={'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];t={5126:'<f4',5123:'<u2',5125:'<u4'}[q['componentType']];return np.frombuffer(b,t,q['count']*c,v['byteOffset']).reshape(-1,c) if c>1 else np.frombuffer(b,t,q['count'],v['byteOffset'])
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def warp(P,sy,sx,tw,ln,am,ph):   # the same sums as GROVE.warp in index.html
    H=P[:,1].max();t=P[:,1]/H;a=tw*t;c,s=np.cos(a),np.sin(a);x=(P[:,0]*c+P[:,2]*s)*sx;z=(P[:,2]*c-P[:,0]*s)*sx;w=ss(.28,.5,t)*am;y=P[:,1]
    return np.c_[x+ln*t*t+w*np.sin(y*.9+ph),y*sy+w*.5*np.sin(x*1.1+z*.7+ph),z+w*np.cos(y*.8+ph*1.7)]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;im=bpy.data.images.load(CJ);m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=1;nt.links.new(ti.outputs[0],bs.inputs['Base Color'])
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN');l.energy=2.2;l.angle=.3;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);cam=bpy.data.cameras.new('c');cam.type='ORTHO';co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;sc.render.resolution_x=sc.render.resolution_y=T
A=Image.new('RGBA',(16*T,-(-len(VS)*8//16)*T));info={}
from mathutils import Vector
for i,v in enumerate(VS):
    me0=[q for q in j['meshes'] if q['name']==v[0]][0]['primitives'][0];P=acc(me0['attributes']['POSITION']).astype(float);U=acc(me0['attributes']['TEXCOORD_0']);I=acc(me0['indices']).reshape(-1,3).astype(int)
    if len(v)>1:P=warp(P,*map(float,v[1:]))
    me=bpy.data.meshes.new('t');me.from_pydata(np.c_[P[:,0],-P[:,2],P[:,1]].tolist(),[],I.tolist());u=me.uv_layers.new(name='u');q=U[I.ravel()].copy();q[:,1]=1-q[:,1];u.data.foreach_set('uv',q.astype(np.float32).ravel());me.materials.append(m);o=bpy.data.objects.new('t',me);sc.collection.objects.link(o)
    S=float(max(P[:,1].max()/.96,2*np.hypot(P[:,0],P[:,2]).max())*1.02);info[len(info)]=[v[0],round(S,3)]
    for k in range(8):
        a=k*math.pi/4;dd=Vector((math.sin(a),-math.cos(a),0));cam.ortho_scale=S;cam.clip_end=500;co.location=Vector((0,0,S*.48))+dd*60;co.rotation_euler=(-dd).to_track_quat('-Z','Y').to_euler();lo.rotation_euler=(-(dd+Vector((-dd.y,dd.x,0))*-.5+Vector((0,0,1.1)))).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath='/tmp/is.png';bpy.ops.render.render(write_still=True);t=Image.open('/tmp/is.png').convert('RGBA');ac=t.copy()
        for _ in range(4):
            g=ac.filter(ImageFilter.GaussianBlur(3));ga=np.array(g).astype(float);cur=np.array(ac);mm=cur[...,3]<8;cur[mm,:3]=np.clip(ga[...,:3],0,255)[mm];cur[mm,3]=np.where(ga[mm,3]>2,255,0);ac=Image.fromarray(cur)
        n=np.array(ac);n[...,3]=np.array(t)[...,3];jj=i*8+k;A.paste(Image.fromarray(n),(jj%16*T,jj//16*T))
    bpy.data.objects.remove(o)
A.save(O,quality=88,method=6,exact=True);print('IMP',json.dumps([x[1] for x in info.values()]))
