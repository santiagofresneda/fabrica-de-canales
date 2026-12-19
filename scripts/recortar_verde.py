import cv2, numpy as np
for n in ("poseA","poseB"):
    im=cv2.imread(n+".jpg"); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    g=cv2.inRange(hsv,(40,90,70),(85,255,255))
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    a=255-g; a=cv2.erode(a,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(5,5),0)
    b,gg,r=cv2.split(im); gg=np.minimum(gg,np.maximum(b,r)).astype(np.uint8)  # quitar reflejo verde
    out=cv2.merge([b,gg,r,a]); ys,xs=np.where(a>20)
    out=out[ys.min():ys.max()+1, xs.min():xs.max()+1]; cv2.imwrite(n+".png",out); print(n,out.shape)
