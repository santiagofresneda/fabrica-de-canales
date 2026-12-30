// Reto del punto ciego (Studio 2.0). Medidas: cruz al 13 % del ancho y personaje al 84 %: en un celular de ~6,8 cm quedan a ~4,8 cm,
// así que el personaje cae en el punto ciego del ojo derecho (≈15,5°) cuando la pantalla está a ~17 cm; mide menos de 5° de ancho.
import {arrancar,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import J from './punto.json';import SB from './punto.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['lobby','studio','lab','sunset','warehouse','dawn','night'],elenco:{},montar:X=>{const p=v.elenco.p=X.actor(),T=X.THREE,oj=X.ojoCorte(),ct=X.cabezaTransparente();
 const bas=c=>new T.MeshBasicMaterial({color:c,toneMapped:false}),pl=X.grupo();X.M(new T.PlaneGeometry(40,40),bas(0x1f8f7f),0,0,0,pl).receiveShadow=false;
 const cz=X.grupo();[[.34,.085],[.085,.34]].forEach(([a,b])=>{X.M(new T.BoxGeometry(a+.05,b+.05,.01),bas(0x0c1a18),0,0,-.01,cz);X.M(new T.BoxGeometry(a,b,.012),bas(0xffd23a),0,0,0,cz)});
 const ho=X.grupo();X.M(new T.CircleGeometry(.46,64),bas(0x050708),0,0,0,ho);const pi=X.grupo();X.M(new T.CircleGeometry(.5,64),bas(0x0d7361),0,0,0,pi);
 const ro=X.grupo();const rd=X.M(new T.CylinderGeometry(.1,.1,.46,28),mat('tela','#1f8f7f',{rep:[4,4]}),0,0,0,ro);rd.rotation.z=PI/2;X.M(new T.CylinderGeometry(.02,.02,.5,12),liso('brillante',0xd9dde2),.3,-.2,0,ro);
 // el cerebro-pintor
 const ce=ct.cerebro;
 const W=2.3+1.9,HH=W/.59,AN=HH*9/16,X0=-AN*.37,X1=AN*.34,YY=11.72;
 const demo=(h,ent=0)=>{X.pon(pl,0,YY,-.6);const k=ent?rebote(lim((h-ent)/.3)):1;X.pon(cz,X0,YY,.2,Math.max(.01,k*1.25));p.root.position.x=X1-.02;p.root.position.y=YY-.68;p.root.position.z=0;p.root.updateMatrixWorld(true)};
 const A={1:(h)=>demo(h,1.55),2:h=>demo(h),3:h=>demo(h),8:h=>demo(h),
 5:(h,q,t)=>{X.pon(oj,.1,1.82,0,.95,0,-.1+.05*sin(t),0);const k=h>2.9?1+.25*sin(t*9):.6;oj.mancha.scale.setScalar(k);X.punto.color.set(0xffc060);X.punto.intensity=5*(.6+.4*sin(t*6));X.punto.position.set(-1.1,2.2,1.2)},
 6:(h,q,t)=>{X.pon(ho,.0,1.62,-.45,1);const u=lim((h-2.25)/1.5);X.pon(pi,0,1.62,-.44,Math.max(.001,1.02*suave(u)));const zz=h>2.1;X.pon(ct,zz?-.02:-.45,1.0+.03*sin(t*3),.35,.8,0,.2,0);['cuello'].forEach(n=>ct[n].visible=false);
  ct.children.forEach(c=>{c.visible=c===ce});ce.scale.setScalar(1.5);ce.position.set(0,0,0);ce.lentes.visible=false;ce.ojos.forEach(o=>{o.visible=true;o.p.position.set(0,h<2?.03:.03*sin(t*9),.042)});ce.boca.rotation.z=PI;ce.boca.position.y=-.09;
  if(zz)X.pon(ro,.12+.3*sin(t*9),1.62+.3*cos(t*3.1),-.25,X.pop(h,2.1,.2),0,0,.1*sin(t*9))}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i]}))}};arrancar(v);
