"""El personaje (voz nueva) en los Shorts del estudio anterior.  python3 voz_personaje.py rosca  → rosca.wav y rosca.json con el mismo formato de voces.py"""
import sys,os,json,numpy as np,soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../../voz');import narrador as N,maestro
G={'rosca':('ironia',[
("Un hombre encuentra un haba en su pan… y se la traga entera, a escondidas.",'incredulidad',"Can't believe what he is watching, hushed on 'a escondidas'."),
("Si alguien la ve, esta noche le sale carísima.",'complicidad',"Gossip, knows the man is in trouble."),
("Porque el que encuentra el haba… es el rey de la fiesta.",'revelacion',"Grand, mock royal announcement."),
("Con corona, con aplausos… y con la cuenta de todos.",'ironia',"Builds up the honors, then dry drop on the bill."),
("Así era en la Edad Media. Y cuentan que los más tacaños se la tragaban.",'humor',"Laughing inside at the cheapskates."),
("¿Cómo los frenaron?",'curiosidad',"Quick, playful question."),
("Con un haba de porcelana. ¡Crac! A ver quién se traga eso.",'orgullo',"Enjoys the sneaky solution, teasing dare at the end."),
("Siglos después, en México, el haba ya es el muñequito de la rosca de Reyes.",'asombro',"Connecting the dots, delighted."),
("Para muchos es el Niño Jesús, escondido para que Herodes no lo encuentre.",'ternura',"Warm and respectful, soft."),
("Pero la regla sigue viva: si te sale a ti… ¡pagas tú!",'sorpresa',"Points at the listener, triumphant."),
("Tamales para todos, el dos de febrero.",'complicidad',"Warm, already hungry."),
("Ah, por eso: cuando parten la rosca, todos cortan con miedo.",'miedo',"Mock fear, slow careful knife."),
("Y siempre hay alguien que…",'suspenso',"Leaves it hanging, knowing smile.")])}
def main(v):
    h,L=G[v];F=[]
    for i,(t,e,a) in enumerate(L):
        for f in N.dirige(t,e):f.update(plano=i,historia=h,actua=a);F.append(f)
    r=N.narra(F,'personaje',1);x=maestro.voz(r['x'],r['sr']);sr=r['sr'];x=np.concatenate([np.zeros(int(.12*sr)),x,np.zeros(int(.2*sr))]);T=[]
    print('perfil',r.get('perfil') or r['informe'].get('perfil'),'error',r['informe']['error_total'])
    for i,(t,_,_) in enumerate(L):
        q=[f for f in r['frases'] if f['plano']==i];T.append([round(.12+min(f['ini'] for f in q),3),round(.12+max(f['fin'] for f in q),3),t])
    sf.write(v+'.wav',x,sr);n=sr//30;e=[float(np.sqrt(np.mean(x[i:i+n]**2))) for i in range(0,len(x),n)];m=np.percentile(e,95);json.dump({'T':T,'env':[round(min(1,z/m),3) for z in e],'dur':len(x)/sr},open(v+'.json','w'),ensure_ascii=False);print(v,len(x)/sr,T)
if __name__=='__main__':main(sys.argv[1])
