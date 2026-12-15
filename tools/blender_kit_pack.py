#!/usr/bin/env python3
"""Blender-baked asset kit -> one game pack (models/<name>.json + _color.jpg + _normal.jpg).

  python3 tools/blender_kit_pack.py <kit.glb> <bakes dir> <name> <asset1,asset2,...>

Input is what the Blender step writes (see NOTES.md, "Trees via Blender"): one GLB of the light meshes (named <asset>_lo,
metres, base at the origin, own 0..1 UVs; no materials) and per asset <asset>_albedo.png, _ao.png, _normal.png (Blender
bakes, tangent space, OpenGL style). An optional <asset>_far mesh (distant version, same UVs) shares its tile. Every asset gets one tile of a 5-wide grid; its UVs are moved into that tile.
Colour = albedo darkened by the baked crown shadow (AO, strength 0.6), 4096 px. Bump (normal map) at half that size.
The material carries both textures, so GLTFLoader sets up the normal map the way three.js expects it.
"""
import sys,os,json,struct,base64,numpy as np
from PIL import Image
AO=0.6;COLS=5;CSIZE=4096;NSIZE=2048

def read_glb(p):
  f=open(p,'rb').read();n=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+n]);bin_=f[20+n+8:]
  def acc(i):
    a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];comp={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
    k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bin_,comp,a['count']*k,o).reshape(a['count'],k) if k>1 else np.frombuffer(bin_,comp,a['count'],o)
  out={}
  for m in j['meshes']:
    p=m['primitives'][0];A=p['attributes']
    out[m['name'].removesuffix('_lo')]=(acc(A['POSITION']).copy(),acc(A['NORMAL']).copy(),acc(A['TEXCOORD_0']).copy(),acc(p['indices']).astype(np.uint32))
  return out

def main(glb,bakes,name,order):
  M=read_glb(glb);rows=(len(order)+COLS-1)//COLS;tile=1/COLS
  col=Image.new('RGB',(CSIZE,CSIZE),(90,90,80));nor=Image.new('RGB',(NSIZE,NSIZE),(128,128,255))
  geo=b'';acc=[];bvs=[];meshes=[];nodes=[]
  def add(arr,target):
    nonlocal geo
    b=arr.tobytes();pad=(-len(geo))%4;geo+=b'\0'*pad;bvs.append({'buffer':0,'byteOffset':len(geo),'byteLength':len(b),'target':target});geo+=b;return len(bvs)-1
  for k,nm in enumerate(order):
    P,N,UV,I=M[nm];c,r=k%COLS,k//COLS
    a=np.asarray(Image.open(f'{bakes}/{nm}_albedo.png').convert('RGB')).astype(np.float32)
    o=np.asarray(Image.open(f'{bakes}/{nm}_ao.png').convert('L')).astype(np.float32)[...,None]/255
    a=np.clip(a*(1-AO*(1-o)),0,255).astype(np.uint8)
    ts=int(CSIZE*tile);col.paste(Image.fromarray(a).resize((ts,ts),Image.LANCZOS),(c*ts,r*ts))
    tn=int(NSIZE*tile);nor.paste(Image.open(f'{bakes}/{nm}_normal.png').convert('RGB').resize((tn,tn),Image.LANCZOS),(c*tn,r*tn))
    uv=np.c_[(c+np.clip(UV[:,0],0,1))*tile,(r+np.clip(UV[:,1],0,1))*tile].astype('<f4')
    p=P.astype('<f4');ia=add(p,34962);ib=add(N.astype('<f4'),34962);ic=add(uv,34962);idx=add(I.astype('<u4'),34963)
    acc+=[{'bufferView':ia,'componentType':5126,'count':len(p),'type':'VEC3','min':p.min(0).tolist(),'max':p.max(0).tolist()},
          {'bufferView':ib,'componentType':5126,'count':len(p),'type':'VEC3'},{'bufferView':ic,'componentType':5126,'count':len(p),'type':'VEC2'},
          {'bufferView':idx,'componentType':5125,'count':len(I),'type':'SCALAR'}]
    a0=len(acc)-4;meshes.append({'name':nm,'primitives':[{'attributes':{'POSITION':a0,'NORMAL':a0+1,'TEXCOORD_0':a0+2},'indices':a0+3,'material':0}]})
    nodes.append({'name':nm,'mesh':len(meshes)-1});print(f'  {nm:16s} {len(I)//3:5d} tris  h {p[:,1].max():.2f} m  tile {c},{r}')
    if nm+'_far' in M:   # distant version (Blender: a decimated copy of the light mesh, same UVs), same tile
      P2,N2,UV2,I2=M[nm+'_far'];uv2=np.c_[(c+np.clip(UV2[:,0],0,1))*tile,(r+np.clip(UV2[:,1],0,1))*tile].astype('<f4');p2=P2.astype('<f4')
      ia=add(p2,34962);ib=add(N2.astype('<f4'),34962);ic=add(uv2,34962);idx=add(I2.astype('<u4'),34963)
      acc+=[{'bufferView':ia,'componentType':5126,'count':len(p2),'type':'VEC3','min':p2.min(0).tolist(),'max':p2.max(0).tolist()},
            {'bufferView':ib,'componentType':5126,'count':len(p2),'type':'VEC3'},{'bufferView':ic,'componentType':5126,'count':len(p2),'type':'VEC2'},
            {'bufferView':idx,'componentType':5125,'count':len(I2),'type':'SCALAR'}]
      a0=len(acc)-4;meshes.append({'name':nm+'_far','primitives':[{'attributes':{'POSITION':a0,'NORMAL':a0+1,'TEXCOORD_0':a0+2},'indices':a0+3,'material':0}]})
      nodes.append({'name':nm+'_far','mesh':len(meshes)-1});print(f'  {nm+"_far":16s} {len(I2)//3:5d} tris')
  col.save(f'models/{name}_color.jpg',quality=88);nor.save(f'models/{name}_normal.jpg',quality=92)
  J={'asset':{'version':'2.0','generator':'Paperland blender_kit_pack'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,
     'accessors':acc,'bufferViews':bvs,'buffers':[{'byteLength':len(geo),'uri':'data:application/octet-stream;base64,'+base64.b64encode(geo).decode()}],
     'images':[{'uri':f'{name}_color.jpg'},{'uri':f'{name}_normal.jpg'}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
     'textures':[{'source':0,'sampler':0},{'source':1,'sampler':0}],
     'materials':[{'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'normalTexture':{'index':1},'doubleSided':True}]}
  json.dump(J,open(f'models/{name}.json','w'),separators=(',',':'))
  print(f'wrote models/{name}.json ({len(geo)//1024} KB geometry), {name}_color.jpg, {name}_normal.jpg')
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(','))
