"""Dec 28 a: light in the carvings. python3 glowmask.py -> models/<kit>_glow.webp (grey, same places as <kit>_color.webp): 255 = the carved line itself, softer round it.
Sources: blue paint in the picture, grooves and joints (dark thin lines) where a slow noise lets them, and rows of runes cut into plain blocks. Moss and leaves stay dark."""
import sys,os,ctypes,subprocess,numpy as np,cv2
sys.path.insert(0,'/home/claude/work');import kv
from scipy.ndimage import map_coordinates,gaussian_filter
M='/home/claude/survival-/models/'
C='''
#include <math.h>
void uvr(int n,const float*UV,const float*A,int na,int W,int H,float*o,unsigned char*m){for(int t=0;t<n;t++){const float*u=UV+t*6;float ax=u[0],ay=u[1],bx=u[2],by=u[3],cx=u[4],cy=u[5],ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(fabsf(ar)<1e-9)continue;
int x0=fmaxf(0,floorf(fminf(ax,fminf(bx,cx))-1)),x1=fminf(W-1,ceilf(fmaxf(ax,fmaxf(bx,cx))+1)),y0=fmaxf(0,floorf(fminf(ay,fminf(by,cy))-1)),y1=fminf(H-1,ceilf(fmaxf(ay,fmaxf(by,cy))+1));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,w1=((px-ax)*(cy-ay)-(py-ay)*(cx-ax))/ar,w2=((bx-ax)*(py-ay)-(by-ay)*(px-ax))/ar,w0=1-w1-w2,e=-.12f;int in=(w0>=0&&w1>=0&&w2>=0);if(!in&&(w0<e||w1<e||w2<e||m[y*W+x]))continue;if(in||!m[y*W+x]){m[y*W+x]=in?2:1;for(int k=0;k<na;k++)o[(y*W+x)*na+k]=A[t*na*3+k]*w0+A[t*na*3+na+k]*w1+A[t*na*3+2*na+k]*w2;}}}}
'''
if not os.path.exists('/tmp/uvr.so'):open('/tmp/uvr.c','w').write(C);subprocess.check_call('gcc -O3 -ffast-math -shared -fPIC /tmp/uvr.c -o /tmp/uvr.so -lm',shell=True)
R=ctypes.CDLL('/tmp/uvr.so');fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
rs=np.random.default_rng(9);NV=gaussian_filter(rs.normal(size=(48,48,48)),1.2,mode='wrap').astype('f4');NV/=NV.std()
nz=lambda p,s,o=0:map_coordinates(NV,[(p[:,k]/s+o*7.3)%48 for k in range(3)],order=1,mode='grid-wrap')
# runes: strokes on a small grid, x 0..2, y 0..3
GL=[[(1,0,1,3),(1,3,2,2),(1,2,2,1)],[(0,0,1,3),(1,3,2,0)],[(0,0,0,3),(2,0,2,3),(0,2,2,1)],[(1,0,1,3),(0,2,1,3),(1,3,2,2)],[(0,3,2,3),(2,3,0,0),(0,0,2,0)],[(1,0,1,3),(0,1,2,2)],[(0,1,1,0),(1,0,2,1),(2,1,1,3),(1,3,0,1)],[(0,0,2,3),(0,3,2,0)],[(1,0,1,1.4),(1,1.4,0,3),(1,1.4,2,3)],[(0,0,0,3),(0,3,2,2),(2,2,0,1)],[(1,0,1,2),(0,2,1,3),(1,3,2,2),(2,2,1,1.2),(1,1.2,0,2)]]
def rune(u,v,h,key,w=.016):
    """u along, v up from the row's middle; returns distance based light"""
    cw=h*.95;i=np.floor(u/cw).astype(int);x=(u/cw-i-.5)*2.7+1;y=v/h*3.6+1.5;d=np.full(len(u),9.,'f4');g=((i*7919+key*104729)%997)
    for k,G in enumerate(GL):
        m=np.where((g%len(GL)==k)&(g%13>2))[0]
        if not len(m):continue
        for a,b,c,e in G:
            dx,dy=c-a,e-b;t=np.clip(((x[m]-a)*dx+(y[m]-b)*dy)/(dx*dx+dy*dy),0,1);d[m]=np.minimum(d[m],np.hypot((x[m]-a-t*dx)*cw/2.7,(y[m]-b-t*dy)*h/3.6))
    return np.clip((w*1.5-d)/(w*.7),0,1)+.34*np.exp(-(d/(w*3.6))**2)
def line(d,w=.010):return np.clip((w*1.6-abs(d))/(w*.8),0,1)+.22*np.exp(-(d/(w*4))**2)
ROW={'archway':[('ring',0,2.05,1.20,.34)],'old_wall':[(1.02,.33),(-.05,.33)],'old_corner':[(.62,.34),(-.2,.33)],'old_pillar':[(2.50,.30),(-.25,.36)],'old_stub':[(-.25,.38)],'old_steps':[(-.3,.28)],'old_blocks':[(.18,.27)],'old_altar':[(.90,.20),(-.22,.30)],'shrine':[(1.90,.18),(.15,.16)],'old_gate':[(-.32,.38)],'wall':[(.55,.36)],'cave_door':[]}
def do(kit,size,crack,floor_lift=0,veins=False):
    K,img,_=kv.load(kit);W=H=size;c=cv2.resize(img[...,:3],(W,H),interpolation=cv2.INTER_AREA).astype('f4');b,g,r=c[...,0],c[...,1],c[...,2];out=np.zeros((H,W),'f4')
    cy=np.clip((np.minimum(b,g*1.12)-r-46)/70,0,1);cyb=np.clip(cv2.GaussianBlur(cy,(0,0),size/420)*1.5,0,1)*.34;blue=np.maximum(cy,cyb)
    L=c.max(2);bh=np.clip((cv2.morphologyEx(L,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(5,size//170)|1,)*2))-L-15)/34,0,1);moss=np.clip((np.maximum(g,r)-b-34)/40,0,1);moss=cv2.GaussianBlur(moss,(0,0),2)
    for n,m in K.items():
        P=m['P'];I=m['I'];U=m['TEXCOORD_0'][:,:2]*[W,H];Nf=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);Nf/=np.linalg.norm(Nf,axis=1)[:,None]+1e-9;A=np.concatenate([P[I],np.repeat(Nf[:,None],3,1)],2).astype('f4').copy();o=np.zeros((H,W,6),'f4');k=np.zeros((H,W),'u1');UV=U[I].astype('f4').copy()
        R.uvr(len(I),fp(UV),fp(A),6,W,H,fp(o),k.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)));w=np.where(k.ravel()>0)[0]
        if not len(w):continue
        q=o.reshape(-1,6)[w];p,nn=q[:,:3],q[:,3:];e=np.zeros(len(w),'f4');name=n.replace('_far','').replace('_mid','')
        slow=nz(p,1.3)*.7+nz(p,.5,1)*.4;ck=bh.ravel()[w]*np.clip((slow-.10)/.5,0,1)*crack;e=np.maximum(e,ck)
        if veins:   # the sleeping giant: thin lines of light that wander over the stone like roots, thickest low down
            S=float(np.ptp(P,0).max());v1=nz(p,S*.085,2)+.35*nz(p,S*.03,4);v2=nz(p,S*.11,8)+.3*nz(p,S*.035,6);gate=np.clip((nz(p,S*.12,11)-.05)/.5,0,1);w_=.020;e=np.maximum(ck,np.clip(1.5-abs(v1)/w_,0,1)*gate);e=np.maximum(e,np.clip(1.4-abs(v2)/w_,0,1)*np.clip((nz(p,S*.12,13)-.3)/.4,0,1)*.9)
            if name=='head_head':e=e*(1-np.clip((p[:,2]-2.2)/1.5,0,1)*np.clip((4.6-abs(p[:,0]))/1.2,0,1))   # his face stays clear
        if name=='cave_door':
            d=np.hypot(p[:,0],p[:,1]-2.02);disc=(d<1.34)&(abs(nn[:,2])>.55);gr=np.clip((cv2.GaussianBlur(L,(0,0),size/75)-L-4).ravel()[w]/17,0,1);e=np.where(disc,np.maximum(e,gr*.95),e);e=np.maximum(e,np.where(abs(d-1.42)<.2,line(d-1.42,.018)*(abs(nn[:,2])>.3),0))
        for row in ROW.get(name,[]):
            if row[0]=='ring':
                _,cx,cyy,rr,h=row;an=np.arctan2(p[:,0]-cx,p[:,1]-cyy);d=np.hypot(p[:,0]-cx,p[:,1]-cyy);f=(abs(nn[:,2])>.7)&(p[:,1]>1.75);e=np.where(f&(abs(d-rr)<h*.8),np.maximum(e,rune(an*rr*np.sign(nn[:,2]),d-rr,h,3,.026)),e)
                for yy in(.82,):
                    s=np.where(abs(nn[:,0])>abs(nn[:,2]),p[:,2],p[:,0]);f2=(abs(nn[:,1])<.4)&(abs(p[:,1]-yy)<.24)&(abs(p[:,0])<1.75);e=np.where(f2,np.maximum(e,rune(s,p[:,1]-yy,.32,int(yy*10),.026)*(nz(p,1.,3)>-.3)),e)
                continue
            y0,h=row;s=np.where(abs(nn[:,0])>abs(nn[:,2]),p[:,2]*np.sign(-nn[:,0]),p[:,0]*np.sign(nn[:,2]));key=np.where(abs(nn[:,0])>abs(nn[:,2]),1,0);side=abs(nn[:,1])<.42;v=p[:,1]-y0
            if name in('old_pillar','old_stub'):s=np.arctan2(p[:,0],p[:,2])*np.maximum(.3,np.hypot(p[:,0],p[:,2]))
            keep=np.clip((nz(p,1.1,5)+.75)/.35,0,1)
            for q_ in(0,1):
                f=side&(key==q_)&(abs(v)<h*.75);e[f]=np.maximum(e[f],rune(s[f],v[f],h,int(y0*50)+q_*31+11,.013+.036*h)*keep[f])
            for o_ in(-.72,.72):f=side&(abs(v-o_*h)<.05);e[f]=np.maximum(e[f],line(v[f]-o_*h,.010)*.75*keep[f])
        if name=='old_floor':
            d=np.hypot(p[:,0],p[:,2]);t=np.arctan2(p[:,0],p[:,2]);f=nn[:,1]>.7
            for rr in(1.32,2.02):e=np.where(f,np.maximum(e,line(d-rr,.018)*np.clip((nz(p,.9,2)+.9)/.4,0,1)),e)
            e=np.where(f&(abs(d-1.67)<.28),np.maximum(e,rune(t*1.67,1.67-d,.36,5,.026)),e)
        if name=='old_altar':
            f=(nn[:,1]>.7)&(p[:,1]>1.0);d=np.hypot(p[:,0],p[:,2]);e=np.where(f,np.maximum(e,line(d-.34,.018)+line(d-.50,.012)),e)
        ms=moss.ravel()[w];e=e*(1-.88*ms);f_=out.ravel();f_[w]=np.maximum(f_[w],e)
    out=np.maximum(out,blue);out=np.maximum(out,cv2.GaussianBlur(np.clip(out-.3,0,1),(0,0),size/330)*.55);cv2.imwrite(M+kit+'_glow.webp',np.clip(out*255,0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86]);print(kit,size,'lit',round(float((out>.4).mean()),4),os.path.getsize(M+kit+'_glow.webp')//1000,'kB');return img,out
if __name__=='__main__':
    J=[('ruinkit',2048,.55),('oldkit',2048,.62),('headkit',2048,.0),('handkit',2048,.0),('kneekit',2048,.0),('footkit',2048,.0)]
    for k,s,c in J:
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        do(k,s,c,veins=k[:4] in('head','hand','knee','foot'))
