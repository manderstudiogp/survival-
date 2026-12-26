import numpy as np,json,io,glob,os
from PIL import Image
U='/mnt/user-data/uploads/'
KEY={'xmas':'190454','galleon':'Galleon','fantasyvillage':'Low_Poly_Fantasy_Village','flowertree':'Flowering_Tree','deadtrunk':'Dead_Tree_Trunk','bench':'Trunk_Bench','camping':'Camping_Gear','cliffs':'Rock_Cliff','sequoia':'Sequoia','foot':'Stone_Foot','head':'Stone_Head','crystals':'Crystal','forestprops':'Forest_Props','animals':'9_Animal','lighthouse':'Lighthouse_Diorama','redwoods':'Redwood_Tree_Asset','u1':'184502','u2':'184515','u3':'184533','u4':'184552','u5':'184608','maple':'Autumn_Maple','willow':'Weeping_Willow','fairyvillage':'Fairy_Village','ruins':'Fantasy_Ruins'}
def path(k):return [f for f in glob.glob(U+'*20261225_1*.glb') if KEY[k] in f][0]
def load(k,tex=True):
    d=open(path(k),'rb').read();n=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+n]);b=memoryview(d)[28+n:];CT={5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}
    def A(i):
        q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];c={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[q['type']];return np.frombuffer(b,CT[q['componentType']],q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];P=A(p['attributes']['POSITION']).astype(np.float32);T=A(p['attributes']['TEXCOORD_0']).astype(np.float32);I=A(p['indices']).reshape(-1,3).astype(np.int64)
    nd=[q for q in j['nodes'] if 'mesh' in q][0]
    im=None
    if tex:
        m=j['materials'][0]['pbrMetallicRoughness'];ti=j['textures'][m['baseColorTexture']['index']]['source'];v=j['bufferViews'][j['images'][ti]['bufferView']];im=Image.open(io.BytesIO(bytes(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))).convert('RGB')
    return P,T,I,im,nd
