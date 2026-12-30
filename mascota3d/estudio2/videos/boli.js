// El hueco de la tapa del bolígrafo (Studio 2.0)
import {arrancar,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import {respira} from './respira.js';import J from './boli.json';import SB from './boli.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['lobby','studio','lab','sunset','warehouse','dawn','night','apartment'],elenco:{},montar:X=>{const E=v.elenco,p=E.p=X.actor();E.d=X.actor('verde');const T=X.THREE,az=liso('brillante',0x1273c9);
 // tapa: la punta (con o sin hueco) mira a +y
 const tapa=(hu=true)=>{const g=X.grupo();const pf=hu?[[.075,.36],[.075,.40],[.085,.42],[.115,.41],[.135,.36],[.15,.0],[.155,-.34],[.165,-.36],[.165,-.42],[.125,-.42],[.115,.3],[.075,.36]]:[[0,.42],[.085,.42],[.115,.41],[.135,.36],[.15,.0],[.155,-.34],[.165,-.36],[.165,-.42],[.12,-.42],[.115,.3],[0,.33]];
  X.M(X.torno(pf.reverse()),az,0,0,0,g);if(hu)X.M(new T.CylinderGeometry(.112,.112,.02,28),liso('mate',0x07101c),0,.28,0,g);const cl=X.M(new T.CapsuleGeometry(.032,.5,8,16),az,0,-.02,.2,g);cl.scale.x=1.5;X.M(new T.BoxGeometry(.08,.05,.1),az,0,.25,.16,g);return g};
 const t1=tapa(),t2=tapa(false),bo=X.grupo();X.M(new T.CylinderGeometry(.105,.105,1.5,6),liso('brillante',0xf6f3ea),0,-.95,0,bo);X.M(new T.ConeGeometry(.105,.28,6),liso('brillante',0xd8b26a),0,-1.84,0,bo).rotation.x=PI;
 const re=respira(X);
 const med=X.grupo();X.M(new T.CylinderGeometry(.5,.5,.1,64),liso('brillante',0xf8f8f4),0,0,0,med).rotation.x=PI/2;X.M(new T.TorusGeometry(.5,.05,16,64),liso('brillante',0x23262e),0,0,.03,med);for(let i=0;i<=10;i++){const a=PI*1.2-i*PI*.14,q=X.M(new T.BoxGeometry(.1,.022,.02),liso('mate',i>=8?0x1fa36b:0x33363d),cos(a)*.38,sin(a)*.38,.06,med);q.rotation.z=a}
 const ag=new T.Group();med.add(ag);X.M(new T.BoxGeometry(.34,.03,.02),liso('brillante',0xe0322c),.14,0,.085,ag);X.M(new T.CylinderGeometry(.045,.045,.04,20),liso('brillante',0x23262e),0,0,.09,med).rotation.x=PI/2;const oc=X.texto('8',0x1273c9,.3),li=X.texto('litros por minuto',0x1273c9,.105);
 const boca=(m,dy=0,rx=PI/2,dz=0)=>{const w=new T.Vector3(0,-.27,.5);X.pon(m,p.root.position.x,1.5+dy,.70+dz,.46,rx,0,PI)};
 // tapa atorada en la tráquea: yc = altura del centro dentro del modelo
 const gar=(h,t,m,pasa,cae,cam)=>{X.pon(re,0,1.12,0,.92);const yc=2.3-1.42*cae;re.aire(t,cae>.97?{yt:yc+.2,pasa}:{});re.respira(cae<.97||pasa?.5+.5*sin(t*4)*(pasa&&cae>.97?.45:1):.05*sin(t*22));X.pon(m,0,1.12+.92*yc,.0,.62,0,.35,0);X.punto.color.set(pasa?0xa8ecff:0xffb0a0);X.punto.intensity=2.2;X.punto.position.set(.5,2.4,1.5);cam&&X.camLibre(...cam)};
 const A={0:(h,q,t)=>{X.pon(t1,.0,1.52,0,1.0,.75+.12*sin(t*1.3),0,-.42+.05*sin(t*2));X.pon(bo,.0,1.52,0,1.0,.75+.12*sin(t*1.3),0,-.42+.05*sin(t*2));X.foco=[0,1.5,0]},
 1:(h,q,t)=>boca(t1,.012*sin(t*13),PI/2+.09*sin(t*13)),2:(h,q,t)=>{if(h<1.78)boca(t1,.012*sin(t*13)+(h>.9?.02*sin(t*30):0),PI/2+.09*sin(t*13),-.5*suave((h-1.66)/.12))},
 3:(h,q,t)=>{const k=suave((h-1.0)/.5);gar(h,t,t2,0,suave(lim(h/.95))**2,[[.7-1.1*q,1.9+.12*k,5.4-2.2*k],[0,1.62+.28*k,0],{fov:30,bl:.5}])},4:(h,q,t)=>{const k=suave((h-1.35)/.8);gar(h,t,t1,1,1,[[-.5+1.0*q,2.25-.35*k,2.6+2.7*k],[0,1.93-.38*k,0],{fov:30,bl:.5}])},
 5:(h,q,t)=>E.d.toma(t1,1,[0,.05,.05],[0,0,0],.6),
 6:(h,q,t)=>{if(h<2.6)p.toma(t1,1,[0,.12,.05],[.2,0,.1],.6);else boca(t1,.012*sin(t*13),PI/2+.09*sin(t*13))},
 7:(h,q,t)=>{const c=Math.max(0,h-.72);boca(t1,-4.6*c*c,PI/2+5*c,.6*c)}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i]}))}};arrancar(v);
