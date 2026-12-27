"""The giant's knee as real stone (Dec 26 v): the old shape from storykit, cut into cracked plates with a knee cap, moss and lichen, baked onto a light copy. python3 tools/blender/kneekit.py"""
import sys,os,math,numpy as np,bpy,bmesh,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb as pg
j,b=pg.rd('models/storykit.glb');m=[m for m in j['meshes'] if m['name']=='giant_knee'][0]['primitives'][0];q=m.get('extras',{}).get('q',{})
P=pg.arr(j,b,m['attributes']['POSITION']).astype(float);s=q.get('POSITION')
if s:c=len(s)//2;P=P[:,:c]*np.array(s[c:])+np.array(s[:c])
I=pg.arr(j,b,m['indices']).ravel().astype(int) if 'indices' in m else np.arange(len(P));print('knee',P.min(0).round(2),P.max(0).round(2),len(I)//3)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False;S=2048
me=bpy.data.meshes.new('k');me.from_pydata([(p[0],-p[2],p[1]) for p in P],[],I.reshape(-1,3).tolist());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.01);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
base=bpy.data.objects.new('base',me);sc.collection.objects.link(base);bpy.context.view_layer.objects.active=base;base.select_set(True)
top=max(v.co.z for v in me.vertices);tv=[v.co.copy() for v in me.vertices if v.co.z>top-1.2];cx=sum(v.x for v in tv)/len(tv);cy=sum(v.y for v in tv)/len(tv)
sm=base.modifiers.new('s','SMOOTH');sm.iterations=4;sm.factor=.5;u=base.modifiers.new('u','SUBSURF');u.levels=1;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.modifier_apply(modifier='u')
# the knee cap and the folds behind it
from mathutils import Vector,noise
for v in base.data.vertices:
    n=v.normal;d=Vector((v.co.x-cx,v.co.y-cy,(v.co.z-top+.55)*1.0));f=max(0,1-(d.length/2.5)**2);v.co+=n*(.75*f**.7 if f>0 else 0)
    h=v.co.z;v.co+=n*(.10*math.sin(h*3.4+math.sin(v.co.x*1.3)*1.2)*max(0,1-abs(h-top*.55)/2.2))
hi=base.copy();hi.data=base.data.copy();sc.collection.objects.link(hi)
su=hi.modifiers.new('u','SUBSURF');su.levels=su.render_levels=2
def tex(n,ty,**k):
    t=bpy.data.textures.new(n,ty)
    for a,b_ in k.items():setattr(t,a,b_)
    return t
for t,st,mid in((tex('a','VORONOI',noise_scale=1.35,distance_metric='DISTANCE',color_mode='INTENSITY'),-.26,.35),(tex('b','CLOUDS',noise_scale=.55,noise_depth=4),.16,.5),(tex('c','CLOUDS',noise_scale=.12,noise_depth=3),.035,.5)):d=hi.modifiers.new('d','DISPLACE');d.texture=t;d.strength=st;d.mid_level=mid;d.texture_coords='LOCAL'
lo=base;print('polys',len(lo.data.polygons),flush=True)
# the light copy follows the plates too, then is thinned out
for t,st,mid in((bpy.data.textures['a'],-.26,.35),(bpy.data.textures['b'],.16,.5)):d=lo.modifiers.new('e','DISPLACE');d.texture=t;d.strength=st;d.mid_level=mid;d.texture_coords='LOCAL'
bpy.context.view_layer.objects.active=lo
for o in list(lo.modifiers):bpy.ops.object.modifier_apply(modifier=o.name)
lo.data.calc_loop_triangles();dc=lo.modifiers.new('d','DECIMATE');dc.ratio=min(1,5200/len(lo.data.loop_triangles));bpy.ops.object.modifier_apply(modifier='d');print('low',len(lo.data.polygons),flush=True)
def shader():
    m=bpy.data.materials.new('st');m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links;o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');L.new(e.outputs[0],o.inputs[0])
    def N(ty,inp={},**k):
        q=t.nodes.new(ty)
        for a,b_ in k.items():setattr(q,a,b_)
        for a,b_ in inp.items():
            if hasattr(b_,'is_output'):L.new(b_,q.inputs[a])
            else:q.inputs[a].default_value=b_
        return q
    M=lambda op,a,b_:N('ShaderNodeMath',{0:a,1:b_},operation=op).outputs[0];ramp=lambda x,a,b_:N('ShaderNodeMapRange',{0:x,1:a,2:b_},interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(f,a,b_,bt='MIX'):
        q=N('ShaderNodeMix',data_type='RGBA',blend_type=bt)
        for i,v in((0,f),(6,a),(7,b_)):
            if hasattr(v,'is_output'):L.new(v,q.inputs[i])
            else:q.inputs[i].default_value=v
        return q.outputs[2]
    co=N('ShaderNodeTexCoord').outputs[3];ns=lambda sc_,d=5,r_=.6:N('ShaderNodeTexNoise',{'Vector':co,'Scale':sc_,'Detail':d,'Roughness':r_}).outputs[0];a,b_,c=ns(.55),ns(2.6,7,.68),ns(1.1,4)
    k=mix(ramp(a,.36,.64),(.235,.232,.215,1),(.335,.32,.285,1));k=mix(M('MULTIPLY',ramp(b_,.44,.70),.6),k,(.125,.120,.110,1));k=mix(M('MULTIPLY',ramp(ns(3.4,8,.72),.60,.67),.65),k,(.47,.455,.36,1))
    v=N('ShaderNodeTexVoronoi',{'Vector':N('ShaderNodeVectorMath',{0:co,1:N('ShaderNodeVectorMath',{0:N('ShaderNodeTexNoise',{'Vector':co,'Scale':1.6}).outputs[1],1:(.5,.5,.5)},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],'Scale':.42},feature='DISTANCE_TO_EDGE').outputs[0];k=mix(M('MULTIPLY',M('SUBTRACT',1.0,ramp(v,.0,.035)),.75),k,(.055,.05,.042,1))
    g=N('ShaderNodeNewGeometry');nz=N('ShaderNodeSeparateXYZ',{0:g.outputs[1]}).outputs[2];zz=N('ShaderNodeSeparateXYZ',{0:g.outputs[0]}).outputs[2];mk=M('ADD',M('MULTIPLY',nz,.42),M('ADD',c,M('MULTIPLY',b_,.35)));mk=ramp(mk,.84,.98);k=mix(mk,k,mix(ramp(ns(1.7),.44,.60),(.115,.140,.030,1),(.29,.175,.030,1)));k=mix(M('MULTIPLY',mk,ramp(ns(14,3),.45,.62)),k,(.24,.25,.07,1))
    k=mix(M('MULTIPLY',M('SUBTRACT',1.0,ramp(zz,.0,1.3)),.45),k,(.12,.10,.055,1));ao=N('ShaderNodeAmbientOcclusion',{'Distance':1.3},samples=8).outputs[1];k=mix(1.0,k,N('ShaderNodeCombineColor',{0:M('POWER',ao,1.0),1:M('POWER',ao,1.15),2:M('POWER',ao,1.3)}).outputs[0],'MULTIPLY');L.new(k,e.inputs[0]);return m
hi.data.materials.clear();hi.data.materials.append(shader());lm=bpy.data.materials.new('lo');lm.use_nodes=True;lo.data.materials.clear();lo.data.materials.append(lm)
bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);bpy.context.view_layer.objects.active=lo;bpy.ops.object.shade_smooth();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.003);bpy.ops.object.mode_set(mode='OBJECT')
t=lm.node_tree.nodes.new('ShaderNodeTexImage');lm.node_tree.nodes.active=t;hi.select_set(True);R={}
for ty,k,n in(('EMIT','color',10),('NORMAL','normal',2)):
    im=bpy.data.images.new(k,S,S);im.colorspace_settings.name='sRGB' if k=='color' else 'Non-Color';t.image=im;sc.cycles.samples=n;bpy.ops.object.bake(type=ty,use_selected_to_active=True,cage_extrusion=.22,max_ray_distance=.5,margin=8);im.filepath_raw='/tmp/knee_'+k+'.png';im.file_format='PNG';im.save()
def dump(o):
    m=o.data;m.calc_loop_triangles();L=np.array([l for t_ in m.loop_triangles for l in t_.loops]);vi=np.array([l.vertex_index for l in m.loops])[L];co=np.array([v.co for v in m.vertices])[vi];uv=np.array([q.uv for q in m.uv_layers.active.data])[L];ln=np.array([c.vector for c in m.corner_normals])[L]
    V=np.c_[co[:,0],co[:,2],-co[:,1],ln[:,0],ln[:,2],-ln[:,1],uv[:,0],1-uv[:,1]].round(5);q,i=np.unique(V,axis=0,return_inverse=True);return q.astype(np.float32),i.ravel()
A=dump(lo);bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);bpy.context.view_layer.objects.active=lo;d=lo.modifiers.new('x','DECIMATE');d.ratio=.2;bpy.ops.object.modifier_apply(modifier='x');B=dump(lo)
geo=b'';bv=[];acc=[];ms=[]
def add(a,tg):
    global geo
    geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=tg));geo+=a.tobytes();return len(bv)-1
for (V,I),n in((A,'knee'),(B,'knee_far')):
    K=[]
    for a,ty in((V[:,:3],'VEC3'),(V[:,3:6],'VEC3'),(V[:,6:8],'VEC2')):
        a=np.ascontiguousarray(a);e=dict(bufferView=add(a,34962),componentType=5126,count=len(a),type=ty)
        if not K:e.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(e);K.append(len(acc)-1)
    I=I.astype('<u2');acc.append(dict(bufferView=add(I,34963),componentType=5123,count=I.size,type='SCALAR'));ms.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=K[0],NORMAL=K[1],TEXCOORD_0=K[2]),indices=len(acc)-1,material=0)]));print(n,len(I)//3)
from PIL import Image
Image.open('/tmp/knee_color.png').convert('RGB').save('models/kneekit_color.webp',quality=84,method=5);Image.open('/tmp/knee_normal.png').convert('RGB').resize((1024,1024),Image.LANCZOS).save('models/kneekit_normal.webp',quality=82,method=5)
pg.wr('models/kneekit.glb',dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(mesh=0,name='knee'),dict(mesh=1,name='knee_far')],meshes=ms,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri='kneekit_color.webp'),dict(uri='kneekit_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1),doubleSided=True)]),geo);pg.glb('models/kneekit.glb')
