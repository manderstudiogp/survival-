//--
(async()=>{for(let i=0;i<100&&(BOOT.busy()||!HIKER3D||!UNDERG.ready);i++){step(1);await new Promise(r=>setTimeout(r,700));}WEN.load();for(let i=0;i<60&&!WEN.ready&&!WEN.err;i++){step(1);await new Promise(r=>setTimeout(r,500));}
const best={x:-61.041821439769976,z:40.10706178616129,a:1.0355038957616798};window.BS_=best;tp(best.x,best.z);player.g.scale.setScalar(.001);st.energy=100;const w=WEN.make(2.9);window.WD_=w;w.x=best.x;w.z=best.z;w.yaw=best.a;WEN.K.plant(w);step(30,33);return 'BEST '+JSON.stringify(best)+' err '+WEN.err+' '+JSON.stringify([L.fogDensity,L.mist,L.fogStart,L.mistFalloff]);})()
//--
(()=>{Object.assign(L,{sun:1.5,ambient:1.15,exposure:1.25,fogBright:1.9,saturation:.72,fogStart:3,mistFalloff:.5,mistNoise:.8,bloom:.7,tilt:0,tshift:0,vignette:.45});
const b=new THREE.SpotLight(0x9fd4ff,.85,46,.75,.8,1.2);scene.add(b,b.target);window.BL_=b;const f=new THREE.SpotLight(0x86a8d8,.16,40,.9,1,1);scene.add(f,f.target);window.FL_=f;
window.LOC_=(f,s,y)=>{const b=BS_,sx=Math.sin(b.a),cz=Math.cos(b.a),x=b.x+sx*f+cz*s,z=b.z+cz*f-sx*s;return[x,heightAt(x,z,'rim')+y,z];};
window.LITE_=()=>{const w=WD_,c=CAMX,dx=w.x-c[0],dz=w.z-c[2],l=Math.hypot(dx,dz);BL_.position.set(w.x+dx/l*7+dz/l*5,w.y+7.5,w.z+dz/l*7-dx/l*5);BL_.target.position.set(w.x,w.y+1.3,w.z);FL_.position.set(c[0]-dz/l*4,c[1]+3,c[2]+dx/l*4);FL_.target.position.set(w.x,w.y+1.3,w.z);};
LAB_API.setTime(.75);L.fogDensity=.062;L.mist=.62;
const PA=[[-8.2,2.0],[-6.2,1.9],[-4.6,1.95],[-3.1,2.5],[-1.5,3.1],[.3,3.7],[3,4.3],[6.2,4.2]];const cv=new THREE.CatmullRomCurve3(PA.map(p=>new THREE.Vector3(p[0],0,p[1])));cv.arcLengthDivisions=400;const LEN_=cv.getLength();window.PLEN_=LEN_;
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);},mx=(a,b,k)=>a+(b-a)*k;
const put=(w,f,s,yf,ys)=>{const p=LOC_(f,s,0);w.x=p[0];w.z=p[2];if(yf!==undefined)w.yaw=BS_.a+Math.atan2(ys,yf);};
const along=(w,d)=>{const u=Math.min(1,Math.max(0,d/LEN_)),p=cv.getPointAt(u),q=cv.getTangentAt(u);put(w,p.x,p.z,q.x,q.z);};
const cam=(c,t,f)=>{window.CAMX=[...LOC_(...c),...LOC_(...t),f];};
const rel=(w)=>{const b=BS_,sx=Math.sin(b.a),cz=Math.cos(b.a),dx=w.x-b.x,dz=w.z-b.z;return[dx*sx+dz*cz,dx*cz-dz*sx];};
/* each shot: dur, init(w), tick(w,t,dt) -> sets mood, place, camera */
window.SHOTS_=[
{d:6,i(w){w.sd=0;w.upG=w.up=1;along(w,0);w.look=.1;},k(w,t,dt){const v=1.05*ss(.9,1.8,t)*(1-ss(5.6,6.2,t));w.v=v;w.sd+=v*dt;along(w,w.sd);w.lowG=.25;w.tilt=.08*Math.sin(t*.7);w.look=.12*Math.sin(t*.9);cam([mx(5.9,4.7,t/6),3.9,1.05],[-4.2,2.2,1.75],mx(30,28,t/6));}},
{d:4.6,i(w){w.upG=w.up=1;put(w,-.4,3.4,1,.12);w.v=0;},k(w,t,dt){w.v=0;w.lowG=.35*ss(.5,2,t);w.look=-.9+1.35*ss(.7,1.7,t);w.tilt=.55*ss(1.9,2.6,t)*(1-.35*ss(3.6,4.3,t));w.lookP=-.05*ss(2,3,t);w.jawG=.10+.38*ss(3.1,3.5,t)*(1-ss(4.1,4.4,t));cam([mx(3.3,2.7,t/4.6),4.7,1.95],[-.1,3.55,2.02],31);}},
{d:5.4,i(w){w.upG=w.up=1;put(w,-2.3,3.0,1,.12);w.sd=0;},k(w,t,dt){if(t>.35)w.upG=0;const v=.95*ss(2.4,3.3,t);w.v=v;w.sd+=v*dt;put(w,-2.3+w.sd,3.0+w.sd*.02,1,.05);w.look=.35-.9*ss(1.9,2.7,t)+.75*ss(3.5,4.3,t);w.tilt=.12*Math.sin(t*1.3);w.lowG=.35*ss(1.5,3,t);w.jawG=.12+.1*Math.sin(t*2);cam([mx(3.9,3.6,t/5.4),4.2,mx(1.35,.75,ss(0,2.2,t))],[mx(-2.0,-.3,ss(1.8,5,t)),3.0,mx(1.55,.85,ss(.3,1.8,t))],mx(36,40,ss(2,5,t)));}},
{d:2.5,i(w){w.upG=w.up=0;w.sd=0;put(w,-6.4,1.95,1,0);w.run=.6;w.v=3;},k(w,t,dt){const v=mx(3.5,6.2,ss(0,.7,t));w.v=v;w.sd+=v*dt;along(w,1.4+w.sd);w.lowG=.6;w.jawG=.5+.5*ss(.9,1.5,t);w.look=0;const r=rel(w);cam([5.6,2.1,.62],[mx(r[0],5,.0),r[1],.85],mx(34,46,ss(.9,1.9,t)));}},
{d:5,i(w){w.upG=w.up=1;put(w,.2,3.6,1,.1);w.v=0;},k(w,t,dt){w.v=0;const r=ss(.7,1.2,t)*(1-ss(3.1,3.8,t));w.lowG=.8*ss(0,.55,t)*(1-ss(.65,.9,t));w.rearG=r;w.jawG=r>.2?1:.1;w.lookP=.34*r-.10*ss(3.6,4.4,t);w.shake=r*ss(1,1.3,t)*.9;w.glow=1+.9*r-.35*ss(3.6,4.6,t);w.tilt=.3*ss(3.9,4.7,t);const q=r*.018;cam([mx(3.9,3.5,t/5)+Math.sin(t*71)*q,4.9+Math.sin(t*57)*q,1.0+Math.sin(t*63)*q],[.2,3.65,1.95],43);}},
{d:5.5,i(w){w.upG=w.up=1;w.sd=0;w.glow=1;along(w,5.6);w.yaw+=Math.PI;w.look=0;},k(w,t,dt){const v=.9*ss(.1,.8,t);w.v=v;w.sd+=v*dt;along(w,5.6-w.sd);w.yaw+=Math.PI;const g=ss(1.4,2.3,t)*(1-ss(3.5,4.3,t));w.look=-1.5*g;w.lookP=.02*g;w.yaw+=-.55*g;w.tilt=-.15*g;w.lowG=.2;w.jawG=.05;w.glow=1-.75*ss(3.6,5.3,t);L.fogDensity=mx(.062,.15,ss(2.5,5.5,t));cam([5.2,4.3,1.35],[-3.4,2.3,1.6],mx(30,27,t/5.5));}}];
window.SIM_=(k,to)=>{const s=SHOTS_[k],w=WD_;if(to===undefined||w.sk!==k||to<w.st){L.fogDensity=.062;Object.assign(w,{upG:1,up:1,jawG:0,jaw:.1,rearG:0,rear:0,lowG:0,low:0,look:0,lookP:0,tilt:0,v:0,run:0,shake:0,glow:1,vL:0,sway:0,swV:0});s.i(w);WEN.K.plant(w);w.step=l=>{(window.STP_=window.STP_||[]).push([k,+w.st.toFixed(2),l.c.fr,+w.v.toFixed(1)]);};w.sk=k;w.st=0;for(let i=0;i<48;i++){const q=w.v;w.v=0;WEN.K.pose(w,1/48);w.v=q;}}
  while(w.st<(to||0)-1e-6){w.st+=1/48;s.k(w,w.st,1/48);WEN.K.pose(w,1/48);WEN.fx(w,1/48);}if(!to)s.k(w,0,0);const c=CAMX;player.x=c[0]+(c[0]-c[3])*.35;player.z=c[2]+(c[2]-c[5])*.35;player.vx=player.vz=0;st.energy=100;LITE_();FL_.intensity=k===5?.34:k===0?.22:.16;for(const H of WILD.herds){H.mode='graze';H.ht=1e9;H.t=1e9;H.m.forEach((d,i)=>{d.x=420+i*2;d.z=420;d.g.visible=false;});}for(const e of CH3D)if(e.kind!=='hiker'&&e.a&&hyp(e.a.x-w.x,e.a.z-w.z)<60)e.a.g.position.y=-99;W.on=false;W.I=0;try{PW.cd=1e9;}catch(e){}};
window.FILMF=u=>{const F=window.FS_,n=Math.round(u*(F.n-1));SIM_(F.k,n/24);};return 'LEN '+LEN_.toFixed(2);})()
//--
(()=>{const w=WD_;player.g.scale.setScalar(1);window.GI_=()=>{L.fogDensity=.05;const p=LOC_(5.3,3.9,0);tp(p[0],p[2]);player.rot=BS_.a+Math.PI;L.camYaw=BS_.a*180/Math.PI+YAW_;L.camDist=DIST_;L.camPitch=PIT_;window.CAMX=null;snapCam();Object.assign(w,{upG:1,up:1,jawG:0,jaw:.05,rearG:0,rear:0,lowG:.1,look:0,lookP:0,tilt:0,v:0,run:0,shake:0,glow:1.1,vL:0,sway:0,swV:0,gs:0});const q=LOC_(-1.5,3.3,0);w.x=q[0];w.z=q[2];w.yaw=BS_.a+.1;WEN.K.plant(w);w.gt=0;LGT_();};
window.YAW_=-12;window.DIST_=7;window.PIT_=11;
window.LGT_=()=>{const b=LOC_(-11,5,7.5);BL_.position.set(...b);BL_.target.position.set(w.x,w.y+1.2,w.z);BL_.intensity=.8;const f=LOC_(2,-1,4);FL_.position.set(...f);FL_.target.position.set(w.x,w.y+1.3,w.z);FL_.intensity=.20;};
window.GS_=dt=>{w.gt+=dt;const t=w.gt,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};keys.up=t>.3&&t<1.35;if(t>4.6)w.upG=0;w.lowG=.1+.4*ss(4.6,6,t);w.jawG=.05+.35*ss(5.6,6.2,t);const dx=player.x-w.x,dz=player.z-w.z;let e=Math.atan2(dx,dz)-w.yaw;e=Math.atan2(Math.sin(e),Math.cos(e));w.look=e*ss(.8,2,t);w.tilt=.45*ss(3.2,4.1,t)*(1-.5*ss(5.4,6,t));w.v=0;const c=Math.cos(w.yaw),s=Math.sin(w.yaw);w.x+=s*w.v*dt;w.z+=c*w.v*dt;WEN.K.pose(w,dt);WEN.fx(w,dt);st.energy=100;for(const e of CH3D)if(e.kind!=='hiker'&&e.a&&hyp(e.a.x-w.x,e.a.z-w.z)<60)e.a.g.position.y=-99;W.on=false;W.I=0;LGT_();};
window.FILMF=u=>{if(u===0)GI_();GS_(1/48);GS_(1/48);};
for(const H of WILD.herds){H.mode='graze';H.ht=1e9;H.t=1e9;H.m.forEach((d,i)=>{d.x=420+i*2;d.z=420;d.g.visible=false;});}
GI_();step(20,33);{const b=LOC_(-1.7,2.1,0),B=[{x:b[0],z:b[2]}];try{RUN.mow(B);RUN.clear(B);}catch(e){window.ME_=String(e);}}step(10,33);return 'G '+(window.ME_||'')+[player.x,player.z,camera.position.x-player.x,camera.position.z-player.z].map(v=>v.toFixed(1))+' sin '+Math.sin(BS_.a).toFixed(2);})()
//--
(()=>{for(let i=0;i<40;i++){FILMF(.5);step(1,41.667);}return 1})()
//--
//SHOT q0
//--
(()=>{for(let i=0;i<112;i++){FILMF(.5);step(1,41.667);}return 1})()
//--
//SHOT q1
//--
(()=>{GI_();step(10,33);GI_();return 1})()
//--
//FILM weng 168
//--
(()=>{player.g.scale.setScalar(.001);keys.up=false;BL_.intensity=.85;window.FILMF=u=>{const F=window.FS_,n=Math.round(u*(F.n-1));SIM_(F.k,n/24);};window.FS_={k:2,n:130};SIM_(2);step(30,33);SIM_(2);step(3,20);return 1})()
//--
//FILM wen2b 130
//--
JSON.stringify(window.STP_)
