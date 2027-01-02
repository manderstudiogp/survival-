"""Jan 1 t: one tiling picture with four height fields: R rock (layers, cracks, chips), G earth (soil, pebbles, roots), B bark (deep furrows, running along v), A fine grain. python3 relief.py OUT.png"""
import sys,numpy as np,cv2
from scipy.ndimage import gaussian_filter as gf
S=1024;rng=np.random.default_rng(11)
def nrm(a,lo=1,hi=99):l,h=np.percentile(a,[lo,hi]);return np.clip((a-l)/(h-l),0,1)
def noise(b,seed=0,ani=(1,1)):
    """periodic band noise: made in the frequency plane, so it tiles"""
    r=np.random.default_rng(seed);f=np.fft.fft2(r.standard_normal((S,S)));k=np.fft.fftfreq(S)*S;X,Y=np.meshgrid(k*ani[0],k*ani[1]);q=np.hypot(X,Y);w=np.exp(-((np.log(q+1e-6)-np.log(b))/.45)**2);return (lambda a:a/a.std())(np.real(np.fft.ifft2(f*w)))
def fb(b,o,seed,g=.55,ani=(1,1)):return sum(noise(b*2**i,seed+i,ani)*g**i for i in range(o))
def worley(n,seed,sx=1,sy=1,jit=1.):
    """periodic cells: first and second distance, cell id"""
    r=np.random.default_rng(seed);nx,ny=int(n*sx),int(n*sy);P=(np.stack(np.meshgrid(np.arange(nx),np.arange(ny)),-1)+.5+(r.random((ny,nx,2))-.5)*jit);Y,X=np.mgrid[0:S,0:S];u=X/S*nx;v=Y/S*ny;iu=u.astype(int);iv=v.astype(int);d1=np.full((S,S),9.);d2=d1.copy();idd=np.zeros((S,S),int)
    for a in(-1,0,1):
        for b in(-1,0,1):
            p=P[(iv+b)%ny,(iu+a)%nx];px=p[...,0]+np.floor((iu+a)/nx)*nx;py=p[...,1]+np.floor((iv+b)/ny)*ny;d=np.hypot(u-px,v-py);k=d<d1;d2=np.where(k,d1,np.minimum(d2,d));idd=np.where(k,((iv+b)%ny)*nx+(iu+a)%nx,idd);d1=np.where(k,d,d1)
    return d1,d2,idd
def warp(a,dx,dy):
    Y,X=np.mgrid[0:S,0:S].astype('f4');return cv2.remap(np.pad(a,128,mode='wrap').astype('f4'),((X+dx)%S+128).astype('f4'),((Y+dy)%S+128).astype('f4'),cv2.INTER_LINEAR)
wx,wy=fb(5,4,40)*13,fb(5,4,50)*13
# rock: big chipped plates with slanted faces, cracks between them, fine crust
d1,d2,i=worley(5,3);r=np.random.default_rng(5);tl=r.standard_normal((64,3))*[.5,.5,.22];Y,X=np.mgrid[0:S,0:S]/S
pl=np.zeros((S,S));e=d2-d1;pl=tl[i%64,2]*.8+(u_:=(X*5)%1-.5)*0+d1*(tl[i%64,0]*.6);open_=nrm(fb(3,3,33));cr=1-np.exp(-(np.clip(e,0,1)/.045)**2);a=pl+.55*(1-(1-cr)*np.clip(open_*1.9-.55,0,1))
d1,d2,i2=worley(13,8);e2=d2-d1;op2=np.clip(nrm(fb(5,3,35))*2-.8,0,1);a=a+.45*(r.random(400)[i2%400]-.5)*.5+.26*(1-np.exp(-(np.clip(e2,0,1)/.07)**2))*op2+.30*nrm(fb(4,5,36));a=warp(a,wx,wy)
rid=1-np.abs(fb(9,4,60));rock=nrm(a+.16*rid+.15*fb(22,5,70)*.5+.06*noise(150,71));rock=nrm(rock-.35*nrm(gf(rock,14,mode='wrap')))
# earth: crumbly soil, sunk pebbles, little twigs
soil=.5*fb(12,6,80)*.4;d1,d2,i=worley(22,90);keep=r.random(3000)[i%3000];rad=.20+.26*r.random(3000)[(i*7)%3000];peb=np.sqrt(np.clip(1-(d1/rad)**2,0,1))*(keep>.62);d1b,_,ib=worley(52,91);peb2=np.sqrt(np.clip(1-(d1b/.34)**2,0,1))*(r.random(9000)[ib%9000]>.66)
tw=np.zeros((S,S),'f4')
for k in range(70):
    x,y,an,l=r.random()*S,r.random()*S,r.random()*6.28,30+r.random()*90;pts=[];q=an
    for t in range(9):pts.append([x+np.cos(q)*l*t/8,y+np.sin(q)*l*t/8]);q+=r.normal()*.05
    for ox in(-S,0,S):
        for oy in(-S,0,S):cv2.polylines(tw,[np.round((np.array(pts)+[ox,oy])*8).astype(np.int32)],False,float(.6+.4*r.random()),int(2+3*r.random()),cv2.LINE_AA,3)
earth=nrm(soil*.5+.55*peb+.30*peb2+.35*gf(tw,1,mode='wrap')+.05*noise(200,95))
# bark: long plates with deep furrows along v
d1,d2,i=worley(1,20,15,3);e=warp(d2-d1,wx*.55,wy*1.4);f=1-np.exp(-(np.clip(e,0,1)/.24)**2);fl=np.abs(warp(fb(9,5,100,.6,(1,5.)),wx*.5,wy));bark=nrm(.8*f+.30*(1-nrm(fl))+.12*fb(24,4,110,.6,(1,3.5))+.05*noise(170,112))
fine=nrm(fb(60,4,120,.7)+.35*noise(240,130))
im=np.dstack([earth*0+bark,earth,rock]);png=np.dstack([(c*255).astype('u1') for c in(bark,earth,rock,fine)])   # BGRA
cv2.imwrite(sys.argv[1],png);cv2.imwrite('o.jpg',np.hstack([(c*255).astype('u1') for c in(rock,earth,bark)]));cv2.imwrite(sys.argv[1].replace('.png','.webp'),png,[cv2.IMWRITE_WEBP_QUALITY,86])
