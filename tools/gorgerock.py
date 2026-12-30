"""Dec 30 a: models/gorge_c.webp (colour with baked shade): a tileable canyon rock, 8 x 8 m.
Chipped faces of two sizes, soft warm bands in grey slate (as on the owner's sea stacks), dry-brush strokes. python3 gorgerock.py <out dir>"""
import numpy as np,sys
from scipy.ndimage import gaussian_filter as G,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
N=1024;R=np.random.default_rng(41);Y,X=np.mgrid[0:N,0:N]/N
def noise(f,o=4,p=.5,ax=1,ay=1):   # tileable value noise
    r=np.zeros((N,N));a=1
    for k in range(o):
        fx,fy=int(f*ax*2**k),int(f*ay*2**k);g=R.random((max(1,fy),max(1,fx)));r+=a*map_coordinates(g,[Y*g.shape[0],X*g.shape[1]],order=3,mode='grid-wrap');a*=p
    r-=r.mean();return r/r.std()
wx,wy=.016*noise(4,4),.016*noise(4,4)
def cells(nx,ny,j=.5,w=.4):   # periodic voronoi: chipped faces, no rows
    P=np.array([((c+.5*(r%2)+R.uniform(-j,j))/nx%1,(r+.5+R.uniform(-j,j))/ny%1) for r in range(ny) for c in range(nx)]);sc=np.array([1,ny/nx*(nx/ny)])*np.array([nx/ny if nx>ny else 1,1]);n=len(P)
    Q=np.concatenate([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);I=np.tile(np.arange(n),9);x=X+wx*w;y=Y+wy*w
    d,i=cKDTree(Q*sc).query(np.stack([x*sc[0],y*sc[1]],-1).reshape(-1,2),k=2);e=(d[:,1]-d[:,0]).reshape(N,N);q=i[:,0]
    return I[q].reshape(N,N),e,(x.ravel()-Q[q,0]).reshape(N,N),(y.ravel()-Q[q,1]).reshape(N,N),n
def facet(c,lean,step):
    i,e,cx,cy,n=c;return R.normal(0,step,n)[i]+R.normal(0,lean,n)[i]*cx+R.normal(lean*.3,lean,n)[i]*cy
A=cells(7,5);B=cells(17,12);
bo=np.clip(1.3*np.interp((Y+wy*1.5)%1,np.linspace(0,1,15),(lambda v:np.r_[v,v[0]])(R.uniform(-1,1,14))),-1,1)   # soft colour bands
def chips(nx,ny,lean,beta):   # the upper hull of leaning planes: faces that meet in edges, with no gaps between them
    P=np.array([((c+.5*(r%2)+R.uniform(-.5,.5))/nx%1,(r+.5+R.uniform(-.5,.5))/ny%1) for r in range(ny) for c in range(nx)]);n=len(P);Q=np.concatenate([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);I=np.tile(np.arange(n),9)
    x=(X+wx*.4).ravel();y=(Y+wy*.4).ravel();d,i=cKDTree(Q).query(np.stack([x,y],-1),k=9);g=R.normal(0,lean,(n,2));h=R.normal(0,lean*.03,n);v=h[I[i]]+g[I[i],0]*(x[:,None]-Q[i,0])+g[I[i],1]*(y[:,None]-Q[i,1])-beta*d*d
    k=v.argmax(1);return v.max(1).reshape(N,N),I[i[np.arange(len(k)),k]].reshape(N,N)
H1,I1=chips(6,8,.34,1.6);H2,I2=chips(15,19,.22,3.0);H=H1+.8*H2;A=(I1,A[1],A[2],A[3],48);B=(I2,B[1],B[2],B[3],285)
H+=.0050*noise(7,4,.5,1.5,1)
H=G(H,1.2,mode='wrap')
gx=(np.roll(H,-1,1)-np.roll(H,1,1))*N/2;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*N/2   # y runs down the picture
k=.55;n=np.stack([-gx*k,gy*k,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
# light from above and a little left, soft occlusion, bright chipped rims
L=np.array([-.38,.72,.58]);L/=np.linalg.norm(L);lit=np.clip((n*L).sum(-1),0,1)
ao=np.ones_like(H)
for s,a in((3,2.2),(9,3.2),(28,2.6)):ao*=np.clip(1-a*np.clip(G(H,s,mode='wrap')-H,0,.2)*1.0,.35,1.06)
rim=np.clip((H-G(H,2.2,mode='wrap'))*60,0,1)
tone=.66+.42*lit;V=tone*ao
hue=R.normal(0,1,A[4])[A[0]]*.6+R.normal(0,1,B[4])[B[0]]*.55+.5*bo
cool,warm=np.array([.545,.575,.600]),np.array([.700,.625,.540]);t=np.clip(.04+.40*bo+.10*hue+.07*noise(3),0,1)[...,None];col=cool*(1-t)+warm*t
col=col*V[...,None]*(1+.05*R.normal(0,1,B[4])[B[0]])[...,None]
st=noise(22,4,.65,1,3);col*=(1+.045*st)[...,None]                       # dry brush, along the beds
run=np.clip(noise(16,3,.5,2.2,.35)-.7,0,1.4)*np.clip(1-lit,0,1);col*=(1-.16*run)[...,None]   # water stains run down
li=np.clip(noise(11,4,.6)-1.25,0,1)*np.clip(lit*1.4-.4,0,1);col=col*(1-.5*li[...,None])+np.array([.60,.62,.46])*.5*li[...,None]
col+=rim[...,None]*.045*np.array([1,.97,.9])
col=np.clip(col*1.18,0,1);print('mean',col.mean((0,1)),'std',col.mean(-1).std())
Image.fromarray((col*255).astype('uint8')).save(sys.argv[1]+'/gorge_c.webp',quality=88)
