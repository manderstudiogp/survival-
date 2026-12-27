import rplan,json,numpy as np,cv2
from rplan import *
O=json.load(open('obst.json'))['o'];jj,ii=np.mgrid[0:N,0:N];X_=(ii-100)*2.;Z_=(jj-100)*2.
ob=np.full((N,N),99.)
for n,x,z,r in O:
    if n in('inter','bg','hearth','holo','th'):continue
    ob=np.minimum(ob,np.hypot(X_-x,Z_-z)-r-(3.2 if n!='crag' else 1.6))
rplan.bl[:]=np.where(ob<0,0,99)      # planner's building penalty: 40 per step inside
nr=lambda *k:[p for n,p in NM if n in k];U=[p for n,p in NM if not n];RV=[]
def G(*a):RV.append(rplan.go(*a));P=RV[-1]['P'];h=[(n,round(float(np.min(np.hypot(P[:,0]-x,P[:,1]-z))-r),1),x,z) for n,x,z,r in O if n not in('bg','hearth','holo','th') and np.min(np.hypot(P[:,0]-x,P[:,1]-z))-r<2.4];print('   close:',[c for c in h if c[0]!='inter'][:14],len([c for c in h if c[0]=='inter']))
G('Redwood River',[(-104,-6),(-110,-46),(-113,-80)],[U[0]])
G('Lake Run',[(-116,-90),(-114,-104)],[U[0]],40)
G('Long Bend River',[(-92,37),(-126,56),(-150,92),(-190,97)],[U[3]])
G('Ember River',[(81,82),(104,82),(140,104),(192,92)],[U[2]])
G('Heron Creek',[(96,-108),(140,-108),(140,-150),(120,-190)],[U[1],U[7]])
G('Giant\'s Run',[(-22,-112),(-38,-140),(-52,-168),(-40,-196)],nr('Giant pass','North Shore Trail'))
json.dump([dict(name=r['name'],P=r['P'].tolist(),wl=r['wl'].tolist()) for r in RV],open('rivers.json','w'))
M=base()
for n,x,z,r in O:
    if n not in('inter','bg','hearth','holo'):cv2.circle(M,P(x,z),max(3,int(r*K)),(60,60,200) if n!='redwood' else (40,90,160),2)
for r in RV:
    q=np.array([P(*p) for p in r['P']],np.int32);cv2.polylines(M,[q],False,(255,255,255),17,cv2.LINE_AA);cv2.polylines(M,[q],False,(200,110,30),11,cv2.LINE_AA)
cv2.imwrite('c2.jpg',cv2.resize(M,(1500,1500),interpolation=cv2.INTER_AREA))
