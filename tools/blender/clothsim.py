"""Cloth films from Blender's cloth simulation (Dec 26 v): a flag on a pole, a pennant, a blanket on a line, a torn sail.  python3 tools/blender/clothsim.py -> models/cloth.json
Each: grid nu x nv, 40 loop frames of int16 positions (unit 1/8000 m), the loop closed by blending its tail into its head."""
import bpy,math,json,base64,numpy as np,random
OUT={}
def sim(name,W,H,nu,nv,pin,wind,turb,mass,stiff,frames=40,warm=90,sag=0,hang=False,step=1):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=warm+frames*step+12*step;sc.render.fps=24;sc.gravity=(0,0,-9.81)
    V=[];F=[]
    for j in range(nv+1):
        for i in range(nu+1):
            u=i/nu;v=j/nv;x=W*u;z=-H*v;y=0
            if hang:x=W*(u-.5);z-=sag*(1-(2*u-1)**2)*(1-v*.3);y=.02*math.sin(u*9)
            V.append((x,y,z))
    for j in range(nv):
        for i in range(nu):a=j*(nu+1)+i;F.append((a,a+1,a+nu+2,a+nu+1))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);g=ob.vertex_groups.new(name='pin')
    for j in range(nv+1):
        for i in range(nu+1):
            if pin(i,j,nu,nv):g.add([j*(nu+1)+i],1.0,'REPLACE')
    m=ob.modifiers.new('c','CLOTH');s=m.settings;s.vertex_group_mass='pin';s.quality=8;s.mass=mass;s.tension_stiffness=stiff;s.compression_stiffness=stiff;s.shear_stiffness=stiff*.4;s.bending_stiffness=.03;s.air_damping=1.0;m.collision_settings.use_self_collision=True;m.collision_settings.self_distance_min=.012
    m.point_cache.frame_start=1;m.point_cache.frame_end=sc.frame_end
    for (kind,st,rot,extra) in((('WIND',wind,(0,math.pi/2,0) if not hang else (math.pi/2,0,.35),None)),('TURBULENCE',turb,(0,0,0),1)):
        e=bpy.data.objects.new(kind,None);sc.collection.objects.link(e)
        bpy.context.view_layer.objects.active=e;e.select_set(True);bpy.ops.object.forcefield_toggle();e.field.type=kind;e.field.strength=st;e.rotation_euler=rot
        if kind=='WIND':e.field.noise=2.5;e.location=(-3,.0,0) if not hang else (0,3,0);e.field.seed=3
        else:e.field.size=.9;e.field.noise=1.5;e.field.flow=0;e.keyframe_insert('location',frame=1);e.location=(6 if not hang else 1,4 if hang else .8,2);e.keyframe_insert('location',frame=sc.frame_end)
        e.select_set(False)
    P=[]
    for f in range(1,sc.frame_end+1):
        w=sc.objects['WIND'];per=frames*step;a=f/per*6.2832
        if hang:w.field.strength=wind*(.9+1.0*math.sin(a*2)+.5*math.sin(a*3+1));w.rotation_euler=(math.pi/2,0,.35+.5*math.sin(a+.6))
        else:w.field.strength=wind*(1+.45*math.sin(a*2+.4));w.rotation_euler=(0,math.pi/2,.42*math.sin(a*4)+.25*math.sin(a*3+1.3))
        sc.frame_set(f)
        if f>warm and (f-warm)%step==0:
            d=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;a=np.zeros(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',a);P.append(a.reshape(-1,3))
    P=np.array(P);n=frames;k=len(P)-n;L=P[:n].copy()
    for i in range(k):t=(i+.5)/k;t=t*t*(3-2*t);L[i]=P[i]*t+P[n+i]*(1-t)
    L=np.stack([L[...,0],L[...,2],-L[...,1]],-1);q=np.clip(np.round(L*8000),-32767,32767).astype('<i2');OUT[name]=dict(nu=nu,nv=nv,n=n,d=base64.b64encode(q.tobytes()).decode());print(name,'spread',np.ptp(L,axis=(0,1)).round(2),'move',np.abs(np.diff(L,axis=0)).mean().round(4),flush=True)
left=lambda i,j,a,b:i==0
sim('flag',1.15,.72,14,8,left,1300,1100,.16,12)
sim('pennant',1.25,.34,16,4,left,1300,900,.14,12)
sim('blanket',1.35,1.05,14,10,lambda i,j,a,b:j==0,80,160,.28,10,hang=True,sag=.05,step=2)
sim('sail',3.2,2.6,16,12,lambda i,j,a,b:j==0 or (i==0 and j<3) or(i==a and j<2),75,200,.35,14,hang=True,sag=.10,step=2)
json.dump(OUT,open('models/cloth.json','w'),separators=(',',':'))
