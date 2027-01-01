//--
(async()=>{for(let i=0;i<100&&(BOOT.busy()||!HIKER3D||!UNDERG.ready);i++){step(1);await new Promise(r=>setTimeout(r,700));}WEN.load();for(let i=0;i<60&&!WEN.ready&&!WEN.err;i++){step(1);await new Promise(r=>setTimeout(r,500));}
const best={x:-61.041821439769976,z:40.10706178616129,a:1.0355038957616798};window.BS_=best;tp(best.x,best.z);player.g.scale.setScalar(.001);st.energy=100;const w=WEN.make(2.9);window.WD_=w;w.x=best.x;w.z=best.z;w.yaw=best.a;WEN.K.plant(w);step(30,33);return 'BEST '+JSON.stringify(best)+' err '+WEN.err+' '+JSON.stringify([L.fogDensity,L.mist,L.fogStart,L.mistFalloff]);})()
//--
(()=>{Object.assign(L,{sun:1.25,ambient:.80,exposure:1.30,contrast:1.16,fogBright:1.0,fogStart:3,mistFalloff:.42,mistNoise:1,bloom:.95,tilt:0,tshift:0,vignette:.5,saturation:1.16,split:.55,glow:1.6,flash:1.35});
K.nightBg.setRGB(.060,.150,.205);K.duskBg.setRGB(.060,.150,.205);K.moon.setRGB(.62,.84,1);
const pn_=performance.now.bind(performance);window.VT_=pn_();let rs_=pn_(),vl_=VT_;performance.now=()=>{const r=pn_();if(vl_!==VT_){vl_=VT_;rs_=r;}return VT_+Math.min(38,(r-rs_)*.02);};const st0=step;window.stepV=(n,ms)=>{for(let i=0;i<n;i++){VT_+=ms;step(1,ms);}};
/* film-only light and air: moonbeams between the trees, drifting banks of fog, glowing motes, the creature's own light on the ground */
const AK={transparent:true,depthWrite:false,fog:false,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendEquationAlpha:THREE.AddEquation,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor};
window.AIR_=(()=>{const g=new THREE.Group();scene.add(g);const noise='float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n2(p)*.5+n2(p*2.1+3.)*.3+n2(p*4.3+7.)*.2;}';
 const fm=new THREE.ShaderMaterial(Object.assign({uniforms:{uT:{value:0},uC:{value:new THREE.Color(.20,.42,.52)},uK:{value:.42}},vertexShader:'varying vec2 vU;varying float vZ;attribute float s;varying float vS;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vS=w.x*.13+w.z*.17;vec4 p=viewMatrix*w;vZ=-p.z;gl_Position=projectionMatrix*p;}',fragmentShader:noise+'varying vec2 vU;varying float vZ,vS;uniform float uT,uK;uniform vec3 uC;void main(){vec2 q=vec2(vU.x*3.+vS*3.+uT*.035,vU.y*1.3+vS);float e=smoothstep(0.,.25,vU.x)*smoothstep(1.,.75,vU.x)*smoothstep(0.,.18,vU.y)*pow(1.-vU.y,1.6);float a=smoothstep(.34,.82,fb(q+fb(q*1.7-uT*.02)*.5))*e*uK*smoothstep(1.2,3.5,vZ);gl_FragColor=vec4(uC,a);}'},AK,{blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor}));
 const pl=new THREE.PlaneGeometry(1,1).translate(0,.5,0),F=[];let sd=5;const r=()=>{sd=sd*16807%2147483647;return sd/2147483647;};
 for(let i=0;i<26;i++){const f=-22+i*1.15,s=-9+r()*18,p=LOC_(f,s*(f>2?.5:1),-.25),m=new THREE.Mesh(pl,fm);m.position.set(...p);m.scale.set(9+r()*7,1.5+r()*1.7,1);m.renderOrder=20+i;m.frustumCulled=false;g.add(m);F.push(m);}
 const bm=new THREE.ShaderMaterial(Object.assign({uniforms:{uT:{value:0}},vertexShader:'varying vec2 vU;varying float vS;void main(){vU=uv;vS=modelMatrix[3].x*.7+modelMatrix[3].z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:noise+'varying vec2 vU;varying float vS;uniform float uT;void main(){float e=pow(sin(vU.x*3.1416),1.6)*smoothstep(0.,.22,vU.y)*smoothstep(1.,.55,vU.y);float s=.55+.45*n2(vec2(vU.x*7.+vS,uT*.12));gl_FragColor=vec4(vec3(.34,.62,.80)*e*s*.17,0.);}'},AK,{blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor})),B=[];
 for(let i=0;i<9;i++){const p=LOC_(-15+i*1.6+r(),-8+r()*17,-.5),m=new THREE.Mesh(pl,bm);m.position.set(...p);m.scale.set(1.0+r()*1.5,13,1);m.rotation.order='YXZ';m.renderOrder=15;m.frustumCulled=false;g.add(m);B.push(m);}
 const N=90,P=new Float32Array(N*3),PH=new Float32Array(N);for(let i=0;i<N;i++){const p=LOC_(-13+r()*18,-8+r()*16,.2+r()*2.6);P.set(p,i*3);PH[i]=r();}const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(P,3));pg.setAttribute('ph',new THREE.BufferAttribute(PH,1));
 const pm=new THREE.ShaderMaterial(Object.assign({uniforms:{uT:{value:0}},vertexShader:'attribute float ph;uniform float uT;varying float vA;varying vec3 vC;void main(){vec3 q=position+vec3(sin(uT*.35+ph*40.),sin(uT*.5+ph*70.)*.5,cos(uT*.3+ph*90.))*.5;vec4 p=viewMatrix*vec4(q,1.);vA=pow(.5+.5*sin(uT*1.3+ph*60.),3.);vC=ph<.6?vec3(.30,.95,.85):vec3(1.,.72,.28);gl_PointSize=clamp(46./-p.z,2.,16.);gl_Position=projectionMatrix*p;}',fragmentShader:'varying float vA;varying vec3 vC;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vC*pow(max(0.,1.-r),2.)*vA*.95,0.);}'},AK,{blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor})),pt=new THREE.Points(pg,pm);pt.frustumCulled=false;pt.renderOrder=40;g.add(pt);
 return {tick(){const t=VT_/1000%5000,c=camera.position;fm.uniforms.uT.value=bm.uniforms.uT.value=pm.uniforms.uT.value=t;for(const m of F)m.rotation.y=Math.atan2(c.x-m.position.x,c.z-m.position.z);for(const m of B){m.rotation.y=Math.atan2(c.x-m.position.x,c.z-m.position.z);m.rotation.z=.30;}},fm,bm};});
window.CY_=new THREE.PointLight(0x4fe8ff,0,7.5,1.6);scene.add(CY_);
const b=new THREE.SpotLight(0x9fdcff,1.9,46,.62,.7,1.1);b.castShadow=true;b.shadow.mapSize.set(1024,1024);b.shadow.camera.near=2;b.shadow.camera.far=30;b.shadow.bias=-.002;b.shadow.radius=3;scene.add(b,b.target);window.BL_=b;const f=new THREE.SpotLight(0xffb27a,.16,40,.9,1,1);scene.add(f,f.target);window.FL_=f;
window.LOC_=(f,s,y)=>{const b=BS_,sx=Math.sin(b.a),cz=Math.cos(b.a),x=b.x+sx*f+cz*s,z=b.z+cz*f-sx*s;return[x,heightAt(x,z,'rim')+y,z];};
window.AIR_=AIR_();window.LITE_=()=>{const w=WD_,c=CAMX,dx=w.x-c[0],dz=w.z-c[2],l=Math.hypot(dx,dz);BL_.position.set(w.x+dx/l*7+dz/l*5,w.y+7.5,w.z+dz/l*7-dx/l*5);BL_.target.position.set(w.x,w.y+1.3,w.z);FL_.position.set(c[0]-dz/l*4,c[1]+3,c[2]+dx/l*4);FL_.target.position.set(w.x,w.y+1.3,w.z);CYT_();};window.CYT_=()=>{const w=WD_,q=new THREE.Vector3();w.bo.chest.getWorldPosition(q);CY_.position.set(q.x+Math.sin(w.yaw)*1.15,w.y+.75,q.z+Math.cos(w.yaw)*1.15);CY_.intensity=.30*w.glow*(1+.20*Math.sin(w.t*1.9))*(1+w.jaw*.9);AIR_.tick();};
LAB_API.setTime(.75);L.fogDensity=.052;L.mist=.5;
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
{d:6,i(w){w.upG=w.up=1;put(w,.2,3.6,1,.1);w.v=0;},k(w,t,dt){w.v=0;const r=ss(.9,1.9,t)*(1-ss(4.0,5.0,t));w.lowG=.9*ss(0,.8,t)*(1-ss(.9,1.6,t));w.rearG=r;w.jawG=.08+.92*ss(1.2,2.1,t)*(1-ss(3.8,4.7,t));w.lookP=-.10*ss(0,.8,t)+.42*r-.08*ss(4.4,5.4,t);w.shake=ss(1.5,2.2,t)*(1-ss(3.5,4.4,t));w.glow=1+.9*r-.3*ss(4.8,5.8,t);w.tilt=.3*ss(4.9,5.8,t);cam([mx(4.0,3.3,ss(0,6,t)),mx(5.1,4.7,t/6),mx(.95,1.15,t/6)],[.2,3.65,mx(1.85,2.0,ss(.8,2,t))],mx(44,40,t/6));}},
{d:5.5,i(w){w.upG=w.up=1;w.sd=0;w.glow=1;along(w,5.6);w.yaw+=Math.PI;w.look=0;},k(w,t,dt){const v=.9*ss(.1,.8,t);w.v=v;w.sd+=v*dt;along(w,5.6-w.sd);w.yaw+=Math.PI;const g=ss(1.4,2.3,t)*(1-ss(3.5,4.3,t));w.look=-1.5*g;w.lookP=.02*g;w.yaw+=-.55*g;w.tilt=-.15*g;w.lowG=.2;w.jawG=.05;w.glow=1-.75*ss(3.6,5.3,t);L.fogDensity=mx(.052,.15,ss(2.5,5.5,t));cam([5.2,4.3,1.35],[-3.4,2.3,1.6],mx(30,27,t/5.5));}}];
window.SIM_=(k,to)=>{const s=SHOTS_[k],w=WD_;if(to===undefined||w.sk!==k||to<w.st){L.fogDensity=.052;Object.assign(w,{upG:1,up:1,jawG:0,jaw:.1,rearG:0,rear:0,lowG:0,low:0,look:0,lookP:0,tilt:0,v:0,run:0,shake:0,glow:1,vL:0,sway:0,swV:0});s.i(w);WEN.K.plant(w);w.step=l=>{(window.STP_=window.STP_||[]).push([k,+w.st.toFixed(2),l.c.fr,+w.v.toFixed(1)]);};w.sk=k;w.st=0;for(let i=0;i<48;i++){const q=w.v;w.v=0;WEN.K.pose(w,1/48);w.v=q;}}
  while(w.st<(to||0)-1e-6){w.st+=1/48;s.k(w,w.st,1/48);WEN.K.pose(w,1/48);WEN.fx(w,1/48);}if(!to)s.k(w,0,0);const c=CAMX;player.x=c[0]+(c[0]-c[3])*.35;player.z=c[2]+(c[2]-c[5])*.35;player.vx=player.vz=0;st.energy=100;LITE_();FL_.intensity=k===5?.30:.20;for(const H of WILD.herds){H.mode='graze';H.ht=1e9;H.t=1e9;H.m.forEach((d,i)=>{d.x=420+i*2;d.z=420;d.g.visible=false;});}for(const e of CH3D)if(e.kind!=='hiker'&&e.a&&hyp(e.a.x-w.x,e.a.z-w.z)<60)e.a.g.position.y=-99;W.on=false;W.I=0;try{PW.cd=1e9;}catch(e){}};
window.FILMC=window.FILMF=u=>{VT_+=1000/24;const F=window.FS_,n=Math.round(u*(F.n-1));SIM_(F.k,(n+(F.o||0))/24);};return 'LEN '+LEN_.toFixed(2);})()
//--
(()=>{const w=WD_;player.g.scale.setScalar(1);window.GI_=()=>{L.fogDensity=.05;const p=LOC_(5.3,3.9,0);tp(p[0],p[2]);player.rot=BS_.a+Math.PI;L.camYaw=BS_.a*180/Math.PI+YAW_;L.camDist=DIST_;L.camPitch=PIT_;window.CAMX=null;snapCam();Object.assign(w,{upG:1,up:1,jawG:0,jaw:.05,rearG:0,rear:0,lowG:.1,look:0,lookP:0,tilt:0,v:0,run:0,shake:0,glow:1.1,vL:0,sway:0,swV:0,gs:0});const q=LOC_(-1.5,3.3,0);w.x=q[0];w.z=q[2];w.yaw=BS_.a+.1;WEN.K.plant(w);w.gt=0;LGT_();};
window.YAW_=-12;window.DIST_=7;window.PIT_=11;
window.LGT_=()=>{const b=LOC_(-11,5,7.5);BL_.position.set(...b);BL_.target.position.set(w.x,w.y+1.2,w.z);BL_.intensity=1.7;const f=LOC_(2,-1,4);FL_.position.set(...f);FL_.target.position.set(w.x,w.y+1.3,w.z);FL_.intensity=.26;CYT_();};
window.GS_=dt=>{w.gt+=dt;const t=w.gt,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};keys.up=t>.3&&t<1.35;if(t>4.6)w.upG=0;w.lowG=.1+.4*ss(4.6,6,t);w.jawG=.05+.35*ss(5.6,6.2,t);const dx=player.x-w.x,dz=player.z-w.z;let e=Math.atan2(dx,dz)-w.yaw;e=Math.atan2(Math.sin(e),Math.cos(e));w.look=e*ss(.8,2,t);w.tilt=.45*ss(3.2,4.1,t)*(1-.5*ss(5.4,6,t));w.v=0;const c=Math.cos(w.yaw),s=Math.sin(w.yaw);w.x+=s*w.v*dt;w.z+=c*w.v*dt;WEN.K.pose(w,dt);WEN.fx(w,dt);st.energy=100;for(const e of CH3D)if(e.kind!=='hiker'&&e.a&&hyp(e.a.x-w.x,e.a.z-w.z)<60)e.a.g.position.y=-99;W.on=false;W.I=0;LGT_();};
window.FILMF=u=>{VT_+=1000/24;if(u===0)GI_();GS_(1/48);GS_(1/48);};
for(const H of WILD.herds){H.mode='graze';H.ht=1e9;H.t=1e9;H.m.forEach((d,i)=>{d.x=420+i*2;d.z=420;d.g.visible=false;});}
GI_();stepV(20,33);{const b=LOC_(-1.7,2.1,0),B=[{x:b[0],z:b[2]}];try{RUN.mow(B);RUN.clear(B);}catch(e){window.ME_=String(e);}}stepV(10,33);return 'G '+(window.ME_||'')+[player.x,player.z,camera.position.x-player.x,camera.position.z-player.z].map(v=>v.toFixed(1))+' sin '+Math.sin(BS_.a).toFixed(2);})()
//--
(()=>{player.g.scale.setScalar(.001);SIM_(4,3.0);stepV(5,20);return 1})()
//--
//SHOT z0
//--
(()=>{player.g.scale.setScalar(.001);SIM_(3,1.3);stepV(5,20);return 1})()
//--
//SHOT z1
//--
(()=>{const o=window.FILMF;player.g.scale.setScalar(1);window.FILMF=u=>{VT_+=1000/24;if(u===0)GI_();GS_(1/48);GS_(1/48);};GI_();stepV(25,33);GI_();return 1})()
//--
//FILM v3g 152
//--
(()=>{player.g.scale.setScalar(.001);keys.up=false;BL_.intensity=1.9;window.FILMF=FILMC;return 1})()
//--
(()=>{window.FS_={k:0,n:112,o:20};SIM_(0);stepV(25,33);SIM_(0);SIM_(0,20/24);stepV(2,20);return 'shot 0'})()
//--
//FILM v30 112
//--
(()=>{window.FS_={k:1,n:100,o:6};SIM_(1);stepV(25,33);SIM_(1);SIM_(1,6/24);stepV(2,20);return 'shot 1'})()
//--
//FILM v31 100
//--
(()=>{window.FS_={k:2,n:90,o:40};SIM_(2);stepV(25,33);SIM_(2);SIM_(2,40/24);stepV(2,20);return 'shot 2'})()
//--
//FILM v32 90
//--
(()=>{window.FS_={k:3,n:48,o:0};SIM_(3);stepV(25,33);SIM_(3);SIM_(3,0/24);stepV(2,20);return 'shot 3'})()
//--
//FILM v33 48
//--
(()=>{window.FS_={k:4,n:144,o:0};SIM_(4);stepV(25,33);SIM_(4);SIM_(4,0/24);stepV(2,20);return 'shot 4'})()
//--
//FILM v34 144
//--
(()=>{window.FS_={k:5,n:122,o:0};SIM_(5);stepV(25,33);SIM_(5);SIM_(5,0/24);stepV(2,20);return 'shot 5'})()
//--
//FILM v35 122
//--
JSON.stringify(window.STP_)
