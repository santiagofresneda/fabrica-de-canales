# miniatura.py <video> "TEXTO 1" "TEXTO *2" "archivo" x0 y0 ancho  (usa foto_<video>.jpg, sacada con: corto.py <video> foto <segundo>)
import sys,cv2,os,numpy as np
sys.path.insert(0,os.environ.get('REPO','/home/claude/fabrica-de-canales')+'/scripts')
import motor3d as M
M.formato(True);M.W,M.H=1080,1920;V,a,b,o=sys.argv[1:5];x0,y0,w0=map(int,sys.argv[5:8]);h=int(w0*16/9);f=cv2.imread(f'foto_{V}.jpg')
f=cv2.resize(f[y0:y0+h,x0:x0+w0],(1080,1920),interpolation=cv2.INTER_CUBIC);f[1220:]=(f[1220:]*(1-np.linspace(0,.6,700)[:,None,None])).astype(np.uint8)
for j,l in enumerate((a,b)):
    fo=M.fnt(165);w=[(q.replace('*',''),q[0]=='*') for q in l.split(' ')];ws=[fo.getlength(q) for q,_ in w];tot=sum(ws)+40*(len(w)-1);k=min(1.0,980/tot);x=-tot/2
    for (q,c),wd in zip(w,ws):M.blit(f,M.texto(q,165,M.AM if c else M.BL),540+(x+wd/2)*k,1460+j*190,k);x+=wd+40
cv2.imwrite(o+'.jpg',f,[1,92])
