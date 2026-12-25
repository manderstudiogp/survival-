"""Dec 24: after sheetsplit: mushkit -> hi/mushkit_<n>.npz, walllamp -> hi/walllamp_<n>.npz (front +z, back on z=0), stone hand -> hi/hand_hand.npz. python3 -I packsplit3.py <hand glb>"""
import json,sys,numpy as np,cv2
B='/home/claude/bake/'
def load(k):Z=np.load(B+k+'_all.npz');return Z['V'].astype(float),Z['UV'],Z['I'],Z['fl'],json.load(open(B+k+'_parts.json'))
M=[('blue','violet','honey','pearl'),('star','cup','crystal','ember')];HT=dict(blue=.55,violet=.62,honey=.5,pearl=.7,star=.6,cup=.55,crystal=.75,ember=.5)
V,UV,I,fl,P=load('mushkit')
for r in(0,1):
    for c in range(4):
        n=M[r][c];q=[k for k,p in enumerate(P) if p[6]>=40 and int(((p[0]+p[3])/2+.52)/.26)==c and (((p[1]+p[4])/2>.0)==(r==0))];m=np.isin(fl,q);u,i=np.unique(I[m],return_inverse=True);v=V[u]
        lo,hi=v.min(0),v.max(0);v=(v-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*HT[n]/(hi[1]-lo[1]);np.savez(B+f'hi/mushkit_{n}.npz',v=v.astype(np.float32),uv=UV[u],f=i.reshape(-1,3),img='mushkit.img',kit='mushkit');print(n,len(q),m.sum(),v.min(0).round(2),v.max(0).round(2))
L=[('barn','bracket','box','log'),('torch','red','lanterns','glass')];HL=dict(barn=.5,bracket=.62,box=.6,log=.62,torch=.72,red=.5,lanterns=.62,glass=.5)
V,UV,I,fl,P=load('walllamp')
def cell(p):
    x,y=(p[0]+p[3])/2,(p[1]+p[4])/2;top=y>-.02
    if top:return 0,(0 if x<-.27 else 1 if x<-.05 else 2 if x<.22 else 3)
    return 1,(0 if x<-.25 else 1 if x<-.08 else 2 if x<.27 else 3)
for r in(0,1):
    for c in range(4):
        n=L[r][c];q=[k for k,p in enumerate(P) if p[6]>=40 and cell(p)==(r,c)];m=np.isin(fl,q);u,i=np.unique(I[m],return_inverse=True);v=V[u]
        if n=='lanterns':
            w=v[v[:,1]>v[:,1].max()-.09];d=np.linalg.svd(w[::5]-w.mean(0),full_matrices=False)[2][0];d*=np.sign(d[0]);a=-np.arctan2(d[2],d[0])
        else:
            w=v[v[:,2]<np.quantile(v[:,2],0)+.05];(_,(ww,hh),an)=cv2.minAreaRect(w[:,[0,2]].astype(np.float32)*100);an=(an+45)%90-45;a=-np.radians(-an)
        c_,s=np.cos(a),np.sin(a);v=v@np.array([[c_,0,s],[0,1,0],[-s,0,c_]]).T if n!='lanterns' else v@np.array([[c_,0,-s],[0,1,0],[s,0,c_]]).T
        if n=='lanterns':
            w=v[v[:,1]>v[:,1].max()-.09];d=np.linalg.svd(w[::5]-w.mean(0),full_matrices=False)[2][0];d*=np.sign(d[0]);t=-np.arctan2(d[1],np.hypot(d[0],d[2]));c_,s=np.cos(t),np.sin(t);v=v@np.array([[c_,-s,0],[s,c_,0],[0,0,1]]).T
        lo,hi=v.min(0),v.max(0);v=(v-[(lo[0]+hi[0])/2,lo[1],lo[2]])*HL[n]/(hi[1]-lo[1]);np.savez(B+f'hi/walllamp_{n}.npz',v=v.astype(np.float32),uv=UV[u],f=i.reshape(-1,3),img='walllamp.img',kit='walllamp');print(n,len(q),m.sum(),'yaw',round(np.degrees(a),1),v.min(0).round(2),v.max(0).round(2))
d=np.fromfile(sys.argv[1],np.uint8);k=int(d[12:16].view('<u4')[0]);j=json.loads(d[20:20+k].tobytes());b=d[28+k:]
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);T={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];return b[o:o+a['count']*c*np.dtype(T).itemsize].view(T).reshape(-1,c)
p=j['meshes'][0]['primitives'][0];V=acc(p['attributes']['POSITION']).astype(float);UV=acc(p['attributes']['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
v=j['bufferViews'][j['images'][j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']];o=v.get('byteOffset',0);open(B+'hand.img','wb').write(b[o:o+v['byteLength']].tobytes())
np.savez(B+'hi/hand_hand.npz',v=(V*27).astype(np.float32),uv=UV,f=I,img='hand.img',kit='hand')
