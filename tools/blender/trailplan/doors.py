import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/claude/hi/redwoods.py').read())
AL=np.r_[TR,RD];da=lambda x,z:np.hypot(AL[:,0]-x,AL[:,1]-z).min()
b=[]
for x in np.arange(112,166,1.):
  for z in np.arange(-88,-36,1.):
    if sol(x,z)<4.5 or not 4.6<da(x,z)<13 or water[Gh(x,z)]:continue
    for k in range(16):
        a=k*np.pi/8;f=np.array([np.sin(a),np.cos(a)]);s=np.array([f[1],-f[0]]);p=np.array([x,z]);y=h(x,z);fr=[h(*(p+f*u+s*v)) for u in(1.5,3,4.5) for v in(-1.2,0,1.2)];bk=[h(*(p-f*u+s*v)) for u in(3,5) for v in(-2,0,2)]
        fl_=max(abs(np.array(fr)-y));rise=np.mean(bk)-y;ld=np.hypot(x-148,z+62);
        if any(water[Gh(*(p+f*u))] for u in(2,4,6)) or da(*(p+f*4))>da(x,z)+1.5:continue
        b.append((min(rise,3.2)*1.3-fl_*2-ld*.05-max(0,da(*(p+f*4))-4)*.1,x,z,a,round(float(rise),1),round(float(fl_),2),round(float(ld)),round(float(da(x,z)),1)))
b.sort(key=lambda q:-q[0]);print('mouth',*[tuple(round(float(v),2) for v in q) for q in b[:4]],sep='\n')
b=[]
for x in np.arange(-105,-65,1.):
  for z in np.arange(-105,-65,1.):
    r=np.hypot(x+85.2,z+85.3)
    if not 9<r<17 or sol(x,z)<2 or da(x,z)<2.6 or not fine(x,z,2):continue
    b.append((drop(x,z,1.6)+abs(r-12)*.05,x,z))
b.sort();print('hatch',b[:3])
o=[t for t in T_ if t[0]=='giant' and t[4]==1.4][0];print('old',o[1:],'heart',HX,HZ)
for q in(-1.9,-1.4,-1.0,1.0,1.4,1.9):
    a=np.arctan2(HX-o[1],HZ-o[2])+q;x,z=o[1]+np.sin(a)*6.4,o[2]+np.cos(a)*6.4;X_,Z_=o[1]+np.sin(a)*8.6,o[2]+np.cos(a)*8.6
    print(q,round(x,1),round(z,1),'h',round(float(h(x,z)-h(o[1],o[2])),2),round(float(h(X_,Z_)-h(x,z)),2),'sol',round(sol(X_,Z_),1),'tree',round(min(np.hypot(X_-t[1],Z_-t[2])-RAD[t[0]]*t[4] for t in T_ if t is not o),1),'path',round(da(X_,Z_),1))
