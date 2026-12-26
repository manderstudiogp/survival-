import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/claude/hi/routes.py').read())
net=json.load(open('/home/claude/hi/net_before_loops.json'));L0=json.loads(json.dumps(net))
import builtins
rd=np.zeros((N,N),bool)
for k,p in net.values():
    P=np.array(p).reshape(-1,2)
    for a,b in zip(P[:-1],P[1:]):
        for t in(0,.5):i,j=G(*(a+(b-a)*t));rd[j,i]=True
AV=distance_transform_edt(~rd)*2;AV=np.minimum(AV,12)
def K(x,z,r=7):
    b=None
    for j in range(N):
        for i in range(N):
            X,Z=W2(i,j);d=np.hypot(X-x,Z-z)
            if d<=r and dw[j,i]>3 and dg[j,i]>4 and db[j,i]>2 and ds[j,i]>1.6 and SL[j,i]<.55 and C[j,i]>6:
                c=d+4*SL[j,i]
                if b is None or c<b[0]:b=(c,X,Z)
    return b[1:] if b else None
on=lambda n,x,z:min(np.array(net[n][1]).reshape(-1,2).tolist(),key=lambda p:np.hypot(p[0]-x,p[1]-z))
R_={'Watcherwood Loop':[on('West Woods Trail',-133,-74),K(-146,-66),K(-152,-50),K(-146,-32),on('West Woods Trail',-129,-22)],
 'Hidden Lake Loop':[on('Whispering Cave Trail',162,-78),K(146,-84),K(128,-74),K(126,-54),on('Whispering Cave Trail',140,-48)],
 'Gorge End Loop':[on('Road to SE',62,84),K(66,104),K(88,116),K(106,106),on('Road to SE',110,92)]}
for n,P in R_.items():
    seg=[]
    for a,b in zip(P[:-1],P[1:]):
        if a is None or b is None:print(n,'no point',P);continue
        q,c=route([G(*a)],[G(*b)],False,mg=.45)
        if not q:print(n,'none',a,b);continue
        seg+=q if not seg else q[1:]
    s=smooth(seg);s[0]=P[0];s[-1]=P[-1];st=stat(s);d=np.r_[0,np.cumsum(np.hypot(*np.diff(s,axis=0).T))];q=np.linspace(0,d[-1],max(3,round(d[-1]/2.2)));s=np.c_[np.interp(q,d,s[:,0]),np.interp(q,d,s[:,1])]
    print(n,st,'water',sum(water[G(*p)[::-1]] for p in s),'solid',round(min((np.hypot(SOL[:,0]-p[0],SOL[:,1]-p[1])-SOL[:,2]).min() for p in s),2),P)
    net[n]=['trail',[round(float(v),1) for p in s for v in p]]
json.dump(net,open('/home/claude/hi/net.json','w'))
