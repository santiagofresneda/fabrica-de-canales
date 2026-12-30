// Cerebro congelado · versión renovada (Studio 2.0). El storyboard manda: aquí solo está lo propio de los objetos.
import {arrancar,V,suave,rebote,lim,PI,sin,cos,liso,mat,hielo,luzM} from './estudio2.js';import J from './helado_b.json';import SB from './helado_b.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['apartment','lobby','studio','lab','sunset','warehouse','dawn'],elenco:{},montar:X=>{const p=v.elenco.p=X.actor(),he=X.O.helado(),ct=X.cabezaTransparente(),tr=X.O.trozo(),mh=hielo(.8);
 const cr=X.grupo(),L=[...Array(40)].map((_,i)=>{const a=i*2.4,r=1.25*Math.sqrt(i/40),m=X.M(new X.THREE.OctahedronGeometry(.05+.05*((i*7)%5)/5),mh,cos(a)*r,0,sin(a)*r*.9,cr);m.scale.y=1.8;return[m,r]});
 const mano=(e=1.05,rz=.1,rx=.12)=>{p.toma(he,1,[-.02,.0,.045],[rx,0,rz],e)};
 const cer=(lentes,mx,my)=>{const c=ct.cerebro;c.lentes.visible=lentes;c.ojos.forEach(o=>{o.visible=!lentes;o.p.position.set(mx*.03,my*.03,.042)});c.mat.color.setRGB(.9,.33,.42);c.boca.rotation.z=PI;c.boca.position.y=-.09};
 const A={
  0:(h,q,t)=>{he.bocado(false);X.pon(he,0,1.02,0,1.45,.02,-.4+.7*q,.03*sin(t*2));X.foco=[0,1.3,0];X.contacto(0,.985,-.2,.01,.01,0)},
  1:()=>{he.bocado(false);mano()},2:(h)=>{he.bocado(h>.42);mano(1.05,.14,-.05-.3*suave(h/.35))},3:()=>{he.bocado(true);mano()},
  5:(h,q,t)=>{X.pon(ct,0,1.86,0,.98,0,.12*sin(t*1.3),.02*sin(t*2));const k=X.pop(h,.85,.35);cer(h>.85,0,0);ct.cerebro.lentes.scale.setScalar(Math.max(.01,k));ct.cerebro.position.y=.36+.02*sin(t*3);ct.pon(.15,.05,t)},
  6:(h,q,t)=>{const k=suave((h-.35)/.4),y=1.05+1.28*k;X.pon(tr,.0,y,.15,1.9+.2*sin(t*6)*k,t*.6,t,0);const f=lim((h-.72)/.6);if(f>0){cr.visible=true;cr.position.set(0,2.92,-.35);cr.rotation.x=PI;L.forEach(([m,r])=>{const e=lim(f*2.2-r);m.position.y=.32*r*r;m.scale.set(e,1.8*e,e)});X.punto.color.set(0x7cc8ff);X.punto.intensity=7*f*(.8+.2*sin(t*20));X.punto.position.set(0,2.3,.9);X.post.frio=.35*f}},
  7:(h,q,t)=>{X.pon(ct,0,1.86,0,.98,0,.25,0);cer(false,-.7,-.4);const g=h<1.05?.12:lim(rebote((h-1.05)/.3));ct.pon(g,lim(h*1.6),t);if(h>1.05){ct.cerebro.ojos.forEach(o=>o.scale.setScalar(1.22));X.punto.color.set(0xff5a30);X.punto.intensity=14*(.7+.3*sin(t*9));X.punto.position.set(-.9,2.2,1.4)}else ct.cerebro.ojos.forEach(o=>o.scale.setScalar(1))},
  8:(h,q,t)=>{X.pon(ct,.42,2.2,-.5,.33,0,-.2,0);cer(false,-.6,0);const g=h>1.5?.75+.25*sin(t*9):.2;ct.pon(g,.7,t)},
  9:()=>{},10:()=>{},11:(h)=>{he.bocado(h<99);mano(1.05,.12,h>1.4?-.3:.08)}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i]}))}};arrancar(v);
