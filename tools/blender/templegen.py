"""Jan 1 c: the Drowned Temple, second build. Same round hall as hallkit.py (corridor, ring walk, water, three bridges, island), made for the owner's models: temple gate, king on his throne, three bells on stone arms, the anchor.
Uses cryptgen.py (stone material, owner's models as shadow casters). python3 tools/blender/templegen.py [prev] -> models/temple0.glb + temple0_color.webp (hall_1), /tmp/temple_props.json"""
import os,sys,json,math
D0=os.path.dirname(os.path.abspath(__file__));_c=open(D0+'/cryptgen.py').read()
def rp(a,b,n=1):
    global _c
    assert _c.count(a)==n,(_c.count(a),a[:90]);_c=_c.replace(a,b)
rp("D_=os.path.dirname(os.path.abspath(__file__))","D_=D0");rp("os.path.dirname(os.path.abspath(__file__)),'hallkit.py'","D0,'hallkit.py'")
rp("if nm!='hall_0':break\\n    piece(nm)","piece(nm)")
rp("def movers():\\n\"+_h[b:c]+_h[d:]","def movers():pass\\n\"+_h[d:]")
i=_c.index("PROPS=[['root_pillar'");j=_c.index("json.dump(PROPS")
_c=_c[:i]+'''PROPS=[['temple_gate',0,-.98,10.5,math.pi,[6.2,6.0,4.6]],['king',0,-.03,-10.5,0,[3.9,3.9,3.7]],['anchor',math.sin(1.72)*10.9,-.05,math.cos(1.72)*10.9,-1.2,[2.5,2.5,2.5]]]
for i_,(k_,hb) in enumerate(((1,1.5),(3,1.2),(5,.95))):
    a_=k_*math.pi/3;PROPS+=[['bell_arm',math.sin(a_)*4.7,-.04,math.cos(a_)*4.7,math.atan2(math.cos(a_),-math.sin(a_)),[3.5,3.5,3.5]],['bell',math.sin(a_)*3.75,3.27-hb,math.cos(a_)*3.75,a_,[hb,hb,hb]]]
'''+_c[j:].replace("/tmp/crypt_props.json","/tmp/temple_props.json")
# the hall itself
_c=_c.replace("# only the lever of the movers","""a=_h.index("        for k in range(6):\\n            t0,t1=k/6*1.42");b=_h.index("        for r0,r1,y in((8.8,10.3,0)")
_h=_h[:a]+'''        for k in range(13):   # the dome: rings of blocks, every ring turned half a block
            for q_ in range(2 if k<9 else 1):
                t0,t1=k/13*1.47,(k+1)/13*1.47;m_=2 if k<9 else 1;sh_=(k%2)*.5/m_;w_=lambda t_:(math.sin((i+t_)/n*math.tau+math.pi/n)*12.,math.cos((i+t_)/n*math.tau+math.pi/n)*12.);a_,b_=w_(q_/m_+sh_),w_((q_+1)/m_+sh_);g_=1-u(.0,.012);f=lambda p,t:(p[0]*math.cos(t)*g_,5.6+math.sin(t)*6.2*g_,p[1]*math.cos(t)*g_);inside([f(a_,t0+.006),f(b_,t0+.006),f(b_,t1-.006),f(a_,t1-.006)],(0,3,0),tuple(v*(.62+u(-.12,.12)) for v in R.choice(ST)))
'''+_h[b:]
a=_h.index("    for i in range(6):\\n        a=math.pi/6+i*math.pi/3+(.0)");b=_h.index("    for r,y,c in((3.0,.16,ST[0]),(2.3,.32,ST[2]))")
_h=_h[:a]+'''    for i in range(6):
        a=math.pi/6+i*math.pi/3;x,z=math.sin(a)*10.9,math.cos(a)*10.9
        if i in(2,3):a+=(-.16 if i==2 else .16);x,z=math.sin(a)*10.9,math.cos(a)*10.9   # room for the king
        pillar(math.sin(a+.30)*11.2,math.cos(a+.30)*11.2,6.2,.44);pillar(math.sin(a-.30)*11.2,math.cos(a-.30)*11.2,6.2,.44)
        if i%2:crystal(x*1.02,-.05,z*1.02,.95,AQUA,7,0);light((x*.93,1.1,z*.93),AQUA,62,.25)
        else:
            [cndl(x+math.sin(k*1.9)*.1*k**.8,0,z+math.cos(k*1.9)*.1*k**.8,u(.12,.5),0) for k in range(9)];light((x*.94,1.0,z*.94),FIREC,44,.2)
    [cndl(s_*u(.9,1.5),0,-8.95+u(-.12,.1),u(.12,.42),0) for s_ in(-1,1) for _q in range(3)];light((0,1.3,-8.7),FIREC,40,.25)
    for k in range(28):   # worn carved ring over the walk
        a,b=pt(k,11.86),pt(k+1,11.86);beam((a[0],4.55,a[1]),(b[0],4.55,b[1]),.34,.26,ST[2],j=.01) if k!=27 else None
'''+_h[b:]
_h=_h.replace("crystal(0,.3,0,2.6,(.55,.80,1.),9,240)","crystal(0,.3,0,2.6,(.30,.62,.80),11,200)");_h=_h.replace("light((0,10.4,0),(.75,.88,1.),900,.6)","light((0,10.4,0),(.70,.86,1.),620,.6)")
# only the lever of the movers""")
i=_c.index("a=_h.index(\"shot('h1',\")");j=_c.index("a=_h.index(\"if not ONLY:lit")
_c=_c[:i]+'''a=_h.index("lamps(BY['hall_0']);shot('h0'");c=_h.index("sys.exit()",a);_h=_h[:a]+"lamps(BY['hall_1']);shot('h1',['hall_1'],(0,4.4,13.5),(0,1.6,-3),17);shot('h3',['hall_1'],(-6.,3.2,6.5),(1.5,1.8,-7),17);"+_h[c:]
'''+_c[j:]
_c=_c.replace("lamps(BY['hall_0']);bakeim(['hall_0','lever_0'],SZ,'hall0',48,[]);soft('hall0')","lamps(BY['hall_1']);bakeim(['hall_1'],SZ,'hallT',48,[]);soft('hallT')").replace("/tmp/hall0.png","/tmp/hallT.png").replace("models/crypt0_color","models/temple0_color").replace("write('crypt0'","write('temple0'").replace("for n in('hall_0','lever_0')","for n in('hall_1',)").replace("fillsheet.do('crypt0'","fillsheet.do('temple0'")
# hall_0's parts are not wanted
_c=_c.replace("exec(compile(_h,'cryptgen','exec'))","""_h=_h.replace("movers()\\n\\nfrom PIL","PIECES[:]=[p for p in PIECES if p['name']=='hall_1']\\n\\nfrom PIL") if "movers()\\n\\nfrom PIL" in _h else _h
open('/tmp/tg.py','w').write(_h);exec(compile(_h,'templegen','exec'))""")
exec(compile(_c,'templegen0','exec'))
