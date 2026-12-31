// Tu voz de verdad (Studio 2.0). Lo propio: cabeza esculpida en transparencia con las dos rutas del sonido, celular grabando, jurado a ciegas.
import {arrancar,V,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import {mano} from './mano.js';import {cabeza,celular} from './oido.js';import {mesa} from './mesa.js';import J from './voz.json';import SB from './voz.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['apartment','lobby','studio','lab','sunset','warehouse','dawn','night','park'],elenco:{},montar:X=>{const E=v.elenco,T=X.THREE,p=E.p=X.actor(),d=E.d=X.actor('verde'),m=E.m=X.actor('mostaza');
 const ca=cabeza(X),ce=celular(X),nu=['3','2','1'].map(s=>X.texto(s,0xffca3a,.62)),nota=X.grupo(),me=mesa(X,{d:1.5,w:3.2}),tv=V(0,0,0);
 // manos que tapan los oídos del modelo: palma hacia la cabeza, dedos hacia arriba y atrás
 const ON=X.ondas(5,0x37b6ff),MA=[1,-1].map(s=>{const g=X.grupo(),h=mano(X,{piel:0x2b2b34});g.add(h);h.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(V(0,.30,-.95).normalize(),V(1,0,0),V(0,-.95,-.30).normalize()));h.position.set(.80,-.42,.02);h.scale.setScalar(.80);for(const n of['indice','medio','anular','menique'])h.dedo(n,.22,.30,.20,0);h.dedo('pulgar',.2,.3,0,0);h.actualiza();g.scale.x=s;return{g,h}});
 // ondas de aire que cruzan de una boca a otra
 const arcos=[...Array(14)].map(()=>{const q=X.M(new T.TorusGeometry(.2,.02,10,34,PI*.8),new T.MeshBasicMaterial({color:0x1aa8ff,transparent:true,depthWrite:false}),0,0,0,X.grupo());q.castShadow=false;return q});
 const cruza=(a,b,t,r0=.5,r1=1.5,on=1,n0=0)=>{const D=b.clone().sub(a),an=Math.atan2(D.y,Math.hypot(D.x,D.z)),ry=Math.atan2(-D.z,D.x);arcos.slice(n0,n0+7).forEach((q,i)=>{const u=(t*.7+i/7)%1;q.parent.visible=true;q.position.copy(a).lerp(b,u);q.rotation.set(0,ry,an);q.rotateZ(-PI*.4);q.scale.setScalar(r0+(r1-r0)*u);q.material.opacity=on*Math.min(1,u*7,(1-u)*5)})};
 // tarjeta con 10
 {const L=X.lona(512,512,(q,w,h)=>{q.fillStyle='#fffaf0';q.fillRect(0,0,w,h);q.strokeStyle='#e0322c';q.lineWidth=26;q.strokeRect(24,24,w-48,h-48);q.fillStyle='#e0322c';q.font='900 300px Poppins,DejaVu Sans';q.textAlign='center';q.textBaseline='middle';q.fillText('10',w/2,h/2+18)});X.M(new T.BoxGeometry(.72,.72,.035),liso('mate',0xf4ecd8),0,0,0,nota);X.M(new T.PlaneGeometry(.7,.7),new T.MeshStandardMaterial({map:L.t,roughness:.8,color:0xd8d8d8}),0,0,.02,nota).castShadow=false}
 // audífonos del jurado
 const au=[p,d,m].map((a,i)=>{const g=new T.Group();a.cab.add(g);const c=liso('brillante',[0xe0322c,0x2a9d8f,0xffb000][i]);const ar=X.M(new T.TorusGeometry(.47,.03,12,50,PI),liso('brillante',0x20232c),0,.04,0,g);for(const s of[-1,1]){const q=X.M(new T.CylinderGeometry(.13,.15,.1,32),c,s*.46,.02,0,g);q.rotation.z=PI/2;const e=X.M(new T.TorusGeometry(.115,.035,12,34),liso('goma',0x16181f),s*.42,.02,0,g);e.rotation.y=PI/2}g.visible=false;return g});
 // antifaz: juzgan sin saber quién es
 const cuenta=(h,t0,x,y,z)=>nu.forEach((q,i)=>{const u=h-(i*1.2+t0);if(u>=0&&u<1.15)X.pon(q,x,y,z,X.pop(u,0,.22)*(u>.95?1-(u-.95)/.2:1),0,.25*sin(u*5))});
 const pal=(i,s)=>{const q=J.T[i][0],w=J.palabras.find(z=>z[1]>=q-.05&&z[0].toLowerCase().includes(s));return w?w[1]-q:0};
 const ab=t=>.12+.5*X.nivel(t),mod=(o={})=>{const{y=1.52,s=.92,ry=0}=o;X.pon(ca,0,y,0,s,0,ry,0);X.foco=[0,1.5,0]},manos=(k,o={})=>{const{y=1.52,s=.92,ry=0}=o;MA.forEach(({g,h},i)=>{g.visible=h.visible=true;const e=s;g.position.set(0,y,0);g.rotation.set(0,ry,0);g.scale.set((i?-1:1)*e,e,e);h.position.x=.80+1.0*(1-k)})};
 const quita=f=>(...a)=>{au.forEach(g=>g.visible=false);return f&&f(...a)},pone=f=>(...a)=>{au.forEach(g=>g.visible=true);return f&&f(...a)};
 const s6=pal(5,'esa'),ai=pal(7,'aire'),hu=pal(7,'hueso');
 const A={
 0:(h,q,t)=>{ON.visible=true;ON.position.set(0,1.62,-1.0);ON.pon(t,.55,2.1)},
 4:(h,q,t)=>cuenta(h,.1,.0,2.58,.1),
 5:(h,q,t)=>{const o={ry:.0};mod(o);manos(1,o);ca.habla(t,{ab:ab(t),aire:1,hueso:0,tapado:1,mira:[.8*sin(t*2.2),-.1]})},
 6:(h,q,t)=>{mod();ca.habla(t,{ab:ab(t),aire:0,hueso:suave(h/.35),mira:[.1,-.6+.9*q]});X.punto.color.set(0xffa030);X.punto.intensity=2.2;X.punto.position.set(.2,1.0,1.2)},
 7:(h,q,t)=>{mod();ca.habla(t,{ab:ab(t),aire:Math.max(.55*lim((h-.75)/.15)*(h<ai-.3),suave((h-ai+.35)/.25)),hueso:Math.max(.4*lim((h-.75)/.15)*(h<ai-.4),suave((h-hu+.35)/.25)),mira:[h<hu-.3?.8:-.2,h<hu-.3?0:-.6]})},
 8:(h,q,t)=>{cruza(V(-.24,1.55,.22),V(.26,1.60,.12),t,.35,1.5)},
 9:(h,q,t)=>{ce.pinta(t,.35+.75*X.nivel(t));p.toma(ce,0,[-.02,.34,.07],[-.05,.42,.06+.03*sin(t*2)],.80*X.pop(h,0,.3));const f=ce.position;cruza(V(p.root.position.x-.02,1.50,.45),V(f.x+.12,f.y+.05,f.z+.12),t,.25,.7)},
 10:(h,q,t)=>{if(h>1.15){ce.pinta(t,.35+.75*X.nivel(t),true);p.toma(ce,1,[.02,.18,.08],[0,-.25,-.12],.46*X.pop(h,1.15,.25))}},
 12:(h,q,t)=>{if(h>.65){p.root.updateMatrixWorld(true);const k=X.pop(h,.65,.3),a=V(0,1.12,.56).applyMatrix4(p.root.matrixWorld);X.pon(nota,a.x,a.y,a.z,.82*k,-.05,p.root.rotation.y,.05*sin(t*5))}},
 13:()=>{}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:(i>=11?pone:quita)(A[i]),pose:i===9?{p:h=>({mi:[-.50,1.12,.46],ded:[[.8,.8,.8,.5],[.4,.4,.4,.3]]})}:undefined}))}};arrancar(v);
