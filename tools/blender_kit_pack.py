#!/usr/bin/env python3
"""Blender-baked asset kit -> one game pack (models/<name>.json + _color.jpg + _normal.jpg).

  python3 tools/blender_kit_pack.py <kit.glb> <bakes dir> <name> <asset1,asset2,...>

Input is what the Blender step writes (see NOTES.md, "Trees via Blender"): one GLB of the light meshes (named <asset>_lo,
metres, base at the origin, own 0..1 UVs; no materials) and per asset <asset>_albedo.png, _ao.png, _normal.png (Blender
bakes, tangent space, OpenGL style). An optional <asset>_far mesh (distant version, same UVs) shares its tile. Every asset gets one tile of a 5-wide grid; its UVs are moved into that tile.
Colour = albedo darkened by the baked crown shadow (AO, strength 0.6), 4096 px. Bump (normal map) at half that size.
The material carries both textures, so GLTFLoader sets up the normal map the way three.js expects it.
"""
import sys,os,re,json,struct,base64,numpy as np
from PIL import Image
AO=float(os.environ.get("KIT_AO",0.6));COLS=5;CSIZE=int(os.environ.get('KIT_SIZE',4096));NSIZE=CSIZE//2
from PIL import ImageDraw,ImageFilter
CATS={}   # name -> category (conifer/autumn/snowy/dead), from tools/cfg/<name>.json if it has items; drives brightness and leaf cards
BRIGHT={'autumn':1.08}

def dilate(a,m,n=24):
  """fill the unbaked black gaps between UV islands with the nearest island colour, so mip-mapped (distant) trees never
  pick up black around every leaf (that read as scratchy dark outlines)"""
  c=a*m[...,None];w=m.astype(np.float32)[...,None]
  for _ in range(n):
    pc=np.pad(c,((1,1),(1,1),(0,0)),'edge');pw=np.pad(w,((1,1),(1,1),(0,0)),'edge')
    sc=pc[:-2,1:-1]+pc[2:,1:-1]+pc[1:-1,:-2]+pc[1:-1,2:];sw=pw[:-2,1:-1]+pw[2:,1:-1]+pw[1:-1,:-2]+pw[1:-1,2:]
    e=w[...,0]<0.5;c[e]=sc[e];w[e]=sw[e]
  return np.where(w>0.5,c/np.maximum(w,1e-6),a.mean((0,1))).astype(np.float32)

def leaf_sprites(path):
  """leaf-clump sprites for the fluffy crown edge, white (tinted per card by vertex colour), alpha = leaf shapes.
  Left half: round leaves (broadleaf trees), right half: needle sprays (conifers)."""
  S=4;W,H=512*S,256*S;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);rng=np.random.default_rng(7)
  import math
  for k in range(70):   # round leaves in a loose blob
    a=rng.uniform(0,6.283);r=rng.uniform(0,1)**0.6*100*S;cx=128*S+math.cos(a)*r;cy=128*S+math.sin(a)*r*0.9
    L=rng.uniform(26,40)*S;w=L*0.55;t=rng.uniform(0,6.283);g=int(rng.uniform(215,255))
    pts=[(cx+math.cos(t)*L*u-math.sin(t)*w*v*math.sin(math.pi*u),cy+math.sin(t)*L*u+math.cos(t)*w*v*math.sin(math.pi*u)) for v in (1,-1) for u in (np.linspace(0,1,9) if v==1 else np.linspace(1,0,9))]
    d.polygon([(x-math.cos(t)*L/2,y-math.sin(t)*L/2) for x,y in pts],fill=(g,g,g,255))
  for k in range(16):   # needle sprays: twigs with needles both sides
    a=rng.uniform(0,6.283);r=rng.uniform(0,1)**0.7*70*S;cx=384*S+math.cos(a)*r;cy=128*S+math.sin(a)*r*0.8
    t=rng.uniform(0,6.283);L=rng.uniform(70,105)*S;g=int(rng.uniform(210,255))
    for u in np.linspace(0.05,1,14):
      bx=cx+math.cos(t)*L*(u-0.5);by=cy+math.sin(t)*L*(u-0.5);nl=L*0.33*(1-0.55*u)
      for sgn in (1,-1):
        tt=t+sgn*0.9;d.line([(bx,by),(bx+math.cos(tt)*nl,by+math.sin(tt)*nl)],fill=(g,g,g,255),width=int(3.2*S))
    d.line([(cx-math.cos(t)*L/2,cy-math.sin(t)*L/2),(cx+math.cos(t)*L/2,cy+math.sin(t)*L/2)],fill=(int(g*0.7),)*3+(255,),width=int(4*S))
  im=im.resize((512,256),Image.LANCZOS);a=np.asarray(im).copy()
  # bleed colour into transparent texels so mip levels do not darken the edges
  rgb=a[...,:3].astype(np.float32);al=a[...,3:4].astype(np.float32)/255;blur=np.asarray(Image.fromarray(a[...,:3]).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
  a[...,:3]=np.where(al>0.05,rgb,np.maximum(blur,200)).astype(np.uint8);Image.fromarray(a,'RGBA').save(path)

def fluff_cards(P,N,UV,I,colimg,c,r,tile,cat,seed):
  """cards on the outer crown: centre on the surface, half standing out of it (a ragged edge), some lying on it (texture);
  lit with the surface normal so they shade like the crown under them; tinted from the baked colour under each card"""
  rng=np.random.default_rng(seed);Hh=P[:,1].max();T=P[I.reshape(-1,3)];cen=T.mean(1);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);area=np.linalg.norm(fn,axis=1)/2;fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
  rad=np.linalg.norm(cen[:,[0,2]],axis=1);rd=cen[:,[0,2]]/(rad[:,None]+1e-9);out=(fn[:,0]*rd[:,0]+fn[:,2]*rd[:,1])
  ok=(cen[:,1]>0.3*Hh)&(((rad>0.85)&(out>0.15))|((cen[:,1]>0.75*Hh)&(fn[:,1]>0.25)))
  idx=np.where(ok)[0]
  if len(idx)<10:return None
  n=150 if cat in('conifer','snowy') else 120;pick=rng.choice(idx,size=min(n,len(idx)*3),p=area[idx]/area[idx].sum())
  needle=cat in('conifer','snowy');u0=0.5 if needle else 0.0;sz0=(0.85 if needle else 1.05)*Hh/8.5
  CW,CH_=colimg.size;cim=np.asarray(colimg).astype(np.float32)/255;Vp=[];Vn=[];Vu=[];Vc=[];Ix=[]
  tri_uv=UV[I.reshape(-1,3)].mean(1)
  for f in pick:
    w=rng.dirichlet((2,2,2));p=(T[f]*w[:,None]).sum(0);nn=fn[f]+0.6*np.r_[rd[f][0],0.25,rd[f][1]];nn/=np.linalg.norm(nn)
    up=np.array([0,1,0.]);t=np.cross(nn,up);t=t/np.linalg.norm(t) if np.linalg.norm(t)>1e-3 else np.array([1,0,0.])
    a=rng.uniform(0,6.283);b=np.cross(nn,t);t2=t*np.cos(a)+b*np.sin(a)
    if rng.random()<0.6:v=nn*0.75+np.cross(t2,nn)*0.25;c0=p+nn*0.10*sz0          # standing out: ragged silhouette
    else:v=np.cross(nn,t2);c0=p+nn*0.06*sz0                                       # lying on the surface: leafy texture
    v/=np.linalg.norm(v);sz=sz0*rng.uniform(0.75,1.25)
    uvt=(c+np.clip(tri_uv[f],0,1))*tile,(r+np.clip(tri_uv[f][1],0,1))*tile
    px=int(np.clip(((c+np.clip(tri_uv[f][0],0,1))*tile)*CW,0,CW-1));py=int(np.clip(((r+np.clip(tri_uv[f][1],0,1))*tile)*CH_,0,CH_-1))
    col=cim[py,px]*rng.uniform(1.0,1.2);b0=len(Vp)
    for du,dv,su,sv in ((-.5,-.5,0,1),(.5,-.5,1,1),(.5,.5,1,0),(-.5,.5,0,0)):
      Vp.append(c0+t2*du*sz+v*dv*sz);Vn.append(nn);Vu.append((u0+su*0.5,sv));Vc.append(col)
    Ix+= [b0,b0+1,b0+2,b0,b0+2,b0+3]
  return (np.array(Vp,'<f4'),np.array(Vn,'<f4'),np.array(Vu,'<f4'),np.clip(np.array(Vc,'<f4'),0,1),np.array(Ix,'<u4'))

def read_glb(p):
  f=open(p,'rb').read();n=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+n]);bin_=f[20+n+8:]
  def acc(i):
    a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];comp={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
    k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bin_,comp,a['count']*k,o).reshape(a['count'],k) if k>1 else np.frombuffer(bin_,comp,a['count'],o)
  out={}
  for m in j['meshes']:
    p=m['primitives'][0];A=p['attributes']
    out[re.sub(r'\.\d+$','',m['name']).removesuffix('_lo')]=(acc(A['POSITION']).copy(),acc(A['NORMAL']).copy(),acc(A['TEXCOORD_0']).copy(),acc(p['indices']).astype(np.uint32))
  return out

def main(glb,bakes,name,order):
  cf=f'tools/cfg/{name}.json'
  if os.path.exists(cf):
    for sh in json.load(open(cf)).get('sheets',[]):
      for it in sh['items']:CATS[it['name']]=it['cat']
  global COLS
  COLS=max(5,int(np.ceil(np.sqrt(len(order)))));M=read_glb(glb);rows=(len(order)+COLS-1)//COLS;tile=1/COLS
  col=Image.new('RGB',(CSIZE,CSIZE),(90,90,80));nor=Image.new('RGB',(NSIZE,NSIZE),(128,128,255))
  geo=b'';acc=[];bvs=[];meshes=[];nodes=[]
  def add(arr,target):
    nonlocal geo
    b=arr.tobytes();pad=(-len(geo))%4;geo+=b'\0'*pad;bvs.append({'buffer':0,'byteOffset':len(geo),'byteLength':len(b),'target':target});geo+=b;return len(bvs)-1
  for k,nm in enumerate(order):
    P,N,UV,I=M[nm];c,r=k%COLS,k//COLS
    a=np.asarray(Image.open(f'{bakes}/{nm}_albedo.png').convert('RGB')).astype(np.float32)
    o=np.asarray(Image.open(f'{bakes}/{nm}_ao.png').convert('L')).astype(np.float32)[...,None]/255
    m_=a.sum(-1)>3;o=np.where(m_[...,None],o,1.0);a=dilate(a,m_);a=np.clip(a*(1-AO*(1-o))*BRIGHT.get(CATS.get(nm),1.0),0,255).astype(np.uint8)
    ts=int(CSIZE*tile);col.paste(Image.fromarray(a).resize((ts,ts),Image.LANCZOS),(c*ts,r*ts))
    tn=int(NSIZE*tile);nor.paste(Image.open(f'{bakes}/{nm}_normal.png').convert('RGB').resize((tn,tn),Image.LANCZOS),(c*tn,r*tn))
    uv=np.c_[(c+np.clip(UV[:,0],0,1))*tile,(r+np.clip(UV[:,1],0,1))*tile].astype('<f4')
    p=P.astype('<f4');ia=add(p,34962);ib=add(N.astype('<f4'),34962);ic=add(uv,34962);idx=add(I.astype('<u4'),34963)
    acc+=[{'bufferView':ia,'componentType':5126,'count':len(p),'type':'VEC3','min':p.min(0).tolist(),'max':p.max(0).tolist()},
          {'bufferView':ib,'componentType':5126,'count':len(p),'type':'VEC3'},{'bufferView':ic,'componentType':5126,'count':len(p),'type':'VEC2'},
          {'bufferView':idx,'componentType':5125,'count':len(I),'type':'SCALAR'}]
    a0=len(acc)-4;meshes.append({'name':nm,'primitives':[{'attributes':{'POSITION':a0,'NORMAL':a0+1,'TEXCOORD_0':a0+2},'indices':a0+3,'material':0}]})
    nodes.append({'name':nm,'mesh':len(meshes)-1});print(f'  {nm:16s} {len(I)//3:5d} tris  h {p[:,1].max():.2f} m  tile {c},{r}')
    for suf in ('_far','_xfar'):   # distant (and very distant) versions (Blender: decimated copies of the light mesh, same UVs), same tile
     if nm+suf in M:
      P2,N2,UV2,I2=M[nm+suf];uv2=np.c_[(c+np.clip(UV2[:,0],0,1))*tile,(r+np.clip(UV2[:,1],0,1))*tile].astype('<f4');p2=P2.astype('<f4')
      ia=add(p2,34962);ib=add(N2.astype('<f4'),34962);ic=add(uv2,34962);idx=add(I2.astype('<u4'),34963)
      acc+=[{'bufferView':ia,'componentType':5126,'count':len(p2),'type':'VEC3','min':p2.min(0).tolist(),'max':p2.max(0).tolist()},
            {'bufferView':ib,'componentType':5126,'count':len(p2),'type':'VEC3'},{'bufferView':ic,'componentType':5126,'count':len(p2),'type':'VEC2'},
            {'bufferView':idx,'componentType':5125,'count':len(I2),'type':'SCALAR'}]
      a0=len(acc)-4;meshes.append({'name':nm+suf,'primitives':[{'attributes':{'POSITION':a0,'NORMAL':a0+1,'TEXCOORD_0':a0+2},'indices':a0+3,'material':0}]})
      nodes.append({'name':nm+suf,'mesh':len(meshes)-1});print(f'  {nm+suf:16s} {len(I2)//3:5d} tris')
  # leaf cards (crown edge fluff) for every tree that has leaves; own material: sprite texture with alpha, vertex colours
  fl=0
  if CATS:
    leaf_sprites(f'models/{name}_leaf.png')
    for k,nm in enumerate(order):
      if CATS.get(nm,'dead')=='dead':continue
      P,N,UV,I=M[nm];cards=fluff_cards(P,N,UV,I,col,k%COLS,k//COLS,tile,CATS[nm],k+1)
      if cards is None:continue
      cp,cn,cu,cc,ci=cards;ia=add(cp,34962);ib=add(cn,34962);ic=add(cu,34962);icc=add(cc,34962);idx=add(ci,34963)
      acc+=[{'bufferView':ia,'componentType':5126,'count':len(cp),'type':'VEC3','min':cp.min(0).tolist(),'max':cp.max(0).tolist()},
            {'bufferView':ib,'componentType':5126,'count':len(cp),'type':'VEC3'},{'bufferView':ic,'componentType':5126,'count':len(cp),'type':'VEC2'},
            {'bufferView':icc,'componentType':5126,'count':len(cp),'type':'VEC3'},{'bufferView':idx,'componentType':5125,'count':len(ci),'type':'SCALAR'}]
      a0=len(acc)-5;meshes.append({'name':nm+'_fluff','primitives':[{'attributes':{'POSITION':a0,'NORMAL':a0+1,'TEXCOORD_0':a0+2,'COLOR_0':a0+3},'indices':a0+4,'material':1}]})
      nodes.append({'name':nm+'_fluff','mesh':len(meshes)-1});fl+=1
    print(f'  leaf cards on {fl} trees')
  col.save(f'models/{name}_color.jpg',quality=88);nor.save(f'models/{name}_normal.jpg',quality=92)
  J={'asset':{'version':'2.0','generator':'Paperland blender_kit_pack'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,
     'accessors':acc,'bufferViews':bvs,'buffers':[{'byteLength':len(geo),'uri':'data:application/octet-stream;base64,'+base64.b64encode(geo).decode()}],
     'images':[{'uri':f'{name}_color.jpg'},{'uri':f'{name}_normal.jpg'}]+([{'uri':f'{name}_leaf.png'}] if fl else []),'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
     'textures':[{'source':0,'sampler':0},{'source':1,'sampler':0}]+([{'source':2,'sampler':0}] if fl else []),
     'materials':[{'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'normalTexture':{'index':1},'doubleSided':True}]+([{'name':name+'_leaf','pbrMetallicRoughness':{'baseColorTexture':{'index':2},'metallicFactor':0,'roughnessFactor':1},'alphaMode':'MASK','alphaCutoff':0.5,'doubleSided':True}] if fl else [])}
  json.dump(J,open(f'models/{name}.json','w'),separators=(',',':'))
  print(f'wrote models/{name}.json ({len(geo)//1024} KB geometry), {name}_color.jpg, {name}_normal.jpg')
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(','))
