#!/usr/bin/env python3
"""Hi3D asset sheet (many props merged into one mesh, laid out side by side) -> one game pack file with one mesh per asset.

  python3 tools/hi3d_pack.py tools/cfg/<pack>.json

The sheet is split into its separate pieces (welded vertices -> connected parts; parts whose boxes overlap form one asset),
ordered top row first, left to right; `items` in the config name them in that order. An item can be cut in two along an axis
(`cut`: {"axis":"x"|"y","at":value,"names":[low,high]}) when the sheet had two props touching.
Each asset is simplified by vertex clustering (nearby vertices merge on a grid, coarser until it fits the category's triangle
budget; leafy props are thousands of tiny texture islands, which a seam-keeping simplifier cannot reduce), coloured per face
from the texture (flat colours, the game's paper look; no texture is needed in game), stood on y=0, centred in x/z and scaled
so its `size` extent is that many metres.
The sheet's front (+z, towards the camera that made it) stays +z: hang vines and cliff pieces so +z faces away from the wall.
Writes models/<name>.json: one node + mesh per asset (POSITION + COLOR_0, flat per face; extras: category, size).
Config: {"src", "name", "palette" (0.3, pull toward the game palette), "tris": {category: budget}, "items": [{"name","cat","size":[axis,metres]} | {"cut":...,"cat",...}]}
"""
import sys,os,json,struct,base64,subprocess
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from hi3d_import import load_glb,detect_flip,palette_grade

def split(V,I):
  k=np.round(V*2e4).astype(np.int64);_,wid=np.unique(k,axis=0,return_inverse=True);wid=wid.ravel();n=wid.max()+1
  W=wid[I];r=np.r_[W[:,0],W[:,1]];c=np.r_[W[:,1],W[:,2]]
  nc,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(n,n)),directed=False);fl=lab[W[:,0]]
  mn=np.full((nc,3),9.);mx=np.full((nc,3),-9.);P=V[I].reshape(-1,3);L=np.repeat(fl,3);np.minimum.at(mn,L,P);np.maximum.at(mx,L,P)
  par=list(range(nc))
  def f(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
  e=0.004;o=np.argsort(mn[:,0])
  for i,a in enumerate(o):
    for b in o[i+1:]:
      if mn[b,0]>mx[a,0]+e:break
      if mn[b,1]<=mx[a,1]+e and mx[b,1]>=mn[a,1]-e and mn[b,2]<=mx[a,2]+e and mx[b,2]>=mn[a,2]-e:par[f(a)]=f(b)
  g=np.array([f(a) for a in range(nc)]);fg=g[fl];groups=[]
  for gi in np.unique(g):
    sel=fg==gi
    if sel.sum()<200:continue
    q=V[I[sel]].reshape(-1,3);groups.append((sel,q.min(0),q.max(0)))
  groups.sort(key=lambda t:(-round(float(t[2][1]),1),float(t[1][0])))
  return groups

def cluster(V,I,tris):
  """vertex clustering: snap welded vertices to a grid, merge each cell to its mean, drop collapsed and repeated faces"""
  uu,inv=np.unique(I,return_inverse=True);V=V[uu];I=inv.reshape(-1,3)   # this asset's vertices only
  k=np.round(V*2e4).astype(np.int64);_,u,wid=np.unique(k,axis=0,return_index=True,return_inverse=True);Vw=V[u];F=wid.ravel()[I]
  ext=(Vw.max(0)-Vw.min(0)).max()
  for res in (90,72,60,50,42,36,30,26,22,18,15,12,10,8):
    c=np.floor((Vw-Vw.min(0))/(ext/res)).astype(np.int64);_,cid=np.unique(c,axis=0,return_inverse=True);cid=cid.ravel()
    G=cid[F];ok=(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2]);G=G[ok];_,ui=np.unique(np.sort(G,1),axis=0,return_index=True);G=G[np.sort(ui)]
    if len(G)<=tris:break
  n=cid.max()+1;P=np.zeros((n,3));cnt=np.bincount(cid,minlength=n);np.add.at(P,cid,Vw);P/=np.maximum(cnt,1)[:,None]
  return P,G

def load_sheet(sh,cfg):
  V,UV,I,img=load_glb(sh['src']);flip,_=detect_flip(V,UV,I,img)
  if flip:UV=UV.copy();UV[:,1]=1-UV[:,1]
  groups=split(V,I)
  for m in sh.get('merge',[]):   # pieces the splitter left apart (a branch just off its trunk's box): join them, kept at the first one's place
    sel=np.logical_or.reduce([groups[k][0] for k in m]);q=V[I[sel]].reshape(-1,3);groups[m[0]]=(sel,q.min(0),q.max(0))
    for k in sorted(m[1:],reverse=True):groups.pop(k)
  items=sh['items'];assert len(groups)==len(items),f'{len(groups)} pieces in the sheet, {len(items)} items in the config'
  TS=1024;tex=np.asarray(palette_grade(img.resize((TS,TS),Image.LANCZOS),cfg.get('palette',0.3))).astype(np.float32)/255
  assets=[]
  for (sel,mn,mx),it in zip(groups,items):
    if it.get('skip'):continue
    if 'cut' in it:
      c=it['cut'];ax='xyz'.index(c['axis']);cen=V[I[sel]].mean(1)[:,ax];idx=np.where(sel)[0]
      for half,nm,sz in ((cen<c['at'],c['names'][0],c['sizes'][0]),(cen>=c['at'],c['names'][1],c['sizes'][1])):
        s2=np.zeros(len(I),bool);s2[idx[half]]=True;assets.append((nm,it['cat'],sz,s2,V,UV,I,tex))
    else:assets.append((it['name'],it['cat'],it['size'],sel,V,UV,I,tex))
  return assets

def quadric(V,I,tris):
  """weld, then quadric edge collapse (tools/simplify_uv); keeps thin trunks and branch tips that clustering melts away.
  Falls back to clustering on what is left if loose bits keep it over budget."""
  uu,inv=np.unique(I,return_inverse=True);V=V[uu];I=inv.reshape(-1,3)
  k=np.round(V*2e4).astype(np.int64);_,u,wid=np.unique(k,axis=0,return_index=True,return_inverse=True);Vw=V[u];F=wid.ravel()[I]
  ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[ok]
  exe=os.path.join(HERE,'simplify_uv');src=os.path.join(HERE,'simplify_uv.cpp')
  if not os.path.exists(exe):subprocess.check_call(['g++','-O2','-o',exe,src])
  import tempfile
  with tempfile.TemporaryDirectory() as td:
    tin,tout=os.path.join(td,'in.bin'),os.path.join(td,'out.bin')
    with open(tin,'wb') as f:f.write(struct.pack('<II',len(Vw),len(F)));f.write(np.c_[Vw,np.zeros((len(Vw),2))].astype('<f8').tobytes());f.write(F.astype('<u4').tobytes())
    subprocess.check_call([exe,tin,tout,str(tris)],stderr=subprocess.DEVNULL)
    b=open(tout,'rb').read();n,m=struct.unpack('<II',b[:8]);P=np.frombuffer(b,'<f8',n*5,8).reshape(-1,5)[:,:3].copy();G=np.frombuffer(b,'<u4',m*3,8+n*40).reshape(-1,3).astype(np.int64)
  if len(G)>tris*1.25:return cluster(P,G,tris)
  return P,G

def main(cfg):
  """one sheet ({"src","items"}) or several ({"sheets":[{"src","merge","items"},...]}) into one pack"""
  name=cfg['name'];assets=[]
  for sh in cfg.get('sheets',[cfg]):assets+=load_sheet(sh,cfg)
  TS=1024
  meshes=[];geo=b'';acc=[];bvs=[];nodes=[]
  for nm,cat,sz,sel,V,UV,I,tex in assets:
    Is=I[sel];P,F=(quadric if cfg.get('simplify')=='quadric' else cluster)(V,Is,cfg['tris'].get(cat,800))
    fc=V[Is].mean(1);uv=UV[Is].mean(1);fcol=tex[np.clip((uv[:,1]%1*TS).astype(int),0,TS-1),np.clip((uv[:,0]%1*TS).astype(int),0,TS-1)]
    _,nn=cKDTree(fc).query(P[F].mean(1),k=6);C=fcol[nn].mean(1)
    ax='xyz'.index(sz[0]);s=sz[1]/max(P[:,ax].max()-P[:,ax].min(),1e-6)
    N=np.c_[(P[:,0]-(P[:,0].max()+P[:,0].min())/2)*s,(P[:,1]-P[:,1].min())*s,(P[:,2]-(P[:,2].max()+P[:,2].min())/2)*s].astype('<f4')
    N=N[F].reshape(-1,3);Cv=np.repeat(C,3,axis=0).astype('<f4')   # flat: three own vertices per face, one colour
    for arr,tgt in ((N,34962),(Cv,34962)):
      b=arr.tobytes();bvs.append({'buffer':0,'byteOffset':len(geo),'byteLength':len(b),'target':tgt});geo+=b
    k=len(bvs)-2;acc+=[{'bufferView':k,'componentType':5126,'count':len(N),'type':'VEC3','min':N.min(0).tolist(),'max':N.max(0).tolist()},
      {'bufferView':k+1,'componentType':5126,'count':len(N),'type':'VEC3'}]
    a=len(acc)-2;meshes.append({'name':nm,'primitives':[{'attributes':{'POSITION':a,'COLOR_0':a+1},'material':0}]})
    nodes.append({'name':nm,'mesh':len(meshes)-1,'extras':{'cat':cat,'size':(N.max(0)-N.min(0)).round(3).tolist()}})
    print(f'  {nm:18s} {cat:10s} {len(N)//3:5d} tris  {np.round(N.max(0)-N.min(0),2).tolist()} m')
  J={'asset':{'version':'2.0','generator':'Paperland hi3d_pack'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,
     'accessors':acc,'bufferViews':bvs,'buffers':[{'byteLength':len(geo),'uri':'data:application/octet-stream;base64,'+base64.b64encode(geo).decode()}],
     'materials':[{'name':name,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':1},'doubleSided':True}]}
  json.dump(J,open(os.path.join('models',name+'.json'),'w'),separators=(',',':'))
  print(f'wrote models/{name}.json: {len(assets)} assets, {sum(len(m["primitives"]) for m in meshes)} meshes, {len(geo)//1024} KB geometry')
if __name__=='__main__':main(json.load(open(sys.argv[1])))
