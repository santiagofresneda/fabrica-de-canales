// Mascota 3D articulada (three.js): geometría propia, huesos con cinemática inversa, cara dibujada y animable.
// m = new Mascota(); escena.add(m.root); m.pose({...}) deja al personaje en esa postura (determinista, sin estado).
import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const suave=x=>{x=lim(x);return x*x*(3-2*x)};
export const rebote=x=>{x=lim(x);return 1+2.7*(x-1)**3+1.7*(x-1)**2};
// clave: valores en el tiempo [[t,v],[t,v,'b']...]; 'b' llega con rebote, 'c' corta en seco
export function clave(t,k){ if(t<=k[0][0])return k[0][1]; for(let i=1;i<k.length;i++){const [t1,b,m]=k[i],[t0,a]=k[i-1]; if(t<t1){const p=(t-t0)/(t1-t0),q=m==='b'?rebote(p):m==='c'?0:suave(p); return Array.isArray(a)?a.map((v,j)=>v+(b[j]-v)*q):a+(b-a)*q}} return k[k.length-1][1] }

class Tubo{ // tubo de radio variable que se recalcula en cada fotograma
  constructor(mat,seg=28,rad=16){ this.s=seg;this.r=rad; const g=this.g=new THREE.BufferGeometry(); const n=(seg+1)*(rad+1);
    this.p=new Float32Array(n*3);this.n=new Float32Array(n*3);const uv=new Float32Array(n*2),ix=[];
    for(let i=0;i<=seg;i++)for(let j=0;j<=rad;j++){const k=i*(rad+1)+j;uv[k*2]=j/rad;uv[k*2+1]=i/seg;if(i<seg&&j<rad){const a=k,b=k+1,c=k+rad+1,d=c+1;ix.push(a,b,c,b,d,c)}}
    g.setAttribute('position',new THREE.BufferAttribute(this.p,3));g.setAttribute('normal',new THREE.BufferAttribute(this.n,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);
    this.mesh=new THREE.Mesh(g,mat);this.mesh.castShadow=this.mesh.receiveShadow=true;this.mesh.frustumCulled=false}
  poner(pts,radio,aplana=1){ const c=new THREE.CatmullRomCurve3(pts,false,'centripetal'),{s,r}=this; let N=null;
    for(let i=0;i<=s;i++){const u=i/s,P=c.getPoint(u),T=c.getTangent(u).normalize(); if(!N){N=Math.abs(T.z)<.9?V(0,0,1):V(1,0,0)} N=N.clone().addScaledVector(T,-N.dot(T)).normalize(); const B=T.clone().cross(N),R=radio(u);
      for(let j=0;j<=r;j++){const a=j/r*Math.PI*2,x=Math.cos(a),y=Math.sin(a),k=(i*(r+1)+j)*3,nx=N.x*x*1+B.x*y,ny=N.y*x+B.y*y,nz=N.z*x+B.z*y;
        this.p[k]=P.x+(N.x*x*aplana+B.x*y)*R;this.p[k+1]=P.y+(N.y*x*aplana+B.y*y)*R;this.p[k+2]=P.z+(N.z*x*aplana+B.z*y)*R;this.n[k]=nx;this.n[k+1]=ny;this.n[k+2]=nz}}
    this.g.attributes.position.needsUpdate=this.g.attributes.normal.needsUpdate=true } }
function codo(a,b,l1,l2,polo){ const d=b.clone().sub(a);let L=d.length();const mx=(l1+l2)*.999;if(L>mx){d.multiplyScalar(mx/L);b=a.clone().add(d);L=mx}
  const u=d.clone().normalize(),x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),p=polo.clone().addScaledVector(u,-polo.dot(u)).normalize();
  return [a.clone().addScaledVector(u,x).addScaledVector(p,h),b] }
function tejido(k=['#5a0a0d','#c4161c','#97090f','#4a0508']){ // punto de lana en V
  const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle=k[0];x.fillRect(0,0,256,256);const b=document.createElement('canvas');b.width=b.height=256;const y=b.getContext('2d');y.fillStyle='#000';y.fillRect(0,0,256,256);
  for(let i=0;i<8;i++)for(let j=-1;j<9;j++)for(const s of[-1,1]){const cx=i*32+16+s*7.5,cy=j*32+16;for(const [q,g] of[[x,0],[y,1]]){q.save();q.translate(cx,cy);q.rotate(s*-.5);const gr=q.createRadialGradient(0,-3,1,0,0,19);gr.addColorStop(0,g?'#fff':k[1]);gr.addColorStop(.6,g?'#999':k[2]);gr.addColorStop(1,g?'#000':k[3]);q.fillStyle=gr;q.beginPath();q.ellipse(0,0,8.5,19,0,0,7);q.fill();q.restore()}}
  const f=(k,s)=>{const t=new THREE.CanvasTexture(k);t.wrapS=t.wrapT=THREE.RepeatWrapping;if(s)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};return[f(c,1),f(b,0)]}

export class Mascota{
  constructor(op={}){ const root=this.root=new THREE.Group(),neg=this.neg=new THREE.MeshPhysicalMaterial({color:0x0b0b0e,roughness:.38,clearcoat:.5,clearcoatRoughness:.3});
    this.R=.37; this.t={}; for(const n of['torso','bi','bd','pi','pd']){this.t[n]=new Tubo(neg,n==='torso'?24:30);root.add(this.t[n].mesh)}
    // manos: palma + 4 dedos
    this.manos=[-1,1].map(s=>{const g=new THREE.Group();const pal=new THREE.Mesh(new THREE.SphereGeometry(.058,20,16),neg);pal.scale.set(.95,1.15,.62);pal.castShadow=true;g.add(pal);g.dedos=[];
      for(let i=0;i<4;i++){const f=new THREE.Group(),m1=new THREE.Mesh(new THREE.CapsuleGeometry(.0175,.05,6,12),neg);m1.position.y=.03;m1.castShadow=true;f.add(m1);const f2=new THREE.Group();f2.position.y=.062;const m2=new THREE.Mesh(new THREE.CapsuleGeometry(.0155,.045,6,12),neg);m2.position.y=.026;m2.castShadow=true;f2.add(m2);f.add(f2);f.f2=f2;
        if(i<3){f.position.set((i-1)*.036,.05,0);f.rotation.z=-(i-1)*.18}else{f.position.set(-s*.05,.0,.012);f.rotation.z=s*.95}g.add(f);g.dedos.push(f)}root.add(g);return g});
    this.pies=[-1,1].map(()=>{const m=new THREE.Mesh(new THREE.SphereGeometry(1,28,18),neg);m.geometry.translate(0,0,.0);const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)<-.35)p.setY(i,-.35);m.geometry.computeVertexNormals();m.scale.set(.08,.066,.165);m.castShadow=true;root.add(m);return m});
    // cabeza
    const C=this.cab=new THREE.Group();root.add(C);const cv=this.cv=document.createElement('canvas');cv.width=2048;cv.height=1024;this.cx=cv.getContext('2d');this.tx=new THREE.CanvasTexture(cv);this.tx.colorSpace=THREE.SRGBColorSpace;this.tx.anisotropy=8;
    const R=this.R;this.piel=new THREE.MeshPhysicalMaterial({map:this.tx,roughness:.52,clearcoat:.18,clearcoatRoughness:.5,sheen:.3});const cr=new THREE.Mesh(new THREE.SphereGeometry(R,72,56),this.piel);cr.castShadow=cr.receiveShadow=true;C.add(cr);
    // ojos con párpados
    const bl=new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.18,clearcoat:1}),pu=new THREE.MeshPhysicalMaterial({color:0x050505,roughness:.08,clearcoat:1}),br=new THREE.MeshBasicMaterial({color:0xffffff});
    this.parMat=new THREE.MeshPhysicalMaterial({color:0xe9e8ee,roughness:.55});
    this.ojos=[-1,1].map(s=>{const g=new THREE.Group();g.position.set(s*.142,.055,.322);g.rotation.y=s*.2;const e=new THREE.Mesh(new THREE.SphereGeometry(.098,36,28),bl);e.scale.z=.62;g.add(e);
      const p=new THREE.Group();const d=new THREE.Mesh(new THREE.SphereGeometry(.043,28,20),pu);d.scale.z=.35;const h=new THREE.Mesh(new THREE.SphereGeometry(.0125,12,10),br);h.position.set(.016,.018,.014);p.add(d,h);g.add(p);
      const lid=(a)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.104,36,20,0,Math.PI*2,0,Math.PI/2),this.parMat);const q=new THREE.Group();m.rotation.x=a;q.add(m);q.scale.z=.66;g.add(q);return m};
      g.sup=lid(0);g.inf=lid(Math.PI);g.pup=p;g.bola=e;C.add(g);return g});
    // gafas
    const gm=new THREE.MeshPhysicalMaterial({color:0x101013,roughness:.28,clearcoat:1,clearcoatRoughness:.12}),L=this.gafas=new THREE.Group();C.add(L);
    for(const s of[-1,1]){const a=new THREE.Mesh(new THREE.TorusGeometry(.138,.0185,18,64),gm);a.position.set(s*.158,.05,.418);a.rotation.y=s*.14;a.castShadow=true;L.add(a);
      const v=new THREE.Mesh(new THREE.CircleGeometry(.13,40),new THREE.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.09,roughness:.03,metalness:0,clearcoat:1,envMapIntensity:2.2}));v.position.copy(a.position);v.rotation.copy(a.rotation);L.add(v);
      const pt=new Tubo(gm,16,10);pt.poner([V(s*.292,.065,.40),V(s*.352,.07,.28),V(s*.378,.07,.05),V(s*.365,.04,-.1)],()=>.0165);L.add(pt.mesh)}
    const pu2=new Tubo(gm,10,10);pu2.poner([V(-.03,.075,.434),V(0,.092,.444),V(.03,.075,.434)],()=>.0155);L.add(pu2.mesh);
    // cejas
    this.cejas=[-1,1].map(()=>{const t=new Tubo(new THREE.MeshStandardMaterial({color:0x0c0c0e,roughness:.6}),14,10);C.add(t.mesh);return t});
    // bufanda
    const [tc,tb]=tejido(op.lana);const lana=(u,v)=>{const a=tc.clone(),b=tb.clone();a.repeat.set(u,v);b.repeat.set(u,v);a.needsUpdate=b.needsUpdate=true;return new THREE.MeshPhysicalMaterial({map:a,bumpMap:b,bumpScale:5,roughness:.95,sheen:.35,sheenColor:new THREE.Color(op.lana?op.lana[1]:0xa02820),sheenRoughness:.6})};
    this.buf=new THREE.Group();root.add(this.buf);const lm=lana(1.4,7),bl2=[[.0,.155,.085,.10,.05],[.075,.15,.08,-.14,-.12],[-.055,.165,.075,-.05,.16]];
    for(const[y,r,g,rx,rz]of bl2){const p=[];for(let i=0;i<=9;i++){const a=i/9*Math.PI*2;p.push(V(Math.cos(a)*r,Math.sin(a*3+y*30)*.008,Math.sin(a)*r*.93))}const t=new Tubo(lm,64,18);t.poner(p,u=>g*(1+.06*Math.sin(u*19)),1);t.mesh.position.y=y;t.mesh.rotation.set(rx,0,rz);this.buf.add(t.mesh)}
    this.cola=new Tubo(lana(1.6,3.4),30,20);root.add(this.cola.mesh);this.fl=[];const fm=new THREE.MeshStandardMaterial({color:op.lana?op.lana[1]:0xa81218,roughness:1});for(let i=0;i<7;i++){const m=new THREE.Mesh(new THREE.CapsuleGeometry(.011,.07,4,8),fm);m.castShadow=true;root.add(m);this.fl.push(m)}
    // accesorios en la cabeza (cada video puede colgar aquí sombreros, etc.)
    this.sombrero=new THREE.Group();C.add(this.sombrero);
    this.manchas=[];let z=11;const rn=()=>(z=(z*16807)%2147483647)/2147483647;for(let i=0;i<230;i++)this.manchas.push([rn(),rn(),rn(),rn()]) }
  cara(o){ const kk=JSON.stringify([o.boca,o.hollin,o.frio]);if(kk===this.kk)return;this.kk=kk;const x=this.cx,W=2048,H=1024,cx=512; x.fillStyle='#f3f2f6';x.fillRect(0,0,W,H);
    // rubor
    for(const s of[-1,1]){const g=x.createRadialGradient(cx+s*165,575,5,cx+s*165,575,70);g.addColorStop(0,`rgba(255,120,120,${.22*(1-o.hollin)})`);g.addColorStop(1,'rgba(255,120,120,0)');x.fillStyle=g;x.fillRect(cx-300,480,600,200)}
    if(o.hollin>0){const g=x.createRadialGradient(cx,520,120,cx,520,560);g.addColorStop(0,`rgba(74,68,68,${.96*o.hollin})`);g.addColorStop(.6,`rgba(52,48,48,${.9*o.hollin})`);g.addColorStop(1,'rgba(30,27,27,0)');x.fillStyle=g;x.fillRect(0,0,W,H);
      for(const[a,b,c,d]of this.manchas){x.fillStyle=`rgba(${d>.6?'128,120,118':'28,26,26'},${o.hollin*(.12+.3*c)})`;x.beginPath();x.ellipse(cx+(a-.5)*1050,520+(b-.5)*760,8+c*46,6+d*30,a*6,0,7);x.fill()}
      for(const s of[-1,1]){const g=x.createRadialGradient(cx+s*150,458,70,cx+s*150,458,128);g.addColorStop(0,`rgba(243,242,246,${o.hollin})`);g.addColorStop(.72,`rgba(240,238,242,${.95*o.hollin})`);g.addColorStop(1,'rgba(240,238,242,0)');x.fillStyle=g;x.fillRect(cx+s*150-140,318,280,280)}}
    if(o.frio>0){const g=x.createLinearGradient(0,200,0,760);g.addColorStop(0,`rgba(70,150,255,${.75*o.frio})`);g.addColorStop(.75,`rgba(120,190,255,${.35*o.frio})`);g.addColorStop(1,'rgba(120,190,255,0)');x.fillStyle=g;x.fillRect(0,0,W,H)}
    // boca: abre 0–1, ancho, sonrisa −1..1
    const ab=lim(o.boca.abre),an=128*(o.boca.ancho??1),so=o.boca.risa??.5,y0=655-(so*4),cu=so*50;const e=ab*112+2;
    x.save();x.lineCap='round';x.lineJoin='round';
    const bo=()=>{x.beginPath();x.moveTo(cx-an,y0-cu*.75);x.bezierCurveTo(cx-an*.5,y0+cu*.25-ab*14,cx+an*.5,y0+cu*.25-ab*14,cx+an,y0-cu*.75);x.bezierCurveTo(cx+an*.82,y0+cu*.5+e*1.35,cx-an*.82,y0+cu*.5+e*1.35,cx-an,y0-cu*.75);x.closePath()};
    if(ab>.04){bo();x.fillStyle='#1a0508';x.fill();x.save();bo();x.clip();const yb=y0+cu*.45+e;x.fillStyle='#e0525c';x.beginPath();x.ellipse(cx,yb+18,an*.62,30+e*.38,0,0,7);x.fill();x.fillStyle='rgba(255,170,170,.45)';x.beginPath();x.ellipse(cx,yb+4,an*.3,9,0,0,7);x.fill();
      if(ab>.12){x.fillStyle='#fff';x.beginPath();x.roundRect(cx-an*.62,y0-cu*.3-34,an*1.24,34+Math.min(24,e*.3)+cu*.12,14);x.fill()}x.restore();bo();x.lineWidth=7;x.strokeStyle=o.hollin>.5?'#000':'#2a1114';x.stroke()}
    else{x.beginPath();x.moveTo(cx-an,y0-cu*.75);x.quadraticCurveTo(cx,y0+cu*1.1,cx+an,y0-cu*.75);x.lineWidth=11;x.strokeStyle=o.hollin>.5?'#000':'#17171a';x.stroke()}
    x.restore();this.tx.needsUpdate=true }
  pose(o){ o={x:0,z:0,ry:0,baja:0,incl:0,lado:0,giro:0,est:1,paso:null,pasoLargo:.62,pasoAmp:1,mi:null,md:null,dedos:[.35,.35],indice:[0,0],cabG:[0,0,0],mira:[0,0],parp:0,entre:0,grande:0,ceja:[0,0],boca:{abre:0,ancho:1,risa:.6},hollin:0,frio:0,y:0,gafas:0,cola:0,...o};
    const {root,t}=this;root.position.set(o.x,o.y,o.z);root.rotation.y=o.ry;
    // piernas: pies plantados durante el apoyo
    let bob=0,sway=0;const pie=[-1,1].map((s,i)=>{let z=.0,y=0,rx=0;if(o.paso!=null){const p=((o.paso/o.pasoLargo+i*.5)%1+1)%1,A=o.pasoLargo/4*o.pasoAmp;if(p<.5){z=A*(1-4*p);}else{const q=(p-.5)*2;z=-A+2*A*suave(q);y=Math.sin(q*Math.PI)*.12*o.pasoAmp;rx=Math.sin(q*Math.PI*2)*.5*o.pasoAmp}}return{p:V(s*.105,.024+y,z),rx}});
    if(o.paso!=null){const p=o.paso/o.pasoLargo*Math.PI*4;bob=(Math.cos(p)*-.022)*o.pasoAmp;sway=Math.sin(p/2)*.03*o.pasoAmp}
    const cad=V(sway+o.lado*.25,.62*1-o.baja+bob,-o.incl*.05),alto=.56*o.est;
    const tilt=(h,z=0)=>cad.clone().add(V(-Math.sin(o.lado)*h+0,Math.cos(o.lado)*Math.cos(o.incl)*h,Math.sin(o.incl)*h+z));
    const pecho=tilt(alto),med=tilt(alto*.5,.012),gy=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),o.giro);
    t.torso.poner([cad.clone().add(V(0,-.075,0)),cad,med,pecho,tilt(alto+.12)],u=>{const k=[[0,.05],[.12,.125],[.3,.135],[.55,.125],[.8,.14],[.92,.10],[1,.05]];for(let i=1;i<k.length;i++)if(u<=k[i][0]){const q=suave((u-k[i-1][0])/(k[i][0]-k[i-1][0]));return k[i-1][1]+(k[i][1]-k[i-1][1])*q}return .05},.86);
    [-1,1].forEach((s,i)=>{const a=cad.clone().add(V(s*.068,-.03,0)),b=pie[i].p.clone().add(V(0,.055,-.03));const[k,bb]=codo(a,b,.29,.31,V(s*.18,0,1));t[i?'pd':'pi'].poner([a,a.clone().lerp(k,.6),k,k.clone().lerp(bb,.5),bb],u=>.056-.02*suave(u*1.3));const f=this.pies[i];f.position.copy(pie[i].p).add(V(s*.012,.0,.05));f.rotation.set(pie[i].rx,s*.22,0)});
    // brazos: objetivos de mano en el espacio del personaje
    const bal=o.paso!=null?Math.sin(o.paso/o.pasoLargo*Math.PI*2)*.17*o.pasoAmp:0;
    [-1,1].forEach((s,i)=>{const h=pecho.clone().add(V(s*.125,-.035,0).applyQuaternion(gy)).add(V(0,0,.0));let m=(i?o.md:o.mi);m=m?V(...m):V(s*.27,h.y-.5,.06-s*bal);const[c,b]=codo(h,m,.34,.34,m.y>h.y?V(s*.9,-.5,-.25):V(s*.55,-.1,-.8));
      t[i?'bd':'bi'].poner([pecho.clone().add(V(s*.05,-.03,0).applyQuaternion(gy)),h,h.clone().lerp(c,.6),c,c.clone().lerp(b,.5),b],u=>.042-.01*suave(u*1.2));
      const g=this.manos[i],d=b.clone().sub(c).normalize();g.position.copy(b).addScaledVector(d,.045);g.quaternion.setFromUnitVectors(V(0,1,0),d);const cz=o.dedos[i];g.dedos.forEach((f,j)=>{const q=j===3?cz*.5:(o.indice[i]&&j===(i?0:2)?0:cz);f.rotation.x=q*1.35;f.f2.rotation.x=q*1.5})});
    // cabeza y bufanda
    const cue=tilt(alto+.075);this.buf.position.copy(cue).add(V(0,.02,.0));this.buf.rotation.set(o.incl*.8,o.cabG[0]*.35+o.giro*.5,o.lado*.8);
    const C=this.cab;C.position.copy(cue).add(V(o.cabG[2]*-.12,.43*o.est**.5,.02+o.cabG[1]*.05));C.rotation.set(o.cabG[1],o.cabG[0],o.cabG[2],'YXZ');C.scale.set(1/Math.sqrt(o.est),o.est,1/Math.sqrt(o.est));
    this.ojos.forEach((g,i)=>{const s=i?1:-1,[mx,my]=o.mira,sc=1+o.grande*.16;g.bola.scale.set(sc,sc,.62);g.pup.position.set(mx*.045,my*.042,.0585*Math.sqrt(Math.max(.4,1-(mx*mx+my*my)*.2)));g.pup.rotation.set(-my*.4,mx*.45,0);g.pup.scale.setScalar(1-o.grande*.28);
      const ci=lim(Math.max(o.parp,o.entre));g.sup.rotation.x=-1.25+o.grande*-.25+ci*1.42;g.inf.rotation.x=Math.PI+1.15-ci*.75+(o.boca.risa>.8?-.15:0);g.sup.parent.scale.set(sc,sc,.68);g.inf.parent.scale.set(sc,sc,.68)});
    this.parMat.color.set(0xdcdae4);
    this.cejas.forEach((c,i)=>{const s=i?1:-1,[h,a]=o.ceja,p=[];for(let k=0;k<=4;k++){const u=k/4-.5,X=s*(.155+u*.17),Y=.225+h*.055+(.25-u*u)*.09-a*u*.11*1;const r=Math.sqrt(Math.max(.01,.385*.385-X*X-Y*Y));p.push(V(X,Y,r))}c.poner(p,u=>.0125*Math.sqrt(Math.max(.12,Math.sin(u*Math.PI)))+.002)});
    this.gafas.rotation.set(0,0,o.gafas*.3);this.gafas.position.set(o.gafas*.03,-o.gafas*.05,o.gafas*.01);
    // cola de la bufanda con vuelo
    const w=o.cola,b0=cue.clone().add(V(-.12,-.02,.10)),pc=[b0,b0.clone().add(V(-.065,-.15,.035)),b0.clone().add(V(-.085-.05*w,-.33,-.0-.06*w)),b0.clone().add(V(-.09-.10*w,-.5+.05*Math.abs(w),-.02-.15*w)),b0.clone().add(V(-.09-.14*w,-.62+.12*Math.abs(w),-.03-.24*w))];
    this.cola.poner(pc,u=>.062+.028*suave(u*3),.42);const fin=pc[4],dir=fin.clone().sub(pc[3]).normalize();this.fl.forEach((m,i)=>{m.position.copy(fin).addScaledVector(dir,.04).add(V(0,0,0));const lat=V(0,1,0).cross(dir).normalize();const l2=dir.clone().cross(V(0,0,1)).normalize();m.position.addScaledVector(l2,(i-3)*.026);m.quaternion.setFromUnitVectors(V(0,1,0),dir.clone().addScaledVector(l2,(i-3)*.06).normalize())});
    this.cara(o) }
}
