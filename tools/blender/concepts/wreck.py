"""The owner's galleon torn in two at the hole amidships. python3 wreck.py [pic]: out/wreck.blend (front, back in the ship's own frame, same texture) and pictures"""
import sys;sys.path.insert(0,'.')
import pl
from pl import *
from cre import *
import lib
import bmesh,numpy as np
Y0=-1.6
def build():
    o=imp('galleonkit.glb')[0];bm=bmesh.new();bm.from_mesh(o.data);uv=bm.loops.layers.uv[0]
    for k in range(-5,6):
        g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,Y0+k*.34,0),plane_no=(0,1,0))
    rr=random.Random(5);cut={}
    def th(c):
        if c.z>8.6:return Y0
        key=(round(c.z/.42),0 if abs(c.x)<1.9 else (1 if c.x>0 else -1),round(c.x/.55) if c.z>4.4 and abs(c.x)<3.9 else 0)
        if key not in cut:cut[key]=Y0+rr.randint(-4,4)*.34+.17
        return cut[key]
    for f in bm.faces:
        c=f.calc_center_median();f.tag=c.y<th(c)
    dead=[f for f in bm.faces if (lambda c:(c.z>7.2 and abs(c.y-Y0)<2.0) or (c.z<.9 and abs(c.y-Y0)<.5) )(f.calc_center_median())]
    bmesh.ops.delete(bm,geom=dead,context='FACES');out=[]
    # where a plain plank lies in the texture: the biggest hull faces
    fs=sorted([f for f in bm.faces if 2<f.calc_center_median().z<5 and abs(f.normal.x)>.7],key=lambda f:-f.calc_area())[:60];PU=[[l[uv].uv.copy() for l in f.loops] for f in fs]
    for side in(1,0):
        b2=bm.copy();b2.faces.ensure_lookup_table();bm.faces.ensure_lookup_table();bmesh.ops.delete(b2,geom=[g for g,f in zip(b2.faces,bm.faces) if f.tag!=bool(side)],context='FACES')
        me=bpy.data.meshes.new('w');b2.to_mesh(me);b2.free();me.materials.append(o.data.materials[0]);q=link(bpy.data.objects.new('wreck_front' if side else 'wreck_back',me));out.append(q)
    bpy.data.objects.remove(o);return out,PU
def planks(q,PU,side):
    """ribs and splinters at the break, with a piece of the ship's own wood on them"""
    rr=random.Random(7+side);V_=[];F=[];U=[];sg=1 if side else -1
    def bar(pts,w,d,tip):
        pts=[V(p) for p in pts];base=len(V_);u0=rr.choice(PU);a,b,c=u0[0],u0[1],u0[2]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();s=t.cross(V((0,1,0)) if abs(t.y)<.8 else V((1,0,0))).normalized();n=t.cross(s);k=1 if i<len(pts)-1 else tip
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):V_.append(p+s*x*w*k+n*y*d*k)
        for i in range(len(pts)-1):
            for j in range(4):F.append([base+i*4+j,base+i*4+(j+1)%4,base+(i+1)*4+(j+1)%4,base+(i+1)*4+j]);v0=i/(len(pts)-1);v1=(i+1)/(len(pts)-1);e=(c-b);h=(b-a);U.append([a+h*v0+e*(j/8),a+h*v0+e*((j+1)/8),a+h*v1+e*((j+1)/8),a+h*v1+e*(j/8)])
        for E in([3,2,1,0],[(len(pts)-1)*4+j for j in range(4)]):F.append([base+j for j in E]);U.append([a,a+(b-a)*.1,a+(b-a)*.1+(c-b)*.1,a+(c-b)*.1])
    for k in range(4):      # ribs, like a whale's
        y=Y0+sg*(-.1-k*.0)+sg*.62*k-sg*.35
        for s in(-1,1):
            top=rr.uniform(3.2,6.3) if k<3 else 5.5;P=[(s*.15,y,.75),(s*1.9,y,1.0),(s*3.2,y,2.0),(s*3.75,y,3.4)]
            if top>4:P.append((s*3.8,y+sg*.05,min(top,4.8)))
            if top>5:P.append((s*3.65,y+sg*.1,top))
            bar(P,.13,.17,.35)
    for i in range(34):
        s=rr.choice((-1,1));z=rr.uniform(1.2,6.1);x=s*(3.72-.9*max(0,(2.2-z))**1.2);l=rr.uniform(.5,1.7);y=Y0-sg*rr.uniform(-1.1,.2)*-1
        y=Y0+sg*rr.uniform(.2,1.);bar([(x,y,z),(x+rr.uniform(-.05,.1)*s,y-sg*l*.6,z+rr.uniform(-.1,.1)),(x+rr.uniform(-.2,.3)*s,y-sg*l,z+rr.uniform(-.25,.2))],.035,.13,.25)
    for i in range(12):x=rr.uniform(-3.1,3.1);y=Y0+sg*rr.uniform(.3,1.2);l=rr.uniform(.5,1.5);bar([(x,y,4.72),(x,y-sg*l*.6,4.68),(x+rr.uniform(-.1,.1),y-sg*l,4.55-rr.uniform(0,.35))],.14,.035,.3)
    me=bpy.data.meshes.new('pk');me.from_pydata(V_,[],F);ul=me.uv_layers.new(name=q.data.uv_layers[0].name);i=0
    for p,u in zip(me.polygons,U):
        for l,c in zip(p.loop_indices,u):ul.data[l].uv=c
    me.materials.append(q.data.materials[0]);p=link(bpy.data.objects.new('pk',me));bpy.ops.object.select_all(action='DESELECT');p.select_set(True);q.select_set(True);bpy.context.view_layer.objects.active=q;bpy.ops.object.join();return q
# how the halves lie: (x, y, z), then turned about x (bow up), y (rolled), z
POSE=dict(wreck_front=((-1.6,-3.1,-.6),(-.13,.24,.30)),wreck_back=((1.0,2.7,-1.9),(-.13,-.12,-.08)))
def scene_():
    (a,b),PU=build();a=planks(a,PU,0);b=planks(b,PU,1);return a,b
if __name__=='__main__':
    reset();mats();leafm();plants();a,b=scene_()
    # planks(side): front half keeps y<Y0, so its break looks to +y
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/con/out/wreck.blend')
    for o in(a,b):
        l,r=POSE[o.name];o.rotation_euler=r;o.location=l
    wm=mossy(MT['galleonkit'])
    for n_ in wm.node_tree.nodes:
        if n_.type=='VALTORGB' and n_.color_ramp.elements[0].position>.9:n_.color_ramp.elements[1].position=1.;n_.color_ramp.elements[0].position=.985;n_.color_ramp.elements[1].color=(.8,.8,.8,1)
        if n_.type=='MATH' and n_.operation=='MULTIPLY' and abs(n_.inputs[1].default_value-.86)<.01:n_.inputs[1].default_value=.655
    sea(70);S=[]
    R.seed(4);rk=rocks((0,0,-.5),8.5,26,1.9);grow(rk,dict(grass=4,fern=2,fy=1,fp=1,coral=1.5,bush=1),150,.9,.5,.1)
    for o in(a,b):grow(o,dict(grass=3,fern=3,kelp=1,fy=1,fw=1,mush=1.2,glowm=.8,bush=1),110,.75,.75,.6,8.5)
    bpy.context.view_layer.update()
    for o,p in((a,(.5,-5.1,8.3)),(b,(.5,4.6,8.0)),(b,(.5,10.5,10.3)),(a,(0,-3.2,3.0)),(b,(0,2.2,2.6))):
        w=o.matrix_world@V(p);cyl(w,.17,.42,mat=MT['ember'],seg=10);cyl(w+V((0,0,.27)),.25,.10,mat=MT['brass'],r2=.08,seg=8);cyl(w-V((0,0,.25)),.22,.06,mat=MT['brass'],seg=8);tube([w+V((0,0,.3)),w+V((-.3,0,.45)),w+V((-.55,0,.35))],.03,6,MT['iron'])
        L_=bpy.data.lights.new('lamp','POINT');L_.energy=420;L_.color=(1,.55,.2);L_.shadow_soft_size=.3;q=link(bpy.data.objects.new('lamp',L_));q.location=w+V((.5,0,-.1))
    for i in range(14):q=R.uniform(0,6.28);d=R.uniform(7,13);box((math.cos(q)*d,math.sin(q)*d,.02),(R.uniform(.25,.5),R.uniform(1,3),.12),(R.uniform(-.1,.1),0,R.uniform(0,3)),MT['wood'],.02)
    for i,(az,el,zm) in enumerate([(98,13,3.3),(55,15,3.1)]):
        for c in [x for x in bpy.data.objects if x.type=='CAMERA' or x.type=='LIGHT' and x.data.type=='SUN']:bpy.data.objects.remove(c)
        lib.SUN=.45;render('wreck_%d'%i,az,el,zoom=zm,bg=(.16,.24,.30),size=1100,samples=32,cz=3.6)
