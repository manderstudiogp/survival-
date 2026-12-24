"""The game's old animal meshes (inside index.html) as small glb files, for catdump.py to match poses; and the originals' pictures."""
import json,base64,numpy as np,glob
s=open('/home/claude/survival-/index.html',encoding='utf-8').read();i=s.index('PLW_MODELS=');i=s.index('{',i);J,_=json.JSONDecoder().raw_decode(s[i:])
SRC={'Owl':'Realistic 3D Barred Owl','Wolf':'Stylized Low Poly Wolf 3D','Bear':'Stylized 3D Bear','Stag':'Low Poly Stag'}
for k,n in SRC.items():
    M=J[k];v=np.frombuffer(base64.b64decode(M['v']),'<u2').reshape(-1,3)[:M['n']];V=(np.array(M['lo'])+v/65535*(np.array(M['hi'])-np.array(M['lo']))).astype('<f4');I=np.frombuffer(base64.b64decode(M['i']),'<u2').astype('<u4')[:M['f']*3];U=np.zeros((len(V),2),'<f4')
    geo=V.tobytes()+U.tobytes()+I.tobytes();bv=[];o=0
    for a in(V,U,I):bv.append(dict(buffer=0,byteOffset=o,byteLength=a.nbytes));o+=a.nbytes
    j=dict(asset=dict(version='2.0'),buffers=[dict(byteLength=len(geo))],bufferViews=bv,accessors=[dict(bufferView=0,componentType=5126,count=len(V),type='VEC3'),dict(bufferView=1,componentType=5126,count=len(V),type='VEC2'),dict(bufferView=2,componentType=5125,count=len(I),type='SCALAR')],meshes=[dict(name=k,primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1),indices=2)])])
    h=json.dumps(j).encode();h+=b' '*(-len(h)%4);open(f'anim/{k}.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(geo)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(geo).to_bytes(4,'little')+b'BIN\0'+geo)
    f=glob.glob('/mnt/user-data/uploads/Downloads/Hi3D_'+n+'*')[0];open(f'anim/{k}.src','w').write(f);d=open(f,'rb').read();q=int.from_bytes(d[12:16],'little');g=json.loads(d[20:20+q]);b=d[28+q:]
    print(k,len(V),V.min(0),V.max(0),g['materials'][0].get('pbrMetallicRoughness'),[(x.get('mimeType')) for x in g['images']])
    ix=g['textures'][g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];w=g['bufferViews'][g['images'][ix]['bufferView']];open(f'anim_{k}.img','wb').write(b[w.get('byteOffset',0):w.get('byteOffset',0)+w['byteLength']])
json.dump({k:J[k]['fit'] for k in SRC},open('anim/fit.json','w'))
