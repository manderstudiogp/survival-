"""Fill the empty places between the painted islands of a kit's pictures with the colours next to them. Black there bleeds in when a piece is small or seen edge-on: dotted black
edges and dark specks. What is empty is read from the models' UVs. python3 tools/blender/fillsheet.py <kit>...   (all: every kit where more than 3 % is empty and dark)"""
import sys,os,glob,json,struct,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb as pg
def cover(kit,W,H):
    j,b=pg.rd('models/%s.glb'%kit);m=np.zeros((H,W),np.uint8)
    for me in j['meshes']:
        for p in me['primitives']:
            if 'TEXCOORD_0' not in p['attributes']:continue
            U=pg.arr(j,b,p['attributes']['TEXCOORD_0']).astype(float);q=p.get('extras',{}).get('q',{}).get('TEXCOORD_0')
            if q:c=len(q)//2;U=U[:,:c]*np.array(q[c:])+np.array(q[:c])
            I=pg.arr(j,b,p['indices']).ravel().astype(int) if 'indices' in p else np.arange(len(U));T=U[I].reshape(-1,3,2);T=T-np.floor(T.min(1,keepdims=True)+1e-6)
            Q=np.round(T*[W,H]*16-8).astype(np.int32)
            for t in Q:cv2.fillConvexPoly(m,t,255,cv2.LINE_8,4)
    return m
def fill(im,m):   # im uint8 HxWx3, m covered: push down, pull up
    lv=[(im.astype(np.float32),(m>0).astype(np.float32))]
    while min(lv[-1][0].shape[:2])>4:
        a,w=lv[-1];h,v=(a.shape[0]+1)//2,(a.shape[1]+1)//2;ww=cv2.resize(w,(v,h),interpolation=cv2.INTER_AREA);aa=cv2.resize(a*w[...,None],(v,h),interpolation=cv2.INTER_AREA)/np.maximum(ww,1e-6)[...,None];lv.append((aa,(ww>1e-4).astype(np.float32)))
    u=lv[-1][0]
    for a,w in lv[-2::-1]:u=cv2.resize(u,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR);u=np.where(w[...,None]>0,a,u)
    return np.clip(u+.5,0,255).astype(np.uint8)
def do(kit,force=False):
    for s in('color','normal'):
        f='models/%s_%s.webp'%(kit,s)
        if not os.path.exists(f):continue
        im=cv2.imread(f);H,W=im.shape[:2];m=cover(kit,W,H);m=cv2.dilate(m,np.ones((3,3),np.uint8));e=(m==0)&(im.max(2)<24 if s=='color' else np.abs(im.astype(int)-np.array([255,128,128])).max(2)>60);r=e.mean()
        if r<.03 and not force:continue
        # painted margins stay; only what is both unused and dark is filled
        keep=cv2.erode(np.where(e,0,255).astype(np.uint8),np.ones((3,3),np.uint8));keep=np.maximum(keep,m);out=fill(im,keep);cv2.imwrite(f,out,[cv2.IMWRITE_WEBP_QUALITY,88]);print(kit,s,'filled %.2f'%r,os.path.getsize(f)//1024,'KB',flush=True)
if __name__=='__main__':
    A=sys.argv[1:];K=sorted(os.path.basename(f)[:-11] for f in glob.glob('models/*_color.webp') if os.path.exists(f.replace('_color.webp','.glb'))) if A==['all'] else A
    for k in K:do(k)
