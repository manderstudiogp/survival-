import json,heapq,numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter,maximum_filter
R={}
for l in open('/home/claude/hi/world.txt'):
    c=l[0]
    if c=='A' and l[1]=='{':D=json.loads(l[1:])
    elif c=='H':H=np.array(l[1:].strip().split(','),float).reshape(201,201)/20
    elif c=='F' :F=np.array([int(x,16) for x in l[1:].strip()]).reshape(201,201)
    elif c=='C' and ',' in l:C=np.array(l[1:].strip().split(','),float).reshape(201,201)
    elif c=='T' and ';' in l:T=np.array([list(map(float,t.split(','))) for t in l[1:].strip().split(';')])/5
S=200;N=201
W2=lambda i,j:(-S+i*2.,-S+j*2.);G=lambda x,z:(int(round((x+S)/2)),int(round((z+S)/2)))
water=(F&1)>0;gor=(F&2)>0;bld=(F&4)>0
# rock you cannot walk through (blocked but not a lone tree): leave a margin round water and gorges
dw=distance_transform_edt(~water)*2;dg=distance_transform_edt(~gor)*2;db=distance_transform_edt(~bld)*2
rng=np.random.default_rng(5);Nz=gaussian_filter(rng.normal(size=(N,N)),4);Nz/=abs(Nz).max()
gz,gx=np.gradient(gaussian_filter(H,.7),2);SL=np.hypot(gx,gz)
NB=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a,b)!=(0,0) and np.gcd(a,b)==1]
for l in open('/home/claude/hi/solid.txt'):
    if l.startswith('S{'):SO=json.loads(l[1:])
SOL=np.array([q[:3] for q in SO['o']]+[[q[0],q[1],1.6] for k,L in SO['B'].items() if not k.startswith(('lily','glyph','vine','drift')) for q in L],float)
_x,_z=np.meshgrid(np.arange(N)*2.-S,np.arange(N)*2.-S);ds=np.full((N,N),99.)
for x,z,r in SOL:ds=np.minimum(ds,np.hypot(_x-x,_z-z)-r)
import os,sys
FREE=os.environ.get('FREE')
if FREE:ds[:]=99
APP=None
AV=None
def route(src,dst,road,used=None,mg=None):
    """src: list of cells, dst: list of cells. road: gentle and wide; trail: may climb, likes to wander"""
    mg=mg or (.24 if road else .5);dst=set(dst);d=np.full((N,N),1e18);pr={};q=[]
    tx=np.mean([p[0] for p in dst]);ty=np.mean([p[1] for p in dst])
    for i,j in src:d[j,i]=0;heapq.heappush(q,(0,i,j))
    base=1+(1.2*np.clip(SL-.18,0,2)*(6 if road else 2))+(.9 if not road else .35)*(Nz+1)/2+3*np.clip(1-(dw-1)/(5 if road else 2.5),0,1)+4*np.clip(1-dg/(7 if road else 3.5),0,1)+4*np.clip(1-db/6,0,1)
    if road:base+=6*np.clip((16-C)/16,0,1)
    if used is not None:base=np.where(used,base*.45,base)
    hard=maximum_filter((water|gor).astype(np.uint8),3)>0
    hard|=bld|(C<(9 if road else 3))
    if APP is not None:base=base*(.32+.68*np.clip((APP[road]-3)/14,0,1))
    hard|=ds<(2.6 if road else .8)
    base=base+2.5*np.clip(1-(ds-(2.6 if road else .8))/2,0,1)
    if AV is not None and not road:base=base+3.2*np.clip(1-(AV-3)/9,0,1)
    while q:
        c,i,j=heapq.heappop(q)
        if c>d[j,i]:continue
        if (i,j) in dst:
            P=[(i,j)]
            while P[-1] in pr:P.append(pr[P[-1]])
            return P[::-1],c
        for a,b in NB:
            u,v=i+a,j+b
            if not(0<=u<N and 0<=v<N) or (hard[v,u] and (u,v) not in dst and c>5):continue
            if max(abs(a),abs(b))==2 and hard[j+(b+(b>0)-(b<0))//2,i+(a+(a>0)-(a<0))//2] and (u,v) not in dst:continue
            L=np.hypot(a,b)*2;g=abs(H[v,u]-H[j,i])/L
            if g>mg*2.2:continue
            nc=c+L*(base[v,u]*(1+(g/mg)**2*(2.2 if road else 1.1)+(8*max(0,g/mg-1))))
            if nc<d[v,u]:d[v,u]=nc;pr[(u,v)]=(i,j);heapq.heappush(q,(nc,u,v))
    return None,None
def smooth(P,n=2,keep=2):
    P=np.array([W2(*p) for p in P],float);P=np.r_[P[:1],P[1:-1:keep],P[-1:]] if len(P)>4 else P
    for _ in range(n):
        Q=[P[0]]
        for a,b in zip(P[:-1],P[1:]):Q+= [a*.75+b*.25,a*.25+b*.75]
        P=np.array(Q+[P[-1]])
    return P
def h(x,z):
    u=np.clip((np.asarray(x)+S)/2,0,N-1.001);v=np.clip((np.asarray(z)+S)/2,0,N-1.001);i=u.astype(int);j=v.astype(int);f=u-i;g=v-j;return H[j,i]*(1-f)*(1-g)+H[j,i+1]*f*(1-g)+H[j+1,i]*(1-f)*g+H[j+1,i+1]*f*g
def stat(P):
    s=np.hypot(*np.diff(P,axis=0).T);L=s.sum();t=np.r_[0,np.cumsum(s)];q=np.arange(0,L,2.);x=np.interp(q,t,P[:,0]);z=np.interp(q,t,P[:,1]);y=h(x,z);g=abs(np.diff(y))/2;return round(L),round(float(np.percentile(g,95)),2),round(float(g.max()),2),round(float(y.max()-y.min()))
if __name__=='__main__':
    # possible flat places for a trailhead near each corner
    fl=maximum_filter(H,7)+maximum_filter(-H,7)
    for n,(cx,cz) in dict(NW=(-150,-150),NE=(150,-150),SE=(150,150),SW=(-150,150)).items():
        L=[]
        for j in range(N):
            for i in range(N):
                x,z=W2(i,j)
                if np.hypot(x-cx,z-cz)<62 and C[j,i]>20 and dw[j,i]>9 and dg[j,i]>12:L.append((fl[j,i]*4+np.hypot(x-cx,z-cz)*.12,x,z,round(fl[j,i],1),C[j,i]))
        L.sort();print(n,[tuple(round(float(q),1) for q in l[1:]) for l in L[:1]+[l for l in L if np.hypot(l[1]-L[0][1],l[2]-L[0][2])>20][:2]])
