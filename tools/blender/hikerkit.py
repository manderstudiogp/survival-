"""The hikers (Dec 27 g): three heads (with hands), four sets of clothes with their hats, three packs. All in the owner's hiker frame (T-pose, 1.70 m, y up, he looks along +z), so any head goes with any clothes;
index.html joins head + hat + clothes and KIT.reskin puts them on the rig. python3 tools/blender/hikerkit.py [prev]"""
import os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'housekit.py')).read()
exec(_src[:_src.index("P=[];F=[]")]);R.seed(77);sin,cos,pi=math.sin,math.cos,math.pi
P=[];F=[];C=[];S=[];PIECES=[];NOW={}   # S: 0 plain, 1 plaid, 2 knit, 3 quilt sheen
def piece(n):
    global P,F,C,S
    P=[];F=[];C=[];S=[];PIECES.append(dict(name=n,P=P,F=F,C=C,S=S))
def face(ix,col,m=0):F.append(tuple(ix));C.append(col);S.append(m)
def add(ps):
    o=len(P);P.extend(tuple(p) for p in ps);return list(range(o,o+len(ps)))
def loft(rs,col,m=0,cap=(1,1),close=True,skip=None):   # rings of points; col: a colour or f(ring, side)
    I=[add(r) for r in rs];n=len(rs[0])
    for i in range(len(rs)-1):
        for j in range(n if close else n-1):
            if skip and skip(i,j):continue
            k=(j+1)%n;q=(I[i][j],I[i][k],I[i+1][k],I[i+1][j]);face(q,col(i,j) if callable(col) else col,m)
    if cap[0]:face(I[0][::-1],col(0,0) if callable(col) else col,m)
    if cap[1]:face(I[-1],col(len(rs)-2,0) if callable(col) else col,m)
    return I
def sq(a,p):c=cos(a);return math.copysign(abs(c)**(2/p),c)
def ringy(y,rx,rz,cx=0,cz=0,n=14,p=2.4,ph=0):return [(cx+rx*sq(j/n*math.tau+ph,p),y,cz+rz*sq(j/n*math.tau+ph-pi/2,p)) for j in range(n)]
def ringx(x,ry,rz,cy=1.12,cz=0,n=10,p=2.3):return [(x,cy+ry*sq(j/n*math.tau,p),cz+rz*sq(j/n*math.tau-pi/2,p)) for j in range(n)]
def mir(f):   # both sides
    for s in(1,-1):f(s)
def ell(c,r,col,n=8,k=5,rot=None,m=0):
    M=rot or Matrix.Identity(3);rs=[]
    for i in range(k+1):t=pi*(i+.0)/k;t=min(max(t,.12),pi-.12);rs.append([tuple(V3(c)+M@V3((r[0]*sin(t)*cos(j/n*math.tau),-r[1]*cos(t),r[2]*sin(t)*sin(j/n*math.tau)))) for j in range(n)])
    loft(rs,col,m)
def tube(ps,rr,col,n=6,m=0,flat=1.,cap=(1,1)):
    ps=[V3(p) for p in ps];rr=rr if isinstance(rr,(list,tuple)) else [rr]*len(ps);rs=[];up=None
    for i,p in enumerate(ps):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if up is None:up=V3((0,1,0)) if abs(d.y)<.8 else V3((0,0,1))
        s=d.cross(up).normalized();up=s.cross(d).normalized();rs.append([tuple(p+s*cos(j/n*math.tau)*rr[i]+up*sin(j/n*math.tau)*rr[i]*flat) for j in range(n)])
    loft(rs,col,m,cap)
def curve(ps,k=4):
    q=[V3(p) for p in ps];q=[q[0]*2-q[1]]+q+[q[-1]*2-q[-2]];o=[]
    for i in range(1,len(q)-2):
        for t in range(k):t/=k;a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[q[-2]]
def lin(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
def box(c,s,col,rot=None,m=0,bev=.22,n=8):   # soft block: two rounded ends
    M=rot or Matrix.Identity(3);f=lambda h,k:[tuple(V3(c)+M@V3((s[0]/2*k*sq(j/n*math.tau+pi/n,6),h,s[2]/2*k*sq(j/n*math.tau+pi/n-pi/2,6)))) for j in range(n)];h=s[1]/2;loft([f(-h,1-bev),f(-h*(1-bev),1),f(h*(1-bev),1),f(h,1-bev)],col,m)
rx=lambda a:Matrix.Rotation(a,3,'X');ry=lambda a:Matrix.Rotation(a,3,'Y');rz=lambda a:Matrix.Rotation(a,3,'Z')
sh=lambda c,k:tuple(v*k for v in c)
# ---------------------------------------------------------------- heads
HD=[(1.205,.060,.056,.030),(1.225,.092,.084,.034),(1.255,.124,.116,.024),(1.30,.146,.138,.012),(1.35,.156,.147,.004),(1.40,.161,.152,0),(1.45,.163,.156,-.002),(1.50,.160,.156,-.004),(1.55,.147,.146,-.007),(1.59,.118,.118,-.010),(1.62,.070,.070,-.012)]
def hr(y,o=0.):   # head outline at height y
    for a,b in zip(HD,HD[1:]):
        if y<=b[0]:break
    t=max(0,min(1,(y-a[0])/(b[0]-a[0])));t=t*t*(3-2*t)*.35+t*.65;return [a[i]+(b[i]-a[i])*t for i in(1,2,3)]
def hp(a,y,o=0.):
    r=hr(y);return ((r[0]+o)*sq(a-pi/2,2.35)*-1,y,r[2]+(r[1]+o)*sq(a,2.35))   # a=0: his nose, + to his left
def rh(y,a,b,cz=-.012,n=20,p=2.1):   # hat ring, points in the same order as hp
    return [(-a*sq(j/n*math.tau-pi-pi/2,p),y,cz+b*sq(j/n*math.tau-pi,p)) for j in range(n)]
def shell(y0,y1,o,keep,col,n=36,k=16,m=0):   # hair and beard: patches that stand off the head, with an edge down to the skin
    g={};ys=lin(y0,y1,k+1);cen=lambda i,j:((j+.5)/n*math.tau-pi,(ys[i]+ys[i+1])/2);on=lambda i,j:0<=i<k and bool(keep(*cen(i,j%n)))
    def v(i,j,h):
        j%=n;q=(i,j,h)
        if q not in g:a=j/n*math.tau-pi;g[q]=add([hp(a,ys[i],(o(a,ys[i]) if callable(o) else o) if h else -.004)])[0]
        return g[q]
    for i in range(k):
        for j in range(n):
            if not on(i,j):continue
            c=sh(col,R.uniform(.93,1.06));face((v(i,j,1),v(i,j+1,1),v(i+1,j+1,1),v(i+1,j,1)),c,m)
            for di,dj,a,b in((-1,0,(i,j),(i,j+1)),(1,0,(i+1,j+1),(i+1,j)),(0,-1,(i+1,j),(i,j)),(0,1,(i,j+1),(i+1,j+1))):
                if not on(i+di,j+dj):face((v(*b,1),v(*a,1),v(*a,0),v(*b,0)),sh(c,.86),m)
def head(name,skin,hair,kind):
    piece(name);W=(.84,.84,.80);IR={'a':(.10,.055,.03),'b':(.05,.14,.10),'c':(.06,.035,.02)}[kind]
    n=18;loft([[hp(j/n*math.tau-pi,y) for j in range(n)] for y in(1.205,1.228,1.255,1.285,1.32,1.36,1.40,1.44,1.48,1.52,1.56,1.595,1.62)],skin);tube([(0,1.12,-.012),(0,1.18,-.006),(0,1.25,.004)],[.068,.060,.062],sh(skin,.93),10)
    fz=lambda x,y:hp(math.atan2(x,.150),y)[2]
    def eye(s):
        x=s*.0605;y=1.418;z=fz(x,y);t=ry(s*.30);ell((x,y,z-.004),(.0265,.0285,.013),W,12,6,t);ell((x-s*.002,y-.001,z+.0045),(.0165,.0195,.0075),IR,10,5,t);ell((x-s*.0015,y-.001,z+.0085),(.0085,.0105,.0055),(.012,.010,.010),8,4,t);ell((x-s*.0015+.006,y+.008,z+.0125),(.0042,.0046,.0028),(1.,1.,1.),6,4,t)
        tube([tuple(V3((x,y,z))+t@V3((q*.0290,.0165+.0125*(1-q*q)+(-.004 if q*s>.5 else 0),.0060+.004*(1-q*q)))) for q in(-1,-.5,0,.5,1)],[.004,.0072,.0080,.0072,.004],sh(skin,.80) if kind!='b' else (.05,.03,.025),6)
        tube([tuple(V3((x,y,z))+t@V3((q*.024,-.0205-.0075*(1-q*q),.0045+.003*(1-q*q)))) for q in(-1,0,1)],[.002,.0040,.002],sh(skin,.90),5)
        b=[tuple(V3((x,y,z))+t@V3((q*.034,.046+.010*(1-q*q)-(.006 if q*s>0 else -.001)*abs(q),.010-.003*abs(q)))) for q in(-1,-.5,0,.5,1)];w=.0100 if kind!='b' else .0062;tube(b,[w*.55,w,w*1.05,w*.9,w*.35],sh(hair,.72),6,flat=.75)
        # ear
        e=(s*.166,1.402,-.012);ell(e,(.018,.036,.024),skin,9,6,ry(s*.35)@rx(-.12));ell((e[0]+s*.010,e[1]+.002,e[2]+.004),(.0105,.021,.0125),sh(skin,.78),7,5,ry(s*.35))
        ell((s*.090,1.364,fz(s*.090,1.364)-.0145),(.032,.024,.017),(skin[0]*1.02,skin[1]*.90,skin[2]*.87),12,6,ry(s*.62))
    mir(eye)
    # nose: bridge, tip, wings
    l=1. if kind!='b' else .80;z=fz(0,1.41);loft([[(q[0]*w_,y_+q[1],z_+q[2]*w_*1.05) for q in((-1,0,-1.0),(-.72,0,.25),(0,0,.80),(.72,0,.25),(1,0,-1.0))] for y_,w_,z_ in((1.432,.011*l,z-.004),(1.402,.0145*l,z+.004),(1.378,.0215*l,z+.0135*l),(1.362,.0235*l,z+.0165*l),(1.351,.016*l,z+.006*l))],lambda i,j:sh(skin,1.02 if i<2 else .97),cap=(1,1))
    mir(lambda s:ell((s*.0195*l,1.361,z+.0065),(.0105*l,.0095,.0115),sh(skin,.96),7,5))
    # mouth
    my=1.313;mz=fz(0,my)
    if kind=='b':tube([(-.030,my+.004,mz-.004),(-.014,my-.001,mz+.0035),(0,my+.0005,mz+.0045),(.014,my-.001,mz+.0035),(.030,my+.004,mz-.004)],[.0022,.0052,.0050,.0052,.0022],(.50,.17,.14),6);tube([(-.018,my-.008,mz+.001),(0,my-.0105,mz+.0035),(.018,my-.008,mz+.001)],[.003,.0062,.003],(.56,.20,.17),6)
    else:tube([(-.034,my+.007,mz-.005),(-.016,my+.0005,mz+.002),(0,my,mz+.003),(.016,my+.0005,mz+.002),(.034,my+.007,mz-.005)],[.0018,.0040,.0042,.0040,.0018],(.20,.07,.06),6);tube([(-.018,my-.009,mz+.000),(0,my-.012,mz+.003),(.018,my-.009,mz+.000)],[.0025,.0060,.0025],(skin[0]*.92,skin[1]*.74,skin[2]*.70),6)
    A=abs
    if kind=='a':   # full beard, moustache, short hair
        shell(1.205,1.402,lambda a,y:.010+.020*max(0,1-A(a)/1.1)*max(0,(1.36-y)/.13)+.008*sin(a*9)*max(0,(1.32-y)/.1),lambda a,y:A(a)<1.72 and y<1.338+.085*max(0,min(1,(A(a)-.55)/.75))**1.6 and not(A(a)<.24 and 1.296<y<1.330),hair,60,20)
        mir(lambda s:tube([(s*.002,1.337,mz+.016),(s*.020,1.336,mz+.016),(s*.040,1.324,mz+.006),(s*.056,1.306,mz-.008)],[.0085,.0125,.0110,.004],sh(hair,1.06),7))
        shell(1.26,1.498,.012,lambda a,y:A(a)>1.86 or(A(a)>1.30 and y>1.44),sh(hair,.92))
    elif kind=='b':   # auburn, side fringe, braid
        shell(1.235,1.500,lambda a,y:(.017+.006*sin(a*11))*min(1,max(.45,(1.51-y)/.05)),lambda a,y:A(a)>1.93 or(A(a)>.95 and y>1.450) or(a<.45 and y>1.468+.03*max(0,a+.35)),hair)
        mir(lambda s:tube([(s*.148,1.475,.058),(s*.166,1.42,.050),(s*.163,1.35,.044),(s*.150,1.285,.052)],[.010,.016,.013,.003],hair,6))
        for i in range(7):y=1.335-i*.036;w=.038-.0028*i;zz=-.172-.010*sin(i*.55)-.004*i;mir(lambda s:ell((s*.014,y-(.010 if s>0 else 0),zz),(w*.72,.029,w*.72),sh(hair,1.05 if s>0 else .93),7,5,rz(-s*.5)))
        ell((0,1.092,-.206),(.020,.014,.020),(.16,.42,.44),8,4);ell((0,1.062,-.206),(.017,.030,.015),hair,7,5)
    else:   # dark curls and round glasses
        for i in range(74):
            a=-pi+(i*2.399)%math.tau;y=1.30+((i*.618)%1)*.165
            if not(A(a)>1.78 or(A(a)>1.18 and y>1.43)):continue
            q=hp(a,y,.012-.022*max(0,(y-1.42)/.045));r=u(.026,.032);ell(q,(r,r,r),sh(hair,u(.85,1.15)),6,4)
        G_=(.045,.040,.038)
        mir(lambda s:(tube([tuple(V3((s*.0605,1.415,fz(.0605,1.418)+.017))+ry(s*.22)@V3((cos(t)*.0375,sin(t)*.0375,0))) for t in lin(0,math.tau,15)],.0040,G_,5),tube([(s*.098,1.424,fz(.0605,1.418)+.004),(s*.158,1.424,.045),(s*.170,1.416,-.010)],.0035,G_,5)));tube([(-.024,1.421,z+.013),(0,1.426,z+.017),(.024,1.421,z+.013)],.0038,G_,5)
    # forearms and hands: relaxed, thumb forward, palm down
    def hand(s):
        X=lambda x:s*x;loft([ringx(X(x),ry_,rz_,1.120-.004*(x>.7),.006,10) for x,ry_,rz_ in((.44,.040,.041),(.56,.039,.041),(.66,.032,.034),(.722,.026,.032),(.742,.0265,.038))],skin,cap=(1,0));loft([ringx(X(x),a,b,1.115,c,10,2.7) for x,a,b,c in((.742,.0265,.038,.006),(.765,.0265,.046,.008),(.800,.0245,.049,.006),(.822,.0205,.046,.003))],skin,cap=(0,1))
        for i,(z0,l,r) in enumerate(((.0385,.082,.0118),(.0145,.092,.0122),(-.0095,.086,.0116),(-.0325,.068,.0104))):tube([(X(.808),1.116,z0),(X(.820+l*.42),1.115,z0*1.06),(X(.820+l*.78),1.106,z0*1.06),(X(.820+l),1.095,z0*1.04)],[r*1.04,r*1.06,r*.98,r*.66],skin,7)
        tube([(X(.752),1.108,.036),(X(.778),1.100,.064),(X(.806),1.094,.082),(X(.830),1.090,.088)],[.0155,.0150,.0128,.0080],skin,7)
        for z0,x0 in((.0385,.900),(.0145,.910),(-.0095,.904),(-.0325,.886)):ell((X(x0-.012),1.1085,z0*1.05),(.008,.0035,.0070),(skin[0]*1.10,skin[1]*1.06,skin[2]*1.05),6,4,rz(-s*.42))
    mir(hand)
SK=[(.72,.43,.28),(.78,.50,.36),(.33,.175,.10)]
def heads():head('head_0',SK[0],(.155,.080,.040),'a');head('head_1',SK[1],(.36,.115,.045),'b');head('head_2',SK[2],(.030,.021,.018),'c')
# ---------------------------------------------------------------- clothes
def torso(rs,col,m=0,n=18,p=2.7,cap=(1,1),skip=None):return loft([ringy(y,a,b,0,c,n,p) for y,a,b,c in rs],col,m,cap,skip=skip)
def sleeve(s,rs,col,m=0,n=12):   # x, ry, rz, centre y
    loft([ringx(s*x,a,b,cy,-.004,n) for x,a,b,cy in rs],col,m)
def legs(col,rs,m=0,n=12,pel=((.60,.150,.112),(.655,.196,.140),(.72,.194,.142),(.80,.184,.134))):
    loft([ringy(y,a,b,0,-.012,18,2.7) for y,a,b in pel],col,m)
    mir(lambda s:loft([ringy(y,a,b,s*x,z,n,2.5) for y,a,b,x,z in rs],col,m))
def boots(col,sole,shaft=.235,r=.066,lace=None,trim=None):
    def one(s):
        x=s*.098;loft([ringy(y,a,b,x,z,12,2.5) for y,a,b,z in((.055,.066,.082,-.004),(.105,.064,.076,-.012),(.150,r*.98,.066,-.018),(shaft,r*1.08,.070,-.020),(shaft+.012,r*1.0,.064,-.020))],col)
        F_=((-.085,.040,.050,.052),(-.070,.056,.056,.062),(-.02,.060,.062,.075),(.04,.058,.060,.074),(.09,.064,.050,.062),(.135,.066,.043,.052),(.172,.054,.034,.038),(.190,.030,.024,.018));loft([[(x+q[1]*sq(j/12*math.tau,2.6),.030+max(-.012,q[3]*sq(j/12*math.tau-pi/2,2.6))+.012,q[0]) for j in range(12)] for q in F_],lambda i,j:sh(col,.80) if i>4 else col)
        loft([[(x+q[1]*1.10*sq(j/14*math.tau,2.6)*k,y,.052+(.146+.004)*sq(j/14*math.tau-pi/2,2.4)*k) for j in range(14)] for y,k,q in((0,.97,F_[1]),(.012,1.06,F_[3]),(.032,1.06,F_[3]),(.038,1.0,F_[3]))],sole)
        for i in range(4):z_=.108-i*.030 if i<3 else .050;y_=[.086,.103,.124,.158][i];
        if lace:
            for i in range(5):t=i/4;z_=.100-.052*t;y_=.088+.108*t;tube([(x-.030,y_-.002,z_-.010),(x,y_+.006,z_+.004),(x+.030,y_+(.010 if i%2 else -.002),z_-.010)],.0048,lace,5)
        if trim:loft([ringy(y,a,b,x,-.020,14,2.3) for y,a,b in((shaft-.018,r*1.18,.076),(shaft+.006,r*1.32,.086),(shaft+.028,r*1.18,.076))],trim,2)
    mir(one)
def strip(ps,w,col,th=.006,m=0):   # flat band along points
    tube(ps,[w]*len(ps),col,6,m,flat=th/w)
def pocket(c,s,col,rot=None,btn=None):
    box(c,s,col,rot,bev=.25);M=rot or Matrix.Identity(3);q=V3(c)+M@V3((0,s[1]*.34,s[2]*.35));box(tuple(q),(s[0]*1.08,s[1]*.34,s[2]*.8),sh(col,1.08),rot,bev=.25)
    if btn:ell(tuple(V3(c)+M@V3((0,s[1]*.24,s[2]*.92))),(.007,.007,.004),btn,6,4,rot)
TR=((.64,.094,.100,.100,-.012),(.56,.090,.096,.103,-.010),(.46,.082,.088,.102,-.006),(.37,.077,.080,.100,-.002),(.345,.080,.083,.100,-.004),(.27,.073,.075,.099,-.012),(.215,.078,.080,.098,-.018),(.20,.070,.072,.098,-.018))
TB=TR[:3]+((.38,.076,.079,.100,-.004),(.31,.070,.070,.099,-.012),(.25,.056,.056,.098,-.018),(.20,.054,.054,.098,-.018))
def trail():   # flannel over a cream tee, rolled sleeves, braces, canvas trousers
    piece('body_0');FL=(.055,.215,.215);CR_=(.70,.62,.47);TN=(.235,.165,.095);BR=(.225,.115,.055)
    legs(TN,TR);mir(lambda s:pocket((s*.192,.50,-.010),(.030,.12,.10),sh(TN,.94),None,BR));mir(lambda s:loft([ringy(y,a,b,s*.098,-.018,12,2.5) for y,a,b in((.205,.076,.078),(.225,.084,.086),(.262,.083,.085),(.268,.074,.076))],sh(TN,1.22)))
    torso(((.76,.178,.130,-.012),(.90,.176,.128,-.013),(1.02,.180,.126,-.014),(1.12,.176,.116,-.014),(1.17,.120,.090,-.010),(1.20,.072,.066,-.004)),CR_)
    op=lambda i,j:abs(((j+.5)/22*math.tau-pi/2+pi)%math.tau-pi)<(.30 if i<5 else .55)
    torso(((.690,.206,.155,-.012),(.70,.210,.159,-.012),(.80,.206,.153,-.013),(.90,.202,.148,-.014),(1.00,.205,.146,-.015),(1.08,.206,.140,-.016),(1.135,.190,.126,-.016),(1.180,.135,.100,-.014),(1.205,.092,.080,-.010)),FL,1,22,cap=(0,0),skip=op)
    torso(((.700,.200,.149,-.012),(.80,.196,.143,-.013),(.90,.192,.138,-.014),(1.00,.195,.136,-.015),(1.08,.196,.130,-.016),(1.135,.180,.116,-.016)),sh(FL,.5),0,22,cap=(0,0),skip=op)
    mir(lambda s:sleeve(s,((.150,.064,.076,1.108),(.20,.068,.078,1.112),(.30,.062,.066,1.118),(.40,.060,.062,1.120),(.455,.056,.058,1.120)),FL,1));mir(lambda s:sleeve(s,((.445,.058,.060,1.12),(.45,.068,.070,1.12),(.475,.071,.073,1.12),(.505,.068,.070,1.12),(.51,.054,.056,1.12)),sh(FL,1.35)))
    mir(lambda s:loft([[(s*(.030+q*.070),1.195-.004*q-d,.082-.055*q+d*.35+k) for q in(0,.5,1)]+[(s*(.030+q*.070),1.195-.004*q-d-.006,.074-.055*q+d*.35+k) for q in(1,.5,0)] for d,k in((-.012,-.022),(.012,.018),(.060,.030))],sh(FL,1.15),1))
    loft([ringy(y,a,b,0,-.016,18) for y,a,b in((1.185,.100,.088),(1.215,.090,.080),(1.222,.080,.070))],sh(FL,1.15),1,cap=(0,0))
    strip([(-.180,.79,.045),(-.10,.79,.128),(0,.79,.1335),(.10,.79,.128),(.180,.79,.045)],.018,BR,.012);box((0,.79,.138),(.040,.034,.012),(.42,.32,.13));mir(lambda s:pocket((s*.108,1.02,.128),(.074,.078,.016),sh(FL,1.2),ry(s*.30),CR_))
    boots((.225,.115,.055),(.045,.035,.030),.21,.064,(.62,.50,.28));mir(lambda s:loft([ringy(y,a,b,s*.098,-.019,12,2.4) for y,a,b in((.185,.074,.076),(.222,.077,.079),(.230,.068,.070))],(.50,.075,.045),2))
    piece('hat_0');CP=(.175,.215,.095);loft([[hp(j/20*math.tau-pi,y,o) for j in range(20)] for y,o in((1.488,.012),(1.492,.022),(1.53,.024),(1.565,.024),(1.60,.022))]+[rh(1.636,.075,.075),rh(1.655,.022,.022)],lambda i,j:sh(CP,1.0 if (j//5)%2 else 1.10),cap=(0,1));ell((0,1.657,-.012),(.012,.008,.012),sh(CP,.7),7,4)
    bl=lambda t,r,y:(sin(t)*(.158+.0*r)*(1-.10*r),y-.020*r+.024*sin(t)**2*-1+.012,.118+cos(t)*(.052+.105*r));loft([[bl(t,r,1.497+d) for t in lin(-1.42,1.42,13)] for r,d in((0,0),(.5,.003),(1,0),(1,-.009),(.5,-.007),(0,-.010))],lambda i,j:sh(CP,.72 if i>2 else .84),cap=(0,0),close=False)
    box((0,1.548,.170),(.078,.056,.012),(.66,.55,.36),rx(-.10));q=.1775;face(add([(-.030,1.531,q),(.030,1.531,q),(.008,1.566,q-.003),(-.006,1.556,q-.002)]),(.10,.17,.16));face(add([(-.008,1.558,q+.0012),(.010,1.558,q+.0012),(.004,1.5665,q-.0010)]),(.92,.90,.82))
def winter():   # quilted parka, fur, scarf, mittens
    piece('body_1');PK=(.34,.105,.040);FR=(.60,.50,.37);PT=(.085,.095,.115);SC=(.62,.36,.08)
    legs(PT,tuple((y,a*1.10,b*1.08,x,z) for y,a,b,x,z in TB));rs=[];ys=lin(.635,1.135,7)
    for i in range(6):
        for t,o in((.0,0),(.18,.014),(.5,.021),(.82,.014)):y=ys[i]+(ys[i+1]-ys[i])*t;w=.204-.006*max(0,(y-1.0)/.13);rs.append((y,w+o,.150+o-.012*max(0,(y-.95)/.18),-.012))
    rs+=[(1.135,.196,.132,-.014),(1.165,.176,.126,-.014),(1.195,.120,.100,-.012)];torso(rs,PK,3,20,2.6)
    def sl(s):
        q=[];xs=[.150,.245,.345,.445,.545,.64]
        for a,b in zip(xs,xs[1:]):
            for t,o in((0,0),(.2,.009),(.5,.013),(.8,.009)):q.append((a+(b-a)*t,.064+o,.070+o,1.110+min(.008,(a-.15)*.05)))
        sleeve(s,q+[(.645,.060,.062,1.118)],PK,3);sleeve(s,((.640,.060,.062,1.118),(.646,.076,.078,1.118),(.672,.080,.082,1.118),(.695,.074,.076,1.118),(.70,.056,.058,1.118)),FR,2)
        MT_=(.105,.150,.165);loft([ringx(s*x,a,b,1.114,c,12,2.5) for x,a,b,c in((.685,.046,.050,.002),(.730,.044,.052,.004),(.770,.044,.064,.006),(.830,.042,.066,.003),(.885,.036,.058,0),(.918,.024,.040,0),(.928,.010,.018,0))],MT_,2);tube([(s*.752,1.106,.044),(s*.782,1.096,.080),(s*.816,1.090,.100),(s*.838,1.088,.104)],[.026,.027,.024,.012],MT_,8,2)
    mir(sl);strip([(0,.64,.166),(0,.80,.1665),(0,.95,.160),(0,1.10,.142)],.015,sh(PK,.62),.012);[ell((.018,y,.170-(.016 if y>1 else 0)),(.008,.010,.006),(.62,.50,.28),7,4) for y in(.70,.80,.90,1.0,1.08)]
    mir(lambda s:pocket((s*.125,.755,.148),(.095,.100,.026),sh(PK,.88),ry(s*.42),FR))
    # hood lying on the back, fur edge round the neck
    ell((0,1.165,-.150),(.150,.080,.070),sh(PK,.92),12,7,rx(.35),3);tube([(sin(t)*.150,1.195+.020*cos(t)*-1+.012,-.020+cos(t)*.128) for t in lin(-2.95,2.95,25)],[.030+.006*sin(i*2.3) for i in range(25)],FR,8,2)
    loft([ringy(y,a,b,0,c,16,2.2) for y,a,b,c in((1.172,.100,.094,.004),(1.185,.122,.114,.006),(1.215,.126,.118,.008),(1.240,.112,.106,.010),(1.246,.098,.092,.010))],lambda i,j:SC if (j//2)%2 else sh(SC,.80),2);loft([[(.062+x,y,.150+z-.02*(y<1.0)) for x,z in((-.034,0),(0,.014),(.034,0),(.034,-.014),(0,-.006),(-.034,-.014))] for y in(1.205,1.15,1.05,.96,.93)],lambda i,j:(.12,.17,.18) if i==2 else SC,2)
    boots((.17,.10,.062),(.045,.040,.038),.275,.076,None,FR)
    piece('hat_1');BN=(.115,.165,.185);loft([[hp(j/28*math.tau-pi,y,o) for j in range(28)] for y,o in((1.462,.010),(1.462,.026),(1.476,.031),(1.505,.031),(1.519,.026),(1.522,.018),(1.56,.020),(1.60,.022))]+[rh(1.640,.084,.084,n=28),rh(1.668,.036,.036,n=28)],lambda i,j:(SC if i in(1,2,3) else(.66,.60,.48) if i==5 else BN),2,cap=(0,1))
    for i in range(26):t=i*2.399;h=1-2*(i+.5)/26;q=math.sqrt(1-h*h);ell((q*cos(t)*.026,1.692+h*.026,-.012+q*sin(t)*.026),(.017,.017,.017),sh((.66,.60,.48),u(.86,1.08)),6,4)
def rain():   # long yellow coat, sou'wester, rubber boots
    piece('body_2');YL=(.72,.42,.045);GN=(.075,.185,.135);JN=(.095,.125,.165);legs(JN,TB)
    torso(((.470,.238,.200,-.010),(.478,.248,.210,-.010),(.56,.232,.190,-.011),(.66,.216,.170,-.012),(.78,.205,.158,-.013),(.90,.204,.153,-.014),(1.02,.208,.150,-.015),(1.10,.206,.142,-.016),(1.150,.182,.126,-.016),(1.190,.120,.098,-.013)),YL,0,20,2.5,cap=(0,1));torso(((.476,.236,.198,-.010),(.60,.214,.168,-.011),(.75,.196,.148,-.012)),sh(YL,.45),0,20,2.5,cap=(0,1))
    mir(lambda s:sleeve(s,((.150,.068,.078,1.108),(.21,.074,.082,1.110),(.32,.070,.076,1.114),(.45,.069,.073,1.117),(.58,.070,.073,1.118),(.655,.074,.077,1.118),(.660,.060,.062,1.118)),YL));mir(lambda s:strip([(s*.640,1.118+cos(t)*.0745,-.004+sin(t)*.0775) for t in lin(0,math.tau,13)],.014,sh(YL,.80),.008))
    loft([[(x,y,z+k) for x,k in((-.030,.002),(0,.007),(.030,.002),(.030,-.010),(-.030,-.010))] for y,z in((.485,.205),(.60,.176),(.72,.155),(.85,.144),(1.0,.139),(1.10,.127),(1.16,.108))],sh(YL,.88))
    for y,z in((.70,.166),(.82,.154),(.94,.149),(1.06,.139)):tube([(-.030,y,z),(.030,y,z)],[.0090,.0090],(.24,.14,.07),7);tube([(-.046,y+.005,z-.006),(-.020,y+.006,z+.006),(.024,y+.006,z+.006),(.040,y,z-.004)],.0038,(.55,.44,.26),5)
    mir(lambda s:pocket((s*.128,.690,.150),(.110,.115,.026),sh(YL,.90),ry(s*.44)@rx(-.10)))
    loft([ringy(y,a,b,0,c,18,2.3) for y,a,b,c in((1.170,.128,.106,-.010),(1.205,.112,.098,-.004),(1.245,.106,.096,-.002),(1.247,.092,.082,-.002))],sh(YL,.92),cap=(0,0));ell((0,1.150,-.150),(.140,.085,.060),sh(YL,.92),12,7,rx(.40))
    boots(GN,(.055,.060,.055),.290,.072);mir(lambda s:loft([ringy(y,a,b,s*.098,-.020,12,2.5) for y,a,b in((.268,.081,.074),(.272,.086,.079),(.298,.086,.079),(.302,.070,.064))],(.72,.42,.045)))
    piece('hat_2');loft([[hp(j/24*math.tau-pi,y,o) for j in range(24)] for y,o in((1.500,.016),(1.535,.020),(1.575,.020),(1.605,.018))]+[rh(1.638,.080,.080,n=24),rh(1.657,.030,.030,n=24)],lambda i,j:sh(YL,1. if (j//4)%2 else .93),cap=(0,1))
    br=lambda a,k,d:(lambda p,b:(p[0]*(1+k*(.34+.10*b)),p[1]-k*(.034+.075*b)-d,p[2]*(1+k*(.36+.45*b))-.055*k*b))(hp(a,1.508,.012),max(0,-cos(a))**1.5);A_=lin(-pi,pi,25)[:-1];loft([[br(a,k,d) for a in A_] for k,d in((-.03,0),(.5,-.006),(1,0),(1,.010),(.5,.006),(-.03,.012))],lambda i,j:sh(YL,.96 if i<2 else .60),cap=(0,0));strip([hp(a,1.522,.021) for a in lin(-pi,pi,25)],.011,sh(YL,.62),.006)
def explorer():   # wool jumper, down vest, neckerchief, wide hat with a feather
    piece('body_3');VS=(.115,.180,.075);JM=(.62,.53,.38);TN=(.13,.125,.115);BR=(.24,.125,.06);NK=(.55,.10,.05)
    legs(TN,TB)
    torso(((.72,.186,.137,-.012),(.735,.192,.143,-.012),(.76,.186,.137,-.012),(.90,.182,.134,-.013),(1.02,.184,.130,-.014),(1.12,.178,.118,-.014),(1.17,.122,.092,-.010),(1.20,.080,.070,-.006)),JM,2,18)
    mir(lambda s:sleeve(s,((.150,.064,.074,1.108),(.20,.069,.077,1.111),(.32,.063,.066,1.117),(.45,.060,.062,1.119),(.58,.058,.060,1.120),(.645,.062,.064,1.120),(.650,.054,.056,1.120),(.690,.053,.055,1.120),(.700,.046,.048,1.120)),JM,2))
    op=lambda i,j:abs(((j+.5)/22*math.tau-pi/2+pi)%math.tau-pi)<.17 or(i>=17 and abs(abs(((j+.5)/22*math.tau+pi)%math.tau-pi)-pi/2)>1.15);rs=[];ys=lin(.70,1.10,6)
    for i in range(5):
        for t,o in((0,0),(.2,.010),(.5,.015),(.8,.010)):y=ys[i]+(ys[i+1]-ys[i])*t;rs.append((y,.200+o-.004*(y>1),.151+o-.010*max(0,(y-.95)/.15),-.013))
    rs+=[(1.10,.190,.134,-.015),(1.145,.160,.118,-.015),(1.185,.118,.098,-.012),(1.225,.104,.090,-.010)];torso(rs,VS,3,22,2.6,cap=(0,0),skip=op)
    mir(lambda s:strip([(s*.034,.705,.150),(s*.036,.85,.1525),(s*.038,1.0,.148),(s*.044,1.10,.130),(s*.056,1.17,.098),(s*.070,1.222,.062)],.011,sh(VS,.6),.012));mir(lambda s:pocket((s*.118,.80,.142),(.092,.085,.022),sh(VS,.85),ry(s*.40),(.55,.42,.20)))
    loft([ringy(y,a,b,0,c,14,2.2) for y,a,b,c in((1.165,.094,.086,.002),(1.180,.110,.104,.004),(1.212,.102,.096,.006),(1.226,.084,.080,.006))],NK);loft([[(x*k,y,.108+z) for x,z in((-.062,-.012),(-.03,.008),(0,.014),(.03,.008),(.062,-.012),(0,-.004))] for y,k in((1.200,1.),(1.160,.80),(1.115,.38),(1.085,.06))],sh(NK,.94))
    strip([(-.186,.775,.035),(-.10,.775,.130),(0,.775,.1370),(.10,.775,.130),(.186,.775,.035)],.017,BR,.012)
    boots(BR,(.045,.035,.030),.225,.066,(.70,.30,.06));mir(lambda s:loft([ringy(y,a,b,s*.098,-.019,12,2.4) for y,a,b in((.215,.074,.076),(.240,.082,.084),(.268,.082,.084),(.276,.066,.068))],(.62,.53,.38),2))
    piece('hat_3');HT=(.255,.155,.075);loft([[hp(j/24*math.tau-pi,y,o) for j in range(24)] for y,o in((1.505,.016),(1.54,.018),(1.58,.016))]+[[(p[0],p[1]-(.020 if abs(p[0])<.035 else 0)-.012*(p[2]>.05),p[2]) for p in rh(1.652,.104,.112,n=24,p=2.4)],[(p[0],p[1]-.026,p[2]) for p in rh(1.662,.040,.062,n=24,p=2.2)]],HT,cap=(0,1))
    def br(a,k,d):p=hp(a,1.512,.012);c=abs(sin(a))**2;return (p[0]*(1+k*.62),p[1]+k*(.040*c-.012)-d,p[2]*(1+k*.72))
    loft([[br(a,k,d) for a in lin(-pi,pi,29)[:-1]] for k,d in((-.03,0),(.5,.002),(1,0),(1,.009),(.5,.012),(-.03,.012))],lambda i,j:sh(HT,1.04 if i<2 else .66),cap=(0,0));strip([hp(a,1.528,.021) for a in lin(-pi,pi,29)],.013,(.10,.062,.035),.007)
    f=[(.172,1.535,-.020),(.188,1.59,-.045),(.192,1.65,-.085),(.180,1.70,-.130)];strip(f,.020,(.72,.68,.58),.004);strip([(p[0]+.0035,p[1],p[2]) for p in f],.0035,(.25,.15,.08),.004);ell(f[-1],(.010,.022,.020),(.50,.10,.05),6,4)
# ---------------------------------------------------------------- packs: they sit on the shoulders, straps down the front
def straps(col,w=.021,z=.146,y0=.80):
    for s in(1,-1):
        strip(curve([(s*.085,1.120,-.165),(s*.092,1.192,-.085),(s*.096,1.200,-.010),(s*.100,1.165,z-.040),(s*.112,1.08,z+.004),(s*.128,.98,z+.006),(s*.165,.885,z-.040),(s*.200,y0,.020),(s*.196,y0-.035,-.075),(s*.140,y0-.040,-.165)],3),w,col,.013)
        box((s*.115,1.06,z+.011),(.050,.018,.012),(.45,.36,.18),ry(s*.2))
def bag(c,s,col,p=4.,n=16,b=.18,m=0):
    f=lambda y,k:[(c[0]+s[0]/2*k*sq(j/n*math.tau+pi/n,p),y,c[2]+s[2]/2*k*sq(j/n*math.tau+pi/n-pi/2,p)) for j in range(n)];h=s[1]/2;loft([f(c[1]-h,.80),f(c[1]-h*.93,.95),f(c[1]-h*(1-2*b),1.02),f(c[1],1.04),f(c[1]+h*(1-2*b),1.0),f(c[1]+h*.93,.92),f(c[1]+h,.74)],col,m)
def belt(x,y0,y1,z,col,buck=(.50,.38,.16)):strip([(x,y1,z+.045),(x,y1+.006,z-.004),(x,(y0+y1)/2,z-.012),(x,y0,z-.006)],.013,col,.008);box((x,y0+.35*(y1-y0),z-.016),(.036,.028,.010),buck)
def packs():
    L_=(.235,.120,.055);CV=(.42,.225,.075)
    piece('pack_0');bag((0,.975,-.235),(.300,.340,.150),CV);bag((0,.900,-.325),(.215,.160,.070),sh(CV,.90));bag((0,1.150,-.225),(.300,.075,.175),L_,b=.25);[belt(x,.965,1.135,-.318,L_) for x in(-.075,.075)];belt(0,.86,.955,-.362,L_);tube(curve([(-.045,1.18,-.17),(-.03,1.225,-.165),(.03,1.225,-.165),(.045,1.18,-.17)],3),.009,L_,6)
    tube([(.178,.83,-.235),(.178,.85,-.235),(.178,.97,-.235),(.178,.99,-.235),(.178,1.015,-.235)],[.032,.036,.036,.022,.022],(.16,.30,.33),9);bag((.170,.86,-.235),(.070,.110,.090),sh(CV,.82));straps(L_)
    tube([(-.085,.795,-.24),(.085,.795,-.24)],[.050,.050],(.18,.24,.10),10,2);[tube([(x,.795+cos(t)*.052,-.24+sin(t)*.052) for t in lin(0,math.tau,11)],.007,L_,5) for x in(-.06,.06)]
    piece('pack_1');GR_=(.085,.190,.205);OR=(.60,.215,.045);bag((0,.985,-.245),(.330,.420,.180),GR_);bag((0,.880,-.355),(.250,.180,.080),sh(GR_,.88));bag((0,1.215,-.235),(.330,.110,.200),sh(GR_,1.25),b=.25);[belt(x,1.00,1.195,-.340,OR) for x in(-.095,.095)];belt(0,.85,.95,-.398,OR);mir(lambda s:bag((s*.195,.885,-.245),(.075,.160,.110),sh(GR_,.82)))
    ring=lambda x,y,z,r,c,w=.008:tube([(x,y+cos(t)*r,z+sin(t)*r) for t in lin(0,math.tau,13)],w,c,5)
    tube([(-.215,1.318,-.225),(-.205,1.318,-.225),(.205,1.318,-.225),(.215,1.318,-.225)],[.040,.062,.062,.040],(.56,.30,.075),12,2);[ring(x,1.318,-.225,.064,L_) for x in(-.13,.13)];tube([(-.190,.735,-.265),(-.182,.735,-.265),(.182,.735,-.265),(.190,.735,-.265)],[.040,.058,.058,.040],(.45,.42,.36),12,2);[ring(x,.735,-.265,.060,L_) for x in(-.11,.11)]
    # rope coil, mug, lantern, axe
    for k in range(4):tube([(-.236-.010*(k%2),1.065+cos(t)*(.062-.006*k),-.250+sin(t)*(.050-.004*k)) for t in lin(0,math.tau,15)],.0085,(.62,.47,.26),6)
    tube([(.150,1.02,-.395),(.150,1.06,-.395),(.150,1.085,-.395)],[.030,.033,.033],(.70,.68,.62),10);tube(curve([(.183,1.075,-.395),(.205,1.065,-.395),(.202,1.035,-.395),(.180,1.03,-.395)],3),.005,(.70,.68,.62),5)
    x,z=.248,-.27;tube([(x,.965,z),(x,.945,z)],.004,(.1,.1,.1),5);tube([(x,.952,z),(x,.940,z),(x,.930,z)],[.012,.034,.036],(.10,.10,.10),8);tube([(x,.930,z),(x,.860,z)],[.028,.028],(1.,.72,.30),8);tube([(x,.862,z),(x,.840,z)],[.036,.038],(.10,.10,.10),8);[tube([(x+cos(t)*.033,.932,z+sin(t)*.033),(x+cos(t)*.033,.86,z+sin(t)*.033)],.0035,(.10,.10,.10),4) for t in(.8,2.4,3.9,5.5)]
    tube([(-.120,.76,-.420),(-.150,1.24,-.400)],[.010,.012],(.40,.24,.11),7);tube([(-.220,1.215,-.400),(-.150,1.245,-.402),(-.085,1.235,-.402)],[.004,.015,.012],(.50,.52,.54),6);straps(OR)
    piece('pack_2');SA=(.36,.21,.09);strip(curve([(-.125,1.185,-.09),(-.098,1.205,-.01),(-.070,1.150,.118),(.02,1.02,.152),(.125,.86,.138),(.205,.74,.03),(.190,.72,-.06),(.06,.90,-.165),(-.06,1.08,-.160),(-.125,1.185,-.09)],3),.017,L_,.011);box((.245,.655,-.01),(.075,.170,.220),SA,bev=.16);box((.285,.690,-.01),(.022,.110,.225),L_,bev=.2);box((.300,.650,-.01),(.012,.032,.030),(.50,.38,.16));tube([(.255,.745,-.055),(.255,.745,.040)],[.022,.022],(.70,.62,.45),8)
heads();trail();winter();rain();explorer();packs()
exec("import json\nimport packglb as pg\n"+_src[_src.index("def dump(o"):_src.index("def far(o,r)")].replace('\nimport packglb','\n'))
def mat(name,kind):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=lambda t,**k:(lambda q:([setattr(q,a,b) for a,b in k.items()],q)[1])(nt.nodes.new(t));L=lambda a,b:nt.links.new(a,b)
    def M(op,a,b=None,c=None):
        q=N('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L(v,q.inputs[i])
        return q.outputs[0]
    col=N('ShaderNodeVertexColor',layer_name='col').outputs[0];tc=N('ShaderNodeTexCoord').outputs['Object'];sp=N('ShaderNodeSeparateXYZ');L(tc,sp.inputs[0]);geo=N('ShaderNodeNewGeometry');sn=N('ShaderNodeSeparateXYZ');L(geo.outputs['Normal'],sn.inputs[0]);x,y,z=sp.outputs
    ns=N('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=16;ns.inputs['Detail'].default_value=3;L(tc,ns.inputs[0]);ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.12;ao.samples=16
    f=M('MULTIPLY',M('ADD',M('MULTIPLY',M('POWER',ao.outputs['AO'],1.15),.58),.42),M('ADD',.93,M('MULTIPLY',ns.outputs[0],.14)));f=M('MULTIPLY',f,M('ADD',.93,M('MULTIPLY',sn.outputs[2],.09)))
    if kind=='plaid':
        side=M('GREATER_THAN',M('ABSOLUTE',sn.outputs[0]),.72);h=M('ADD',M('MULTIPLY',x,M('SUBTRACT',1,side)),M('MULTIPLY',y,side));far_=M('GREATER_THAN',M('ABSOLUTE',x),.235);hv=M('ADD',M('MULTIPLY',z,M('SUBTRACT',1,far_)),M('MULTIPLY',M('ADD',z,y),far_));h=M('ADD',M('MULTIPLY',h,M('SUBTRACT',1,far_)),M('MULTIPLY',x,far_))
        band=lambda v,w,o=0:M('LESS_THAN',M('FLOORED_MODULO',M('ADD',v,5+o),.066),w);a=band(h,.031);b=band(hv,.031);l1=band(h,.004,.017);l2=band(hv,.004,.017);f=M('MULTIPLY',f,M('SUBTRACT',1.22,M('ADD',M('MULTIPLY',a,.42),M('MULTIPLY',b,.42))));ln=M('MULTIPLY',M('MAXIMUM',l1,l2),.55)
        mx=N('ShaderNodeMix',data_type='RGBA');L(ln,mx.inputs[0]);L(col,mx.inputs[6]);mx.inputs[7].default_value=(.62,.50,.30,1);col=mx.outputs[2]
    if kind=='knit':
        g=M('SINE',M('MULTIPLY',M('ADD',x,M('MULTIPLY',y,.8)),520));k=M('SINE',M('MULTIPLY',M('ADD',z,M('MULTIPLY',x,.35)),430));f=M('MULTIPLY',f,M('ADD',.93,M('MULTIPLY',M('MULTIPLY',g,k),.13)))
    e=N('ShaderNodeEmission');vm=N('ShaderNodeVectorMath',operation='SCALE');L(col,vm.inputs[0]);L(f,vm.inputs['Scale']);L(vm.outputs[0],e.inputs[0]);L(e.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);return m
MT=[mat('plain',''),mat('plaid','plaid'),mat('knit','knit'),mat('quilt','')];BY={}
for pc in PIECES:
    me=bpy.data.meshes.new(pc['name']);me.from_pydata([(a[0],-a[2],a[1]) for a in pc['P']],[],pc['F']);ob=bpy.data.objects.new(pc['name'],me);sc.collection.objects.link(ob);ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');k=0
    for f,c in zip(pc['F'],pc['C']):
        for i in range(len(f)):ca.data[k].color=(*c,1);k+=1
    for m in MT:me.materials.append(m)
    me.polygons.foreach_set('material_index',pc['S']);bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.00005);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth_by_angle(angle=.60);me.calc_loop_triangles();pc['ob']=ob;BY[pc['name']]=pc;print(pc['name'],len(me.loop_triangles),flush=True)
if PREV:
    sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard'
    for m in MT:   # shown with sun and sky
        nt=m.node_tree;e=[q for q in nt.nodes if q.type=='EMISSION'][0];d=nt.nodes.new('ShaderNodeBsdfDiffuse');nt.links.new(e.inputs[0].links[0].from_socket,d.inputs[0]);nt.links.new(d.outputs[0],[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.90,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9;l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=2.6;l.rotation_euler=(.75,.25,-.5);sc.collection.objects.link(l);c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c
    def shot(n,show,az,d,ty,s=(520,560),lens=70,el=.10):
        for p in PIECES:p['ob'].hide_render=p['name'] not in show
        a=math.radians(az);T=V3((0,0,ty));c.location=T+V3((sin(a),-cos(a),el))*d;c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;sc.render.resolution_x,sc.render.resolution_y=s;sc.render.filepath='/tmp/house_%s.png'%n;bpy.ops.render.render(write_still=True)
    shot('g0',['head_0','body_0','hat_0'],20,4.,.85);shot('g1',['head_1','body_1','hat_1','pack_0'],-25,4.,.85);shot('g2',['head_0','body_1','hat_1'],20,4.,.85);shot('g3',['head_0','body_3','hat_3','pack_2'],-20,4.,.85)
    shot('g4',['head_0','body_3','hat_3'],25,1.5,1.42);shot('g5',['head_1','body_0','hat_0'],-28,1.5,1.42);shot('g6',['head_2','body_2','hat_2'],18,1.5,1.42);shot('g7',['head_0','body_0','hat_0','pack_1'],150,4.,.85,el=.25);sys.exit()
from PIL import Image
SZ=2048;im=bpy.data.images.new('hk',SZ,SZ);im.colorspace_settings.name='sRGB';sc.cycles.samples=24;bpy.ops.object.select_all(action='DESELECT')
for i,p in enumerate(PIECES):o=p['ob'];o.location=((i%5)*3,(i//5)*3,0);o.select_set(True);l=o.data.uv_layers.new(name='uv');l.active_render=True
bpy.context.view_layer.objects.active=PIECES[0]['ob'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0016,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
for m in MT:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
bpy.ops.object.bake(type='EMIT',margin=4);im.filepath_raw='/tmp/hikerkit.png';im.file_format='PNG';im.save();Image.open('/tmp/hikerkit.png').convert('RGB').save('models/hikerkit_color.webp',quality=90,method=6);write('hikerkit',[(p['name'],dump(p['ob'])) for p in PIECES])
import fillsheet;fillsheet.do('hikerkit',True);print('ALL DONE')
