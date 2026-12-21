import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W,H=1000,2000;cx,cy=500,1000
y,x=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=x-cx,y-cy;r=np.hypot(dx,dy);th=np.arctan2(dy,dx)
h=np.zeros((H,W),np.float32);alb=np.zeros((H,W,3),np.float32);spec=np.zeros((H,W),np.float32);rough=np.ones((H,W),np.float32);A=np.zeros((H,W),np.float32)
def put(m,hh,col,sp,ro):
    h[m]=hh[m] if np.ndim(hh) else hh;alb[m]=col;spec[m]=sp;rough[m]=ro;A[m]=1
# Armband
SW=118
strap=(np.abs(dx)<SW)&(np.abs(dy)>200)&(np.abs(dy)<990)
hs=20*(1-(np.abs(dx)/SW)**6)+ -0.012*np.clip(np.abs(dy)-300,0,None)  # wölbt sich weg
fall=np.clip(1-(np.abs(dy)-300)/1400,0.45,1)[...,None]
put(strap,hs,np.array([.022,.024,.028]),.10,.7)
alb[strap]*=fall[strap]
# Löcher unten
for k in range(7):
    hy=cy+420+k*64;m=(np.hypot(dx,y-hy)<10)
    h[m]-=12;alb[m]=[.01,.01,.012]
# Schlaufe
lp=strap&(dy>330)&(dy<372);h[lp]+=10;alb[lp]=[.03,.032,.036]
rng=np.random.default_rng(1);alb[strap]*=(1+.08*rng.standard_normal(strap.sum()))[:,None]
# Bandanstöße

# Gehäuse
case=r<300;put(case,44*np.sqrt(np.clip(1-(r/300)**2,0,1))**.5+8,np.array([.20,.205,.215]),1,.22)
# Knöpfe
for a in(-.4,.4):
    bx,by=cx+np.cos(a)*312,cy+np.sin(a)*312
    m=(np.abs((x-bx)*np.cos(a)+(y-by)*np.sin(a))<16)&(np.abs(-(x-bx)*np.sin(a)+(y-by)*np.cos(a))<22)
    put(m,30-np.abs(-(x-bx)*np.sin(a)+(y-by)*np.cos(a)),np.array([.22,.225,.235]),1,.2)
# Lünette mit Rändelung
knurl=(r>=286)&(r<300);put(knurl,46+2*np.cos(th*300)*np.clip((r-286)/14,0,1),np.array([.16,.165,.175]),1,.3)
bz=(r>=248)&(r<286);put(bz,52-0.05*(r-248),np.array([.018,.019,.022]),.10,.35)
ring=(r>=240)&(r<248);put(ring,40,np.array([.0,.0,.0]),.2,.3)
scr=r<240;A[scr]=0
# Normalen
gy,gx=np.gradient(h);n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
L=np.array([-.45,-.6,.66]);L/=np.linalg.norm(L)
diff=np.clip((n*L).sum(2),0,1)
# Reflexion: Blickrichtung (0,0,1) -> R = 2n(n.v)-v
Rz=2*n[...,2]*n[...,2]-1;Ry=2*n[...,1]*n[...,2];Rx=2*n[...,0]*n[...,2]
env=.10+.9*np.clip(-Ry,0,1)**1.4+.55*np.exp(-((Rx+.55)**2+(Ry+.2)**2)/.04)+.25*np.clip(Rz,0,1)**8  # Studio: oben hell, Softbox links
env+= .3*np.exp(-((Rx-.7)**2)/.02)*np.clip(-Ry+.3,0,1)  # Kantenlicht rechts
hl=np.clip((n*((L+[0,0,1])/np.linalg.norm(L+[0,0,1]))).sum(2),0,1)**(60/rough)
col=alb*(.25+.9*diff[...,None])+ (spec*env*.75)[...,None]*np.where(spec[...,None]>.9,alb*1.6+.15,np.array([.8,.85,.9]))+ (hl*spec*.8)[...,None]
col=np.clip(col,0,1)**(1/1.9)
img=Image.fromarray((np.dstack([col,A])*255).astype('uint8'),'RGBA')
d=ImageDraw.Draw(img)
for i in range(60):
    a=i/60*2*np.pi-np.pi/2;l=14 if i%5==0 else 7;w=4 if i%5==0 else 2
    r1,r2=282,282-l;d.line([(cx+np.cos(a)*r1,cy+np.sin(a)*r1),(cx+np.cos(a)*r2,cy+np.sin(a)*r2)],fill=(225,228,232,255),width=w)
img.save('img/uhr/frame.png')
# Glasreflex (oben links, weich)
g=np.zeros((H,W),np.float32);m=r<240
g[m]=np.clip(.18*np.exp(-((dx[m]+80)**2+(dy[m]+120)**2)/2/120**2)+.10*((np.hypot(dx[m]+30,dy[m]+40)>232)&(th[m]<-1.2)&(th[m]>-2.6)),0,1)
gl=Image.fromarray((np.dstack([np.ones((H,W,3)),g])*255).astype('uint8'),'RGBA').filter(ImageFilter.GaussianBlur(6))
gl.save('img/uhr/glare.png')
bg=Image.new('RGBA',(W,H),(20,90,100,255));bg.alpha_composite(img);
s=Image.open('img/uhr/flug_laeuft.png').convert('RGBA').resize((480,480));mk=Image.new('L',(480,480),0);ImageDraw.Draw(mk).ellipse((0,0,479,479),fill=255);bg.paste(s,(260,760),mk);bg.alpha_composite(gl)
bg.convert('RGB').crop((150,450,850,1550)).save('/tmp/l/wprev.jpg')
