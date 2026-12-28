"""Intro + living title screen (Dec 27 h). From the intro video: 1) a wider version (1446x720) with Riftwood in the exact middle: the right side is grown with the dark trees of the left side, nothing is cut;
2) title_still.jpg: the last scene without flying leaves, without the fire and the cabin's Watcher; 3) title_fire.webp: the real fire as an endless loop, 4) title_watch.webp: the Watcher cut out (body, no eyes) and the roof edge he hides behind.
python3 tools/intro/prep.py <original intro.mp4>"""
import cv2,numpy as np,subprocess,sys,os
from PIL import Image
SRC=sys.argv[1];OUT='audio/';T='/tmp/iv/';os.makedirs(T,exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,T+'a%03d.png'],check=True)
F=[cv2.imread(T+'a%03d.png'%i) for i in range(1,241)];REF=192;W2=1446;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def widen(f,k=1.):
    o=np.zeros((720,W2,3),np.float32);o[:,:1280]=f;x=np.arange(W2);a=ss(1196,1276,x)[None,:,None];s=np.zeros_like(o);m=x>=1190;s[:,m]=F[REF].astype(np.float32)[:,W2-1-x[m]]*k;return np.clip(o*(1-a)+s*a+.5,0,255).astype(np.uint8)
ref=F[REF][60:200,430:1000].mean();ffm=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx720'%W2,'-r','24','-i','-','-i',SRC,'-map','0:v','-map','1:a','-t','8.55','-c:v','libx264','-profile:v','main','-preset','slow','-crf','20','-pix_fmt','yuv420p','-g','48','-movflags','+faststart','-c:a','copy',T+'intro.mp4'],stdin=subprocess.PIPE)
for f in F[:206]:ffm.stdin.write(widen(f,min(1.,f[60:200,430:1000].mean()/ref)).tobytes())
ffm.stdin.close();ffm.wait()
# line the frames up with the last one (the camera creeps in)
G=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);mask=np.zeros((720,1280),np.uint8);mask[60:215,430:1010]=1;mask[300:460,870:1110]=1;mask[560:700,150:1240]=1;AL={}
def al(i):
    if i in AL:return AL[i]
    M=np.eye(2,3,dtype=np.float32)
    if i!=REF:_,M=cv2.findTransformECC(G(F[REF]),G(F[i]),M,cv2.MOTION_AFFINE,(3,60,1e-6),mask,5)
    AL[i]=cv2.warpAffine(F[i],M,(1280,720),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);return AL[i]
st=np.median(np.stack([al(i) for i in range(162,204,3)]),0).astype(np.uint8)
# the Watcher: the same place while he is still behind the roof
x0,x1,y0,y1=800,920,205,320;pl=np.median(np.stack([al(i)[y0:y1,x0:x1] for i in range(124,150,3)]),0).astype(np.uint8);early=np.median(np.stack([al(i)[y0:y1,x0:x1] for i in range(66,82,2)]),0).astype(np.uint8)
now=st[y0:y1,x0:x1];yel=lambda a:((a[:,:,2].astype(int)+a[:,:,1])/2-a[:,:,0]);np.savez(T+'w.npz',now=now,pl=pl,early=early)
cv2.imwrite(T+'dbg.png',np.hstack([cv2.resize(q,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC) for q in(now,pl,early)]));cv2.imwrite(T+'still0.png',st);np.save(T+'fire.npy',np.stack([al(i)[318:566,632:812] for i in range(134,204)]));cv2.imwrite(T+'wide.png',widen(st))
# ---- stills and sprites
yel_=lambda a:(np.minimum(a[:,:,2],a[:,:,1]).astype(np.float32)-a[:,:,0])
mn=(cv2.dilate((cv2.absdiff(now,pl).max(2)>16).astype(np.uint8),np.ones((3,3)))>0);yy,xx=np.mgrid[0:y1-y0,0:x1-x0]
edge=lambda y:np.interp(y,[0,48,92,115],[99.5,77.,50.,38.])   # left side of the roof beam
me=(xx>30)&(xx<82)&(yy>28)&(yy<88)&(xx<edge(yy)+2);clean=now.copy();clean[mn&me]=pl[mn&me];bad=((yel_(clean)>26)&(yy<70)&(xx>28)&(xx<edge(yy)+3)).astype(np.uint8);clean=cv2.inpaint(clean,cv2.dilate(bad,np.ones((5,5))),4,cv2.INPAINT_TELEA)
K=4;up=lambda a:cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
df=cv2.GaussianBlur(cv2.absdiff(now,clean).max(2).astype(np.float32),(0,0),.7);core=((df>20)&me).astype(np.uint8);n,lb,sx,_=cv2.connectedComponentsWithStats(core);core=(lb==1+np.argmax(sx[1:,4])).astype(np.uint8);core=cv2.morphologyEx(core,cv2.MORPH_CLOSE,np.ones((7,7)))
A=np.clip((cv2.GaussianBlur(up(core.astype(np.float32)),(0,0),3.2)-.34)/.42,0,1);B=up(now).astype(np.float32);YY,XX=np.mgrid[0:B.shape[0],0:B.shape[1]]
el=lambda cx,cy,a,b,t:np.hypot(((XX-cx)*np.cos(t)+(YY-cy)*np.sin(t))/a,(-(XX-cx)*np.sin(t)+(YY-cy)*np.cos(t))/b)
fc=el(204,206,54,42,-.45);ey=np.minimum(el(184,217,19,17,0),el(216,193,19,18,0));B8=np.clip(B,0,255).astype(np.uint8)
hood=cv2.inpaint(cv2.resize(B8,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),(cv2.resize(fc.astype(np.float32),None,fx=.5,fy=.5)<1.12).astype(np.uint8),6,cv2.INPAINT_TELEA);hood=cv2.GaussianBlur(cv2.resize(hood,(B8.shape[1],B8.shape[0])),(0,0),3).astype(np.float32);hood=hood*.35+.65*np.array([62,168,166],np.float32)*(1.12-.55*np.clip((YY-150)/110,0,1))[:,:,None];wh=np.clip((1.16-fc)/.14,0,1)[:,:,None];body=B*(1-wh)+hood*wh
fcol=np.array([112,96,92],np.float32)*(1.05-.35*np.clip((YY-170)/80,0,1))[:,:,None];we=np.clip((1.5-ey)/.5,0,1)[:,:,None];face=B*(1-we)+fcol*we;fa=np.clip((1.0-fc)/.16,0,1)
rgba=lambda c,a:np.dstack([np.clip(c,0,255)[:,:,::-1],np.clip(a,0,1)*255]).round().astype(np.uint8)
fe=lambda h,w,m:np.minimum(1,np.minimum(np.minimum(np.arange(w)+.5,w-.5-np.arange(w))[None,:],np.minimum(np.arange(h)+.5,h-.5-np.arange(h))[:,None])/m)
C=up(clean);roof=np.clip((XX-(edge(YY/K)*K-2))/5,0,1)*fe(*C.shape[:2],14);sheet=np.hstack([rgba(C,fe(*C.shape[:2],28)),rgba(body,A),rgba(face,fa),rgba(C,roof)]);Image.fromarray(sheet).save(OUT+'title_watch.webp',quality=90,method=6,exact=True)
fl=np.load(T+'fire.npy').astype(np.float32);X=16;N=len(fl)-X;lp=fl[:N].copy()
for i in range(X):t=ss(0,1,(i+.5)/X);lp[i]=fl[N+i]*(1-t)+fl[i]*t
h,w=lp.shape[1:3];fa=fe(h,w,34);fa=fa*fa*(3-2*fa);cols=9;g=np.vstack([np.hstack([rgba(lp[r*cols+c],fa) for c in range(cols)]) for r in range(N//cols)]);Image.fromarray(g).save(OUT+'title_fire.webp',quality=76,method=6);print('fire',N,w,h,g.shape)
still=st.copy();cv2.imwrite(OUT+'intro_end.jpg',widen(still),[cv2.IMWRITE_JPEG_QUALITY,90]);os.replace(T+'intro.mp4',OUT+'intro.mp4')
bg=np.full(sheet.shape[:2]+(3,),(200,60,200),np.float32);a=sheet[:,:,3:]/255.;cv2.imwrite('/tmp/h.png',np.vstack([(bg*(1-a)+sheet[:,:,2::-1]*a),]))
# ---- the sky behind the title: left half without aurora, right half where the sky shows (not the letters, vines, trees)
Z=np.stack([al(k)[0:180,480:1040] for k in range(72,204,4)]).astype(np.float32);lo=np.percentile(Z,8,0);h,w=lo.shape[:2];b,g_,r_=[cv2.GaussianBlur(lo[:,:,k],(0,0),.8) for k in range(3)]
sky=ss(13,24,b-r_)*ss(30,44,(b+g_+r_)/3)*(1-ss(-2,5,g_-b));sky=np.clip(cv2.GaussianBlur(sky.astype(np.float32),(0,0),.9)*1.1-.05,0,1);YY,XX=np.mgrid[0:h,0:w];sky=sky*(1-ss(110,176,YY))*ss(4,60,XX)*(1-ss(w-70,w-6,XX))
ed=np.minimum(1,np.minimum(np.minimum(XX+.5,w-.5-XX)/30,(h-.5-YY)/34));Image.fromarray(np.hstack([rgba(lo,ed),rgba(np.full_like(lo,255),sky)])).save(OUT+'title_sky.webp',quality=92,method=6,exact=True)
cv2.imwrite('/tmp/mask.png',np.vstack([lo,np.repeat(sky[:,:,None]*255,3,2)]))
