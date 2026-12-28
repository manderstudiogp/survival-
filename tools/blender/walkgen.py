"""Dec 28 a: where you can stand in a model. python3 walkgen.py -> models/walkgrid.json
For every CELL x CELL column the solid stretches from bottom to top (a byte each, QY metres). The game (WALKG) finds floors in them: a top with head room above it,
so stairs, decks, holds and lookouts work by themselves. Here: a flood from the entry shows what can be reached."""
import sys,json,base64,numpy as np
sys.path.insert(0,'/home/claude/work');import kv
CELL=.2;HEAD=1.2;UP=.52;DOWN=.95
# model: (kit, piece, QY, entry points x,z,y, boxes to leave out [x0,x1,y0,y1,z0,z1] (doorways, ropes), solid boxes to add)
MD=json.load(open(__file__.replace('walkgen.py','walkgen_models.json')))
def grid(P,I,qy,cut,add):
    T=P[I];e=np.maximum(np.linalg.norm(T[:,1]-T[:,0],axis=1),np.maximum(np.linalg.norm(T[:,2]-T[:,0],axis=1),np.linalg.norm(T[:,2]-T[:,1],axis=1)));pts=[]
    n=np.clip(np.ceil(e/.055).astype(int),1,120)
    for m in np.unique(n):
        a,b=np.meshgrid(np.arange(m+1)/m,np.arange(m+1)/m);w=(a+b)<=1+1e-9;a,b=a[w],b[w];t=T[n==m];pts.append((t[:,None,0]*(1-a-b)[None,:,None]+t[:,None,1]*a[None,:,None]+t[:,None,2]*b[None,:,None]).reshape(-1,3))
    p=np.concatenate(pts)
    for b in cut:
        if len(b)==6:p=p[~((p[:,0]>b[0])&(p[:,0]<b[1])&(p[:,1]>b[2])&(p[:,1]<b[3])&(p[:,2]>b[4])&(p[:,2]<b[5]))]
        else:       # round: 'o', r0, r1, angle0, angle1 (degrees, atan2(x,z)), y0, y1
            r=np.hypot(p[:,0],p[:,2]);t=np.degrees(np.arctan2(p[:,0],p[:,2]))%360;p=p[~((r>b[1])&(r<b[2])&(t>b[3])&(t<b[4])&(p[:,1]>b[5])&(p[:,1]<b[6]))]
    for b in add:
        g=np.stack(np.meshgrid(np.arange(b[0]+.03,b[1],.08),np.arange(b[2]+.02,b[3],.05),np.arange(b[4]+.03,b[5],.08),indexing='ij'),-1).reshape(-1,3);p=np.concatenate([p,g])
    lo=np.floor(p.min(0)/CELL)*CELL;lo[1]=min(0,p[:,1].min());ij=((p-lo)/CELL).astype(int);nx,nz=ij[:,0].max()+1,ij[:,2].max()+1;y=np.clip(np.round((p[:,1]-lo[1])/qy),0,254).astype(int)
    key=np.unique(ij[:,0].astype(np.int64)*nz*256+ij[:,2]*256+y,return_counts=True);key=key[0][key[1]>=2];C=[[] for _ in range(nx*nz)];gap=max(2,int(round(.16/qy)))
    for k_ in key:
        c_=int(k_>>8);y_=int(k_&255);L=C[c_]
        if L and y_-L[-1][1]<=gap:L[-1][1]=y_
        else:L.append([y_,y_])
    return C,nx,nz,lo
def flood(C,nx,nz,lo,qy,ent):
    fl=[[] for _ in C];H=int(HEAD/qy)
    for i,L in enumerate(C):
        for a,s in enumerate(L):
            if a+1==len(L) or L[a+1][0]-s[1]>=H:fl[i].append(s[1])
    seen=set();q=[]
    for x,z,y in ent:
        i,j=int((x-lo[0])/CELL),int((z-lo[2])/CELL);b=None
        for a in range(-3,4):
            for c in range(-3,4):
                if 0<=i+a<nx and 0<=j+c<nz:
                    for f in fl[(i+a)*nz+j+c]:
                        d=abs(f*qy+lo[1]-y)*3+abs(a)+abs(c)
                        if abs(f*qy+lo[1]-y)<.6 and (b is None or d<b[0]):b=(d,(i+a,j+c,f))
        if b:q.append(b[1]);seen.add(b[1])
        else:print('   no floor at',x,z,y)
    while q:
        i,j,f=q.pop()
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            u,v=i+a,j+c
            if not(0<=u<nx and 0<=v<nz):continue
            b=[g for g in fl[u*nz+v] if g<=f+UP/qy]
            if not b:continue
            g=max(b)
            if f-g>DOWN/qy:continue
            if any(s[1]>f+UP/qy and s[0]<f+1.2/qy for s in C[u*nz+v]):continue
            if (u,v,g) not in seen:seen.add((u,v,g));q.append((u,v,g))
    return seen
if __name__=='__main__':
    out={};K={}
    for n,m in MD.items():
        if len(sys.argv)>1 and n not in sys.argv[1:]:continue
        k=K.setdefault(m['kit'],kv.load(m['kit']));g=k[0][m['piece']];P=g['P'];qy=m.get('qy',.05);C,nx,nz,lo=grid(P,g['I'],qy,m.get('cut',[]),m.get('add',[]));s=flood(C,nx,nz,lo,qy,m['entry'])
        lv={}
        for i,j,f in s:lv[round((f*qy+lo[1])*2)/2]=lv.get(round((f*qy+lo[1])*2)/2,0)+CELL*CELL
        b=bytearray()
        for L in C:
            b.append(len(L))
            for u,v in L:b+=bytes((u,v))
        out[n]=dict(nx=int(nx),nz=int(nz),x=round(float(lo[0]),2),z=round(float(lo[2]),2),y=round(float(lo[1]),3),q=qy,d=base64.b64encode(bytes(b)).decode());print(n,nx,nz,'kB',len(b)//1000,'reach m2 by height',{a:round(c,1) for a,c in sorted(lv.items()) if c>.3})
        if '--pic' in sys.argv or 1:
            import cv2;im=np.zeros((nz,nx,3),'u1');mx=max([f for _,_,f in s] or [1])
            for i,j,f in sorted(s,key=lambda q:q[2]):im[j,i]=cv2.applyColorMap(np.array([[int(40+215*f/max(mx,1))]],'u1'),cv2.COLORMAP_TURBO)[0,0]
            cv2.imwrite(f'/tmp/wg_{n}.png',cv2.resize(im,None,fx=5,fy=5,interpolation=0))
    json.dump(out,open('/home/claude/survival-/models/walkgrid.json' if len(sys.argv)==1 else '/tmp/walkgrid.json','w'),separators=(',',':'))
