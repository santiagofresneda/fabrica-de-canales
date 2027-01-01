"""Dirección emocional: decide la intención de cada frase. Orden de prioridad: etiqueta escrita en el guion → campo "emo" del plano → análisis automático.
Etiquetas: [INCRÉDULO] [DIVERTIDO] [INTRIGA]… y pausas [PAUSA BREVE] [PAUSA] [PAUSA LARGA]. Nunca se pronuncian."""
import re,unicodedata
sin=lambda s:unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode().strip()
# m: cuánto se mueve la mezcla de la voz base (viva, cálida, cercana) · k: cuánta personalidad · v: ritmo · p: pausa antes
EMO={'explicacion':dict(m=(0,0,0),k=1.12,v=1.03,p=0),'curiosidad':dict(m=(.12,0,.03),k=1.22,v=1.02,p=0),'intriga':dict(m=(-.10,.22,0),k=1.18,v=.95,p=.06),'suspenso':dict(m=(-.18,.32,0),k=1.18,v=.91,p=.12),
 'sorpresa':dict(m=(.30,-.10,0),k=1.32,v=1.03,p=0),'incredulidad':dict(m=(.24,-.05,0),k=1.30,v=.97,p=0),'asombro':dict(m=(.20,0,0),k=1.28,v=.96,p=.05),'humor':dict(m=(.16,-.05,.10),k=1.25,v=1.03,p=.10),
 'ironia':dict(m=(0,.08,.10),k=1.28,v=.97,p=.12),'revelacion':dict(m=(.10,.10,0),k=1.27,v=.96,p=.34),'complicidad':dict(m=(-.08,.12,.12),k=1.10,v=.98,p=.05)}
for _e,_b in dict(ternura='complicidad',asco='incredulidad',miedo='suspenso',reto='complicidad',instruccion='explicacion',frustracion='incredulidad',orgullo='humor',nostalgia='complicidad').items():EMO[_e]=EMO[_b]   # solo el personaje (actor.py) las actúa distinto
SIN={'incredulo':'incredulidad','incredula':'incredulidad','divertido':'humor','comico':'humor','gracioso':'humor','burla':'ironia','ironico':'ironia','misterio':'intriga','intrigado':'intriga','tension':'suspenso','sorprendido':'sorpresa','asombrado':'asombro','curioso':'curiosidad','explica':'explicacion','explicando':'explicacion','revela':'revelacion','complice':'complicidad','secreto':'complicidad','felicidad':'humor','miedo':'suspenso','duda':'incredulidad'}
PAU={'pausa breve':.28,'pausa':.5,'pausa larga':.8,'pausa dramatica':.6}
def clave(e):
    e=sin(e);e=SIN.get(e,e);return e if e in EMO else None
REG=[('revelacion',r'^(ah+[.…,]* ?¡?por eso)|\bpor eso\b.*!|la (razon|respuesta|culpa|verdad) (es|era)|resulta que (no|si|era)|en realidad|el secreto|se llama|lo invento|la culpable?'),
 ('suspenso',r'^(pero|y) (hay|habia) (un|algo)|nadie (sabia|sabe)|hasta que|de pronto|algo (raro|extrano)|entonces'),
 ('intriga',r'(lo mas (curioso|extrano|raro)|aqui viene|y aunque|pero (aqui|ahi)|ahi es donde|sin embargo|un pequeno problema)'),
 ('complicidad',r'(entre nos|te cuento|a ver|haz la prueba|intentalo|prueba|mirate|fijate|te imaginas|te ha pasado|a ti tambien)'),
 ('ironia',r'(claro que si|por supuesto|que casualidad|muy (logico|normal)|genial idea|suena absurdo)'),
 ('asombro',r'(\d|mil|millones?|billones?|increible|enorme|gigante|record)\b.*(!|millon|mil\b)|toda una'),
 ('humor',r'(pobre|calzon|panal|baba|pedo|eructo|moco|suegra|una por una|ni modo|ups)')]
def auto(f,i,n):
    s=sin(f)
    if i==n-1 and 'por eso' in s:return 'revelacion'
    if '¿' in f or '?' in f:
        if re.search(r'^(y )?(espera|como asi|en serio|que\?|este|esta)|esta\w* \w+ndo|de verdad',s):return 'incredulidad'
        return 'curiosidad' if i==0 or re.search(r'\b(por que|como|quien|que|cual|cuando|donde)\b',s) else 'complicidad'
    for e,r in REG:
        if re.search(r,s):return e
    if '!' in f:return 'sorpresa'
    if f.rstrip().endswith('…'):return 'suspenso'
    if len(s.split())<=5:return 'humor' if i else 'sorpresa'
    return 'explicacion'
def frases(t):return [x.strip() for x in re.split(r'(?<=[.?!…])\s+(?=[¿¡A-ZÁÉÍÓÚÑ\d"«])',t) if re.search(r'\w',x)]
def dirige(texto,emo=None):
    """texto con o sin etiquetas → [{'texto','emo','antes'}] (antes = pausa previa en segundos; None = la decide la emoción)"""
    r=[];e=None;pa=None
    for tr in re.split(r'(\[[^\]]+\])',texto.replace('...','…')):
        m=re.fullmatch(r'\[([^\]]+)\]',tr.strip())
        if m:
            q=sin(m[1])
            if q in PAU:pa=(pa or 0)+PAU[q]
            elif clave(q):e=clave(q)
            continue
        for f in frases(tr):r.append({'texto':f,'emo':e,'antes':pa});pa=None
        if tr.strip():e=None
    for f in r:f['dirigida']=bool(f['emo'] or clave(emo or ''))
    for i,f in enumerate(r):f['emo']=f['emo'] or clave(emo or '') or auto(f['texto'],i,len(r))
    return r
