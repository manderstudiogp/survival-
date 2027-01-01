import sys;sys.path.insert(0,'.')
import pl,cre
from pl import *
from cre import teeth
nop=lambda *a,**k:None
def noplants(m):
    for M in(pl,cre):
        for n in m:
            if hasattr(M,n):setattr(M,n,nop)
OB=lambda:[o for o in bpy.data.objects if o.type=='MESH']
def has(o,*ms):return any(s and s.name.split('.')[0] in ms for s in o.data.materials)
def drop(f):
    bpy.context.view_layer.update()
    for o in OB():
        if f(o):bpy.data.objects.remove(o)
def ctr(o):return sum((o.matrix_world@V(c) for c in o.bound_box),V())/8
def dim(o):return max(o.dimensions)
def straight_eel():
    P=[V((.06*math.sin(i*.5),-2.2+i*.28,.10*math.sin(i*.45))) for i in range(17)];rad=[.10,.14,.15]+[.15-.0085*i for i in range(14)]
    fuse([tube(P,rad),ball(P[0]+V((0,-.16,.04)),(.15,.28,.115)),ball(P[0]+V((0,-.16,-.09)),(.12,.25,.05),(.25,0,0))],.02,3,MT['chitin'],.014,6);skin=mat('fin',(.05,.13,.14),(.14,.26,.26),.3,.3,6,CY,.7,6,(.35,.42,.40));B=[P[i]+V((0,0,rad[i]*.8)) for i in range(2,17)];T=[b+V((0,.12,.42-.018*i)) for i,b in enumerate(B)];fan(B,T,skin);h=P[0]
    for s in(-1,1):ball(h+V((s*.10,-.26,.10)),.034,mat=MT['glow'],seg=16);feeler(h+V((s*.10,0,.08)),(s*.8,.5,.7),.6,.02,.4);feeler(h+V((s*.08,-.35,-.1)),(s*.6,-.6,-.5),.45,.014,.4)
    teeth(h+V((0,-.20,-.03)),.095,.19,11,.09,.011,-1);teeth(h+V((0,-.20,-.06)),.085,.18,10,.075,.010,1)
def tentacle():
    P=[V((.08*math.sin(i*.9),0,i*.5)) for i in range(9)];r=[.42,.38,.34,.30,.25,.20,.14,.08,.02];mat('chb',(.010,.022,.028),(.035,.075,.080),.3,.6,4,CY,.35,3.2,(.16,.20,.19));tube(P,r,16,MT['chb'])
    for i in range(20):
        u=i/20*7.6;k=int(u);p=P[k].lerp(P[k+1],u-k);q=r[k]+(r[k+1]-r[k])*(u-k)
        for s in(-1,1):ball(p+V((s*q*.45,-q*.86,0)),q*.27,mat=MT['pale'],seg=14);ball(p+V((s*q*.45,-q*1.05,0)),q*.13,mat=MT['glow'],seg=10)
def new_foot():
    m=mat('ft',(.20,.19,.165),(.38,.36,.31),.85,.7,1.4,edge=(.50,.48,.42))
    P=[tube([(0,1.25,3.5),(0,1.2,2.2),(0,1.05,1.3),(0,.95,.75)],[.80,.72,.80,.86]),ball((0,1.45,.62),(.78,.80,.64)),tube([(0,1.0,1.25),(.05,.0,.95),(.05,-1.0,.62),(.05,-1.7,.45)],[.80,.78,.70,.48]),box((.02,-.2,.30),(1.45,3.0,.5)),ball((.05,-1.25,.42),(.95,.75,.40))]
    for s in(-1,1):P.append(ball((s*.72,1.12,1.45),(.24,.28,.28)))
    for i,(x,y,l,r) in enumerate([(-.68,-1.75,.80,.33),(-.18,-1.95,.66,.235),(.22,-1.90,.60,.22),(.58,-1.75,.53,.205),(.90,-1.50,.45,.20)]):P+=[tube([(x,y+.35,.42),(x,y-l*.45,.50),(x-.02,y-l,.30)],[r*.85,r*.92,r*.80]),ball((x-.02,y-l,.30),(r*.98,r*1.05,r*.90))]
    fuse(P,.045,3,m,.05,1.3)
    for i,(x,y,l,r) in enumerate([(-.68,-1.75,.80,.33),(-.18,-1.95,.66,.235),(.22,-1.90,.60,.22),(.58,-1.75,.53,.205),(.90,-1.50,.45,.20)]):ball((x-.02,y-l-r*.35,.30+r*.62),(r*.62,r*.60,r*.26),(.55,0,0),MT['stone'],20)
    fuse([ball((0,1.25,3.62),(.78,.78,.10))]+[ball((R.uniform(-.6,.6),1.25+R.uniform(-.6,.6),3.6),(R.uniform(.15,.3),)*3) for i in range(9)],.05,1,m,.06,2)
def half(front):
    def f():
        pl.wreck();A=[o for o in OB() if len(o.data.vertices)>20000];A.sort(key=lambda o:ctr(o).x+ctr(o).y);k=A[0 if front else 1];drop(lambda o:o!=k);k.rotation_euler=(0,0,0)
    return f
def gal(front):
    def f():
        import bmesh;G=norm(imp('galleonkit.glb')[0],9);bm=bmesh.new();bm.from_mesh(G.data);xs=[v.co.x for v in bm.verts];ys=[v.co.y for v in bm.verts];n=(1,0,0) if max(xs)-min(xs)>max(ys)-min(ys) else (0,1,0);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=n,clear_outer=front,clear_inner=not front);bm.to_mesh(G.data);bm.free()
    return f
def part(fn,keep=None,lose=None):
    def f():
        fn()
        if keep:drop(lambda o:not keep(o))
        if lose:drop(lose)
    return f
bellish=lambda o:has(o,'brass','glow','iron')
A={
'stone_watcher':(part(cre.stone_watcher,lose=lambda o:has(o,'brass','iron')),28,8),'night_moth':(cre.night_moth,28,52),'brood_mother':(cre.brood_mother,32,20),'pale_swimmer':(cre.pale_swimmer,42,18),
'lantern_jaw':(cre.lantern_jaw,38,10),'bell_diver':(part(cre.bell_diver,lose=lambda o:has(o,'iron') and ctr(o).x>.45 and ctr(o).z<.85),24,8),'diver_anchor':(part(cre.bell_diver,keep=lambda o:has(o,'iron') and ctr(o).x>.45 and ctr(o).z<.85),24,20),
'ribbon_eel_straight':(straight_eel,62,16),'shell_back':(cre.shell_back,28,20),'tide_mother_head':(part(cre.tide_mother,lose=lambda o:has(o,'water','red') or (ctr(o)-V((0,.3,.6))).length>1.75),18,10),'tide_mother_tentacle':(tentacle,25,6),
'crypt_gate_frame':(part(crypt_gate,lose=lambda o:has(o,'stonev','glow')),18,8),'crypt_gate_door':(part(crypt_gate,keep=lambda o:has(o,'stonev','glow')),18,6),'root_pillar':(root_pillar,20,6),
'tomb':(part(tomb,lose=lambda o:has(o,'brass','glow','bone','ember','root') or (has(o,'stonev') and dim(o)>3)),36,28),'spider_eggs':(part(egg_nest,keep=lambda o:has(o,'pale')),25,24),'memory_wall':(part(memory_wall,lose=lambda o:has(o,'root')),0,4),
'temple_gate':(temple_gate,18,9),'bell':(part(tide_bell,keep=bellish),20,6),'bell_frame':(part(tide_bell,lose=bellish),20,6),'drowned_king':(part(drowned_king,lose=lambda o:has(o,'glow') and dim(o)>.3),24,10),'pearl_shell':(part(pearl_altar,keep=lambda o:has(o,'pale','petW')),16,22),
'giant_foot':(new_foot,42,20),'wreck_front':(gal(True),40,12),'wreck_back':(gal(False),140,12),
'dream_engine_cage':(part(dream_engine,lose=lambda o:has(o,'glow','brass','root')),20,12),'dream_jar_empty':(part(dream_jar,keep=lambda o:has(o,'hull','brass') and abs(ctr(o).x)<.3),14,10),'trail_lamp':(way_lamp,20,8),'refuge_shelter':(part(refuge,keep=lambda o:has(o,'root','cloth') and ctr(o).y>-1.2),28,16)}
if __name__=='__main__':
    noplants(['grow','put','vine','rocks','sea','ground'])
    for n in(sys.argv[1:] or A):
        try:f,az,el=A[n];reset();mats();leafm();f();render('c_'+n,az,el,bg=(.80,.80,.80),size=1024)
        except Exception as e:
            import traceback;print('FAIL',n,traceback.format_exc().splitlines()[-4:])
