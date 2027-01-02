# puts the pictures of the film trees (FILM.shot in the page, saved as "IMG name data:image/png;base64,..." lines) into models/treeimp.webp and groveimp.webp, as bright as the pictures they replace
import sys,json,base64,io,numpy as np
from PIL import Image
src,M=sys.argv[1:3];I={}
for l in open(src):
    if l.startswith('IMG '):_,n,d=l.split(' ',2);I[n]=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGBA')
def bleed(a):
    from scipy.ndimage import distance_transform_edt as E
    m=a[...,3]>60;ix=E(~m,return_distances=False,return_indices=True);o=a.copy();o[...,:3]=a[...,:3][ix[0],ix[1]];return o
def put(A,im,i,T,n):
    w=np.asarray(im).astype(np.float32);old=np.concatenate([A[(i*8+k)//16*T:(i*8+k)//16*T+T,(i*8+k)%16*T:(i*8+k)%16*T+T] for k in range(8)],1).astype(np.float32);L=lambda q:(q[...,:3]@np.array([.3,.59,.11]))[q[...,3]>128].mean();f=np.clip(L(old)/L(w),.9,1.18);print(n,'light',round(float(f),2),'cover',round(float((w[...,3]>128).mean()/(old[...,3]>128).mean()),2))
    w[...,:3]*=f
    for k in range(8):j=i*8+k;A[j//16*T:j//16*T+T,j%16*T:j%16*T+T]=bleed(w[:,k*T:k*T+T]).clip(0,255)
names=json.load(open(M+'/treeimp_meta.json'))['names'];A=np.asarray(Image.open(M+'/treeimp.webp').convert('RGBA')).copy()
for n in names:
    if n in I:put(A,I[n],names.index(n),256,n)
Image.fromarray(A).save(M+'/treeimp.webp',quality=86,alpha_quality=92,method=6,exact=True);LN=['maple','oak','birch','birch_twin','young','elder']
if 'maple' in I:
    D=np.asarray(Image.open(M+'/leafimp.webp').convert('RGBA')).copy()
    for n in LN:put(D,I[n],LN.index(n),192,n)
    Image.fromarray(D).save(M+'/leafimp.webp',quality=88,alpha_quality=93,method=6,exact=True)
if 'g_spruce' in I:B=np.asarray(Image.open(M+'/groveimp.webp').convert('RGBA')).copy()
if 'g_spruce' in I:
    for n,i in(('g_spruce',7),('g_spruce8',8)):put(B,I[n],i,192,n)
    Image.fromarray(B).save(M+'/groveimp.webp',quality=86,alpha_quality=92,method=6,exact=True);Image.fromarray(A).resize((1536,864)).save('/tmp/t.png');b=Image.new('RGB',(1536,864),(70,95,120));t=Image.open('/tmp/t.png');b.paste(t,(0,0),t);b.save('/tmp/co.jpg')
