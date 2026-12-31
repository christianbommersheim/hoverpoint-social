import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,bpy
from PIL import Image
i=bpy.data.images.load(os.path.abspath('hund.exr'));w,h=i.size;a=np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1]
print(w,h,a[...,:3].max(),a[a[...,3]>.9][:,:3].mean(0))
rgb=np.sqrt(np.clip(a[...,:3],0,4)/4);Image.fromarray((np.dstack([rgb,a[...,3]]).clip(0,1)*255+.5).astype('u1'),'RGBA').save('hund_bild.png')
