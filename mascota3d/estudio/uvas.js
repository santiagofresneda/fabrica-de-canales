import {arrancar,V,clave,suave,rebote,lim,PI,sin,cos} from './estudio.js';import T from './uvas.json';
arrancar({T:T.T,dur:T.dur,montar:X=>{
const m=X.actor(),a=X.actor('azul'),b=X.actor('mostaza');
const uv=[0,1,2,3].map(()=>X.uvas()),bo=[0,1,2,3].map(()=>X.bolsa()),po=X.polilla(),sol=X.sol(),ce=X.cesta(),c2=X.cesta(),c3=X.cesta(),am=X.grupo(),rl=X.reloj();
const parra=[0,1].map(()=>{const g=X.grupo();X.M(X.torno([[.045,0],[.035,1.2],[.03,2.35],[0,2.36]],16),X.madera,0,0,0,g);X.M(X.torno([[.03,0],[.026,2.6]],12),X.madera,0,2.28,0,g).rotation.z=-PI/2;for(let i=0;i<13;i++){const h=X.M(X.bola(1,14),X.phys([0x3f8a2c,0x57a336,0x2f7424][i%3],{roughness:.6}),.1+i*.19,2.31+(i%3)*.05,.03*(i%2),g);h.scale.set(.14,.03,.1);h.rotation.set(.5*(i%2?1:-1),i,.5*((i%3)-1))}return g});
const est=X.texto('?',0xffa800,.42),est2=X.texto('?',0xffa800,.32);
const A20=X.texto('1920',0xffa800,.44),br=X.halo(0xffe08a);
const hoja=()=>(bo[0].mat.opacity=1,X.pon(parra[0],-1.15,0,-.15));
return[
 // 1. le pone la bolsa al racimo
 (h,p,t)=>{X.fondo('vinedo','dia');hoja();const q=clave(h,[[.15,0],[1.0,1]]);X.pon(uv[0],.5,2.18,.1,1.0);const by=clave(h,[[.0,1.28],[.35,1.3],[1.15,2.13]]);X.pon(bo[0],.5,by,.1,1.1,0,h*.3,0);
  m.act({x:-.22,ry:.32,mi:[.30,clave(h,[[0,1.0],[.35,1.02],[1.15,1.72]]),.33],md:[.62,clave(h,[[0,1.0],[.35,1.02],[1.15,1.72]]),.12],dedos:[.7,.7],cabG:[.3,-.28*q-.05,.0],mira:[.5,.35],boca:{abre:h>1.3?.45*suave((h-1.3)*4):0,ancho:.9,risa:1},est:clave(h,[[1.1,1],[1.2,.96],[1.5,1.02,'b'],[1.8,1]]),parp:X.parp(t),cola:.15*sin(t*2)},'paja');
  X.cam([-.2+.2*p,1.45,6.0-.7*suave(p)],[.1,1.45,0])},
 // 2. hilera de racimos vestidos
 (h,p,t)=>{X.fondo('vinedo','dia');X.pon(parra[0],-1.5,0,-.45);X.pon(parra[1],.4,0,-.45);[0,1,2,3].forEach(i=>{const k=X.pop(h,.12+i*.38,.3);X.pon(uv[i],-1.0+i*.66,2.2,-.1,.9*(k<.5?1:0)||.0001);if(k>0)X.pon(bo[i],-1.0+i*.66,2.18,-.1,1.05*k,0,i,.12*sin(h*5+i)*Math.exp(-h))});
  const x=-.95+1.45*suave(p*1.05);m.act({x,z:.45,ry:1.05,paso:x+3,cola:.6,cabG:[-.55,-.12,0],mira:[-.2,.4],boca:X.habla(t,{risa:.9}),md:[.35,1.35,.35],dedos:[.4,.1]},'paja');X.foco=[x*.6,1.3,0];
  X.cam([-.2+.4*p,1.5,7.0],[-.12+.24*p,1.42,0])},
 // 3. vecinos incrédulos
 (h,p,t)=>{X.fondo('vinedo','dia');const q=X.pop(h,.1,.35);a.act({x:-.5,ry:.35,md:[.36,1.18,.42],dedos:[.35,.9],indice:[0,1],cabG:[.25,0,.1*sin(t*3)],mira:[.7,0],ceja:[.9,.2],boca:{abre:.25+.25*Math.abs(sin(t*11)),ancho:.7,risa:-.2},est:.9+.1*q},'paja');
  b.act({x:.5,z:-.25,ry:-.3,mi:[-.24,1.62,.38],md:[.24,1.62,.38],dedos:[.2,.2],cabG:[-.2,0,-.12],mira:[-.6,.1],grande:.8,ceja:[1.2,.4],boca:{abre:0,ancho:.6,risa:-.9},est:.9+.1*q,parp:X.parp(t,1)},'paja');
  X.pon(est,-.5,2.55+.04*sin(t*4),.0,X.pop(h,.55),0,.4*sin(t*3));X.pon(est2,.52,2.5+.04*cos(t*4),-.1,X.pop(h,.8),0,-.4*sin(t*3));X.cam([0,1.5,7.0-.4*p],[0,1.5,0])},
 // 4. la polilla
 (h,p,t)=>{X.fondo('vinedo','dia');const e=suave(h/1.0);const px=clave(h,[[0,1.9],[.9,.35],[2.4,.28],[3.4,.2]]),py=2.3+.08*sin(t*7)-.25*suave((h-1.8)/1.2);X.pon(po,px+.12,py+.55,-.1,1.15,.15,-.35,.12*sin(t*6));po.vuela(t);
  hoja();X.pon(uv[0],-.75,2.18,-.2,.9);
  m.act({x:-.1,z:-.2,ry:.1,mi:[-.42,1.5,.25],md:[.42,1.3,.3],dedos:[.0,.0],lado:-.08*e,incl:-.18*e,cabG:[.2,-.28,-.05],mira:[.4,.7],grande:e,ceja:[1.3,.7],boca:{abre:.75*e,ancho:.8,risa:-.35},cola:-.5*e},'paja');
  X.cam([-.35,1.15,6.6-.5*p],[.1,1.75,0],{sac:.006})},
 // 5. año y lugar: habla a cámara
 (h,p,t)=>{X.fondo('vinedo','dia');const q=X.pop(h,.1,.35);X.pon(am,0,0,0);X.pon(A20,0,2.62+.02*sin(t*3),-.1,q,0,.12*sin(t*2));m.act({ry:-.05,md:[.45,clave(h,[[.1,.7],[.4,1.25,'b']]),.4],mi:[-.45,clave(h,[[.1,.7],[.4,1.25,'b']]),.4],dedos:[.05,.05],boca:X.habla(t,{risa:.7}),ceja:[.4+.6*X.nivel(t),0],cabG:[.08*sin(t*2.2),0,.06*sin(t*1.7)],parp:X.parp(t)},'paja');
  X.cam([.25-.3*p,1.5,5.7-.3*p],[0,1.62,0])},
 // 6. la bolsa la rebota
 (h,p,t)=>{X.fondo('vinedo','dia');hoja();const g=h>.75?Math.exp(-(h-.75)*4)*sin((h-.75)*24)*.3:0;X.pon(bo[0],.12,2.2,0,1.25,0,.4,g);const g2=h>1.75?Math.exp(-(h-1.75)*4)*sin((h-1.75)*24)*.3:0;bo[0].rotation.z+=g2;
  const x=clave(h,[[0,1.6],[.75,.55],[1.15,.95],[1.35,.95],[1.75,.53],[2.1,.85],[2.7,.9]]);X.pon(po,x,1.62+.05*sin(t*9)+(h>1.8?-.15*suave((h-1.8)*2):0),.15,.85,0,-.75,(h>1.8?.6*sin(h*9):.1));po.vuela(t);for(const k of[.75,1.75])X.nube((h-k)/.45,V(.42,1.75,.3),{esc:.35,color:0xe8d2a8,op:.9});
  m.act({x:-.62,z:-.2,ry:.45,mi:[-.46,1.62,.2],md:[.42,1.4,.3],dedos:[1,1],cabG:[.1,-.1,.05],mira:[.5,.2],boca:{abre:.6,ancho:1.1,risa:1},ceja:[.7,0],est:1+.03*Math.abs(sin(h*9)),entre:.15},'paja');
  X.cam([.15,1.5,6.7-.3*p],[.02,1.6,0],{sac:h>.75&&h<.95||h>1.75&&h<1.95?.02:0})},
 // 7. algo raro pasa: mira la bolsa
 (h,p,t)=>{X.fondo('vinedo','dia');hoja();const v=.08*sin(t*13)*lim(h);X.pon(bo[0],.5,2.18,.05,1.15,0,.2,v);m.act({x:-.22,ry:.42,mi:null,md:[.35,1.45,.4],dedos:[.35,.7],indice:[0,1],cabG:[.28,-.02,.12],incl:.12*suave(h*2),mira:[.75,.1],entre:.22,ceja:[.5,.55],boca:X.habla(t,{risa:0,ancho:.7})},'paja');X.vapor(t,V(.5,1.8,.2),{n:7,esc:.6,color:0xffe9a0,op:.5});
  X.cam([.1,1.6,5.3-.5*suave(p)],[.12,1.62,0])},
 // 8. sin sol directo: maduran lento
 (h,p,t)=>{X.fondo('vinedo','dia');X.pon(sol,-.55,3.0+.03*sin(t*3),-.8,.8*X.pop(h,.05,.4),0,.25,0);sol.ray.rotation.z=t*.5;X.pon(parra[0],-.1,0,-.15);
  bo[0].mat.opacity=1-.62*suave(h*1.6);X.pon(bo[0],.5,2.24,.05,1.35,0,.3,.04*sin(t*2));const s=.42+.5*lim((h-.4)/2.9);X.pon(uv[0],.5,2.1,.05,s*1.2);uv[0].mat.color.setRGB(.12+.12*s,.42,.03);
  X.pon(rl,.5,1.12,.25,1.35,0,-.1);rl.h.rotation.z=-h*.5;rl.mi.rotation.z=-h*6;
  m.act({x:-.4,z:-.1,ry:.35,md:[.42,1.32,.35],dedos:[.35,.35],indice:[0,1],cabG:[.2,-.08,.05],mira:[.6,.15],boca:X.habla(t),parp:X.parp(t),entre:.25,est:1+.015*sin(t*3)},'paja');X.foco=[0,1.6,0];
  X.cam([.1,1.6,6.9-.3*p],[0,1.75,0])},
 // 9. otoño, vecinos sin uvas
 (h,p,t)=>{X.fondo('otono','frio');hojas(t);for(const[c,k,x,g]of[[a,c2,-.5,.2],[b,c3,.5,-.2]]){c.act({x,ry:g,mi:[-.2,.95,.36],md:[.2,.95,.36],dedos:[.7,.7],cabG:[g,.28,x*.15],mira:[0,-.7],ceja:[.5,1.0],boca:{abre:0,ancho:.7,risa:-1},entre:.3,est:.98},'paja');k.fruta.visible=false;X.pon(k,x+g*.35,.82,.42,.72)}X.cam([0,1.55,6.9-.4*p],[0,1.4,0])},
 // 10. ¡las suyas siguen frescas!
 (h,p,t)=>{X.fondo('otono','frio');hojas(t);bo[0].mat.opacity=1;const q=clave(h,[[.0,0],[.45,1]]);X.pon(uv[0],.5,1.95,.25,1.05,0,h*.8);uv[0].mat.color.set(0x86b82a);X.pon(bo[0],.5,2.02+q*1.6,.25,1.2,0,h,.5*q);X.pon(br,.5,1.7,-.1,2.2*lim(h*2)*(1+.05*sin(t*6)));br.material.opacity=.42;br.material.rotation=t*.3;
  m.act({x:-.28,ry:.3,mi:[-.45,1.5,.3],md:[.5,1.22,.35],dedos:[.05,.1],cabG:[.28,-.03,.06],mira:[.6,.05],grande:1-suave((h-1)*2),ceja:[1.1,0],boca:{abre:.75*lim(h*3),ancho:1.05,risa:1},est:clave(h,[[.2,1],[.3,.96],[.55,1.04,'b'],[.9,1]])},'paja');X.cam([.05,1.5,5.6-.4*p],[.06,1.55,0])},
 // 11. diciembre: con la cesta llena por la plaza
 (h,p,t)=>{X.fondo('plaza','noche');X.cae(t,{n:260,tam:.055});const x=-1.0+1.15*p;ce.fruta.visible=true;m.act({x,ry:.75,paso:x+4,cola:.7,mi:[-.2,1.0,.42],md:[.2,1.0,.42],dedos:[.7,.7],cabG:[-.45,-.03,.05*sin(x*9)],mira:[-.3,0],boca:X.habla(t,{risa:1}),parp:X.parp(t)});const g=V(0,.86,.5).applyAxisAngle(V(0,1,0),.75);X.pon(ce,x+g.x,.88+.02*sin(x*19),g.z,.95);X.foco=[x,1.1,0];X.cam([-.4+.3*p,1.35,5.6],[-.35+.4*p,1.35,0])},
 // 12. remate
 (h,p,t)=>{X.fondo('plaza','noche');X.confeti(t);X.fuegos(t,[[29.5,-.8,3.6,-3,0xffc04a],[30.3,.9,3.9,-3.5,0x58b0ff],[31.1,-.3,4.1,-3.2,0xff5a8a]]);const c=clave(h,[[.3,0],[.6,1,'b'],[2.4,1]]);X.pon(uv[1],.44,1.5+.0*c,.42,.95,0,.3*sin(t*2),.1*sin(t*4));
  m.act({x:-.08,md:[.5,1.6,.38],mi:[-.45,.9+.5*c,.35],dedos:[.05,.85],cabG:[.08*sin(t*3),-.04,.08*sin(t*2)],boca:X.habla(t,{risa:1}),ceja:[.5+.5*X.nivel(t),0],parp:X.parp(t),est:1+.02*sin(t*8)});X.cam([.1,1.5,5.2-.4*p],[.06,1.5,0])},
 // 13. vuelve al principio
 (h,p,t)=>{X.fondo('vinedo','dia');hoja();X.pon(uv[0],.5,2.18,.1,1.0);m.act({x:-.2,ry:.2,mi:[-.3,.8,.2],md:[.34,1.22,.42],dedos:[.35,.7],cabG:[clave(h,[[.5,-.1],[1.0,.35]]),-.12*suave(h),.05],mira:[clave(h,[[.5,0],[.9,.7]]),.3],boca:X.habla(t,{risa:.8}),entre:.1,ceja:[.6,0]},'paja');m.toma(bo[0],1,[0,-.02,.05],[0,h*.4,0],.8);X.cam([-.2,1.45,6.2-.2*p],[.1,1.45,0])}
];
function hojas(t){X.cae(t,{n:60,color:[.95,.45,.1],tam:.09,vel:.35})}
}});
