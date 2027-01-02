"""Far mountains and islands on the horizon (FARMT). Jan 1 l.
Height fields with real water erosion (numpy), cut down to a light mesh with Blender's decimate modifier; colours and soft shade come from the fine field.
python3 -I farland.py <models dir>   -> farland.json  {pieces:[{k:'range'|'isle', n, v: int16 xyz /20000 (w,h/.6,d), m: int8 normal xyz, c: uint8 rgb + wood}]}"""
import sys,json,base64,numpy as np,bpy,bmesh
OUT=sys.argv[1]
def noise(n,f,R):
    g=R.normal(size=(f+3,f+3));x=np.linspace(0,f,n,endpoint=False);i=x.astype(int);t=x-i;t=t*t*t*(t*(t*6-15)+10)
    a=R.uniform(0,6.283,(f+3,f+3));gx,gy=np.cos(a),np.sin(a)
    def c(di,dj):return gx[np.ix_(i+dj,i+di)]*(x-i-di)[None,:]+gy[np.ix_(i+dj,i+di)]*(x-i-dj)[:,None]
    u,v=t[None,:],t[:,None];return (c(0,0)*(1-u)+c(1,0)*u)*(1-v)+(c(0,1)*(1-u)+c(1,1)*u)*v
def erode(h,it,R,rain=.012,K=5.5,dep=.10,ev=.03,cap=.012):
    """pipe-free droplet erosion, many droplets at once"""
    n=h.shape[0]
    for b in range(it):
        m=26000;p=R.uniform(1,n-3,(m,2));d=np.zeros((m,2));v=np.ones(m);w=np.ones(m);s=np.zeros(m);al=np.ones(m,bool)
        for st in range(46):
            i=p.astype(int);f=p-i;x,y=i[:,0],i[:,1];a=h[y,x];b_=h[y,x+1];c=h[y+1,x];e=h[y+1,x+1];u,t=f[:,0],f[:,1]
            g=np.stack([(b_-a)*(1-t)+(e-c)*t,(c-a)*(1-u)+(e-b_)*u],1);H=a*(1-u)*(1-t)+b_*u*(1-t)+c*(1-u)*t+e*u*t
            d=d*.10-g*.90;l=np.linalg.norm(d,axis=1)+1e-9;d/=l[:,None];q=p+d;al&=(q[:,0]>1)&(q[:,0]<n-3)&(q[:,1]>1)&(q[:,1]<n-3);q=np.where(al[:,None],q,p)
            j=q.astype(int);f2=q-j;X,Y=j[:,0],j[:,1];U_,T_=f2[:,0],f2[:,1];H2=h[Y,X]*(1-U_)*(1-T_)+h[Y,X+1]*U_*(1-T_)+h[Y+1,X]*(1-U_)*T_+h[Y+1,X+1]*U_*T_
            dh=H2-H;C=np.maximum(-dh,.0006)*v*w*K;up=dh>0
            dd=np.where(up,np.minimum(dh,s),np.where(s>C,(s-C)*.25,-np.minimum((C-s)*.28,np.maximum(-dh,0))))*al
            for (ox,oy,W) in((0,0,(1-u)*(1-t)),(1,0,u*(1-t)),(0,1,(1-u)*t),(1,1,u*t)):np.add.at(h,(y+oy,x+ox),dd*W*.55)
            s-=dd;v=np.sqrt(np.maximum(v*v-dh*3.,.02));w*=1-ev;p=q
    return h
def blur(a,k):
    for _ in range(k):a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
def make(kind,seed,tris):
    R=np.random.default_rng(seed);n=256;u=np.linspace(-1,1,n);X,Y=np.meshgrid(u,u)
    wx=noise(n,4,R)*.28;wy=noise(n,4,R)*.28;XX,YY=X+wx,Y+wy
    if kind=='range':
        # a main crest along x with peaks, side spurs
        crest=1-np.clip(np.abs(YY)/.62,0,1);pk=np.zeros_like(X)
        for c in np.linspace(-.62,.62,4)+R.uniform(-.09,.09,4):
            a=R.uniform(.62,1.0);o=R.uniform(-.13,.13);r=np.hypot((XX-c)/.36,(YY-o)/.52);pk=np.maximum(pk,a*np.clip(1-r,0,1)**1.05)
        h=.72*pk+.20*crest**1.5*np.clip(1.05-np.abs(X)*1.05,0,1)
        rid=sum((1-np.abs(noise(n,f,R))*2.1)*a for f,a in((5,.20),(11,.10),(23,.05),(47,.022)));h=h*(.72+.9*rid)+.02*rid
    else:
        r=np.hypot(XX/.9,YY/.62);h=.42*np.clip(1-r,0,1)**.8
        for _ in range(3):
            c=R.uniform(-.5,.5);o=R.uniform(-.2,.2);h=np.maximum(h,R.uniform(.35,.62)*np.clip(1-np.hypot((XX-c)/.42,(YY-o)/.4),0,1)**.75)
        rid=sum(noise(n,f,R)*a for f,a in((6,.28),(13,.15),(27,.07)));h=h*(1+rid)
        # steep sea cliffs
        h=np.where(h>.03,.085+h*.9,h*3.);h=blur(h,1)
    edge=np.clip((1-np.maximum(np.abs(X),np.abs(Y)))/(.42 if kind=='range' else .14),0,1);edge=edge*edge*(3-2*edge) if kind!='range' else edge**.9;h=np.clip(h,0,None)*edge
    h0=h.copy();h=erode(h*1.,5 if kind=='range' else 2,R);h=np.clip(h,0,None);h=.85*h+.15*blur(h,1)
    h=h/h.max()
    asp=.30 if kind=='range' else .22          # height against half width, for slopes
    gy,gx=np.gradient(h*asp,2/(n-1));nx,ny,nz=-gx,-gy,np.ones_like(h);l=np.sqrt(nx*nx+ny*ny+1);nx/=l;ny/=l;nz/=l
    ao=np.clip(1+(h-blur(h.copy(),14))*7,.45,1.25);slope=1-nz;v=noise(n,9,R)*.5+noise(n,26,R)*.5
    snow=np.clip((h-.56+v*.12-slope*.55)/.07,0,1) if kind=='range' else np.zeros_like(h)
    tl=.50 if kind=='range' else 2.
    wood=np.clip((tl-h-v*.22)/.08,0,1)*np.clip((.34-slope)/.10,0,1)*np.clip((h-.03)/.03,0,1)
    meadow=np.clip(v*2.6-.35,0,1)*wood*.8;wood=wood*(1-meadow)
    col=np.zeros((n,n,3));rock=np.array([118,112,106.])*(.86+.35*(noise(n,18,R)[...,None]+.1));lay=.93+.10*np.sin(h*70+v*5)[...,None];rock=rock*lay
    col[:]=rock;G=np.array([104,118,66.]);W=np.array([44,70,50.])*(1+.5*noise(n,40,R)[...,None]);S=np.array([232,238,244.])
    A=np.array([166,104,46.]);aut=np.clip(noise(n,14,R)*3-.35,0,1)[...,None]*.55;W=W*(1-aut)+A*aut
    low=np.clip((.62-h)/.2,0,1)[...,None]*np.clip((.42-slope)/.14,0,1)[...,None]
    col=col*(1-low)+G*low;col=col*(1-wood[...,None])+W*wood[...,None];col=col*ao[...,None]**.9
    col=col*(1-snow[...,None])+S*(.72+.28*ao[...,None]**.8)*snow[...,None];col=np.clip(col,0,255)
    # mesh
    step=2;idx=np.arange(0,n,step);m=len(idx);hs=h[np.ix_(idx,idx)];vs=[(u[idx[i]],u[idx[j]],hs[j,i]*asp) for j in range(m) for i in range(m)];fs=[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(m-1) for i in range(m-1) if max(hs[j,i],hs[j,i+1],hs[j+1,i],hs[j+1,i+1])>.004]
    me=bpy.data.meshes.new('f');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('f',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    md=o.modifiers.new('t','TRIANGULATE');md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,tris/(len(fs)*2));md.use_collapse_triangulate=True
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=ev.to_mesh();P=np.array([v.co[:] for v in q.vertices]);F=np.array([p.vertices[:] for p in q.polygons if len(p.vertices)==3]);bpy.data.objects.remove(o)
    gi=np.clip(((P[:,:2]+1)/2*(n-1)).round().astype(int),0,n-1);iy,ix=gi[:,1],gi[:,0]
    N=np.stack([nx,nz,ny],-1)[iy,ix];C=np.concatenate([col[iy,ix],wood[iy,ix][:,None]*255],1)
    V=np.stack([P[:,0]*.5,P[:,2]/asp,P[:,1]*.5],1)      # x -.5...5, height 0..1, z -.5...5
    us,inv=np.unique(F.reshape(-1),return_inverse=True);V,N,C=V[us],N[us],C[us];T=inv.reshape(-1);b=lambda a,t:base64.b64encode(a.astype(t).tobytes()).decode()
    print(kind,seed,len(F),'tris',len(V),'points')
    return {'k':kind,'n':len(V),'f':b(T,'<u2'),'v':b(np.round(V*20000),'<i2'),'m':b(np.round(N*120),'i1'),'c':b(np.clip(C,0,255),'u1')}
P=[make('range',s,2600) for s in(3,11,23,42)]+[make('isle',s,1100) for s in(5,17,31)]
json.dump({'pieces':P},open(OUT+'/farland.json','w'),separators=(',',':'))
