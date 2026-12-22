"""Kits whose light meshes still use the UV layout of the owner's Hi3D sheet (bridgekit, campkit, van, birdkit): take the colour picture straight
from the sheet at full detail instead of an old shrunk copy. python3 -I hi3d_retex.py <repo> <sheets dir>"""
import json,io,glob,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None;R,D=sys.argv[1]+'/models/',sys.argv[2]+'/'
def rd(p):
    d=open(p,'rb').read();k=int.from_bytes(d[12:16],'little');return json.loads(d[20:20+k]),d[28+k:]
def img(j,b,i):v=j['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);return Image.open(io.BytesIO(b[o:o+v['byteLength']])).convert('RGB')
def sheet(g):j,b=rd(glob.glob(D+g)[0]);return img(j,b,j['images'][0])
def ext(kit,im,q):
    """embedded picture out, <kit>_color.jpg next to the glb in"""
    j,b=rd(R+kit+'.glb');im.save(R+kit+'_color.jpg',quality=q,optimize=True);bi=j['images'][0].pop('bufferView',None);j['images'][0]={'uri':kit+'_color.jpg'}
    if bi is not None:
        n=b'';m={}
        for i,v in enumerate(j['bufferViews']):
            if i==bi:continue
            n+=b'\0'*(-len(n)%4);o=v.get('byteOffset',0);c=b[o:o+v['byteLength']];m[i]=len(m);v['byteOffset']=len(n);n+=c
        j['bufferViews']=[v for i,v in enumerate(j['bufferViews']) if i!=bi]
        for a in j['accessors']:a['bufferView']=m[a['bufferView']]
        b=n+b'\0'*(-len(n)%4);j['buffers'][0]['byteLength']=len(b)
        J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(R+kit+'.glb','wb').write(b'glTF'+np.array([2,28+len(J)+len(b),len(J)],'<u4').tobytes()+b'JSON'+J+np.array([len(b)],'<u4').tobytes()+b'BIN\0'+b)
    print(kit,im.size,len(open(R+kit+'_color.jpg','rb').read())//1024,'KB')
L=Image.LANCZOS
ext('bridgekit',sheet('*Bridge*').resize((4096,4096),L),88);ext('campkit',sheet('*Rustic Outdoor*').resize((4096,4096),L),88)
sheet('*Camper Van*20261127*').resize((4096,4096),L).save(R+'van_color.jpg',quality=91);print('van')
j,b=rd(R+'birdkit.glb')
if 'bufferView' in j['images'][0]:
    old=img(j,b,j['images'][0]);old.save('/tmp/birds_old.png');T=1024;at=Image.new('RGB',(3*T,T))
    for i,g in enumerate(('*Sparrow*','*Robin*','*Blue Jay*')):
        s=sheet(g);a=np.asarray(s.resize((128,128),Image.BOX)).astype(float);c=np.asarray(old.crop((i*512,0,i*512+512,512)).resize((128,128),Image.BOX));print(g,abs(a-c).mean());at.paste(s.resize((T,T),L),(i*T,0))
    ext('birdkit',at,88)
