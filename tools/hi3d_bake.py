#!/usr/bin/env python3
"""Hi3D asset sheets -> textured low-poly pack: shape simplified, the original albedo baked onto it, soft normals.

  python3 tools/hi3d_bake.py tools/cfg/<pack>.json

Same config as hi3d_pack.py ("sheets" with "merge"/"items", "tris" per category, "palette"), plus
  "atlas": texture size (4096), "soft": how much the normals bulge outward from the crown (0..1, 0.55) for a rounded, fluffy shade.
Steps per asset: quadric simplify (welded) -> smooth vertex normals blended with a radial bulge -> every triangle gets its own
spot in one shared atlas (Morton order, so neighbours in the atlas are neighbours on the tree and mip levels blend sensibly) ->
each texel is baked from the full-detail model: the 3D point under the texel takes the colour of the nearest surface sample of the
original (texture read at full resolution). Writes models/<name>.json (POSITION, NORMAL, TEXCOORD_0; one material) + <name>_color.jpg.
"""
import sys,os,json,base64,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from hi3d_import import load_glb,detect_flip,palette_grade
from hi3d_pack import split,quadric
Image.MAX_IMAGE_PIXELS=None

def sheet_assets(sh,cfg):
  V,UV,I,img=load_glb(sh['src']);flip,_=detect_flip(V,UV,I,img)
  if flip:UV=UV.copy();UV[:,1]=1-UV[:,1]
  groups=split(V,I)
  for m in sh.get('merge',[]):
    sel=np.logical_or.reduce([groups[k][0] for k in m]);q=V[I[sel]].reshape(-1,3);groups[m[0]]=(sel,q.min(0),q.max(0))
    for k in sorted(m[1:],reverse=True):groups.pop(k)
  assert len(groups)==len(sh['items']),f"{len(groups)} pieces, {len(sh['items'])} items"
  tex=np.asarray(palette_grade(img,cfg.get('palette',0.12)))
  out=[]
  for (sel,_,_),it in zip(groups,sh['items']):
    if not it.get('skip'):out.append((it,V,UV,I[sel],tex))
  return out

def samples(V,UV,Is,tex):
  """surface samples of the full-detail asset: per face its centre and three points toward the corners, coloured from the texture"""
  h,w,_=tex.shape;T=V[Is];U=UV[Is];P=[];C=[]
  for wts in ((1/3,1/3,1/3),(0.6,0.2,0.2),(0.2,0.6,0.2),(0.2,0.2,0.6)):
    a=np.array(wts)[None,:,None];p=(T*a).sum(1);uv=(U*a).sum(1)
    P.append(p);C.append(tex[np.clip((uv[:,1]%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)])
  return cKDTree(np.concatenate(P)),np.concatenate(C)

def soft_normals(P,F,bulge):
  n=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
  for k in range(3):np.add.at(n,F[:,k],fn)
  n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
  lo,hi=P.min(0),P.max(0);c=np.array([(lo[0]+hi[0])/2,lo[1]+0.62*(hi[1]-lo[1]),(lo[2]+hi[2])/2])
  r=P-c;r[:,1]*=0.6;r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-12
  t=np.clip((P[:,1]-lo[1])/(hi[1]-lo[1]+1e-9)/0.3,0,1)[:,None]   # the trunk foot keeps its own normals, the crown bulges
  n=n+bulge*t*r;return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)

def morton(c):
  q=((c-c.min(0))/(np.ptp(c,0).max()+1e-9)*1023).astype(np.int64);m=np.zeros(len(c),np.int64)
  for b in range(10):
    for a in range(3):m|=((q[:,a]>>b)&1)<<(3*b+a)
  return m

def main(cfg):
  name=cfg['name'];AT=cfg.get('atlas',4096);assets=[]
  for sh in cfg['sheets']:assets+=sheet_assets(sh,cfg)
  low=[]
  for it,V,UV,Is,tex in assets:
    P,F=quadric(V,Is,cfg['tris'].get(it['cat'],1500))
    F=F[np.argsort(morton(P[F].mean(1)))];low.append((it,V,UV,Is,tex,P,F))
  ncell=sum((len(F)+1)//2 for *_,F in low);G=int(np.ceil(np.sqrt(ncell)));S=AT//G
  print(f'{ncell} cells, grid {G}, cell {S}px')
  # one cell holds two triangles: A = lower-left half, B = upper-right half, corners pulled in so bilinear reads stay inside
  e=1.0;A=np.array([[e,e],[S-2.5*e,e],[e,S-2.5*e]]);B=np.array([[S-e,S-e],[2.5*e,S-e],[S-e,2.5*e]])
  ly,lx=np.mgrid[0:S,0:S]+0.5;lx=lx.ravel();ly=ly.ravel();inB=(lx+ly)>S
  def bary(T,x,y):
    (x0,y0),(x1,y1),(x2,y2)=T;d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
    a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/d;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/d;w=np.clip(np.c_[a,b,1-a-b],0,None);return w/w.sum(1,keepdims=True)
  WA,WB=bary(A,lx,ly),bary(B,lx,ly);Wl=np.where(inB[:,None],WB,WA)
  atlas=np.zeros((G*S,G*S,3),np.uint8);cell=0;geo=b'';acc=[];bvs=[];meshes=[];nodes=[]
  for it,V,UV,Is,tex,P,F in low:
    kd,col=samples(V,UV,Is,tex);nf=len(F);nc=(nf+1)//2
    Fp=np.r_[F,F[-1:]] if nf%2 else F;T=P[Fp].reshape(nc,2,3,3)            # per cell: [A tri, B tri]
    TT=np.where(inB[None,:,None,None],T[:,1][:,None],T[:,0][:,None])      # (nc,S*S,3,3)
    pts=(TT*Wl[None,:,:,None]).sum(2).reshape(-1,3)
    _,nn=kd.query(pts,k=3,workers=-1);c=col[nn].mean(1).reshape(nc,S,S,3).astype(np.uint8)
    for k in range(nc):
      gi=cell+k;ox,oy=(gi%G)*S,(gi//G)*S;atlas[oy:oy+S,ox:ox+S]=c[k]
    # vertex data, three own vertices per face (each face has its own atlas spot); normals are the soft shared ones
    Nn=soft_normals(P,F,cfg.get('soft',0.55))
    sz=it['size'];ax='xyz'.index(sz[0]);s=sz[1]/max(np.ptp(P[:,ax]),1e-6);ctr=np.array([(P[:,0].max()+P[:,0].min())/2,P[:,1].min(),(P[:,2].max()+P[:,2].min())/2])
    Pos=((P[F]-ctr)*s).reshape(-1,3).astype('<f4');Nor=Nn[F].reshape(-1,3).astype('<f4')
    uv=np.zeros((nf,3,2))
    for f in range(nf):
      gi=cell+f//2;ox,oy=(gi%G)*S,(gi//G)*S;uv[f]=(B if f%2 else A)+[ox,oy]
    Uv=(uv.reshape(-1,2)/(G*S)).astype('<f4');cell+=nc
    for arr in (Pos,Nor,Uv):
      b=arr.tobytes();bvs.append({'buffer':0,'byteOffset':len(geo),'byteLength':len(b),'target':34962});geo+=b
    k=len(bvs)-3;acc+=[{'bufferView':k,'componentType':5126,'count':len(Pos),'type':'VEC3','min':Pos.min(0).tolist(),'max':Pos.max(0).tolist()},
      {'bufferView':k+1,'componentType':5126,'count':len(Pos),'type':'VEC3'},{'bufferView':k+2,'componentType':5126,'count':len(Pos),'type':'VEC2'}]
    a=len(acc)-3;meshes.append({'name':it['name'],'primitives':[{'attributes':{'POSITION':a,'NORMAL':a+1,'TEXCOORD_0':a+2},'material':0}]})
    nodes.append({'name':it['name'],'mesh':len(meshes)-1,'extras':{'cat':it['cat'],'size':np.ptp(Pos,0).round(3).tolist()}})
    print(f"  {it['name']:16s} {it['cat']:8s} {nf:5d} tris  {np.ptp(Pos,0).round(2).tolist()} m",flush=True)
  img=Image.fromarray(atlas);img.save(os.path.join('models',name+'_color.jpg'),quality=cfg.get('jpg',88))
  J={'asset':{'version':'2.0','generator':'Paperland hi3d_bake'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,
     'accessors':acc,'bufferViews':bvs,'buffers':[{'byteLength':len(geo),'uri':'data:application/octet-stream;base64,'+base64.b64encode(geo).decode()}],
     'images':[{'uri':name+'_color.jpg'}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'textures':[{'source':0,'sampler':0}],
     'materials':[{'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'doubleSided':True}]}
  json.dump(J,open(os.path.join('models',name+'.json'),'w'),separators=(',',':'))
  print(f"wrote models/{name}.json ({len(meshes)} assets, {len(geo)//1024} KB geometry) + {name}_color.jpg {G*S}px")
if __name__=='__main__':main(json.load(open(sys.argv[1])))
