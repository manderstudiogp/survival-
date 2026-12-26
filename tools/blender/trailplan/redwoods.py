"""Where every redwood, bush and stone of the redwood forest stands (spot A): writes redwoods.json"""
exec(open('/home/claude/hi/groves.py').read().split('c=[]')[0].replace("open('net","open('/home/claude/hi/net"))
rg=np.random.default_rng(11);cx,cz,R0=-124,-48,42
def edge(x,z):a=np.arctan2(z-cz,x-cx);return R0*(.88+.1*np.sin(3*a+cx)+.06*np.sin(5*a+cz))-np.hypot(x-cx,z-cz)
def seg(P):
    P=np.array(P).reshape(-1,2);return np.concatenate([np.linspace(P[i],P[i+1],5)[:-1] for i in range(len(P)-1)])
RD=np.concatenate([seg(p) for k,p in net.values() if k=='road']);TR=np.concatenate([seg(p) for k,p in net.values() if k!='road'])
dr=lambda x,z:np.hypot(RD[:,0]-x,RD[:,1]-z).min();dt=lambda x,z:np.hypot(TR[:,0]-x,TR[:,1]-z).min();sol=lambda x,z:(np.hypot(SOL[:,0]-x,SOL[:,1]-z)-SOL[:,2]).min()
Gh=lambda x,z:G(x,z)[::-1]
def fine(x,z,r):
    for q in range(8):
        a=q*.785;j,i=Gh(x+np.cos(a)*r,z+np.sin(a)*r)
        if water[j,i] or gor[j,i] or bld[j,i]:return False
    return True
def drop(x,z,r):
    h=[H[Gh(x+np.cos(a)*r,z+np.sin(a)*r)] for a in np.arange(8)*.785];return max(h)-min(h)
# drive-through tree: the straightest, most level bit of road inside
nm=[n for n in net if n.lower().replace('-','').endswith('nw') and net[n][0]=='road'][0];P=seg(net[nm][1]);b=None
for i in range(16,len(P)-16):
    x,z=P[i]
    if edge(x,z)<7:continue
    v=P[i+9]-P[i-9];L=np.hypot(*v);v/=L;bend=abs((P[i-16:i+16]-P[i])@np.array([-v[1],v[0]])).max();n=np.array([-v[1],v[0]]);sl=abs(H[Gh(*(P[i]+n*6))]-H[Gh(*(P[i]-n*6))]);d=sol(x,z);oth=dt(x+n[0]*6,z+n[1]*6);oth2=dt(x-n[0]*6,z-n[1]*6)
    s=bend*2+sl+abs(H[Gh(*(P[i]+v*6))]-H[Gh(*(P[i]-v*6))])*.4+(9 if d<7 else 0)+(9 if min(oth,oth2)<4 else 0)
    if b is None or s<b[0]:b=(s,x,z,v,bend,sl)
print('arch',b);S0=1.35;T_=[['arch',b[1],b[2],np.arctan2(b[3][0],b[3][1]),S0]];OCC=[(b[1],b[2],15)]
# the heart: a level clearing a little off the walking trail
hb=None
for x in np.arange(cx-40,cx+40,2):
    for z in np.arange(cz-40,cz+40,2):
        if edge(x,z)<6 or dr(x,z)<8 or not 5.8<min(dt(x,z),dr(x,z)-2)<19 or sol(x,z)<5 or np.hypot(x-b[1],z-b[2])<20 or not fine(x,z,6):continue
        s0=drop(x,z,5)*1.5+min(dt(x,z),dr(x,z)-2)*.04
        for q in range(16):
            a=q*np.pi/8;X,Z=x+np.cos(a)*9.6,z+np.sin(a)*9.6
            if edge(X,Z)<3 or dr(X,Z)<9.3 or dt(X,Z)<7.3 or sol(X,Z)<5 or np.hypot(X-b[1],Z-b[2])<20 or not fine(X,Z,7):continue
            s=s0+drop(X,Z,5)*.6+abs(H[Gh(x,z)]-H[Gh(X,Z)])*1.2+max(0,H[Gh(x,z)]-H[Gh(*(np.r_[TR,RD][np.hypot(*(np.r_[TR,RD]-[x,z]).T).argmin()]))]-1)
            if hb is None or s<hb[0]:hb=(s,x,z,X,Z)
print('heart',hb);HX,HZ=hb[1:3]
K={'giant':(5.6,8.5),'tall':(5.4,8.2),'round':(5.2,8.5),'flowers':(5.8,8.5),'medium':(2.6,5.2),'slim':(1.4,3.7),'young':(.9,2.8)}
# the oldest tree stands behind the heart, away from the trail
AL=np.r_[TR,RD];w=AL[np.hypot(AL[:,0]-HX,AL[:,1]-HZ).argmin()];x,z=hb[3:];T_.append(['giant',x,z,float(np.arctan2(HX-x,HZ-z)),1.4]);OCC+=[(x,z,11),(HX,HZ,9)]
want=[('giant',7),('flowers',3),('tall',7),('round',4),('medium',22),('slim',26),('young',24)]
for k,n in want:
    foot,sp=K[k];m=0
    for t in range(9000):
        if m>=n:break
        x,z=cx+rg.uniform(-48,48),cz+rg.uniform(-48,48);e=edge(x,z)
        if e<(3 if foot>4 else 0):continue
        s=rg.uniform(.85,1.18);f=foot*s
        if dr(x,z)<2.9+f*.92 or dt(x,z)<1.1+f*.9 or sol(x,z)<f*.7+.6 or not fine(x,z,f) or drop(x,z,f*.8)>(2.6 if foot>4 else 1.6):continue
        if any(np.hypot(x-a,z-c)<(sp*s+r)*(.5 if foot>4 else .52)+f*.25 for a,c,r in OCC):continue
        OCC.append((x,z,sp*s*1.05));T_.append([k,x,z,rg.uniform(0,6.28),s]);m+=1
    print(k,m)
V=[];pt=lambda k,x,z,r,s:V.append([k,x,z,r,s])
RAD={'giant':2.9,'tall':2.4,'round':2.6,'flowers':3.4,'medium':1.3,'slim':.8,'young':.6,'arch':6.5}
def open_(x,z,r,g=0):return all(np.hypot(x-t[1],z-t[2])>RAD[t[0]]*1.25*t[4]+r for t in T_) and all(np.hypot(x-q[1],z-q[2])>r+q[4]*g for q in V) and sol(x,z)>r+.3 and dr(x,z)>2.7+r and dt(x,z)>1.0+r and fine(x,z,r)
# rhododendrons line the paths
for A,off in((TR,2.6),(RD,4.4)):
    for p in A[::3]:
        if edge(*p)<1:continue
        for sd in(-1,1):
            a=rg.uniform(0,6.28);x,z=p+np.array([np.cos(a),np.sin(a)])*(off+rg.uniform(0,1.6))
            big=rg.random()<.3;r=1.6 if big else .8
            if np.hypot(x-HX,z-HZ)<5.5 or rg.random()<.15:continue
            if open_(x,z,r,.8):pt('rhodo_bank' if big else 'rhodo_'+['pink','purple','white'][rg.integers(3)],x,z,rg.uniform(0,6.28),rg.uniform(.85,1.35) if not big else rg.uniform(.75,1))
nr=len(V)
for k,n,r in(('redwood_log',5,2.3),('hollow_log',4,2.3),('redwood_stump',5,1.2),('mushroom_log',8,1),('fern_patch',34,.9),('fern',95,.4)):
    m=0
    for t in range(5000):
        if m>=n:break
        x,z=cx+rg.uniform(-46,46),cz+rg.uniform(-46,46)
        if edge(x,z)<1 or np.hypot(x-HX,z-HZ)<(6 if r>1 else 4.6) or not open_(x,z,r,.8) or drop(x,z,max(2,r))>1.3:continue
        pt(k,x,z,rg.uniform(0,6.28),rg.uniform(.85,1.25));m+=1
    print(k,m)
f=lambda q:[q[0],round(float(q[1]),1),round(float(q[2]),1),round(float(q[3])%6.283,2),round(float(q[4]),2)]
json.dump({'c':[cx,cz,R0],'heart':[round(float(HX),1),round(float(HZ),1),round(float(np.arctan2(w[0]-HX,w[1]-HZ)),2)],'t':[f(q) for q in T_],'v':[f(q) for q in V]},open('/home/claude/hi/redwoods.json','w'),separators=(',',':'));print(len(T_),'trees',nr,'bushes',len(V))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
fig,a=p.subplots(figsize=(9,9));a.contour(np.arange(N)*2.-S,np.arange(N)*2.-S,H,30,colors='#aaa',linewidths=.5);a.plot(*RD.T,'.',c='orange',ms=9);a.plot(*TR.T,'.',c='tan',ms=4)
for t in T_:a.add_patch(p.Circle(t[1:3],{**{k:v[0] for k,v in K.items()},'arch':8}[t[0]]*t[4],color='g',alpha=.35));a.add_patch(p.Circle(t[1:3],RAD[t[0]]*t[4],color='#722',alpha=.6))
for q in V:a.plot(q[1],q[2],'o',ms=5,c={'r':'m','f':'lime','h':'k','m':'r'}[q[0][0]] if not q[0].startswith('redw') else 'k')
for q in SOL:a.add_patch(p.Circle(q[:2],q[2],color='b',alpha=.4))
a.plot(HX,HZ,'*',ms=20);a.set_xlim(cx-50,cx+50);a.set_ylim(cz+50,cz-50);fig.savefig('/tmp/rw.png',dpi=80)
