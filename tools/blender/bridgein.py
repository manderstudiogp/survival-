t=open('/home/claude/survival-/tools/blender/campin.py').read().split("print([len(s[2]) for s in S])")[0].replace('models/campkit.glb','models/bridgekit.glb').replace("src('campsrc',.004)","src('bridgesrc',.0)");exec(t)
print(len(S),[len(s[2]) for s in S])
S=S[:12];C=[]
for m in j['meshes']:
    T=pos(m);r=[]
    for q,s in enumerate(S):e=fit(s[0],T);r.append((e[0]/np.ptp(T,0).max(),q,e))
    C.append((m['name'][7:],r,T));print(m['name'],[(round(x[0],4),x[1]) for x in sorted(r,key=lambda t:t[0])[:3]],flush=True)
from scipy.optimize import linear_sum_assignment as LS
K=np.array([[x[0] for x in c[1]] for c in C]);_,a=LS(K)
for (nm,r,T),q in zip(C,a):
    e=r[q][2];s=S[q];v=e[1]*s[0]@e[2].T+e[3];np.savez(B+f'hi/bridgekit_{nm}.npz',v=v.astype(np.float32),uv=s[1],f=s[2],img='bridgesrc.img',kit='bridgekit');print(nm,q,round(r[q][0],4),np.ptp(T,0).round(2),np.ptp(v,0).round(2),flush=True)
