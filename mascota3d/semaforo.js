import * as THREE from 'three';import {Mascota,clave,suave,rebote,lim} from './mascota.js';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
window.iniciar=async(W,H,fondo,env)=>{
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
const S=new THREE.Scene();S.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.2;
// fondo: placa lejana (paralaje real) en versión nítida y desenfocada
const im=await new Promise(k=>{const i=new Image();i.onload=()=>k(i);i.src=fondo});
const placa=b=>{const c=document.createElement('canvas');c.width=864;c.height=1536;const x=c.getContext('2d');x.filter=b?`blur(${b}px)`:'none';x.drawImage(im,-b*2,-b*2,864+b*4,1536+b*4);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1536/864),new THREE.MeshBasicMaterial({map:t,toneMapped:false,transparent:true,depthWrite:false}));m.renderOrder=-10+b*.1;S.add(m);return m};
const F=[placa(0),placa(5),placa(12)];
const suelo=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.ShadowMaterial({opacity:.6}));suelo.rotation.x=-Math.PI/2;suelo.receiveShadow=true;S.add(suelo);
// luces
const key=new THREE.SpotLight(0xffd9a8,95,20,.42,.7,1.8);key.position.set(-2.6,4.6,4.2);key.target.position.set(0,1,0);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.02;key.shadow.radius=5;S.add(key,key.target);
const rimA=new THREE.DirectionalLight(0x6f9dff,2.6);rimA.position.set(3,3,-4);S.add(rimA);const rimB=new THREE.DirectionalLight(0xffa552,1.7);rimB.position.set(-4,2,-3);S.add(rimB);S.add(new THREE.HemisphereLight(0x5f7fc0,0x4a2a18,.55));
const roja=new THREE.PointLight(0xff2a12,0,7,1.6);S.add(roja);const flash=new THREE.PointLight(0xffc070,0,14,1.4);S.add(flash);
// casco de policía victoriano
const m=new Mascota();S.add(m.root);const az=new THREE.MeshPhysicalMaterial({color:0x0a1436,roughness:.7,sheen:.4,sheenColor:new THREE.Color(0x2b4690)}),oro=new THREE.MeshStandardMaterial({color:0xe0aa3c,metalness:1,roughness:.28,envMapIntensity:4}),hie=new THREE.MeshStandardMaterial({color:0x17181d,metalness:.6,roughness:.42,envMapIntensity:2.5});
const casco=new THREE.Group(),pf=[[.392,0],[.388,.016],[.335,.05],[.325,.12],[.305,.24],[.26,.34],[.18,.415],[.08,.455],[0,.462]].map(p=>new THREE.Vector2(...p));const cu=new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(pf).getPoints(50),56),az);cu.castShadow=true;casco.add(cu);
const ban=new THREE.Mesh(new THREE.TorusGeometry(.33,.013,10,60),oro);ban.rotation.x=Math.PI/2;ban.position.y=.085;casco.add(ban);const bol=new THREE.Mesh(new THREE.SphereGeometry(.036,20,16),oro);bol.position.y=.475;casco.add(bol);
const es=new THREE.Shape();for(let i=0;i<16;i++){const a=i/16*Math.PI*2+Math.PI/2,q=i%2?.05:.088;es[i?'lineTo':'moveTo'](Math.cos(a)*q,Math.sin(a)*q)}const pl=new THREE.Mesh(new THREE.ExtrudeGeometry(es,{depth:.014,bevelEnabled:true,bevelSize:.006,bevelThickness:.006}),oro);pl.position.set(0,.215,.298);pl.rotation.x=-.17;casco.add(pl);m.sombrero.add(casco);
// semáforo de gas
const G=new THREE.Group();S.add(G);const add=(g,mt,x,y,z,p=G)=>{const q=new THREE.Mesh(g,mt);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;p.add(q);return q};
add(new THREE.LatheGeometry([[.2,0],[.2,.06],[.13,.1],[.115,.22],[.075,.28],[.06,.4],[.052,.95],[.075,.98],[.075,1.02],[.05,1.05],[.045,1.5],[.09,1.56],[.09,1.6],[0,1.6]].map(p=>new THREE.Vector2(...p)),32),hie,0,0,0);
const cj=new THREE.Group();cj.position.y=1.6;G.add(cj);add(new THREE.BoxGeometry(.3,.62,.26),hie,0,.33,0,cj);const te=add(new THREE.ConeGeometry(.27,.2,4),hie,0,.74,0,cj);te.rotation.y=Math.PI/4;add(new THREE.SphereGeometry(.04,16,12),oro,0,.87,0,cj);
const len=(y,c)=>{const a=add(new THREE.TorusGeometry(.105,.02,12,40),oro,0,y,.135,cj);const mt=new THREE.MeshPhysicalMaterial({color:c,emissive:c,emissiveIntensity:0,roughness:.12,clearcoat:1});const l=add(new THREE.SphereGeometry(.1,30,20),mt,0,y,.125,cj);l.scale.z=.35;l.castShadow=false;const v=add(new THREE.CylinderGeometry(.125,.125,.13,30,1,true,Math.PI*1.5,Math.PI),new THREE.MeshStandardMaterial({color:0x17181d,side:2,roughness:.5}),0,y+.0,.19,cj);v.rotation.x=Math.PI/2;return mt};const lr=len(.48,0xff1a08),lv=len(.18,0x0f9a4a);
const pal=new THREE.Group();pal.position.set(-.06,1.24,.03);G.add(pal);const pb=add(new THREE.CapsuleGeometry(.014,.2,6,12),hie,-.1,0,0,pal);pb.rotation.z=Math.PI/2;add(new THREE.SphereGeometry(.034,18,14),new THREE.MeshPhysicalMaterial({color:0xc01818,clearcoat:1,roughness:.2}),-.22,0,0,pal);
// sprites suaves
const sp=(fn)=>{const c=document.createElement('canvas');c.width=c.height=256;fn(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};
const halo=sp(x=>{const g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.55)');g.addColorStop(.5,'rgba(255,255,255,.12)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,256,256)});
let z=5;const rn=()=>(z=(z*16807)%2147483647)/2147483647;const nube=sp(x=>{for(let i=0;i<46;i++){const a=rn()*7,d=rn()**.6*70,q=22+rn()*34,px=128+Math.cos(a)*d,py=128+Math.sin(a)*d,l=150+rn()*105-(py-60)*.35;const g=x.createRadialGradient(px,py,0,px,py,q);g.addColorStop(0,`rgba(${l},${l},${l},.34)`);g.addColorStop(1,`rgba(${l},${l},${l},0)`);x.fillStyle=g;x.fillRect(0,0,256,256)}});
const hazLuz=(t,c,ad)=>{const q=new THREE.Sprite(new THREE.SpriteMaterial({map:t,color:c,blending:ad?THREE.AdditiveBlending:THREE.NormalBlending,transparent:true,depthWrite:false,opacity:0,toneMapped:!ad}));S.add(q);return q};
const hr=hazLuz(halo,0xff2a12,1),hf=hazLuz(halo,0xffd9a0,1);const humo=[...Array(46)].map(()=>[hazLuz(nube,0x8d8a92,0),rn(),rn(),rn(),rn()]),fuego=[...Array(16)].map(()=>[hazLuz(nube,0xff8a20,1),rn(),rn(),rn()]);
const vid=[...Array(26)].map((_,i)=>{const q=add(new THREE.TetrahedronGeometry(.022+rn()*.03),new THREE.MeshPhysicalMaterial({color:i%3?0xc01208:0x17181d,roughness:.1,clearcoat:1}),0,-9,0,S);return[q,rn(),rn(),rn(),rn()]});const hs=[...Array(12)].map(()=>[hazLuz(nube,0x9a979f,0),rn(),rn()]);
const cam=new THREE.PerspectiveCamera(30,W/H,.1,80);
const BOOM=7.86,ON=4.72,GX=.62;
const nivel=t=>{const i=Math.floor(t*30);let a=0;for(let k=-1;k<=1;k++)a+=(env[i+k]||0)/3;return a};
window.fotograma=t=>{
  const o={}; let pc,mc,fov=30,bl=0,sac=0; const dt=t-BOOM,vivo=Math.sin(t*2.1),pt=x=>Math.max(0,1-Math.abs(t-x)/.075);
  const parp=ts=>Math.max(...ts.map(pt));
  // --- actuación ---
  const xx=clave(t,[[0,-1.45],[2.15,-.12]]);const vel=(clave(t+.02,[[0,-1.45],[2.15,-.12]])-clave(t-.02,[[0,-1.45],[2.15,-.12]]))/.04;
  o.x=t<2.8?xx:t<4.02?-.12:t<6.55?.0:-.05;o.z=t<2.8?0:0;o.ry=clave(t,[[0,1.0],[1.8,1.0],[2.35,.05]]);
  const an=1-suave((t-1.75)/.45);if(t<2.3){o.paso=xx+1.45;o.pasoAmp=Math.max(.02,an);o.pasoLargo=.66}
  o.cola=clave(t,[[0,.9],[1.7,.9],[2.3,-.5,'b'],[2.8,.0]])+.06*vivo;
  o.boca={abre:0,ancho:1,risa:.7};o.parp=parp([.9,2.5,3.7,5.0,6.9]);o.ceja=[.1,0];o.cabG=[0,0,.02*vivo];o.dedos=[.35,.35];
  if(t<2.8){o.cabG=[clave(t,[[0,-.25],[1.6,-.35],[2.3,0]]),clave(t,[[0,0],[1.9,.0],[2.15,.14],[2.4,-.03]]),Math.sin((xx+1.45)/.66*6.28)*.05*an];o.mira=[clave(t,[[0,.5],[1.4,.5],[1.8,-.2],[2.3,0]]),0];o.est=clave(t,[[2.1,1],[2.22,.95],[2.45,1,'b']])}
  else if(t<4.02){ // saluda con la mano al casco
    const q=clave(t,[[2.85,0],[3.12,1,'b'],[3.75,1],[4.0,.1]]);o.md=[.27+.13*q,.62+1.13*q,.08+.2*q];o.dedos=[.35,.35-.3*q];o.incl=-.05*q;o.cabG=[-.05,-.05*q,.07*q];o.boca={abre:.0,ancho:1.15,risa:1};o.ceja=[.5*q,.1];o.est=clave(t,[[2.85,1],[2.97,.96],[3.2,1.02,'b'],[3.5,1]]);o.parp=parp([3.45]);o.entre=.12}
  else if(t<6.55){ // jala la palanca; se enciende y queda maravillado
    const q=clave(t,[[4.02,.35],[4.4,1],[4.52,1],[4.68,1.25],[5.1,1.2],[5.5,0]]),baj=clave(t,[[4.5,0],[4.7,1,'b']]);o.md=[clave(t,[[4.02,.3],[4.38,.37],[5.15,.37],[5.55,.36]]),clave(t,[[4.02,.8],[4.38,1.27],[4.52,1.27],[4.7,1.1],[5.15,1.1],[5.55,1.3]]),clave(t,[[4.02,.15],[4.38,.06],[5.15,.06],[5.55,.33]])];o.mi=[clave(t,[[4.9,-.27],[5.5,-.36]]),clave(t,[[4.9,.66],[5.5,1.28]]),clave(t,[[4.9,.1],[5.5,.33]])];o.dedos=[clave(t,[[4.9,.35],[5.4,.12]]),clave(t,[[4.3,.2],[4.42,1],[5.15,1],[5.4,.12]])];
    const w=clave(t,[[4.72,0],[4.95,1,'b']]);o.lado=.05;o.ry=clave(t,[[4.02,.3],[4.7,.35],[5.3,.12]]);o.cabG=[.38,-.16*w,-.03];o.mira=[.65,.25+.35*w];o.grande=w;o.ceja=[1.3*w,.35*w];o.boca={abre:clave(t,[[4.72,0],[4.95,.42],[5.4,.75],[6.3,.62]]),ancho:clave(t,[[4.72,1],[5,.72]]),risa:clave(t,[[4.72,.7],[5.4,.25]])};o.est=clave(t,[[4.7,1],[4.78,.95],[5.05,1.05,'b'],[5.5,1.01]]);o.parp=parp([4.3,5.75,5.92])}
  else { // se recuesta orgulloso, parpadea la luz… ¡bum!
    const sus=clave(t,[[7.3,0],[7.5,1,'b']]);o.lado=dt<0?.07:0;o.cruz=1;o.md=dt<0?[.5,1.06,.1]:null;o.mi=dt<0?[-.27,.68,.05]:null;o.cabG=[clave(t,[[6.55,-.1],[7.2,-.12],[7.45,.62]]),-.04*sus,.08-.1*sus];o.mira=[clave(t,[[7.0,0],[7.12,.9]]),.25*sus];o.entre=.38*(1-sus);o.boca={abre:0,ancho:1-.25*sus,risa:.9-1.1*sus};o.ceja=[.2+.8*sus,.5*sus];
    if(dt>=0){const g=clave(dt,[[0,0],[.1,1],[.55,-.25],[.9,0]]);o.x=-.05-.14*suave(dt/.18);o.hollin=1;o.gafas=1;o.incl=-.28*g;o.est=clave(dt,[[0,.86],[.14,1.1],[.4,.97],[.7,1]]);o.cabG=[.0,-.35*g,-.12];o.grande=1-suave((dt-1.2)/.4);o.mira=[0,0];o.boca={abre:0,ancho:.55,risa:-.1};o.ceja=[1.1,.2];o.parp=parp([8.95,9.12,9.3]);o.cola=1.3*g;o.dedos=[.05,.05];const br=1-suave((dt-.5)/.5);o.mi=[-.27-.2*br,.66+.35*br,.1];o.md=[.27+.2*br,.66+.35*br,.1]}
  }
  if(t>=9.72){ // primer plano y remate hablado
    const h=t-9.72,ha=nivel(t);o.x=-.19;o.cabG=[clave(h,[[0,.0],[.45,0],[.7,.0]])+.03*Math.sin(h*5)*ha,.05-.1*ha,-.12+clave(h,[[.4,0],[.75,.2,'b']])];o.mira=[clave(h,[[0,.0],[.2,.75],[.42,.75],[.55,0]]),0];o.entre=.34;o.grande=0;o.ceja=[-.25+.7*ha,-.55];o.parp=parp([9.95,11.95,12.2]);o.boca={abre:lim(ha*1.05),ancho:.85+.2*Math.sin(t*17)*ha,risa:clave(h,[[0,-.35],[2.2,-.3],[2.45,.75,'b']])};
    const d=clave(h,[[.45,0],[.72,1,'b'],[2.2,1],[2.6,.4]]);o.md=[.27+.2*d,.66+.72*d,.1+.2*d];o.dedos=[.35,.35+.65*d];o.indice=[0,1];o.est=1+.012*ha }
  m.pose(o);
  casco.position.set(0,.215,-.035);casco.rotation.set(-.12,0,0);if(dt>0){const v=dt<.62;casco.position.y=.215+(v?Math.sin(dt/.62*Math.PI)*.75:0);casco.rotation.set(-.12,v?dt*10:.35,v?dt*2:.16);casco.position.x=v?0:.03}
  // semáforo
  const enc=t>=ON,par=t>6.9&&dt<0?(Math.sin(t*47)+Math.sin(t*31)>.1?1:.18):1,I=(enc&&dt<0?1:0)*par*Math.min(1.15,rebote((t-ON)/.25));G.position.set(GX,0,-.06);G.rotation.set(0,-.32,dt>0?.07+.05*Math.sin(dt*14)*Math.exp(-dt*3):0);
  if(t>7.2&&dt<0)cj.rotation.z=Math.sin(t*90)*.018;else cj.rotation.z=dt>0?.13:0;lr.emissiveIntensity=I*4;lr.color.set(dt>0?0x140404:enc?0xff1a08:0x5a0d08);lv.color.set(dt>0?0x040a06:0x0b4a28);pal.rotation.z=clave(t,[[4.5,-.12],[4.7,.62,'b']]);
  const lp=V(0,2.08,.16).applyEuler(G.rotation).add(G.position);roja.position.copy(lp).add(V(-.1,-.02,.45));roja.intensity=I*9;hr.position.copy(lp).add(V(-.03,0,.12));hr.scale.setScalar(1.9*(.9+.1*vivo));hr.material.opacity=I*.8;
  // explosión
  const bo=lp.clone().add(V(0,-.12,.1));flash.position.copy(bo).add(V(-.2,0,.5));flash.intensity=dt>=0?70*Math.exp(-dt*9):0;hf.position.copy(bo).add(V(0,0,.4));hf.scale.setScalar(dt>=0?3+dt*14:.1);hf.material.opacity=dt>=0?Math.exp(-dt*11)*1.2:0;
  for(const[q,a,b,c]of fuego){const u=dt/(.28+.25*c);q.material.opacity=dt>=0&&u<1?(1-u)*.95:0;const d=.75*Math.sqrt(lim(u));q.position.copy(bo).add(V(Math.cos(a*6.3)*d,(b-.25)*d*1.4,Math.sin(a*6.3)*d*.6+.2));q.scale.setScalar(.35+.8*lim(u));q.material.rotation=a*6;q.material.color.setHSL(.09-.05*lim(u),1,.55)}
  for(const[q,a,b,c,d]of humo){const e=dt-.05-c*.12,u=e/(.9+.8*d);const on=e>0&&u<1&&t<9.72;q.material.opacity=on?.7*Math.sin(Math.min(1,u*5)*Math.PI/2)*(1-u)**1.2:0;const w=(.35+.95*b)*(1-Math.exp(-e*3.2));if(on){q.position.copy(bo).add(V(Math.cos(a*6.3)*w,(d-.35)*w*1.1+e*.35,Math.sin(a*6.3)*w*.4-.12));q.scale.setScalar(.45+1.15*Math.sqrt(u));q.material.rotation=a*6+e*(b-.5)*1.2;const l=.16+.3*b;q.material.color.setRGB(l*1.05,l,l*1.02)}}
  for(const[q,a,b,c,d]of vid){if(dt>0){const vx=Math.cos(a*6.3)*(1+2*b),vy=1.2+2.6*c,vz=Math.sin(a*6.3)*(.8+1.6*d)+.5;q.position.set(bo.x+vx*dt*.7,Math.max(.02,bo.y+vy*dt-4.9*dt*dt),bo.z+vz*dt*.7);q.rotation.set(dt*12*a,dt*9*b,dt*14*c)}else q.position.y=-9}
  hs.forEach(([q,a,b],i)=>{const e=((t*.42+i/12)%1),on=t>=9.1;q.material.opacity=on?.5*Math.sin(e*Math.PI)*suave((t-9.1)/.4):0;const ca=m.cab.position;q.position.set(m.root.position.x+ca.x+.03+(a-.5)*.2+Math.sin(e*5+a*6)*.08,ca.y+.52+e*.75,ca.z-.05+(b-.5)*.15);q.scale.setScalar(.16+.42*e);q.material.rotation=a*6+e;q.material.color.setRGB(.42,.41,.43)});
  // --- cámaras ---
  if(t<2.8){const p=t/2.8;pc=V(-.35+.5*suave(p),1.18,6.7-1.15*suave(p));mc=V(clave(t,[[0,-.55],[2.3,.18]]),1.16,0);bl=.5}
  else if(t<4.02){const p=(t-2.8)/1.22;pc=V(-.55,1.42,3.75-.3*suave(p));mc=V(.02,1.55,0);bl=1.3}
  else if(t<5.28){const p=(t-4.02)/1.26;pc=V(-.95+.1*p,1.02,4.5-.25*p);mc=V(.3,1.52,0);bl=1;sac=t>ON?Math.exp(-(t-ON)*9)*.012:0}
  else if(t<6.55){const p=(t-5.28)/1.27;pc=V(.55-.1*p,1.5,3.35-.5*suave(p));mc=V(.09,1.66,.1);bl=1.8}
  else if(t<9.72){const p=lim((t-6.55)/1.3);pc=V(-.25+.12*p,1.3,4.7-.55*suave(p)+(dt>0?.35*suave(dt/.5):0));mc=V(.22,1.5,0);bl=1.1;sac=dt>0?Math.exp(-dt*4)*.075:t>7.2?.006:0}
  else{const h=t-9.72;pc=V(-.02,1.6,4.05-.4*suave(h/2.4));mc=V(-.06,1.62,0);bl=2}
  cam.fov=fov;cam.position.copy(pc).add(V(Math.sin(t*61)*sac,Math.sin(t*73+1)*sac,0));cam.lookAt(mc.clone().add(V(Math.sin(t*83)*sac*.6,Math.cos(t*67)*sac*.6,0)));cam.updateProjectionMatrix();cam.updateMatrixWorld();
  // la placa sigue el horizonte: se coloca lejos, con el suelo a la altura correcta
  const D=16,mg=1.4,alt=2*D*Math.tan(fov*Math.PI/360)*mg,dir=V(0,0,0);cam.getWorldDirection(dir);const up=V(0,1,0).applyQuaternion(cam.quaternion),de=V(1,0,0).applyQuaternion(cam.quaternion),lm2=alt*(1-1/mg)/2,la=alt*864/1536,lx=la*(1-1/mg)/2*.96;
  F.forEach((f,i)=>{f.scale.setScalar(la);const oy=Math.max(-lm2,Math.min(lm2,-D*dir.y/Math.hypot(dir.x,dir.z)+alt*(.5-.452))),ox=Math.max(-lx,Math.min(lx,-dir.x*D*.55));f.position.copy(cam.position).addScaledVector(dir,D).addScaledVector(up,oy).addScaledVector(de,ox);f.quaternion.copy(cam.quaternion);f.material.opacity=i===0?1:lim(bl-(i-1))});
  key.target.position.set(o.x,1.1,0);
  r.render(S,cam);return r.domElement.toDataURL('image/jpeg',.93)};
window.listo=1};
