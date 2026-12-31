"""Convierte un texto escrito en texto para ser DICHO (español latino): números, fechas, unidades, siglas, marcas y extranjerismos.
normaliza(texto) → texto hablado, con ortografía normal (sirve para alinear y transcribir).  fonetica(texto) → solo para el motor: seseo y ajustes.
El diccionario se amplía en pronunciacion.json: {"palabra": "como se dice"}."""
import re,json,os
AQ=os.path.dirname(os.path.abspath(__file__))
U='cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split()
D=['','','','treinta','cuarenta','cincuenta','sesenta','setenta','ochenta','noventa'];C=['','ciento','doscientos','trescientos','cuatrocientos','quinientos','seiscientos','setecientos','ochocientos','novecientos']
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
ORD={1:'primer',2:'segund',3:'tercer',4:'cuart',5:'quint',6:'sext',7:'séptim',8:'octav',9:'noven',10:'décim'}
def numero(n,gen='m'):
    """gen: m = uno al final; a = apócope masculino (un, veintiún); f = femenino"""
    if n<0:return 'menos '+numero(-n,gen)
    def c3(n,g):
        if n==100:return 'cien'
        r=[]
        if n>=100:x=C[n//100];r.append(x[:-2]+'as' if g=='f' and n>=200 else x);n%=100
        if n:
            if n<30:x=U[n]
            else:x=D[n//10]+(' y '+U[n%10] if n%10 else '')
            if n%10==1 and n!=11:x={'a':x[:-3]+('ún' if n==21 else 'un'),'f':x[:-1]+'a'}.get(g,x)
            r.append(x)
        return ' '.join(r)
    if n==0:return 'cero'
    r=[];mm,n=divmod(n,10**12)
    if mm:r.append('un billón' if mm==1 else numero(mm,'a')+' billones')
    m,n=divmod(n,10**6)
    if m:r.append('un millón' if m==1 else numero(m,'a')+' millones')
    k,n=divmod(n,1000)
    if k:r.append('mil' if k==1 else c3(k,'f' if gen=='f' else 'a')+' mil')
    if n:r.append(c3(n,gen))
    return ' '.join(r)
UN={'km/h':('kilómetro por hora','kilómetros por hora'),'m/s':('metro por segundo','metros por segundo'),'km':('kilómetro','kilómetros'),'cm':('centímetro','centímetros'),'mm':('milímetro','milímetros'),'m²':('metro cuadrado','metros cuadrados'),'m2':('metro cuadrado','metros cuadrados'),'km²':('kilómetro cuadrado','kilómetros cuadrados'),'m³':('metro cúbico','metros cúbicos'),'m':('metro','metros'),'kg':('kilo','kilos'),'mg':('miligramo','miligramos'),'g':('gramo','gramos'),'ml':('mililitro','mililitros'),'mL':('mililitro','mililitros'),'l':('litro','litros'),'L':('litro','litros'),'°C':('grado','grados'),'ºC':('grado','grados'),'°':('grado','grados'),'dB':('decibel','decibeles'),'Hz':('hercio','hercios'),'kHz':('kilohercio','kilohercios'),'kWh':('kilovatio hora','kilovatios hora'),'kW':('kilovatio','kilovatios'),'W':('vatio','vatios'),'V':('voltio','voltios'),'GB':('giga','gigas'),'MB':('mega','megas'),'min':('minuto','minutos'),'s':('segundo','segundos'),'seg':('segundo','segundos'),'h':('hora','horas'),'hz':('hercio','hercios'),'ha':('hectárea','hectáreas'),'t':('tonelada','toneladas')}
FEM={'hora','hectárea','tonelada'}
LET=dict(zip('ABCDEFGHIJKLMNÑOPQRSTUVWXYZ','a be ce de e efe ge hache i jota ka ele eme ene eñe o pe cu erre ese te u uve doble-u equis ye zeta'.split()));LET['W']='doble u'
ABR={'EE. UU.':'Estados Unidos','EE.UU.':'Estados Unidos','EE UU':'Estados Unidos','Dr.':'doctor','Dra.':'doctora','Sr.':'señor','Sra.':'señora','Ud.':'usted','Uds.':'ustedes','etc.':'etcétera','p. ej.':'por ejemplo','vs.':'contra','a. C.':'antes de Cristo','a.C.':'antes de Cristo','d. C.':'después de Cristo','d.C.':'después de Cristo','aprox.':'aproximadamente','n.º':'número','N.º':'número','No.':'número','pág.':'página'}
def dicc():
    p=os.path.join(AQ,'pronunciacion.json');return json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
def _val(s):
    """'10.000'→10000 ; '3,5'→(3,'5','coma') ; '3.5'→(3,'5','punto')"""
    if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?',s):a,_,b=s.partition(',');return int(a.replace('.','')),b,'coma'
    if re.fullmatch(r'\d{1,3}(,\d{3})+(\.\d+)?',s) and not re.fullmatch(r'\d{1,3},\d{3}',s):a,_,b=s.partition('.');return int(a.replace(',','')),b,'punto'
    if ',' in s:a,_,b=s.partition(',');return int(a),b,'coma'
    if '.' in s:a,_,b=s.partition('.');return int(a),b,'punto'
    return int(s),'',''
def _dice(s,gen='m'):
    a,b,p=_val(s)
    if not b:return numero(a,gen)
    q=('cero '*(len(b)-len(b.lstrip('0'))))+(numero(int(b)) if b.strip('0') else '');return numero(a)+f' {p} '+q.strip()
N=r'\d[\d.,]*\d|\d'
def normaliza(t,extra=None):
    t=re.sub(r'\[[^\]\d]{2,40}\]|\{[^}]*\}|<[^>]{1,12}>',' ',t);t=re.sub(r'https?://\S+|[*#_|~^`]+',' ',t);t=t.replace('...','…')
    for k,v in sorted(ABR.items(),key=lambda x:-len(x[0])):t=re.sub(r'(?<!\w)'+re.escape(k),v,t)
    d={**dicc(),**(extra or {})}
    for k,v in sorted(d.items(),key=lambda x:-len(x[0])):t=re.sub(r'(?<!\w)'+re.escape(k)+r'(?!\w)',v,t,flags=0 if k.isupper() or any(c.isdigit() for c in k) else re.I)
    t=re.sub(r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b',lambda m:f"{'primero' if int(m[1])==1 else numero(int(m[1]))} de {MES[int(m[2])-1]} de {numero(int(m[3]))}" if 1<=int(m[2])<=12 else m[0],t)
    t=re.sub(r'\b1 de ('+'|'.join(MES)+')',r'primero de \1',t)
    def hora(m):
        h,mi=int(m[1]),int(m[2]);h2=h-12 if h>12 else (12 if h==0 else h);s=numero(h2,'f');s+=' en punto' if mi==0 and not m[3] else '' if mi==0 else ' y cuarto' if mi==15 else ' y media' if mi==30 else ' y '+numero(mi)
        ap=(m[3] or '').lower().replace('.','').replace(' ','').replace('\u00a0','');return s+(' de la mañana' if ap=='am' or (not ap and 0<h<12 and False) else ' de la tarde' if ap=='pm' and h2 not in(8,9,10,11) else ' de la noche' if ap=='pm' else '')
    t=re.sub(r'\b([01]?\d|2[0-3]):([0-5]\d)(?:\s*([ap]\.?\s?m\.?))?',hora,t)
    t=re.sub(r'\b(\d{1,2})\s*([ap])\.?\s?m\b\.?',lambda m:numero(int(m[1]),'f')+(' de la mañana' if m[2]=='a' else ' de la tarde' if int(m[1]) in(12,1,2,3,4,5,6,7) else ' de la noche'),t)
    t=re.sub(r'(?:US\$|USD\s?)\s?('+N+')',lambda m:_dice(m[1],'a')+' dólares',t);t=re.sub(r'\$\s?('+N+r')(\s+(?:millones|millón|mil)\b)?',lambda m:_dice(m[1],'a')+(m[2] or '')+(' de' if 'illon' in (m[2] or '') or 'illón' in (m[2] or '') else '')+' pesos',t);t=re.sub(r'('+N+r')\s?€|€\s?('+N+')',lambda m:_dice(m[1] or m[2],'a')+' euros',t)
    t=re.sub(r'(?<=\d)\s?[-–]\s?(?=\d)',' a ',t);t=re.sub(r'(?<!\w)[-−](?=\d)','menos ',t);t=re.sub(r'\+(?=\s?\d)','más ',t)
    t=re.sub(r'\b(\d)/(\d{1,2}) partes\b',lambda m:numero(int(m[1]),'f')+' '+{2:'segundas',3:'terceras',4:'cuartas',5:'quintas',10:'décimas'}.get(int(m[2]),numero(int(m[2]))+'avas')+' partes',t)
    t=re.sub(r'('+N+r')\s?%',lambda m:('cien' if m[1]=='100' else _dice(m[1]))+' por ciento',t)
    fr={(1,2):'la mitad',(1,3):'un tercio',(2,3):'dos tercios',(1,4):'un cuarto',(3,4):'tres cuartos',(1,5):'un quinto',(1,10):'una décima parte'}
    t=re.sub(r'\b(\d{1,2})/(\d{1,3})\b',lambda m:fr.get((int(m[1]),int(m[2])),numero(int(m[1]))+' de cada '+numero(int(m[2]))),t)
    t=t.replace('½',' y medio').replace('¼',' un cuarto').replace('¾',' tres cuartos')
    def uni(m):
        s,p=UN[m[2]];a,b,_=_val(m[1]);u=s if a==1 and not b else p;g='f' if s.split()[0] in FEM else 'a';return _dice(m[1],g)+' '+u
    t=re.sub(r'(?<![\w.,])('+N+r')\s?('+'|'.join(re.escape(k) for k in sorted(UN,key=len,reverse=True))+r')(?![\w²³/])',uni,t)
    def ordi(m):
        n=int(m[1]);f=m[2] in('ª','a')
        if n in ORD:return ORD[n]+('a' if f else ('' if n in(1,3) and m[3] else 'o'))+(m[3] or '')
        return numero(n)+(m[3] or '')
    t=re.sub(r'\b(\d{1,2})\.?(º|ª|°(?=\s[a-z]))(\s(?=\w))?',ordi,t)
    t=re.sub(r'\bsiglo\s+([IVXL]+)\b',lambda m:'siglo '+numero(_rom(m[1])),t);t=re.sub(r'\b([A-ZÁÉÍÓÚ][a-záéíóúñ]+)\s+(X{0,2}(?:IX|IV|V?I{0,3}))\b(?=\W|$)',lambda m:m[1]+' '+(('segundo','tercero','cuarto','quinto','sexto','séptimo','octavo','noveno','décimo')[_rom(m[2])-2] if 2<=_rom(m[2])<=10 else numero(_rom(m[2]))) if m[2] and len(m[2])>1 or m[2]=='V' else m[0],t)
    def num(m):
        sig=m.string[m.end():m.end()+30];w=re.match(r'\s+([a-záéíóúñ]+)',sig);g='m'
        if w:g='f' if re.search(r'(as|iones|dades|mujeres|veces|noches|partes|clases|calles|naves|aves|leyes|paredes|imágenes)$',w[1]) and w[1] not in('días','mapas','problemas','sistemas','planetas','temas','programas') else 'f' if m[0]=='1' and w[1][-1]=='a' and w[1] not in('día','mapa','problema','planeta') else 'a' if re.search(r's$',w[1]) or w[1] in('mil','millones') or m[0]=='1' else 'm'
        return _dice(m[0],g)
    t=re.sub(N,num,t)
    t=re.sub(r'\b([A-ZÑ]{2,6})s?\b',lambda m:m[0].lower() if re.search(r'[AEIOU]',m[1]) and re.fullmatch(r'(?:[^AEIOU]?[AEIOU][^AEIOU]?){1,4}',m[1]) and len(m[1])>=3 else ' '.join(LET[c] for c in m[1]),t) if not t.isupper() else t.lower()
    t=t.replace('&',' y ').replace('=',' igual a ').replace('+',' más ').replace('@',' arroba ').replace('/',' ').replace('°',' grados ').replace('—',', ').replace('–',', ')
    t=re.sub(r'[«»“”"()\[\]{}]','',t);t=re.sub(r'\s+([,.;:!?…])',r'\1',t);return re.sub(r'\s+',' ',t).strip()
def _rom(s):
    v={'I':1,'V':5,'X':10,'L':50,'C':100};r=0
    for i,c in enumerate(s):r+=-v[c] if i+1<len(s) and v[s[i+1]]>v[c] else v[c]
    return r
def fonetica(t):
    """Seseo latino para motores que leen letras: z→s, ce/ci→se/si. Los subtítulos nunca usan este texto."""
    t=re.sub(r'cc(?=[eiéí])','cs',t);t=re.sub(r'(?<=s)c(?=[eiéí])','',t);t=re.sub(r'c(?=[eiéí])','s',t);t=re.sub(r'C(?=[eiéí])','S',t);t=re.sub(r'z','s',t);t=re.sub(r'Z','S',t);return t
if __name__=='__main__':
    import sys;x=normaliza(' '.join(sys.argv[1:]));print(x);print(fonetica(x))
