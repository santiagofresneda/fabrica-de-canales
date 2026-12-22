import json,os,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser("~/kokoro/kokoro-v1.0.onnx"),os.path.expanduser("~/kokoro/voices-v1.0.bin"))
G={
"bola":("em_alex",[
 "En la azotea de un rascacielos, un hombre lanza fuegos artificiales.",
 "Abajo, a la gente le llueve ceniza caliente.",
 "Es Año Nuevo en Nueva York, a principios del siglo veinte.",
 "Y la ciudad dice: ¡prohibido!",
 "Pero el dueño del edificio ya había prometido una gran fiesta.",
 "¿Y ahora qué lanza?",
 "Nada. Esta vez… va a bajar algo.",
 "Una bola de hierro y madera, de trescientos kilos, con cien bombillos.",
 "¿Y por qué una bola?",
 "Porque en los puertos ya las usaban: al caer la bola, los barcos ponían su reloj en hora.",
 "Así que, la medianoche de mil novecientos siete, la bajaron con cuerdas.",
 "¡Y la gente enloqueció!",
 "Ah, por eso millones miran caer una bola cada Año Nuevo.",
 "Todo porque, en la azotea de un rascacielos…"]),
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
 "No. Tu cerebro ni se enteró del frío.",
 "En dos mil doce, unos científicos quisieron atrapar ese dolor.",
 "Pusieron a voluntarios a tomar agua helada, con el pitillo apuntando al paladar.",
 "Y mientras tanto, les espiaban las arterias de la cabeza.",
 "Justo antes del dolor… ¡una arteria se ensanchó de golpe!",
 "Entró un chorro de sangre caliente.",
 "¿Para qué? Sospechan que es una alarma: ¡calienten el cerebro, ya!",
 "Pero tanta sangre de golpe aprieta. Y eso duele.",
 "La arteria se cerró… y el dolor se fue.",
 "Ah, por eso: no se te congela el cerebro. Tu cuerpo lo está calentando.",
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
for n,(v,fr) in G.items():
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
