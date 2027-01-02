import numpy as np
H=np.array([.655,.492])      # hinge y,z
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def jawW(v):
    """how much a point belongs to the lower jaw"""
    y,z=v[:,1],v[:,2];x=np.abs(v[:,0])
    ly=np.interp(z,[.50,.548,.58,.62,.645,.70],[.652,.643,.620,.600,.5965,.59])   # middle line of the open mouth
    sh=np.interp(z,[.46,.535,.552,.57],[.06,.02,.004,.0015])
    w=ss(0,1,(ly-y)/(2*sh)+.5)*ss(.45,.535,z)*ss(.14,.10,x)
    return w
def close(v,w,a):
    p=v.copy();y,z=v[:,1]-H[0],v[:,2]-H[1];t=a*w;c,s=np.cos(t),np.sin(t);p[:,1]=H[0]+y*c+z*s;p[:,2]=H[1]-y*s+z*c;return p
