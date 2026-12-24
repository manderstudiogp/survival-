"""New pebbles_*/rock_* from the owner's stones pack into pathkit.glb; clods and tufts stay. New stones get the old pieces' average brightness (the game tints them to the ground)."""
import json,sys,numpy as np
def rd(p):d=open(p,'rb').read();k=int.from_bytes(d[12:16],'little');return json.loads(d[20:20+k]),d[28+k:]
T={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c=N[a['type']];dt=np.dtype(T[a['componentType']]);st=v.get('byteStride',c*dt.itemsize);o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],c),dt,b,o,(st,dt.itemsize)).copy(),a,st
P='/home/claude/survival-/models/pathkit.glb';O=rd(P);W=rd('/home/claude/work/newkit/peb.glb');nm={m['name']:m for m in W[0]['meshes']}
def mean(S,pre):return np.mean([acc(S[0],S[1],m['primitives'][0]['attributes']['COLOR_0'])[0][:,:3].mean(0) for m in S[0]['meshes'] if m['name'].startswith(pre)],0)
geo=b'';A=[];B=[];M=[]
def add(a,ref,tgt,st):
    global geo
    geo+=b'\0'*(-len(geo)%4);dt=a.dtype;w=a.shape[1]*dt.itemsize
    if st>w:a=np.c_[a.view('u1').reshape(len(a),-1),np.zeros((len(a),st-w),'u1')]
    v=dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=tgt)
    if st>w:v['byteStride']=st
    B.append(v);geo+=a.tobytes();r={k:v for k,v in ref.items() if k not in('bufferView','byteOffset')};r['bufferView']=len(B)-1;A.append(r);return len(A)-1
for m in O[0]['meshes']:
    n=m['name'];S=W if n in nm else O;s=nm.get(n,m);pr=s['primitives'][0];at={}
    for k,i in pr['attributes'].items():
        a,r,st=acc(*S,i)
        if k=='COLOR_0' and n in nm:
            pre=n.split('_')[0];f=mean(O,pre).mean()/mean(W,pre).mean();a[:,:3]=np.clip(a[:,:3]*f,14,255);print(n,'x%.2f'%f,a[:,:3].mean(0).round())
        at[k]=add(a,r,34962,st)
    a,r,st=acc(*S,pr['indices']);M.append({**m,'primitives':[{**m['primitives'][0],'attributes':at,'indices':add(a,r,34963,st)}]})
j={**O[0],'meshes':M,'accessors':A,'bufferViews':B};geo+=b'\0'*(-len(geo)%4);j['buffers']=[dict(byteLength=len(geo))];h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
open(sys.argv[1],'wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(geo)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(geo).to_bytes(4,'little')+b'BIN\0'+geo)
