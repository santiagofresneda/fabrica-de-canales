// Reto del punto ciego (Studio 2.0). Medidas: cruz al 13 % del ancho y personaje al 84 %: en un celular de ~6,8 cm quedan a ~4,8 cm,
// así que el personaje cae en el punto ciego del ojo derecho (≈15,5°) cuando la pantalla está a ~17 cm; mide menos de 5° de ancho.
import {arrancar,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import {ojo} from './ojo.js';import {mesa} from './mesa.js';import J from './punto.json';import SB from './punto.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['lobby','studio','lab','sunset','warehouse','dawn','night'],elenco:{},montar:X=>{const p=v.elenco.p=X.actor(),gr=v.elenco.g=X.actor(),T=X.THREE,oj=ojo(X),ct=X.cabezaTransparente();
 const bas=c=>new T.MeshBasicMaterial({color:c,toneMapped:false}),pl=X.grupo();X.M(new T.PlaneGeometry(40,40),bas(0x1f8f7f),0,0,0,pl).receiveShadow=false;
 const cz=X.grupo();[[.34,.085],[.085,.34]].forEach(([a,b])=>{X.M(new T.BoxGeometry(a+.05,b+.05,.01),bas(0x0c1a18),0,0,-.01,cz);X.M(new T.BoxGeometry(a,b,.012),bas(0xffd23a),0,0,0,cz)});
 const ho=X.grupo();X.M(new T.CircleGeometry(.46,64),bas(0x050708),0,0,0,ho);const pi=X.grupo();X.M(new T.CircleGeometry(.5,64),bas(0x064a2c),0,0,0,pi);
 const ro=X.grupo();const rd=X.M(new T.CylinderGeometry(.1,.1,.46,28),mat('tela','#1f8f7f',{rep:[4,4]}),0,0,0,ro);rd.rotation.z=PI/2;X.M(new T.CylinderGeometry(.02,.02,.5,12),liso('brillante',0xd9dde2),.3,-.2,0,ro);
 // el cerebro-pintor
 const ce=ct.cerebro;
 const W=2.3+1.9,HH=W/.59,AN=HH*9/16,X0=-AN*.37,X1=AN*.34,YY=11.72;
 const me=mesa(X),E2=1.95,Y0=5.72,cel=X.grupo();X.M(new X.THREE.BoxGeometry(.3,.58,.045),liso('brillante',0x2b303c),0,0,0,cel);X.M(new T.CylinderGeometry(.035,.035,.03,20),liso('brillante',0x0a0b0e),-.07,.2,.03,cel).rotation.x=PI/2;X.M(new T.CircleGeometry(.03,24),bas(0x565d6e),0,-.02,.031,cel);
 const es2=X.grupo();X.M(new T.BoxGeometry(6,.16,1.5),mat('tablas','#8a5230',{rep:[2,.6]}),0,0,0,es2);X.M(new T.BoxGeometry(6,2.2,.1),mat('madera','#6b3d20',{rep:[2,1]}),0,-1.15,.55,es2);
 const zc=h=>.98-.5*suave((h-1.1)/2.6),brazo=f=>h=>f===2?{md:[.2,1.42,zc(h)]}:f===3?{md:[.2,1.42,.48]}:{};
 const demo=(h,ent=0,fase=0)=>{X.pon(pl,0,YY,-2.2);const k=ent?rebote(lim((h-ent)/.3)):1;X.pon(cz,X0,YY,.2,Math.max(.01,k*1.25));p.root.position.set(X1-.02,YY-.68,0);p.root.updateMatrixWorld(true);gr.root.position.set(gr.root.position.x,gr.root.position.y+Y0,-.35);gr.root.updateMatrixWorld(true);X.pon(es2,0,7.35,1.0,1);X.pon(me,0,7.44,.95,1.75);me.children.forEach(c=>{if(!Object.values(me.P).includes(c))c.visible=false});me.coloca({libros:[-.86,-.05,.25,.8],taza:[.82,.08,-.4,.95],lapices:[-.62,-.35,0,.9]});if(fase){const q=T?new T.Vector3(.2,1.5,(fase===2?zc(h):.48)+.05).applyMatrix4(gr.root.matrixWorld):0;X.pon(cel,q.x,q.y,q.z,E2*.95,-.1,0,.06)}};
 const A={1:h=>demo(h,1.55,0),2:h=>demo(h,0,2),3:h=>demo(h,0,3),8:h=>demo(h),
 5:(h,q,t)=>{X.pon(oj,.12,1.78,0,1,0,0,0);const k=suave((h-2.6)/.7);oj.senal(t);oj.aro.visible=h>2.3;oj.aro.scale.setScalar(.85+.18*sin(t*8));X.camLibre([.7-1.3*q+.1*k,1.95,5.7-2.8*k],[-.2-.35*k,1.55+.08*k,-.1],{fov:30,bl:.6});X.punto.color.set(0xffe2b0);X.punto.intensity=2.4;X.punto.position.set(-.3,2.3,1.6)},
 6:(h,q,t)=>{X.pon(ho,.0,1.86,-2.17,1.0);const u=lim((h-2.25)/1.5);X.pon(pi,0,1.86,-2.165,Math.max(.001,.95*suave(u)));const zz=h>2.1;X.pon(ct,zz?-.08:-.5,1.02+.03*sin(t*3),-1.2,.72,0,.2,0);['cuello'].forEach(n=>ct[n].visible=false);
  ct.children.forEach(c=>{c.visible=c===ce});ce.scale.setScalar(1.5);ce.position.set(0,0,0);ce.lentes.visible=false;ce.ojos.forEach(o=>{o.visible=true;o.p.position.set(0,h<2?.03:.03*sin(t*9),.042)});ce.boca.rotation.z=PI;ce.boca.position.y=-.09;
  if(zz)X.pon(ro,.1+.28*sin(t*9),1.86+.26*cos(t*3.1),-1.95,X.pop(h,2.1,.2),0,0,.1*sin(t*9))}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i],pose:i===2?{g:brazo(2)}:i===3?{g:brazo(3)}:undefined}))}};arrancar(v);
