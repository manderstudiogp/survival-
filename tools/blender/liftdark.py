"""Dec 28 a: texture patches that came out of the bake nearly black (inside of the galleon, lookout stairs, rigging) get the wood's colour back, dark but readable.
python3 liftdark.py kit [floor 0..255] : changes models/<kit>_color.webp once"""
import sys,cv2,numpy as np
k=sys.argv[1];fl=float(sys.argv[2]) if len(sys.argv)>2 else 46;f=f'/home/claude/survival-/models/{k}_color.webp';a=cv2.imread(f,cv2.IMREAD_UNCHANGED);c=a[...,:3].astype('f4');l=c.max(2)
bl=cv2.resize(cv2.GaussianBlur(cv2.resize(l,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),5),(l.shape[1],l.shape[0]))
k_=np.clip((fl-l)/fl,0,1)**.8*np.clip((fl*2.2-bl)/(fl*1.6),0,1)
rs=np.random.default_rng(3);n=cv2.resize(rs.random((l.shape[0]//32,l.shape[1]//8)).astype('f4'),(l.shape[1],l.shape[0]),interpolation=cv2.INTER_CUBIC)
w=np.stack([.52+0*n,.68+0*n,1+0*n],2)*(fl*.92*(.78+.44*n))[...,None]           # B G R: warm wood
o=c+np.clip(w+c*.6-c,0,255)*k_[...,None];print(k,l.shape,'dark share',round(float((l<24).mean()),3),'->',round(float((o.max(2)<24).mean()),3))
a=a.copy();a[...,:3]=np.clip(o,0,255).astype('u1');cv2.imwrite(f,a,[cv2.IMWRITE_WEBP_QUALITY,90])
