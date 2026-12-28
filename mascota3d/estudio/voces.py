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
 "Porque un día, en pleno verano…"]),

"dedos":("em_alex",[
 "Este hombre se tronó los dedos de una sola mano… durante cincuenta años.",
 "Siempre la izquierda. Nunca la derecha.",
 "Todo empezó con un regaño de su mamá:",
 "¡Si te truenas los dedos, te va a dar artritis!",
 "Él no discutió. Convirtió sus manos en un experimento.",
 "La izquierda truena dos veces al día. La derecha… solo mira.",
 "Diez años. Treinta. Cincuenta. ¡Más de treinta y seis mil truenos!",
 "¿Y qué truena ahí adentro? ¿El hueso?",
 "No: una burbuja de gas, en el líquido que lubrica el dedo.",
 "Entonces, ¿quedó arruinada la mano izquierda?",
 "Llega el día. Pone las dos manos, una junto a la otra…",
 "Cero artritis. ¡Las dos iguales!",
 "Y en otro estudio, con más de doscientas personas, tampoco hallaron relación.",
 "Hasta le dieron un premio Nobel… de broma. Y ahí gritó: ¡Mamá, estabas equivocada!",
 "¿Ya puedo dejar de comer brócoli?",
 "Ah, por eso…"]),
"rosca":("ef_dora",[
 "Un hombre encuentra un haba en su pan… y se la traga entera, a escondidas.",
 "Si alguien la ve, esta noche le sale carísima.",
 "Porque el que encuentra el haba… es el rey de la fiesta.",
 "Con corona, con aplausos… y con la cuenta de todos.",
 "Así era en la Edad Media. Y cuentan que los más tacaños se la tragaban.",
 "¿Cómo los frenaron?",
 "Con un haba de porcelana. ¡Crac! A ver quién se traga eso.",
 "Siglos después, en México, el haba ya es el muñequito de la rosca de Reyes.",
 "Para muchos es el Niño Jesús, escondido para que Herodes no lo encuentre.",
 "Pero la regla sigue viva: si te sale a ti… ¡pagas tú!",
 "Tamales para todos, el dos de febrero.",
 "Ah, por eso, cuando parten la rosca, todos cortan con miedo.",
 "Y siempre hay alguien que…"]),
"pasos":("em_alex",[
 "Casi medianoche, y este hombre no para de darle vueltas a su sofá.",
 "Le duelen los pies, pero no se acuesta: le faltan doscientos pasos para llegar a diez mil.",
 "¿Y quién le puso esa meta?",
 "El culpable está en Tokio, en los años sesenta.",
 "Es una fábrica de relojes, con un aparatito nuevo que cuenta pasos.",
 "Solo le falta un nombre que se venda.",
 "En japonés, diez mil se escribe así. ¿No parece alguien caminando?",
 "Listo: lo llamaron, medidor de diez mil pasos.",
 "Era un nombre, no una receta. ¡Pero medio mundo le hizo caso!",
 "Hasta que una científica de Harvard preguntó: ¿y de verdad son diez mil?",
 "Siguió durante años a casi diecisiete mil mujeres mayores.",
 "Las que más caminaban, vivían más. Pero cerca de siete mil quinientos pasos… la ventaja dejó de crecer.",
 "Ah, por eso: a este hombre no lo persigue la ciencia. Lo persigue un anuncio de los años sesenta.",
 "Alguien dígale que ya se puede acostar.",
 "Porque es casi medianoche, y…"])}
import sys
try:
    from guiones import G as G2;G.update(G2)
except ImportError:pass
for n,(v,fr) in G.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    out=[np.zeros(int(.15*24000))];T=[];t=.15
    for f in fr:
        a,sr=k.create(f,voice=v,speed=1.1,lang="es")
        i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-400):i[-1]+1200]
        g=(.12 if not f.endswith(('?','…')) else .22)+(.13 if n.startswith('largo') else 0)
        T.append([round(t,3),round(t+len(a)/sr,3),f]);out+= [a,np.zeros(int(g*sr))];t+=len(a)/sr+g
    x=np.concatenate(out+[np.zeros(int(.25*24000))]);sf.write(f"{n}.wav",x,24000)
    h=800;e=[float(np.sqrt(np.mean(x[i:i+h]**2))) for i in range(0,len(x),h)];m=np.percentile(e,95)
    # tiempos por palabra proporcionales a letras dentro de cada frase
    json.dump({"T":T,"env":[round(min(1,z/m),3) for z in e],"dur":len(x)/24000},open(f"{n}.json","w"),ensure_ascii=False)
    print(n,round(len(x)/24000,1),[(a,b) for a,b,_ in T])
