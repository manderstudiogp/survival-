# Jan 1 u: leaf sprays for the near trees, folded paper: every leaf has a light and a shaded half. 4 x 2 tiles of 256: R brightness, G how "woody", A shape
import numpy as np, math, random, sys
from PIL import Image, ImageDraw, ImageFilter
S=4;T=256;W=T*S
def leaf(d,x,y,a,l,kind,rng,alpha,wood):
    c,s=math.cos(a),math.sin(a);P=lambda u,v:(x+(u*c-v*s)*l,y+(u*s+v*c)*l)
    if kind=='maple':o=[(0,.03),(.10,.20),(.02,.42),(.20,.36),(.34,.52),(.42,.34),(.62,.40),(.62,.22),(.80,.18),(1,0)]
    elif kind=='oak':o=[(0,.02),(.12,.13),(.24,.11),(.34,.25),(.46,.17),(.58,.28),(.70,.18),(.82,.22),(.94,.10),(1,0)]
    elif kind=='birch':o=[(0,.02),(.12,.22),(.30,.34),(.50,.30),(.75,.14),(1,0)]
    else:o=[(0,.02),(.18,.17),(.42,.25),(.68,.19),(.88,.08),(1,0)]
    b=rng.uniform(.70,1.0);up=rng.random()<.5
    for sg in(1,-1):
        k=b*(1. if (sg>0)==up else .68);poly=[P(0,0)]+[P(u,v*sg) for u,v in o]
        d.polygon(poly,fill=(int(255*k),0,0));alpha.polygon(poly,fill=255)
        for i in(2,4,6):
            if i<len(o)-1:d.line([P(o[i][0]*.72,0),P(o[i][0],o[i][1]*sg*.85)],fill=(int(255*k*.84),0,0),width=S)
    d.line([P(-.12,0),P(.96,0)],fill=(int(255*b*.52),60,0),width=int(S*1.3));alpha.line([P(-.14,0),P(.1,0)],fill=255,width=int(S*1.5))
def spray(kind,seed):
    rng=random.Random(seed);im=Image.new('RGB',(W,W),(140,0,0));al=Image.new('L',(W,W),0);d=ImageDraw.Draw(im);a=ImageDraw.Draw(al)
    def twig(x,y,an,L,w,dep,out):
        n=7;pts=[(x,y)]
        for i in range(n):
            an+=rng.uniform(-.10,.10);x+=math.cos(an)*L/n;y+=math.sin(an)*L/n;pts.append((x,y));out.append((x,y,an,i/n,dep))
        for i in range(n):
            ww=max(2,int(w*(1-.7*i/n)));d.line(pts[i:i+2],fill=(95,255,0),width=ww);a.line(pts[i:i+2],fill=255,width=ww)
        return pts
    if kind=='needle':
        out=[];twig(W*.5,W*.985,-math.pi/2,W*.80,9*S/2,0,out);m=list(out);tw=[]
        for x,y,an,t,_ in m:
            for sg in(-1,1):
                L=W*(.47*(1-t)**.8+.05);o2=[];twig(x,y,an+sg*rng.uniform(.72,.95),L,4*S/2,1,o2);tw.append((x,y,o2))
        seg=[]
        def dense(o,n):
            for i in range(len(o)-1):
                for k in range(n):
                    f=k/n;seg.append((o[i][0]*(1-f)+o[i+1][0]*f,o[i][1]*(1-f)+o[i+1][1]*f,o[i][2],(i+f)/len(o)))
        for _,_,o in tw:dense(o,13)
        dense(m,16);rng.shuffle(seg)
        for x,y,an,t in seg:
            for sg in(-1,1):
                aa=an+sg*rng.uniform(.45,.95);l=W*rng.uniform(.040,.066)*(1.05-.35*t);k=int(255*rng.uniform(.52,1.)*(.78+.22*t));x1,y1=x+math.cos(aa)*l,y+math.sin(aa)*l;ww=int(S*1.55)
                d.line([(x,y),(x1,y1)],fill=(k,0,0),width=ww);a.line([(x,y),(x1,y1)],fill=255,width=ww)
    else:
        out=[];twig(W*.5,W*.97,-math.pi/2,W*.72,6*S/2,0,out)
        for x,y,an,t,_ in list(out)[1:6]:
            for sg in(-1,1):twig(x,y,an+sg*rng.uniform(.6,1.0),W*(.30-.13*t),3*S/2,1,out)
        n={'maple':21,'oak':24,'birch':40,'elder':32}[kind];l0={'maple':.25,'oak':.22,'birch':.145,'elder':.175}[kind];C=[]
        for i in range(n):
            q=out[i%len(out)] if i<len(out) else rng.choice(out);aa=q[2]+rng.uniform(-1.25,1.25);C.append((q[0],q[1],aa))
        for x,y,aa in C:
            l=W*l0*rng.uniform(.8,1.15)
            ex,ey=x+math.cos(aa)*l,y+math.sin(aa)*l
            if not(6<ex<W-6 and 6<ey<W-6):aa=math.atan2(W*.42-y,W*.5-x)+rng.uniform(-.5,.5)
            leaf(d,x,y,aa,l,kind,rng,a,d)
    al=al.resize((T,T),Image.LANCZOS);im=im.resize((T,T),Image.LANCZOS)
    c=np.asarray(im).astype(np.float32);m=np.asarray(al).astype(np.float32)/255
    # spread the colour past the edge so no dark rim shows
    from scipy.ndimage import distance_transform_edt as E
    ix=E(m<.6,return_distances=False,return_indices=True);b=c[ix[0],ix[1]]
    return np.dstack([np.clip(b,0,255),m*255]).astype(np.uint8)
if __name__=='__main__':
    K=['maple','oak','birch','elder','needle','needle','maple','birch'];o=np.zeros((T*2,T*4,4),np.uint8)
    for i,k in enumerate(K):o[(i//4)*T:(i//4+1)*T,(i%4)*T:(i%4+1)*T]=spray(k,11+i*7)
    Image.fromarray(o).save(sys.argv[1],lossless=False,quality=90,alpha_quality=95,method=6,exact=True)
    v=Image.new('RGB',(T*4,T*2),(40,60,90));r=o[...,0:1]/255.;g=o[...,1:2]/255.;c=(np.array([235,120,40])*(1-g)+np.array([90,60,45])*g)*(.35+.75*r);v.paste(Image.fromarray(np.clip(c,0,255).astype(np.uint8)),(0,0),Image.fromarray(o[...,3]));v.save('/tmp/co.jpg',quality=92)
