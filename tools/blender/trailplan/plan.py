from routes import *
ring=[G(*p) for p in D['ring']]
import routes,os
if not FREE:
    A={True:np.zeros((N,N),bool),False:np.zeros((N,N),bool)}
    for n,(k,P) in json.load(open('approved.json')).items():
        P=np.array(P);s_=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];q=np.arange(0,s_[-1],1.)
        for x,z in zip(np.interp(q,s_,P[:,0]),np.interp(q,s_,P[:,1])):i,j=G(x,z);A[k=='road'][j,i]=True
    routes.APP={k:distance_transform_edt(~v)*2 for k,v in A.items()}
TH=dict(NW=(-156,-110),NE=(148,-138),SE=(154,140),SW=(-164,122))
cells=lambda p:[G(*p)]
O={};bad=[]
def add(n,kind,src,dst,used=None,**k):
    P,c=route(src,dst,kind=='road',used,**k)
    if not P:bad.append(n);return None
    O[n]=(kind,smooth(P));return P
used=np.zeros((N,N),bool)
def mark(P):
    for i,j in P:used[max(0,j-1):j+2,max(0,i-1):i+2]=True
# roads: ring road -> trailhead
for n,p in TH.items():
    P=add('Road to '+n,'road',ring,cells(p))
    if P is None:P=add('Road to '+n,'road',ring,cells(p),mg=.34)
    if P:mark(P)
import routes
rd=np.zeros((N,N),bool)
for n,(k,P) in O.items():
    for x,z in P:rd[G(x,z)[1],G(x,z)[0]]=True
for x,z in D['ring']:rd[G(x,z)[1],G(x,z)[0]]=True
rd[:]=maximum_filter(rd.astype(np.uint8),3)>0
routes.AV=distance_transform_edt(~rd)*2;used[:]=False
coast=[t[0] for t in D['tr'][4:13]]   # inner ends of the beach paths there are already
CT={'N1':coast[0],'N2':coast[1],'N3':coast[2],'E2':coast[3],'W2':coast[4],'NW':coast[5],'S':coast[6],'E1':coast[7],'W1':coast[8]}
def chain(n,pts,**k):
    seg=[]
    for a,b in zip(pts[:-1],pts[1:]):
        P,c=route(cells(a),cells(b),False,used,**k)
        if not P:bad.append((n,a,b));continue
        seg+=P if not seg else P[1:];mark(P)
    if seg:O[n]=('trail',smooth(seg))
chain('NW beach trail',[TH['NW'],CT['NW']]);chain('NW beach trail 2',[TH['NW'],CT['W1']])
chain('NE beach trail',[TH['NE'],CT['E1']]);chain('NE beach trail 2',[TH['NE'],CT['N2']])
chain('SE beach trail',[TH['SE'],CT['E2']]);chain('SE beach trail 2',[TH['SE'],CT['S']])
chain('SW beach trail',[TH['SW'],CT['W2']])
print({n:(k,)+stat(P) for n,(k,P) in O.items()},'bad',bad)
camp=D['fire'];V=D['vill'];hc=D['hand']
near=lambda p:min(ring,key=lambda c:np.hypot(W2(*c)[0]-p[0],W2(*c)[1]-p[1]))
rg=lambda p:W2(*near(p))
def okp(x,z,r=5):   # nearest good flat dry spot
    b=None
    for j in range(N):
        for i in range(N):
            X,Z=W2(i,j);d=np.hypot(X-x,Z-z)
            if d<=r and dw[j,i]>3 and dg[j,i]>4 and db[j,i]>2 and ds[j,i]>1.6 and SL[j,i]<.6 and C[j,i]>4 and (b is None or d<b[0]):b=(d,X,Z)
    return b[1:] if b else (x,z)
K=lambda x,z,r=8:okp(x,z,r)
c1=K(13,95,9);c2=K(93,-24,9);knee=K(118,121,10);face=K(9,-90,12);vill=K(V[0]+7,V[1]+4,8)
# inside the map
loop=[K(hc[0]+42*np.cos(a),hc[1]+42*np.sin(a),9) for a in np.arange(0,2*np.pi,np.pi/5) if not(a>1.4 and a<2.3)]
chain('Giant Hand Lake loop',loop+[loop[0]])
chain('Watcher Path',[rg((-52,-40)),vill,min(loop,key=lambda p:np.hypot(p[0]-vill[0],p[1]-vill[1]))])
chain('Sleeping Giant Trail',[rg((0,-60)),face],mg=.62)
chain('Giant pass',[face,CT['N3']],mg=.62)
chain('Whispering Cave Trail',[rg((66,-20)),c2,K(147,-54,9),TH['NE']])
chain('Two Lakes Trail',[K(147,-54,9),K(141,-5,9),CT['E2']])
chain('Hollow Cave Trail',[rg((10,57)),c1,K(63,150,9)])
chain('Knee Arch Trail',[c1,knee,TH['SE']])
chain('Lakeside West Trail',[rg((-59,20)),K(-100,24,8),K(-131,20,8),TH['SW']])
chain('West Woods Trail',[K(-131,20,8),K(-126,-82,9),TH['NW']])
chain('Highland Trail',[rg((-20,57)),K(-28,102,10),TH['SW']],mg=.6)
chain('South Shore Trail',[TH['SW'],K(-120,172,9),K(-40,165,14),K(28,158,10),CT['S']])
chain('North Shore Trail',[min(loop,key=lambda p:np.hypot(p[0]+86,p[1]+166)),CT['N3'],CT['N1']])
chain('Lake shore link',[TH['NW'],min(loop,key=lambda p:np.hypot(p[0]-TH['NW'][0],p[1]-TH['NW'][1]))])
print('bad',bad)
tot=0
for n,(k,P) in O.items():s=stat(P);tot+=s[0];print(f'{n:26s}{k:6s}{s}')
print(tot,'m')
json.dump({n:[k,[[round(float(a),1),round(float(b),1)] for a,b in P]] for n,(k,P) in O.items()},open('routes.json','w'))
from PIL import Image,ImageDraw,ImageFont
im=Image.open('/home/claude/work/PaperTrails_map.png').convert('RGBA');W=im.width;px=lambda p:((p[0]+230)/460*W,(p[1]+230)/460*W)
ov=Image.new('RGBA',im.size);d=ImageDraw.Draw(ov);F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
d.line([px(p) for p in D['ring']+[D['ring'][0]]],fill=(90,70,50,255),width=9);d.line([px(p) for p in D['spoke']],fill=(90,70,50,255),width=9)
for n,(k,P) in O.items():
    q=[px(p) for p in P]
    if k=='road':d.line(q,fill=(40,25,15,255),width=22,joint='curve')
    else:d.line(q,fill=(40,25,15,255),width=12,joint='curve')
for n,(k,P) in O.items():
    q=[px(p) for p in P]
    if k=='road':d.line(q,fill=(255,176,66,255),width=14,joint='curve')
    elif 'beach' in n:d.line(q,fill=(255,92,122,255),width=7,joint='curve')
    else:d.line(q,fill=(255,250,235,255),width=7,joint='curve')
for t in D['tr'][4:13]:d.line([px(p) for p in t],fill=(255,92,122,255),width=7,joint='curve')
for n,p in TH.items():
    x,y=px(p);d.ellipse([x-24,y-24,x+24,y+24],fill=(196,62,28,255),outline=(255,255,255,255),width=5);d.text((x,y),'P',font=F(30),fill='white',anchor='mm')
def lab(x,y,t,s=26,c=(255,255,255)):d.text((x,y),t,font=F(s),fill=c,anchor='mm',stroke_width=5,stroke_fill=(35,30,25))
for n,(k,P) in O.items():
    if k!='road' and 'beach' not in n and 'link' not in n:
        x,y=px(P[len(P)//2]);lab(x,y-26,n)
for n,p in TH.items():x,y=px(p);lab(x,y+44,{'NW':'North-west','NE':'North-east','SE':'South-east','SW':'South-west'}[n]+' trailhead',26,(255,214,150))
im.alpha_composite(ov);d=ImageDraw.Draw(im);x,y=560,1838
x-=0;d.rounded_rectangle([x-30,y-34,x+1010,y+140],16,fill=(30,26,22,235))
for i,(c,w,t) in enumerate((((255,176,66),14,'New road (you can drive it)'),((255,250,235),8,'New walking trail'),((255,92,122),8,'Path down to the beach'),((90,70,50),10,'Ring road (already there)'))):
    X=x+(i%2)*510;Y=y+(i//2)*62+20;d.line([X,Y,X+60,Y],fill=c,width=w);d.text((X+78,Y),t,font=F(25),fill='white',anchor='lm')
im.convert('RGB').save('PaperTrails_new_trails.png');im.convert('RGB').resize((1300,1300)).save('/tmp/m.png')
