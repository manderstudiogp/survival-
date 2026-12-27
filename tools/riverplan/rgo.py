from rplan import *
nr=lambda *k:[p for n,p in NM if n in k]
U=[p for n,p in NM if not n]
RV.append(go('Redwood River',[(-104,-6),(-112,-46),(-135,-80),(-140,-112)],[U[0]]))
RV.append(go('Long Bend River',[(-92,37),(-126,56),(-150,92),(-186,96)],[U[3]]))
RV.append(go('Ember River',[(70,80),(104,82),(140,104),(188,92)],[U[2]]))
RV.append(go('Heron Creek',[(96,-108),(140,-108),(140,-150),(120,-184)],[U[1],U[7]]))
RV.append(go('Giant\'s Run',[(-22,-112),(-38,-140),(-52,-168),(-40,-192)],nr('Giant pass','North Shore Trail')))
M=base();C=(200,110,30)
for r in RV:
    q=np.array([P(*p) for p in r['P']],np.int32);cv2.polylines(M,[q],False,(255,255,255),17,cv2.LINE_AA);cv2.polylines(M,[q],False,C,11,cv2.LINE_AA)
    for x in r['X']:cv2.circle(M,P(*x),12,(255,255,255),-1,cv2.LINE_AA);cv2.circle(M,P(*x),9,(40,60,200),-1,cv2.LINE_AA)
for r in RV:m=r['P'][len(r['P'])//2];tx(M,r['name'],m[0],m[1]-5,(150,60,10),.95)
tx(M,'CAMP',*D['fire'],k=1);tx(M,'GIANT',5,-98,k=.8);tx(M,'WATCHER VILLAGE',*D['V'],k=.6);tx(M,'BIG LAKE',-113,-133,k=.8);tx(M,'giant log',D['log']['x'],D['log']['z'],k=.6)
[cv2.arrowedLine(M,P(*r['P'][int(len(r['P'])*.42)]),P(*r['P'][int(len(r['P'])*.42)+3]),(255,255,255),4,cv2.LINE_AA,tipLength=.7) for r in RV];json.dump([dict(name=r['name'],P=r['P'].tolist(),wl=r['wl'].tolist()) for r in RV],open('rivers.json','w'));cv2.imwrite('/home/claude/river-plan.jpg',M[40:1960,20:1960],[1,88]);cv2.imwrite('c2.jpg',cv2.resize(M,(1400,1400),interpolation=cv2.INTER_AREA))
