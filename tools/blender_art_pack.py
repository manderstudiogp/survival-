#!/usr/bin/env python3
"""Blender vertex-coloured kit (GLB, COLOR_0) -> models/<name>.json for packLoad.

  python3 tools/blender_art_pack.py <kit.glb> <name>

For flat, faceted props built in Blender with face colours (the art-style autumn trees: artkit.blend on the Mac). Blender's glTF
export writes vertex colours in linear space; the game uses palette colours as they are (sRGB values), so colours are converted
back. Output: POSITION + COLOR_0 (float), no normals (the game's flat-shaded material computes facets), names kept (art_<i>, art_<i>_far).
"""
import sys,re,json,struct,base64,numpy as np
def main(src,name):
  f=open(src,'rb').read();n=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+n]);b=f[20+n+8:]
  def acc(i):
    a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];ct=a['componentType'];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[ct];o=bv.get('byteOffset',0)+a.get('byteOffset',0);st=bv.get('byteStride')
    it=np.dtype(dt).itemsize
    if st and st!=it*k:x=np.lib.stride_tricks.as_strided(np.frombuffer(b,np.uint8,offset=o),(a['count'],st)).copy()[:, :it*k].view(dt).reshape(a['count'],k)
    else:x=np.frombuffer(b,dt,a['count']*k,o).reshape(a['count'],k)
    x=x.astype(np.float32)
    if a.get('normalized'):x/= {5123:65535.,5121:255.}[ct]
    return x if k>1 else x[:,0]
  geo=b'';acs=[];bvs=[];meshes=[];nodes=[]
  def add(arr,t):
    nonlocal geo
    bb=arr.tobytes();geo+=b'\0'*((-len(geo))%4);bvs.append({'buffer':0,'byteOffset':len(geo),'byteLength':len(bb),'target':t});geo+=bb;return len(bvs)-1
  for m in j['meshes']:
    p=m['primitives'][0];A=p['attributes'];P=acc(A['POSITION']);C=acc(A['COLOR_0'])[:,:3];I=acc(p['indices']).astype(np.uint32)
    C=np.where(C<=0.0031308,C*12.92,1.055*np.power(np.clip(C,0,1),1/2.4)-0.055).astype('<f4')   # linear -> sRGB
    P=P[I];C=C[I]   # three own vertices per face: flat facets, one colour each
    a0=len(acs);ia=add(P.astype('<f4'),34962);ic=add(C,34962)
    acs+=[{'bufferView':ia,'componentType':5126,'count':len(P),'type':'VEC3','min':P.min(0).tolist(),'max':P.max(0).tolist()},{'bufferView':ic,'componentType':5126,'count':len(P),'type':'VEC3'}]
    nm=re.sub(r'\.\d+$','',m['name']);meshes.append({'name':nm,'primitives':[{'attributes':{'POSITION':a0,'COLOR_0':a0+1}}]});nodes.append({'name':nm,'mesh':len(meshes)-1})
    print(f"  {m['name']:12s} {len(P)//3:5d} tris  h {P[:,1].max():.2f} m")
  J={'asset':{'version':'2.0','generator':'Paperland blender_art_pack'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'accessors':acs,'bufferViews':bvs,
     'buffers':[{'byteLength':len(geo),'uri':'data:application/octet-stream;base64,'+base64.b64encode(geo).decode()}]}
  json.dump(J,open(f'models/{name}.json','w'),separators=(',',':'));print(f'wrote models/{name}.json ({len(geo)//1024} KB)')
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
