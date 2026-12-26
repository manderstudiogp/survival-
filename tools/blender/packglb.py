"""Dec 26 e: smaller model files, same shapes. python3 packglb.py glb <file.glb>...   positions 16 bit, normals 8 bit, texture places 16 bit, vertex colours 16 bit; the game turns them back into plain
numbers when it loads them (DEQ in index.html: extras.q on each primitive). python3 packglb.py plain <in.glb> <out.glb> turns one back.  python3 packglb.py webp <models dir>: pictures of kits to webp"""
import sys,json,struct,os,glob
import numpy as np
CT={5126:'<f4',5125:'<u4',5123:'<u2',5122:'<i2',5121:'u1',5120:'i1'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def rd(f):d=open(f,'rb').read();k=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+k]),d[28+k:]
def wr(f,j,b):
    h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4);b+=b'\0'*(-len(b)%4);open(f,'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(b))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(b))+b'BIN\0'+b)
def arr(j,b,i):
    q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];n=NC[q['type']];t=np.dtype(CT[q['componentType']]);o=v.get('byteOffset',0)+q.get('byteOffset',0);st=v.get('byteStride')
    if st and st!=n*t.itemsize:return np.frombuffer(b,'u1',st*(q['count']-1)+n*t.itemsize,o)[np.arange(q['count'])[:,None]*st+np.arange(n*t.itemsize)].copy().view(t).reshape(-1,n)
    return np.frombuffer(b,t,q['count']*n,o).reshape(-1,n)
def glb(f):
    j,b=rd(f);A=j['accessors'];new={};role={}
    if any('q' in p.get('extras',{}) for m in j['meshes'] for p in m['primitives']):return
    for m in j['meshes']:
        for p in m['primitives']:
            for k,a in p['attributes'].items():role.setdefault(a,set()).add(k)
            if 'indices' in p:role.setdefault(p['indices'],set()).add('I')
    out=b'';bv=[];Q={};old=j['bufferViews'];keep={}
    def add(a,t=None,stride=None):
        nonlocal out
        out+=b'\0'*(-len(out)%4);e=dict(buffer=0,byteOffset=len(out),byteLength=a.nbytes)
        if t:e['target']=t
        if stride:e['byteStride']=stride
        bv.append(e);out+=a.tobytes();return len(bv)-1
    for i,q in enumerate(A):
        if 'bufferView' not in q:continue
        r=role.get(i,set());x=arr(j,b,i);k=next(iter(r)) if len(r)==1 else None;q.pop('byteOffset',None)
        if k=='I':
            if q['componentType']==5125 and x.max()<65535:x=x.astype('<u2');q['componentType']=5123
            q['bufferView']=add(x,34963)
        elif k in('POSITION','TEXCOORD_0','_PS') and q['componentType']==5126:
            lo=x.min(0).astype(float);sc=np.maximum((x.max(0)-lo).astype(float),1e-9)/65535;y=np.round((x-lo)/sc).clip(0,65535).astype('<u2');Q[i]=[*lo.tolist(),*sc.tolist()]
            if y.shape[1]==3:y=np.c_[y,np.zeros(len(y),'<u2')].astype('<u2');q['type']='VEC4'
            q['componentType']=5123;q['bufferView']=add(y,34962);q.pop('min',None);q.pop('max',None)
            if k=='POSITION':q['min']=[0]*4;q['max']=[65535]*4
        elif k in('NORMAL','_PN') and q['componentType']==5126:
            y=np.round(np.nan_to_num(x)*127).clip(-127,127).astype('i1');y=np.c_[y,np.zeros(len(y),'i1')].astype('i1');q.update(componentType=5120,type='VEC4');q['bufferView']=add(y,34962);Q[i]=[0,0,0,1/127,1/127,1/127];q.pop('min',None);q.pop('max',None)
        elif k=='COLOR_0' and q['componentType']==5126 and x.shape[1]==3 and x.max()<=1.0001 and x.min()>=0:
            y=np.c_[np.round(x*65535).clip(0,65535),np.zeros(len(x))].astype('<u2');q.update(componentType=5123,type='VEC4');q['bufferView']=add(y,34962);Q[i]=[0,0,0]+[1/65535]*3;q.pop('min',None);q.pop('max',None)
        else:q['bufferView']=add(x,34963 if k=='I' else 34962 if r else None)
    for im in j.get('images',[]):
        if 'bufferView' in im:v=old[im['bufferView']];o=v.get('byteOffset',0);im['bufferView']=add(np.frombuffer(b[o:o+v['byteLength']],'u1'))
    for m in j['meshes']:
        for p in m['primitives']:
            q={k:[float('%.7g'%v) for v in Q[a]] for k,a in p['attributes'].items() if a in Q}
            if q:p.setdefault('extras',{})['q']=q
    j['bufferViews']=bv;j['buffers']=[dict(byteLength=len(out))];n0=os.path.getsize(f);wr(f,j,out);print(os.path.basename(f),n0//1000,'->',os.path.getsize(f)//1000)
def plain(f,g):
    j,b=rd(f);out=bytearray(b);done={}
    for m in j['meshes']:
        for p in m['primitives']:
            for k,q in p.get('extras',{}).pop('q',{}).items():
                i=p['attributes'][k]
                if i in done:continue
                n=len(q)//2;x=(arr(j,b,i)[:,:n]*np.array(q[n:])+np.array(q[:n])).astype('<f4');out+=b'\0'*(-len(out)%4);j['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=x.nbytes,target=34962));out+=x.tobytes();a=j['accessors'][i];a.update(bufferView=len(j['bufferViews'])-1,componentType=5126,type='VEC%d'%n);a.pop('min',0);a.pop('max',0);done[i]=1
                if k=='POSITION':a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
    j['buffers'][0]['byteLength']=len(out);wr(g,j,bytes(out))
def webp(d):
    from PIL import Image
    for f in sorted(glob.glob(d+'/*_color.jpg')+glob.glob(d+'/*_normal.jpg')):
        im=Image.open(f).convert('RGB');g=f[:-4]+'.webp';im.save(g,'WEBP',quality=82 if '_color' in f else 80,method=6);print(os.path.basename(g),os.path.getsize(f)//1000,'->',os.path.getsize(g)//1000);os.remove(f)
    for f in glob.glob(d+'/*.glb'):
        j,b=rd(f);c=0
        for im in j.get('images',[]):
            u=im.get('uri','')
            if u.endswith('.jpg') and os.path.exists(d+'/'+u[:-4]+'.webp'):im['uri']=u[:-4]+'.webp';c=1
        if c:wr(f,j,b)
if __name__=='__main__':
    if sys.argv[1]=='glb':[glb(f) for f in sys.argv[2:]]
    elif sys.argv[1]=='plain':plain(*sys.argv[2:4])
    else:webp(sys.argv[2])
