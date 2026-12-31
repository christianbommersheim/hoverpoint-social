import cv2,numpy as np,sys
for a,b,k in(('t4','Schreibtisch',1.0),('t3','Projektor',1.0),('b4','Bergsee',1.16)):
    i=cv2.imread(a+'.png').astype('f4')/255;i=cv2.resize(i,(1920,804),interpolation=cv2.INTER_LANCZOS4);h=np.clip(i-.72,0,1);i=i+cv2.GaussianBlur(h,(0,0),22)*.55;i=(i-.5)*k+.5;l=i.mean(-1,keepdims=True);i=l+(i-l)*1.10;y,x=np.ogrid[-1:1:804j,-1:1:1920j];i=i*(1-.22*np.clip(x**2*.7+y**2*.4,0,1.2))[...,None];i=i+cv2.GaussianBlur(np.random.default_rng(1).standard_normal((804,1920)).astype('f4'),(0,0),.6)[...,None]*.012
    cv2.imwrite(f'/home/claude/aus/Neuer-Look_{b}.jpg',np.clip(i*255,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,93])
