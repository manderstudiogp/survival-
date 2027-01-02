"""Wolf with a real body, fur and face. python3 wolf.py <out dir>   (head and paws: the owner's original; body: wolf_body.py)"""
import bpy,sys,os,time;sys.path.insert(0,'.')
from lib import *;from jaw import jawW,H as HJ
from scipy.spatial import cKDTree;import scipy.sparse as sp
OUT=sys.argv[-1];T0=time.time();say=lambda *a:print('%.0fs'%(time.time()-T0),*a,flush=True);SZ=2048
FIT=dict(hip=(0,.4901,-.3335),sh=(0,.5191,.174),fsh=(.1087,.4611,.1885),fknee=(.1087,.2436,.174),hhip=(.1087,.4466,-.348),hknee=(.1087,.2146,-.406),neck=(0,.6351,.29),head=(0,.7076,.435),nose=(0,.6496,.7105),jaw=(0,.655,.492),jawTip=(0,.5916,.638),ear=(.087,.7801,.3915),earTip=(.1232,.8961,.435),tail=[(0,.5191,-.4785),(0,.3741,-.58),(0,.2436,-.6525),(0,.1421,-.725)],fank=(.1087,.1,.165),ftoe=(.1087,.014,.285),hank=(.1087,.1,-.392),htoe=(.1087,.014,-.285))
F_={k:np.array(v,float) for k,v in FIT.items()}
D=np.load('/home/claude/bake/hi/cat_Wolf.npz',allow_pickle=True);HV=D['v'].astype(float);HF=D['f'];HUV=D['uv'];VC=np.load('wolf_vc.npy').astype(float)
bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene
B=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];G=lambda v:np.c_[v[:,0],v[:,2],-v[:,1]]
def mk(n,v,f,uv=None):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',B(v).astype('f4').ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
    if uv is not None:q=uv[f.ravel()].copy();q[:,1]=1-q[:,1];me.uv_layers.new(name='u').data.foreach_set('uv',q.astype('f4').ravel())
    me.update();me.validate();o=bpy.data.objects.new(n,me);SC.collection.objects.link(o);return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def dec(o,n):act(o);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/len(o.data.polygons));bpy.ops.object.modifier_apply(modifier='d')
def sub(m):k=m[HF].all(1);u,i=np.unique(HF[k],return_inverse=True);return u,i.reshape(-1,3)
def co(o):
    a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',a);return G(a.reshape(-1,3)).astype(float)
headM=(HV[:,2]>.395-(HV[:,1]-.62).clip(0,.12)*.35)&(HV[:,1]>.55);pawM=HV[:,1]<.072
LO=[];
for nm,m,n in(('head',headM,17000),('paw',pawM,5200)):
    u,f=sub(m);o=mk(nm,HV[u],f);act(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0005);bpy.ops.object.mode_set(mode='OBJECT');dec(o,n);LO.append(o);say(nm,len(o.data.polygons))
Z=np.load('wolf_body.npz');o=mk('body',Z['v'],Z['f']);dec(o,13500);LO.append(o)
# pictures: unfolded, the head gets the most room
for o,k in zip(LO,(2.1,1.25,1.)):
    act(o);bpy.ops.object.shade_smooth();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0,area_weight=.6);bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
    d=o.data;a=np.empty(len(d.loops)*2,'f4');d.uv_layers[0].data.foreach_get('uv',a);d.calc_loop_triangles();uv=a.reshape(-1,2).astype(float);lt=np.empty(len(d.loop_triangles)*3,'i4');d.loop_triangles.foreach_get('loops',lt);li=np.empty(len(d.loops),'i4');d.loops.foreach_get('vertex_index',li);lt=lt.reshape(-1,3);P=co(o)[li]
    ar=lambda x:np.abs((x[:,1,0]-x[:,0,0])*(x[:,2,1]-x[:,0,1])-(x[:,2,0]-x[:,0,0])*(x[:,1,1]-x[:,0,1])).sum()/2;A3=np.linalg.norm(np.cross(P[lt][:,1]-P[lt][:,0],P[lt][:,2]-P[lt][:,0]),axis=1).sum()/2
    d.uv_layers[0].data.foreach_set('uv',(uv*k*math.sqrt(A3/ar(uv[lt]))).astype('f4').ravel());d.uv_layers[0].name='uv'
bpy.ops.object.select_all(action='DESELECT')
for o in LO:o.select_set(True)
part=[len(o.data.vertices) for o in LO];bpy.context.view_layer.objects.active=LO[0];bpy.ops.object.join();lo=LO[0];act(lo);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0022,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
me=lo.data;n=len(me.vertices);V=co(lo);PT=np.repeat([0,1,2],part);PT=PT[:n];nr=np.empty(n*3,'f4');me.vertices.foreach_get('normal',nr);NV=G(nr.reshape(-1,3)).astype(float);say('joined',n,len(me.polygons))
ed=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);AD=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(n,n)).tocsr();DG=np.maximum(np.asarray(AD.sum(1)).ravel(),1)
def blur(a,k,w=.5):
    for _ in range(k):a=(1-w)*a+w*(AD@a)/DG[:,None]
    return a
# ---------------- bones
x,y,z=V.T;BN=['pelvis','chest','neck','head','jaw','earL','earR','tail1','tail2','tail3','tail4']+[a+b+c for a in'fh' for b in'lr' for c in'ULF'];BI={b:i for i,b in enumerate(BN)};W=np.zeros((n,len(BN)))
def seg(a,b):
    ab=b-a;t=np.clip(((V-a)@ab)/(ab@ab),0,1);return np.linalg.norm(V-a-t[:,None]*ab,axis=1),t
left=np.ones(n)
def give(b,w_):
    global left
    W[:,BI[b]]+=left*w_;left=left*(1-w_)
HD=PT==0;PW=PT==1;jw=jawW(V)*HD;give('jaw',jw)
for s,e in((1,'earL'),(-1,'earR')):
    a=F_['ear']*[s,1,1];b=F_['earTip']*[s,1,1];ab=b-a;t=((V-a)@ab)/(ab@ab);give(e,HD*ss(.0,.5,t)*(x*s>.03)*(y>.795)*ss(.478,.455,z-.25*(y-.83).clip(0)))
tl=F_['tail'];tp=np.vstack([[0,.565,-.43],tl]);dT=np.min([seg(tp[i],tp[i+1])[0] for i in range(4)],0);tw=ss(-.445,-.50,z)*(~HD)*(~PW)*(y<.64)*ss(.10,.06,np.abs(x));tw*=np.where(y<.47,(np.abs(x)<.085)&(z<-.45-.0*y),1)
ax=(V-tl[0])@unit(tl[3]-tl[0]);L=(tl[3]-tl[0])@unit(tl[3]-tl[0]);c1,c2=[(q-tl[0])@unit(tl[3]-tl[0]) for q in tl[1:3]]
t4=0*ax;give('tail3',tw*ss(c2-.05,c2+.05,ax));give('tail2',tw*ss(c1-.05,c1+.05,ax));give('tail1',tw)
for q,K,UU,rr,z0 in(('f','fknee','fsh',.30,.17),('h','hknee','hhip',.27,-.37)):
    for s,sd in((1,'l'),(-1,'r')):
        m=(x*s>0)*((z>-.12) if q=='f' else (z<=-.12))*(~HD);an=F_['fank' if q=='f' else 'hank'];kn=F_[K]
        give(q+sd+'F',m*ss(an[1]+.018,an[1]-.03,y));give(q+sd+'L',m*ss(kn[1]+.045,kn[1]-.04,y))
        if q=='f':up=ss(.47,.33,y)*ss(.02,.065,x*s)+ss(.60,.44,y)*ss(.055,.10,x*s)*ss(.02,.10,z)*.55
        else:up=ss(.50,.37,y)*ss(.015,.06,x*s)+ss(.60,.42,y)*ss(.04,.085,x*s)*ss(-.20,-.29,z)*.65
        give(q+sd+'U',np.clip(m*up,0,1))
hd=np.where(HD,ss(.335,.41,z),ss(.35,.47,z+(y-.66)*.5));give('head',hd);d=unit(F_['head']-F_['sh']);a=(V-F_['sh'])@d;give('neck',ss(.035,.20,a)*ss(.14,.26,z+(y-.55)*.6));give('chest',ss(-.16,.10,z));W[:,0]+=left
hard=(jw>.0)&HD;Ws=blur(W.copy(),14);Ws2=blur(W.copy(),2);k=(~HD)[:,None]*ss(.06,.11,y)[:,None];W=Ws*k+Ws2*(1-k);W[HD]=np.where((z[HD]>.44)[:,None],0,0)+W[HD]
m=HD&(z>.50);W[m]=0;W[m,BI['jaw']]=jw[m];W[m,BI['head']]=1-jw[m];W=np.maximum(W,0);W/=W.sum(1,keepdims=True)
say('weights',{b:int((W.argmax(1)==i).sum()) for b,i in BI.items()})
# ---------------- which way the hair lies, and how long it is
dr=np.zeros((n,3));sg=np.sign(x);side=np.clip(np.abs(NV[:,0]),0,1)
trunk=np.c_[0*x,-.18-.55*side,-1+0*x];neckd=np.c_[.15*sg,-.45-.75*ss(.0,.8,NV[:,2])-.3*side,-1+.9*ss(.0,.8,NV[:,2])];leg=np.c_[0*x,-1+0*x,-.22+0*x];legh=np.c_[0*x,-1+0*x,-.45+0*x]
for b,v in(('pelvis',trunk),('chest',trunk),('neck',neckd)):dr+=W[:,[BI[b]]]*v
for s in'lr':
    for c in'ULF':dr+=W[:,[BI['f'+s+c]]]*leg+W[:,[BI['h'+s+c]]]*legh
tdir=[unit(tl[i+1]-tl[i]) for i in range(3)]
for i,b in enumerate(('tail1','tail2','tail3')):dr+=W[:,[BI[b]]]*(tdir[i]+np.array([0,-.1,0]))
hdir=np.c_[sg*.30*ss(0,.09,np.abs(x)),.28*ss(.64,.76,y)-.25*ss(.68,.60,y),-1+0*x];dr+=(W[:,[BI['head']]]+W[:,[BI['jaw']]])*hdir
for s,e in((1,'earL'),(-1,'earR')):dr+=W[:,[BI[e]]]*unit((F_['earTip']-F_['ear'])*[s,1,1])
foot=PW[:,None];dr=np.where(foot,np.c_[0*x,-.5+0*x,.9+0*x],dr)
dr=unit(blur(dr,10));dr=unit(dr-(dr*NV).sum(1,keepdims=True)*NV*.85)
kt=cKDTree(HV);_,ii=kt.query(V,k=6);vc=VC[ii].mean(1)
ln=np.zeros(n);w_=lambda b:W[:,BI[b]]
up_=ss(.1,.8,NV[:,1]);back=ss(.50,.60,y)
ln+=(w_('pelvis')+w_('chest'))*(.030+.014*up_+.012*ss(-.2,-.8,NV[:,1]));ln+=w_('neck')*(.052+.012*ss(.0,.7,NV[:,2])+.008*up_)
for s in'lr':
    ln+=w_('f'+s+'U')*(.013+.016*ss(.33,.50,y));ln+=w_('h'+s+'U')*(.017+.016*ss(-.25,-.40,z)+.006*ss(.3,.5,y));ln+=(w_('f'+s+'L')+w_('h'+s+'L'))*(.008+.010*ss(-.0,-.7,NV[:,2])*ss(.12,.24,y));ln+=(w_('f'+s+'F')+w_('h'+s+'F'))*.008
for b,l in(('tail1',.040),('tail2',.052),('tail3',.050)):ln+=w_(b)*l
f0=.004+.007*ss(.60,.50,z)+.020*ss(.46,.39,z)+.012*ss(.05,.12,np.abs(x))*ss(.56,.47,z)+.005*ss(.735,.765,y);ln+=(w_('head')+w_('jaw'))*f0;ln+=(w_('earL')+w_('earR'))*.0075
eye=np.minimum(np.linalg.norm(V-[.076,.714,.555],axis=1),np.linalg.norm(V-[-.079,.714,.555],axis=1))
skin=ss(.021,.036,eye)*np.where(HD,1,1)
mouth=HD&(z>.535)&(y<np.interp(z,[.53,.55,.58,.60,.62,.64,.655,.66],[.65,.648,.648,.640,.630,.620,.612,.60]))&(jw<.5)
redd=HD&(z>.53)&((vc[:,0]-vc[:,2]>24)|(vc.max(1)<26))&(y<.66);nose=HD&(z>.655)&(y>.618)&(vc.max(1)<62);mi=(mouth|redd|nose).astype(float);mi=blur(mi[:,None],2)[:,0];skin=skin*(1-ss(.25,.6,mi))
claw=PW&((vc.max(1)<60)|(y<.012));skin=skin*(1-claw)
inner=HD&(y>.835)&(NV[:,2]>.35)&(vc.max(1)<50);skin=skin*(1-.8*inner)
ln=blur((ln)[:,None],6)[:,0]*skin;ln=np.where(HD&(z>.52),np.minimum(ln,.0075+.005*ss(.735,.765,y)),ln);say('fur',np.percentile(ln,[5,50,95]).round(4))
# ---------------- the calm face: lips down over the teeth, teeth up, brow up
lip=np.interp(z,[.54,.55,.58,.60,.62,.64,.655,.68],[.650,.647,.646,.640,.630,.620,.611,.611]);up=HD&(jw<.5)&(z>.54)
teeth=up&(y<lip-.0015)&(z<.657);cal=np.zeros((n,3));cal[:,1]+=np.where(teeth,.018,0)-np.where(up&~teeth,.0075*ss(.030,.0,y-lip)*ss(.545,.575,z),0)
bw=HD*ss(.034,.012,np.linalg.norm((V-[0,.742,.588])*[0,1,.6]+np.c_[np.abs(x)-.042,0*x,0*x],axis=1));cal[:,1]+=.0085*bw;cal[:,2]-=.003*bw;cal=np.where(teeth[:,None],cal,blur(cal,2))
# ---------------- colours
lt=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',lt);LUV=lt.reshape(-1,2).astype(float);LUV[:,1]=1-LUV[:,1];me.calc_loop_triangles();TL=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',TL);TL=TL.reshape(-1,3);LI=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',LI)
tb=(PT[LI[TL[:,0]]]==2);pos,mb=raster(LUV,TL[tb],np.c_[V,dr,NV,ln[:,None],W[:,[BI['neck'],BI['tail1'],BI['tail2'],BI['tail3']]]][LI],SZ);say('raster',mb.mean())
Pq=pos[mb];p=Pq[:,:3];dd=unit(Pq[:,3:6]);nn=unit(Pq[:,6:9]);lq=Pq[:,9];wn=Pq[:,10];wt=Pq[:,11:14].sum(1);px,py,pz=p.T
q=p-.90*dd*(p*dd).sum(1,keepdims=True);s1=noise(q*[520]*3);s2=noise(q*210+9);s3=noise(q*80+31);big=noise(p*9+3);mid=noise(p*[22,22,22]+5)
strand=.55*s1+.35*s2+.25*s3
C=lambda r,g,b:np.array([r,g,b],float);DK=C(52,50,48);GR=C(92,88,82);TAN=C(126,111,90);LT=C(160,150,134);CR=C(184,175,160)
yy=py+.020*big+.016*mid;col=np.repeat(GR[None],len(p),0)
def mixc(c,k):
    global col
    col=col*(1-k[:,None])+c*k[:,None]
legz=ss(.36,.26,py);bell_=ss(-.25,-.75,nn[:,1])*ss(.50,.42,py);mixc(TAN,.55*ss(.53,.44,yy)*(1-wt));mixc(LT,.75*ss(.45,.37,yy)*(1-legz)*(1-wt));mixc(CR,.8*bell_*(1-wt))
mixc(TAN*1.06,.6*legz);mixc(CR,ss(.24,.10,yy)*.85);front=ss(.10,.17,pz)*legz;mixc(DK*1.2,.55*front*ss(.25,.9,nn[:,2])*ss(.10,.2,py)) 
inl=legz*ss(.2,.8,-np.sign(px)*nn[:,0]);mixc(CR,.6*inl)
sad=ss(.50,.60,yy)*(1-wt)*(1-.45*wn);mixc(DK,.82*sad);band=np.exp(-((pz-.055+.05*big)/.035)**2)*ss(.46,.56,py)*(1-wt);mixc(LT*.86,.42*band)
chest=ss(.15,.7,nn[:,2])*wn*ss(.70,.55,py);mixc(LT,.65*chest);mixc(C(72,68,62),.55*wn*(1-chest)*ss(.50,.62,py))
ta=wt;mixc(GR*.95,.9*ta);mixc(DK*.9,ta*.75*ss(-.1,.6,nn[:,1]*.5-nn[:,2]*.5+.1*big));mixc(LT,ta*.55*ss(.2,.9,nn[:,2]));mixc(DK*.62,ss(.205,.15,py)*(pz<-.55)*(ta>.3))
col*=(1+.30*strand+.10*mid)[:,None];tips=ss(.25,.7,s2*.6+s3*.6)*sad;col=col*(1-.35*tips[:,None]);grz=ss(.35,.8,s1*.5+s2*.7)*ss(.44,.56,py);col=col*(1+.45*grz[:,None])
ALB=np.zeros((SZ,SZ,3),'f4');ALB[mb]=col.clip(4,235)
hb=np.zeros((SZ,SZ),'f4');hb[mb]=strand*.5+.5*s2;gx=cv2.Sobel(hb,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(hb,cv2.CV_32F,0,1,ksize=3)/8;er=cv2.erode(mb.astype('u1'),np.ones((3,3),'u1'))>0;gx[~er]=0;gy[~er]=0
NB=np.dstack([-gx*1.6,gy*1.6,np.ones_like(gx)]);NB/=np.linalg.norm(NB,axis=2,keepdims=True);say('coat painted')
np.savez('wolf_stage.npz',V=V,PT=PT)
# head and paws: pressed from the original
u,f=sub(headM|pawM);hi=mk('hi',HV[u],f,HUV[u]);hi.data.polygons.foreach_set('use_smooth',np.ones(len(hi.data.polygons),bool))
m=bpy.data.materials.new('h');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();im=bpy.data.images.load('/home/claude/bake/'+str(D['img']));im.colorspace_settings.name='sRGB';ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im;em=nt.nodes.new('ShaderNodeEmission');ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(ti.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],ou.inputs[0]);hi.data.materials.append(m)
bk=lo.copy();bk.data=lo.data.copy();SC.collection.objects.link(bk);import bmesh;bm=bmesh.new();bm.from_mesh(bk.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(PT==2)[0]],context='VERTS');bm.to_mesh(bk.data);bm.free()
bk.data.materials.clear();m2=bpy.data.materials.new('b');m2.use_nodes=True;tn=m2.node_tree.nodes.new('ShaderNodeTexImage');m2.node_tree.nodes.active=tn;bk.data.materials.append(m2)
SC.render.engine='CYCLES';SC.cycles.samples=4;R=SC.render.bake;R.use_selected_to_active=True;R.cage_extrusion=.006;R.max_ray_distance=.02;R.margin=0
res={}
for k,t,cs in(('alb','EMIT','sRGB'),('nor','NORMAL','Non-Color'),('ao','AO','Non-Color')):
    i=bpy.data.images.new(k,SZ,SZ,alpha=True,float_buffer=True);i.colorspace_settings.name='Non-Color';i.generated_color=(0,0,0,0);tn.image=i;SC.cycles.samples=4 if k!='ao' else 24;bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);bk.select_set(True);bpy.context.view_layer.objects.active=bk
    if k=='ao':R.use_selected_to_active=False;hi.hide_render=True;hi.select_set(False)
    bpy.ops.object.bake(type=t);a=np.empty(SZ*SZ*4,'f4');i.pixels.foreach_get(a);res[k]=a.reshape(SZ,SZ,4)[::-1].copy();say('baked',k)
hp,hm=raster(LUV,TL[~tb],np.c_[V,NV][LI],SZ);A_=res['alb'];mh=A_[...,3]>.5;c=A_[...,:3].clip(0,1);c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)*255;ALB[mh]=c[mh]*1.18
k=(hm*ss(.545,.50,hp[...,2])*ss(.635,.60,hp[...,1])*(hp[...,1]>.3))[...,None];ALB=ALB*(1-k)+(LT*.95*(1+.16*noise(hp[...,:3]*[260,260,60]))[...,None])*k;ao=res['ao'][...,0];ALB[mh]*=(.55+.45*ao[mh])[:,None];NM=NB.copy();q_=res['nor'][...,:3]*2-1;ok=mh&(q_[...,2]>.15);NM[ok]=q_[ok];NM[mh&~ok]=[0,0,1]
al=mb|mh;ALB=dilate(ALB,al);NM=dilate(NM.astype('f4'),al)
cv2.imwrite(OUT+'/wolf_color.webp',ALB[...,::-1].clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(OUT+'/wolf_normal.webp',((NM[...,::-1]+1)*127.5).clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88])
# ---------------- out
g=GLB();AT=np.c_[W,dr,ln[:,None]/.06,cal/.03,W[:,[BI['jaw']]]]
def put(o,name,A,ex):
    me=o.data;me.calc_loop_triangles();k=len(me.loops);li=np.empty(k,'i4');me.loops.foreach_get('vertex_index',li);uv=np.empty(k*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);P=co(o);nr=np.empty(len(P)*3,'f4');me.vertices.foreach_get('normal',nr);Nn=G(nr.reshape(-1,3));tr=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',tr)
    q,inv=np.unique(np.c_[li,np.round(uv*65535)],axis=0,return_inverse=True);inv=inv.ravel();v=q[:,0].astype(int);U=q[:,1:]/65535;U[:,1]=1-U[:,1];nb=len(BN);w=A[v][:,:nb];oo=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,oo,1)
    g.put(name,P[v],Nn[v],U,oo,ww,dict(_FUR=A[v][:,nb:nb+4],_FACE=A[v][:,nb+4:nb+8]),inv[tr].reshape(-1,3),ex);say(name,len(tr)//3,'corners',len(v))
put(lo,'wolf',AT,dict(beast=dict(bones=BN,jaw=[0,HJ[0],HJ[1]],shut=.31,eyes=[[.0655,.7135,.5272],[-.0690,.7145,.5272]],eyeR=.0338,fur=.06,face=.03)))
kd=cKDTree(V)
for nm,k in(('wolf_mid',12000),('wolf_far',2600)):
    o=lo.copy();o.data=lo.data.copy();SC.collection.objects.link(o);dec(o,k);put(o,nm,AT[kd.query(co(o))[1]],{})
g.save(OUT+'/wolf.glb','wolf');say('done',os.path.getsize(OUT+'/wolf.glb'))
