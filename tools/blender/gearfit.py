"""gearkit: his clothes and tools moved into the hiker's own frame (same boxes as wearkit / cragkit's axe and rod).  python3 -I gearfit.py <gearkit.glb>"""
import sys,json,numpy as np
f=sys.argv[1];d=open(f,'rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);b=bytearray(d[28+k:])
def acc(i,t='<f4',c=3):q=j['accessors'][i];o=j['bufferViews'][q['bufferView']]['byteOffset'];return np.frombuffer(b,t,q['count']*c,o).reshape(-1,c) if c>1 else np.frombuffer(b,t,q['count'],o),o
def put(o,a):b[o:o+a.nbytes]=a.tobytes()
for m in j['meshes']:
    n=m['name'];base=n.replace('_far','');p=m['primitives'][0];P,op=acc(p['attributes']['POSITION']);N,on=acc(p['attributes']['NORMAL']);I,oi=acc(p['indices'],'<u2',1);P=P.astype(float).copy();N=N.astype(float).copy();I=I.reshape(-1,3).copy()
    def box(s,t):
        global P,N
        P=P*s+t;N=N/np.array(s);N/=np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
    def frame(ax,sd,org,s,t):   # ax -> -y, sd -> +z
        global P,N
        ax=ax/np.linalg.norm(ax);sd=sd-ax*(sd@ax);sd/=np.linalg.norm(sd);R=np.array([np.cross(-ax,sd),-ax,sd]);P=((P-org)@R.T)*s+t;N=N@R.T
    if base=='pack':box([.95,1,.72],[0,.80,-.27])
    elif base=='scarf':box([1.05,.98,1.25],[0,.89,.02])
    elif base=='furhat':box([1.34,1.02,1.32],[0,1.2,.02])
    elif base=='widehat':box([1,.72,1],[0,1.27,.03])
    elif base=='poncho':
        I[(P[I][:,:,1]>.43).any(1)]=0;box([1.55,1.42,2.7],[0,.70,.01])
    elif base=='axe':
        g=P[(P[:,0]>.3)].mean(0);h=P[(P[:,0]>-.02)&(P[:,0]<.08)].mean(0);ax=h-g;ax/=np.linalg.norm(ax);t=(P-g)@ax;hd=P[t>t.max()-.2];c=hd.mean(0)-g;sd=c-ax*(c@ax);frame(ax,sd,g+ax*t.min(),.74/(np.ptp(t)),[0,.09,0])
    elif base=='rod':
        ax=np.linalg.svd(P-P.mean(0),full_matrices=False)[2][0];ax*=np.sign(ax[0]);t=(P-P.mean(0))@ax;o=P.mean(0)+ax*t.min();t-=t.min();
        l0=P[(t<.12)].mean(0);l1=P[t>t.max()*.6].mean(0);a2=(l1-l0)/np.linalg.norm(l1-l0);r=(P-l0)-((P-l0)@a2)[:,None]*a2;m_=np.linalg.norm(r,axis=1);sd=r[(m_>.07)&(t<1)].mean(0);print('reel',sd.round(3),((m_>.07)&(t<1)).sum());frame(a2,sd,l0-a2*.06,2.04/t.max(),[0,.13,0])
    put(op,P.astype(np.float32));put(on,N.astype(np.float32));put(oi,I.astype(np.uint16));a=j['accessors'][p['attributes']['POSITION']];a['min']=P.min(0).tolist();a['max']=P.max(0).tolist()
    if n==base:print(n,P.min(0).round(2),P.max(0).round(2))
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);open(f,'wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(b)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(b).to_bytes(4,'little')+b'BIN\0'+bytes(b))
