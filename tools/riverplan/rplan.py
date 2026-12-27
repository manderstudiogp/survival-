import heapq,numpy as np,cv2,json
from rmap import *
def dist(polys):
    im=np.ones((N,N),np.uint8);[cv2.polylines(im,[np.array([(int(round(x/2+100)),int(round(z/2+100))) for x,z in p],np.int32)],False,0,1) for p in polys];return cv2.distanceTransform(im,cv2.DIST_L2,5)*2
NM=D['N'];road=dist([p for n,p in NM if not n][:0]+[[(0,0),(0,0)]]);wide=[p for n,p in NM if not n]
tr=dist([p for n,p in NM]+D['T'][:11]);allr=np.minimum(tr,rd)
bl=dist([[(b[0],b[1]),(b[0],b[1])] for b in D['B']]);wat=~np.isnan(W)
def go(name,pts,near,want=8,lim=26):
    """through pts; hugs the lines in `near`"""
    nd=dist(near);out=[]
    for a,b in zip(pts,pts[1:]):
        s=(int(a[1]/2+100),int(a[0]/2+100));t=(int(b[1]/2+100),int(b[0]/2+100));Q=[(0,s)];C={s:0};F={}
        while Q:
            c,u=heapq.heappop(Q)
            if u==t:break
            if c>C[u]:continue
            for dj in(-1,0,1):
                for di in(-1,0,1):
                    v=(u[0]+dj,u[1]+di)
                    if v==u or not(0<=v[0]<N and 0<=v[1]<N):continue
                    L=2*np.hypot(di,dj);h=g[v]-g[u];q=L*(1+.09*min(abs(nd[v]-want),lim))+max(0,h)*9+(14*L/2 if allr[v]<3.2 else 2.5*L if allr[v]<5.5 else 0)+(40 if bl[v]<9 else 0)+max(0,g[v]-6)*.12*L+(30 if abs(v[0]-100)*2<62 and abs(v[1]-100)*2<62 and rd[v]>2 else 0)
                    if c+q<C.get(v,1e9):C[v]=c+q;F[v]=u;heapq.heappush(Q,(c+q,v))
        p=[t]
        while p[-1]!=s:p.append(F[p[-1]])
        out+=p[::-1][1 if out else 0:]
    P=np.array([((i-100)*2,(j-100)*2) for j,i in out],float)
    for _ in range(6):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    # water level: follows the land, never climbs
    G=[];
    for x,z in P:i,j=x/2+100,z/2+100;a,b=int(i),int(j);a=min(a,N-2);b=min(b,N-2);f,k=i-a,j-b;G.append((g[b,a]*(1-f)+g[b,a+1]*f)*(1-k)+(g[b+1,a]*(1-f)+g[b+1,a+1]*f)*k)
    G=np.array(G);wl=np.minimum.accumulate(G-.5);cut=G-wl;S=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    R_=np.array([allr[int(round(z/2+100)),int(round(x/2+100))] for x,z in P]);X=[i for i in range(1,len(P)) if R_[i]<2.6 and R_[i-1]>=2.6]
    print(name,'len %.0f'%S[-1],'drop %.1f'%(wl[0]-wl[-1]),'max cut %.1f mean %.1f'%(cut.max(),cut.mean()),'beside(<14m) %d%%'%(100*np.mean(R_<14)),'crossings',[tuple(P[i].astype(int)) for i in X],'deep at',[tuple(P[i].astype(int)) for i in np.where(cut>3)[0][::6]])
    return dict(name=name,P=P,wl=wl,G=G,S=S,X=[P[i] for i in X])
RV=[]
