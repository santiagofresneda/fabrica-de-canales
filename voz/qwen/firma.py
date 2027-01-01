from dirige import *
A=Actor();ctx=pickle.load(open('q/j/M.pkl','rb'))[:-1][-2:]
F={'descubrimiento':(['¡Aaaaah! ¡Por esooo!','¡Ahhhhh, por esoooo!'],'Long drawn-out "Aaaah" of sudden delighted realization, rising then falling, big smile, then stretches "por esooo" with satisfaction.',dict(tono=3,rango=14)),
'sarcasmo':(['Aaaaah. Por esooo.','Ahhhhh, por esoooo.'],'Long drawn-out sarcastic "Aaaah", low and mocking, then slowly stretches "por esooo", deadpan, amused.',dict(tono=-2,rango=9)),
'complice':(['Aaaaah, por esooo.','Ahhhh… por esoooo.'],'Long warm drawn-out "Aaaah" of complicit revelation to a friend, lowering his voice, smiling, stretching "por esooo".',dict(tono=0,rango=11))}
for j,(k,(Ts,i,p)) in enumerate(F.items()):
    R=[]
    for h,t in enumerate(Ts):
        for n in range(4):
            c=A.cod(t,i,ctx,7000+100*j+10*h+n,max_new_tokens=70);w=A.oye([c],ctx,True);suelta()
            if len(w)<9600:continue
            q=mide(w);_,o=oido.oye(U(w),48000);r=oido.compara('Ah, por eso.',o)
            nota=r['error']*12+abs(q['habla']-2.0)*3+abs(q['tono']-p['tono'])/2+abs(q['rango']-p['rango'])/4+(3 if len(c)>=69 else 0)
            f=f'q/j/f2_{k}_{h}{n}';sf.write(f+'.wav',w,24000);torch.save((t,c),f+'.pt');R.append(nota);print(k,h,n,'nota',round(nota,1),'habla',round(q['habla'],2),'tono',round(q['tono'],1),'rango',round(q['rango'],1),'sube',round(q['sube'],1),'tok',len(c),'|',o,flush=True)
