/* Jan 1 s: AIR. Film light: the air itself. Every view ray walks through the mist that lies on the ground; each step asks how thick it is (height above the ground, slow drifting banks) and what light reaches it there: the moon or the low sun
   through the gaps of the trees (the light's own shadow picture), your flashlight's beam, fires and lamps. Worked out small, smoothed along surfaces, laid over the sharp picture. Also the darker, colder, more contrasty night. ?nofilm: as before */
const AIR=(()=>{const S={on:!/[?&]nofilm/.test(location.search)&&!LITE&&DEPTHOK,k:0,force:null,P:{haze:.016,mist:.8,moon:2.6,amb:1.45,flash:2.2,grade:.82}};const AU=S.U={airK:{value:0},airP:{value:new THREE.Vector4(.012,.2,1.5,0)},airA:{value:new THREE.Color()},airM:{value:new THREE.Color()},airF:{value:new THREE.Vector4(0,-99,0,0)},airD:{value:new THREE.Vector3(0,0,1)},
    airG:{value:0},tAir:{value:null},airR:{value:new THREE.Vector2(2,2)}};Object.assign(U,AU);if(!S.on)return Object.assign(S,{tick(){},run(){}});const PH=isTouch||LOWQ&&!DESK;
  const T=()=>new THREE.WebGLRenderTarget(2,2,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,format:THREE.RGBAFormat,depthBuffer:false}),A=T(),B=T();AU.tAir.value=A.texture;
  const VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const m=new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,depthTest:false,depthWrite:false,defines:{NS:PH?11:20,NF:NLP},fragmentShader:`#include <packing>
uniform sampler2D tShadow,tHt;uniform highp sampler2D tDepth;uniform mat4 shMat,projInv,camWorld;uniform vec3 sunW;uniform float time,shOn;uniform vec4 agB,airP,airF;uniform vec3 airA,airM,airD;uniform vec3 lp[NF];uniform vec3 lc[NF];uniform float lr[NF];varying vec2 vUv;
float h21(vec2 p){p=floor(p+.5);p-=289.*floor(p/289.+.0005);float a=(34.*p.x+1.)*p.x;a-=289.*floor(a/289.+.0005);a+=p.y;a=(34.*a+1.)*a;a-=289.*floor(a/289.+.0005);a=(34.*a+1.)*a;a-=289.*floor(a/289.+.0005);return (a+.5)/289.;}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y);}
float vis(vec3 p){vec4 c=shMat*vec4(p,1.);c.xyz/=c.w;vec2 e=abs(c.xy-.5)*2.;float w=1.-smoothstep(.72,.97,max(e.x,e.y));if(w<=0.||c.z>1.)return .6;float dz=unpackRGBAToDepth(texture2D(tShadow,c.xy));return mix(.6,step(c.z-.003,dz),w);}
void main(){float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float d=texture2D(tDepth,vUv).x;vec4 vp=projInv*vec4(vUv*2.-1.,d*2.-1.,1.);vp.xyz/=vp.w;vec3 wp=(camWorld*vec4(vp.xyz,1.)).xyz,co=camWorld[3].xyz,rd=wp-co;float D=length(rd);rd/=D;float L=min(D,52.);
  float dn=max(dot(rd,sunW),0.),ph=(.17+.80*dn*dn*dn*dn+.28*dn)*mix(1.,.55,smoothstep(.35,.9,-rd.y)),Tr=1.,t0=.35;vec3 acc=vec3(0.);vec3 s1=normalize(cross(sunW,vec3(0.,1.,0.))+1e-4),s2=cross(sunW,s1);
  for(int i=0;i<NS;i++){float a=float(i)/float(NS),b=float(i+1)/float(NS);a=t0+(L-t0)*mix(a,a*a,.72);b=t0+(L-t0)*mix(b,b*b,.72);float ds=b-a,t=a+ds*ign;vec3 q=co+rd*t;
    float gh=agB.y+agB.z*texture2D(tHt,q.xz/(2.*agB.x)+.5).r,h=max(q.y-gh,0.);float n=vn(q.xz*.15+vec2(time*.055,time*.02))*.62+vn(q.xz*.41-vec2(time*.05,h*.35))*.38;
    float lay=exp(-h*airP.z),dens=airP.x*(.35+.65*exp(-h*.13))+airP.y*lay*(.16+.84*smoothstep(.40,.82,n));
    float an=(float(i)+ign*7.)*2.39996,r_=.35*sqrt(fract(float(i)*.618+ign));float v=shOn>.5?vis(q+(s1*cos(an)+s2*sin(an))*r_):.5;
    /* beams: the light comes through the crowns in bundles; the pattern runs along the light, so it stands in the air as slanting shafts */vec2 gp=vec2(dot(q,s1),dot(q,s2))*.62+vec2(time*.012,0.);float bm=vn(gp)*.68+vn(gp*2.4+7.)*.32;bm=.35+1.75*smoothstep(.42,.70,bm);
    vec3 li=airA+airM*v*ph*bm;
    if(airF.w>0.){vec3 fv=q-airF.xyz;float fl=length(fv)+.05,c=dot(fv/fl,airD);li+=vec3(1.,.80,.50)*airF.w*(smoothstep(.885,.985,c)*.8+smoothstep(.97,.998,c)*.6)/(1.+fl*fl*.10)*smoothstep(.2,1.2,fl);}
    for(int k=0;k<NF;k++){vec3 dv=q-lp[k];li+=lc[k]*.55*exp(-dot(dv,dv)/(lr[k]*lr[k]*1.9));}
    float op=1.-exp(-dens*ds);acc+=Tr*op*li;Tr*=1.-op;if(Tr<.02)break;}
  gl_FragColor=vec4(sqrt(clamp(acc*.5,0.,1.)),1.-Tr);}`});
  const bu={tIn:{value:null},tDepth:U.tDepth,projInv:U.projInv,dir:{value:new THREE.Vector2()}},bl=new THREE.ShaderMaterial({uniforms:bu,vertexShader:VS,depthTest:false,depthWrite:false,fragmentShader:`uniform sampler2D tIn;uniform highp sampler2D tDepth;uniform mat4 projInv;uniform vec2 dir;varying vec2 vUv;float lz(vec2 q){return 1./max(1e-4,projInv[2][3]*(texture2D(tDepth,q).x*2.-1.)+projInv[3][3]);}
void main(){float z=lz(vUv);vec4 a=texture2D(tIn,vUv);float w=1.;for(int i=1;i<4;i++)for(int k=0;k<2;k++){vec2 q=vUv+dir*float(i)*(k==0?1.3:-1.3);float g=exp(-float(i*i)*.16-abs(lz(q)-z)/(.05*z+.15)*1.2);a+=texture2D(tIn,q)*g;w+=g;}gl_FragColor=a/w;}`});
  const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m),sc=new THREE.Scene();quad.frustumCulled=false;sc.add(quad);const go=(x,t)=>{quad.material=x;renderer.setRenderTarget(t);renderer.render(sc,postCam);};let W_=0,H_=0;
  S.run=()=>{if(AU.airK.value<.004)return;const s=PH?2:1;if(W_!==rt.width||H_!==rt.height){W_=rt.width;H_=rt.height;const a=Math.max(2,W_>>s),b=Math.max(2,H_>>s);A.setSize(a,b);B.setSize(a,b);AU.airR.value.set(1/a,1/b);}
    go(m,A);for(const k of[1,2.2]){bu.tIn.value=A.texture;bu.dir.value.set(k/A.width,0);go(bl,B);bu.tIn.value=B.texture;bu.dir.value.set(0,k/A.height);go(bl,A);}};
  /* ---- little lights in the air: slow, soft, blinking, round you at night */
  const N=PH?80:150,bp=new Float32Array(N*3),bs=new Float32Array(N*2);for(let i=0;i<N;i++){bp[i*3]=Math.random();bp[i*3+1]=Math.random();bp[i*3+2]=Math.random();bs[i*2]=Math.random();bs[i*2+1]=Math.random();}
  const bg=new THREE.BufferGeometry();bg.setAttribute('position',new THREE.BufferAttribute(bp,3));bg.setAttribute('s',new THREE.BufferAttribute(bs,2));const bU={uT:U.time,uC:{value:new THREE.Vector3()},uK:{value:0},tHt:U.tHt,agB:U.agB,uPx:{value:600}};
  const bugs=new THREE.Points(bg,new THREE.ShaderMaterial({uniforms:bU,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
    vertexShader:`attribute vec2 s;uniform float uT,uK,uPx;uniform vec3 uC;uniform vec4 agB;uniform sampler2D tHt;varying vec3 vC;void main(){vec3 R=vec3(30.,0.,30.);vec2 w=position.xz*30.+vec2(sin(uT*.11+s.x*40.),cos(uT*.09+s.y*50.))*1.4+vec2(sin(uT*.43+s.y*90.),cos(uT*.37+s.x*70.))*.35;
      vec2 p=mod(w-uC.xz+15.,30.)-15.+uC.xz;float gh=agB.y+agB.z*texture2D(tHt,p/(2.*agB.x)+.5).r;float y=gh+.35+pow(position.y,1.5)*4.6+sin(uT*.5+s.x*30.)*.25;vec4 v=viewMatrix*vec4(p.x,y,p.y,1.);float d=length(p-uC.xz);
      float b=smoothstep(.15,1.,.5+.5*sin(uT*(.7+s.y*.9)+s.x*60.));vC=mix(vec3(.55,1.,.62),vec3(1.,.86,.45),step(.72,s.x))*b*uK*(1.-smoothstep(11.,15.,d))*smoothstep(1.,2.4,-v.z);gl_PointSize=clamp(uPx*.20*(.5+.8*s.y)/-v.z,2.,uPx*.05);gl_Position=projectionMatrix*v;}`,
    fragmentShader:`varying vec3 vC;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;float g=exp(-r*r*14.)*1.6+pow(1.-r,2.5)*.38;gl_FragColor=vec4(vC*g,0.);}`}));bugs.frustumCulled=false;bugs.renderOrder=30;bugs.visible=false;bugs.userData.noTag=1;bugs.name='AIRBUGS';scene.add(bugs);
  const v0=new THREE.Vector3(),v1=new THREE.Vector3();
  S.tick=(dt,night)=>{const P=S.P,e=Math.sin(st.t*Math.PI*2),out=!INT.on&&U.tHt.value&&(player.level||'rim')==='rim'?1:0,dr=window.DRONE&&DRONE.on?clamp(1-(DRONE.alt||0)/40,.15,1):1,dawn=smooth(-.16,-.02,e)*(1-smooth(.10,.30,e)),I=W.I||0,rn=W.kind==='rain'?I:0,sn=W.kind==='snow'?I:0;
    const g=S.force!==null?S.force:out*Math.max(night,dawn*.9);S.k+=(g-S.k)*Math.min(1,dt*2.5);if(S.force!==null||!out)S.k=g;const k=S.k;AU.airK.value=k;AU.airG.value=k*clamp(night,0,1)*P.grade;U_K=k;if(k<.004){bugs.visible=false;return;}
    /* this takes the place of the old flat mist and shafts */U.mist.value*=1-.9*k;U.shaft.value*=1-k;U.fogDensity.value*=1-.25*k*(1-I);
    const wet=.75+.5*Math.sin(((st.day||1)*2.3+1)*1.7);AU.airP.value.set(P.haze*(1+1.6*sn+1.2*rn+dawn),P.mist*(wet*(1+.6*dawn)+.5*rn),1.35-.3*rn,0);
    const n=clamp(night,0,1),ex=U.fogExpo.value*.9,c=AU.airA.value,mc=AU.airM.value;c.setRGB(.026,.043,.060).multiplyScalar(ex*P.amb);mc.setRGB(.66,.86,1.0).multiplyScalar(ex*P.moon*smooth(.02,.2,-e)*(1-.7*I));
    if(n<1){const s=U.sunC.value,q=(1-n);c.r+=U.fogColor.value.r*.34*q*ex;c.g+=U.fogColor.value.g*.36*q*ex;c.b+=U.fogColor.value.b*.40*q*ex;if(e>-.04){mc.r+=s.r*1.05*q*ex;mc.g+=s.g*.80*q*ex;mc.b+=s.b*.52*q*ex;}}
    const f=player.flash;if(f&&f.intensity>.02){f.getWorldPosition(v0);f.target.getWorldPosition(v1);AU.airF.value.set(v0.x,v0.y,v0.z,f.intensity*1.5*P.flash);AU.airD.value.copy(v1).sub(v0).normalize();}else AU.airF.value.w=0;
    bU.uC.value.copy(camera.position).lerp(v0.set(player.x,player.y,player.z),camera.position.distanceTo(v0.set(player.x,player.y,player.z))>14?1:.3);bU.uK.value=k*n*(1-.85*rn)*(1-.5*sn)*2.0;bU.uPx.value=rt.height;bugs.visible=bU.uK.value>.02;};let U_K=0;
  return S;})();window.AIR=AIR;
