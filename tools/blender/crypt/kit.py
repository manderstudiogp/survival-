"""cryptkit: webs, root curtain, dream jars, pale spiderling skin. python3 kit.py -> out/cryptkit.glb, cryptkit_color.webp (with see-through), cryptkit_glow.webp, spiderling_color.webp"""
import numpy as np,cv2,json,struct,math
from PIL import Image,ImageDraw,ImageFilter
M='/home/claude/survival-/models/';rg=np.random.default_rng(4);S=1024
def fbm(w,h,sx,sy,o=5):
    r=np.zeros((h,w),'f4');a=1;t=0
    for i in range(o):
        gx,gy=max(2,int(sx*2**i)),max(2,int(sy*2**i));n=rg.random((gy,gx)).astype('f4');n=np.pad(n,((0,1),(0,1)),mode='wrap');r+=a*cv2.resize(n,(w+w//gx+1,h+h//gy+1),interpolation=cv2.INTER_CUBIC)[:h,:w];t+=a;a*=.55
    return r/t
at=np.zeros((S,S,4),'f4');gl=np.zeros((S,S,3),'f4')
b=fbm(512,512,14,3);f=fbm(512,512,40,5);v=np.clip((b-.5)*2.6+.5,0,1)*.65+np.clip((f-.5)*3+.5,0,1)*.35;c0,c1=np.array([34,23,16]),np.array([140,104,72]);at[:512,:512,:3]=c0+(c1-c0)*v[...,None]**1.25;mo=np.clip((fbm(512,512,5,5)-.58)*7,0,1)[...,None];at[:512,:512,:3]=at[:512,:512,:3]*(1-mo*.7)+np.array([74,92,40])*mo*.7;at[:512,:512,3]=255
# leaf
L=Image.new('RGBA',(1024,1024),(70,96,42,0));d=ImageDraw.Draw(L);pts=[(512+math.sin(t*math.pi)**.8*330*s*(1-.35*t),980-t*930) for s,tt in((1,np.linspace(0,1,40)),(-1,np.linspace(1,0,40))) for t in tt];d.polygon(pts,fill=(84,118,48,255));d.line((512,990,512,80),fill=(150,170,90,255),width=14)
for i in range(7):
    y=880-i*115
    for s in(-1,1):d.line((512,y,512+s*(250-i*24),y-130),fill=(120,148,72,255),width=7)
L=np.array(L.resize((256,256),Image.LANCZOS)).astype('f4');L[...,:3]*=(.75+.5*fbm(256,256,6,6))[...,None];L[...,:3][L[...,3]<8]=(80,110,46);at[:256,512:768]=L
# dark metal with thin lines of light
m=fbm(256,256,30,3);at[:256,768:,:3]=np.array([30,36,40])+np.array([46,52,54])*m[...,None];at[:256,768:,3]=255;q=Image.new('L',(1024,1024),0);d=ImageDraw.Draw(q)
for x in(120,380,640,900):d.line((x,0,x,360,x+90,470,x+90,1024),fill=255,width=7)
d.line((0,700,1024,700),fill=255,width=8);q=np.array(q.resize((256,256),Image.LANCZOS)).astype('f4')/255;at[:256,768:,:3]=at[:256,768:,:3]*(1-q[...,None])+np.array([150,240,230])*q[...,None];gl[:256,768:]=q[...,None]*np.array([90,235,220])
at[256:384,512:640]=(190,250,242,255);gl[256:384,512:640]=(110,240,225);at[256:384,640:768]=(255,190,110,255);gl[256:384,640:768]=(255,140,50)
n=fbm(256,256,7,7);at[256:512,768:,:3]=np.array([92,62,26])*(1-n[...,None])+np.array([196,146,66])*n[...,None];pa=np.clip((fbm(256,256,5,5)-.6)*6,0,1)[...,None];at[256:512,768:,:3]=at[256:512,768:,:3]*(1-pa)+np.array([86,130,108])*pa;at[256:512,768:,3]=255
at[384:448,512:576]=(150,52,26,255);at[384:448,576:640]=(228,214,190,255);at[448:512,512:576]=(150,162,172,255);at[448:512,576:640]=(226,236,240,255);lr=cv2.resize(L,(128,128),interpolation=3);g_=lr[...,:3].mean(2,keepdims=True)/95;lr[...,:3]=np.clip(g_*np.array([196,82,30]),0,255);at[384:512,640:768]=lr
def web(kind):
    K=3;W=512*K;im=Image.new('L',(W,W),0);d=ImageDraw.Draw(im)
    if kind=='corner':c=(6,6);A=[i/13*math.pi/2+rg.uniform(-.03,.03) for i in range(14)];A[0]=0.01;A[-1]=math.pi/2-.01;Rm=W*.97
    else:c=(W*.5,W*.47);A=[i/22*6.2832+rg.uniform(-.06,.06) for i in range(22)];Rm=W*.49
    R=[Rm*(rg.uniform(.82,1.) if kind!='corner' else rg.uniform(.78,1.)) for _ in A];P=lambda a,r:(c[0]+math.cos(a)*r,c[1]+math.sin(a)*r)
    for a,r in zip(A,R):d.line((c,P(a,r)),fill=215,width=5)
    n_=len(A);k=17 if kind=='corner' else 20
    for j in range(k):
        fr=((j+1.2)/(k+1))**.88
        for i in range(n_-(1 if kind=='corner' else 0)):
            if rg.random()<.07+.10*fr:continue
            a,b_=A[i],A[(i+1)%n_]
            if b_<a:b_+=6.2832
            r1,r2=fr*R[i]*rg.uniform(.97,1.03),fr*R[(i+1)%n_]*rg.uniform(.97,1.03);pp=[P(a+(b_-a)*t,(r1+(r2-r1)*t)*(1-.16*math.sin(t*math.pi))) for t in np.linspace(0,1,8)];d.line(pp,fill=int(rg.uniform(130,205)),width=3)
    for i in range(26):
        i_=rg.integers(0,n_);p=P(A[i_],R[i_]*rg.uniform(.2,.95));r=rg.uniform(3,9);d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=235)
    a=np.array(im.resize((512,512),Image.LANCZOS)).astype('f4');h=cv2.GaussianBlur(a,(0,0),5);a=np.clip(a*1.5+h*.35,0,255);o=np.zeros((512,512,4),'f4');o[...,:3]=(214,226,222);o[...,3]=a;return o
at[512:,:512]=web('corner');at[512:,512:]=web('orb')
Image.fromarray(at.clip(0,255).astype('u1'),'RGBA').save('out/cryptkit_color.webp',quality=90,exact=True);Image.fromarray(gl.clip(0,255).astype('u1')).resize((512,512),3).save('out/cryptkit_glow.webp',quality=85)
c=cv2.imread(M+'dweller_color.webp').astype('f4');g=c.mean(2,keepdims=True);c=g*.55+c*.45;c=np.clip((c/255)**.62*255*.93+np.array([10,14,12]),0,255);cv2.imwrite('out/spiderling_color.webp',cv2.resize(c.astype('u1'),(1024,1024),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,88])
# ------------------------------------------------ shapes
RG=dict(bark=(0,0,512,512),leaf=(512,0,256,256),metal=(768,0,256,256),teal=(540,280,70,70),ember=(668,280,70,70),brass=(768,256,256,256),red=(520,392,48,48),bone=(584,392,48,48),cloud=(520,456,48,48),white=(584,456,48,48),leafred=(640,384,128,128),plain=(892,184,50,66),corner=(0,512,512,512),orb=(512,512,512,512))
class G:
    def __init__(s):s.P=[];s.N=[];s.U=[];s.I=[]
    def add(s,P,N,U,I,r):
        b=sum(len(p) for p in s.P);x,y,w,h=RG[r];U=np.asarray(U,'f8');s.P.append(np.asarray(P,'f8'));N=np.asarray(N,'f8');s.N.append(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9));s.U.append((np.array([x+2,y+2])+U*np.array([w-4,h-4]))/S);s.I.append(np.asarray(I)+b)
    def out(s):return np.concatenate(s.P),np.concatenate(s.N),np.concatenate(s.U),np.concatenate(s.I)
def tube(g,C,R,r='bark',n=6,vl=1.):
    C=np.array(C,'f8');m=len(C);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);x=np.cross(T[0],[0,0,1.]);x=x if np.linalg.norm(x)>.1 else np.cross(T[0],[1.,0,0]);P=[];N=[];U=[];I=[];ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    for i in range(m):
        x=x-T[i]*x.dot(T[i]);x/=np.linalg.norm(x);y=np.cross(T[i],x)
        for k in range(n+1):a=k/n*2*math.pi;d=x*math.cos(a)+y*math.sin(a);P.append(C[i]+d*R[i]);N.append(d);U.append((k/n*.5+.01,(ln[i]*vl)%1. if vl<9 else i/(m-1)))
    # texture must not jump back inside one piece
    U=np.array(U);U[:,1]=np.repeat(ln/max(ln[-1],1e-6)*min(.98,ln[-1]*vl),n+1)
    for i in range(m-1):
        for k in range(n):a=i*(n+1)+k;I+=[a,a+1,a+n+2,a,a+n+2,a+n+1]
    g.add(P,N,U,I,r)
def leaf(g,p,d,l,w,r='leaf'):
    p=np.array(p,'f8');d=np.array(d,'f8');d/=np.linalg.norm(d);s=np.cross(d,[0,1,0]);s=s/max(np.linalg.norm(s),.01) if np.linalg.norm(s)>.05 else np.array([1.,0,0]);u=np.cross(s,d);P=[p-s*w*.5,p+s*w*.5,p+d*l*.5-s*w*.5+u*l*.08,p+d*l*.5+s*w*.5+u*l*.08,p+d*l-s*w*.5-u*l*.10,p+d*l+s*w*.5-u*l*.10];g.add(P,[u+np.array([0,.5,0])]*6,[(0,1),(1,1),(0,.5),(1,.5),(0,0),(1,0)],[0,1,3,0,3,2,2,3,5,2,5,4],r)
def lathe(g,pr,r,n=24,c=(0,0,0)):
    if r=='metal':
        for i in range(len(pr)-1):lathe_(g,pr[i:i+2],'plain' if abs(pr[i+1][0]-pr[i][0])>abs(pr[i+1][1]-pr[i][1])*1.2 else 'metal',n,c)
        return
    lathe_(g,pr,r,n,c)
def lathe_(g,pr,r,n=24,c=(0,0,0)):
    P=[];N=[];U=[];I=[];m=len(pr);ln=np.r_[0,np.cumsum([math.hypot(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]) for i in range(m-1)])];ln/=ln[-1]
    for i in range(m-1):       # hard edges: each band on its own
        (r0,y0),(r1,y1)=pr[i],pr[i+1];nx,ny=y1-y0,-(r1-r0);b=len(P)
        for k in range(n+1):
            a=k/n*2*math.pi
            for(rr,yy,v)in((r0,y0,ln[i]),(r1,y1,ln[i+1])):P.append((c[0]+math.cos(a)*rr,c[1]+yy,c[2]+math.sin(a)*rr));N.append((math.cos(a)*nx,ny,math.sin(a)*nx));U.append((k/n,v))
        for k in range(n):q=b+k*2;I+=[q,q+1,q+3,q,q+3,q+2]
    g.add(P,N,U,I,r)
def ball(g,c,R,r,n=10,sq=1.,seed=0):
    m=max(4,n//2+1);P=[];N=[];U=[];I=[]
    for j in range(m+1):
        t=j/m*math.pi
        for k in range(n+1):a=k/n*2*math.pi;d=np.array([math.sin(t)*math.cos(a),-math.cos(t)*sq,math.sin(t)*math.sin(a)]);P.append(np.array(c)+d*R);N.append(d);U.append((k/n,j/m))
    for j in range(m):
        for k in range(n):q=j*(n+1)+k;I+=[q,q+n+1,q+n+2,q,q+n+2,q+1]
    g.add(P,N,U,I,r)
def sheet(g,f,r,n=8):
    P=np.array([[f(i/n,j/n) for i in range(n+1)] for j in range(n+1)],'f8');du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=np.cross(du,dv).reshape(-1,3);I=[]
    for j in range(n):
        for i in range(n):a=j*(n+1)+i;I+=[a,a+n+1,a+n+2,a,a+n+2,a+1]
    g.add(P.reshape(-1,3),N,[(i/n,j/n) for j in range(n+1) for i in range(n+1)],I,r)
K={}
def part(n):K[n]=G();return K[n]
# webs: 1 metre, the corner at 0,0,0. wall corner (x right, y down), sagging orb between things, floor sheet
g=part('web_corner');sheet(g,lambda u,v:(u,-v,.16*math.sin(u*math.pi*.9)*math.sin(v*math.pi*.9)),'corner')
g=part('web_orb');sheet(g,lambda u,v:(u-.5,.5-v-.05*math.sin(u*math.pi)*math.sin(v*math.pi),.07*math.sin(u*math.pi)*math.sin(v*math.pi)),'orb')
g=part('web_ceiling');sheet(g,lambda u,v:(u-.5,-.30*math.sin(u*math.pi)*math.sin(v*math.pi)+.03*math.sin(u*9+v*5),v-.5),'orb',10)
# strands: the top is 0,0,0 and it hangs down 1 .. so the game can bend them by height
for q,(l,lv,tip) in enumerate([(2.4,0,1),(2.1,16,0),(1.5,0,0),(2.6,24,0),(1.1,0,1)]):
    g=part('strand_%d'%q);ph=rg.uniform(0,6);C=[(math.sin(ph+i*.8)*.05*i/8,-l*i/9,math.cos(ph*1.3+i*.7)*.05*i/8) for i in range(10)];tube(g,C,[.030-.0026*i for i in range(10)],'bark',6,.45)
    for j in range(3):
        i=rg.integers(2,8);d=rg.uniform(-1,1,3)*[1,.2,1];p=np.array(C[i]);tube(g,[p,p+d*.07+[0,-.05,0],p+d*.10+[0,-.17,0]],[.010,.007,.002],'bark',4,.45)
    for j in range(lv):t=rg.uniform(.08,.97)*9;i=int(t);p=np.array(C[i])+(np.array(C[min(9,i+1)])-C[i])*(t-i);a=rg.uniform(0,6.28);leaf(g,p,(math.cos(a),-.35+rg.uniform(-.3,.3),math.sin(a)),rg.uniform(.10,.17),rg.uniform(.07,.10))
    if tip:ball(g,C[-1],.032,'teal')
g=part('beam')   # the root they hang from, 2.4 m
C=[(-1.25+i*.25,.05*math.sin(i*1.1),.05*math.cos(i*.9)) for i in range(11)];tube(g,C,[.15+.03*math.sin(i*1.7) for i in range(11)],'bark',9,.38)
for s in(-1,1):C=[(-1.25+i*.25,.10+.10*math.sin(i*.8+s),s*.11*math.cos(i*.7)) for i in range(11)];tube(g,C,[.06+.015*math.sin(i*2.1+s) for i in range(11)],'bark',6,.38)
# dream jars, 34 cm tall
g=part('jar');N_=36
lathe(g,[(.0,0),(.100,0),(.108,.006),(.110,.014),(.110,.030),(.104,.036),(.090,.038),(.088,.046),(.0,.046)],'metal',N_);lathe(g,[(.0,.262),(.088,.262),(.090,.270),(.104,.272),(.110,.278),(.110,.294),(.100,.302),(.060,.312),(.040,.324),(.0,.326)],'metal',N_)
A=np.linspace(0,2*math.pi,29);tube(g,[(math.cos(a)*.030,.353+math.sin(a)*.030,0) for a in A],[.0048]*29,'brass',8,2)
for i in range(3):a=i*2.094+.5;tube(g,[(math.cos(a)*.097,y,math.sin(a)*.097) for y in(.034,.10,.15,.20,.274)],[.0032,.0026,.0038,.0026,.0032],'brass',7,2)
g=part('jar_glass');lathe(g,[(.086,.046),(.090,.058),(.091,.075),(.091,.240),(.089,.254),(.086,.262)],'white',N_)
g=part('dream_tree');P=[(0,.055,0),(.008,.085,.002),(-.002,.118,.005),(.005,.150,0),(.002,.178,-.003)];tube(g,P,[.0095,.0066,.0052,.0038,.0018],'bark',8,3)
for i in range(4):a=i*1.6;tube(g,[(0,.066,0),(math.cos(a)*.014,.056,math.sin(a)*.014),(math.cos(a)*.030,.049,math.sin(a)*.030)],[.0055,.0035,.0012],'bark',5,3)
tips=[]
for i in range(9):
    a=i*2.4;h=.108+i*.0085;l=.050-.0032*i;e=np.array([math.cos(a)*l,h+.030,math.sin(a)*l]);tube(g,[(.002,h,.002),e*[.55,0,.55]+[0,h+.012,0],e],[.0030,.0020,.0008],'bark',5,3);tips+=[e,e*[.65,0,.65]+[0,h+.020,0]]
tips.append(np.array([.002,.190,-.003]))
for e in tips:
    for j in range(7):d=rg.normal(0,1,3);d/=np.linalg.norm(d);d[1]=d[1]*.6+.15;leaf(g,np.array(e)+d*rg.uniform(.001,.010),d,rg.uniform(.016,.024),rg.uniform(.011,.015),'leafred')
ball(g,(0,.044,0),.046,'bark',16,.32)
for i in range(26):a,rr=rg.uniform(0,6.28),.042*math.sqrt(rg.random());leaf(g,(math.cos(a)*rr,.054,math.sin(a)*rr),(rg.uniform(-.5,.5),1,rg.uniform(-.5,.5)),rg.uniform(.008,.016),.006,'leaf' if i%4 else 'leafred')
g=part('dream_storm')
for i in range(15):a=i*2.4;rr=.046*math.sqrt(i/15);ball(g,(math.cos(a)*rr,.212+rg.uniform(-.004,.012)-rr*.15,math.sin(a)*rr),rg.uniform(.017,.025),'cloud' if i%3 else 'white',12,.78)
for s_ in(1,):tube(g,[(.004,.196,.004*s_),(-.013*s_,.160,.006),(.006*s_,.147,0),(-.009*s_,.108,-.004),(.004*s_,.095,0),(0,.062,.004*s_)][:6 if s_>0 else 4],[.0026,.0022,.0022,.0016,.0014,.0004][:6 if s_>0 else 4],'teal',6,3)
for i in range(14):x,z=rg.uniform(-.055,.055,2);y=rg.uniform(.07,.17);tube(g,[(x,y,z),(x-.002,y-.014,z)],[.0006,.0003],'white',4,3)
ball(g,(0,.044,0),.055,'cloud',16,.14)
g=part('dream_summer');ball(g,(0,.042,0),.066,'bark',18,.22)
for i in range(60):a,rr=rg.uniform(0,6.28),.062*math.sqrt(rg.random());leaf(g,(math.cos(a)*rr,.050,math.sin(a)*rr),(rg.uniform(-.45,.45),1,rg.uniform(-.45,.45)),rg.uniform(.022,.055),.0055,'leaf')
for i in range(13):
    a,rr=i*2.4,.060*math.sqrt((i+.5)/13);x,z=math.cos(a)*rr,math.sin(a)*rr;h=rg.uniform(.045,.090);t_=np.array([x+.006*math.cos(a),.05+h,z+.006*math.sin(a)]);tube(g,[(x,.048,z),(x+.003,.05+h*.6,z),t_],[.0014,.0011,.0007],'leaf' if 0 else 'bark',4,3);ball(g,t_,.0036,'ember',8,.7);k_='white' if i%3==0 else 'leafred'
    for j in range(7):b_=j*.8976;leaf(g,t_,(math.cos(b_),.35,math.sin(b_)),.0125,.0075,k_)
for i in range(7):ball(g,(rg.uniform(-.055,.055),rg.uniform(.15,.245),rg.uniform(-.055,.055)),.0026,'ember',6)
B=b'';bv=[];ac=[];ms=[]
def put(a,t):
    global B
    while len(B)%4:B+=b'\0'
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=len(a),target=t));B+=a;return len(bv)-1
tot=0
for n,g in K.items():
    P,N,U,I=g.out();P,N,U=[a.astype('<f4') for a in(P,N,U)];i=len(ac);tot+=len(I)//3
    ac+=[dict(bufferView=put(P.tobytes(),34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),dict(bufferView=put(N.tobytes(),34962),componentType=5126,count=len(P),type='VEC3'),dict(bufferView=put(U.tobytes(),34962),componentType=5126,count=len(P),type='VEC2'),dict(bufferView=put(I.astype('<u2').tobytes(),34963),componentType=5123,count=len(I),type='SCALAR')];ms.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=i,NORMAL=i+1,TEXCOORD_0=i+2),indices=i+3)]));print(n,len(I)//3,end='  ')
while len(B)%4:B+=b'\0'
h=json.dumps(dict(asset=dict(version='2.0',generator='cryptkit'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))]),separators=(',',':')).encode();h+=b' '*(-len(h)%4);open('out/cryptkit.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B),0x004E4942)+B);print('\ntotal',tot)
