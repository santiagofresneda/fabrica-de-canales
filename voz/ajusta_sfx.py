"""Al cambiar de voz un storyboard, los efectos (segundos dentro del plano) se estiran con la duración nueva.  python3 ajusta_sfx.py viejo.json nuevo.json x.sb.json"""
import json,sys
a,b=[json.load(open(f))['T'] for f in sys.argv[1:3]];s=json.load(open(sys.argv[3]))
for i,p in enumerate(s['planos']):
    k=(b[i][1]-b[i][0])/(a[i][1]-a[i][0]);p['sfx']=[[x[0],round(x[1]*k,2),*x[2:]] for x in p.get('sfx') or []]
json.dump(s,open(sys.argv[3],'w'),ensure_ascii=False,indent=1)
