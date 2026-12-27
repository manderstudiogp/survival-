"""River water maps, baked from Blender's ocean simulation (Dec 26 r).
models/river_w.png  : R,G = ripple normal (tileable), B = wave height
models/river_f.png  : R = torn foam (specks and streaks swept together by swirling water), G = fine bubbles, B = falling strands
run: python3 tools/blender/riverwater.py"""
import bpy,numpy as np,sys
from PIL import Image
N=512
bpy.ops.wm.read_factory_settings(use_empty=True)
def ocean(seed,size,wind,chop,align,dirn,smallest,t):
    me=bpy.data.meshes.new('o');ob=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(ob)
    m=ob.modifiers.new('o','OCEAN');m.geometry_mode='GENERATE';m.resolution=m.viewport_resolution=16;m.repeat_x=m.repeat_y=1;m.spatial_size=size;m.size=1;m.random_seed=seed;m.wind_velocity=wind;m.choppiness=chop;m.wave_alignment=align;m.wave_direction=dirn;m.wave_scale_min=smallest;m.wave_scale=1;m.depth=200;m.time=t
    dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg).to_mesh();n=len(e.vertices);k=int(round(n**.5));v=np.zeros(n*3,np.float32);e.vertices.foreach_get('co',v);v=v.reshape(k,k,3)
    bpy.data.objects.remove(ob);return v
def grid(v):
    """displaced vertices (choppy) splatted back on a regular tileable grid of heights"""
    k=v.shape[0]-1;v=v[:k,:k];L=(v[...,0].max()-v[...,0].min());x=v[...,0];y=v[...,1]
    gx,gy=np.meshgrid(np.arange(k),np.arange(k));sw=np.polyfit(gx.ravel(),x.ravel(),1);sx=abs(sw[0])>1e-6
    if not sx:gx,gy=gy,gx;sw=np.polyfit(gx.ravel(),x.ravel(),1)
    sh=np.polyfit(gy.ravel(),y.ravel(),1);u=(x-sw[1])/sw[0];w=(y-sh[1])/sh[0];H=np.zeros((k,k));W=np.zeros((k,k));iu=np.floor(u).astype(int);iw=np.floor(w).astype(int);fu=u-iu;fw=w-iw
    for a in(0,1):
        for b in(0,1):
            q=(fu if a else 1-fu)*(fw if b else 1-fw);np.add.at(H,((iw+b)%k,(iu+a)%k),v[...,2]*q);np.add.at(W,((iw+b)%k,(iu+a)%k),q)
    m=W<.05;H=np.where(m,0,H/np.maximum(W,.05))
    for _ in range(6):
        s=sum(np.roll(H,d,ax) for d in(1,-1) for ax in(0,1))/4;H=np.where(m,s,H)
    return (H-H.mean())/H.std()
def res(H):
    f=np.fft.fft2(H);k=H.shape[0];o=np.zeros((N,N),complex);h=min(k,N)//2
    for a in(slice(0,h),slice(-h,None)):
        for b in(slice(0,h),slice(-h,None)):o[a,b]=f[a,b]
    return np.real(np.fft.ifft2(o))*(N/k)**2
a=res(grid(ocean(3,26,5.5,1.0,.35,.4,.05,2.0)));b=res(grid(ocean(11,9,3.2,.9,.0,1.9,.02,5.0)))
H=a/a.std()*1.0+b/b.std()*.42
fx=np.fft.fftfreq(N)[None,:];fy=np.fft.fftfreq(N)[:,None];lp=lambda A,s:np.real(np.fft.ifft2(np.fft.fft2(A)*np.exp(-2*(np.pi*s)**2*(fx*fx+fy*fy))))
H=H-.88*lp(H,26);H=H-.4*lp(H,11);H=lp(H,1.7);H/=H.std();dx=(np.roll(H,-1,1)-np.roll(H,1,1))/2;dy=(np.roll(H,-1,0)-np.roll(H,1,0))/2;s=.30/np.sqrt((dx**2+dy**2).mean()/2);nx,ny=-dx*s,-dy*s;l=np.sqrt(nx*nx+ny*ny+1)
u8=lambda a:np.clip(np.round(a*255),0,255).astype(np.uint8)
Image.fromarray(np.dstack([u8(nx/l*.5+.5),u8(ny/l*.5+.5),u8(np.clip(H/6+.5,0,1))])).save('models/river_w.png')
# ---- foam: specks carried by swirling water until they gather in torn threads and islands
R=np.random.RandomState(5);noise=lambda s:(lambda a:a/a.std())(lp(R.randn(N,N),s))
P=noise(26)*22+noise(11)*7+noise(5)*2.4;V=noise(22)*13+noise(10)*6+noise(5)*1.6
vx=(np.roll(P,-1,0)-np.roll(P,1,0))/2+(np.roll(V,-1,1)-np.roll(V,1,1))/2*.55;vy=-(np.roll(P,-1,1)-np.roll(P,1,1))/2+(np.roll(V,-1,0)-np.roll(V,1,0))/2*.55
n=2600000;px=R.rand(n)*N;py=R.rand(n)*N
samp=lambda A,x,y:(lambda i,j,f,g:A[j%N,i%N]*(1-f)*(1-g)+A[j%N,(i+1)%N]*f*(1-g)+A[(j+1)%N,i%N]*(1-f)*g+A[(j+1)%N,(i+1)%N]*f*g)(np.floor(x).astype(int),np.floor(y).astype(int),x-np.floor(x),y-np.floor(y))
for i in range(34):px=px+samp(vx,px,py)*.55;py=py+samp(vy,px,py)*.55
D=np.zeros((N,N));np.add.at(D,(np.floor(py).astype(int)%N,np.floor(px).astype(int)%N),1)
D1=lp(D,1.0);D2=lp(D,3);D=D1*.75+D2*.5;D=np.argsort(np.argsort(D.ravel())).reshape(N,N)/(N*N)   # even histogram: a threshold t covers exactly 1-t of the surface
D=lp(D,.6);D=(D-D.min())/(D.max()-D.min())
# bubbles
B=np.zeros((N,N));yy,xx=np.mgrid[-9:10,-9:10]
for _ in range(2600):
    r=1.2+5.5*R.rand()**3.2;x,y=R.randint(0,N,2);d=np.hypot(xx,yy);q=np.exp(-((d-r)/.75)**2)*.9+(d<r)*.28;j=(y+yy)%N;i=(x+xx)%N;B[j,i]=np.maximum(B[j,i],q*(.5+.5*R.rand()))
# strands: long threads that split and join, for falling water (v runs down)
S=np.zeros((N,N))
for sx,sy,w in((2.0,34,1),(6,60,1.1),(1.0,15,.8)):
    a=np.real(np.fft.ifft2(np.fft.fft2(R.randn(N,N))*np.exp(-2*np.pi**2*((sx*fx)**2+(sy*fy)**2))));S+=a/a.std()*w
wx=noise(40)*5;ii=(np.arange(N)[None,:]+wx);S=samp(S,ii,np.repeat(np.arange(N)[:,None]*1.0,N,1));S=np.argsort(np.argsort(S.ravel())).reshape(N,N)/(N*N)
Image.fromarray(np.dstack([u8(D),u8(np.clip(B,0,1)),u8(S)])).save('models/river_f.png')
