# Recorte robusto: solo el verde MUY saturado es fondo (el reflejo verde en la cara es pálido y se conserva, neutralizado).
# Uso: python3 recortar_verde.py [tolerancia]  (poses en img/p_*.jpg -> .png). Si se come la cara, baja la tolerancia (22, 16).
import cv2,numpy as np,glob,sys
TOL=int(sys.argv[1]) if len(sys.argv)>1 else 0
for f in glob.glob('img/p_*.jpg')+glob.glob('pose*.jpg'):
    im=cv2.imread(f); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    bgs=int(np.median(hsv[:20,:,1])); bv=int(np.median(hsv[:20,:,2])); H=im.shape[0]; yy=np.arange(H)[:,None]; tol=(TOL if TOL else 38); vmin=np.where(yy>H*.86,60,bv-70)
    g=((abs(hsv[...,0].astype(int)-60)<18)&(hsv[...,1]>bgs-tol)&(hsv[...,2]>vmin)).astype(np.uint8)*255
    n,l,s,_=cv2.connectedComponentsWithStats(g)
    borde=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1])
    keep=np.array([i>0 and (i in borde or s[i,4]>(60 if 'bici' in f else 400)) for i in range(n)]); g=(keep[l]*255).astype(np.uint8)
    # halo: verde menos saturado pegado al fondo (2 px)
    a=cv2.GaussianBlur(cv2.erode(255-g,np.ones((3,3),np.uint8),iterations=2 if 'bici' not in f else 1),(5,5),0)
    n,l,s,_=cv2.connectedComponentsWithStats((a>60).astype(np.uint8)); k=1+np.argmax(s[1:,4]); a=a*cv2.dilate((l==k).astype(np.uint8),np.ones((5,5)))
    b,gg,r=cv2.split(im); gg=np.minimum(gg,((b.astype(int)+r)//2+6).clip(0,255)).astype(np.uint8)
    o=cv2.merge([b,gg,r,a]); ys,xs=np.where(a>20); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(f.replace('.jpg','.png'),o); print(f,o.shape,bgs)
c=[]
for f in sorted(glob.glob('img/p_*.png')+glob.glob('pose*.png')):
    o=cv2.imread(f,-1); s=500/o.shape[0]; o=cv2.resize(o,None,fx=s,fy=s); bg=np.full((500,620,3),(200,120,200),float)
    a=o[...,3:]/255.; w=min(620,o.shape[1]); bg[:,:w]=bg[:,:w]*(1-a[:,:w])+o[:,:w,:3]*a[:,:w]; c.append(bg)
cv2.imwrite('spr.jpg',np.hstack(c).astype(np.uint8))
