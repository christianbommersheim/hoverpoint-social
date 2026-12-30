# Regen in drei Tiefen, zwei Blitze, Kamerafahrt-Nässe über die Sturmbilder von Film D (168-372)
import os,shutil,numpy as np
from PIL import Image,ImageDraw,ImageFilter
S='/home/claude/w/v4/fr/d/';O='/home/claude/w/v4/frk/d/';os.makedirs(O,exist_ok=True);W,H=720,1280
r=np.random.default_rng(7);L=[(480,34,50,1,40,0),(210,72,88,1,62,0),(46,190,150,3,54,2.2)];P=[r.random((n,3)) for n,*_ in L]
def bolt(seed,x0,y1):
    q=np.random.default_rng(seed);m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    def go(x,y,yend,w,a,dep):
        pts=[(x,y)]
        while y<yend:y+=q.uniform(9,26);x+=q.normal(0,13)+ (a*6);pts.append((x,y));
        d.line(pts,fill=255 if dep==0 else 150,width=w,joint='curve')
        if dep<2:
            for _ in range(4-dep*2):
                i=q.integers(2,max(3,len(pts)-3));go(*pts[i],pts[i][1]+q.uniform(80,260),max(1,w-2),a+q.choice([-1.3,1.3]),dep+1)
    go(x0,-10,y1,6,0,0);a=np.asarray(m,float)/255;g=lambda s:np.asarray(m.filter(ImageFilter.GaussianBlur(s)),float)/255;return a+g(3)*1.2+g(14)*1.8+g(60)*2.2
B={12.0:bolt(3,500,850),12.17:bolt(5,470,850),13.35:bolt(8,120,840),14.3:bolt(11,250,850),14.45:bolt(21,560,845)}
for i in range(713):
    f=f'd{i:04d}.jpg';t=i/24
    if not 168<=i<=372:
        if not os.path.exists(O+f):shutil.copy(S+f,O+f)
        continue
    a=np.asarray(Image.open(S+f).convert('RGB'),float)/255
    if i>=264:
        for t0,b in B.items():
            if t>=t0-.001 and t<t0+.5:
                k=np.exp(-(t-t0)*8)*(1 if (i%3)!=1 or t-t0<.06 else .35);mask=np.clip((868-np.arange(H))/50,0,1)[:,None];a=1-(1-a)*(1-np.clip(b*k*mask,0,1)[...,None]*np.array([.86,.92,1.]))
    for (n,ln,v,w,al,bl),p in zip(L,P):
        m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);y=(p[:,1]*(H+400)+i*v*(.9+.2*p[:,2]))%(H+400)-200;x=(p[:,0]*(W+300)-(y+200)*.2+i*3)%(W+300)-150
        for X,Y,q in zip(x,y,p[:,2]):d.line([(X,Y),(X-ln*.2*(.7+.6*q),Y+ln*(.7+.6*q))],fill=int(al*(.5+.8*q)),width=w)
        k=np.asarray(m.filter(ImageFilter.GaussianBlur(.6+bl)),float)[...,None]/255;a=a+(np.array([.78,.85,.92])-a)*k
    Image.fromarray((a.clip(0,1)*255).astype('uint8')).save(O+f,quality=96)
