"""Things that break, and big weather (Dec 27 e): chips, broken planks, ice shards, rock and snow lumps, trunk halves, crate, barrel, ice cracks, a tree split by lightning, a storm front.
Uses the builders of housekit.py. python3 tools/blender/breakkit.py [prev]"""
import os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'housekit.py')).read()
exec(_src[:_src.index("for n,f in(('oak',tree_oak)")])
DK=0;R.seed(5);CR[:]=[0,0,0,0];META={};WOODI=(.62,.45,.26);CHAR=(.022,.019,.018);ICE=(.62,.80,.86);SNOW=(.82,.87,.92)
def jag(n,x0,L,r,half,bark=BARK,core=WOODI,burn=False):
    """a trunk half: bark outside, pale torn wood on the flat side and ragged ends"""
    k=7;S_=[x0+L*i/k for i in range(k+1)];m=6;rows=[]
    for i,x in enumerate(S_):
        rr=r*(1+.12*math.sin(x*2.1));e=0
        rows.append([(x+(u(-.22,.22) if i in(0,k) else 0),math.sin(math.pi*j/m)*rr*half,math.cos(math.pi*j/m)*rr) for j in range(m+1)])
    for a,b in zip(rows,rows[1:]):
        for j in range(m):quad([a[j],a[j+1],b[j+1],b[j]],bark,[(a[j][0],j*.2,0),(a[j+1][0],j*.2+.2,0),(b[j+1][0],j*.2+.2,0),(b[j][0],j*.2,0)])
        mid=lambda q,s:(q[0][0]+s,u(-.03,.05)*half,0);quad([a[m],a[0],b[0],b[m]],CHAR if burn else core,[(a[0][0],0,1),(a[0][0],.4,1),(b[0][0],.4,1),(b[0][0],0,1)])
        for q in range(3):z=u(-.8,.8)*r;x=u(a[0][0],b[0][0]);beam((x,0,z),(x+u(.25,.5),-half*u(.02,.10),z+u(-.05,.05)),.05,.03,CHAR if burn else core,j=.01)
    for q,s in((rows[0],-1),(rows[-1],1)):
        for j in range(5):z=u(-.7,.7)*r;y=u(.05,.6)*r*half;beam((q[0][0],y,z),(q[0][0]+s*u(.2,.55),y*u(.6,1.1),z*u(.7,1)),.09,.06,core,j=.02,taper=.25)
        quad(q,core,[(0,p[1],p[2]) for p in q])
for i in range(3):piece('chip_%d'%i);beam((-.11,0,0),(.11,.01,0),.07+.02*i,.025,WOODI if i else BARK,j=.02,taper=.35)
for i in range(3):piece('plank_%d'%i);L=.32+.1*i;beam((-L,0,0),(L,0,0),.15,.03,WARM if i<2 else GREY,j=.012);[beam((L,0,z),(L+u(.06,.16),0,z*1.1),.045,.022,WOODI,j=.006,taper=.2) for z in(-.05,0,.05)]
def lump(r,col,s=(1,1,1),n=1,cut=.0):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1);seed=u(0,99)
    for v in bm.verts:k=1+.34*noise.noise(v.co*1.3+V3((seed,0,0)));v.co=V3((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))*r*k
    for f in bm.faces:quad([tuple(v.co) for v in f.verts],tuple(c*(1+u(-.08,.08)) for c in col),[(0,0,0)]*len(f.verts))
    bm.free()
for i in range(3):   # ice: flat, sharp, bluish
    piece('ice_%d'%i);n=5;r=.30+.09*i;o=u(0,6);p=[(math.cos(k/n*6.283+o)*r*u(.6,1.2),math.sin(k/n*6.283+o)*r*u(.6,1.2)) for k in range(n)];quad([(x,.05,z) for x,z in p][::-1],ICE,[(0,0,0)]*n);quad([(x*.86,-.05,z*.86) for x,z in p],(.40,.62,.72),[(0,0,0)]*n)
    for k in range(n):a,b=p[k],p[(k+1)%n];quad([(a[0]*.86,-.05,a[1]*.86),(b[0]*.86,-.05,b[1]*.86),(b[0],.05,b[1]),(a[0],.05,a[1])],(.75,.90,.95),[(0,0,0)]*4)
for i in range(2):piece('rock_%d'%i);lump(.17+.06*i,(.33,.31,.28))
for i in range(3):piece('snow_%d'%i);lump(.5,SNOW,(1,.8,1),2 if i==2 else 1)
for i in range(2):piece('half_%d'%i);jag(i,-1.0,2.0,.26,1 if i==0 else -1)
piece('halfb');jag(0,-1.4,2.8,.34,1,burn=True)
piece('crate')
for y in(.10,.35,.60):
    for a,b in(((-.36,.36),(.36,.36)),((.36,.36),(.36,-.36)),((.36,-.36),(-.36,-.36)),((-.36,-.36),(-.36,.36))):beam((a[0],y,a[1]),(b[0],y,b[1]),.035,.225,WARM,j=.006)
for x in(-.36,.36):
    for z in(-.36,.36):beam((x*1.04,-.02,z*1.04),(x*1.04,.74,z*1.04),.09,.09,WOOD,j=.004)
for i in range(4):beam((-.39,.735,-.29+i*.195),(.39,.735,-.29+i*.195),.18,.035,WARM,j=.006)
for z in(-.385,.385):beam((-.33,.05,z),(.33,.68,z),.08,.03,WOOD,up=(0,0,1),j=.004)
piece('barrel');tube([(0,-.02,0),(0,.2,0),(0,.42,0),(0,.64,0),(0,.84,0)],[.25,.31,.33,.31,.25],WOOD,12)
for y in(.08,.28,.56,.76):tube([(0,y,0),(0,y+.045,0)],.31 if y in(.28,.56) else .275,IRON,12) if 0 else tube([(0,y,0),(0,y+.045,0)],.335 if y in(.28,.56) else .295,IRON,12)
tube([(0,.80,0),(0,.815,0)],.235,WARM,12)
for q in range(3):   # cracks in ice: rays that fork, longer each time; thin raised lines, white with a dark heart
    piece('crack_%d'%q);n=(4,6,8)[q];L=(.55,1.0,1.5)[q]
    for i in range(n):
        a=i/n*6.283+u(-.3,.3);x=z=0;w=.05+.012*q
        for k in range(4):
            a2=a+u(-.5,.5);l=L/4*u(.8,1.3);x2,z2=x+math.cos(a2)*l,z+math.sin(a2)*l;w2=w*.72;nx,nz=-math.sin(a2),math.cos(a2);quad([(x-nx*w,.012,z-nz*w),(x+nx*w,.012,z+nz*w),(x2+nx*w2,.012,z2+nz*w2),(x2-nx*w2,.012,z2-nz*w2)],(.90,.95,.97),[(0,0,0)]*4);quad([(x-nx*w*.3,.018,z-nz*w*.3),(x+nx*w*.3,.018,z+nz*w*.3),(x2+nx*w2*.3,.018,z2+nz*w2*.3),(x2-nx*w2*.3,.018,z2-nz*w2*.3)],(.05,.16,.22),[(0,0,0)]*4);x,z,w=x2,z2,w2
piece('hole');n=11;p=[(math.cos(i/n*6.283)*u(.75,1.05),math.sin(i/n*6.283)*u(.75,1.05)) for i in range(n)];quad([(x,.022,z) for x,z in p][::-1],(.018,.055,.075),[(0,0,0)]*n)
for i in range(n):a,b=p[i],p[(i+1)%n];quad([(a[0],.024,a[1]),(b[0],.024,b[1]),(b[0]*1.14,.05,b[1]*1.14),(a[0]*1.14,.05,a[1]*1.14)],(.85,.93,.96),[(0,0,0)]*4)
piece('split')   # struck by lightning: a black, open stump and two halves leaning away
for s in(-1,1):
    pts=curve([(s*.10,-.3,0),(s*.16,.9,0),(s*.42,2.2,.05),(s*(1.15 if s>0 else .75),3.9 if s>0 else 3.1,.1)],3);k=8
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        r0,r1=.46-.026*i,.46-.026*(i+1)
        for j in range(6):
            a,b=math.pi*(j/6-.5),math.pi*((j+1)/6-.5);f=lambda c,r,t:(c.x+s*math.cos(t)*r,c.y,c.z+math.sin(t)*r);quad([f(p,r0,a),f(p,r0,b),f(q,r1,b),f(q,r1,a)],BARK if i>2 or j in(0,5) else (.10,.065,.045),[(p.y,j*.2,0),(p.y,j*.2+.2,0),(q.y,j*.2+.2,0),(q.y,j*.2,0)])
        quad([(p.x,p.y,p.z-r0),(p.x,p.y,p.z+r0),(q.x,q.y,q.z+r1),(q.x,q.y,q.z-r1)],CHAR if i<5 else WOODI,[(0,0,0)]*4)
        for k_ in range(3):z=u(-.8,.8)*r0;beam((p.x,p.y,p.z+z),(p.x-s*u(.05,.2),p.y+u(.4,.9),p.z+z*u(.7,1.1)),.07,.05,CHAR if i<4 else WOODI,j=.01,taper=.2)
    e=pts[-1]
    for k_ in range(6):beam((e.x,e.y-.1,e.z+u(-.2,.2)),(e.x+s*u(.1,.35),e.y+u(.4,.9),e.z+u(-.2,.2)),.10,.07,WOODI,j=.02,taper=.15)
for i in range(8):a=i/8*6.283+u(-.2,.2);l=u(.9,1.5);c,s=math.cos(a),math.sin(a);tube(curve([(c*.25,.7,s*.25),(c*.55,.28,s*.55),(c*l*.8,.10,s*l*.8),(c*l,-.2,s*l)],3),lin(.24,.07,10),BARK,6,rough=.15,seed=i)
for i in range(9):z=u(-.2,.2);x=u(-.25,.25);y=u(.4,1.9);beam((x,y,z),(x+u(-.05,.05),y+u(.1,.25),z),.05,.03,GLASS,j=.01);S[-6:]=[1]*6
piece('front')   # the storm front, 200 m wide: a shelf with towers behind it
bm=bmesh.new()
def puff(x,y,z,r,f=1):
    t=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)['verts'];sd=u(0,99)
    for v in t:k=1+.30*noise.noise(v.co*1.6+V3((sd,0,0)))+.12*noise.noise(v.co*4+V3((sd,0,0)));c=v.co*k;v.co=V3((x+c.x*r*1.25,y+c.y*r*f,z+c.z*r))
for i in range(26):t=i/25*2-1;b=1-t*t;puff(t*100,14+u(-1.5,1.5)+b*3,-t*t*30+u(-2,2),u(8,12)*(.6+.4*b),.55)
for i in range(30):t=u(-1,1);b=1-t*t;puff(t*94,u(17,30)+b*6,-8-t*t*30+u(-6,2),u(9,15)*(.6+.5*b),.8)
for i in range(22):t=u(-.85,.85);b=1-t*t;puff(t*90,u(38,52)*(.6+.5*b),-18-t*t*28+u(-6,4),u(10,17)*(.55+.55*b),.9)
for f in bm.faces:y=f.calc_center_median().y;k=min(1,max(0,(y-8)/55));quad([tuple(v.co) for v in f.verts],tuple(a+(b-a)*k for a,b in zip((.085,.105,.13),(.50,.53,.55))),[(0,0,0)]*len(f.verts))
bm.free()
exec(_src[_src.index("# ===== into Blender"):_src.index("if PREV:\n")].replace('/tmp/house_meta.json','/tmp/break_meta.json').replace("pc['name'][:3] in('in_',)","pc['name'] not in('split','half_0','half_1')").replace('(1.9,1.75,1.5,1)','(1.3,1.28,1.25,1)').replace('(1.55,1.42,1.22,1)','(1.2,1.18,1.15,1)').replace('ramp(hz,.0,1.1)),.40)','ramp(hz,.0,1.1)),.0)'))
_p=_src[_src.index("if PREV:\n"):_src.index("def bake(")];_a=_p.index("    todo=")
exec(_p[:_a]+"""    c.data.clip_end=2000
    shot('k0',['split'],20,12,10,(0,1.8,0),45);shot('k1',['halfb'],25,30,7,(0,0.1,0),45);pl.hide_render=True;shot('k2',['front'],0,6,230,(0,28,0),35,(900,420));shot('k3',['crack_2'],0,60,6,(0,0,0),45);sys.exit()""")
exec(_src[_src.index("def bake("):_src.index("trees=[p['name']")])
names=[p['name'] for p in PIECES];
for p in PIECES:   # the front is 200 m wide: baked small, scaled up in the game
    if p['name']=='front':
        for v in p['ob'].data.vertices:v.co*=.05
bake(names,'breakkit',1024,.002,10);OH=[(n,dump(BY[n]['ob'],BY[n]['off'])) for n in names];write('breakkit',OH);import fillsheet;fillsheet.do('breakkit',True);print('ALL DONE')
