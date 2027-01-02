# Jan 2: a seamless floor of fallen leaves, rendered from above: R light, G a number per leaf (which leaves show, and their colour), A shape. Into models/leaffloor.webp
import sys,math,random,numpy as np
sys.argv=[sys.argv[0],'--','/home/claude/film/'];exec(open(__file__.replace('leaffloor','filmbough')).read().split("if __name__=='__main__'")[0])
S.render.resolution_x=S.render.resolution_y=1024;rng=random.Random(12);m=M();N=760
for i in range(N):
    x,y=rng.random(),rng.random();a=rng.random()*6.283;l=rng.uniform(.028,.050);o=rng.choice((MAP,MAP,OAK,BIR));d=Vector((math.cos(a),math.sin(a),rng.uniform(-.15,.15)));n=Vector((rng.uniform(-.45,.45),rng.uniform(-.45,.45),1)).normalized();z=.004+i*.00006
    m.m0=len(m.v);st=rng.getstate()
    for ox in(-1,0,1):
        for oy in(-1,0,1):
            X,Y=x-.5+ox,y+oy
            if -.58<X<.58 and -.08<Y<1.08:m.leaf(Vector((X,Y,z)),d,n,l,0,o)
cam.location=(0,.5,3)
# numbers must agree across the seam: colour by place of the leaf root, not by island
def hue():
    q=mat('wood',.5);nt=q.node_tree;e=[k for k in nt.nodes if k.type=='EMISSION'][0];v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='id';nt.links.new(v.outputs[0],e.inputs[0]);return q
vid=[];k=0;rng=random.Random(12);ids=[]
me_ids=[]
o=m.obj([mat('lit')]);me=o.data;att=me.color_attributes.new('id','FLOAT_COLOR','POINT');co=np.array([v.co for v in me.vertices]);col=np.zeros((len(co),4),np.float32)
# every leaf has the same number of points as its outline needs: walk the faces by island
import collections
par=list(range(len(co)))
def f_(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for p in me.polygons:
    r=f_(p.vertices[0])
    for q in p.vertices[1:]:par[f_(q)]=r
root={}
for i in range(len(co)):root.setdefault(f_(i),[]).append(i)
for r,L in root.items():
    c=co[L[0]];h=abs(math.sin(round((c[0]+.5)%1*500)*12.9898+round(c[1]%1*500)*78.233)*43758.5453)%1;col[L]=(h,h,h,1)
att.data.foreach_set('color',col.ravel())
def go(kind,q,bg,sm,s):
    o.data.materials[0]=q;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);W.node_tree.nodes['Background'].inputs[1].default_value=bg;sun.hide_render=not s;S.cycles.samples=sm;S.render.filepath=OUT+'lf_'+kind+'.png';bpy.ops.render.render(write_still=True)
go('lit',mat('lit'),.5,40,1);go('id',hue(),0,12,0)
from PIL import Image
from scipy.ndimage import distance_transform_edt as E
a=np.asarray(Image.open(OUT+'lf_lit.png')).astype(np.float32)/255;b=np.asarray(Image.open(OUT+'lf_id.png')).astype(np.float32)/255;A=a[...,3];s=A>.6;l=a[...,0];lo,hi=np.percentile(l[s],[2,98]);l=np.clip((l-lo)/(hi-lo),0,1)*.9+.08
ix=E(~s,return_distances=False,return_indices=True);l=l[ix[0],ix[1]];h=b[...,0][ix[0],ix[1]]
r=(np.stack([l,h,h*0,A],-1)*255).astype(np.uint8);Image.fromarray(r).save('/home/claude/survival-/models/leaffloor.webp',quality=88,alpha_quality=92,method=6,exact=True)
pal=np.array([[.62,.15,.06],[.80,.36,.09],[.85,.56,.14],[.42,.22,.11]]);c=pal[(h*3.99).astype(int)]*(.45+1.1*l[...,None]);g=np.array([.24,.25,.13]);v=g*(1-A[...,None])+c*A[...,None];Image.fromarray((np.tile(v,(1,1,1)).clip(0,1)**.8*255).astype(np.uint8)).save('/tmp/v.jpg');print('cover',A.mean())
