// Studio 2.0 · Efectos por nombre para el storyboard: ["escarcha",t0,{...}]
import * as THREE from 'three';import {hielo,luzM} from './materiales.js';const {sin,cos,PI,max,min,exp,abs}=Math;
export function efectos(X){const M=X.M,lim=(x,a=0,b=1)=>min(b,max(a,x)),su=x=>{x=lim(x);return x*x*(3-2*x)};let z=33;const rn=()=>(z=(z*16807)%2147483647)/2147483647;
 const cr=X.grupo();const mh=hielo(.72),cs=[...Array(34)].map((_,i)=>{const m=M(new THREE.ConeGeometry(.045,.3,5),mh,0,0,0,cr);m.castShadow=false;return[m,i/34*PI*2+rn()*.2,rn(),rn()]});
 const on=X.grupo(),anillo=M(new THREE.TorusGeometry(1,.02,8,72),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,depthWrite:false}),0,0,0,on);anillo.castShadow=false;
 const es=X.grupo(),EE=[...Array(9)].map((_,i)=>{const s=new THREE.Shape();for(let k=0;k<8;k++){const a=k/8*PI*2,q=k%2?.018:.075;s[k?'lineTo':'moveTo'](cos(a)*q,sin(a)*q)}const m=new THREE.Mesh(new THREE.ShapeGeometry(s),new THREE.MeshBasicMaterial({color:0xfff2b0,transparent:true,depthWrite:false,side:2}));es.add(m);return[m,i/9*PI*2,rn()]});
 const pv=X.grupo(),PV=(()=>{const n=60,g=new THREE.InstancedMesh(new THREE.SphereGeometry(.009,6,5),new THREE.MeshBasicMaterial({color:0xffe9c0,transparent:true,opacity:.55,depthWrite:false}),n),d=[...Array(n)].map(()=>[rn(),rn(),rn(),rn()]);g.frustumCulled=false;pv.add(g);return[g,d]})();
 const hz=X.grupo(),HZ=[0,1].map(i=>{const c=X.lona(64,256,x=>{const g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(255,236,190,.5)');g.addColorStop(1,'rgba(255,236,190,0)');x.fillStyle=g;x.beginPath();x.moveTo(16,0);x.lineTo(48,0);x.lineTo(64,256);x.lineTo(0,256);x.fill()});const m=new THREE.Mesh(new THREE.PlaneGeometry(1.2,3.6),new THREE.MeshBasicMaterial({map:c.t,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:.4}));hz.add(m);return m});hz.userData.fondo=true;
 const od=new THREE.Object3D();
 const F={
  escarcha(u,o,h,p,t,ps){const a=ps[o.en||'p']||{x:0,z:0};X.post.frio=max(X.post.frio,lim(u*3)*(o.k??1));cr.visible=true;cr.position.set((o.x??a.x),(o.y??1.72),(o.z??-.12));cs.forEach(([m,q,r,s])=>{const k=lim((u-r*.12)/.16),d=.5+.13*r;m.position.set(cos(q)*d,sin(q)*d,-.1+.2*s);m.rotation.set(0,0,q-PI/2+(s-.5)*.5);m.scale.set(k*(.7+.7*r),k*(.6+1.1*s),k*(.7+.7*r))})},
  onda(u,o){if(u>.9)return;on.visible=true;on.position.set(o.x??0,o.y??1.65,o.z??-.2);anillo.scale.setScalar(.3+2.6*(1-exp(-u*4)));anillo.material.opacity=.9*(1-u/.9);anillo.material.color.set(o.color||'#ffffff')},
  estrellas(u,o,h,p,t,ps){const a=ps[o.en||'p']||{x:0,z:0},k=lim(u*6)*(1-lim((u-(o.d||1.1))*4));if(k<=0)return;es.visible=true;es.position.set(o.x??a.x,o.y??1.78,o.z??.1);EE.forEach(([m,q,r])=>{const d=.55+.22*r+.1*u;m.position.set(cos(q+u*.6)*d,sin(q+u*.6)*d*.8,0);m.scale.setScalar(k*(.8+r*1.1)*(.75+.25*sin(t*14+q*5)));m.rotation.z=t*2+q})},
  vaho(u,o,h,p,t,ps){const a=ps[o.en||'p']||{x:0,z:0};X.vapor(t,X.V((o.x??a.x)+.02,o.y??1.55,(o.z??a.z)+.5),{n:o.n||9,esc:o.esc||.75,color:o.color||0xe6f6ff,op:o.op||.4})},
  polvo(u,o,h,p,t){pv.visible=true;PV[1].forEach(([a,b,c,d],i)=>{od.position.set((a-.5)*4+.1*sin(t*.4+d*9),.3+((b*2.8+t*.05*(1+d))%2.8),(c-.6)*3);od.scale.setScalar(.6+d);od.updateMatrix();PV[0].setMatrixAt(i,od.matrix)});PV[0].instanceMatrix.needsUpdate=true},
  haces(u,o){hz.visible=true;HZ.forEach((m,i)=>{m.position.set((o.x??-.9)+i*.55,1.9,-1.5+i*.2);m.rotation.z=.42;m.material.opacity=(o.op||.35)*(1-.3*i)})},
  confeti(u,o,h,p,t){X.confeti(t)},nieve(u,o,h,p,t){X.cae(t,{n:o.n||150,tam:o.tam||.06,vel:o.vel||.6})},
  destello(u,o){X.post.destello=max(X.post.destello,(o.k??.8)*exp(-u*9))},velo(u,o){X.post.velo=lim(u*4)*(o.k??.4)},calor(u,o){X.post.calor=lim(u*2)*(o.k??.6)},vineta(u,o){X.post.vineta=o.k??.6},
  pulso(u,o){X.punto.color.set(o.color||'#80c8ff');X.punto.intensity=(o.k||24)*exp(-u*(o.v??5));X.punto.position.set(o.x??0,o.y??2,o.z??1.6)}
 };
 X.fx=([n,t0=0,o={}],h,p,t,ps)=>{if(h<t0||(o.hasta&&h>o.hasta))return;if(!F[n])throw new Error('No existe el efecto '+n);F[n](h-t0,o,h,p,t,ps||{})};X.listaEfectos=Object.keys(F)}
