// Portadas (miniaturas) · escenas propias, sin escenario: el fondo se compone después en portada.py. Una escena por segundo, en este orden:
// 0 dedo · 1 boli · 2 punto · 3 rosca · 4 pasos · 5 miedo · 6 regreso · 7 burbuja · 8 voz
import {arrancar,V,PI,sin,cos,liso,mat} from './estudio2.js';import {mano} from './mano.js';import {mesa} from './mesa.js';import {hoja} from './burbujas.js';import {celular} from './oido.js';import {extras} from '../estudio/extras.js';
const v={T:[0,1,2,3,4,5,6,7,8].map(i=>[i,i+1,'']),dur:9,palabras:[],hdri:['lobby','studio','lab','sunset','warehouse','dawn','night','apartment'],elenco:{},montar:X=>{const T=X.THREE,E=v.elenco,p=E.p=X.actor(),q=E.q=X.actor(),ex=extras(X),A1=mano(X),HB=hoja(X,{nx:6,ny:5,r:.19,op:1.5,color:0x49c8ff}),CE=celular(X),me=mesa(X,{d:4.6}),az=liso('brillante',0x1273c9);
 const so=X.M(new T.CylinderGeometry(.022,.022,1,14),mat('tela','#f1d9a0',{rep:[2,14],bump:3}),0,0,0,X.grupo()),sg=so.parent,an=X.M(new T.TorusGeometry(.128,.020,12,40),mat('tela','#f1d9a0',{rep:[8,2],bump:3}),0,0,0,sg);an.rotation.x=PI/2;
 const F=['indice','medio','anular','menique'],DOB=[1.22,1.78,.95],tv=V(0,0,0),Y=.86;
 // luz de portada: cara clara y dos contraluces de color que recortan la silueta
 const luz=(a,b,k=1,s=7)=>{X.luz('comica');const L=X.luces;L.rA.color.set(a);L.rA.intensity=s*.8;L.rA.position.set(3,2.6,-3);L.rB.color.set(b);L.rB.intensity=s*.8;L.rB.position.set(-3,2.6,-3);L.key.intensity*=k*.62;L.hem.intensity*=.7;X.S.environmentIntensity*=.7;X.S.background=new T.Color(window.BG||'#000');X.grado='limpio'};
 const act=(id,o)=>{const e=o.esc||1;return (h,pp,t,D)=>{E[id].root.rotation.set(0,0,0);X.dirige({actores:[{id,emo:[[0,o.emo,o.k??1]],acc:o.acc||[],pos:o.pos,mira:[[0,o.mira||[0,0]]],esc:e}]},{pose:{[id]:()=>o.pose||{}}})(h,pp,t,D)}};
 const mover=(m,o)=>{const r=m.root;r.position.add(V(...(o.p||[0,0,0])));if(o.rx!==undefined)r.rotation.x=o.rx;if(o.ry!==undefined)r.rotation.y=o.ry;r.rotation.z=o.rz||0;r.updateMatrixWorld(true)};
 const tapa=()=>{const g=X.grupo(),pf=[[.075,.36],[.075,.40],[.085,.42],[.115,.41],[.135,.36],[.15,.0],[.155,-.34],[.165,-.36],[.165,-.42],[.125,-.42],[.115,.3],[.075,.36]];X.M(X.torno(pf.reverse(),96),az,0,0,0,g);X.M(new T.CylinderGeometry(.09,.09,.02,48),new T.MeshBasicMaterial({color:0x02040a}),0,.375,0,g);const cl=X.M(new T.CapsuleGeometry(.032,.5,8,24),az,0,-.02,.2,g);cl.scale.x=1.5;X.M(new T.BoxGeometry(.08,.05,.1),az,0,.25,.16,g);return g};
 const t1=tapa(),bo=X.grupo(),_b=(X.M(new T.CylinderGeometry(.105,.105,1.5,6),liso('brillante',0xfff6dc),0,-.95,0,bo),X.M(new T.ConeGeometry(.105,.28,6),liso('brillante',0xd8b26a),0,-1.84,0,bo).rotation.x=PI,0),ro=ex.rosca(),ni=ex.nino(),_=(ni.children[ni.children.length-1].rotation.z=0,ni.children[ni.children.length-1].position.y=.150,0),num=X.texto('10.000',0xe81414,.41),mal=X.grupo(),mal2=X.grupo();
 for(const[g,c]of[[mal,0x8a4b22],[mal2,0x8a4b22]]){X.M(new T.CapsuleGeometry(.12,.34,10,24).rotateZ(PI/2).scale(1.5,1.7,1),liso('mate',c),0,0,0,g);const a=X.M(new T.TorusGeometry(.12,.028,12,30,PI),liso('mate',0x2b1a10),0,.2,0,g)}
 const mano1=(o)=>{const m=A1,{x=0,z=-.55,tira=1,caras={}}=o,alto=.46;X.pon(m,x,Y+alto,z,1,-.06,PI,0);m.updateMatrixWorld(true);m.dedo('medio',...DOB);let b=9;for(const s of[.36,.44,.5,.6,.7])b=Math.min(b,m.punto('medio',s,.105,tv).y);const h1=alto-(b-Y)+.012;m.position.y=Y+h1;
  for(const n of F){const l={indice:-.05,medio:0,anular:.02,menique:.1}[n],a=m.apoya(n,Y,.40,.24,l);if(n==='medio')m.dedo(n,...DOB,0);if(n==='anular')m.dedo(n,a-.10*tira,.4-.1*tira,.24,l)}
  m.dedo('pulgar',.25,.3,0,0);[...F,'pulgar'].forEach(n=>m.cara(n,!!caras[n],{...(caras[n]||{}),inv:true}));m.actualiza();m.updateMatrixWorld(true)};
 const S=[
 // 0 · el dedo gigante no sube: el protagonista, diminuto, tira de una cuerda con todo
 ()=>{act('p',{emo:'dolor',esc:.36,mira:[-.6,.2],pose:{mi:[-.08,1.18,.5],md:[.08,1.10,.46],ded:[[.85,.85,.85,.6],[.85,.85,.85,.6]],incl:-.34,sudor:1.4,rubor:1,cab:[-.05,.02,.06],baja:.1}})(1,.5,1.0,1);luz(0xffc890,0x7fd0ff,.62,2.6);X.S.environmentIntensity*=.62;X.luces.hem.intensity*=.6;
  mano1({x:.10,tira:1.2,caras:{anular:{mx:.5,mz:.35,feliz:-1,ab:.62,esc:1.25}}});X.pon(me,0,Y,.2);me.coloca({});A1.punta('anular',tv);const ux=tv.x,uz=tv.z;mover(p,{p:[ux+.46,Y,uz+.42],ry:-.95});X.contacto(ux+.46,Y,uz+.42,.34,.28,.9);
  const a=A1.punto('anular',.72,0),b=V(0,1.14,.48).applyMatrix4(p.root.matrixWorld);sg.visible=true;so.position.copy(a).lerp(b,.5);so.scale.set(1,a.distanceTo(b),1);so.quaternion.setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize());an.position.copy(a);
  X.foco=[0,1.2,0];X.camLibre([ux+.26,1.66,3.95],[ux+.26,1.28,0],{fov:30,mano:0,bl:0})},
 // 1 · la tapa enorme apunta a la cámara; el agujero es el protagonista
 ()=>{act('p',{emo:'sorpresa',mira:[.35,-.75],pose:{mi:[-.44,1.36,.34],md:[.46,1.42,.30],ded:[[.5,.5,.5,.4],[.6,.6,.6,.45]],cab:[.05,.1,-.06],pu:.6,ce:[1.7,.2,1.7,.2],bo:{abre:.8,redondo:1,risa:-.1,dientes:0}}})(1,.5,1,1);luz(0xffc46b,0xffffff,1,6);
  X.pon(t1,.06,1.13,.85,.66,.74,.15,-.70);X.pon(bo,.06,1.13,.85,.66,.74,.15,-.70);X.foco=[0,1.5,0];X.camLibre([0,1.62,3.9],[0,1.55,0],{fov:30,mano:0,bl:0})},
 // 2 · medio cuerpo: portada.py lo deshace en cubos
 ()=>{act('p',{emo:'sorpresa',mira:[.8,-.1],pose:{mi:[-.42,1.42,.42],md:[.5,1.42,.4],ded:[[0,0,0,.1],[0,0,0,.1]],mu:[[-.3,0,.2],[-.3,0,-.2]],cab:[.16,-.02,.05],pu:.7,ce:[1.6,.4,1.6,.4],bo:{abre:.6,risa:-.1,redondo:.3,ancho:1.1,dientes:1}}})(1,.5,1,1);luz(0x7df9ff,0xff7ad9,1,8);X.foco=[0,1.5,0];X.camLibre([-.1,1.62,3.95],[.02,1.57,0],{fov:30,mano:0,bl:0})},
 // 3 · a punto de comerse al muñequito aterrado
 ()=>{act('p',{emo:'felicidad',mira:[.5,-.45],pose:{md:[.33,1.16,.62],mi:[-.46,1.2,.42],ded:[[.1,.1,.1,.1],[.8,.8,.8,.5]],cab:[.12,-.08,.05],gr:.7,pu:1.2,ce:[1.2,-.3,1.2,-.3],bo:{abre:1,risa:1,ancho:1.25,redondo:0,dientes:.8,lengua:1}}})(1,.5,1,1);luz(0xfff0b0,0xffa0a0,1,6);
  X.pon(ni,.33,1.40,.78,.80,.05,-.35,-.28);X.pon(ro,0,.86,.55,.86,-.42,.3,0);X.foco=[0,1.5,0];X.camLibre([.05,1.66,3.9],[.05,1.52,0],{fov:30,mano:0,bl:0})},
 // 4 · el número lo aplasta
 ()=>{act('p',{emo:'dolor',mira:[0,.75],pose:{mi:[-.40,2.04,.2],md:[.40,2.04,.2],ded:[[.05,.05,.05,.1],[.05,.05,.05,.1]],mu:[[-1.2,0,0],[-1.2,0,0]],sudor:1.5,rubor:1,baja:.12,cab:[0,-.1,.04],bo:{abre:.6,risa:-.8,ancho:1.25,dientes:1}}})(1,.5,1,1);luz(0xff9a6b,0x8fb8ff,1,7);
  X.pon(num,0,2.08,.16,1,.04,0,-.05);X.foco=[0,1.6,0];X.camLibre([0,1.35,4.7],[0,1.66,0],{fov:30,mano:0,bl:0})},
 // 5 · caída libre vista desde arriba
 ()=>{act('p',{emo:'miedo',mira:[0,.25],pose:{mi:[-.72,1.75,.45],md:[.72,1.78,.42],ded:[[0,0,0,.05],[0,0,0,.05]],mu:[[-.5,0,.4],[-.5,0,-.4]],cab:[0,-.62,.08],gr:1,pu:.5,ce:[1.5,.8,1.5,.8],bo:{abre:1,risa:-.5,ancho:1.1,redondo:.85,dientes:.0,lengua:.8,asim:0},viento:0}})(1,.5,1,1);luz(0xffffff,0x9fe0ff,1.05,6);
  mover(p,{rz:.20,p:[.36,0,0]});X.S.children.forEach(o=>{if(o.userData.fondo)o.visible=false});X.foco=[0,1.5,0];X.camLibre([.1,4.35,2.65],[.03,1.40,.12],{fov:34,mano:0,bl:0})},
 // 6 · la ida y la vuelta: mismo viaje, dos caras
 ()=>{act('p',{emo:'tristeza',esc:.92,pos:{x:-.42,z:-.1,ry:.12},mira:[0,-.1],pose:{mi:[-.3,.8,.2],md:[.2,.8,.3],sudor:1.3,en:.55,cab:[.05,.14,.16],bo:{abre:.25,risa:-.8,ancho:1.05}}})(1,.5,1,1);act('q',{emo:'felicidad',esc:.92,pos:{x:.44,z:.05,ry:-.12},mira:[0,.05],pose:{md:[.42,1.9,.12],mi:[-.2,.95,.42],ded:[[.8,.8,.8,.5],[.95,.9,.95,.8]],cab:[-.05,-.08,-.12],bo:{abre:.7,risa:1,ancho:1.15}}})(1,.5,1,1);luz(0xffd48a,0x8fc4ff,1,6);
  X.pon(mal,-.62,.60,.35,.6,0,.2,.08);X.pon(mal2,.24,.60,.45,.6,0,-.2,-.05);X.foco=[0,1.5,0];X.camLibre([0,1.5,5.3],[0,1.36,0],{fov:30,mano:0,bl:0})},
 // 7 · burbujas gigantes: una revienta en su cara
 ()=>{act('p',{emo:'sorpresa',mira:[.35,-.75],pose:{mi:[-.50,1.30,.62],md:[.34,1.36,.62],ded:[[.2,.2,.2,.2],[.02,.95,.95,.7]],cab:[.06,.02,-.10],gr:.9,pu:.75,ce:[1.6,.3,1.6,.3],bo:{abre:.9,redondo:.6,risa:.2,ancho:1.1,dientes:.7}}})(1,.5,1,1);luz(0xeaff9a,0x9affea,1,6);
  HB.visible=true;HB.pon((a,b)=>[(a-.5)*2.35,.02+b*1.30+.04*sin(a*6),.70+.12*sin(b*3)-.35*(a-.5)**2],()=>1.2);X.foco=[0,1.5,0];X.camLibre([0,1.66,3.9],[0,1.50,0],{fov:30,mano:0,bl:0})},
 // 8 · oye su propio audio
 ()=>{act('p',{emo:'asco',mira:[.75,-.05],pose:{mi:[-.45,1.60,.16],md:[.62,1.12,.52],ded:[[.3,.3,.3,.2],[.8,.8,.8,.5]],mu:[[-.35,.7,.25],[0,0,0]],cab:[-.16,.02,-.12],gr:.9,pu:.6,ce:[1.3,1.0,1.7,.9],sudor:1.3,bo:{abre:.75,risa:-.9,ancho:1.25,dientes:1}}})(1,.5,1,1);luz(0xffc0e6,0x9fd8ff,1,6);
  CE.pinta(1.35,1.15,true);X.pon(CE,.46,1.36,.72,.86,-.04,-.38,-.14);X.foco=[0,1.5,0];X.camLibre([.06,1.66,3.9],[.06,1.52,0],{fov:30,mano:0,bl:0})}];
 return S}};arrancar(v);
