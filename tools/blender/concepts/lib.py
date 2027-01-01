import bpy,math,random,sys,os
from mathutils import Vector as V, Matrix, noise
R=random.Random(3)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);R.seed(3);MT.clear()
MT={}
SUN=1.
def col():return bpy.context.scene.collection
def link(o):col().objects.link(o);return o
def _bs(C,n):
    import numpy as np
    k=min(4,len(C));m=len(C);T=[0]*k+[i/(m-k+1) for i in range(1,m-k+1)]+[1]*k;out=[]
    for q in range(n+1):
        u=min(q/n,1-1e-9);j=max(i for i in range(k-1,m) if T[i]<=u);d=[np.array(C[j-k+1+i],float) for i in range(k)]
        for r in range(1,k):
            for i in range(k-1,r-1,-1):
                t0=T[j-k+1+i];t1=T[i+1+j-r];al=0 if t1==t0 else (u-t0)/(t1-t0);d[i]=(1-al)*d[i-1]+al*d[i]
        out.append(d[k-1])
    return out
def tube(pts,rad,res=10,mat=None):
    n=len(pts);C=[(*p,(rad[i] if isinstance(rad,(list,tuple)) else rad)) for i,p in enumerate(pts)];Q=_bs(C,2 if n==2 else min(140,n*5));S=max(8,res+4) if max(c[3] for c in C)>.03 else 6
    P=[V(q[:3]) for q in Q];vs=[];fs=[];t=(P[1]-P[0]).normalized();x=t.orthogonal().normalized()
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();x=(x-t*x.dot(t)).normalized();y=t.cross(x)
        for k in range(S):a=6.28318*k/S;vs.append(tuple(p+(x*math.cos(a)+y*math.sin(a))*Q[i][3]))
    for i in range(len(P)-1):
        for k in range(S):fs.append((i*S+k,i*S+(k+1)%S,(i+1)*S+(k+1)%S,(i+1)*S+k))
    fs+=[tuple(range(S-1,-1,-1)),tuple(range((len(P)-1)*S,len(P)*S))];me=bpy.data.meshes.new('t');me.from_pydata(vs,[],fs);me.polygons.foreach_set('use_smooth',[True]*len(fs))
    if mat:me.materials.append(mat)
    return link(bpy.data.objects.new('m',me))
def tomesh(o,mat=None):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));n=link(bpy.data.objects.new('m',me));n.matrix_world=o.matrix_world.copy();bpy.data.objects.remove(o)
    me.materials.clear();
    if mat:me.materials.append(mat)
    return n
def ball(c,r,rot=(0,0,0),mat=None,seg=32):
    import bmesh;bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('b',me));o.location=c;o.scale=r if isinstance(r,(tuple,list)) else (r,r,r);o.rotation_euler=rot
    if mat:me.materials.append(mat)
    return o
def box(c,s,rot=(0,0,0),mat=None,bev=.04):
    import bmesh;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('c');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('c',me));o.location=c;o.scale=s;o.rotation_euler=rot
    bpy.context.view_layer.update();me.transform(Matrix.Diagonal((*s,1)));o.scale=(1,1,1)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    if mat:me.materials.append(mat)
    return o
def cyl(c,r,h,rot=(0,0,0),mat=None,r2=None,seg=24,bev=.02):
    import bmesh;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);me=bpy.data.meshes.new('y');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('y',me));o.location=c;o.rotation_euler=rot
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE'
    if mat:me.materials.append(mat)
    return o
def torus(c,R_,r,rot=(0,0,0),mat=None,seg=48):
    bpy.ops.mesh.primitive_torus_add(location=c,rotation=rot,major_radius=R_,minor_radius=r,major_segments=seg,minor_segments=14);o=bpy.context.object;o.data.materials.clear()
    if mat:o.data.materials.append(mat)
    return o
def spike(p,d,l,r,bend=(0,0,0),mat=None):
    p=V(p);d=V(d).normalized();b=V(bend);return tube([p-d*r,p+d*l*.35+b*.1,p+d*l*.7+b*.45,p+d*l+b],[r,r*.72,r*.36,r*.03],8,mat or MT['bone'])
def fuse(objs,vox=.03,smooth=4,mat=None,disp=.0,dsc=3.):
    import bmesh;bpy.context.view_layer.update();bm=bmesh.new();dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);bm.from_mesh(me);bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('f');bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new('f',me));bpy.context.view_layer.update();m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=.5;o=tomesh(o,mat)
    if disp:
        for v in o.data.vertices:v.co+=v.normal*disp*(noise.fractal(v.co*dsc,1,2,4)+.25*abs(noise.noise(v.co*dsc*4)))
    for p in o.data.polygons:p.use_smooth=True
    return o
def smoothall():
    for o in bpy.data.objects:
        if o.type=='MESH' and len(o.data.polygons)>200:
            for p in o.data.polygons:p.use_smooth=True
def mirror(objs):
    out=[]
    for o in objs:
        bpy.context.view_layer.update();n=o.copy();n.data=o.data.copy();col().objects.link(n);n.matrix_world=Matrix.Diagonal((-1,1,1,1))@o.matrix_world;out.append(n)
    return out
def mat(name,a,b,rough=.5,bump=.4,scale=6.,glow=None,spots=0.,ss=5.,edge=None,metal=0.,emis=0.,veins=0.,gs=5.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');gm=n.new('ShaderNodeNewGeometry')
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=8;l.new(gm.outputs['Position'],no.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1);l.new(no.outputs['Fac'],r.inputs['Fac']);c=r.outputs['Color']
    if edge:
        e=n.new('ShaderNodeValToRGB');e.color_ramp.elements[0].position=.52;e.color_ramp.elements[1].position=.62;l.new(gm.outputs['Pointiness'],e.inputs['Fac']);x=n.new('ShaderNodeMixRGB');x.inputs[2].default_value=(*edge,1);l.new(e.outputs['Color'],x.inputs[0]);l.new(c,x.inputs[1]);c=x.outputs[0]
        e2=n.new('ShaderNodeValToRGB');e2.color_ramp.elements[0].position=.40;e2.color_ramp.elements[1].position=.50;l.new(gm.outputs['Pointiness'],e2.inputs['Fac']);x2=n.new('ShaderNodeMixRGB');x2.blend_type='MULTIPLY';x2.inputs[0].default_value=.75;l.new(c,x2.inputs[1]);l.new(e2.outputs['Color'],x2.inputs[2]);c=x2.outputs[0]
    l.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    vo=n.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=scale*2.2;l.new(gm.outputs['Position'],vo.inputs['Vector']);ad=n.new('ShaderNodeMath');ad.operation='ADD';l.new(no.outputs['Fac'],ad.inputs[0]);l.new(vo.outputs['Distance'],ad.inputs[1]);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.05;l.new(ad.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],p.inputs['Normal'])
    if glow:
        p.inputs['Emission Color'].default_value=(*glow,1)
        if spots:
            v2=n.new('ShaderNodeTexVoronoi');v2.inputs['Scale'].default_value=ss;l.new(gm.outputs['Position'],v2.inputs['Vector']);q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.16;q.color_ramp.elements[0].color=(1,1,1,1);q.color_ramp.elements[1].position=.30;q.color_ramp.elements[1].color=(0,0,0,1);l.new(v2.outputs['Distance'],q.inputs['Fac']);n3=n.new('ShaderNodeTexNoise');n3.inputs['Scale'].default_value=ss*.35;l.new(gm.outputs['Position'],n3.inputs['Vector']);k=n.new('ShaderNodeValToRGB');k.color_ramp.elements[0].position=.60-spots*.25;k.color_ramp.elements[1].position=.66-spots*.25;l.new(n3.outputs['Fac'],k.inputs['Fac']);mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l.new(q.outputs['Color'],mu.inputs[0]);l.new(k.outputs['Color'],mu.inputs[1]);m2=n.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=gs;l.new(mu.outputs[0],m2.inputs[0]);l.new(m2.outputs[0],p.inputs['Emission Strength'])
        elif veins:
            v2=n.new('ShaderNodeTexVoronoi');v2.feature='DISTANCE_TO_EDGE';v2.inputs['Scale'].default_value=ss;l.new(gm.outputs['Position'],v2.inputs['Vector']);q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.0;q.color_ramp.elements[0].color=(1,1,1,1);q.color_ramp.elements[1].position=veins;q.color_ramp.elements[1].color=(0,0,0,1);l.new(v2.outputs['Distance'],q.inputs['Fac']);m2=n.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=gs;l.new(q.outputs['Color'],m2.inputs[0]);l.new(m2.outputs[0],p.inputs['Emission Strength'])
        else:p.inputs['Emission Strength'].default_value=emis
    MT[name]=m;return m
CY=(.16,.92,.86);EM=(1.,.42,.10)
def mats():
    mat('chitin',(.010,.022,.028),(.035,.075,.080),.36,.55,7,CY,.55,7.5,(.16,.20,.19));mat('chitin2',(.008,.014,.020),(.028,.045,.055),.40,.6,9,edge=(.18,.18,.16));mat('pale',(.17,.22,.22),(.36,.42,.40),.38,.35,6,CY,.35,9,(.52,.55,.50));mat('bone',(.30,.25,.17),(.52,.46,.33),.5,.3,14)
    mat('glow',CY,CY,.4,0,3,CY,emis=4);mat('ember',EM,EM,.4,0,3,EM,emis=6);mat('gum',(.10,.035,.06),(.17,.06,.09),.3,.3,12);mat('stone',(.20,.19,.165),(.38,.36,.31),.85,.7,5,edge=(.50,.48,.42));mat('stonev',(.19,.185,.165),(.36,.345,.30),.85,.7,5,CY,veins=.016,ss=1.7,edge=(.48,.46,.41),gs=4)
    mat('moss',(.06,.10,.02),(.20,.24,.05),.95,1.,11);mat('wood',(.075,.042,.022),(.20,.12,.065),.8,.8,5,edge=(.34,.24,.14));mat('root',(.10,.060,.035),(.25,.165,.10),.85,.9,6,edge=(.36,.27,.18));mat('iron',(.035,.038,.042),(.10,.095,.09),.45,.5,8,metal=.8,edge=(.30,.20,.12));mat('brass',(.17,.10,.03),(.42,.27,.08),.38,.35,7,metal=.9,edge=(.25,.42,.34));mat('cloth',(.30,.26,.19),(.48,.43,.33),.95,.5,10);mat('red',(.28,.04,.02),(.50,.10,.04),.8,.4,8);mat('wet',(.02,.07,.07),(.05,.16,.14),.2,.4,5);mat('web',(.6,.66,.66),(.8,.84,.82),.6,.1,9);mat('hull',(.045,.055,.062),(.13,.15,.155),.34,.35,3.5,CY,veins=.010,ss=1.3,metal=.55,edge=(.34,.37,.36),gs=3.5);mat('water',(.01,.10,.11),(.02,.17,.17),.08,.25,3);mat('coral',(.42,.13,.08),(.62,.28,.15),.7,.9,9);mat('shell',(.06,.09,.06),(.17,.20,.11),.7,1.,5,CY,.25,6,(.33,.34,.24))
def render(name,az=32,el=14,zoom=1.0,bg=(.46,.49,.50),size=900,samples=28,lens=70,cz=0,only=None):
    smoothall();bpy.context.view_layer.update();P=[o.matrix_world@V(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box];lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]);c=(lo+hi)/2;c.z+=cz;Rr=(hi-lo).length
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.render.resolution_x=s.render.resolution_y=size;s.view_settings.view_transform='Standard';s.cycles.max_bounces=4
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;n['Background'].inputs[0].default_value=(*bg,1);n['Background'].inputs[1].default_value=.95
    a=math.radians(az);e=math.radians(el);d=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    for(k,rot,en,cl)in(('k',(.75,0,a+.75),3.4*SUN,(1,.95,.86)),('r',(1.25,0,a+3.6),2.6*SUN,(.62,.86,1.))):
        L=bpy.data.lights.new(k,'SUN');L.energy=en;L.color=cl;L.angle=.12;o=link(bpy.data.objects.new(k,L));o.rotation_euler=rot
    cd=bpy.data.cameras.new('c');cd.lens=lens;cam=link(bpy.data.objects.new('c',cd));s.camera=cam;q=(-d).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler();iq=q.to_matrix().inverted();m=0
    t=18/lens
    for p in P:
        v=iq@(p-c);m=max(m,max(abs(v.x),abs(v.y))/t+v.z)
    cam.location=c+d*m*1.06/zoom;cd.clip_end=1e4;s.render.filepath=os.path.join(os.getcwd(),'out',name+'.png');bpy.ops.render.render(write_still=True);print('DONE',name,flush=True)
