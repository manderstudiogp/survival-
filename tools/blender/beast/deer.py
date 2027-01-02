"""The deer: head, ears and antlers from the owner's original, a sculpted body (deer_body.py), hooves. Two animals in one file: deer (stag) and doe. python3 deer.py <out>"""
from mk import *;from dshape import headshape
b=Beast('deer','cat_Stag');OUT=sys.argv[-1];b.HV=headshape(b.HV);H=b.HV;x,y,z=H.T
head=(z>.400+.95*np.clip(1.30-y,0,.2))&(y>1.05)|(y>1.37)&(z>.27)&(np.abs(x)>.085)|(y>1.43)&(z>.38);b.orig('head',head,21000,1.75)
Z=np.load('deer_body.npz');b.made('body',Z['v'],Z['f'],13500,1.);Z=np.load('deer_hoof.npz');b.made('hoof',Z['v'],Z['f'],2200,1.);b.join()
V=b.V;N=b.N;x,y,z=V.T;n=b.n;HD=b.PT==0;HF=b.PT==2;sg=np.sign(x);vc=b.near()
F_=dict(hip=(0,.9716,-.5831),sh=(0,.9716,.106),neck=(0,1.0667,.2642),head=(0,1.3352,.4455),ear=(.133,1.3851,.4122),earTip=(.2803,1.4671,.3465));F_={k:np.array(v) for k,v in F_.items()}
# antlers: what stands above the skull (walking up from the stumps)
ant=HD&(y>1.452)&(np.abs(x)>.045)&(z>.37)&~((np.abs(x)>.115)&(y<1.505)&(z<.44));ant=b.blur(ant.astype(float),1)>.5
b.bones(['pelvis','chest','neck','head','jaw','earL','earR','tail1']+[a+c+d for a in'fh' for c in'lr' for d in'ULF'])
b.give('jaw',HD*ss(.0,.022,np.interp(z,[.45,.55,.70,.80],[1.235,1.205,1.197,1.197])-y)*ss(.47,.60,z)*ss(.15,.10,np.abs(x)))
for s,e in((1,'earL'),(-1,'earR')):ab=(F_['earTip']-F_['ear']);a=F_['ear']*[s,1,1];ab=ab*[s,1,1];t=((V-a)@ab)/(ab@ab);b.give(e,HD*~ant*ss(-.10,.25,t)*(x*s>.10)*ss(.49,.455,z))
b.give('tail1',(~HD)*ss(-.735,-.785,z)*(y>.77)*ss(.09,.06,np.abs(x))*ss(1.07,1.02,y+.0*z))
for q,ky,ay in(('f',.4765,.15),('h',.4318,.15)):
    for s,sd in((1,'l'),(-1,'r')):
        m=(x*s>0)*((z>-.2) if q=='f' else (z<=-.2))*(~HD);b.give(q+sd+'F',m*ss(ay+.022,ay-.022,y));b.give(q+sd+'L',m*ss(ky+.05,ky-.05,y))
        up=ss(.82,.64,y)*ss(.02,.07,x*s)+(ss(1.02,.84,y)*ss(.06,.11,x*s)*ss(-.02,.07,z)*.5 if q=='f' else ss(1.0,.78,y)*ss(.045,.09,x*s)*ss(-.42,-.52,z)*.65);b.give(q+sd+'U',m*up)
d=(F_['head']-F_['neck']);a=((V-F_['neck'])@d)/(d@d);b.give('head',np.where(HD,ss(.62,.85,a),ss(.72,1.02,a)));b.give('neck',ss(-.35,.25,((V-F_['neck'])@unit(d))/.2)*ss(.10,.24,z+(y-1.0)*.6));b.give('chest',ss(-.28,.02,z));b.W[:,0]+=b.left
W1=b.blur(b.W,12);W2=b.blur(b.W,2);k=((~HD)*ss(.19,.27,y))[:,None];b.W=W1*k+W2*(1-k);fr=HD&(ant|(z>.52));j=b.BI['jaw'];jw=b.W[:,j].copy();b.W[fr]=0;b.W[fr,b.BI['head']]=1-jw[fr];b.W[fr,j]=jw[fr];b.W/=b.W.sum(1,keepdims=True)
b.say({q:int((b.W.argmax(1)==i).sum()) for q,i in b.BI.items()});w=b.w;o0=0*x
side=np.abs(N[:,0]);trunk=np.c_[o0,-.15-.5*side,o0-1];nk=np.c_[.05*sg,o0-1-.2*side,o0-.55];leg=np.c_[o0,o0-1,o0-.12];legh=np.c_[o0,o0-1,o0-.25]
dr=w('pelvis','chest')[:,None]*trunk+w('neck')[:,None]*nk+w('tail1')[:,None]*np.array([0,-.9,-.4])+sum(w(*['f'+c+e for c in'lr' for e in'ULF'])[:,None]*q for q in(leg,))+w(*['h'+c+e for c in'lr' for e in'ULF'])[:,None]*legh
dr+=w('head','jaw')[:,None]*np.c_[.25*sg*ss(0,.1,np.abs(x)),.12+.25*ss(1.30,1.42,y)-.3*ss(1.25,1.18,y),o0-1]
for s,e in((1,'earL'),(-1,'earR')):dr+=w(e)[:,None]*unit((F_['earTip']-F_['ear'])*[s,1,1])
dr=unit(b.blur(dr,10));dr=unit(dr-(dr*N).sum(1,keepdims=True)*N*.8)
up=ss(.1,.8,N[:,1]);ln=w('pelvis','chest')*(.013+.005*up+.010*ss(-.2,-.8,N[:,1])+.012*ss(-.66,-.80,z))+w('neck')*(.011+.016*ss(0,.7,N[:,2])*ss(1.16,1.0,y)+.006*ss(1.2,1.0,y))+w('tail1')*.036
for c in'lr':ln+=w('f'+c+'U')*.011+w('h'+c+'U')*(.012+.006*ss(-.5,-.7,z))+w('f'+c+'L','h'+c+'L')*.0055+w('f'+c+'F','h'+c+'F')*.006
ln+=w('head','jaw')*(.0055+.005*ss(.56,.46,z)+.004*ss(1.40,1.44,y))+w('earL','earR')*.008
eye=np.linalg.norm(np.c_[np.abs(x),y,z]-[.094,1.3175,.624],axis=1);nose=HD&(z>.74)&(vc.max(1)<80)
sk=ss(.034,.050,eye)*(1-np.clip(b.blur(ant.astype(float),1),0,1))*(1-ss(.25,.6,b.blur(nose.astype(float),2)))*(~HF);inear=HD&(w('earL','earR')>.4)&(N[:,2]>.1);sk=sk*(1-.35*inear)
ln=b.blur(ln,5)*sk;ln=np.where(HD&(z>.68),np.minimum(ln,.0045),ln);b.say('fur',np.percentile(ln,[5,50,95]).round(4))
# ---- coat
pos,mb=b.raster(np.c_[V,dr,N,w('neck'),w('tail1'),w('head','jaw'),w('earL','earR'),ant,inear,HF]);P=pos[mb];p=P[:,:3];dd=unit(P[:,3:6]);nn=unit(P[:,6:9]);wn,wt,wh,we,an,ie,hf=P[:,9:16].T;px,py,pz=p.T
s1,s2,s3=b.strands(p,dd,1.15);strand=.5*s1+.35*s2+.25*s3;big=noise(p*7+3);mid=noise(p*19+5);C=lambda r,g,b_:np.array([r,g,b_],float)
BR=C(126,92,62);DKB=C(84,61,43);WH=C(214,200,178);LG=C(124,86,54);HN=C(50,42,37);BONE=C(150,126,96);col=np.repeat(BR[None],len(p),0)
def mx(c,k):
    global col
    k=np.clip(k,0,1);col=col*(1-k[:,None])+c*k[:,None]
ax=np.abs(px);mx(DKB,.72*ss(.96,1.06,py+.02*big)*ss(.3,.9,nn[:,1])*(1-wh));mx(DKB,.55*wn*ss(-.1,-.7,nn[:,2])*ss(.3,-.1,wh-.3));mx(LG,.7*ss(.62,.40,py))
mx(WH,.92*ss(-.10,-.62,nn[:,1])*ss(.90,.84,py)*ss(.56,.64,py)*ss(.20,.12,pz)*(1-wt));mx(WH,.85*ss(.065,.030,ax)*ss(.35,.8,nn[:,2])*ss(1.08,1.14,py)*(1-wh)*ss(1.30,1.22,py));mx(WH,.55*ss(.055,.02,ax)*ss(.2,.7,nn[:,2])*ss(.80,.88,py)*ss(1.0,.9,py)*(pz>0))
mx(WH,.95*ss(.085,.050,ax+.012*mid)*ss(-.655,-.735,pz)*ss(.70,.78,py)*ss(1.0,.93,py)*(1-wt));mx(WH,.95*wt*ss(-.05,.35,nn[:,2]-.0*ax));mx(DKB*1.05,.7*wt*ss(.1,-.5,nn[:,2]))
mx(WH,.55*ss(.2,.8,-np.sign(px)*nn[:,0])*ss(.72,.55,py)*ss(.35,.5,py)*(ax>.05));mx(DKB,.45*ss(.34,.20,py)*ss(.16,.20,py+.02)*0)
col*=(1+.18*strand+.05*mid)[:,None];mx(HN*(1+.25*noise(p*[160,40,160]))[:,None],(hf>.5).astype(float)*1.);ALB=np.zeros((b.SZ,b.SZ,3),'f4');ALB[mb]=col.clip(5,240);NB=b.bump(mb,strand*.5+.4*s2,1.2)
b.bake(cage=.008,ray=.025)
# the original's head in our warm coat: its marks stay, the pink goes
m=b.mh;c=b.HC[m];q=pos[m];L=(c@np.array([.3,.59,.11]))[:,None];sat=np.clip((c.max(1)-c.min(1))/(c.max(1)+1),0,1)[:,None];light=ss(118,160,L);warm=L/118*C(134,97,66);warm=warm*(1-light)+L/165*C(214,198,174)*light;ank=(q[:,13]>.5)[:,None];dark=ss(70,42,L)
o=c*.25+warm*.75;o=o*(1-dark)+c*dark;o=np.where(ank,L/118*BONE*(1+.18*noise(q[:,:3]*[120,30,120]))[:,None],o);iek=np.clip(q[:,14:15],0,1);o=o*(1-.7*iek)+L/150*C(206,180,158)*.7*iek
a,b_,c_=b.strands(q[:,:3],unit(q[:,3:6]),1.3);o*=1+.16*(.6*a+.4*b_)[:,None]*(1-ank);k=ss(.52,.45,q[:,2])*ss(1.42,1.38,q[:,1]);ec=np.linalg.norm(np.c_[np.abs(q[:,0]),q[:,1:3]]-[.0950,1.3175,.624],axis=1);ek=ss(.034,.027,ec)[:,None];o=o*(1-ek)+ek*C(24,16,12);ALB[m]=o*1.04
ALB*=(.60+.40*b.ao)[...,None];NM=NB;NM[m]=b.HN[m];b.pictures(OUT,ALB,NM,mb|m)
# the doe: her antlers folded into the brow
ab={s:np.array([s*.082,1.437,.485]) for s in(1,-1)};kd=cKDTree(V)
def doe(Q):
    Q=Q.copy();k=ant[kd.query(Q)[1]]
    for s in(1,-1):Q[k&(Q[:,0]*s>0)]=ab[s]
    return Q
cal=np.zeros((n,3))
# the carved eyes sink back: real eyeballs sit in front of them
E0=np.array([.0752,1.3174,.6062]);R0=.0385;q=V*[1,1,1];sgn=np.where(x>0,1,-1)[:,None];d0=q-E0*np.c_[sgn,np.ones((n,2))];r0=np.linalg.norm(d0,axis=1);k=HD&(r0<R0+.006)&(r0>.02)&(ss(.036,.028,np.linalg.norm(np.c_[np.abs(x),y,z]-[.0955,1.3175,.624],axis=1))>.2)
V2=V.copy();V2[k]=E0*np.c_[sgn[k],np.ones((k.sum(),2))]+d0[k]/r0[k][:,None]*(R0-.009);b.lo.data.vertices.foreach_set('co',B(V2).astype('f4').ravel());b.lo.data.update();b.V=V2;b.say('eye points',int(k.sum()))
b.out(OUT,dr,ln,cal,dict(jaw=[0,1.235,.50],shut=0,eyes=[[.0745,1.3183,.6050],[-.0760,1.3165,.6075]],eyeR=.0385),variants=[('doe',doe,lambda Q:ant[kd.query(Q)[1]])])
