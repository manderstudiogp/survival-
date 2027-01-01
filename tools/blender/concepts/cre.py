import sys;sys.path.insert(0,'.')
from lib import *
import lib
Mo='/home/claude/con/mod/'
def imp(f,pick=None):
    import json,struct,numpy as np
    D='/home/claude/survival-/models/';b=open(D+f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];k=f[:-4]
    nm=dict(footkit='foot_foot',galleonkit='galleon_galleon',headkit='head_head',dweller='dweller').get(k);nd=next((x for x in j['nodes'] if x.get('name')==nm),j['nodes'][0]);p=j['meshes'][nd['mesh']]['primitives'][0]
    def rd(i,norm=None):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4',5120:'i1',5122:'<i2'}[a['componentType']];st=v.get('byteStride') or c*np.dtype(t).itemsize;o=v.get('byteOffset',0)+a.get('byteOffset',0);raw=np.frombuffer(B,'u1',count=st*(a['count']-1)+c*np.dtype(t).itemsize,offset=o)
        return np.lib.stride_tricks.as_strided(raw,(a['count'],c*np.dtype(t).itemsize),(st,1)).copy().view(t).reshape(a['count'],c)
    q=p['extras']['q'];P=rd(p['attributes']['POSITION'])[:,:3]*np.array(q['POSITION'][3:])+np.array(q['POSITION'][:3]);U=rd(p['attributes']['TEXCOORD_0'])[:,:2]*np.array(q['TEXCOORD_0'][2:])+np.array(q['TEXCOORD_0'][:2]);I=rd(p['indices']).reshape(-1,3)
    me=bpy.data.meshes.new('i');me.from_pydata([(a,-c,b_) for a,b_,c in P.tolist()],[],I.tolist());uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',np.stack([U[I.reshape(-1),0],1-U[I.reshape(-1),1]],1).astype('f4').ravel());me.polygons.foreach_set('use_smooth',[True]*len(I))
    import os
    m=bpy.data.materials.new(k);m.use_nodes=True;N=m.node_tree.nodes;l=m.node_tree.links;pr=N['Principled BSDF'];pr.inputs['Roughness'].default_value=.75;t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+k+'_color.webp');l.new(t.outputs[0],pr.inputs['Base Color'])
    g=D+k+'_glow.webp'
    if not os.path.exists(g):g=D+k+'_glow_lights.png'
    if os.path.exists(g):e=N.new('ShaderNodeTexImage');e.image=bpy.data.images.load(g);l.new(e.outputs[0],pr.inputs['Emission Color']);pr.inputs['Emission Strength'].default_value=2.2
    if os.path.exists(D+k+'_normal.webp'):x=N.new('ShaderNodeTexImage');x.image=bpy.data.images.load(D+k+'_normal.webp');x.image.colorspace_settings.name='Non-Color';w=N.new('ShaderNodeNormalMap');l.new(x.outputs[0],w.inputs['Color']);l.new(w.outputs[0],pr.inputs['Normal'])
    me.materials.append(m);o=link(bpy.data.objects.new('i',me));MT[k]=m;return [o]
def setm(o,m):
    o.data.materials.clear();o.data.materials.append(m)
def mem(rows,m,thick=.006):
    """a skin stretched between rows of points"""
    vs=[];fs=[];w=len(rows[0])
    for r in rows:vs+=[tuple(p) for p in r]
    for i in range(len(rows)-1):
        for j in range(w-1):a=i*w+j;fs.append((a,a+1,a+w+1,a+w))
    me=bpy.data.meshes.new('k');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('k',me));me.materials.append(m);s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2;t=o.modifiers.new('t','SOLIDIFY');t.thickness=thick
    for p in me.polygons:p.use_smooth=True
    return o
def fan(base,tips,m,sag=.18,ribs=True):
    """fin: ribs from base points to tips with skin between, notched edge"""
    n=len(base);rows=[]
    for k in range(5):
        u=k/4;r=[]
        for i in range(n):
            b,t=V(base[i]),V(tips[i]);r.append(b.lerp(t,u))
            if i<n-1:
                b2,t2=V(base[i+1]),V(tips[i+1]);e=(b.lerp(t,u)+b2.lerp(t2,u))/2;c=(b+b2)/2;r.append(e.lerp(c,sag*u*u))
        rows.append(r)
    o=mem(rows,m)
    if ribs:
        for b,t in zip(base,tips):spike(V(b),V(t)-V(b),(V(t)-V(b)).length*1.06,.022,mat=MT['chitin2'])
    return o
def claw(h,d,s,m=None,n=4,up=(0,0,1)):
    h=V(h);d=V(d).normalized();sd=d.cross(V(up)).normalized();
    for i in range(n):
        a=(i/(n-1)-.5)*1.5;e=(d*math.cos(a)+sd*math.sin(a)).normalized();k=h+e*.16*s;q=h+e*.34*s+V((0,0,-.03*s));tube([h,k,q],[.05*s,.042*s,.03*s],8,m or MT['chitin2']);spike(q,e+V((0,0,-.35)),.20*s,.03*s,V((0,0,-.05*s)))
def feeler(p,d,l,r,cur=.3,tip=True):
    p=V(p);d=V(d).normalized();a=[];q=p.copy();x=V((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.2,1)))*cur
    for i in range(7):a.append(q.copy());q+=d*l/6;d=(d+x*.35+V((R.uniform(-.2,.2),R.uniform(-.2,.2),R.uniform(-.1,.2)))*cur).normalized()
    tube(a,[r*(1-i/6.6) for i in range(7)],8,MT['chitin2'])
    if tip:ball(a[-1],r*.55,mat=MT['glow'],seg=12);tube(a[-2:]+[a[-1]+d*l*.03],[r*.30,r*.25,r*.1],6,MT['glow'])
def teeth(c,w,d,n,l,r,sgn):
    for i in range(n):
        a=(i/(n-1)-.5)*2.3;spike((c[0]+math.sin(a)*w,c[1]-math.cos(a)*d,c[2]),(math.sin(a)*.25,-.25,sgn),l*R.uniform(.65,1.2),r)
def mossy(m):
    n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket;g=n.new('ShaderNodeNewGeometry');s=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Normal'],s.inputs[0]);no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.2;no.inputs['Detail'].default_value=6;l.new(g.outputs['Position'],no.inputs['Vector']);a=n.new('ShaderNodeMath');a.operation='ADD';l.new(s.outputs['Z'],a.inputs[0]);l.new(no.outputs['Fac'],a.inputs[1]);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.96;r.color_ramp.elements[1].position=1.0;sc=n.new('ShaderNodeMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=.86;l.new(a.outputs[0],sc.inputs[0]);l.new(sc.outputs[0],r.inputs[0]);x=n.new('ShaderNodeMixRGB');x.inputs[2].default_value=(.13,.17,.03,1);l.new(r.outputs[0],x.inputs[0]);l.new(src,x.inputs[1]);l.new(x.outputs[0],p.inputs['Base Color']);return m
# ---------------------------------------------------------------- CRYPT
def spiderling():
    D=imp('dweller.glb',lambda o:o.name=='dweller')
    base=D[0];setm(base,mat('pl',(.09,.13,.13),(.24,.30,.29),.35,.35,9,CY,.5,14,(.42,.46,.42)))
    for v in base.data.vertices:
        k=max(0,min(1,(v.co.y-.05)/.1));v.co.x*=1+.25*k;v.co.z*=1+.2*k
    for(x,y,z,r,s)in((.62,.25,0,.5,.72),(-.58,.1,0,-.6,.8),(.05,.75,0,2.4,.6)):
        o=base.copy();o.data=base.data;link(o);o.location=(x,y,z);o.rotation_euler=(0,0,r);o.scale=(s,s,s)
    for i in range(6):a=R.uniform(0,6.28);ball((math.cos(a)*.75,.25+math.sin(a)*.6,.06),(.07,.07,.09),mat=MT['pale'],seg=16)
def brood_mother():
    D=imp('dweller.glb',lambda o:o.name=='dweller')[0];bb=[v.co.copy() for v in D.data.vertices];ab=[v for v in bb if v.y>.08 and abs(v.x)<.12 and v.z>.02];c=sum(ab,V())/len(ab)
    for v in D.data.vertices:
        k=max(0,min(1,(v.co.y-.03)/.09));k=k*k*(3-2*k);w=max(0,1-max(0,(abs(v.co.x)-.13)/.08));k*=w;v.co=v.co.lerp(c+(v.co-c)*2.35+V((0,.15,.10)),k)
    c=c+V((0,.17,.11))
    for i in range(34):
        a=R.uniform(0,6.28);b=R.uniform(.15,1.35);d=V((math.cos(a)*math.cos(b)*.9,math.sin(a)*math.cos(b),math.sin(b)));spike(c+V((d.x*.23,d.y*.27,d.z*.22)),d+V((0,.35,0)),R.uniform(.05,.14),.014,V((0,.04,.02)))
    for i in range(20):
        a=R.uniform(-.6,3.7);d=V((math.cos(a)*.24,math.sin(a)*.27,R.uniform(-.12,.06)));ball(c+d,R.uniform(.024,.045),mat=MT['glow'],seg=16)
    hd=min(bb,key=lambda v:v.y if abs(v.x)<.03 and v.z>.0 else 9)
    for i in range(7):
        a=(i/6-.5)*2.;spike(V((math.sin(a)*.05,-.13,.13)),(math.sin(a)*.9,-.15,1),.24-.10*abs(a),.014,V((math.sin(a)*.06,.10,.02)))
    for i in range(6):feeler((R.uniform(-.1,.1),R.uniform(-.02,.12),.2),(R.uniform(-.7,.7),.5,.8),.34,.009,.5)
def stone_watcher():
    st=mossy(mat('sw',(.10,.105,.10),(.24,.245,.225),.85,.75,3.2,CY,veins=.011,ss=1.35,edge=(.40,.40,.35),gs=5));P=[tube([(0,.10,.9),(0,.16,1.6),(0,.02,2.3),(0,-.25,2.7)],[.34,.42,.56,.30]),ball((0,-.52,2.72),(.34,.44,.40),(.25,0,0)),tube([(0,-.05,2.95),(0,-.55,3.12),(0,-.98,2.86)],[.20,.20,.09])]
    for s in(-1,1):
        P+=[ball((s*.60,-.02,2.45),(.34,.32,.30)),tube([(s*.62,-.02,2.42),(s*.98,.02,1.75),(s*.92,-.28,1.20)],[.20,.155,.14]),tube([(s*.92,-.28,1.20),(s*.95,-.62,.75),(s*.88,-.80,.42)],[.15,.17,.17]),tube([(s*.22,.12,1.1),(s*.38,-.12,.66),(s*.32,.10,.12)],[.24,.19,.17]),box((s*.33,-.06,.10),(.36,.58,.22))]
        for i in range(4):a=(i-1.5)*.42;h=V((s*.88+math.sin(a)*.13,-.86,.40));d=V((math.sin(a),-.35,-1)).normalized();P+=[tube([h,h+d*.20,h+d*.34+V((0,.05,-.02))],[.075,.062,.03])]
    P+=[tube([(0,.10,1.7),(0,.10,1.1),(0,.06,.55),(0,.04,.10)],[.40,.47,.56,.70])]
    for i in range(13):a=i*.483;P.append(tube([(math.cos(a)*.40,.08+math.sin(a)*.36,1.5),(math.cos(a)*.56,.06+math.sin(a)*.52,.7),(math.cos(a)*.74,.04+math.sin(a)*.70,-.02+.16*(i%3==0))],[.05,.085,.05]))
    P+=[tube([(0,.42,2.35),(0,.10,3.02),(0,-.42,3.20),(0,-.86,3.10)],[.22,.25,.24,.12])]
    fuse(P,.022,2,st,.035,3.4)
    ball((0,-.80,2.66),(.24,.16,.25),(.25,0,0),MT['chitin2'])
    for s in(-1,1):torus((s*.115,-.925,2.72),.085,.024,(1.35,0,s*.15),st,24);ball((s*.115,-.945,2.72),(.070,.035,.070),mat=MT['glow'],seg=20)
    for i in range(9):a=(i/8-.5)*1.9;spike((math.sin(a)*.44,.34,2.5-.18*abs(i-4)*.5),(math.sin(a)*.8,.8,.75),R.uniform(.40,.75),.07,V((0,.06,.10)),st)
    for i in range(10):feeler((R.uniform(-.5,.5),.30,R.uniform(1.6,2.5)),(R.uniform(-.8,.8),.9,R.uniform(-.3,.5)),R.uniform(.4,.7),.022,.5,i%2==0)
    tube([(.90,-.86,.38),(.93,-.95,.20)],.018,6,MT['iron']);cyl((.95,-.98,.08),.10,.05,mat=MT['brass'],seg=6);cyl((.95,-.98,-.02),.06,.15,mat=MT['iron'],seg=8);cyl((.95,-.98,-.11),.11,.05,mat=MT['brass'],seg=6)
def night_moth():
    b=[ball((0,0,0),(.20,.30,.20)),ball((0,-.30,.05),(.145,.14,.135)),tube([(0,.15,0),(0,.5,-.10),(0,.85,-.28),(0,1.1,-.5)],[.17,.19,.13,.03])];body=fuse(b,.018,3,MT['chitin'],.016,6)
    for i in range(70):
        a=R.uniform(0,6.28);y=R.uniform(-.28,.12);spike((math.cos(a)*.17,y,math.sin(a)*.16),(math.cos(a),.9,math.sin(a)),R.uniform(.08,.16),.014,mat=MT['chitin2'])
    wm=mat('wing',(.016,.030,.036),(.06,.095,.10),.6,.5,5,CY,.45,3.2,(.20,.22,.20));
    for s in(-1,1):
        B=[(s*.12,-.16+.05*i,.10) for i in range(6)];T=[(s*.95,-.95,.75),(s*1.55,-.62,.80),(s*1.72,-.10,.62),(s*1.45,.30,.42),(s*1.05,.46,.26),(s*.6,.42,.14)];fan(B,T,wm,.30)
        B=[(s*.11,.10+.05*i,.04) for i in range(5)];T=[(s*1.05,.42,.10),(s*1.15,.85,-.10),(s*.90,1.22,-.28),(s*.60,1.55,-.5),(s*.28,.95,-.2)];fan(B,T,wm,.35)
        for(x,y,z,r)in((1.18,-.38,.70,.10),(.80,.78,-.03,.07)):ball((s*x,y,z+.02),(r,r,.03),(.3,s*-.35,0),MT['glow'],24);ball((s*x,y,z+.045),(r*.55,r*.55,.03),(.3,s*-.35,0),MT['chitin2'],16)
        P=[V((s*.07,-.40,.14)),V((s*.20,-.62,.34)),V((s*.42,-.78,.46)),V((s*.62,-.80,.48))];tube(P,[.02,.016,.012,.006],6,MT['chitin2'])
        for k in range(12):
            u=.15+k/13;p=P[0].lerp(P[1],u*2) if u<.5 else P[1].lerp(P[3],u*2-1)
            for q in(-1,1):spike(p,(s*.3,-.55,q*.9),.16*(1.1-u),.007,mat=MT['bone'])
        ball((s*.085,-.405,.075),(.05,.05,.065),mat=MT['glow'],seg=20)
        for y in(-.15,0,.14):tube([(s*.12,y,-.10),(s*.34,y-.05,-.24),(s*.36,y-.12,-.46),(s*.28,y-.2,-.60)],[.028,.022,.016,.005],6,MT['chitin2'])
    teeth((0,-.38,-.05),.06,.06,6,.09,.010,-1)
# ---------------------------------------------------------------- DROWNED
def pale_swimmer():
    S=[(0,-1.15,.30),(0,-.85,.34),(0,-.45,.26),(0,0,.14),(0,.5,.10),(0,1.1,.20),(0,1.75,.05),(0,2.3,.22)];P=[tube(S,[.10,.12,.24,.20,.15,.11,.06,.015])]
    P+=[ball((0,-1.32,.34),(.15,.27,.125)),ball((0,-1.34,.20),(.11,.22,.05),(.22,0,0))]
    for s in(-1,1):
        P+=[tube([(s*.16,-.55,.28),(s*.48,-.80,.12),(s*.60,-1.25,-.22)],[.10,.072,.052]),tube([(s*.60,-1.25,-.22),(s*.50,-1.65,-.28),(s*.42,-2.0,-.18)],[.056,.046,.036]),tube([(s*.12,.20,.10),(s*.26,.62,-.14),(s*.20,1.15,-.20)],[.09,.065,.035]),tube([(s*.20,1.15,-.20),(s*.26,1.5,-.16)],[.035,.02])]
    for i in range(7):
        y=-.50+i*.10
        for s in(-1,1):P.append(tube([(0,y,.38-.02*i),(s*.20,y+.02,.27),(s*.16,y+.06,.07)],[.02,.026,.014]))
    fuse(P,.018,3,MT['pale'],.012,5);skin=mat('fin',(.06,.14,.15),(.16,.26,.26),.3,.3,6,CY,.5,7,(.45,.50,.46))
    for s in(-1,1):
        claw((s*.42,-2.0,-.18),(-s*.1,-1,-.1),1.15);fan([(s*.60,-1.22,-.22),(s*.55,-1.42,-.26),(s*.50,-1.62,-.28)],[(s*.95,-1.0,-.42),(s*.90,-1.25,-.48),(s*.74,-1.5,-.46)],skin)
        ball((s*.095,-1.47,.38),.036,mat=MT['glow'],seg=20);fan([(s*.26,1.5,-.16),(s*.24,1.4,-.17),(s*.22,1.3,-.19)],[(s*.62,1.95,-.22),(s*.38,2.05,-.28),(s*.16,1.95,-.28)],skin)
        for k in range(3):feeler((s*.1,-1.1+.1*k,.40),(s*.7,.9,.55),.75,.017,.4)
    teeth((0,-1.36,.25),.10,.20,11,.085,.012,-1);teeth((0,-1.36,.22),.09,.19,10,.07,.011,1)
    fan([(0,-.75+.28*i,.42-.045*i) for i in range(7)],[(0,-.55+.33*i,.82-.07*i) for i in range(7)],skin);fan([(0,1.6,.10),(0,1.85,.08),(0,2.1,.15),(0,2.3,.2)],[(0,1.95,.70),(0,2.45,.72),(0,2.72,.34),(0,2.55,-.22)],skin)
def lantern_jaw():
    P=[ball((0,.10,.15),(.72,.92,.68)),tube([(0,.7,.12),(0,1.2,.12),(0,1.65,.16)],[.44,.24,.08]),ball((0,-.52,.42),(.60,.48,.32)),ball((0,-.72,-.28),(.66,.62,.17),(.30,0,0)),tube([(-.60,-.15,-.05),(-.66,-.6,-.30),(-.36,-1.18,-.36),(0,-1.34,-.36),(.36,-1.18,-.36),(.66,-.6,-.30),(.60,-.15,-.05)],[.13,.12,.10,.09,.10,.12,.13])]
    fuse(P,.03,4,MT['chitin'],.05,3.2);ball((0,-.55,.03),(.50,.48,.24),mat=MT['gum']);skin=mat('fin',(.02,.05,.055),(.07,.13,.13),.35,.4,5,CY,.6,5,(.30,.34,.30))
    teeth((0,-.55,-.22),.52,.72,13,.42,.036,1);teeth((0,-.50,.24),.50,.48,12,.34,.030,-1)
    L=[V((0,-.45,.72)),V((0,-.72,1.30)),V((0,-1.35,1.52)),V((0,-1.72,1.22)),V((0,-1.76,1.0))];tube(L,[.055,.040,.028,.020,.014],8,MT['chitin2'])
    for z in(.98,.66):cyl((0,-1.76,z),.13,.035,mat=MT['brass'],seg=6);
    cyl((0,-1.76,.82),.085,.27,mat=MT['ember'],seg=12);spike((0,-1.76,.99),(0,0,1),.09,.05,mat=MT['brass'])
    for i in range(6):a=i*1.047;tube([(math.cos(a)*.115,-1.76+math.sin(a)*.115,.66),(math.cos(a)*.115,-1.76+math.sin(a)*.115,.98)],.010,6,MT['brass'])
    for s in(-1,1):
        ball((s*.46,-.78,.52),.085,mat=MT['glow'],seg=24);ball((s*.40,-.60,.66),.045,mat=MT['glow'],seg=16);fan([(s*.66,0,.05),(s*.68,.14,.0),(s*.66,.28,-.05),(s*.6,.40,-.10)],[(s*1.20,.12,.30),(s*1.38,.46,.06),(s*1.25,.78,-.22),(s*.95,.88,-.36)],skin)
        for k in range(5):feeler((s*(.2+.08*k),-1.0+.14*k,-.44),(s*.35,-.1,-1),.55,.02,.45)
    fan([(0,-.1+.22*i,.80-.04*i*i) for i in range(5)],[(0,.10+.28*i,1.28-.10*i) for i in range(5)],skin);fan([(0,1.5,.30),(0,1.62,.18),(0,1.66,.10),(0,1.55,.0)],[(0,2.05,.85),(0,2.30,.42),(0,2.28,-.08),(0,1.95,-.52)],skin)
    for i in range(16):
        a=R.uniform(.3,2.84);y=R.uniform(-.2,.8);r=.70*math.sqrt(max(.1,1-((y-.1)/.95)**2));spike((math.cos(a)*r,y,.15+math.sin(a)*r*.93),(math.cos(a),.8,math.sin(a)),R.uniform(.12,.26),.035)
def bell_diver():
    P=[tube([(0,0,.95),(0,0,1.35),(0,.03,1.72),(0,0,1.95)],[.25,.31,.33,.22])]
    for s in(-1,1):P+=[tube([(s*.15,0,1.0),(s*.19,-.03,.55),(s*.20,.02,.16)],[.165,.135,.13]),tube([(s*.30,0,1.80),(s*.52,-.06,1.42),(s*.56,-.30,1.02)],[.15,.115,.10])]
    fuse(P,.022,3,MT['cloth'],.035,4)
    ball((0,-.02,2.24),(.285,.285,.30),mat=MT['brass'],seg=40);cyl((0,0,1.97),.30,.10,mat=MT['brass']);cyl((0,0,1.89),.37,.07,mat=MT['brass'])
    for(a,z)in((0,2.25),(1.35,2.27),(-1.35,2.27)):
        d=V((math.sin(a),-math.cos(a),0));c=V((0,-.02,z))+d*.27;q=d.to_track_quat('Z','Y').to_euler();cyl(c,.135,.05,q,MT['brass']);cyl(c+d*.022,.105,.03,q,MT['glow'],bev=0)
        for k in(-.05,.05):sd=V((d.y,-d.x,0));tube([c+d*.05+sd*k+V((0,0,-.12)),c+d*.05+sd*k+V((0,0,.12))],.011,6,MT['brass'])
    for i in range(10):a=i*.628;ball((math.cos(a)*.335,math.sin(a)*.335,1.93),.025,mat=MT['brass'],seg=12)
    for s in(-1,1):
        cyl((s*.20,-.04,.07),.155,.14,mat=MT['iron']);ball((s*.20,-.20,.07),(.14,.17,.085),mat=MT['iron']);claw((s*.56,-.30,1.0),(0,-.45,-1),1.3,up=(0,1,0))
    cyl((0,0,1.16),.29,.09,mat=MT['iron'])
    for i in range(6):box((math.cos(i*1.047)*.30,math.sin(i*1.047)*.30,1.12),(.10,.05,.17),(0,0,i*1.047+1.57),MT['iron'],.02)
    for i in range(11):a=R.uniform(-.2,3.4);feeler((math.cos(a)*.26,math.sin(a)*.22,R.uniform(1.5,1.95)),(math.cos(a),math.sin(a)*1.2,R.uniform(-.1,.7)),R.uniform(.7,1.15),.045,.55)
    for i in range(8):feeler((R.uniform(-.2,.2),-.24,2.0),(R.uniform(-.6,.6),-.7,-.8),.42,.022,.5)
    for i in range(16):a=R.uniform(0,6.28);z=R.uniform(.2,1.9);ball((math.cos(a)*.27,math.sin(a)*.27,z),(.05,.05,.04),mat=MT['coral'],seg=10)
    c=[V((.56,-.42,.72)),V((.72,-.55,.35)),V((.9,-.7,.05))]
    for i in range(9):
        u=i/8;p=(c[0].lerp(c[1],u*2) if u<.5 else c[1].lerp(c[2],u*2-1));torus(p,.055,.017,(1.57*(i%2),.5,0),MT['iron'],16)
    tube([(.95,-.72,.06),(1.25,-.95,.10)],.035,8,MT['iron']);tube([(1.15,-1.18,.12),(1.32,-.98,.06),(1.48,-.72,.16)],[.02,.05,.02],8,MT['iron'])
def ribbon_eel():
    cyl((0,0,1.1),.42,2.2,mat=mossy(MT['stone']),seg=10,bev=.03);cyl((0,0,.10),.60,.22,mat=MT['stone'],seg=10);
    for i in range(9):box((R.uniform(-.25,.25),R.uniform(-.25,.25),2.2),(R.uniform(.2,.4),R.uniform(.2,.35),R.uniform(.1,.35)),(R.uniform(-.4,.4),R.uniform(-.4,.4),R.uniform(0,3)),MT['stone'])
    P=[];n=34
    for i in range(n):u=i/(n-1);a=u*15.2+.6;r=.60+.06*math.sin(u*9);P.append(V((math.cos(a)*r,math.sin(a)*r,.16+u*2.0)))
    e=P[-1];P+=[e+V((-.02,-.32,.22)),e+V((-.05,-.72,.34)),e+V((-.02,-1.1,.24))]
    m=len(P);rad=[.02+.135*min(1,i/9) for i in range(m)];body=fuse([tube(P,rad),ball(P[-1]+V((0,-.16,.04)),(.15,.28,.115)),ball(P[-1]+V((0,-.16,-.09)),(.12,.25,.05),(.25,0,0))],.02,3,MT['chitin'],.014,6)
    skin=mat('fin',(.05,.13,.14),(.14,.26,.26),.3,.3,6,CY,.7,6,(.35,.42,.40));B=[];T=[]
    for i in range(4,m,2):o=V((P[i].x,P[i].y,0)).normalized() if i<n else V((0,0,0));B.append(P[i]+o*rad[i]*.8+V((0,0,rad[i]*.5)));T.append(P[i]+o*(rad[i]+.20)+V((0,0,.20)))
    fan(B,T,skin);h=P[-1]
    for s in(-1,1):ball(h+V((s*.10,-.26,.10)),.034,mat=MT['glow'],seg=16);feeler(h+V((s*.10,0,.08)),(s*.8,.5,.7),.6,.02,.5);feeler(h+V((s*.08,-.35,-.1)),(s*.6,-.6,-.5),.45,.014,.5)
    teeth(h+V((0,-.20,-.03)),.095,.19,11,.09,.011,-1);teeth(h+V((0,-.20,-.06)),.085,.18,10,.075,.010,1)
def shell_back():
    sh=fuse([ball((0,.10,.50),(.80,.72,.52)),ball((.1,.3,.72),(.45,.42,.34)),ball((-.3,-.05,.66),(.36,.36,.3)),box((0,.1,.3),(1.3,1.1,.3))],.035,3,mossy(MT['shell']),.11,2.2);fuse([ball((0,-.35,.30),(.52,.45,.20)),ball((0,.1,.24),(.66,.62,.17))],.03,3,MT['chitin'],.02,5)
    for i in range(15):a=R.uniform(0,6.28);b=R.uniform(.5,1.3);d=V((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)));spike((d.x*.60,.1+d.y*.55,.5+d.z*.42),d,R.uniform(.12,.26),.045)
    for i in range(9):
        a=R.uniform(0,6.28);p=V((math.cos(a)*.35,.1+math.sin(a)*.35,.98));cyl(p+V((0,0,.05)),.022,.16,mat=MT['bone'],seg=8);ball(p+V((0,0,.14)),(.08,.08,.045),mat=MT['glow'] if i%2 else MT['red'],seg=14)
    for s in(-1,1):
        for k in range(4):
            y=-.10+.22*k;f=(k-1.3)*.28;tube([(s*.50,y,.26),(s*.98,y+f*.6,.58),(s*1.26,y+f,.30),(s*1.36,y+f*1.2,.0)],[.085,.07,.045,.012],8,MT['chitin']);spike((s*.98,y+f*.6,.60),(s*.4,0,1),.15,.03)
        tube([(s*.44,-.48,.28),(s*.86,-.80,.40),(s*.72,-1.15,.34)],[.11,.10,.12],8,MT['chitin']);g=1.3 if s>0 else .95;fuse([ball((s*.66,-1.34,.36),(.17*g,.28*g,.15*g),(0,0,s*.25)),tube([(s*.72,-1.45,.38),(s*.76,-1.72,.42),(s*.58,-1.92,.38)],[.12*g,.085*g,.015]),tube([(s*.56,-1.42,.34),(s*.42,-1.66,.34),(s*.52,-1.88,.36)],[.09*g,.06*g,.012])],.02,3,MT['chitin'],.012,6)
        for q in range(5):spike((s*(.60-.02*q),-1.55-.07*q,.38),(-s*.8,0,0),.06,.016)
        tube([(s*.14,-.70,.38),(s*.17,-.86,.56)],[.03,.022],6,MT['chitin2']);ball((s*.17,-.88,.59),.055,mat=MT['glow'],seg=16);feeler((s*.07,-.76,.30),(s*.5,-1,.35),.7,.014,.35)
    for i in range(8):feeler((R.uniform(-.16,.16),-.78,.22),(R.uniform(-.4,.4),-.5,-.8),.22,.018,.4,False)
def tide_mother():
    bpy.ops.mesh.primitive_plane_add(size=7.4,location=(0,0,0));w=bpy.context.object;w.data.materials.append(MT['water'])
    mat('chb',(.010,.022,.028),(.035,.075,.080),.3,.6,4,CY,.35,3.2,(.16,.20,.19));MT['chitin']=MT['chb'];ball((0,-1.02,.33),(.72,.34,.34),mat=MT['gum']);teeth((0,-.62,.60),.72,.78,13,.42,.05,-1);teeth((0,-.62,.02),.70,.80,12,.36,.05,1)
    fuse([ball((0,.6,.2),(1.55,1.8,1.55)),ball((0,-.55,.25),(1.05,.8,.62)),tube([(-1.0,0,.9),(0,-.75,1.2),(1.0,0,.9)],[.2,.34,.2])],.055,5,MT['chitin'],.09,1.6)
    for s in(-1,1):
        for(x,y,z,r)in((.50,-.93,.68,.15),(.84,-.52,.82,.11),(.30,-1.05,.98,.085),(1.05,-.10,.96,.08),(.68,-.50,1.16,.06)):ball((s*x,y,z),r,mat=MT['glow'],seg=24);torus((s*x,y-.02,z),r*1.1,r*.28,(1.4,0,s*.4),MT['chitin2'],20)
    for i in range(11):a=(i/10-.5)*2.6;spike((math.sin(a)*1.25,.35-math.cos(a)*.35,1.35+.35*math.cos(a)),(math.sin(a),.25,1.1),1.15-.35*abs(a),.10,V((math.sin(a)*.25,.45,.1)))
    for i in range(9):
        a=.62+i*.63;c=V((math.sin(a)*3.0,-math.cos(a)*2.5+.5,0))*R.uniform(.85,1.15);o=V((math.sin(a),-math.cos(a),0));h=R.uniform(1.1,2.5);sd=V((o.y,-o.x,0))*R.choice((-1,1));Q=[c+V((0,0,-.4)),c+V((0,0,h*.45))+sd*.15,c+V((0,0,h*.95))+o*.15,c+V((0,0,h))-o*.45+sd*.3,c+V((0,0,h*.72))-o*.85+sd*.5,c+V((0,0,h*.62))-o*.65+sd*.75];tube(Q,[.30,.25,.18,.12,.07,.015],10,MT['chitin'])
        for k in range(7):u=k/7;p=Q[1].lerp(Q[2],u) if u<.55 else Q[2].lerp(Q[3],(u-.55)*2.2);ball(p-o*.20*(1-u*.45),.05*(1-u*.4),mat=MT['glow'],seg=10)
    for i in range(10):feeler((R.uniform(-.7,.7),-1.15,.35),(R.uniform(-.5,.5),-.8,-.3),.75,.05,.45)
    h=V((2.5,-3.9,0));cyl(h+V((0,0,.16)),.07,.34,mat=MT['red'],seg=10);ball(h+V((0,0,.40)),.07,mat=MT['bone'],seg=12)
A=dict(spiderling=(28,24),stone_watcher=(28,8),night_moth=(28,52),brood_mother=(32,20),pale_swimmer=(42,18),lantern_jaw=(38,10),bell_diver=(24,8),ribbon_eel=(28,12),shell_back=(28,20),tide_mother=(14,13))
if __name__=='__main__':
    for n in(sys.argv[1:] or A):
        try:reset();mats();globals()[n]();render(n,*A[n],cz=.0)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAIL',n,e)
