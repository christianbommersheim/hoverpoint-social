import sys,numpy as np
from PIL import Image,ImageFilter,ImageEnhance
for i,(a,b) in enumerate(zip(sys.argv[1::2],sys.argv[2::2])):
    im=Image.open(a).convert('RGB');p=np.asarray(im).astype(np.float32)/255
    w=np.percentile(p.max(2),97.5);p=np.clip((p-.022)/(w*1.0-.022)*.965,0,1.2);p=np.where(p>.9,.9+(1-np.exp(-(p-.9)/.1))*.1,p)
    p=p+.10*(p-.5)*4*p*(1-p)
    h,wd=p.shape[:2];y,x=np.mgrid[0:h,0:wd];r=np.hypot((x/wd-.5)/.72,(y/h-.5)/.72);p*=(1-.20*np.clip(r-.35,0,1)**2*2)[...,None]
    im=Image.fromarray((np.clip(p,0,1)*255).astype(np.uint8));im=ImageEnhance.Color(im).enhance(1.12).filter(ImageFilter.UnsharpMask(1.1,70,2));im.save(b,quality=94)
