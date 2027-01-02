"""The bear: muzzle and paws from the owner's original, body and head sculpted (bear_body.py), long fur. python3 bear.py <out>"""
from mk import *
b=Beast('bear','cat_Bear');OUT=sys.argv[-1];H=b.HV;x,y,z=H.T
mz=(z>.632+.25*np.clip(np.abs(x)-.045,0,1))&(np.abs(x)<.078)&(y<.672-.25*np.clip(.69-z,0,1))&(y>.44);b.orig('muzzle',mz,9000,2.6)
b.orig('paw',(y<.095),7000,1.25);Z=np.load('bear_body.npz');b.made('body',Z['v'],Z['f'],20000,1.);b.join()
V=b.V;N=b.N;x,y,z=V.T;n=b.n;MZ=b.PT==0;PW=b.PT==1;BD=b.PT==2;sg=np.sign(x);vc=b.near();o0=0*x
b.bones(['pelvis','chest','neck','head','jaw','earL','earR','tail1']+[a+c+d for a in'fh' for c in'lr' for d in'ULF'])
ly=np.interp(z,[.58,.62,.66,.70,.716,.725],[.556,.549,.541,.527,.50,.40]);jw=ss(-.5,.5,(ly-y)/.006)*MZ+BD*ss(.560,.535,y)*ss(.575,.625,z)*ss(.085,.06,np.abs(x));b.give('jaw',jw)
for s,e in((1,'earL'),(-1,'earR')):b.give(e,BD*(x*s>.05)*ss(.795,.835,y)*ss(.43,.47,z))
b.give('tail1',BD*ss(-.745,-.785,z)*ss(.07,.04,np.abs(x))*(y>.56))
for q,ky in(('f',.2312),('h',.2312)):
    for s,sd in((1,'l'),(-1,'r')):
        m=(x*s>0)*((z>-.2) if q=='f' else (z<=-.2))*(~MZ);b.give(q+sd+'F',m*ss(.125,.07,y));b.give(q+sd+'L',m*ss(ky+.06,ky-.06,y))
        b.give(q+sd+'U',m*(ss(.47,.30,y)*ss(.02,.09,x*s)+(ss(.64,.44,y)*ss(.09,.17,x*s)*ss(-.05,.07,z)*.55 if q=='f' else ss(.62,.42,y)*ss(.07,.15,x*s)*ss(-.38,-.50,z)*.65)))
b.give('head',np.where(MZ,1,ss(.40,.52,z)));b.give('neck',ss(.20,.38,z));b.give('chest',ss(-.28,.06,z));b.W[:,0]+=b.left
W1=b.blur(b.W,12);W2=b.blur(b.W,2);k=(BD*ss(.10,.17,y)*ss(.52,.46,z))[:,None];b.W=W1*k+W2*(1-k);j=b.BI['jaw'];m=MZ;b.W[m]=0;b.W[m,b.BI['head']]=1-jw[m];b.W[m,j]=jw[m];b.W/=b.W.sum(1,keepdims=True);w=b.w
b.say({q:int((b.W.argmax(1)==i).sum()) for q,i in b.BI.items()})
side=np.abs(N[:,0]);trunk=np.c_[o0,-.25-.8*side,o0-1];nk=np.c_[.1*sg,-.55-.5*side-.5*ss(.3,.9,N[:,2]),o0-1];leg=np.c_[o0,o0-1,o0-.25]
dr=w('pelvis','chest')[:,None]*trunk+w('neck')[:,None]*nk+w('tail1')[:,None]*np.array([0,-1,-.4])+w(*[a+c+d for a in'fh' for c in'lr' for d in'UL'])[:,None]*leg+w(*[a+c+'F' for a in'fh' for c in'lr'])[:,None]*np.array([0,-.5,.9])
dr+=w('head','jaw')[:,None]*np.c_[.55*sg*ss(.0,.08,np.abs(x)),.35*ss(.69,.80,y)-.55*ss(.68,.58,y),o0-1]+w('earL','earR')[:,None]*np.c_[.35*sg,o0+1,o0-.15]
dr=unit(b.blur(dr,10));dr=unit(dr-(dr*N).sum(1,keepdims=True)*N*.8);up=ss(.1,.8,N[:,1])
ln=w('pelvis','chest')*(.048+.012*up+.016*ss(-.1,-.8,N[:,1])+.014*ss(.0,.10,z)*ss(.62,.78,y))+w('neck')*(.060)+w('tail1')*.05
for c in'lr':ln+=w('f'+c+'U','h'+c+'U')*(.036+.012*ss(.35,.55,y))+w('f'+c+'L','h'+c+'L')*(.030)+w('f'+c+'F','h'+c+'F')*.016
ln+=w('head','jaw')*(.010+.026*ss(.60,.48,z)+.012*ss(.09,.15,np.abs(x))*ss(.68,.60,z))+w('earL','earR')*.016
E0=np.array([.0560,.6830,.6560]);eye=np.linalg.norm(np.c_[np.abs(x),y,z]-[.0585,.683,.668],axis=1);sk=ss(.016,.036,eye)
nose=MZ&(z>.775)&(vc.max(1)<95);ins=MZ&((vc.max(1)<50)|(vc[:,0]-vc[:,2]>62)|((z>.60)&(y<np.interp(z,[.60,.65,.70,.76],[.60,.598,.575,.556]))&(y>np.interp(z,[.60,.66,.71],[.53,.515,.50]))))
bad=np.clip(b.blur((nose|ins).astype(float),2),0,1);sk*=1-ss(.2,.55,bad);claw=PW&((vc.max(1)<52)&(z>np.where(z>-.2,.24,-.42)));sk*=1-claw
ln=b.blur(ln,5)*sk;ln=np.where(MZ,np.minimum(ln,.005*sk),ln);ln=np.where(BD&(z>.62),np.minimum(ln,(.007+.02*ss(.69,.63,z)*0+.006*ss(.72,.75,y))*sk),ln);b.say('fur',np.percentile(ln,[5,50,95]).round(4))
pos,mb=b.raster(np.c_[V,dr,N,w('head','jaw'),w('earL','earR'),ln],[2]);P=pos[mb];p=P[:,:3];dd=unit(P[:,3:6]);nn=unit(P[:,6:9]);wh,we,lq=P[:,9:12].T;px,py,pz=p.T;ax=np.abs(px)
s1,s2,s3=b.strands(p,dd,.8);strand=.45*s1+.4*s2+.35*s3;big=noise(p*6+3);mid=noise(p*16+5);C=lambda r,g,b_:np.array([r,g,b_],float)
DK=C(66,45,31);BR=C(108,74,47);GO=C(168,126,80);FC=C(140,104,70);LD=C(52,37,27);col=np.repeat(BR[None],len(p),0)
def mx(c,k):
    global col
    k=np.clip(k,0,1);col=col*(1-k[:,None])+c*k[:,None]
mx(DK,.8*ss(.55,.36,py+.03*big));mx(LD,.85*ss(.34,.16,py+.02*big));mx(DK,.5*ss(-.1,-.7,nn[:,1]))
mx(GO,.62*ss(.66,.84,py+.03*big)*(1-wh)*ss(-.6,.15,pz));mx(GO,.35*ss(.70,.82,py)*(1-wh));mx(FC,.75*wh*ss(.52,.62,pz));mx(GO*.95,.45*wh*ss(.75,.84,py));mx(DK,.55*we*ss(.0,.6,nn[:,2]))
ed=np.linalg.norm(np.c_[ax,py,pz]-[.0585,.683,.668],axis=1);mx(C(40,28,21),.9*ss(.040,.018,ed));mx(C(52,37,27),.5*ss(.30,.05,ax*1.0)*ss(.09,.03,ed)*.6)
col*=(1+.24*strand+.10*mid)[:,None];tp=ss(.3,.8,s1*.4+s2*.5+s3*.4)*ss(.5,.7,py)*(1-wh);col=col*(1+.5*tp[:,None]);ALB=np.zeros((b.SZ,b.SZ,3),'f4');ALB[mb]=col.clip(4,240);NB=b.bump(mb,strand*.5+.4*s2,1.5)
b.bake(cage=.008,ray=.025);m=b.mh;c=b.HC[m];ppos,_=b.raster(np.c_[V,N,PW]);q=ppos[m];pw=(q[:,6]>.5)[:,None];L=(c@np.array([.3,.59,.11]))[:,None];o=c*C(1.20,1.0,.82)
fk=ss(.672,.640,q[:,2])*(1-pw[:,0])*ss(.56,.60,q[:,1]);o=o*(1-fk[:,None]*.75)+FC*.75*fk[:,None]*(L/130).clip(.5,1.2);po=(L/95).clip(.35,1.6)*LD*1.15;dk=ss(60,35,L);o=np.where(pw,po*(1-dk)+C(26,22,20)*dk,o);ALB[m]=o
ALB*=(.62+.38*b.ao)[...,None];NM=NB;NM[m]=b.HN[m];b.pictures(OUT,ALB,NM,mb|m)
cal=np.zeros((n,3));teeth=MZ&(jw<.5)&(z>.64)&(y<np.interp(z,[.64,.70,.74,.78],[.585,.560,.548,.545]))&(z<.775);cal[teeth,1]=.016;lip=MZ&(jw<.5)&~teeth&(z>.63);cal[:,1]-=.006*lip*ss(.60,.56,y)
b.out(OUT,dr,ln,cal,dict(jaw=[0,.600,.560],shut=.40,eyes=[[.0560,.6830,.6550],[-.0560,.6830,.6550]],eyeR=.0190),sizes=(13000,2800),FUR=.10)
