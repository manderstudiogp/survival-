import json,io,sys,numpy as np,cv2
P='/mnt/user-data/uploads/props/';IT=json.load(open(P+'propitems.json'))
for kit,src in(('vehkit','vehicles_hi3d'),('westkit','western_hi3d')):
    d=np.fromfile(P+src+'.glb',np.uint8);k=int(d[12:16].view('<u4')[0]);j=json.loads(d[20:20+k].tobytes());b=d[28+k:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);T={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        return b[o:o+a['count']*c*np.dtype(T).itemsize].view(T).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];V=acc(p['attributes']['POSITION']);UV=acc(p['attributes']['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
    nd=j['nodes'];print(kit,V.min(0),V.max(0),[{q:n[q] for q in n if q!='name'} for n in nd][:3])
    ims=[]
    for q,i in enumerate(j['images']):
        v=j['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);raw=b[o:o+v['byteLength']];open(f'{kit}_{q}.img','wb').write(raw.tobytes());ims.append(cv2.imdecode(raw,1)[:,:,::-1])
    C=V[I].mean(1)
    for it in IT[kit]:
        lo=np.array(it['lo'])-.004;hi=np.array(it['hi'])+.004;m=((C>=lo)&(C<=hi)).all(1);F=I[m];u,inv=np.unique(F,return_inverse=True);v=V[u].astype(np.float64);c=(v.min(0)+v.max(0))/2;s=it['scale']
        q=np.c_[(v[:,0]-c[0])*s,(v[:,1]-v[:,1].min())*s,(v[:,2]-c[2])*s].astype(np.float32);uv=UV[u]
        np.savez(f'{it["name"]}_hi.npz',v=q,uv=uv,f=inv.reshape(-1,3).astype(np.int32))
        t=uv[inv.reshape(-1,3)].mean(1);W=8192;px=(np.clip(t,0,.9999)*W).astype(int);col=ims[0][px[:,1],px[:,0]].astype(float);mr=ims[1][px[:,1],px[:,0]].astype(float);met=mr[:,2]/255
        print(' ',it['name'],len(F),'colour',col.mean(0).round(),'sat %.2f'%((col.max(1)-col.min(1))/(col.max(1)+1)).mean(),'metal %.2f'%met.mean(),'rough %.2f'%(mr[:,1].mean()/255),'after metal bake',(col*(1-met)[:,None]).mean(0).round())
