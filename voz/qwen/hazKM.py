from dirige import *
A=Actor()
base="Young Latin American man telling a close friend something absurd. "
K=[dict(t="A ver, espera. ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano?",i=base+"Dry, skeptical disbelief, eyebrow raised, amused.",p=dict(ritmo=16,tono=1,rango=10)),
 dict(t="¿Y la otra? Casi intacta.",i=base+"Deadpan punchline: low, flat, slow.",p=dict(ritmo=12,tono=-2,rango=8)),
 dict(t="¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis.",i=base+"Lowers his voice, complicit, sharing gossip, mocking gently.",p=dict(ritmo=17,tono=-1,rango=9)),
 dict(t="Y el hombre, decidió comprobarlo.",i=base+"Ironic mock admiration, slow and dry.",p=dict(ritmo=13,tono=-1,rango=9)),
 dict(t="Después de cincuenta años, ¿qué encontró? Ninguna diferencia aparente entre sus manos.",i=base+"Builds suspense, then reveals with dry amusement.",p=dict(ritmo=14,tono=0,rango=11)),
 dict(t="O sea, cincuenta años de investigación científica, para poder decirle a su mamá: ¿Viste?",i=base+"Elegant sarcasm, enjoying the joke, smiling.",p=dict(ritmo=15,tono=0,rango=13)),
 dict(t="Ah, por eso.",i=base+"Quiet satisfied realization, smirking.",p=dict(ritmo=9,tono=-2,rango=9))]
M=[dict(t="A ver, ¡espera! ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano?",i=base+"Just found out, genuinely stunned, energetic, words tumbling out.",p=dict(ritmo=18,tono=4,rango=13)),
 dict(t="¿Y la otra? Casi intacta.",i=base+"Curious question, then a dry deadpan punchline.",p=dict(ritmo=12,tono=-1,rango=11)),
 dict(t="¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis.",i=base+"Leans in, lowers his voice, complicit, quick.",p=dict(ritmo=18,tono=0,rango=10)),
 dict(t="¡Y el hombre decidió comprobarlo!",i=base+"Amused disbelief, trying not to laugh.",p=dict(ritmo=15,tono=3,rango=12)),
 dict(t="Después de cincuenta años, ¿qué encontró?",i=base+"Slows down, suspense.",p=dict(ritmo=12,tono=0,rango=10)),
 dict(t="Ninguna diferencia aparente entre sus manos.",i=base+"The reveal: clear, delighted, emphasis on ninguna.",p=dict(ritmo=13,tono=1,rango=12)),
 dict(t="O sea, cincuenta años de investigación científica para poder decirle a su mamá: ¿Viste?",i=base+"Clever irony, enjoying the joke, audible smile.",p=dict(ritmo=16,tono=2,rango=14)),
 dict(t="Ah, ¡por eso!",i=base+"Small satisfying discovery, warm and amused, pitch falls at the end.",p=dict(ritmo=9,tono=0,rango=12))]
import os
if not os.path.exists('q/j/M.pkl'):A.actua(M,4,7,'M',fijo=[2,2,2,1,1,1,1])
if not os.path.exists('q/j/K.pkl'):A.actua(K,3,80,'K')
# firma: tres intenciones, oyendo el final de M
ctx=pickle.load(open('q/j/M.pkl','rb'))[:-1][-2:]
F={'descubrimiento':dict(t='¡Ah, por eso!',i='Sudden delighted realization, it just clicked. Bright, smiling, amused.',p=dict(tono=4,rango=13,ritmo=10)),
'sarcasmo':dict(t='Ah. Por eso.',i='Dry subtle sarcasm, deadpan, unimpressed, slow.',p=dict(tono=-3,rango=6,ritmo=8)),
'complice':dict(t='Ah, por eso.',i='Quiet complicit revelation to a friend, warm, low voice, half smile.',p=dict(tono=-1,rango=10,ritmo=9,nivel=-26))}
for j,(k,b) in enumerate(F.items()):
    if os.path.exists(f'q/j/firma_{k}.wav'):continue
    C=A.bloque(b,ctx,5,300+j)
    for r,c in enumerate(C[:2]):sf.write(f'q/j/firma_{k}{"" if r==0 else "_alt"}.wav',A.oye([c[1]],ctx),24000)
    print('firma',k,'→',round(C[0][0],2),flush=True)
LT="A ver, ¡espera! ¿Este tipo se pasó cincuenta años tronándose los dedos, de una sola mano? ¿Y la otra? Casi intacta. ¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis. ¡Y el hombre decidió comprobarlo! Después de cincuenta años, ¿qué encontró? Ninguna diferencia aparente entre sus manos. O sea, ¡cincuenta años de investigación científica para poder decirle a su mamá: ¿Viste?! Ah, por eso."
LI="Completely spontaneous, relaxed chat between friends, unpredictable. He speeds up when excited, slows down for the joke, mumbles a little, emphasizes odd words, amused and ironic. Not reading, not announcing."
for sd in range(41,46):
    if os.path.exists(f'q/j/L_{sd}.wav'):continue
    c=A.cod(LT,LI,[],sd,temperature=1.1,subtalker_temperature=.9);sf.write(f'q/j/L_{sd}.wav',A.oye([c]),24000);suelta();print('L',sd,flush=True)

