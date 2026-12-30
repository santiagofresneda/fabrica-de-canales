// Studio 2.0 · Mano derecha anatómica: malla esculpida (esculpe_mano.py) con esqueleto de falanges.
// Cada articulación gira y la piel se dobla en arco alrededor de ella: el dedo conserva siempre su longitud.
// Versión 'interna': la misma piel transparente, con huesos, tendones extensores y las bandas que los unen (juncturae tendinum).
import * as THREE from 'three';import {mat,liso} from './materiales.js';import D0 from './mano_malla.json';
const {PI,sin,cos,min,max,abs,sqrt,exp}=Math,lim=(x,a=0,b=1)=>min(b,max(a,x)),sm=x=>{x=lim(x);return x*x*(3-2*x)};
const dec=(b,T)=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new T(u.buffer)};
const K=Object.keys(D0.dedos),DD=K.map(n=>{const d=D0.dedos[n];return{...d,n,u:[sin(d.ry),0,-cos(d.ry)],x:[cos(d.ry),0,sin(d.ry)]}});
const V0=(()=>{const q=dec(D0.v,Int16Array),v=new Float32Array(q.length);for(let i=0;i<q.length;i++)v[i]=q[i]/16000;return v})(),CA=dec(D0.c,Uint32Array),PE=dec(D0.g,Uint8Array),N=D0.n;
// coordenadas propias de cada dedo: lado, alto y avance desde el nudillo
const LO=DD.map(d=>{const a=new Float32Array(N*3);for(let i=0;i<N;i++){const x=V0[i*3]-d.m[0],y=V0[i*3+1]-d.m[1],z=V0[i*3+2]-d.m[2];a[i*3]=x*d.x[0]+z*d.x[2];a[i*3+1]=y;a[i*3+2]=x*d.u[0]+z*d.u[2]}return a});
// dobla un punto (lado, alto, avance) con los ángulos [nudillo, media, punta, lateral]; o = salida en el espacio de la mano
const dobla=(d,A,e,h,s,o)=>{const L=d.L,R=d.R;let q,c,n,t,a=s;const g3=A[2]*sm((a-L[0]-L[1])/(R[2]*1.7)+.5),g2=A[1]*sm((a-L[0])/(R[1]*1.8)+.5),g1=A[0]*sm(a/(R[0]*2.2)+.5),g0=A[3]*sm(a/(R[0]*2)+.5);
 if(g3){q=s-L[0]-L[1];c=cos(g3);n=sin(g3);t=q*c+h*n;h=h*c-q*n;s=t+L[0]+L[1]}if(g2){q=s-L[0];c=cos(g2);n=sin(g2);t=q*c+h*n;h=h*c-q*n;s=t+L[0]}if(g1){c=cos(g1);n=sin(g1);t=s*c+h*n;h=h*c-s*n;s=t}if(g0){c=cos(g0);n=sin(g0);t=s*c-e*n;e=e*c+s*n;s=t}
 o[0]=d.m[0]+e*d.x[0]+s*d.u[0];o[1]=d.m[1]+h;o[2]=d.m[2]+e*d.x[2]+s*d.u[2];return o};
let lienzo=null;const poros=X=>lienzo||(lienzo=(()=>{const t=X.lona(512,512,(q,w,h)=>{q.fillStyle='#808080';q.fillRect(0,0,w,h);let z=9;const r=()=>(z=(z*16807)%2147483647)/2147483647;for(let i=0;i<5200;i++){const x=r()*w,y=r()*h,l=3+r()*7,a=r()*6.3;q.strokeStyle=`rgba(${r()>.5?'255,255,255':'0,0,0'},${.05+.1*r()})`;q.lineWidth=.8+r();q.beginPath();q.moveTo(x,y);q.lineTo(x+cos(a)*l,y+sin(a)*l);q.stroke()}}).t;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t})());
export function mano(X,{interna=false,piel=0xd99a72,manga='#17181d',puno='#c4161c'}={}){
 const g=X.grupo(),M=X.M,ge=new THREE.BufferGeometry(),P=new Float32Array(V0),C=new Float32Array(N*3),UV=new Float32Array(N*2);
 const b=new THREE.Color(piel),rj=new THREE.Color(0xc4553f),cl=new THREE.Color(0xf2c3a2),os=new THREE.Color(0x8d4a30),k=new THREE.Color();
 for(let i=0;i<N;i++){let f=0;for(let j=1;j<5;j++)if(PE[i*5+j]>PE[i*5+f])f=j;const d=DD[f],s=LO[f][i*3+2],h=LO[f][i*3+1]/d.R[0],T=d.L[0]+d.L[1]+d.L[2],nu=(q,w)=>exp(-(((s-q)/w)**2));k.copy(b);
  k.lerp(cl,.55*sm((-h-.1)*1.2));const art=max(nu(0,.09),f===4?0:nu(d.L[0],.06),nu(f===4?d.L[0]:d.L[0]+d.L[1],.05));k.lerp(rj,.26*art*sm(h+.3)+.3*sm((s-T+.16)/.14));
  if(h>0)for(const q of f===4?[d.L[0]]:[d.L[0],d.L[0]+d.L[1]])k.lerp(os,.34*nu(q,.036)*(.5+.5*cos((s-q)*2*PI/.043+PI))*sm(h*1.4));k.toArray(C,i*3);UV[i*2]=V0[i*3]*1.7;UV[i*2+1]=V0[i*3+2]*1.7+V0[i*3+1]}
 ge.setAttribute('position',new THREE.BufferAttribute(P,3));ge.setAttribute('color',new THREE.BufferAttribute(C,3));ge.setAttribute('uv',new THREE.BufferAttribute(UV,2));ge.setIndex(new THREE.BufferAttribute(CA,1));
 const mp=interna?new THREE.MeshPhysicalMaterial({color:0xffd9c2,transparent:true,opacity:.3,roughness:.22,clearcoat:.6,depthWrite:false,side:THREE.DoubleSide}):new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.56,sheen:.45,sheenRoughness:.45,sheenColor:new THREE.Color(0xff9d7a),clearcoat:.12,clearcoatRoughness:.5,bumpMap:poros(X),bumpScale:.9});
 if(interna)mp.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.2);diffuseColor.a=.10+.62*fr;outgoingLight+=vec3(1.,.72,.58)*fr*.22;\n#include <opaque_fragment>')};
 const pi=M(ge,mp,0,0,0,g);pi.frustumCulled=false;if(interna){pi.castShadow=false;pi.renderOrder=8}
 if(!interna){const br=M(X.torno([[0,-.02],[.27,0],[.30,.06],[.315,.5],[.33,1.6],[0,1.6]],44),mat('tela',manga,{rep:[8,6],bump:2.5}),0,0,.98,g);br.rotation.x=PI/2;br.scale.set(1.06,1,.9);for(let i=0;i<2;i++){const pu=M(new THREE.TorusGeometry(.275,.062,16,54),mat('tela',puno,{rep:[16,3],bump:3}),0,0,.98+i*.1,g);pu.scale.set(1.08,.92,1)}}
 // esqueleto: grupos que siguen a cada falange
 const E={};DD.forEach(d=>{const q=new THREE.Group();q.position.set(...d.m);q.rotation.order='YXZ';q.rotation.y=-d.ry;g.add(q);const J=[];let p=q;for(let i=0;i<3;i++){const j=new THREE.Group();j.rotation.order='YXZ';if(i)j.position.z=-d.L[i-1];p.add(j);J.push(j);p=j}
  // uña con curva propia, sobre la última falange
  const u=d.n==='pulgar'?J[1]:J[2],l=d.n==='pulgar'?d.L[1]:d.L[2],r0=d.n==='pulgar'?d.R[1]*.98:d.R[2]*.98,r1=d.R[3]*1.06,nu=22,nv=20,p2=[],c2=[],ix=[];const z0=l*.36,z1=l*1.0;for(let v=0;v<=nv;v++)for(let w=0;w<=nu;w++){const a=v/nv,e=w/nu*2-1,rr=r0+(r1-r0)*(z0+(z1-z0)*a)/l,an=e*.92*(1-.28*exp(-a*9)-.1*exp(-(1-a)*16)),cur=.02*e*e,z=z0+(z1-z0)*a+(a<.5?1:-1)*(a<.5?cur*(1-2*a):cur*1.4*(2*a-1));p2.push(rr*1.0*sin(an),rr*.93*cos(an)+.0055+.006*sm((a-.75)*4),-z);const lu=exp(-((a/.2)**2)),bl=sm((a-.86)*9);k.set(0xe9a08c).lerp(new THREE.Color(0xf7ddd0),.6*lu).lerp(new THREE.Color(0xfff4ea),.85*bl);c2.push(k.r,k.g,k.b);if(v&&w){const i=v*(nu+1)+w;ix.push(i,i-1,i-nu-2,i,i-nu-2,i-nu-1)}}
  const gu=new THREE.BufferGeometry();gu.setAttribute('position',new THREE.Float32BufferAttribute(p2,3));gu.setAttribute('color',new THREE.Float32BufferAttribute(c2,3));gu.setIndex(ix);gu.computeVertexNormals();const un=M(gu,new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.28,clearcoat:.7,clearcoatRoughness:.2,side:2,transparent:interna,opacity:interna?.35:1}),0,0,0,u);un.castShadow=false;
  // cara del dedo
  const r=d.R[1],ca=new THREE.Group();ca.position.set(0,r*.86,-d.L[1]*.5);(d.n==='pulgar'?J[0]:J[1]).add(ca);const oj=[-1,1].map(s=>{const o=new THREE.Group();o.position.set(s*r*.5,r*.2,0);ca.add(o);M(new THREE.SphereGeometry(r*.5,28,20),liso('brillante',0xffffff),0,0,0,o);const pu=M(new THREE.SphereGeometry(r*.25,20,14),liso('brillante',0x101014),0,r*.32,r*.16,o);const pr=M(new THREE.SphereGeometry(r*.51,28,14,0,PI*2,0,PI*.5),new THREE.MeshPhysicalMaterial({color:piel,roughness:.6}),0,0,0,o);return{o,pu,pr}});const bo=M(new THREE.TorusGeometry(r*.32,r*.07,10,24,PI),liso('mate',0x40161a),0,r*.1,r*.75,ca);ca.visible=false;E[d.n]={d,q,J,ca,oj,bo,r}});
 const A=DD.map(()=>[0,0,0,0]),tm=[0,0,0];
 // ---- interior ----
 let IN=null;if(interna){const hu=new THREE.MeshPhysicalMaterial({color:0xcbb68e,roughness:.55,clearcoat:.2,bumpMap:poros(X),bumpScale:.5});
  const hueso=(l,ra,rb,p,cab=1)=>{const c=.5*(ra+rb)*.56,q=X.torno([[0,0],[ra*.62,.0],[ra*.98,l*.05],[ra*.9,l*.13],[c,l*.32],[c*.94,l*.55],[rb*.72,l*.8],[rb*.94,l*.9],[rb*.8*cab,l*.98],[0,l]].reverse().map(([a,z])=>[a,z]),28),m=M(q,hu,0,0,0,p);m.rotation.x=-PI/2;m.scale.set(1,1,.86);return m};
  DD.forEach(d=>{const J=E[d.n].J,f=d.n==='pulgar';d.L.forEach((l,i)=>{if(f&&i===2)return;const u=(f?i===1:i===2);const m=hueso(l*(u?.86:.95),d.R[i]*.62,d.R[i+1]*(u?.42:.6),J[i],u?.8:1);m.position.z=-l*.025});
   const o=f?new THREE.Vector3(-.17,-.07,.5):new THREE.Vector3(d.m[0]*.5,.0,.42),e=new THREE.Vector3(...d.m),l=o.distanceTo(e),c=new THREE.Group();c.position.copy(o);c.lookAt(e.x+(o.x-e.x)*2,e.y+(o.y-e.y)*2,e.z+(o.z-e.z)*2);g.add(c);c.up.set(0,1,0);const h=hueso(l*.96,.085,d.R[0]*.68,c)});
  [[-.13,.0,.5,.075,.06,.07],[-.03,.015,.49,.07,.06,.075],[.06,.01,.5,.062,.06,.07],[.145,-.005,.5,.065,.055,.065],[-.1,-.01,.62,.08,.06,.065],[.0,.0,.63,.07,.06,.065],[.09,-.005,.62,.062,.055,.06],[.13,-.06,.59,.04,.035,.04]].forEach(([x,y,z,a,b2,c])=>{const m=M(new THREE.SphereGeometry(1,26,18),hu,x,y,z,g);m.scale.set(a,b2,c)});
  [[-.09,.1],[.1,.075]].forEach(([x,r])=>{const c=new THREE.Group();c.position.set(x,-.005,1.95);g.add(c);hueso(1.24,.09,r,c)});
  IN={t:{},hu};const te=c=>new THREE.MeshPhysicalMaterial({color:c,roughness:.32,clearcoat:.6,emissive:c,emissiveIntensity:.12});
  const ctl={};DD.slice(0,4).forEach(d=>{const R=d.R,L=d.L,a=d.m[0];ctl[d.n]=[[a*.12,.15,1.5],[a*.2,.165,1.0],[a*.32,.18,.66],[a*.62,.165,.28],[a*.9,.135,-.02]].map(p=>({p})).concat([[.04,.98,0],[.35,.9,0],[.72,.93,1],[1.0,1.05,1]].map(([f,h,i])=>({s:f*L[0],h:h*(R[0]+(R[1]-R[0])*f)*(f>.9?.98:1)})),[[.4,.9],[.95,1.02]].map(([f,h])=>({s:L[0]+f*L[1],h:h*(R[1]+(R[2]-R[1])*f)})),[{s:L[0]+L[1]+.05,h:R[2]*.85}])});
  const ext={indice:[[.03,.13,1.5],[.03,.145,1.0],[.01,.15,.66],[-.12,.15,.28],[-.235,.128,-.04],[-.262,.13,-.2]],menique:[[.13,.13,1.5],[.14,.14,1.0],[.16,.14,.66],[.24,.125,.28],[.305,.1,-.0],[.322,.098,-.13]]};
  const cinta=(n,c,r,gr=9)=>{const m=M(new THREE.BufferGeometry(),te(c),0,0,0,g);m.frustumCulled=false;m.castShadow=false;IN.t[n]={m,r,gr};return m};
  DD.slice(0,4).forEach(d=>cinta(d.n,0xf6c453,.021));cinta('bandaMedio',0xe8303a,.02);cinta('bandaMenique',0xe8303a,.016);cinta('propioIndice',0x35c8a4,.019);cinta('propioMenique',0x35c8a4,.018);
  IN.cu=[...Array(14)].map(()=>{const m=M(new THREE.SphereGeometry(.03,16,12),new THREE.MeshBasicMaterial({color:0xfff2b0}),0,0,0,g);m.castShadow=false;m.visible=false;return m});
  const pt=(n,q,o={})=>{if(q.p)return new THREE.Vector3(q.p[0],q.p[1],q.p[2]);const f=K.indexOf(n);dobla(DD[f],A[f],0,q.h,q.s,tm);return new THREE.Vector3(...tm)};
  const tubo=(id,ps,k=1)=>{const T=IN.t[id];T.c=new THREE.CatmullRomCurve3(ps,false,'centripetal');T.m.geometry.dispose();T.m.geometry=new THREE.TubeGeometry(T.c,ps.length>4?70:14,T.r*k,10)};
  IN.ver={bandas:1,propios:0,tension:0};IN.actualiza=()=>{DD.slice(0,4).forEach(d=>tubo(d.n,ctl[d.n].map(q=>pt(d.n,q))));const an=IN.t.anular.c,at=(id,z)=>{const c=IN.t[id].c;let a=0,b=1;for(let i=0;i<18;i++){const m=(a+b)/2;c.getPoint(m).z>z?a=m:b=m}return c.getPoint((a+b)/2)};
    const te2=IN.ver.tension,jala=.05*te2;const p1=at('anular',.1-jala),p2=at('medio',-.14-jala),q1=at('anular',.08),q2=at('menique',-.06);const md=(a,b,h)=>a.clone().lerp(b,.5).add(new THREE.Vector3(0,h*(1-te2),0));tubo('bandaMedio',[p1,md(p1,p2,-.03),p2],1-.25*te2);tubo('bandaMenique',[q1,md(q1,q2,-.03),q2],1);['bandaMedio','bandaMenique'].forEach(b=>IN.t[b].m.visible=IN.ver.bandas>0);
    IN.t.bandaMedio.m.material.emissiveIntensity=.12+.9*te2;
    [['propioIndice','indice'],['propioMenique','menique']].forEach(([b,n])=>{IN.t[b].m.visible=IN.ver.propios>.01;if(IN.ver.propios>.01){const d=E[n].d,pp=ext[n].map(q=>pt(n,{p:q}));tubo(b,pp.concat([.3,.75,1.0].map(f=>pt(n,{s:f*d.L[0],h:d.R[0]*(f>.9?1:.98)}))),IN.ver.propios)}})};
  // cuentas de luz que viajan por un tendón: muestran hacia dónde tira
  g.fuerza=(id,t,on=1,dir=1,n0=0,n=7)=>{const c=IN.t[id].c;for(let i=0;i<n;i++){const m=IN.cu[n0+i],u=((t*.35+i/n)%1);m.visible=on>.01;c.getPoint(lim(.12+.6*(dir>0?1-u:u)),m.position);m.position.y+=.02;m.scale.setScalar(on*sin(PI*u))}};
  g.IN=IN}
 // ---- API ----  ángulos en radianes: [nudillo, media, punta, lateral]; positivo = doblar
 g.dedo=(n,a=0,b2=0,c=0,l=0)=>{const i=K.indexOf(n);A[i][0]=a;A[i][1]=n==='pulgar'?b2:b2;A[i][2]=n==='pulgar'?0:c;A[i][3]=l};
 g.angulos=n=>A[K.indexOf(n)];
 g.punta=(n,o=new THREE.Vector3(),atras=.05)=>{const i=K.indexOf(n),d=DD[i];dobla(d,A[i],0,-d.R[3]*.8,d.L[0]+d.L[1]+(n==='pulgar'?0:d.L[2])-atras,tm);return g.localToWorld(o.set(...tm))};
 g.punto=(n,s,h,o=new THREE.Vector3())=>{const i=K.indexOf(n);dobla(DD[i],A[i],0,h,s,tm);return g.localToWorld(o.set(...tm))};
 // apoya la yema en la mesa (altura y0) buscando el ángulo del nudillo
 g.apoya=(n,y0,b2=.32,c=.18,l=0)=>{g.updateMatrixWorld(true);let a=-.7,b3=1.5;for(let i=0;i<20;i++){const m=(a+b3)/2;g.dedo(n,m,b2,c,l);g.punta(n,tv).y>y0+.012?a=m:b3=m}g.dedo(n,(a+b3)/2,b2,c,l);return(a+b3)/2};const tv=new THREE.Vector3();
 g.cara=(n,v,{mx=0,mz=0,feliz=1,ab=1,esc=1,inv=false}={})=>{const d=E[n];d.ca.rotation.y=inv?PI:0;d.ca.visible=v&&esc>.01;d.ca.scale.setScalar(max(.01,esc*1.25));d.oj.forEach(({o,pu,pr})=>{pu.position.x=mx*d.r*.2;pu.position.z=d.r*(.12-.2*mz);pr.rotation.x=-PI*.02-(ab)*1.35;pr.visible=ab<.97});d.bo.rotation.set(-PI/2+.35,0,feliz>0?PI:0);d.bo.position.z=d.r*(feliz>0?.66:.9)};
 g.E=E;
 g.actualiza=()=>{for(let i=0;i<N;i++){let x=0,y=0,z=0,w=0;for(let f=0;f<5;f++){const p=PE[i*5+f];if(p<4)continue;const L=LO[f];dobla(DD[f],A[f],L[i*3],L[i*3+1],L[i*3+2],tm);x+=tm[0]*p;y+=tm[1]*p;z+=tm[2]*p;w+=p}P[i*3]=x/w;P[i*3+1]=y/w;P[i*3+2]=z/w}ge.attributes.position.needsUpdate=true;ge.computeVertexNormals();
  DD.forEach((d,i)=>{const J=E[d.n].J;J[0].rotation.x=-A[i][0];J[0].rotation.y=-A[i][3];J[1].rotation.x=-A[i][1];J[2].rotation.x=-A[i][2]});if(IN)IN.actualiza()};
 g.actualiza();return g}
