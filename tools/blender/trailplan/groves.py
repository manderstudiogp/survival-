import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):exec(open('routes.py').read())
net=json.load(open('net.json'))
ok=(SL<.5)&~water&~gor&~bld&(C>12)&(H<16)
g=np.array([[W2(i,j) for i in range(N)] for j in range(N)])
X,Z=g[...,0],g[...,1];TP=np.array([(p[k],p[k+1]) for n,(kk,p) in net.items() for k in range(0,len(p),2)]);TN=[n for n,(kk,p) in net.items() for k in range(0,len(p),2)]
KEY=[(-85,-85),(9,-102),(130,127),(-126,-95)]
c=[];r=27
for x in range(-170,171,4):
  for z in range(-170,171,4):
    m=np.hypot(X-x,Z-z)<r;q=ok[m].mean();d=np.hypot(TP[:,0]-x,TP[:,1]-z);tl=(d<r).sum()*2.2
    nt=(np.hypot(T[:,0]-x,T[:,1]-z)<r).sum()
    if min(np.hypot(x-a,z-b) for a,b in KEY)<38 or np.hypot(x,z)<85 or tl<25:continue
    c.append((q+min(tl,60)/400,x,z,round(q,2),round(tl),nt,round(np.ptp(H[m]),1),sorted({TN[i] for i in np.where(d<r)[0]})))
c.sort(key=lambda a:-a[0]);P=[]
for a in c:
    if all(np.hypot(a[1]-b[1],a[2]-b[2])>50 for b in P):P.append(a);print(a)
    if len(P)>8:break
