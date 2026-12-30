#!/usr/bin/env python3
"""Fichas de video. Uso: python3 sistema/fichas.py            → valida todas y rehace indice.json (luego commit + push)
Cada ficha es sistema/videos/<clave>.json; el motor en Cloudflare la carga en la base en menos de una hora."""
import json,glob,hashlib,os,sys
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'videos')
OBL=['titulo','tema','categoria','tipo_contenido','guion','primera_frase','tipo_gancho','duracion_s','palabras','escenas','voz','tipo_cierre','grupo','motor_version','fuentes','ganchos']
def main():
    ind,mal={},[]
    for p in sorted(glob.glob(D+'/*.json')):
        k=os.path.basename(p)[:-5]
        if k=='indice':continue
        t=open(p,encoding='utf-8').read();f=json.loads(t)
        if f.get('grupo')!='linea_base':
            falta=[c for c in OBL if f.get(c) in(None,'',[])]
            if falta:mal.append(f'{k}: falta {", ".join(falta)}')
            if len(f.get('ganchos') or [])<5:mal.append(f'{k}: menos de 5 ganchos')
        ind[k]=hashlib.sha256(t.encode()).hexdigest()[:16]
    json.dump(ind,open(D+'/indice.json','w'),indent=0);print(len(ind),'fichas');[print('ERROR',m) for m in mal];sys.exit(bool(mal))
if __name__=='__main__':main()
