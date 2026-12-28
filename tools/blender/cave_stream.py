# part of cavegen2.py: where water runs. ST: points of the stream (x, z), SY its surface; POOL: still pools (x, z, r, y)
i0=int(np.argmin(np.hypot(px-C[1,0],pz-C[1,1])));i1=int(np.argmax((np.hypot(px-C[3,0],pz-C[3,1])<RR[3]*.80)))
ths=np.arctan2(np.gradient(pz),np.gradient(px));off=1.62
ox,oz=px-np.sin(ths)*off,pz+np.cos(ths)*off                       # one side of the trail all the way
ox,oz=gaussian_filter(ox,9),gaussian_filter(oz,9)
a0=np.arctan2(oz[i0]-C[1,1],ox[i0]-C[1,0]);SP=(C[1,0]+np.cos(a0)*RR[1]*wob(1,a0)*.93,C[1,1]+np.sin(a0)*RR[1]*wob(1,a0)*.93)   # it comes out of the echo hall's wall
j0=i0+26;v=np.linspace(0,1,30)[:-1];sx=np.r_[SP[0]*(1-v)**2+2*v*(1-v)*(ox[i0]*.6+SP[0]*.4)+v*v*ox[j0],ox[j0:i1]];sz=np.r_[SP[1]*(1-v)**2+2*v*(1-v)*(oz[i0]*.6+SP[1]*.4)+v*v*oz[j0],oz[j0:i1]]
# on into the lake
e=np.array([C[3,0]-sx[-1],C[3,1]-sz[-1]]);e/=np.hypot(*e);v=np.arange(.2,3.2,.2);sx=np.r_[sx,sx[-1]+e[0]*v];sz=np.r_[sz,sz[-1]+e[1]*v]
ln=np.r_[0,np.cumsum(np.hypot(np.diff(sx),np.diff(sz)))];q_=np.arange(0,ln[-1],.35);sx,sz=np.interp(q_,ln,sx),np.interp(q_,ln,sz);ST=np.c_[sx,sz]
dST,iST=cKDTree(ST).query(np.c_[gx.ravel(),gz.ravel()]);dST=dST.reshape(gx.shape);iST=iST.reshape(gx.shape)
f_=map_coordinates(F,[(sx-x0)/g,(sz-z0)/g],order=1);f_=np.minimum.accumulate(gaussian_filter(f_,3));SY=f_-.13;SY=np.maximum(SY,RY[3]-.38);SY=gaussian_filter(SY,2)
wd=.62+.16*np.sin(q_*.7)+.10*np.sin(q_*1.9+1);WD=wd                # half width
bed=SY[iST]-.26;k=np.clip((wd[iST]+.42-dST)/.5,0,1);k=k*k*(3-2*k);F=(F*(1-k)+np.minimum(F,bed)*k).astype('f4')
bank=np.clip((wd[iST]+.9-dST)/.4,0,1)*(1-k);F=F+(bank*.05*(1+np.sin(iST*.5))).astype('f4')
POOL=[]
for i,rr,th,r in((4,.60,2.2,1.7),(2,.62,.9,1.25),(7,.60,3.3,1.6),(5,.66,2.4,1.3)):
    b_=None
    for dth in np.linspace(-1.2,1.2,25):
        x,z=C[i,0]+np.cos(th+dth)*RR[i]*rr,C[i,1]+np.sin(th+dth)*RR[i]*rr;c_=np.hypot(px-x,pz-z).min();c_=min(c_,r+1.9)
        if b_ is None or c_>b_[0]+.02:b_=(c_,x,z)
    x,z=b_[1:];a_=np.arctan2(gz-z,gx-x);d_=np.hypot(gx-x,gz-z)/(r*(1+.14*np.sin(3*a_+i)+.07*np.sin(5*a_)));k=np.clip((1.18-d_)/.5,0,1);k=k*k*(3-2*k);y=RY[i]-.10;F=(F*(1-k)+np.minimum(F,y-.30)*k).astype('f4');POOL.append((x,z,r,y,i))
print('stream',round(ln[-1]),'m, falls',round(float(SY[0]-SY[-1]),1),'steepest',round(float(np.max(-np.gradient(SY,.35))),2))
