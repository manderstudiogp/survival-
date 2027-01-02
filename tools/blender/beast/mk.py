"""Shared workshop: sculpted body + pieces of a dense original -> one light animal with pictures, bones, fur. Used by deer.py, bear.py ... (wolf.py is the first, older form)"""
import bpy,sys,os,time,bmesh;sys.path.insert(0,'.')
from lib import *
from scipy.spatial import cKDTree;import scipy.sparse as sp
SC=None
B=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];G=lambda v:np.c_[v[:,0],v[:,2],-v[:,1]]
def act(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def dec(o,n):act(o);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/len(o.data.polygons));bpy.ops.object.modifier_apply(modifier='d')
def co(o):a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',a);return G(a.reshape(-1,3)).astype(float)
def noN(o):a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('normal',a);return G(a.reshape(-1,3)).astype(float)
def mk(n,v,f,uv=None):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',B(v).astype('f4').ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
    if uv is not None:q=uv[f.ravel()].copy();q[:,1]=1-q[:,1];me.uv_layers.new(name='u').data.foreach_set('uv',q.astype('f4').ravel())
    me.update();me.validate();o=bpy.data.objects.new(n,me);SC.collection.objects.link(o);return o
class Beast:
    def __init__(s,kit,src,size=2048):
        global SC
        s.kit=kit;s.T0=time.time();s.SZ=size;bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene;s.parts=[];s.him=None
        if src:
            D=np.load(f'/home/claude/bake/hi/{src}.npz',allow_pickle=True);s.HV=D['v'].astype(float);s.HF=D['f'];s.HUV=D['uv'];s.img='/home/claude/bake/'+str(D['img']);p=f'{src}_vc.npy'
            if not os.path.exists(p):
                from PIL import Image;Image.MAX_IMAGE_PIXELS=None;im=np.array(Image.open(s.img).convert('RGB'));h,w=im.shape[:2];np.save(p,im[(s.HUV[:,1]*(h-1)).astype(int).clip(0,h-1),(s.HUV[:,0]*(w-1)).astype(int).clip(0,w-1)])
            s.VC=np.load(p).astype(float)
    def say(s,*a):print('%.0fs'%(time.time()-s.T0),*a,flush=True)
    def sub(s,m):k=m[s.HF].all(1);u,i=np.unique(s.HF[k],return_inverse=True);return u,i.reshape(-1,3)
    def orig(s,name,m,tris,k,weld=.0005):
        s.him=m if s.him is None else s.him|m;u,f=s.sub(m);o=mk(name,s.HV[u],f);act(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=weld);bpy.ops.object.mode_set(mode='OBJECT')
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();seen=set();kill=[]
        for v in bm.verts:   # crumbs away
            if v.index in seen:continue
            st=[v];seen.add(v.index);isl=[]
            while st:
                q=st.pop();isl.append(q)
                for e in q.link_edges:
                    w=e.other_vert(q)
                    if w.index not in seen:seen.add(w.index);st.append(w)
            if len(isl)<60:kill+=isl
        bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free();dec(o,tris);s.parts.append((o,k,1));s.say(name,len(o.data.polygons))
    def made(s,name,v,f,tris,k):o=mk(name,v,f);dec(o,tris);s.parts.append((o,k,0));s.say(name,len(o.data.polygons))
    def join(s):
        for o,k,_ in s.parts:
            act(o);bpy.ops.object.shade_smooth();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(72),island_margin=0,area_weight=.6);bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
            d=o.data;a=np.empty(len(d.loops)*2,'f4');d.uv_layers[0].data.foreach_get('uv',a);d.calc_loop_triangles();uv=a.reshape(-1,2).astype(float);lt=np.empty(len(d.loop_triangles)*3,'i4');d.loop_triangles.foreach_get('loops',lt);li=np.empty(len(d.loops),'i4');d.loops.foreach_get('vertex_index',li);lt=lt.reshape(-1,3);P=co(o)[li]
            ar=np.abs((uv[lt][:,1,0]-uv[lt][:,0,0])*(uv[lt][:,2,1]-uv[lt][:,0,1])-(uv[lt][:,2,0]-uv[lt][:,0,0])*(uv[lt][:,1,1]-uv[lt][:,0,1])).sum()/2;A3=np.linalg.norm(np.cross(P[lt][:,1]-P[lt][:,0],P[lt][:,2]-P[lt][:,0]),axis=1).sum()/2
            d.uv_layers[0].data.foreach_set('uv',(uv*k*math.sqrt(A3/ar)).astype('f4').ravel());d.uv_layers[0].name='uv'
        bpy.ops.object.select_all(action='DESELECT');L=[p[0] for p in s.parts];n_=[len(o.data.vertices) for o in L]
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();s.lo=lo=L[0];act(lo);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.002,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
        me=lo.data;s.n=n=len(me.vertices);s.V=co(lo);s.N=noN(lo);s.PT=np.repeat(np.arange(len(L)),n_);s.fromhi=np.array([p[2] for p in s.parts])[s.PT]>0
        ed=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);s.AD=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(n,n)).tocsr();s.DG=np.maximum(np.asarray(s.AD.sum(1)).ravel(),1)
        a=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',a);s.UV=a.reshape(-1,2).astype(float);s.UV[:,1]=1-s.UV[:,1];me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',t);s.TL=t.reshape(-1,3);s.LI=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',s.LI)
        P=s.V[s.LI][s.TL];s.uvm=None;s.say('joined',n,len(me.polygons))
    def blur(s,a,k,w=.5):
        for _ in range(k):a=(1-w)*a+w*(s.AD@a)/s.DG.reshape((-1,)+(1,)*(a.ndim-1))
        return a
    def bones(s,names):s.BN=names;s.BI={b:i for i,b in enumerate(names)};s.W=np.zeros((s.n,len(names)));s.left=np.ones(s.n)
    def give(s,b,w):w=np.clip(w,0,1);s.W[:,s.BI[b]]+=s.left*w;s.left=s.left*(1-w)
    def w(s,*b):return sum(s.W[:,s.BI[q]] for q in b)
    def near(s,k=6):return s.VC[cKDTree(s.HV).query(s.V,k=k)[1]].mean(1)
    def raster(s,att,parts=None):
        m=np.ones(len(s.TL),bool) if parts is None else np.isin(s.PT[s.LI[s.TL[:,0]]],parts);return raster(s.UV,s.TL[m],att[s.LI],s.SZ)
    def strands(s,p,dd,f=1.):q=p-.90*dd*(p*dd).sum(1,keepdims=True);a,b,c=noise(q*520*f),noise(q*210*f+9),noise(q*80*f+31);return a,b,c
    def bump(s,mask,h,k=1.6):
        hb=np.zeros((s.SZ,s.SZ),'f4');hb[mask]=h;gx=cv2.Sobel(hb,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(hb,cv2.CV_32F,0,1,ksize=3)/8;er=cv2.erode(mask.astype('u1'),np.ones((3,3),'u1'))>0;gx[~er]=0;gy[~er]=0;N=np.dstack([-gx*k,gy*k,np.ones_like(gx)]);return N/np.linalg.norm(N,axis=2,keepdims=True)
    def bake(s,cage=.006,ray=.02,hi=True):
        res={};SZ=s.SZ;SC.render.engine='CYCLES';R=SC.render.bake;R.margin=0;bk=s.lo.copy();bk.data=s.lo.data.copy();SC.collection.objects.link(bk);bk.data.materials.clear();m2=bpy.data.materials.new('b');m2.use_nodes=True;tn=m2.node_tree.nodes.new('ShaderNodeTexImage');m2.node_tree.nodes.active=tn;bk.data.materials.append(m2)
        def go(k,t,sm):
            i=bpy.data.images.new(k,SZ,SZ,alpha=True,float_buffer=True);i.colorspace_settings.name='Non-Color';i.generated_color=(0,0,0,0);tn.image=i;SC.cycles.samples=sm;bpy.ops.object.bake(type=t);a=np.empty(SZ*SZ*4,'f4');i.pixels.foreach_get(a);res[k]=a.reshape(SZ,SZ,4)[::-1].copy();s.say('baked',k)
        act(bk);R.use_selected_to_active=False;s.lo.hide_render=True;go('ao','AO',24)
        if hi:
            bm=bmesh.new();bm.from_mesh(bk.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(~s.fromhi)[0]],context='VERTS');bm.to_mesh(bk.data);bm.free()
            u,f=s.sub(s.him);h=mk('hi',s.HV[u],f,s.HUV[u]);h.data.polygons.foreach_set('use_smooth',np.ones(len(h.data.polygons),bool));m=bpy.data.materials.new('h');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();im=bpy.data.images.load(s.img);im.colorspace_settings.name='sRGB';ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im;em=nt.nodes.new('ShaderNodeEmission');ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(ti.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],ou.inputs[0]);h.data.materials.append(m)
            R.use_selected_to_active=True;R.cage_extrusion=cage;R.max_ray_distance=ray;act(bk);h.select_set(True);go('alb','EMIT',4);go('nor','NORMAL',4);a=res['alb'];s.mh=a[...,3]>.5;c=a[...,:3].clip(0,1);s.HC=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)*255;q=res['nor'][...,:3]*2-1;q[~(s.mh&(q[...,2]>.15))]=[0,0,1];s.HN=q
        s.ao=res['ao'][...,0];bpy.data.objects.remove(bk)
    def pictures(s,out,ALB,NM,al):
        ALB=dilate(ALB.astype('f4'),al);NM=dilate(NM.astype('f4'),al);cv2.imwrite(f'{out}/{s.kit}_color.webp',ALB[...,::-1].clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(f'{out}/{s.kit}_normal.webp',((NM[...,::-1]+1)*127.5).clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88])
    def out(s,out,dr,ln,cal,ex,sizes=(12000,2600),FUR=.06,FACE=.03,variants=()):
        """variants: (name, function(V)->moved V, mask of vertices whose faces go)"""
        g=GLB();jaw=s.W[:,[s.BI['jaw']]] if 'jaw' in s.BI else np.zeros((s.n,1));AT=np.c_[s.W,dr,ln[:,None]/FUR,cal/FACE,jaw];nb=len(s.BN);kd=cKDTree(s.V);first=[1]
        def put(o,name,A,ex,mv=None,gone=None):
            me=o.data;me.calc_loop_triangles();k=len(me.loops);li=np.empty(k,'i4');me.loops.foreach_get('vertex_index',li);uv=np.empty(k*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);P=co(o);Nn=noN(o);tr=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',tr);tr=tr.reshape(-1,3)
            if gone is not None:tr=tr[~gone[li[tr]].all(1)]
            if mv is not None:P=mv(P)
            us,tr2=np.unique(tr,return_inverse=True);q,inv=np.unique(np.c_[li[us],np.round(uv[us]*65535)],axis=0,return_inverse=True);inv=inv.ravel();v=q[:,0].astype(int);U=q[:,1:]/65535;U[:,1]=1-U[:,1];w=A[v][:,:nb];oo=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,oo,1)
            g.put(name,P[v],Nn[v],U,oo,ww,dict(_FUR=A[v][:,nb:nb+4],_FACE=A[v][:,nb+4:nb+8]),inv[tr2].reshape(-1,3),ex);s.say(name,len(tr),'corners',len(v))
        E=dict(beast=dict(bones=s.BN,fur=FUR,face=FACE,**ex));L=[(s.lo,'')]
        for nm,k in zip(('_mid','_far'),sizes):
            o=s.lo.copy();o.data=s.lo.data.copy();SC.collection.objects.link(o);dec(o,k);L.append((o,nm))
        for o,nm in L:
            A=AT if o is s.lo else AT[kd.query(co(o))[1]];put(o,s.kit+nm,A,E if nm=='' else {})
            for vn,mv,gm in variants:put(o,vn+nm,A,E if nm=='' else {},mv,gm(co(o)))
        g.save(f'{out}/{s.kit}.glb',s.kit);s.say('done',os.path.getsize(f'{out}/{s.kit}.glb'))
