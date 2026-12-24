import json,numpy as np
B='/home/claude/bake/';Z=np.load(B+'lampkit_all.npz');V,UV,I,fl=Z['V'],Z['UV'],Z['I'],Z['fl'];P=json.load(open(B+'lampkit_parts.json'))
# name: (x centre range, y half, height m, plank?)
N={'lamp_oil':(-.46,-.30,1,.34),'lamp_sconce':(-.26,-.06,1,.46),'lamp_shelf':(0,.2,1,.46),'lamp_candelabra':(.27,.48,1,.46),'lamp_post':(-.48,-.35,0,2.1),'lamp_torch':(-.28,-.05,0,1.5),'lamp_string':(-.05,.2,0,2.3),'lamp_beam':(.2,.48,0,.95)}
for n,(a,b,top,H) in N.items():
    q=[k for k,p in enumerate(P) if (a<(p[0]+p[3])/2<b) and ((p[1]+p[4])/2>.02)==bool(top)]
    q=[k for k in q if P[k][6]>=60]
    if n=='lamp_oil':print('oil parts',[(P[k][6],[round(x,3) for x in P[k][:6]]) for k in q]);q=[max(q,key=lambda k:P[k][6])]
    if n=='lamp_beam':print('beam parts',[(P[k][6],[round(x,2) for x in P[k][:6]]) for k in q])
    m=np.isin(fl,q);f=I[m];u,i=np.unique(f,return_inverse=True);v=V[u].astype(np.float64);uv=UV[u];f=i.reshape(-1,3)
    if n=='lamp_torch':   # stands at a slant on the sheet: turn its long axis upright
        c=v.mean(0);w=np.linalg.svd(v[::7]-c,full_matrices=False)[2][0];w*=np.sign(w[1]);t=np.cross(w,[0,1,0]);s=np.linalg.norm(t);cth=w[1];K=np.array([[0,-t[2],t[1]],[t[2],0,-t[0]],[-t[1],t[0],0]]);R=np.eye(3)+K+K@K/(1+cth);v=(v-c)@R.T;print('torch axis',w.round(2))
    def yaw(v,a):c,s_=np.cos(a),np.sin(a);return v@np.array([[c,0,-s_],[0,1,0],[s_,0,c]]).T
    if n=='lamp_beam':   # its beam hangs level, along x
        k=max(q,key=lambda k:P[k][3]-P[k][0]);w=V[np.unique(I[fl==k])].astype(float);top=w[w[:,1]>np.interp(w[:,0],[w[:,0].min(),w[:,0].max()],[np.median(w[w[:,0]<np.quantile(w[:,0],.1),1]),np.median(w[w[:,0]>np.quantile(w[:,0],.9),1])])-.005]
        a=top[top[:,0]<np.quantile(top[:,0],.12)].mean(0);b_=top[top[:,0]>np.quantile(top[:,0],.88)].mean(0);d=b_-a;ya=-np.arctan2(d[2],d[0]);v=yaw(v,ya);h=np.hypot(d[0],d[2]);r=-np.arctan2(d[1],h);c,s_=np.cos(r),np.sin(r);v=v@np.array([[c,-s_,0],[s_,c,0],[0,0,1]]).T;print('beam yaw roll',np.degrees([ya,r]).round(1))
    if n=='lamp_string':
        L=v[v[:,0]<np.quantile(v[:,0],0)+.02];R_=v[v[:,0]>v[:,0].max()-.02];d=R_.mean(0)-L.mean(0);ya=-np.arctan2(d[2],d[0]);v=yaw(v,ya);print('string yaw',np.degrees(ya).round(1))
    if n in('lamp_shelf','lamp_post'):
        import cv2
        w=v[v[:,1]<v[:,1].min()+(.05 if n=='lamp_shelf' else .08)];(_,(ww,hh),an)=cv2.minAreaRect(w[:,[0,2]].astype(np.float32)*100);an=(an+45)%90-45;v=yaw(v,-np.radians(an));print(n,'yaw',round(an,1))
    lo,hi=v.min(0),v.max(0);v=(v-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*H/(hi[1]-lo[1])
    if n=='lamp_oil':   # a second flame grew outside the glass: press it back onto the chimney
        top=v[(v[:,1]>.30)];cx,cz=(top[:,[0,2]].max(0)+top[:,[0,2]].min(0))/2;r=np.hypot(v[:,0]-cx,v[:,2]-cz);ys=np.linspace(.118,.27,20);bk=(v[:,2]<cz)&(abs(v[:,0]-cx)<.06);pr=[np.quantile(r[bk&(abs(v[:,1]-y)<.006)],.9) for y in ys]
        R0=np.interp(v[:,1],ys,pr);k=(v[:,1]>.125)&(v[:,1]<.27)&(v[:,2]>cz)&(abs(v[:,0]-cx)<.06)&(r>R0);print('pressed',k.sum(),np.round(pr,3));f_=R0[k]/r[k];v[k,0]=cx+(v[k,0]-cx)*f_;v[k,2]=cz+(v[k,2]-cz)*f_
    np.savez(B+f'hi/lampkit_{n}.npz',v=v.astype(np.float32),uv=uv,f=f,img='lampkit.img',kit='lampkit');print(n,len(q),len(f),v.min(0).round(2),v.max(0).round(2))
