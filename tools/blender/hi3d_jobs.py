import json,glob
def cnt(n):
    d=open(f'/home/claude/survival-/models/{n}.glb','rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);return {m['name']:j['accessors'][m['primitives'][0]['indices']]['count']//3 for m in j['meshes']}
import numpy as np
J=[]
for p in sorted(glob.glob('hi/*.npz')):
    kit=str(np.load(p)['kit']);n=p[3:-4].split('_',1)[1][len(kit)+1:];kit='treekit' if kit=='Hi' else kit;C=cnt(kit);t=C[n];f=C.get(n+'_far',0);px=1024;mi=20
    if kit=='treekit':t=3000 if t<2500 else 4600;f=int(f*1.15);mi=12
    elif kit=='plantkit':t=1200 if n.startswith(('log','rock','succ')) else 2000 if n.startswith(('fern','bush','shrub','tree','lup','flowers')) else 1500;mi=8
    elif kit=='cliffkit':t=1800
    elif kit=='buildkit':t=t if n.startswith('log_') and t<900 else min(5000,t*2);f=int(f*1.2)
    elif kit=='cabinkit':t=min(5000,int(t*1.8));mi=12
    elif kit=='furnkit':t=min(8000,t*2)
    elif kit=='dronekit':t={'drone':8000,'controller':3000}.get(n,1200);px=2048;mi=12
    J.append((['dronekit','plantkit','cliffkit','buildkit','cabinkit','furnkit','treekit'].index(kit),p,t,f,px,mi,kit,n))
J.sort();open('jobs.txt','w').write('\n'.join(f'{p} {t} {f} {px} {mi}' for _,p,t,f,px,mi,_,_ in J)+'\n');json.dump([[k,n,p[3:-4]] for _,p,_,_,_,_,k,n in J],open('jobs.json','w'))
for x in J[::9]:print(x)
print(len(J))
