import {arrancar,V,suave,rebote,lim,PI,sin,cos,liso,mat} from './estudio2.js';import J from './helado_a.json';import SB from './helado_a.sb.json';
const v={T:J.T,dur:J.dur,palabras:J.palabras,hdri:['lobby','studio','lab','sunset','warehouse','dawn','night'],elenco:{},montar:X=>{const E=v.elenco,p=E.p=X.actor();E.v=X.actor('azul');E.c=X.actor('verde');const he=X.O.helado(),ct=X.cabezaTransparente(),va=X.vaso(),me=X.grupo();
 X.M(X.torno([[0,0],[.2,0],[.22,.04],[.05,.1],[.05,.9],[.26,.95],[.26,1.0],[0,1.0]]),liso('brillante',0xc83a5a),0,0,0,me);
 const mano=(rz=.12,rx=.08)=>p.toma(he,1,[-.02,0,.045],[rx,0,rz],1.05),ce=(l,mx=0,my=0)=>{const c=ct.cerebro;c.lentes.visible=l;c.ojos.forEach(o=>{o.visible=!l;o.p.position.set(mx*.03,my*.03,.042)});c.boca.rotation.z=PI;c.boca.position.y=-.09};
 const cab=(x,y,z,e,ry,g,n,t,l,mx,my)=>{X.pon(ct,x,y,z,e,0,ry,.02*sin(t*2));ce(l,mx,my);ct.pon(g,n,t)};
 const A={0:h=>{he.bocado(h>.42);if(h<1.55)mano(.14,-.05-.3*suave(h/.35))},2:(h,q,t)=>{cab(.42,1.62+.02*sin(t*2),-.3,.5,-.2,.12,.1,t,h>.7)},
 4:(h,q,t)=>{X.O&&E.v.toma(va,1,[-.05,.02,.05],[-.12-.25*suave((h-1.15)/.35),0,0],1)},5:(h,q,t)=>cab(.32,2.15,-.7,.62,-.3,.2,.3,t,false,-.5,-.4),
 6:(h,q,t)=>{const g=h<1.62?.12:lim(rebote((h-1.62)/.3));cab(0,1.86,0,.98,.25,g,.5,t,false,-.6,-.3)},7:(h,q,t)=>cab(0,1.95,0,1.02,.1,.95+.05*sin(t*12),.8,t,false,.3*sin(t*7),0),
 8:(h,q,t)=>{const a=h>1.9;cab(a?.012*sin(t*50):0,1.86,0,.98,-.1,.8,a?1:.3,t,false,.6*sin(t*(a?13:3)),0);if(a){X.punto.color.set(0xff3018);X.punto.intensity=26*(.5+.5*sin(t*16));X.punto.position.set(0,2.6,1.8);X.post.calor=.5+.4*sin(t*16)}},
 12:()=>{he.bocado(false);mano()}};
 return SB.planos.map((P,i)=>X.dirige(P,{anima:A[i]}))}};arrancar(v);
