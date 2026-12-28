"""Title parts (Dec 27 k), after prep.py: the scene without its big letters (title_plate.jpg), the letters on their own (title_logo.webp), the open sky without them (title_sky.webp).
python3 tools/intro/title.py"""
import cv2,numpy as np
from PIL import Image
T='/tmp/iv/';OUT='audio/';ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
st=cv2.imread(T+'still0.png').astype(np.float32);h,w=st.shape[:2];YY,XX=np.mgrid[0:h,0:w].astype(np.float32);lo=np.load(T+'lo.npy').astype(np.float32)   # lo: the sky without aurora, at 480..1040 x 0..180
base=st.copy();e=np.minimum(1,np.minimum(np.minimum(XX[:180,480:1040]-479.5,1040-XX[:180,480:1040])/30,(180-YY[:180,480:1040])/34))[:,:,None];base[:180,480:1040]=lo*e+base[:180,480:1040]*(1-e)
b,g,r=base[:,:,0],base[:,:,1],base[:,:,2];box=(YY>38)&(YY<256)&(XX>404)&(XX<1066);roof=(YY>183)&(XX>897-(YY-184)*.92)
core=((r-b>28)&(r>70)&(r>g*1.18))|((g-b>8)&(g>58))|((r-b>9)&(r>40));vine=(XX>470)&(XX<975)&(YY>48)&(YY<250)&((r-b>1)|(g-b>3))&(r+g>62);m=((core|vine)&box&~roof).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2)));letters=m.copy();hole=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))),cv2.getStructuringElement(2,(13,13)));hole[roof]=0
# thin twigs and leaf bits the colours missed: anything that stands out from its soft surroundings
md=np.stack([cv2.medianBlur(base[:,:,k].astype(np.uint8),41) for k in range(3)],2).astype(np.float32);odd=((np.abs(base-md).max(2)>17)&(YY>52)&(YY<224)&(XX>470)&(XX<1066)&~roof&~((YY>150)&(XX>690)&(XX<890))).astype(np.uint8);hole|=cv2.dilate(odd,np.ones((5,5)));hole[roof]=0
# fill: from coarse to fine, so far gaps take the broad tone and edges the near one
def fill(a,k):
    k=k.astype(np.float32)
    if min(a.shape[:2])<4:return a/np.maximum(k,1e-6)[:,:,None]
    A=cv2.pyrDown(a);K=cv2.pyrDown(k);f=fill(A,K);f=cv2.pyrUp(f,dstsize=(a.shape[1],a.shape[0]));q=np.clip(k,0,1)[:,:,None];return a+(1-q)*f
y0,y1,x0,x1=0,360,300,1172;S=base[y0:y1,x0:x1].copy();ok=1-hole[y0:y1,x0:x1].astype(np.float32);rf=roof[y0:y1,x0:x1];ok_=ok.copy();ok_[rf]=0
F=fill(S*ok_[:,:,None],ok_)
# far trees behind the letters: dim, foggy shapes like the ones around them
rg=np.random.default_rng(4);tr=np.zeros(F.shape[:2],np.float32)
for i in range(15):
    cx=112+i*46+rg.uniform(-14,14);top=rg.uniform(92,142);ww=rg.uniform(20,32);d=(YY[y0:y1,x0:x1]-y0-top);t=np.clip(d/150,0,1);half=ww*t*(1-.34*((d/19)%1));k=1/(1+np.exp((np.abs(XX[y0:y1,x0:x1]-x0-cx)-half)/2.4))*(d>0);tr=np.maximum(tr,k*rg.uniform(.35,.75))
tr=cv2.GaussianBlur(tr,(0,0),1.6);F=F*(1-.27*tr[:,:,None])+np.array([4,3,1.])*tr[:,:,None]
F+=cv2.GaussianBlur(rg.normal(0,1,F.shape[:2]).astype(np.float32),(0,0),1.1)[:,:,None]*2.2
a=cv2.GaussianBlur(1-ok,(0,0),2.4)[:,:,None];a=np.clip(a*1.9,0,1);a[rf]=0;plate=base.copy();plate[y0:y1,x0:x1]=S*(1-a)+F*a
# the feet of 'ood' stood on the ridge: a thin line of orange stays on the shingles
rl=((YY>179)&(YY<191)&(XX>880)&(XX<1066)&(r-b>30)&(r>g*1.25)).astype(np.uint8);plate=cv2.inpaint(np.clip(plate,0,255).astype(np.uint8),cv2.dilate(rl,np.ones((5,3))),3,cv2.INPAINT_TELEA).astype(np.float32)
W2=1446
def widen(f):
    o=np.zeros((720,W2,3),np.float32);o[:,:1280]=f;x=np.arange(W2);q=ss(1196,1276,x)[None,:,None];s=np.zeros_like(o);n=x>=1190;s[:,n]=st[:,W2-1-x[n]];return np.clip(o*(1-q)+s*q+.5,0,255).astype(np.uint8)
cv2.imwrite(OUT+'title_plate.jpg',widen(plate),[1,91])
# the letters with their vines, cut from the still
X0,X1,Y0,Y1=404,1066,36,258;al=cv2.GaussianBlur(cv2.morphologyEx(letters,cv2.MORPH_CLOSE,np.ones((3,3))).astype(np.float32),(0,0),1.0);n_,lb,sx,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8));keep=np.zeros_like(al)
for i in range(1,n_):
    if sx[i,4]>45:keep[lb==i]=1
al=np.clip((al-.22)/.5,0,1)*cv2.dilate(keep,np.ones((3,3)));al[roof]=0;c=base[Y0:Y1,X0:X1];Image.fromarray(np.dstack([c[:,:,::-1],al[Y0:Y1,X0:X1]*255]).clip(0,255).astype(np.uint8)).save(OUT+'title_logo.webp',quality=92,method=6)
# open sky, now also where the letters stood
P=plate[:180,480:1040];bb,gg,rr=[cv2.GaussianBlur(P[:,:,k],(0,0),.8) for k in range(3)];sky=ss(13,24,bb-rr)*ss(30,44,(bb+gg+rr)/3)*(1-ss(-2,5,gg-bb));sky=np.clip(cv2.GaussianBlur(sky.astype(np.float32),(0,0),1.)*1.1-.05,0,1)
yy,xx=YY[:180,480:1040],XX[:180,480:1040]-480;sky*=(1-ss(104,170,yy))*ss(4,60,xx)*(1-ss(490,554,xx));Image.fromarray(np.dstack([np.full((180,560,3),255,np.uint8),(sky*255).astype(np.uint8)])).save(OUT+'title_sky.webp',quality=90,method=6,exact=True)
v=np.clip(plate,0,255);chk=np.full_like(c,60.);q=al[Y0:Y1,X0:X1][:,:,None]
cv2.imwrite('/tmp/h.png',np.vstack([v[0:300,380:1090]*1.5,np.pad(chk*(1-q)+c*q,((0,0),(0,48),(0,0))),np.pad(np.repeat(sky[:,:,None]*255,3,2),((0,0),(0,150),(0,0)))]).clip(0,255))
# ---- 'Paper Trails' and 'Studios' (letters.py), cropped to their rows; x stays centred on the letters
import os
def crop(n,wd,out,q=90):
    a=cv2.imread(T+n,-1).astype(np.float32);a[:,:,:3]*=a[:,:,3:]/255;ys=np.where(a[:,:,3].max(1)>6)[0];a=a[ys[0]:ys[-1]+1];a=cv2.resize(a,(wd,round(a.shape[0]*wd/a.shape[1])),interpolation=cv2.INTER_AREA);k=np.maximum(a[:,:,3:]/255,1e-4);Image.fromarray(np.dstack([(a[:,:,:3]/k)[:,:,::-1],a[:,:,3:]]).clip(0,255).astype(np.uint8)).save(OUT+out,quality=q,method=6);print(out,a.shape);return a
if os.path.exists(T+'name.png'):
    NM=crop('name.png',1720,'title_name.webp');SD=crop('studios.png',480,'title_studios.webp');W_=widen(plate).astype(np.float32);LG=np.dstack([c,al[Y0:Y1,X0:X1]*255]);LG[:,:,:3]*=LG[:,:,3:]/255
    def put(d,a,wd,cx,top):
        a=cv2.resize(a,(wd,round(a.shape[0]*wd/a.shape[1])),interpolation=cv2.INTER_AREA);x=round(cx-wd/2);k=a[:,:,3:]/255;d[top:top+a.shape[0],x:x+wd]=d[top:top+a.shape[0],x:x+wd]*(1-k)+a[:,:,:3];return top+a.shape[0]
    A_=W_.copy();put(A_,LG,X1-X0,(X0+X1)/2,Y0);print('studios bottom',put(A_,SD,196,722.5,206));B_=W_.copy();print('name bottom',put(B_,NM,810,722.5,0));cv2.imwrite(OUT+'intro_end.jpg',B_.clip(0,255),[1,90]);cv2.imwrite('/tmp/h.png',np.vstack([A_[0:330,200:1250],B_[0:330,200:1250]]).clip(0,255))

    # ---- the video again, from the first frames: "Studios" is carved in under Riftwood (1.5 to 2.9 s) and moves with the slow camera; the sound sinks away from 6 s, so the title music can take over
    import subprocess,sys
    if len(sys.argv)>1:
        SRC=sys.argv[1];FR=[cv2.imread(T+'a%03d.png'%i) for i in range(1,207)];G=lambda q:cv2.cvtColor(q,cv2.COLOR_BGR2GRAY);mk=np.zeros((720,1280),np.uint8);mk[44:200,420:1030]=1;ref=G(FR[192]);X_=[];Y_=[]
        for i in range(36,206,5):
            try:_,M=cv2.findTransformECC(ref,G(FR[i]),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,60,1e-6),mk,5);p0=M@np.array([722.5,226,1.]);X_.append(i);Y_.append([p0[0],p0[1],M[0,0]])
            except cv2.error:pass
        fit=[np.polyfit(X_,[y[k] for y in Y_],2) for k in range(3)];print('drift',[[round(float(np.polyval(f_,i)),2) for f_ in fit] for i in(36,120,205)]);base_=FR[192][60:200,430:1000].mean()
        sd=cv2.resize(SD,(392,round(SD.shape[0]*392/SD.shape[1])),interpolation=cv2.INTER_AREA);sh_,sw=sd.shape[:2];xs=np.arange(sw)/sw
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1446x720','-r','24','-i','-','-i',SRC,'-map','0:v','-map','1:a','-t','10','-af','afade=t=out:st=5.9:d=4:curve=hsin','-c:v','libx264','-profile:v','main','-preset','slow','-crf','20','-pix_fmt','yuv420p','-g','48','-movflags','+faststart','-c:a','aac','-b:a','144k',T+'intro.mp4'],stdin=subprocess.PIPE)
        def wide(f,k):
            o=np.zeros((720,W2,3),np.float32);o[:,:1280]=f;x=np.arange(W2);q=ss(1196,1276,x)[None,:,None];s_=np.zeros_like(o);n=x>=1190;s_[:,n]=FR[192].astype(np.float32)[:,W2-1-x[n]]*k;return np.clip(o*(1-q)+s_*q+.5,0,255).astype(np.uint8)
        for i in range(240):
            f=FR[min(i,205)].astype(np.float32);k=min(1.,float(f[60:200,430:1000].mean()/base_));t=i/24;p_=(t-1.5)/1.4
            if p_>0:
                x,y,z=[float(np.polyval(q,max(24,min(i,205)))) for q in fit];r_=ss(0,1,(p_*1.45-xs)/.45)[None,:,None];q=sd*r_;rise=5*(1-ss(0,1,p_));M=np.float32([[.5*z,0,x-196*z/2],[0,.5*z,y-sh_*.25*z+rise]]);L=cv2.warpAffine(q,M,(1280,720),flags=cv2.INTER_AREA);f=f*(1-L[:,:,3:]/255)+L[:,:,:3]*k
            ff.stdin.write(wide(f,k).tobytes())
        ff.stdin.close();ff.wait();os.replace(T+'intro.mp4',OUT+'intro.mp4')
