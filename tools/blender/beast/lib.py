import numpy as np,cv2,json,struct,math
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
def unit(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
# ---- smooth 3d noise, -1..1
_r=np.random.default_rng(7);_T=_r.random((64,64,64)).astype('f4')*2-1
def noise(p):
    i=np.floor(p).astype(int);f=p-i;f=f*f*(3-2*f);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+_T[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*np.abs(1-a-f[...,0])*np.abs(1-b-f[...,1])*np.abs(1-c-f[...,2])
    return o
def raster(uv,tri,att,S):
    """att: per corner arrays (n,k) -> picture S x S x k and mask; uv top-left"""
    out=np.zeros((S,S,att.shape[1]),'f4');m=np.zeros((S,S),bool);P=uv*S-.5
    for t in tri:
        a,b,c=P[t];x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)+2,S)
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9 or x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w=1-u-v
        e=.75/np.sqrt(abs(d)+.5);k=(u>-e)&(v>-e)&(w>-e)
        if k.any():
            q=u[k][:,None]*att[t[0]]+v[k][:,None]*att[t[1]]+w[k][:,None]*att[t[2]];out[Y[k],X[k]]=q;m[Y[k],X[k]]=True
    return out,m
def dilate(a,m):
    _,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);lut=np.zeros(l.max()+1,int);lut[l[ys,xs]]=np.arange(len(ys));k=lut[l];return a[ys[k],xs[k]]
class GLB:
    def __init__(s):s.b=b'';s.bv=[];s.ac=[];s.ms=[]
    def add(s,x,t):
        s.b+=b'\0'*(-len(s.b)%4);s.bv.append(dict(buffer=0,byteOffset=len(s.b),byteLength=len(x),target=t));s.b+=x;return len(s.bv)-1
    def acc(s,x,ct,ty,t=34962,**k):s.ac.append(dict(bufferView=s.add(x.tobytes(),t),componentType=ct,count=len(x),type=ty,**k));return len(s.ac)-1
    def put(s,name,P,N,uv,J,W,fur,tri,extras):
        """quantized: q = offset(3) + scale(3) per attribute, as in our other kits. fur: dir xyz -1..1, length 0..1; joints+weights 4"""
        lo,hi=P.min(0),P.max(0);sc=(hi-lo)/65535;k=len(P);z=np.zeros(k);at={}
        at['POSITION']=s.acc(np.c_[np.round((P-lo)/sc),z].astype('<u2'),5123,'VEC4',min=[0]*4,max=[65535]*3+[0]);at['NORMAL']=s.acc(np.c_[np.round(unit(N)*127),z].astype('i1'),5120,'VEC4');at['TEXCOORD_0']=s.acc(np.round(np.clip(uv,0,1)*65535).astype('<u2'),5123,'VEC2')
        w=np.round(W/W.sum(1,keepdims=True)*255);w[:,0]+=255-w.sum(1);at['JOINTS_0']=s.acc(J.astype('u1'),5121,'VEC4');at['WEIGHTS_0']=s.acc(w.astype('u1'),5121,'VEC4',normalized=True)
        if fur is not None:
            for n_,a in fur.items():at[n_]=s.acc(np.round(np.clip(a,-1,1)*127).astype('i1'),5120,'VEC4',normalized=True)
        I=s.acc(tri.astype('<u4').ravel()[:,None],5125,'SCALAR',34963)
        s.ms.append(dict(name=name,primitives=[dict(attributes=at,indices=I,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0,1/65535,1/65535]),**extras))]))
    def save(s,path,kit):
        s.b+=b'\0'*(-len(s.b)%4);n=len(s.ms)
        J=dict(asset=dict(version='2.0',generator='beast.py'),scene=0,scenes=[dict(nodes=list(range(n)))],nodes=[dict(name=q['name'],mesh=i) for i,q in enumerate(s.ms)],meshes=s.ms,accessors=s.ac,bufferViews=s.bv,buffers=[dict(byteLength=len(s.b))],images=[dict(uri=kit+'_color.webp'),dict(uri=kit+'_normal.webp')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=kit,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.95),normalTexture=dict(index=1))])
        h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(s.b))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(s.b),0x004E4942)+s.b)
