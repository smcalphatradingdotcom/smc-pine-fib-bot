import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {FXAAShader} from 'three/addons/shaders/FXAAShader.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const AA=+(new URLSearchParams(location.search).get('aa')||0);const Q=+(new URLSearchParams(location.search).get('q')||1);           // render scale
const W=1080,H=1920,V3=THREE.Vector3,PI=Math.PI,sin=Math.sin,cos=Math.cos;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const out=x=>1-Math.pow(1-cl(x),3),back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
R.setPixelRatio(1);R.setSize(W*Q,H*Q,false);R.toneMapping=THREE.NeutralToneMapping;R.toneMappingExposure=1.08;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const env=new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;
const cam=new THREE.PerspectiveCamera(38,W/H,.05,400);
const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(W*Q,H*Q,{type:THREE.HalfFloatType,samples:AA}));
const rp=new RenderPass(new THREE.Scene(),cam),bloom=new UnrealBloomPass(new THREE.Vector2(W*Q/3,H*Q/3),.5,.5,.9);
comp.addPass(rp);comp.addPass(bloom);comp.addPass(new OutputPass());if(!AA){const f=new ShaderPass(FXAAShader);f.uniforms.resolution.value.set(1/(W*Q),1/(H*Q));comp.addPass(f)}bloom.setSize(W*Q/3,H*Q/3);
const C=document.createElement('canvas');C.width=W*Q;C.height=H*Q;const X=C.getContext('2d');document.body.append(C);
// ---------- models
const L=new GLTFLoader(),G={};
const PV={staff:[.72,3.72,0],head:[0,4.15,0],armL:[-.72,3.72,0],armR:[.72,3.72,0],scarf:[-.3,3.95,-.4],cape:[0,4,0],water:[0,3,0],chakram:[1.62,4.95,.5],portal:[0,2.75,-1.9],body:[0,0,0]};
async function load(n){const g=(await L.loadAsync('m/'+n+'.glb')).scene;G[n]=g}
function make(n){
 const root=new THREE.Group(),P={};
 G[n].children.forEach(o=>{const k=o.name.replace('P_','');let pv=[...(PV[k]||[0,0,0])];if(n==='airu'){if(k==='head')pv=[0,2.7,0];if(k[0]==='a')pv=[k==='armL'?-.8:.8,2.15,0]}
  if(n==='vayuveg'&&k==='scarf')pv=[.2,3.95,-.4];
  const g=new THREE.Group();g.position.set(...pv);const m=o.clone(true);m.position.set(-pv[0],-pv[1],-pv[2]);
  m.traverse(q=>{if(q.isMesh){q.castShadow=true;q.receiveShadow=true;if(k==='scarf'||k==='cape'||k==='body'){q.geometry=q.geometry.clone();q.userData.b=q.geometry.attributes.position.array.slice();q.userData.n=q.geometry.attributes.normal.array.slice()}}});
  g.add(m);g.userData.m=m;root.add(g);P[k]=g;g.userData.p=pv});
 root.userData.P=P;return root}
const deg=PI/180;
function legs(c,L){const g=c.userData.P.body;if(!L&&!c.userData.lg)return;L=L||[0,0,0,0];c.userData.lg=L.some(x=>x);
 g.traverse(q=>{const b=q.userData&&q.userData.b;if(!b)return;const n=q.userData.n,A=q.geometry.attributes.position.array,Nn=q.geometry.attributes.normal.array;
 for(let i=0;i<b.length;i+=3){let x=b[i],y=b[i+1],z=b[i+2],nx=n[i],ny=n[i+1],nz=n[i+2];if(y<2.62){const s=x<0?0:2,w=ss(2.62,2.0,y)*ss(-.02,.16,Math.abs(x)),k=ss(1.75,1.2,y)*w;
  if(k>0){const a=L[s+1]*deg*k,C=cos(a),S=sin(a),dy=y-1.45,dz=z;y=1.45+dy*C-dz*S;z=dy*S+dz*C;const m=ny*C-nz*S;nz=ny*S+nz*C;ny=m}
  if(w>0){const a=L[s]*deg*w,C=cos(a),S=sin(a),dy=y-2.45,dz=z;y=2.45+dy*C-dz*S;z=dy*S+dz*C;const m=ny*C-nz*S;nz=ny*S+nz*C;ny=m}}
  A[i]=x;A[i+1]=y;A[i+2]=z;Nn[i]=nx;Nn[i+1]=ny;Nn[i+2]=nz}
 q.geometry.attributes.position.needsUpdate=q.geometry.attributes.normal.needsUpdate=true})}
const run=(w,a=1)=>[sin(w)*46*a,Math.max(0,cos(w))*70*a+12*a,-sin(w)*46*a,Math.max(0,-cos(w))*70*a+12*a],walk=(w,a=1)=>run(w,.42*a);
function pose(c,o,t=0){const P=c.userData.P;legs(c,o&&o.legs);for(const k in P){const r=(o&&o[k])||[0,0,0];P[k].rotation.set(r[0]*deg,r[1]*deg,r[2]*deg)}
 if(P.staff)P.staff.rotation.copy(P.armR.rotation);
 P.head&&(P.head.rotation.x+=sin(t*2.2)*.015);
 ['scarf','cape'].forEach(k=>{const g=P[k];if(!g)return;const pv=g.userData.p,A=(o&&o.wind)||1;g.traverse(q=>{const b=q.userData&&q.userData.b;if(!b)return;const a=q.geometry.attributes.position.array;
  for(let i=0;i<b.length;i+=3){const x=b[i],y=b[i+1],z=b[i+2];
   if(k==='scarf'){const u=Math.abs(x-pv[0]);const w=Math.min(1.4,u)*.16*A;a[i]=x;a[i+1]=y+sin(u*3.2-t*7)*w;a[i+2]=z+cos(u*2.6-t*6)*w*.8-u*.10*A}
   else{const u=Math.max(0,3.9-y)/3.9,w=u*u*.22*A;a[i]=x+sin(y*2.2+t*5)*w*.7;a[i+1]=y+u*u*.10*A;a[i+2]=z-u*u*.35*A+sin(x*2.5+y*2+t*6)*w}}
  q.geometry.attributes.position.needsUpdate=true})})}
// ---------- helpers
const M=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.8,...o}),glow=(c,i=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),toneMapped:true});
const mesh=(g,m,p=[0,0,0],s=1,sh=true)=>{const o=new THREE.Mesh(g,m);o.position.set(...p);Array.isArray(s)?o.scale.set(...s):o.scale.setScalar(s);o.castShadow=o.receiveShadow=sh;return o};
function sky(top,mid,bot,stars=0,seed=1){return mesh(new THREE.SphereGeometry(180,32,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{a:{value:new THREE.Color(top)},b:{value:new THREE.Color(mid)},c:{value:new THREE.Color(bot)},s:{value:stars}},
 vertexShader:'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 v;uniform vec3 a,b,c;uniform float s;float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.7)))*43758.5);}
 void main(){float y=normalize(v).y;vec3 k=y>0.?mix(b,a,pow(min(1.,y*1.6),.7)):mix(b,c,min(1.,-y*4.));vec3 g=normalize(v)*90.;vec3 i=floor(g),f=fract(g)-.5;float n=h(i);float st=n>.985?smoothstep(.28,.0,length(f))*(n-.985)*66.:0.;gl_FragColor=vec4(k+st*s,1.);}`}),[0,0,0],1,false)}
const dotT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);for(let i=0;i<=16;i++){const q=i/16;g.addColorStop(q,`rgba(255,255,255,${Math.exp(-q*q*7)*(1-q)})`)}x.fillStyle=g;x.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
function parts(n,col,size,fn,seed=3,add=true){const r=rng(seed),D=[...Array(n)].map(()=>[r(),r(),r(),r()]),g=new THREE.BufferGeometry(),a=new Float32Array(n*3);g.setAttribute('position',new THREE.BufferAttribute(a,3));
 const p=new THREE.Points(g,new THREE.PointsMaterial({map:dotT,color:col,size,transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending}));p.frustumCulled=false;
 p.userData.up=t=>{D.forEach((d,i)=>{const q=fn(d,t);a[i*3]=q[0];a[i*3+1]=q[1];a[i*3+2]=q[2]});g.attributes.position.needsUpdate=true};return p}
function halo(c,s,p,o=1){const m=new THREE.Sprite(new THREE.SpriteMaterial({map:dotT,color:c,transparent:true,opacity:o*.8,blending:THREE.AdditiveBlending,depthWrite:false}));m.scale.setScalar(s);m.position.set(...p);return m}
function bolt(a,b,seed,w=.06,c='#cfefff'){const r=rng(seed),g=new THREE.Group(),mt=glow(c,2.6);const run=(A,B,w,d)=>{let p=A.clone();const n=9;for(let i=1;i<=n;i++){const q=A.clone().lerp(B,i/n);if(i<n){const k=A.distanceTo(B)*.07;q.x+=(r()-.5)*k*2;q.y+=(r()-.5)*k*.6;q.z+=(r()-.5)*k}
  const m=mesh(new THREE.CylinderGeometry(w,w,p.distanceTo(q)*1.04,5),mt,[0,0,0],1,false);m.position.copy(p).lerp(q,.5);m.quaternion.setFromUnitVectors(new V3(0,1,0),q.clone().sub(p).normalize());g.add(m);
  if(d&&r()>.6){const e=q.clone().add(new V3((r()-.5)*5,-1.5-r()*2.5,(r()-.5)*3));run(q,e,w*.45,0)}p=q}};run(new V3(...a),new V3(...b),w,1);return g}
function base(o){const s=new THREE.Scene();s.environment=env;s.environmentIntensity=o.env??.4;s.add(sky(...o.sky));if(o.fog)s.fog=new THREE.Fog(o.fog[0],o.fog[1],o.fog[2]);
 const k=new THREE.DirectionalLight(o.key?.[0]??'#fff0dc',(o.key?.[1]??2.4)*1.3);k.position.set(...(o.key?.[2]??[-5,9,7]));k.castShadow=true;k.shadow.mapSize.set(1024,1024);Object.assign(k.shadow.camera,{left:-9,right:9,top:10,bottom:-4,far:40});k.shadow.normalBias=.04;s.add(k);
 const r=new THREE.DirectionalLight(o.rim?.[0]??'#fff',o.rim?.[1]??2);r.position.set(...(o.rim?.[2]??[5,6,-7]));s.add(r);s.userData={k,r};
 if(o.floor){const f=mesh(new THREE.CircleGeometry(90,48),M(o.floor,{roughness:o.fr??.9,metalness:o.fm??0}));f.rotation.x=-PI/2;s.add(f)}return s}
function look(p,t,f=38,roll=0){cam.fov=f;cam.position.set(...p);cam.up.set(sin(roll),cos(roll),0);cam.lookAt(...t);cam.updateProjectionMatrix()}
let SH=0;                                                              // camera shake
const shakeCam=t=>{if(SH>0){cam.position.x+=sin(t*71)*SH*.09;cam.position.y+=sin(t*93+1)*SH*.09;cam.rotation.z+=sin(t*57)*SH*.012}};
const WC=['#4aa8ff','#ff4fa8','#ff5a1e','#1fd6c8','#a5e82a','#ffc93a','#8b5cf6'];
const shardG=new THREE.OctahedronGeometry(1,0),shardM=c=>new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.9,roughness:.1,metalness:.1,flatShading:true});
// ---------- shots: each returns update(t,dur)
const S={};let ZB=0,SL=0,WP=null,INV=0;
function chunks(s,n,cols,seed=1,sz=.22){const r=rng(seed),L=[...Array(n)].map((_,i)=>{const m=mesh(shardG,typeof cols[0]==='string'?M(cols[i%cols.length],{flatShading:true,emissive:cols[i%cols.length],emissiveIntensity:.35}):cols[i%cols.length],[0,0,0],1,false);m.userData=[r()*6.28,r(),r(),r(),r()];s.add(m);return m});
 return(p,q,v=7,up=1)=>L.forEach(m=>{const d=m.userData;m.visible=q>0&&q<1.8;if(!m.visible)return;const k=out(q/1.3)*v*(.35+d[1]);m.position.set(p[0]+cos(d[0])*k*.8,Math.max(.1,p[1]+(d[2]-.25)*k*up-q*q*2.5),p[2]+sin(d[0])*k*.7);m.rotation.set(q*9*d[3],q*8,d[0]);const z=sz*(.4+d[4])*(1-ss(.8,1.8,q));m.scale.set(z,z*1.9,z)})}
function ringFx(s,c,flat=true){const m=mesh(new THREE.RingGeometry(.86,1,72),new THREE.MeshBasicMaterial({color:c,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),[0,0,0],1,false);if(flat)m.rotation.x=-PI/2;s.add(m);return(p,q,R=12,d=.8)=>{m.visible=q>0&&q<d;m.position.set(...p);m.scale.setScalar(.1+out(q/d)*R);m.material.opacity=Math.max(0,1-q/d)}}
function sparks(s,c,seed=9,n=170){const p=parts(n,c,.15,(d,q)=>{const a=d[0]*6.28,b=(d[1]-.4)*2.6,k=out(q/.7)*(1+d[2]*5);return[cos(a)*cos(b)*k,sin(b)*k-q*q*4*d[3],sin(a)*cos(b)*k]},seed);s.add(p);return(P,q)=>{p.visible=q>0&&q<.9;p.position.set(...P);p.userData.up(Math.max(0,q));p.material.opacity=1-ss(.3,.9,q)}}
function village(s,seed=2){const r=rng(seed),wall=M('#c98a55'),roof=M('#6e4424'),lit=glow('#ffb347',1.5);
 for(let i=0;i<9;i++){const a=-1.25+i*.31,d=13+r()*7,x=sin(a)*d,z=-cos(a)*d+2;const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=-a;g.add(mesh(new THREE.CylinderGeometry(1.5,1.6,2,18),wall,[0,1,0]),mesh(new THREE.ConeGeometry(2.4,2.1,18),roof,[0,3,0]),mesh(new THREE.BoxGeometry(.6,1.1,.1),lit,[0,.75,1.58],1,false),mesh(new THREE.BoxGeometry(.4,.4,.1),lit,[.85,1.25,1.38],1,false));s.add(g)}
 for(let i=0;i<8;i++){const x=(i%2?1:-1)*(5+r()*9),z=-7-r()*12,g=new THREE.Group();g.position.set(x,0,z);const h=5+r()*3;for(let k=0;k<6;k++)g.add(mesh(new THREE.CylinderGeometry(.16,.2,h/6*1.05,8),roof,[sin(k*.3)*.35,h/12+k*h/6,0]));for(let k=0;k<9;k++){const l=mesh(new THREE.ConeGeometry(.32,2.6,4),M('#1f5a3a',{flatShading:true}));l.position.set(0,-1.2,0);const q=new THREE.Group();q.add(l);q.position.set(.35,h,0);q.rotation.set(0,k/9*PI*2,1.15+.25*(k%2),'YXZ');g.add(q)}s.add(g)}
 for(let i=0;i<6;i++)s.add(mesh(new THREE.SphereGeometry(1,24,14),M('#14304a'),[-34+i*14,-2,-42],[13,8+r()*6,6],false))}
function storm(s){const r=[5,9,14,23].map((k,i)=>{const b=bolt([-8+i*5.5,26,-18],[-7+i*4.6,1,-15],k,.12,'#a8dcff');s.add(b);return b});return t=>r.forEach((b,i)=>{const p=(t*1.7+i*.37)%1.3;b.visible=p<.16&&sin(t*70)>-.5})}
function voidS(){const s=base({sky:['#05030c','#2c1658','#08040f',.5],fog:['#1c0e3a',9,46],env:.16,key:['#b9a0ff',1.3,[-5,8,6]],rim:['#a060ff',7,[4,5,-7]],floor:'#140c24',fr:.35});const r=rng(21);
 const sh=[...Array(26)].map((_,i)=>{const m=mesh(shardG,M('#2a1b48',{flatShading:true,roughness:.3,metalness:.4}),[(i%2?1:-1)*(3+r()*13),r()*13,-3-r()*20],[.3+r()*.7,1+r()*1.8,.3+r()*.7],false);m.userData=[r(),m.position.y];s.add(m);return m});
 const sm=parts(130,'#5a2fb0',2.6,(q,t)=>[(q[0]-.5)*20+sin(t*.6+q[3]*6),q[1]*1.8,(q[2]-.5)*14-2],5);sm.material.opacity=.13;s.add(sm);return{s,sh,sm,tick(t){sm.userData.up(t);sh.forEach(m=>{m.rotation.set(t*.4+m.userData[0]*6,t*.3,0);m.position.y=m.userData[1]+sin(t+m.userData[0]*9)*.4})}}}
