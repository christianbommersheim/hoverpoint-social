import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as D
W,H=2160,2700;r=np.random.default_rng(11)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
n=lambda s,a:(lambda q:a*q/np.abs(q).max())(np.array(Image.fromarray(G(r.normal(size=(H//4,W//4)),s/4).astype(np.float32)).resize((W,H),3)))
dx,dy=(x-1090)/870,(y-1440)/985
f=(np.abs(dx)**2.6+np.abs(dy)**2.6)**(1/2.6)-1+n(110,.12)+n(34,.045)+n(9,.014)+n(4,.006)
loch=f<0
d=D(~loch)
rand=26+n(60,24)+n(10,9)+n(4,5)          # weisse Papierfaser am Riss
a=Image.open('d/d3p.png').convert('RGB');p=np.array(a).astype(np.float32)
m=np.clip((rand-d)/3,0,1)[...,None]
faser=(247+n(3,9)-np.clip(6-d,0,6)*3)[...,None]
p=p*(1-m)+faser*m
al=np.where(loch,0,255)
al=G(al.astype(np.float32),.8)
Image.fromarray(np.dstack([np.clip(p,0,255),al]).astype(np.uint8)).save('d/d3loch.png')
np.save('d/dist.npy',d[::4,::4].astype(np.float32))
