/* RBODY: the Night Runner's body. rig from runner.glb (joints in the model's own units, it looks along +z). Everything is solved in model space:
   D = how far a bone is turned from its rest, M = where its joint is. Paws are planted on the real ground and only leave it to step. */
function RBODY(rig,H){const V3=THREE.Vector3,Q4=THREE.Quaternion,V=(x,y,z)=>new V3(x||0,y||0,z||0),N=rig.bones,B=rig.b,cl=(v,a,b)=>v<a?a:v>b?b:v,sm=(a,b,v)=>{v=cl((v-a)/(b-a),0,1);return v*v*(3-2*v);},mix=(a,b,k)=>a+(b-a)*k,X=V(1,0,0),Y=V(0,1,0),Z=V(0,0,1);
  const h={},t={},dir={},par={};for(const n of N){par[n]=B[n][0];h[n]=V(...B[n][1]);t[n]=V(...B[n][2]);dir[n]=t[n].clone().sub(h[n]).normalize();}
  const m=new THREE.Matrix4(),bs=(z,nr,q)=>{const x=nr.clone().addScaledVector(z,-nr.dot(z)).normalize(),y=z.clone().cross(x);return q.setFromRotationMatrix(m.makeBasis(x,y,z));};
  const LG=[['L',1,1],['R',-1,1],['L',1,0],['R',-1,0]].map(([k,sd,fr])=>{const a=(fr?'u':'a')+k,b=(fr?'f':'b')+k,c=(fr?'h':'c')+k,A=t[a].clone().sub(h[a]),C=t[b].clone().sub(h[b]),n=A.clone().cross(C).normalize();
    return {k,sd,fr,a,b,c,d:fr?null:'d'+k,la:A.length(),lb:C.length(),qa:bs(A.clone().normalize(),n,new Q4()).invert(),qb:bs(C.clone().normalize(),n,new Q4()).invert(),
      home:fr?V(sd*.29,0,.44):V(sd*.235,0,-.56),up:fr?h[c].y*0+.155:h['d'+k].y,sh:fr?null:h[c].clone().sub(h['d'+k]),bend:fr?V(sd*.85,.25,-.75):V(sd*.30,.15,1)};});
  function make(near,far,mat,s){const g=new THREE.Group(),bo={},L=[];for(const n of N){const b=new THREE.Bone(),p=par[n];b.position.copy(h[n]);if(p)b.position.sub(h[p]);(p?bo[p]:g).add(b);bo[n]=b;L.push(b);}
    const sk=new THREE.Skeleton(L,N.map(n=>new THREE.Matrix4().makeTranslation(-h[n].x,-h[n].y,-h[n].z))),mk=ge=>{const o=new THREE.SkinnedMesh(ge,mat);o.frustumCulled=false;o.receiveShadow=true;g.add(o);o.bind(sk,new THREE.Matrix4());return o;};
    const d={g,bo,s,near:mk(near),far:far?mk(far):null,D:{},M:{},T:Math.random(),x:0,y:0,z:0,yaw:0,v:0,w:0,t:Math.random()*9,jaw:.12,jawG:.12,look:0,lookP:0,low:0,lowG:0,air:0,airG:0,ay:0,pit:0,fl:0,run:0,tail:0,legs:LG.map((c,i)=>({c,i,P:V(),F:V(),G:V(),u:1,dur:.3,lift:.1,st:0}))};d.near.castShadow=true;if(d.far)d.far.visible=false;for(const n of N){d.D[n]=new Q4();d.M[n]=V();}g.scale.setScalar(s);return d;}
  const q0=new Q4(),q1=new Q4(),v0=V(),v1=V(),v2=V(),iM=new THREE.Matrix4(),fw=V(),rt=V(),up=V();
  const homeW=(d,l,o)=>{const c=Math.cos(d.yaw),s=Math.sin(d.yaw),k=l.c.fr?1:1,x=l.c.home.x*d.s*k,z=l.c.home.z*d.s;o.set(d.x+x*c+z*s,0,d.z-x*s+z*c);o.y=H(o.x,o.z);return o;};
  function plant(d){for(const l of d.legs){homeW(d,l,l.P);l.u=1;}place(d,1);}
  function place(d,k){const e=.5*d.s,s=Math.sin(d.yaw),c=Math.cos(d.yaw),hf=H(d.x+s*e,d.z+c*e),hb=H(d.x-s*e,d.z-c*e),w=.3*d.s,hl=H(d.x+c*w,d.z-s*w),hr=H(d.x-c*w,d.z+s*w);fw.set(s*2*e,cl(hf-hb,-1.5*e,1.5*e),c*2*e).normalize();rt.set(c*2*w,cl(hl-hr,-w,w)*.5,-s*2*w).normalize();up.crossVectors(fw,rt).normalize();rt.crossVectors(up,fw).normalize();
    q0.setFromRotationMatrix(m.makeBasis(rt,up,fw));if(k===1)d.g.quaternion.copy(q0);else d.g.quaternion.slerp(q0,k);const gy=Math.max((hf+hb)/2,H(d.x,d.z)-.12*d.s);d.y+=(gy-d.y)*k;}
  const turn=(d,n,e,y,r)=>{d.D[n].copy(par[n]?d.D[par[n]]:q1.identity());if(e)d.D[n].multiply(q0.setFromAxisAngle(X,e));if(y)d.D[n].multiply(q0.setFromAxisAngle(Y,y));if(r)d.D[n].multiply(q0.setFromAxisAngle(Z,r));};
  const joint=(d,n)=>{const p=par[n];d.M[n].copy(h[n]).sub(h[p]).applyQuaternion(d.D[p]).add(d.M[p]);};
  const aim=(d,n,to)=>{const p=d.D[par[n]];v0.copy(dir[n]).applyQuaternion(p);d.D[n].setFromUnitVectors(v0,to).multiply(p);};
  function ik(d,l,T){const c=l.c,S=d.M[c.a],z=v0.copy(T).sub(S);let L=z.length();z.multiplyScalar(1/L);L=cl(L,Math.abs(c.la-c.lb)+.03,(c.la+c.lb)*.992);const ca=cl((c.la*c.la+L*L-c.lb*c.lb)/(2*c.la*L),-1,1),sa=Math.sqrt(1-ca*ca),b=v1.copy(c.bend);b.addScaledVector(z,-b.dot(z)).normalize();
    const A=v2.copy(z).multiplyScalar(ca).addScaledVector(b,sa),C=V().copy(z).multiplyScalar(L).addScaledVector(A,-c.la).normalize(),n=A.clone().cross(C).normalize();bs(A.clone(),n,d.D[c.a]).multiply(c.qa);bs(C,n,d.D[c.b]).multiply(c.qb);joint(d,c.b);joint(d,c.c);}
  /* one frame. Set d.x d.z d.yaw d.v (speed, metres a second) and the moods jawG (0 shut .. 1 wide), lowG (crouch), look / lookP (head, radians), airG (1 while it leaps) with ay (height of the leap) before */
  function pose(d,dt){const s=d.s;d.t+=dt;const k=Math.min(1,dt*9);d.jaw+=(d.jawG-d.jaw)*Math.min(1,dt*11);d.low+=(d.lowG-d.low)*Math.min(1,dt*5);d.air+=(d.airG-d.air)*Math.min(1,dt*13);const rn=sm(2.2,4.2,d.v);d.run+=(rn-d.run)*Math.min(1,dt*5);const R=d.run,st=mix(.62,1.,sm(.3,2.2,d.v))*s*mix(1,1.95,R),f=d.v/st,duty=mix(.66,.36,R);
    place(d,k);const T0=d.T;d.T=(d.T+f*dt)%1;const P2=d.T*6.2832,mv=sm(.05,.6,d.v);
    /* ---- paws */
    let busy=0;for(const l of d.legs)if(l.u<1)busy++;const sy=Math.sin(d.yaw),cy=Math.cos(d.yaw);
    for(const l of d.legs){const of=l.c.fr?(l.c.sd>0?mix(.25,.50,R):mix(.75,.64,R)):(l.c.sd>0?0:mix(.5,.13,R)),p0=(T0+of)%1,p1=(d.T+of)%1;homeW(d,l,l.G);if(d.v>.08&&d.air<.3){const lead=duty/Math.max(.2,f)*.5*d.v,rem=l.u<1?(1-l.u)*l.dur*d.v:0;l.G.x+=sy*(lead+rem);l.G.z+=cy*(lead+rem);l.G.y=H(l.G.x,l.G.z);}
      const far=Math.hypot(l.P.x-l.G.x,l.P.z-l.G.z);if(l.u>=1&&d.air<.3){const go=d.v>.08&&p0<duty&&p1>=duty;if(go||far>(d.v>.08?.95:.16)*s&&(d.v>.08||busy<1)){l.F.copy(l.P);l.u=0;l.dur=d.v>.08?cl((1-duty)/Math.max(.35,f),.10,.55):.26;l.lift=(d.v>.08?mix(.085,.20,R):.07)*s;busy++;}}
      if(l.u<1){l.u=Math.min(1,l.u+dt/l.dur);const e=l.u*l.u*(3-2*l.u);l.P.lerpVectors(l.F,l.G,e);l.P.y+=Math.sin(l.u*Math.PI)*l.lift;if(l.u>=1){l.P.copy(l.G);if(d.step)d.step(l);}}}
    /* ---- trunk of the body */
    const fl=Math.sin(P2+.6)*.30*R,bob=Math.cos(P2+.3)*.045*R+Math.cos(P2*2)*.008*mv*(1-R)+Math.sin(d.t*1.7)*.004,sw=Math.sin(P2+.4)*.075*mv*(1-R),A=d.air;
    d.g.position.set(d.x,d.y+d.ay,d.z);q0.setFromAxisAngle(X,d.pit);d.g.updateMatrixWorld(true);iM.copy(d.g.matrixWorld).invert();
    d.D.hips.setFromAxisAngle(X,d.pit+fl*.75-d.low*.05-A*.10).multiply(q0.setFromAxisAngle(Y,sw)).multiply(q0.setFromAxisAngle(Z,sw*.8));d.M.hips.copy(h.hips);d.M.hips.y+=bob-d.low*.07;d.M.hips.z+=-.03*fl;
    turn(d,'spine',-fl*.7+d.low*.10+A*.05,-sw*1.1,0);joint(d,'spine');turn(d,'chest',-fl*.75+d.low*.06,-sw*.9,-sw*1.2);joint(d,'chest');
    const lk=d.look,br=Math.sin(d.t*1.7)*.015;v1.set(Math.sin(lk*.55),.02+d.lookP*.5+br-d.low*.16+fl*.25,Math.cos(lk*.55)).normalize();joint(d,'neck');aim(d,'neck',v1);v1.set(Math.sin(lk),-.06+d.lookP-d.low*.06+br*.5,Math.cos(lk)).normalize();joint(d,'head');aim(d,'head',v1);joint(d,'jaw');d.D.jaw.copy(d.D.head).multiply(q0.setFromAxisAngle(X,-(1-d.jaw)*.80));
    /* ---- tail: straight behind, each piece later than the one before */
    for(let i=1;i<5;i++){const n='t'+i,a=Math.sin(d.t*(1.5+R*6)+(-i)*.75)*(.10+.07*i)*(1-.35*R)+sw*1.5,u=[0,-.10,-.16,.02,.42][i]+Math.sin(P2-i*.7)*.14*R+d.low*.05*i-A*.1;v1.set(Math.sin(a),u,-Math.cos(a)).normalize();joint(d,n);aim(d,n,v1);}
    /* ---- legs */
    for(const l of d.legs){const c=l.c,T=V().copy(l.P).applyMatrix4(iM),li=l.u<1?Math.sin(l.u*Math.PI):0;joint(d,c.a);let hp=li*(c.fr?1.05:.75)*(.6+.5*R),tl=li*(.35+.55*R);
      if(A>.01){v0.set(c.sd*(c.fr?.24:.17),c.fr?.20:.10,c.fr?.95:-.92);T.lerp(v0,A);hp=mix(hp,c.fr?-.55:1.1,A);tl=mix(tl,1.05,A);}
      if(c.fr){T.y+=c.up;ik(d,l,T);q0.setFromAxisAngle(X,hp);d.D[c.c].copy(q0);}
      else{T.y+=c.up;v0.copy(c.sh).applyQuaternion(q0.setFromAxisAngle(X,tl));T.add(v0);ik(d,l,T);d.D[c.c].setFromAxisAngle(X,tl);joint(d,c.d);d.D[c.d].setFromAxisAngle(X,hp);}}
    for(const n of N){const b=d.bo[n],p=par[n];if(p)b.quaternion.copy(q0.copy(d.D[p]).invert().multiply(d.D[n]));else{b.quaternion.copy(d.D[n]);b.position.copy(d.M.hips);}}
    d.g.updateMatrixWorld(true);}
  function bounds(d){return d;}
  return {make,pose,plant,rig,h,t,LG};}
