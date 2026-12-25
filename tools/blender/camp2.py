import sys
t=open('/home/claude/survival-/tools/blender/campin.py').read().split("print([len(s[2]) for s in S])");exec(t[0].replace('open(B+k','open(B+k'))
def bx(s):return s[0].min(0).round(3).tolist(),s[0].max(0).round(3).tolist(),len(s[2])
for i,s in enumerate(S):print(i,*bx(s))
M={m['name'][5:]:pos(m) for m in j['meshes']};print({k:np.ptp(v,0).round(2).tolist() for k,v in M.items()})
def uni(ix):
    v=[];uv=[];f=[];o=0
    for i in ix:s=S[i];v.append(s[0]);uv.append(s[1]);f.append(s[2]+o);o+=len(s[0])
    return np.concatenate(v),np.concatenate(uv),np.concatenate(f)
shed=max(range(len(S)),key=lambda i:0) ;best=None
lm=[i for i,s in enumerate(S)]
import itertools
def go(nm,ix):
    s=uni(ix);e=fit(s[0],M[nm]);v=e[1]*s[0]@e[2].T+e[3];print(nm,ix,round(e[0],4),np.ptp(v,0).round(2),np.ptp(M[nm],0).round(2),flush=True);return e[0],s,v
if len(sys.argv)>1:
    for a in sys.argv[1:]:
        nm,l=a.split('=');e,s,v=go(nm,[int(x) for x in l.split(',')]);np.savez(B+f'hi/campkit_{nm}.npz',v=v.astype(np.float32),uv=s[1],f=s[2],img='campsrc.img',kit='campkit')
