"""owner's Hi3D sheet -> one piece for hi3d_rebake2: take(sheet, part or None, kit_name, height m or (axis,length), yaw deg)"""
import sys;sys.path.insert(0,'/home/claude/hi')
from lib import *
def take(k,i,name,size,yaw=0,tilt=0,keep=None,center='box'):
    P,T,I,im,_=load(k);J=I if i is None else I[np.load(f'/home/claude/hi/part/{k}.npy')==i]
    if keep is not None:J=J[keep(P[J])]
    u,f=np.unique(J,return_inverse=True);v=P[u].astype(np.float64);uv=T[u];a=np.radians(yaw);c,s=np.cos(a),np.sin(a);v=np.c_[v[:,0]*c+v[:,2]*s,v[:,1],-v[:,0]*s+v[:,2]*c]
    ax,l=size if isinstance(size,tuple) else (1,size);e=np.ptp(v,0);v*=l/e[ax];lo,hi=v.min(0),v.max(0);v-=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]
    g=f'hi_{k}.img';q='/home/claude/bake/'+g
    if not os.path.exists(q):im.save(q,'JPEG',quality=95)
    np.savez(f'/home/claude/bake/hi/{name}.npz',v=v.astype(np.float32),uv=uv,f=f.reshape(-1,3),img=g);print(name,len(J),np.ptp(v,0).round(2),flush=True)
