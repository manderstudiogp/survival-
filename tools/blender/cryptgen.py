"""Jan 1 b: the Root Crypt, second build. Same rooms as hallkit.py (stairs, nave with a stream, crystal grotto, shrine, round sanctum), but made for the owner's models: his root pillars, gate arch and door, tomb, wall of five marks
and egg clusters stand in the room while the light is painted, so their shadows lie on the floor and the walls. python3 tools/blender/cryptgen.py [prev] -> models/crypt0.glb + crypt0_color.webp (hall_0, lever_0)
PROPS below is also the list the game places them by (HALLS in index.html)."""
import os,sys,json
_h=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hallkit.py')).read();D_=os.path.dirname(os.path.abspath(__file__))
def rep(a,b,n=1):
    global _h
    assert _h.count(a)==n,(_h.count(a),a[:90]);_h=_h.replace(a,b)
_h=_h.replace("os.path.dirname(os.path.abspath(__file__))","D_")
rep("        for x in(-3.5,3.5):pillar(x,z,H+.9)","        pass")
a=_h.index("    root([(-1.2,H+2.6,9.5)");b=_h.index("    for i in range(16):x,z=u(-3,3),u(-4,14)")
_h=_h[:a]+""""""+_h[b:]
rep("[(4.4,7.6,3.5)]","[(4.85,7.15,3.9)]") if "[(4.4,7.6,3.5)]" in _h else None
for o,n in(("(-1.6,0,-6),(1.6,0,-6),(1.6,0,-7),(-1.6,0,-7)","(-1.15,0,-6),(1.15,0,-6),(1.15,0,-7),(-1.15,0,-7)"),("wallq((-1.6,-6),(-1.6,-6.9),0,3.5,(0,1,-6.4));wallq((1.6,-6),(1.6,-6.9),0,3.5,(0,1,-6.4))","wallq((-1.15,-6),(-1.15,-6.9),0,3.9,(0,1,-6.4));wallq((1.15,-6),(1.15,-6.9),0,3.9,(0,1,-6.4))")):rep(o,n)
# sanctum: no platform, no small Watcher; candles round the tomb
a=_h.index("    for r,y in((2.6,.18),(2.0,.36)):tube([(0,0,-15.6)");b=_h.index("    root([(3.0,7.6,-15)")
_h=_h[:a]+"""    light((0,2.5,-12.9),FIREC,150,.25);[cndl(math.sin(k*.785)*2.25,0,-13.2+math.cos(k*.785)*2.9,u(.14,.42),18 if k%2 else 0) for k in range(8)];[cndl(x,0,-17.9+u(-.1,.1),u(.12,.34),16 if i%2 else 0) for i,x in enumerate((-2.3,-1.5,-.7,.7,1.5,2.3))]
"""+_h[b:]
a=_h.index("    for i in range(5):t=i/4;quad([(-8.9+i*.52");b=_h.index("    A0=(0,2,-13)");_h=_h[:a]+_h[b:]
a=_h.index("    root([(3.0,7.6,-15)");b=_h.index("    # ---------- the Drowned Temple");_h=_h[:a]+_h[b:]
rep("piece(nm);NOW['shell']","if nm!='hall_0':break\n    piece(nm);NOW['shell']")
# only the lever of the movers
a=_h.index("def movers():");b=_h.index("    piece('lever_0'");c=_h.index("    piece('chest_0'");d=_h.index("SHELL={}");_h=_h[:a]+"def movers():\n"+_h[b:c]+_h[d:]
PI=[(x,z) for z in(12.6,8.0,1.4,-3.4) for x in(-3.5,3.5)]
# name, x, y, z, turn about y, (width, height, depth) factors of a model that is 1 high
PROPS=[['root_pillar',x,-.12,z,[.3,2.2,4.0,5.3,1.1,3.0,.7,4.6][i],[4.3,8.55,4.3]] for i,(x,z) in enumerate(PI)]
PROPS+=[['crypt_arch',0,-.05,-5.72,0,[4.75,4.95,3.2]],['tomb',0,0,-13.2,0,[1.62,1.5,1.62]],['memory_wall',0,0,-18.25,0,[2.75,2.75,2.75]],
 ['spider_eggs',-4.75,-.08,14.5,.7,[1.5,1.3,1.5]],['spider_eggs',4.7,-.06,9.9,-1.2,[1.05,.95,1.05]],['spider_eggs',-4.85,-.05,2.6,1.3,[1.2,1.05,1.2]],['spider_eggs',4.75,-.08,-4.7,-.6,[1.55,1.35,1.55]],['spider_eggs',-2.7,-.05,7.1,2.4,[.72,.62,.72]],['spider_eggs',11.0,-.05,11.2,-1.57,[1.0,.9,1.0]],['spider_eggs',4.3,5.0,13.2,.4,[1.1,.95,1.1]],['spider_eggs',-4.6,4.7,3.2,2.,[1.2,1.0,1.2]]]
json.dump(PROPS,open('/tmp/crypt_props.json','w'))
a=_h.index("lit(True,1.25) if 0 else") if "lit(True,1.25) if 0 else" in _h else _h.index("if PREV:")
OCC='''
def occ():
    import bpy
    M19='/home/claude/m19/w/';src={}
    for n,x,y,z,r,s in PROPS:
        f='unnamed_0022' if n=='crypt_arch' else n
        if f not in src:
            with bpy.data.libraries.load(M19+f+'.blend') as (A_,B_2):B_2.meshes=[q for q in A_.meshes if q.startswith('low') or q.startswith('geometry')][:1] or A_.meshes[:1]
            me=B_2.meshes[0];me.materials.clear();m=bpy.data.materials.new('o_'+f);m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(M19+f+'_color.png');nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;me.materials.append(m);src[f]=me
        ob=bpy.data.objects.new('OCC_'+n,src[f]);sc.collection.objects.link(ob);ob.location=(x,-z,y);ob.rotation_euler=(0,0,r);ob.scale=(s[0],s[2],s[1])
occ()
def stone():   # the shell's colours on real stone: grain, blotches, cracks and a worn surface
    tr=MT['wood'].node_tree;N=tr.nodes;L=tr.links;b=[q for q in N if q.type=='BSDF_DIFFUSE'][0];at=N.new('ShaderNodeVertexColor');at.layer_name='col';gm=N.new('ShaderNodeNewGeometry')
    def no(s,d=8,ty='ShaderNodeTexNoise'):q=N.new(ty);q.inputs['Scale'].default_value=s;q.inputs.get('Detail') and setattr(q.inputs['Detail'],'default_value',d);L.new(gm.outputs['Position'],q.inputs['Vector']);return q
    def ramp(o,p0,c0,p1,c1):r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=p0;e[0].color=(*c0,1);e[1].position=p1;e[1].color=(*c1,1);L.new(o,r.inputs[0]);return r.outputs[0]
    def mul(a,c,f=1.):x=N.new('ShaderNodeMixRGB');x.blend_type='MULTIPLY';x.inputs[0].default_value=f;L.new(a,x.inputs[1]);L.new(c,x.inputs[2]);return x.outputs[0]
    n1,n2,n3=no(1.1),no(7.),no(38.,4);hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.72;hs.inputs['Value'].default_value=1.12;L.new(at.outputs[0],hs.inputs['Color'])
    c=mul(hs.outputs[0],ramp(n1.outputs[0],.32,(.62,.66,.60),.68,(1.18,1.12,1.02)));c=mul(c,ramp(n2.outputs[0],.34,(.60,.58,.55),.62,(1.10,1.08,1.05)));c=mul(c,ramp(n3.outputs[0],.36,(.80,.80,.80),.60,(1.06,1.06,1.06)))
    wp=N.new('ShaderNodeMixRGB');wp.inputs[0].default_value=.10;L.new(gm.outputs['Position'],wp.inputs[1]);L.new(n2.outputs[1],wp.inputs[2]);v=N.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=1.15;L.new(wp.outputs[0],v.inputs['Vector']);ck=ramp(v.outputs[0],.0,(.25,.24,.22),.022,(1,1,1));mk=ramp(n1.outputs[0],.50,(1,1,1),.56,(0,0,0));x=N.new('ShaderNodeMixRGB');L.new(mk,x.inputs[0]);x.inputs[1].default_value=(1,1,1,1);L.new(ck,x.inputs[2]);x2=N.new('ShaderNodeMixRGB');L.new(mk,x2.inputs[0]);L.new(ck,x2.inputs[2]);x2.inputs[1].default_value=(1,1,1,1);c=mul(c,x2.outputs[0])
    # moss low down and in the damp corners
    sp=N.new('ShaderNodeSeparateXYZ');L.new(gm.outputs['Position'],sp.inputs[0]);h=ramp(sp.outputs['Z'],.0,(1,1,1),.9,(0,0,0));m=ramp(n1.outputs[0],.54,(0,0,0),.64,(1,1,1));mm=mul(h,m);y=N.new('ShaderNodeMixRGB');L.new(mm,y.inputs[0]);L.new(c,y.inputs[1]);y.inputs[2].default_value=(.10,.13,.04,1);L.new(y.outputs[0],b.inputs[0])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.05;L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
'''
_h=_h[:a]+OCC+_h[a:]
_h=_h.replace("lit(True,1.25);sc.cycles.samples=40","lit(True,1.25);stone();sc.cycles.samples=24")
_h=_h.replace("shot('h0',['hall_0','gate_0','lever_0','water_0']","shot('h0',['hall_0','lever_0']")
a=_h.index("shot('h1',");b=_h.index("lamps(BY['hall_1']);shot('h3'");c=_h.index("sys.exit()",b)
if 'two' in sys.argv:_h=_h
_h=_h[:a]+"shot('h1',['hall_0'],(0,2.6,-7.4),(0,1.4,-16));shot('h3',['hall_0','lever_0'],(-2.,4.0,15.5),(.5,.6,3),17);"+_h[c:]
a=_h.index("if not ONLY:lit(True,1.25)");_h=_h[:a]+'''lit(True,1.25);stone();lamps(BY['hall_0']);bakeim(['hall_0','lever_0'],SZ,'hall0',48,[]);soft('hall0')
exec(_src[_src.index("def dump(o"):_src.index("def far(o,r)")])
import fillsheet
Image.open('/tmp/hall0.png').convert('RGB').save('models/crypt0_color.webp',quality=92,method=6);write('crypt0',[(n,dump(BY[n]['ob'],BY[n]['off'])) for n in('hall_0','lever_0')]);fillsheet.do('crypt0',True);print('ALL DONE')
'''
exec(compile(_h,'cryptgen','exec'))
