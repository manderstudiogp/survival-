R.setClearColor(0x0b1012);S.fog=new THREE.Fog(0x0b1012,7,16);S.children.forEach(o=>{if(o.isHemisphereLight){o.intensity=.32;o.color.set(0xa8c8d8);o.groundColor.set(0x1c1a14);}if(o.isDirectionalLight){o.color.set(0xbfe0ff);o.intensity=.45;o.position.set(3,8,7);}});
const ct=T('cryptkit_color.webp'),cg=T('cryptkit_glow.webp'),mk=new THREE.MeshStandardMaterial({map:ct,emissiveMap:cg,emissive:0xffffff,emissiveIntensity:1.4,roughness:.8,alphaTest:.4,side:2}),mw=new THREE.MeshStandardMaterial({map:ct,transparent:true,depthWrite:false,side:2,roughness:.5,emissive:0x8fa8a4,emissiveIntensity:.10}),mg=new THREE.MeshPhysicalMaterial({color:0xbfe8e6,transparent:true,opacity:.10,roughness:.05,depthWrite:false});
const sp=new THREE.MeshStandardMaterial({map:T('spiderling_color.webp'),normalMap:T('dweller_normal.webp'),emissiveMap:T('dweller_glow.webp'),emissive:0x8ffff0,emissiveIntensity:1.5,roughness:.45});
const st=new THREE.TextureLoader().load('/home/claude/survival-/models/ground_rock.jpg');st.wrapS=st.wrapT=1000;st.repeat.set(3,2);const wall=new THREE.MeshStandardMaterial({map:st,roughness:.95,color:0x8a8a80});
const put=(g,m,x,y,z,s,ry,rz)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.scale.setScalar(s||1);o.rotation.set(0,ry||0,rz||0);o.castShadow=o.receiveShadow=m!==mw&&m!==mg;S.add(o);return o;};window.put=put;
const pl=(w,h,x,y,z,rx,ry)=>{const o=new THREE.Mesh(new THREE.PlaneGeometry(w,h),wall);o.position.set(x,y,z);o.rotation.set(rx,ry,0);o.receiveShadow=true;S.add(o);};pl(12,12,0,0,0,-Math.PI/2,0);pl(9,4,0,2,-3,0,0);pl(9,4,-4,2,0,0,Math.PI/2);
put(A.web_corner,mw,-3.97,3.2,-2.95,2.2);put(A.web_corner,mw,-3.96,3.2,-2.9,1.7,Math.PI/2*-1);put(A.web_orb,mw,1.75,1.55,-1.6,2.0,-.25);put(A.web_ceiling,mw,-1.9,2.6,-2.1,2.2);
put(A.beam,mk,1.7,2.9,-1.6,1.2);for(let i=0;i<20;i++)put(A['strand_'+i%5],mk,.55+i*.125,2.85,-1.6+((i*7)%5-2)*.05,.95+((i*3)%4)*.06,i*1.9);
for(const[x,z,s,r]of[[-2.2,-.6,.9,.6],[-1.2,.1,.75,.2],[-.3,-.9,1.0,-.2],[-1.7,1.0,.62,.5],[.3,.5,.7,-.5],[-3.0,.4,.8,1.]])put(D.dweller,sp,x,0,z,s,r);
const t=pl;['dream_tree','dream_storm','dream_summer'].forEach((k,i)=>{const x=2.55+i*.5,z=.9-i*.1;put(A.jar,mk,x,.0,z,1.5);put(A[k],mk,x,0,z,1.5);put(A.jar_glass,mg,x,0,z,1.5);});
window.a=new THREE.PointLight(0xffa050,1.1,7,2);a.position.set(2.7,1.1,1.9);S.add(a);window.b=new THREE.PointLight(0x6fe8dc,.9,6,2);b.position.set(-1.6,1.3,0);S.add(b);
//--
a.intensity=1.5;b.intensity=1.7;S.children.forEach(o=>{if(o.isHemisphereLight)o.intensity=.6;});C.position.set(.3,1.6,5.9);cell(0,1,1,()=>{C.fov=40;C.updateProjectionMatrix();C.lookAt(-.2,1.25,-1.2);});
//--
C.position.set(3.1,.55,2.5);cell(0,1,1,()=>{C.fov=32;C.updateProjectionMatrix();C.lookAt(3.0,.27,.8);});
