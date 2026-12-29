from fontTools.ttLib import TTFont
b='node_modules/@fontsource/'
for n,f in {'mich':'michroma/files/michroma-latin-400-normal.woff2','yel':'yellowtail/files/yellowtail-latin-400-normal.woff2','inter':'inter/files/inter-latin-700-normal.woff2','vt':'vt323/files/vt323-latin-400-normal.woff2','mont':'montserrat/files/montserrat-latin-800-normal.woff2'}.items():
    t=TTFont(b+f);t.flavor=None;t.save(f'tv/{n}.ttf')
import numpy as np,math
from PIL import Image,ImageDraw
r=np.random.default_rng(1)
def holz(n,c1,c2,s):
    H=W=1024;y,x=np.mgrid[0:H,0:W]/1024.;k=np.zeros((H,W))
    for o in range(5):
        g=r.standard_normal((4*2**o+1,2**o+2));k+=np.asarray(Image.fromarray(g.astype('f')).resize((W,H),3))/2**o
    v=.5+.5*np.sin((y*s+k*.55+.25*np.sin(x*5))*6.28);f=np.asarray(Image.fromarray(r.standard_normal((1024,40)).astype('f')).resize((W,H),3));v=np.clip(.75*v+.12*f+.12,0,1)[...,None]
    Image.fromarray((np.array(c1)*(1-v)+np.array(c2)*v).astype('u1')).save(f'tv/{n}.png')
holz('holz80',(74,42,24),(120,74,44),9);holz('holz60',(88,44,20),(158,88,42),7);holz('moebel',(52,30,19),(86,52,32),6);holz('moebel90',(150,104,62),(192,142,92),6)
def tap(n,bg,f,sz=512):
    im=Image.new('RGB',(sz*2,sz*2),bg);d=ImageDraw.Draw(im);f(d,sz*2);im.resize((sz,sz),Image.LANCZOS).save(f'tv/{n}.png')
def K(d,X,Y,rr,c):d.ellipse((X-rr,Y-rr,X+rr,Y+rr),fill=c)
def t80(d,s):
    q=s//2
    for a in(0,1,2):
        for b in(0,1,2):
            for rr,c in((q*.48,'#8a4a22'),(q*.38,'#c97a35'),(q*.27,'#e0a254'),(q*.16,'#6b3518')):K(d,a*q,b*q,rr,c)
    for a in(0,1):
        for b in(0,1):K(d,a*q+q/2,b*q+q/2,q*.17,'#8a4a22');K(d,a*q+q/2,b*q+q/2,q*.09,'#e0a254')
def t90(d,s):
    for i in range(8):
        X=i*s/8;d.rectangle((X,0,X+s/16,s),fill='#c9d6c4' if i%2 else '#dcc9b4');d.line((X+s/11,0,X+s/11,s),fill='#a9b9a6',width=3)
    for i in range(4):
        for j in range(4):
            X,Y=(i+.5)*s/4,(j+(i%2)*.5+.2)*s/4
            for k in range(5):K(d,X+14*math.cos(k*1.2566),Y+14*math.sin(k*1.2566),11,'#c98a86')
            K(d,X,Y,7,'#f0dca0')
def t60(d,s):
    for i in range(3):
        for j in range(5):
            X,Y=(i+(j%2)*.5)*s/2,j*s/4
            for sg in(-1,1):d.polygon([(X,Y-s*.11),(X+sg*s*.055,Y),(X,Y+s*.11),(X+sg*s*.012,Y)],fill='#7f9a94' if j%2 else '#b8894c')
            K(d,X,Y,9,'#5d4630')
tap('tap80','#a65f2b',t80);tap('tap90','#efe3d2',t90);tap('tap60','#c9c3a6',t60)
im=Image.new('RGB',(256,256),'#6b5a3c');d=ImageDraw.Draw(im)
for i in range(0,256,4):
    for j in range(0,256,4):
        if (i//4+j//4)%2:d.rectangle((i,j,i+2,j+2),fill=(150,128,86))
        if (i//4*7+j//4*3)%19==0:d.rectangle((i,j,i+3,j+2),fill=(205,172,96))
im.save('tv/stoff.png')
