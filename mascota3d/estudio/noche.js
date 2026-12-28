import {arrancar} from './estudio.js';import {escenas} from './escenas.js';import T from './noche.json';
arrancar({T:T.T,dur:T.dur,montar:X=>{const S=escenas(X,true);return[S.acuesta,S.despierta,S.faltan,S.todos,S.espana,S.paraque,S.primavera,S.saltar,S.cesar,S.once,S.juntando,S.diez,S.pagaron,S.bucleNoche].map(f=>(h,p,t,L)=>f(h,Math.max(1e-4,p),t,L))}});
