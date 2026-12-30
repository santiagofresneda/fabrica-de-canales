// El hueco de la tapa del bolígrafo (Studio 2.0)
import {arrancar,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import J from './boli.json';import SB from './boli.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['lobby','studio','lab','sunset','warehouse','dawn','night','apartment'],elenco:{},montar:X=>{const E=v.elenco,p=E.p=X.actor();E.d=X.actor('verde');const T=X.THREE,az=liso('brillante',0x1273c9);
 // tapa: la punta (con o sin hueco) mira a +y
 const tapa=(hu=true)=>{const g=X.grupo();const pf=hu?[[.075,.36],[.075,.40],[.085,.42],[.115,.41],[.135,.36],[.15,.0],[.155,-.34],[.165,-.36],[.165,-.42],[.125,-.42],[.115,.3],[.075,.36]]:[[0,.42],[.085,.42],[.115,.41],[.135,.36],[.15,.0],[.155,-.34],[.165,-.36],[.165,-.42],[.12,-.42],[.115,.3],[0,.33]];
  X.M(X.torno(pf.reverse()),az,0,0,0,g);if(hu)X.M(new T.CylinderGeometry(.112,.112,.02,28),liso('mate',0x07101c),0,.28,0,g);const cl=X.M(new T.CapsuleGeometry(.032,.5,8,16),az,0,-.02,.2,g);cl.scale.x=1.5;X.M(new T.BoxGeometry(.08,.05,.1),az,0,.25,.16,g);return g};
 const t1=tapa(),t2=tapa(false),bo=X.grupo();X.M(new T.CylinderGeometry(.105,.105,1.5,6),liso('brillante',0xf6f3ea),0,-.95,0,bo);X.M(new T.ConeGeometry(.105,.28,6),liso('brillante',0xd8b26a),0,-1.84,0,bo).rotation.x=PI;
 // garganta en corte + pulmones
 const ga=X.grupo(),gl=new T.MeshPhysicalMaterial({color:0xffc7c0,transparent:true,opacity:.3,roughness:.12,clearcoat:1,depthWrite:false,side:2});const tb=X.M(new T.CylinderGeometry(.27,.27,1.7,48,1,true),gl,0,.55,0,ga);tb.castShadow=false;tb.renderOrder=7;const an=mat('carne','#e88a90',{rep:[6,1]});for(let i=0;i<7;i++){const q=X.M(new T.TorusGeometry(.285,.045,14,40,PI*1.15),an,0,-.15+i*.235,0,ga);q.rotation.set(PI/2,0,PI*.925)}
 const pu=X.pulmones();pu.children.forEach(c=>{if(c.geometry?.type==='CylinderGeometry')c.visible=false});const ai=[...Array(46)].map((_,i)=>{const m=X.M(new T.SphereGeometry(.03,14,10),liso('brillante',0x7fd8ff),0,0,0,ga);m.castShadow=false;return m});
 const fr=i=>((i*7919)%1000)/1000;
 const aire=(t,pasa)=>ai.forEach((m,i)=>{const u=(t*(.55+.25*fr(i))+fr(i+31))%1,a=fr(i+7)*6.28,arr=i%2===0;let y,r=.2*fr(i+50);if(arr||!pasa){y=1.5-.72*Math.min(u*1.5,1);if(!pasa)r*=.6+.8*u;m.visible=arr||fr(i+9)>.5;y+=.03*sin(t*9+i)}else{y=.86-1.5*u;r=u<.45?.03:.03+.14*(u-.45)*fr(i+50);m.visible=u<.86}m.position.set(cos(a)*r,y,sin(a)*r)});
 const med=X.grupo();X.M(new T.CylinderGeometry(.5,.5,.1,64),liso('brillante',0xf8f8f4),0,0,0,med).rotation.x=PI/2;X.M(new T.TorusGeometry(.5,.05,16,64),liso('brillante',0x23262e),0,0,.03,med);for(let i=0;i<=10;i++){const a=PI*1.2-i*PI*.14,q=X.M(new T.BoxGeometry(.1,.022,.02),liso('mate',i>=8?0x1fa36b:0x33363d),cos(a)*.38,sin(a)*.38,.06,med);q.rotation.z=a}
 const ag=new T.Group();med.add(ag);X.M(new T.BoxGeometry(.34,.03,.02),liso('brillante',0xe0322c),.14,0,.085,ag);X.M(new T.CylinderGeometry(.045,.045,.04,20),liso('brillante',0x23262e),0,0,.09,med).rotation.x=PI/2;const oc=X.texto('8',0x1273c9,.3),li=X.texto('litros por minuto',0x1273c9,.105);
 const boca=(m,dy=0,rx=PI/2,dz=0)=>{const w=new T.Vector3(0,-.27,.5);X.pon(m,p.root.position.x,1.5+dy,.70+dz,.46,rx,0,PI)};
 const gar=(h,t,m,pasa,cae)=>{X.pon(ga,0,1.35,0,1);aire(t,pasa);X.pon(pu,0,.74,-.25,.95);pu.pon(pasa?.5+.5*sin(t*4):.08);X.pon(m,0,2.15+1.4*(1-cae),0,.86,0,.5,0)};
 const A={0:(h,q,t)=>{X.pon(t1,.0,1.52,0,1.0,.75+.12*sin(t*1.3),0,-.42+.05*sin(t*2));X.pon(bo,.0,1.52,0,1.0,.75+.12*sin(t*1.3),0,-.42+.05*sin(t*2));X.foco=[0,1.5,0]},
 1:(h,q,t)=>boca(t1,.012*sin(t*13),PI/2+.09*sin(t*13)),2:(h,q,t)=>{if(h<1.78)boca(t1,.012*sin(t*13)+(h>.9?.02*sin(t*30):0),PI/2+.09*sin(t*13),-.5*suave((h-1.66)/.12))},
 3:(h,q,t)=>gar(h,t,t2,false,suave(lim(h/.95))**2),4:(h,q,t)=>gar(h,t,t1,true,1),
 5:(h,q,t)=>E.d.toma(t1,1,[0,.05,.05],[0,0,0],.6),
 6:(h,q,t)=>{const k=rebote(lim((h-.5)/1.9))*.8,a=PI*1.2-k*10*PI*.14/1;X.pon(med,.42,1.75,-.1,1.0,0,-.12);ag.rotation.z=a+.03*sin(t*31);const z=X.pop(h,2.5,.3);X.pon(oc,.3,1.0,.15,1.4*z);X.pon(li,.3,.84,.15,.78*z)},
 7:(h,q,t)=>{if(h<2.6)p.toma(t1,1,[0,.12,.05],[.2,0,.1],.6);else boca(t1,.012*sin(t*13),PI/2+.09*sin(t*13))},
 8:(h,q,t)=>{const c=Math.max(0,h-.72);boca(t1,-4.6*c*c,PI/2+5*c,.6*c)}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i]}))}};arrancar(v);
