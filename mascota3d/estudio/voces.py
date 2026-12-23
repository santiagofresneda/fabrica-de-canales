import json,os,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser("~/kokoro/kokoro-v1.0.onnx"),os.path.expanduser("~/kokoro/voices-v1.0.bin"))
G={
"bola":("em_alex",[
 "¡Feliz Año Nuevo!… y a la gente le llueve ceniza caliente.",
 "Son los fuegos artificiales de un rascacielos.",
 "Y por culpa de esa ceniza, hoy medio mundo mira caer una bola.",
 "Primero, la ciudad dijo: ¡fuegos prohibidos!",
 "Pero el dueño del rascacielos ya había prometido una gran fiesta.",
 "¿Y ahora qué lanza?",
 "Nada. Esta vez… va a bajar algo.",
 "Una bola de hierro y madera, de trescientos kilos, con cien luces.",
 "¿Y por qué una bola?",
 "Porque en los puertos, a una hora exacta caía una bola, y los barcos ponían su reloj.",
 "Así que, la última noche de mil novecientos siete, la bajaron con cuerdas.",
 "¡Y a medianoche, la gente enloqueció!",
 "Ah, por eso millones miran caer una bola cada Año Nuevo.",
 "Así que, cuando den las doce…"]),
"diciembre":("ef_dora",[
 "Diciembre te está mintiendo.",
 "Su nombre significa décimo… ¡pero es el mes doce!",
 "Y no miente solo.",
 "Septiembre viene de siete. Octubre, de ocho. Noviembre, de nueve.",
 "¡Todos están corridos dos puestos!",
 "¿Quién movió los meses?",
 "Los romanos.",
 "Según la tradición, su primer calendario empezaba en marzo y solo tenía diez meses.",
 "¿Y el invierno?",
 "Ni lo contaban. Unos sesenta días… sin nombre.",
 "Hasta que, cuenta la leyenda, un rey les inventó dos meses: enero y febrero.",
 "Con el tiempo, el año pasó a empezar en enero.",
 "Los demás se corrieron… y nadie les cambió el nombre.",
 "Ah, por eso, diciembre te está mintiendo."]),
"helado":("em_alex",[
 "Un mordisco de helado… y la cabeza te explota.",
 "¿Se te congeló el cerebro?",
 "No. El frío solo tocó tu paladar. Entonces, ¿por qué te duele la cabeza?",
 "Para atrapar al culpable, unos científicos provocaron ese dolor… a propósito.",
 "Unos voluntarios tomaron agua helada, directo al paladar.",
 "Y mientras tanto, les espiaban las arterias de la cabeza.",
 "Justo antes del dolor… ¡una arteria se ensanchó de golpe!",
 "Entró un chorro de sangre caliente.",
 "¿Para qué? Sospechan que es una alarma: ¡que no se enfríe el cerebro!",
 "Pero tanta sangre de golpe aprieta. Y eso duele.",
 "La arteria se cerró… y el dolor se fue.",
 "Ah, por eso: no se te congela el cerebro. Tu cuerpo intenta calentarlo.",
 "¿Otro mordisco?"]),
"uvas":("ef_dora",[
 "En pleno verano, un agricultor les pone ropa a sus uvas.",
 "Racimo por racimo… con una bolsa de papel.",
 "Los vecinos creen que se volvió loco.",
 "Pero él tiene un enemigo: una polilla que se come la cosecha.",
 "Es mil novecientos veinte, en Alicante, España.",
 "¡Y la bolsa funciona! La polilla no puede entrar.",
 "Entonces pasa algo que nadie esperaba.",
 "Sin sol directo, las uvas maduran más lento. Mucho más lento.",
 "Llega el otoño. Las demás ya se acabaron…",
 "¡y las suyas siguen frescas, con la piel finita!",
 "Listas justo para diciembre.",
 "Ah, por eso hay uvas frescas para las doce campanadas.",
 "Porque un día, en pleno verano…"])}
import sys
for n,(v,fr) in G.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    out=[np.zeros(int(.15*24000))];T=[];t=.15
    for f in fr:
        a,sr=k.create(f,voice=v,speed=1.1,lang="es")
        i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-400):i[-1]+1200]
        g=.12 if not f.endswith(('?','…')) else .22
        T.append([round(t,3),round(t+len(a)/sr,3),f]);out+= [a,np.zeros(int(g*sr))];t+=len(a)/sr+g
    x=np.concatenate(out+[np.zeros(int(.25*24000))]);sf.write(f"{n}.wav",x,24000)
    h=800;e=[float(np.sqrt(np.mean(x[i:i+h]**2))) for i in range(0,len(x),h)];m=np.percentile(e,95)
    # tiempos por palabra proporcionales a letras dentro de cada frase
    json.dump({"T":T,"env":[round(min(1,z/m),3) for z in e],"dur":len(x)/24000},open(f"{n}.json","w"),ensure_ascii=False)
    print(n,round(len(x)/24000,1),[(a,b) for a,b,_ in T])
