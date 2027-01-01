// Reto del dedo anular · versión 2 (mano anatómica, falanges con longitud constante, cámara que explica el gesto, ayudante cómico)
import {arrancar,V,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import {mano} from './mano.js';import {mesa} from './mesa.js';import J from './prueba.json';import SB from './prueba.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['apartment','lobby','studio','lab','sunset','warehouse','dawn','night'],elenco:{},montar:X=>{const p=v.elenco.p=X.actor(),A1=mano(X),A2=mano(X,{interna:true}),me=mesa(X,{d:4.6}),Y=.86,F=['indice','medio','anular','menique'],DOB=[1.22,1.78,.95],tv=V(0,0,0);
 const nu=['3','2','1'].map(s=>X.texto(s,0xffca3a,.5)),so=X.M(new X.THREE.CylinderGeometry(.03,.03,1,14),mat('tela','#f1d9a0',{rep:[2,14],bump:3}),0,0,0,X.grupo()),sg=so.parent;
 // coloca la mano: f = cuánto está doblado el medio; sube = {dedo:0..1}; tira = esfuerzo del anular
 const pon=(m,o)=>{const{ry=PI,x=0,z=-.55,f=1,sube={},tira=0,t=0,caras={},plano=0}=o;const alto=.46-.2*plano;X.pon(m,x,Y+alto,z,1,-.06,ry,0);m.updateMatrixWorld(true);m.dedo('medio',...DOB);let b=9;for(const s of[.36,.44,.5,.6,.7])b=Math.min(b,m.punto('medio',s,.105,tv).y);const h1=alto-(b-Y)+.012;m.position.y=Y+alto+(h1-alto)*suave(f);
  for(const n of F){const l={indice:-.05,medio:0,anular:.02,menique:.1}[n];const a=m.apoya(n,Y,.40-.26*plano,.24-.14*plano,l);if(n==='medio'&&f>0){const q=suave(f);m.dedo(n,a+(DOB[0]-a)*q,.4+(DOB[1]-.4)*q,.24+(DOB[2]-.24)*q,l*(1-q))}else if(sube[n])m.dedo(n,a-.78*sube[n],.4-.3*sube[n],.24-.16*sube[n],l);if(n==='anular'&&tira)m.dedo(n,a-.035*tira+.012*tira*sin(t*51),.4-.05*tira+.02*tira*sin(t*43),.24,l+.01*tira*sin(t*37))}
  m.dedo('pulgar',.25+.03*sin(t*1.7),.3,0,0);[...F,'pulgar'].forEach(n=>m.cara(n,!!caras[n],{...(caras[n]||{}),inv:ry>1}));m.actualiza();m.updateMatrixWorld(true);[...F].forEach(n=>{if(n!=='medio'&&!sube[n]){m.punta(n,tv);X.contacto(tv.x,Y,tv.z,.3,.26,.9)}});X.contacto(x,Y,z+.35*(ry?1:-1),1.3,1.2,.55)};
 const mini=(x,z,ry=0,dy=0)=>{const r=p.root;const e=r.scale.x;r.position.x+=x;r.position.z+=z;r.position.y+=Y+dy;r.rotation.y+=ry;r.updateMatrixWorld(true);X.contacto(x,Y,z,.62*e*1.3,.5*e*1.3,.9)};
 const esc=(o={})=>{X.pon(me,0,Y,.2);me.coloca({libros:[-1.45,-1.5,.3],lapices:[-1.3,-.9,0,.95],planta:[1.45,-1.55,0,1.15],taza:[1.25,-.75,-.5,1],...o})};
 const pal=(i,s)=>{const q=J.T[i][0],w=J.palabras.find(z=>z[1]>=q-.05&&z[0].toLowerCase().includes(s));return w?w[1]-q:0},par=t=>t%2.7<.12?.1:1;
 const oscuro=()=>{me.coloca({});X.pon(me,0,Y,.2)};
 const cuenta=(h,t0,d,x,y,z)=>nu.forEach((q,i)=>{const u=h-(i*.8+t0);if(u>=0&&u<.78)X.pon(q,x,y,z,X.pop(u,0,.2)*(u>.6?1-(u-.6)/.18:1),0,.2*sin(u*6))});
 const s2=pal(2,'dobla'),s8=pal(13,'propio');
 const A={
 0:(h,q,t)=>{esc();const e=X.pop(h,.12,.3);pon(A1,{f:0,x:-.22,t,caras:{anular:{mx:.9*sin(t*7)*(h>.9),mz:-.2,feliz:-1,ab:.62,esc:e}}});mini(.13,.95,-.6)},
 1:(h,q,t)=>{esc({libros:[-1.05,-1.35,.3,.9],planta:[1.05,-1.6,0,1],taza:[.86,-.55,-.5,.85],lapices:[-.98,-.35,.4,.8]});const b=1-suave(h/.28);pon(A1,{ry:0,z:.35,f:0,plano:1,t});A1.position.y+=.5*b},
 2:(h,q,t)=>{esc();pon(A1,{f:suave((h-s2-.35)/.75),x:-.1,t});;},
 3:(h,q,t)=>{esc();pon(A1,{f:1,t});},
 4:(h,q,t)=>{esc();const s=rebote(lim((h-.42)/.32));pon(A1,{f:1,x:-.1,sube:{indice:s},t});mini(-.03,.95,.1)},
 5:(h,q,t)=>{esc();const s=rebote(lim((h-.55)/.3));pon(A1,{f:1,x:.2,sube:{menique:s*.95},t});mini(-.12,.9,.25)},
 6:(h,q,t)=>{esc();const w=lim((h-.95)/.2);pon(A1,{f:1,tira:w,t,caras:{anular:{mx:.2*sin(t*14)*w,mz:.7*w,feliz:-1,ab:1-.55*w}}})},
 7:(h,q,t)=>{esc();const w=.7+.3*sin(t*9);pon(A1,{f:1,x:.0,tira:w,t,caras:{anular:{mz:.7,feliz:-1,ab:.4}}});const u=A1.punta('anular',tv,.0);const ux=u.x,uz=u.z,uy=u.y;mini(ux-.52,uz+.12,1.05,.02*Math.abs(sin(t*9)));
   // cuerda del dedo a las manos del ayudante
   const a=A1.punto('anular',.72,.0),b=V(0,1.3,.46).applyMatrix4(p.root.matrixWorld);sg.visible=true;so.position.copy(a).lerp(b,.5);so.scale.set(1,a.distanceTo(b),1);so.quaternion.setFromUnitVectors(V(0,1,0),b.sub(a).normalize());cuenta(h,0,.8,.27,1.74,0)},
 8:(h,q,t)=>{esc({libros:[-1.05,-1.35,.3,.9],planta:[1.05,-1.6,0,1],taza:[.86,-.55,-.5,.85],lapices:[-.98,-.35,.4,.8]});pon(A1,{ry:0,z:.4,f:1,tira:1.4,t,caras:{anular:{mz:.6,mx:.3*sin(t*20),feliz:-1,ab:.35}}})},
 10:(h,q,t)=>{oscuro();const k=h>.9?1:0;pon(A2,{f:1,x:-.05,t});A2.IN.ver={bandas:k,propios:0,tension:k*(.5+.5*Math.exp(-(h-.9)*2))};A2.IN.actualiza();A2.fuerza('anular',t,1,1);X.punto.color.set(h>.9?0xffb09a:0xffe6cc);X.punto.intensity=h>.9?1.8+3*Math.exp(-(h-.9)*3):1.8;X.punto.position.set(.2,2.0,.4)},
 11:(h,q,t)=>{oscuro();pon(A2,{ry:0,f:1,x:0,z:.42,t});A2.IN.ver={bandas:1,propios:0,tension:.5+.5*sin(t*6)};A2.IN.actualiza();X.camLibre([-.75+.9*suave(q),2.75-.1*q,1.55-.5*q],[.02,1.40,.36],{fov:25,bl:.8});X.punto.color.set(0xffe0c8);X.punto.intensity=1.6+.5*sin(t*6);X.punto.position.set(-.3,2.4,.6)},
 12:(h,q,t)=>{oscuro();const w=lim((h-1.0)/.3);pon(A2,{f:1,x:-.05,tira:w,t,caras:{anular:{mz:.6,feliz:-1,ab:.5,esc:.9}}});A2.IN.ver={bandas:1,propios:0,tension:w};A2.IN.actualiza();A2.fuerza('anular',t,1,1,0,7);A2.fuerza('medio',t,1,-1,7,7);X.punto.color.set(0xffe0c8);X.punto.intensity=2;X.punto.position.set(-1.0,1.8,.8)},
 13:(h,q,t)=>{oscuro();const w=k=>.55*rebote(lim((h-k)/.3))*(.8+.2*sin(t*7));const pr=suave((h-s8+.7)/.5);pon(A2,{ry:0,z:.42,f:1,sube:{indice:w(.3),menique:w(.8)},t,caras:{indice:{feliz:1,ab:par(t),esc:.8},menique:{feliz:1,ab:par(t+.4),esc:.8},anular:{feliz:-1,mx:sin(t*2),ab:.5,esc:.8}}});A2.IN.ver={bandas:1,propios:pr,tension:.4};A2.IN.actualiza();if(pr>.5){A2.fuerza('propioIndice',t,1,1,0,7);A2.fuerza('propioMenique',t,1,1,7,7)}X.punto.color.set(0xa0ffe0);X.punto.intensity=2.6;X.punto.position.set(0,2.3,.2)},
 14:(h,q,t)=>{esc();pon(A1,{f:1,x:-.22,tira:.5*(h>1.6),t,caras:{anular:{mx:.95,mz:-.3,feliz:-1,ab:h>1.6?.55:par(t)}}});mini(.15,.95,-.35)}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i],pose:i===7?{p:h=>{const w=.03*sin(h*22);return{mi:[-.05,1.36+w,.5],md:[.05,1.24+w,.42],ded:[[.85,.85,.85,.6],[.85,.85,.85,.6]],incl:-.12+w}}}:undefined}))}};arrancar(v);
