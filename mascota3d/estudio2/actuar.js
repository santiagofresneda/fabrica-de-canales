// Studio 2.0 · Actuación: emociones, acciones, mirada, visemas y transiciones con resorte. Todo es función pura del tiempo:
// cada fotograma se calcula igual sin importar el trozo o el proceso que lo renderice.
import {lim,suave,rebote,clave} from '../mascota.js';
const {sin,cos,PI,max,min,abs,exp,floor}=Math;
const pr=n=>{const x=sin(n*127.1+311.7)*43758.5453;return x-floor(x)};            // azar reproducible
export const vago=(t,k=0)=>(sin(t*.93+k)+sin(t*1.71+k*2.3)*.6+sin(t*2.9+k*4.1)*.3)/1.9; // vaivén no periódico
// emociones: en=párpado, gr=ojos abiertos, pu=pupila, ce=[altoI,anguloI,altoD,anguloD], bo=boca, cab=[giro,cabeceo,ladeo], es=estirar, in=inclinar, resp=[ritmo,amplitud]
export const EMO={
 neutral:{en:.06,gr:0,pu:1,ce:[.1,0,.1,0],bo:{risa:.35},resp:[1,1]},
 curiosidad:{en:0,gr:.25,pu:1.15,ce:[.9,-.1,.35,.15],bo:{risa:.3,asim:.2,ancho:.85},cab:[0,.02,.13],in:.09,resp:[1.1,1]},
 felicidad:{en:.2,gr:.05,pu:1.15,ce:[.65,-.2,.65,-.2],bo:{risa:1,ancho:1.15,abre:.12},es:1.02,resp:[1.3,1.2]},
 sorpresa:{en:0,gr:1,pu:.72,ce:[1.5,.1,1.5,.1],bo:{abre:.62,redondo:.9,risa:0,ancho:.9},cab:[0,-.08,0],es:1.05,in:-.08,resp:[.4,.5]},
 miedo:{en:0,gr:.9,pu:.5,ce:[1.15,.85,1.15,.85],bo:{abre:.22,risa:-.6,ancho:1.1,dientes:1},cab:[0,.05,0],es:.95,in:-.1,sudor:1,tiembla:.6,resp:[2.6,1.3]},
 confusion:{en:.14,gr:.1,pu:.95,ce:[1.1,.1,-.35,-.35],bo:{risa:-.15,asim:.55,ancho:.8},cab:[.06,0,-.2],resp:[.9,1]},
 enojo:{en:.28,gr:0,pu:.8,ce:[-.55,-.95,-.55,-.95],bo:{risa:-.75,ancho:.95},cab:[0,.1,0],in:.08,resp:[2,1.5]},
 verguenza:{en:.35,gr:0,pu:1,ce:[.5,.75,.5,.75],bo:{risa:.25,asim:-.45,ancho:.8},cab:[-.16,.16,.06],es:.95,rubor:1,resp:[1,.7]},
 tristeza:{en:.38,gr:0,pu:1.2,ce:[.35,1,.35,1],bo:{risa:-.8,ancho:.8},cab:[0,.2,.06],es:.95,in:.06,resp:[.6,.8]},
 dolor:{en:.8,gr:0,pu:.8,ce:[-.35,.75,-.35,.75],bo:{abre:.4,risa:-.85,ancho:1.15,dientes:1,lengua:.2},cab:[0,.12,.05],es:.94,tiembla:.35,resp:[2.4,1.2]},
 asco:{en:.5,gr:0,pu:.8,ce:[-.2,-.4,.35,.4],bo:{abre:.25,risa:-.7,asim:.6,lengua:1},cab:[.1,-.08,-.12],in:-.09,resp:[1,1]},
 alivio:{en:.72,gr:0,pu:1.1,ce:[.75,.35,.75,.35],bo:{risa:.75,ancho:.95},cab:[0,-.07,.05],es:.98,resp:[.6,2]},
 orgullo:{en:.42,gr:0,pu:1,ce:[.6,-.3,.6,-.3],bo:{risa:.9,asim:.3},cab:[0,-.14,.04],es:1.04,in:-.07,resp:[.8,1.4]},
 concentracion:{en:.36,gr:0,pu:.85,ce:[-.4,-.5,-.4,-.5],bo:{risa:-.05,ancho:.6,asim:.3},cab:[0,.08,0],in:.1,resp:[.7,.8]},
 picardia:{en:.4,gr:0,pu:1.05,ce:[-.1,-.35,1.1,.05],bo:{risa:.95,asim:.75,ancho:.95},cab:[.08,.05,.1],resp:[1,1]},
 descubrimiento:{en:0,gr:.8,pu:1.35,ce:[1.35,-.15,1.35,-.15],bo:{abre:.42,risa:1,ancho:1.1},cab:[0,-.06,0],es:1.05,resp:[1.4,1.2]},
 incredulidad:{en:.5,gr:0,pu:.9,ce:[.05,-.1,1.25,.1],bo:{risa:-.25,asim:-.35,ancho:.75},cab:[-.05,.02,-.08],resp:[.8,1]}};
const CE=[-.27,.65,.06],CD=[.27,.65,.06],mz=(a,b,k)=>Array.isArray(a)?a.map((v,i)=>mz(v,b[i]??v,k)):a+(b-a)*k;
const mezcla=(a,b,k)=>{if(k<=0)return a;const r={...a};for(const n in b){if(b[n]==null)continue;if(n==='bo'){r.bo={...a.bo};for(const m in b.bo)r.bo[m]=mz(a.bo[m]??0,b.bo[m],k)}else r[n]=a[n]===undefined?b[n]:mz(a[n],b[n],k)}return r};
const base=()=>({x:0,y:0,z:0,ry:0,baja:0,incl:0,lado:0,giro:0,est:1,paso:0,pasoAmp:0,mi:[...CE],md:[...CD],ded:[[.4,.38,.42,.35],[.42,.38,.4,.35]],mu:[[0,0,0],[0,0,0]],cab:[0,0,0],mira:[0,0],en:.06,gr:0,pu:1,ce:[.1,0,.1,0],bo:{abre:0,ancho:1,risa:.35,redondo:0,asim:0,dientes:.5,lengua:.5},rubor:0,frio:0,hollin:0,sudor:0,tiembla:0,gafas:0,viento:0,resp:[1,1]});
const ABR=[0,0,0,.15],PUN=[.95,.9,.95,.8],IND=(d)=>d?[.02,.95,.95,.7]:[.95,.95,.02,.7];
// acciones: (h desde que empieza, k intensidad 0–1.5, o opciones) → cambios de pose
export const ACC={
 caminar:(h,k,o)=>{const v=(o.v??.85),d=h*v,s=o.dir??1,b=sin(d/.62*PI*2)*.2*k;return{x:(o.x0??0)+d*s,ry:o.ry??(s>0?1.15:-1.15),paso:d,pasoAmp:k,lado:.03*sin(d/.62*PI*2),mi:[-.25,.7,.06+b],md:[.25,.7,.06-b],incl:.04}},
 caminarHacia:(h,k,o)=>{const v=o.v??.8,d=min(h*v,o.dist??9);return{z:(o.z0??-1)+d,paso:d,pasoAmp:h*v<(o.dist??9)?k:0,ry:0,mi:[-.25,.7,.06+.18*sin(d*10)],md:[.25,.7,.06-.18*sin(d*10)]}},
 correr:(h,k,o)=>{const v=o.v??1.9,d=h*v,s=o.dir??1,b=sin(d/.8*PI*2)*.32;return{x:(o.x0??0)+d*s,ry:s*1.25,paso:d*.78,pasoAmp:1.7*k,incl:.24,y:.05*abs(sin(d/.8*PI*2)),mi:[-.2,1.02,.18+b],md:[.2,1.02,.18-b],ded:[PUN,PUN],viento:.5}},
 saltar:(h,k,o)=>{const a=.22,u=(h-a)/.5;return h<a?{baja:.2*suave(h/a)*k,est:1-.09*k,mi:[-.3,.7,-.15],md:[.3,.7,-.15],incl:.15}:u<1?{y:1.7*u*(1-u)*k,est:1+.08*k*(1-u),mi:[-.42,1.8,.1],md:[.42,1.8,.1],ded:[ABR,ABR]}:{baja:.16*exp(-(u-1)*6)*k,est:1-.08*exp(-(u-1)*7)*k}},
 tropezar:(h,k)=>h<.18?{incl:.3*k,lado:.12}:{incl:.62*k*exp(-(h-.18)*1.6),x:.25*suave(h*2)*k,mi:[-.5,1.5+.2*sin(h*22),.4],md:[.5,1.4-.2*sin(h*22),.4],ded:[ABR,ABR],baja:.1},
 caerse:(h,k)=>{const u=suave(h/.42);return{lado:-.25*u,baja:.46*u*u,incl:-.35*u,mi:[-.55,1.55-.8*u,-.1],md:[.55,1.6-.8*u,.1],ded:[ABR,ABR],est:h>.42?1-.1*exp(-(h-.42)*8):1}},
 levantarse:(h,k)=>{const u=suave(h/.9);return{baja:.46*(1-u),incl:.35*sin(u*PI),mi:[-.3,.55+.2*u,.2],md:[.3,.55+.2*u,.2]}},
 sentarse:(h,k,o)=>{const u=suave(h/.6);return{baja:(o.alto??.3)*u,incl:.3*sin(u*PI)-.03,mi:[-.2,.72,.3*u+.06],md:[.2,.72,.3*u+.06],ded:[[.3,.3,.3,.3],[.3,.3,.3,.3]]}},
 agacharse:(h,k)=>{const u=suave(h/.45);return{baja:.34*u*k,incl:.42*u*k,md:[.22,.42,.5]}},
 mirarAlrededor:(h,k,o)=>{const a=clave(h,[[0,0],[.3,-1],[1,-1],[1.35,1],[2.1,1],[2.4,0]]);return{mira:[a,.05],cab:[a*.5*k,-.02,a*.05]}},
 mirarCamara:(h,k)=>({mira:[0,.03],cab:[0,.02,0]}),
 senalar:(h,k,o)=>{const p=o.a??[.5,1.35,.42],a=h<.16?-1:0;return o.izq?{mi:a?[-.2,1,.2]:p,ded:[IND(0),[.4,.4,.4,.3]]}:{md:a?[.2,1,.2]:p,ded:[[.4,.4,.4,.3],IND(1)],giro:.1}},
 pensar:(h,k)=>({md:[.1,1.36,.44],mi:[-.02,1.02,.36],ded:[[.7,.7,.7,.5],IND(1)],cab:[.12,-.04,.14],mira:[.45,.75],lado:.03*sin(h*1.3)}),
 rascarse:(h,k)=>({md:[.33+.015*sin(h*21),1.93+.025*sin(h*21),.1],ded:[[.4,.4,.4,.3],[.5,.5,.5,.3]],cab:[-.05,.03,-.15],mira:[-.5,.4]}),
 sorprenderse:(h,k)=>{const a=h<.12;return a?{baja:.07*k,incl:.08,est:.95}:{y:.07*k*max(0,sin(min(1,(h-.12)/.28)*PI)),incl:-.13*k*exp(-(h-.12)*.8),mi:[-.4,1.32,.34],md:[.4,1.32,.34],ded:[ABR,ABR],est:1.04}},
 asustarse:(h,k)=>({x:-.12*suave(h*5)*k,incl:-.2*k,mi:[-.17,1.45,.36],md:[.17,1.45,.36],ded:[[.2,.2,.2,.2],[.2,.2,.2,.2]],baja:.06}),
 reir:(h,k)=>{const r=abs(sin(h*10.5));return{incl:-.1+.07*r,est:1-.025*r*k,mi:[-.12,1.0,.34],md:[.12,.97,.34],cab:[0,-.1+.07*r,.05*sin(h*3)],bo:{abre:.35+.3*r,risa:1,ancho:1.1}}},
 frustrarse:(h,k)=>{const u=suave(h/.3);return{mi:[-.34,1.75-.02*sin(h*18),.12],md:[.34,1.75-.02*sin(h*18),.12],ded:[[.5,.5,.5,.4],[.5,.5,.5,.4]],cab:[.12*sin(h*9)*exp(-h*1.5),.14,0],baja:.05*u}},
 celebrar:(h,k)=>{const j=abs(sin(h*7.5));return{y:.13*j*k,mi:[-.44,1.86+.05*j,.12],md:[.44,1.86+.05*j,.12],ded:[PUN,PUN],lado:.06*sin(h*7.5),est:1+.02*j}},
 levantar:(h,k,o)=>{const u=suave(h/(o.d??.5));return{mi:[-.2,.75+.55*u,.42],md:[.2,.75+.55*u,.42],ded:[[.5,.5,.5,.4],[.5,.5,.5,.4]],baja:.1*(1-u),incl:.15*(1-u)-.05*u}},
 empujar:(h,k)=>({incl:.32*k,mi:[-.16,1.2,.58],md:[.16,1.2,.58],ded:[ABR,ABR],mu:[[-.9,0,0],[-.9,0,0]],baja:.08+.015*sin(h*12)}),
 jalar:(h,k)=>({incl:-.3*k-.04*sin(h*8),mi:[-.08,1.1,.45],md:[.08,1.1,.48],ded:[PUN,PUN],baja:.1}),
 morder:(h,k,o)=>{const q=clave(h,[[0,0],[.22,-.12],[.42,1],[.62,1],[.95,.15]]),mas=h>.62?exp(-(h-.62)*.7):0;return{md:[.12+.24*(1-q),.98+.13*q,.47+.1*q],mi:[-.02-.22*(1-max(0,q)),.93+.12*max(0,q),.47],ded:[[.75,.75,.75,.5],[.85,.85,.85,.6]],cab:[-.05*q,.1*q,0],incl:.05*q,bo:h<.36?{abre:.95*suave(h/.3),risa:.5,ancho:1.1,redondo:.2}:h<.62?{abre:.12,risa:.5}:{abre:.14*abs(sin(h*13))*mas,risa:.85,ancho:.95},en:h>.5?.45:.02,mira:[.2,-.35]}},
 beber:(h,k)=>{const q=suave((h-.15)/.35);return{md:[.13,1.08+.32*q,.42],mi:[-.13,1.05+.32*q,.42],ded:[[.7,.7,.7,.5],[.7,.7,.7,.5]],cab:[0,-.22*q,0],bo:{abre:.1,redondo:1,ancho:.6},en:.5*q}},
 dormir:(h,k)=>({cab:[.05,.24+.04*sin(h*1.5),.2],en:1,incl:.08+.02*sin(h*1.5),bo:{abre:.14+.1*sin(h*1.5),redondo:.5},ce:[.2,.2,.2,.2]}),
 despertarse:(h,k)=>h<.18?{en:1,cab:[.05,.24,.2]}:{en:0,gr:.9*exp(-(h-.18)*1.5),cab:[0,-.08,0],y:.08*max(0,sin(min(1,(h-.18)/.25)*PI)),est:1.04},
 inspeccionar:(h,k,o)=>({incl:.2*k,cab:[.05*sin(h*2),.1,.12*sin(h*1.4)],md:[.2,1.45,.42],mira:[.2*sin(h*2.4),-.25],en:.2}),
 abrirPuerta:(h,k)=>{const u=suave((h-.2)/.5);return{md:[.42-.3*u,1.05,.5-.15*u],ded:[[.4,.4,.4,.3],PUN],giro:.25*(1-u)-.15*u,incl:.05-.08*u}},
 herramienta:(h,k)=>{const g=(h*2.4)%1,b=g<.55?suave(g/.55):1-rebote((g-.55)/.45)*1;return{md:[.3,1.0+.62*max(0,min(1,b)),.42],ded:[[.5,.5,.5,.4],PUN],mi:[-.12,.95,.45],incl:.12-.08*b}},
 descubrir:(h,k)=>h<.2?{baja:.05,cab:[0,.1,0],md:[.2,1.05,.35]}:{md:[.36,1.88,.2],ded:[[.4,.4,.4,.3],IND(1)],est:1.05,cab:[0,-.09,.04],y:.06*max(0,sin(min(1,(h-.2)/.3)*PI))},
 cuartaPared:(h,k)=>({ry:0,cab:[0,.05,.07],mira:[0,.04],incl:.12*suave(h/.4)*k,en:.18}),
 saludar:(h,k)=>({md:[.42+.09*sin(h*13),1.75,.2],ded:[[.4,.4,.4,.3],ABR],mu:[[0,0,0],[0,0,.35*sin(h*13)]]}),
 contar:(h,k,o)=>({md:[.34,1.5,.4],ded:[[.4,.4,.4,.3],[1,2,3,4].map((_,i)=>[.95,.05,.95,.8][i]*(o.n===1?1:0)+(o.n===2?[.05,.05,.95,.8][i]:0)+(o.n===3?[.05,.05,.05,.8][i]:0)+(o.n>=4?.02:0))]}),
 taparOjoIzq:(h,k)=>({mi:[-.17,1.62,.56],md:[.16,1.34,.62],ded:[ABR,[.7,.7,.7,.5]],mu:[[-.5,0,0],[-.3,0,0]],incl:.05}),
 taparOjos:(h,k)=>({mi:[-.14,1.6,.55],md:[.14,1.6,.55],ded:[ABR,ABR],mu:[[-.5,0,0],[-.5,0,0]],incl:.08}),
 taparNariz:(h,k)=>({md:[.05,1.55,.5],ded:[[.4,.4,.4,.3],[.5,.95,.95,.45]],cab:[0,-.03,0]}),
 taparOidos:(h,k)=>({mi:[-.45,1.58+.006*sin(h*9),.13],md:[.45,1.58+.006*sin(h*9),.13],ded:[[.25,.25,.25,.2],[.25,.25,.25,.2]],mu:[[-.35,.7,.25],[-.35,-.7,-.25]],cab:[0,.03,0]}),
 sujetarCabeza:(h,k)=>({mi:[-.41,1.66+.01*sin(h*25),.24],md:[.41,1.66+.01*sin(h*25),.24],ded:[[.45,.45,.45,.2],[.45,.45,.45,.2]],mu:[[-.35,.5,.2],[-.35,-.5,-.2]],incl:.14*k,cab:[.05*sin(h*7),.1,.06*sin(h*5)],baja:.06*k}),
 explicar:(h,k)=>{const a=vago(h*1.5,3),b=vago(h*1.4,8);return{mi:[-.36,1.1+.12*a,.38],md:[.36,1.12+.14*b,.4],ded:[[.15,.15,.15,.1],[.12,.12,.15,.1]],mu:[[-.4,0,.3],[-.4,0,-.3]],giro:.07*a}},
 encoger:(h,k)=>{const u=suave(h/.25);return{mi:[-.5,1.12+.1*u,.22],md:[.5,1.12+.1*u,.22],ded:[ABR,ABR],mu:[[-1,0,.5],[-1,0,-.5]],est:1-.03*u,cab:[0,.02,.12]}},
 sostener:(h,k,o)=>({md:o.a??[.33,1.0,.46],mi:o.dos?[(o.a??[.26])[0]-.24,(o.a??[0,1.12])[1]-.08,(o.a??[0,0,.46])[2]-.02]:undefined,ded:[o.dos?[.75,.75,.75,.5]:[.4,.38,.42,.35],[.85,.85,.85,.6]]}),
 paralizado:(h,k)=>({resp:[0,0],tiembla:.25*k})};
// pistas: valores en el tiempo → emoción mezclada
const emoEn=(h,L)=>{let e=mezcla(base(),EMO[L[0][1]],L[0][2]??1);for(let i=1;i<L.length;i++){const[t0,n,k=1,d=.22]=L[i];if(h>=t0)e=mezcla(e,mezcla(base(),EMO[n],k),suave((h-t0)/d))}return e};
export function guion(P){ // P={emo:[[t,nombre,intensidad,transición]],acc:[[nombre,t0,t1,opciones]],pos:{x,z,ry},mira:[[t,[x,y]]],extra:(h)=>pose}
 return h=>{let e=emoEn(h,P.emo||[[0,'neutral',1]]);Object.assign(e,P.pos||{});for(const[n,t0=0,t1=99,o={}]of P.acc||[]){if(h<t0)continue;const u=h-t0,f=min(suave(u/.12+.001),t1<99?1-suave((h-t1)/.2):1);if(f<=0||!ACC[n])continue;const a=ACC[n](u,o.k??1,o);if(a.cab&&e.cab)a.cab=a.cab.map((v,i)=>v+(e.cab[i]||0)*.4);e=mezcla(e,a,f);if(a.x!==undefined&&!P.pos?.x)e.x=a.x}
  if(P.mira){let m=P.mira[0][1];for(const[t0,v]of P.mira)if(h>=t0)m=v;e.mira=[...m]}if(P.extra){const x=P.extra(h,e);if(x)e=mezcla(e,x,1)}return e}}
// resorte: respuesta de 2.º orden por convolución (da anticipación visual, sobrepaso y arrastre sin guardar estado)
const NU={};const nucleo=(w,z)=>{const k=w+'_'+z;if(NU[k])return NU[k];const n=18,T=min(.75,5/(w*z)),d=T/n,wd=w*Math.sqrt(1-z*z),K=[];let s=0;for(let i=0;i<n;i++){const t=(i+.5)*d,v=exp(-z*w*t)*sin(wd*t);K.push([t,v]);s+=v}return NU[k]=K.map(([t,v])=>[t,v/s])};
const conv=(M,f,K)=>{let r=null;for(const[t,v]of K){const x=f(M(t));if(Array.isArray(x)){r=r||x.map(()=>0);for(let i=0;i<x.length;i++)r[i]+=x[i]*v}else r=(r||0)+x*v}return r};
// visemas por letra
const VIS={a:[.72,.05,1.05,.35],e:[.42,0,1.15,.7],i:[.2,0,1.25,.95],o:[.55,.85,.9,.1],u:[.28,1,.75,0],m:[0,0,.95,0],b:[0,0,.95,0],p:[0,.1,.9,0],v:[.06,0,1,1],f:[.08,0,1,1],l:[.32,0,1,.5],n:[.2,0,1,.7],d:[.2,0,1,.7],t:[.16,0,1.02,.9],s:[.12,0,1.12,1],z:[.12,0,1.1,1],r:[.26,.1,1,.6],c:[.24,0,1,.7],q:[.24,.2,.95,.5],g:[.28,.1,1,.5],j:[.32,0,1,.5],y:[.22,0,1.1,.8],x:[.18,0,1.05,.9]};
const lp=w=>w.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ch/g,'c').replace(/ll/g,'y').replace(/rr/g,'r').replace(/qu/g,'q').replace(/h/g,'').replace(/[^a-z]/g,'');
export function visemas(pal,env){const L=pal.map(([w,a,b])=>[lp(w),a,b]);const uno=t=>{for(const[w,a,b]of L){if(t<a-.03)break;if(t<b+.02&&w.length){const i=max(0,min(w.length-1,floor((t-a)/max(.01,b-a)*w.length)));return VIS[w[i]]||[.2,0,1,.5]}}return[0,0,1,0]};
 const niv=t=>{const i=floor(t*30);let a=0;for(let k=-1;k<=1;k++)a+=(env?.[i+k]||0)/3;return a};
 return t=>{let r=[0,0,0,0];for(let k=-2;k<=2;k++){const v=uno(t+k*.022);v.forEach((x,i)=>r[i]+=x/5)}const n=.55+.6*lim(niv(t)*1.3);return{abre:r[0]*n,redondo:r[1],ancho:r[2],dientes:r[3],habla:min(1,r[0]*4)}}}
// parpadeo no periódico
export const parpadeo=(t,k=0)=>{let v=0;for(let c=floor(t/2.1)-1;c<=floor(t/2.1);c++){const t0=(c+.15+.8*pr(c+k*17))*2.1,d=.075+.03*pr(c*3+k);v=max(v,1-abs(t-t0)/d);if(pr(c*7+k)>.78)v=max(v,1-abs(t-t0-.24)/d)}return lim(v)};
// pose final de un actor en el tiempo t. h=tiempo del plano. o={habla:fn|null,k,viento}
export function actuar(m,G,h,t,o={}){const at=d=>G(max(0,h-d)),memo={};const M=d=>memo[d]??(memo[d]=at(d));
 const Kc=nucleo(9,.62),Kb=nucleo(13,.58),Kk=nucleo(11,.6),Kr=nucleo(20,.85),Kf=nucleo(26,.8),e=M(0),now=o.seco?null:1;const S=(f,K)=>now?conv(M,f,K):f(e);
 const p={};for(const n of['x','y','z','ry','baja','incl','lado','giro','est','paso','pasoAmp'])p[n]=S(q=>q[n],n==='y'?Kf:n==='est'?Kr:n==='x'||n==='z'||n==='paso'?Kr:Kc);
 const rs=e.resp||[1,1],re=sin(t*2.1*rs[0]+(o.k||0))*.5+.5;p.est+=.009*rs[1]*re;p.incl+=-.012*rs[1]*re+.012*vago(t,o.k);p.lado+=.014*vago(t*.7,5+(o.k||0));
 p.mi=S(q=>q.mi,Kb);p.md=S(q=>q.md,Kb);p.mi[1]+=.008*re;p.md[1]+=.008*re;p.ded=[S(q=>q.ded[0],Kr),S(q=>q.ded[1],Kr)].map(a=>a.map((v,i)=>v+.04*vago(t,i*3)));p.muneca=[S(q=>q.mu[0],Kb),S(q=>q.mu[1],Kb)];
 // la mirada llega primero; la cabeza la sigue
 const mr=conv(M,q=>q.mira,Kf),mc=conv(M,q=>q.mira,Kk),ms=floor(t*2.7+(o.k||0)),sac=.045*(pr(ms)-.5),cb=S(q=>q.cab,Kk);
 p.mira=[lim(mr[0]+sac,-1.15,1.15),lim(mr[1]+.03*(pr(ms+9)-.5),-1.1,1.1)];p.cabG=[cb[0]+.16*mc[0]+.02*vago(t,2),cb[1]-.1*mc[1]+.012*vago(t*1.2,7),cb[2]+.018*vago(t*.8,11)];
 p.entre=S(q=>q.en,Kf);p.grande=S(q=>q.gr,Kf);p.pupila=S(q=>q.pu,Kr);p.cejas=S(q=>q.ce,Kf);p.parp=e.gr>.6||e.en>.6?0:parpadeo(t,o.k||0);
 for(const n of['rubor','frio','hollin','sudor','gafas'])p[n]=S(q=>q[n]||0,Kc);p.reloj=t;
 const B=S(q=>['abre','ancho','risa','redondo','asim','dientes','lengua'].map(n=>q.bo[n]??0),Kf),v=o.habla?o.habla(t):null,w=v?v.habla:0;p.boca={abre:lim(B[0]*(1-w*.8)+(v?v.abre:0)),ancho:B[1]*(1-w*.5)+(v?v.ancho*w*.5:0),risa:B[2]*(1-.35*w),redondo:lim(B[3]*(1-w)+(v?v.redondo*w:0)),asim:B[4],dientes:lim(max(B[5]*(1-w),v?v.dientes*w:0)),lengua:B[6]};
 if(v&&w){p.cabG[1]+=.045*(v.abre-.25);p.cejas=p.cejas.map((c,i)=>i%2?c:c+.35*max(0,v.abre-.4))}
 const tb=e.tiembla||0;if(tb){p.x+=sin(t*57)*.008*tb;p.cabG[2]+=sin(t*49)*.02*tb;p.mi[0]+=sin(t*61)*.01*tb;p.md[0]+=sin(t*53)*.01*tb}
 // bufanda: cadena con retraso creciente + viento
 const vi=(e.viento||0)+(o.viento||0),lat=q=>[q.x*.9+q.lado*.5+q.cab[2]*.15,q.z*.9+q.incl*.5+q.y*.3],n0=lat({x:p.x,z:p.z,lado:p.lado,incl:p.incl,y:p.y,cab:p.cabG});p.colaS=[1,2,3,4].map(i=>{const L=conv(M,lat,nucleo(8.5-i*1.2,.36)),c=cos(p.ry),s=sin(p.ry),dx=L[0]-n0[0],dz=L[1]-n0[1],g=i/4;return[lim((dx*c-dz*s)*g*1.5-vi*.32*g*(1+.35*sin(t*7-i*.9))+.012*g*vago(t*1.5,i),-.42,.42),lim((dx*s+dz*c)*g*1.5+.02*g*vago(t*1.2,i+4),-.05,.4)]});
 m.pose(p);return p}
export {lim,suave,rebote,clave};
