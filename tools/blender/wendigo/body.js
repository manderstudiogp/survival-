/* WBODY: the Wendigo's body (the owner's schematic: stand, creepy walk, drop to a stalk, low run on all fours). rig from wendigo.glb: joints in the model's own
   units, height 1 from sole to antler tip, it looks along +z. Everything is solved in model space: D = how far a bone is turned from its rest, M = where its joint is.
   d.upG 1 = on two legs, 0 = on all fours; the hands come down one after the other. Feet and hands are planted on the real ground and only leave it to step. */
function WBODY(rig,H){const V3=THREE.Vector3,Q4=THREE.Quaternion,V=(x,y,z)=>new V3(x||0,y||0,z||0),N=rig.bones,B=rig.b,cl=(v,a,b)=>v<a?a:v>b?b:v,sm=(a,b,v)=>{v=cl((v-a)/(b-a),0,1);return v*v*(3-2*v);},mix=(a,b,k)=>a+(b-a)*k,X=V(1,0,0),Y=V(0,1,0),Z=V(0,0,1);
  const h={},t={},dir={},par={};for(const n of N){par[n]=B[n][0];h[n]=V(...B[n][1]);t[n]=V(...B[n][2]);dir[n]=t[n].clone().sub(h[n]).normalize();}
  const m=new THREE.Matrix4(),bs=(z,nr,q)=>{const x=nr.clone().addScaledVector(z,-nr.dot(z)).normalize(),y=z.clone().cross(x);return q.setFromRotationMatrix(m.makeBasis(x,y,z));};
  const LG=[['L',1,0],['R',-1,0],['L',1,1],['R',-1,1]].map(([k,sd,fr])=>{const a=(fr?'u':'a')+k,b=(fr?'f':'b')+k,c=(fr?'h':'c')+k,A=t[a].clone().sub(h[a]),C=t[b].clone().sub(h[b]),n=A.clone().cross(C).normalize();
    return {k,sd,fr,a,b,c,d:fr?null:'d'+k,la:A.length(),lb:C.length(),qa:bs(A.clone().normalize(),n,new Q4()).invert(),qb:bs(C.clone().normalize(),n,new Q4()).invert(),up:fr?.062:h['d'+k].y,sh:fr?null:h[c].clone().sub(h['d'+k]),
      hq:fr?bs(V(0,-1,0),V(-sd,0,0),new Q4()).invert():null};});
  const SH=LG[2];
  function make(near,far,mat,s){const g=new THREE.Group(),bo={},L=[];for(const n of N){const b=new THREE.Bone(),p=par[n];b.position.copy(h[n]);if(p)b.position.sub(h[p]);(p?bo[p]:g).add(b);bo[n]=b;L.push(b);}
    const sk=new THREE.Skeleton(L,N.map(n=>new THREE.Matrix4().makeTranslation(-h[n].x,-h[n].y,-h[n].z))),mk=ge=>{const o=new THREE.SkinnedMesh(ge,mat);o.frustumCulled=false;o.receiveShadow=true;g.add(o);o.bind(sk,new THREE.Matrix4());return o;};
    const d={g,bo,s,near:mk(near),far:far?mk(far):null,D:{},M:{},T:0,x:0,y:0,z:0,yaw:0,v:0,t:Math.random()*9,up:1,upG:1,jaw:0,jawG:0,look:0,lookP:0,tilt:0,low:0,lowG:0,rear:0,rearG:0,run:0,sway:0,swV:0,vL:0,shake:0,shS:0,rt:0,rvV:0,legs:LG.map((c,i)=>({c,i,P:V(),F:V(),G:V(),u:1,dur:.3,lift:.1,w:0}))};
    d.near.castShadow=true;if(d.far)d.far.visible=false;for(const n of N){d.D[n]=new Q4();d.M[n]=V();}g.scale.setScalar(s);return d;}
  const q0=new Q4(),q1=new Q4(),q2=new Q4(),v0=V(),v1=V(),v2=V(),v3=V(),iM=new THREE.Matrix4(),fw=V(),rt=V(),upv=V();
  const homeL=(d,l,o)=>{const U=d.up;if(l.c.fr)return o.set(l.c.sd*mix(.155,.125,d.run),0,.165);return o.set(l.c.sd*mix(.125,mix(.10,.115,sm(0,.4,d.v)*0),U),0,mix(-.19,-.085,U));};
  const homeW=(d,l,o)=>{const c=Math.cos(d.yaw),s=Math.sin(d.yaw);homeL(d,l,v3);const x=v3.x*d.s,z=v3.z*d.s;o.set(d.x+x*c+z*s,0,d.z-x*s+z*c);o.y=H(o.x,o.z);return o;};
  function plant(d){d.up=d.upG;for(const l of d.legs){homeW(d,l,l.P);l.u=1;l.w=l.c.fr?1-d.up:1;}place(d,1);}
  function place(d,k){const e=.22*d.s,s=Math.sin(d.yaw),c=Math.cos(d.yaw),hf=H(d.x+s*e,d.z+c*e),hb=H(d.x-s*e,d.z-c*e),w=.13*d.s,hl=H(d.x+c*w,d.z-s*w),hr=H(d.x-c*w,d.z+s*w),q=1-.85*d.up;fw.set(s*2*e,cl(hf-hb,-1.3*e,1.3*e)*q,c*2*e).normalize();rt.set(c*2*w,cl(hl-hr,-w,w)*.4*q,-s*2*w).normalize();upv.crossVectors(fw,rt).normalize();rt.crossVectors(upv,fw).normalize();
    q0.setFromRotationMatrix(m.makeBasis(rt,upv,fw));if(k===1)d.g.quaternion.copy(q0);else d.g.quaternion.slerp(q0,k);const gy=mix((hf+hb)/2,H(d.x,d.z),.5);d.y+=(gy-d.y)*k;}
  const turn=(d,n,e,y,r)=>{d.D[n].copy(par[n]?d.D[par[n]]:q1.identity());if(y)d.D[n].multiply(q0.setFromAxisAngle(Y,y));if(e)d.D[n].multiply(q0.setFromAxisAngle(X,e));if(r)d.D[n].multiply(q0.setFromAxisAngle(Z,r));};
  const joint=(d,n)=>{const p=par[n];d.M[n].copy(h[n]).sub(h[p]).applyQuaternion(d.D[p]).add(d.M[p]);};
  const aim=(d,n,to)=>{const p=d.D[par[n]];v0.copy(dir[n]).applyQuaternion(p);d.D[n].setFromUnitVectors(v0,to).multiply(p);};
  function ik(d,l,T,bend){const c=l.c,S=d.M[c.a],z=v0.copy(T).sub(S);let L=z.length();z.multiplyScalar(1/L);L=cl(L,Math.abs(c.la-c.lb)+.03,(c.la+c.lb)*.992);const ca=cl((c.la*c.la+L*L-c.lb*c.lb)/(2*c.la*L),-1,1),sa=Math.sqrt(1-ca*ca),b=v1.copy(bend);b.addScaledVector(z,-b.dot(z)).normalize();
    const A=v2.copy(z).multiplyScalar(ca).addScaledVector(b,sa),C=V().copy(z).multiplyScalar(L).addScaledVector(A,-c.la).normalize(),n=A.clone().cross(C).normalize();bs(A.clone(),n,d.D[c.a]).multiply(c.qa);bs(C,n,d.D[c.b]).multiply(c.qb);joint(d,c.b);joint(d,c.c);}
  const tw=(k,a,b)=>Math.sin(k*a)*Math.sin(k*b+1.3);
  /* one frame. Set d.x d.z d.yaw d.v (metres a second) and the moods upG, lowG (press to the ground), jawG (0 shut .. 1 roar), rearG (arms and head thrown up), look (to 1.5 rad), lookP, tilt before */
  function pose(d,dt){const s=d.s;d.t+=dt;const k=Math.min(1,dt*9),e5=Math.min(1,dt*5);d.jaw+=(d.jawG-d.jaw)*Math.min(1,dt*(d.shake>.05?4.2:7));d.shS+=(d.shake-d.shS)*Math.min(1,dt*3);d.rt=d.shS>.01?d.rt+dt:0;d.low+=(d.lowG-d.low)*Math.min(1,dt*3.2);d.rvV+=((d.rearG-d.rear)*26-d.rvV*8.2)*dt;d.rear+=d.rvV*dt;
    d.up+=cl(d.upG-d.up,-dt*.95,dt*.7);const U=sm(0,1,d.up),Q=1-U,rn=sm(2.2,4.4,d.v)*Q;d.run+=(rn-d.run)*e5;const R=d.run,st=mix(mix(.34,.44,sm(.3,1.6,d.v)),.56,U)*s*mix(1,2.05,R),f=d.v/st,duty=mix(.64,.38,R);
    place(d,k);const T0=d.T;d.T=(d.T+f*dt)%1;const P2=d.T*6.2832,mv=sm(.05,.5,d.v),br=Math.sin(d.t*1.35),acc=cl((d.v-d.vL)/Math.max(dt,1e-3),-9,9);d.vL=d.v;
    /* ---- feet and hands on the ground */
    let busy=0;for(const l of d.legs)if(l.u<1)busy++;const sy=Math.sin(d.yaw),cy=Math.cos(d.yaw);
    for(const l of d.legs){const fr=l.c.fr,wg=fr?sm(l.c.sd>0?.02:.30,l.c.sd>0?.55:.92,1-d.up):1;l.w=wg;homeW(d,l,l.G);if(fr&&wg<.9){l.P.copy(l.G);l.u=1;continue;}
      const of=fr?(l.c.sd>0?mix(.27,.52,R):mix(.77,.64,R)):(l.c.sd>0?0:mix(.5,.13,R)),p0=(T0+of)%1,p1=(d.T+of)%1;
      if(d.v>.08){const lead=duty/Math.max(.2,f)*.5*d.v,rem=l.u<1?(1-l.u)*l.dur*d.v:0;l.G.x+=sy*(lead+rem);l.G.z+=cy*(lead+rem);l.G.y=H(l.G.x,l.G.z);}
      const far=Math.hypot(l.P.x-l.G.x,l.P.z-l.G.z);if(l.u>=1){const go=d.v>.08&&p0<duty&&p1>=duty;if(go||far>(d.v>.08?.5:.07)*s&&(d.v>.08||busy<1)){l.F.copy(l.P);l.u=0;l.dur=d.v>.08?cl((1-duty)/Math.max(.3,f),.13,.95):.42;l.lift=(d.v>.08?mix(mix(.045,.07,U),.10,R):.04)*s;busy++;}}
      if(l.u<1){l.u=Math.min(1,l.u+dt/l.dur);const e=l.u*l.u*(3-2*l.u);l.P.lerpVectors(l.F,l.G,e);l.P.y+=Math.sin(Math.pow(l.u,.8)*Math.PI)*l.lift;if(l.u>=1){l.P.copy(l.G);if(d.step)d.step(l);}}}
    /* ---- trunk: upright and hunched, or a hump back over four limbs */
    const fl=Math.sin(P2+.5)*R,bobU=(Math.cos(P2*2)*.010-.012)*mv*U,bobQ=(Math.cos(P2*2+.5)*.006*mv*(1-R)+Math.cos(P2+.4)*.022*R),sw=Math.sin(P2+.35)*mv*(1-R*.8),low=d.low,re=d.rear*U,lk=cl(d.look,-1.5,1.5);
    d.g.position.set(d.x,d.y,d.z);d.g.updateMatrixWorld(true);iM.copy(d.g.matrixWorld).invert();
    d.M.hips.set(-sw*mix(.008,.016,U),mix(.300-low*.055-R*.012,.478-low*.05,U)+mix(bobQ,bobU,U)+br*.0025,mix(-.135,-.112,U)-Math.sin(U*Math.PI)*.03);
    turn(d,'hips',mix(.98+fl*.16,.10+low*.25-re*.05+.02*Math.cos(P2*2)*mv,U),sw*mix(.09,.12,U),sw*mix(.04,.05,U));joint(d,'s1');
    turn(d,'s1',mix(.34-fl*.22+br*.012,.10+low*.1-re*.12,U),-sw*.08,-sw*.05);joint(d,'s2');turn(d,'s2',mix(.30-fl*.22,.10+low*.12-re*.16+br*.012,U),-sw*.09+lk*.10,-sw*.05);joint(d,'chest');
    turn(d,'chest',mix(.16-fl*.1+br*.02,.06+low*.1-re*.2+br*.025,U),-sw*.10+lk*.14,-sw*mix(.06,.03,U));if(d.shS>.01)d.D.chest.multiply(q0.setFromAxisAngle(Y,d.shS*Math.sin(d.rt*2.1)*.10));
    /* ---- neck and head: the skull stays level and watches */
    /* the roar is one big slow sweep of the whole neck with a fine deep shiver in it, never a twitch */const sk=d.shS*Math.sin(d.rt*2.1),sv=d.shS*(Math.sin(d.rt*33)+.6*Math.sin(d.rt*27+1))*.5,lp=d.lookP+br*.012+d.shS*.07*Math.sin(d.rt*3.3+.8)+sv*.008,nl=mix(-.10-low*.22+.06*R,.16-low*.25+re*.45,U);joint(d,'n1');v1.set(Math.sin(lk*.35),nl+lp*.3,Math.cos(lk*.35)).normalize();aim(d,'n1',v1);joint(d,'n2');v1.set(Math.sin(lk*.68+sk*.16),nl*.8+lp*.6+.05*Q,Math.cos(lk*.68)).normalize();aim(d,'n2',v1);
    joint(d,'head');const hy=lk+sk*.30,hp=-.30+lp+.06*Math.cos(P2*2+1)*mv*(1-R);v1.set(Math.sin(hy),hp,Math.cos(hy)).normalize();aim(d,'head',v1);const ro=d.tilt+sw*.04-sk*.14;if(ro)d.D.head.premultiply(q0.setFromAxisAngle(v1,ro));
    joint(d,'jaw');d.D.jaw.copy(d.D.head).multiply(q0.setFromAxisAngle(X,mix(-.30,.64,d.jaw)+.015*br+sv*.022*d.jaw+d.shS*.05*Math.sin(d.rt*4.2)));
    /* ---- loincloth: hangs straight down, a little late */
    d.swV+=(-d.sway*38-d.swV*5.5-acc*.30-d.v*1.6)*dt;d.sway+=d.swV*dt;for(const[n,a]of[['cf1',.9],['cf2',1.3],['cb1',.9],['cb2',1.4]]){const fwd=n[1]==='f',z=d.sway*a*.55+(fwd?mix(-.05,.16,U):-.10)+Math.sin(d.t*1.1+a)*.03+Math.sin(P2*2)*.06*mv;v1.set(Math.sin(d.t*.9+a)*.04+sw*.10*a,-1,fwd?Math.max(z,mix(-.5,.02,U)):Math.min(z,-.02)).normalize();joint(d,n);aim(d,n,v1);}
    /* ---- limbs */
    for(const l of d.legs){const c=l.c,sd=c.sd,T=V().copy(l.P).applyMatrix4(iM),li=l.u<1?Math.sin(l.u*Math.PI):0;joint(d,c.a);
      if(!c.fr){const ph=l.u<1?0:cl((v0.copy(l.P).applyMatrix4(iM).z-mix(-.19,-.085,U))*-3.2,0,1),pk=ph*mix(.5,.62,U)*mv,tl=li*mix(.5,.62,U)+pk*.8+Q*mix(.12,.30,R);T.y+=c.up;v0.copy(c.sh).applyQuaternion(q0.setFromAxisAngle(X,tl));T.add(v0);ik(d,l,T,v3.set(sd*mix(.38,.14,U),.25*Q,1));d.D[c.c].setFromAxisAngle(X,tl);joint(d,c.d);d.D[c.d].setFromAxisAngle(X,li*mix(.5,.35,U));continue;}
      const w=l.w,ar=(sd>0?-1:1)*Math.sin(P2+.5)*mv,S=d.M[c.a];
      /* hanging: long arms, elbows a little out, claws that never quite hold still */
      const tx=tw(d.t,.9,.53+sd*.1)*.012,hx=S.x+sd*mix(.055,.235,re)+tx,hyy=S.y-mix(.290,.02,re)+low*.05+li*0+Math.abs(ar)*.008,hz=S.z+mix(.035,.13,re)+ar*.085+low*.05;
      /* reaching for the ground on its way down */
      const arc=Math.sin(cl(w,0,1)*Math.PI);v3.set(T.x,T.y+c.up*.9,T.z-.028);const A=V(hx,hyy,hz).lerp(v3,w);A.z+=arc*.09;A.y+=arc*.05;A.y+=li*w*.012;
      ik(d,l,A,v3.set(sd*mix(.55,.75,w),mix(-.1,.25,w),mix(-1,-.55,w)));
      /* hand: planted it lies flat with the fingers forward; lifted it folds down */
      const lf=li*w,fx=sd*mix(.10,.16,w),f1=v1.set(fx+sd*re*.25,mix(-1,-.34-lf*1.1,w)+re*1.5,mix(.18,.94,w)+re*.3).normalize(),p1=v2.set(-sd*mix(1,.10,w)+sd*re*.7,mix(-.05,-1,w),mix(-.35,-.1,w)+re*.9).normalize();
      bs(f1,p1,q2);d.D[c.c].copy(q2).multiply(c.hq);const twi=i=>tw(d.t+i*1.7+sd,1.9,.7)*.10*(1-w);
      for(let i=0;i<4;i++){const g='g'+i+c.k,kn='k'+i+c.k,sp=(i-1.5)*mix(.06+re*.16,.24,w)*(1-lf*.6),cu=mix(-.10-.25*re,-.18-lf*.55,w)+twi(i),c2=mix(-.22+re*.1,.14-lf*.5,w)+twi(i+2);joint(d,g);d.D[g].copy(d.D[c.c]).multiply(q0.setFromAxisAngle(X,sp)).multiply(q0.setFromAxisAngle(Z,sd*cu));joint(d,kn);d.D[kn].copy(d.D[g]).multiply(q0.setFromAxisAngle(Z,sd*c2));}
      const n='th'+c.k;joint(d,n);d.D[n].copy(d.D[c.c]).multiply(q0.setFromAxisAngle(Z,-sd*mix(-.05,-.12+lf*.5,w))).multiply(q0.setFromAxisAngle(X,mix(0,-.95+lf*.5,w)));}
    for(const n of N){const b=d.bo[n],p=par[n];if(p)b.quaternion.copy(q0.copy(d.D[p]).invert().multiply(d.D[n]));else{b.quaternion.copy(d.D[n]);b.position.copy(d.M.hips);}}
    d.g.updateMatrixWorld(true);}
  return {make,pose,plant,rig,h,t,LG};}
