import json,numpy as np,cv2,sys
D=json.load(open('map.json'));N=201;g=np.array(D['g'],float).reshape(N,N)/10;rd=np.array(D['rd'],float).reshape(N,N);sea=D['sea'];K=5
W=np.full((N,N),np.nan)
for i,j,w in D['ri']:W[j,i]=w
def P(x,z):return (int((x+200)*K),int((z+200)*K))
def base():
    G=cv2.resize(g.astype(np.float32),(N*10,N*10),interpolation=cv2.INTER_CUBIC);gy,gx=np.gradient(G);sh=np.clip(1-(gx*2.2+gy*2.2),.55,1.35)
    t=np.clip((G+6)/34,0,1)[...,None];lo,mi,hi=np.array([[120,160,132],[128,178,196],[236,238,240]],float);c=np.where(t<.5,lo+(mi-lo)*t*2,mi+(hi-mi)*(t*2-1))*sh[...,None];c[G<sea]=(150,120,70)
    M=np.clip(c,0,255).astype(np.uint8);k=(np.nan_to_num(W,nan=-99)>-50).astype(np.uint8)*255;k=cv2.resize(k,(N*10,N*10),interpolation=cv2.INTER_LINEAR)>127;M[k]=(196,150,86)
    r=cv2.resize(rd.astype(np.float32),(N*10,N*10),interpolation=cv2.INTER_LINEAR);M[r<2.2]=(70,105,150)
    for n,p in D['N']:cv2.polylines(M,[np.array([P(*q) for q in p],np.int32)],False,(60,90,140) if not n else (90,130,190),5 if not n else 3,cv2.LINE_AA)
    for t in D['T'][:11]:cv2.polylines(M,[np.array([P(*q) for q in t],np.int32)],False,(90,130,190),3,cv2.LINE_AA)
    for x,z,a,b in D['B']:cv2.rectangle(M,P(x-3,z-3),P(x+3,z+3),(60,60,70),-1)
    return M
def tx(M,s,x,z,c=(30,30,30),k=.7):
    p=P(x,z);w=cv2.getTextSize(s,0,k,2)[0][0];cv2.putText(M,s,(p[0]-w//2,p[1]),0,k,(255,255,255),5,cv2.LINE_AA);cv2.putText(M,s,(p[0]-w//2,p[1]),0,k,c,2,cv2.LINE_AA)
if __name__=='__main__':
    M=base()
    for n,p in D['N']:
        if n:tx(M,n,*p[len(p)//2],k=.55)
    for v in range(-180,181,40):cv2.putText(M,str(v),(P(v,0)[0]-15,2004-8),0,.6,(0,0,0),2);cv2.putText(M,str(v),(4,P(0,v)[1]),0,.6,(0,0,0),2)
    for i in range(10,200,12):
        for j in range(10,200,12):cv2.putText(M,'%d'%round(g[j,i]),(i*10,j*10),0,.4,(20,20,120),1,cv2.LINE_AA)
    tx(M,'CAMP',D['fire'][0],D['fire'][1]);tx(M,'GIANT',5,-98);tx(M,'WATCHER VILLAGE',*D['V'],k=.5)
    cv2.imwrite('c2.jpg',cv2.resize(M,(1600,1600),interpolation=cv2.INTER_AREA))
