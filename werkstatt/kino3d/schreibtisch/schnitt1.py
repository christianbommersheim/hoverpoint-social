# Vorschau Szene 1: python schnitt1.py ORDNER MUSIK.mp3 AUS.mp4
import sys,os,cv2,numpy as np,subprocess,math
sys.path.insert(0,'/home/claude/geo');import bpy,weg1 as W
from PIL import Image,ImageDraw,ImageFont
O,MU,ZI=sys.argv[1:4];FPS=12;N=240;os.makedirs(O+'/f',exist_ok=True);F=ImageFont.truetype('/home/claude/fett.ttf',62);K=ImageFont.truetype('/home/claude/mittel.ttf',17);S=W.ss
TX=[(.5,2.6,'Du willst fliegen.'),(5.4,8.2,'Darf ich hier fliegen?'),(8.9,11.1,'Stopp.'),(13.2,15.7,'Hoverpoint zeigt es dir.'),(17.4,19.8,'Im Web und auf dem Handy.')]
def lade(m,f):
    i=cv2.imread(f'{O}/{m}/{f:04d}.png');return None if i is None else cv2.resize(i,(1280,536),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
for f in range(N):
    t=f/FPS;k=W.anteil(t);a=lade('welt',f) if k>0 else None;b=lade('tisch',f) if k<1 else None
    if a is None and b is None:print('fehlt',f);continue
    if a is not None:l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.18-.5)*1.12+.5
    i=b if a is None else a if b is None else a*k+b*(1-k);h=np.clip(i-.72,0,1);i=i+cv2.GaussianBlur(h,(0,0),16)*.5;y,x=np.ogrid[-1:1:536j,-1:1:1280j];i=i*(1-.22*np.clip(x**2*.7+y**2*.4,0,1.2))[...,None];bl=np.exp(-max(0,t-2.8)*9)*.35*(t>2.8);i=np.clip(i+bl*np.array([1.,.95,.6]),0,1)
    im=Image.new('RGB',(1280,720));im.paste(Image.fromarray((i[...,::-1]*255).astype('u1')),(0,92));d=ImageDraw.Draw(im,'RGBA')
    for u,v,z in TX:
        q=S(u,u+.3,t)*(1-S(v-.25,v,t))
        if q>0:
            for dx in(-2,0,2):d.text((60+dx,520+2+14*(1-q)),z,font=F,fill=(0,8,12,int(110*q)))
            d.text((60,520+14*(1-q)),z,font=F,fill=(247,250,251,int(255*q)))
    d.text((60,648),'Vorschau · Landschaft © swisstopo · Karte © OpenStreetMap, Geozonen BAZL',font=K,fill=(130,146,152,255));im.save(f'{O}/f/{f:04d}.jpg',quality=94)
import soundfile as sf,librosa
q0=open('/home/claude/hoverpoint-social/werkstatt/kino3d/reel-01-koffer/ton.py').read().replace('V=695/24;D=V+6','V=20.;D=21.');exec(q0[:q0.index('C=[b*B for b')])
put(klack(140,.35,14),2.80,.9,0,.5);put(boom(44,2.2),2.84,.8,0,.4);put(whoosh(1.25,160,4200),2.85,.75);put(boom(38,2.),4.15,.6,0,.5);put(whoosh(1.1,200,4500),11.05,.6);put(boom(46,1.5),12.35,.5,0,.4)
an=lambda a,b,f=.2:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T));fx+=bett(200,1200,an(4.1,11.4))*.05
v=np.zeros_like(fx)
for i,g in enumerate((186,193,201,208)):ph=2*np.pi*np.cumsum(g*(1.03+.03*np.sin(T*1.1+i)-.05*an(7.4,9.2)))/SR;x=sum(np.sin(ph*m)/m**.85 for m in range(1,9));v[i%2]+=x;v[1-i%2]+=x*.45
fx+=flt(flt(v,2800),150,'high')*.010*an(4.2,11.4)
for t in(8.95,8.95+1/.85):put(glocke(392,1.2),t,.20,0,.4);put(boom(60,.8),t,.35)
for t,g in((13.45,784),(17.65,988)):put(klack(520,.1,50),t,.25);put(glocke(g,1.),t+.02,.09,.1,.5)
x=librosa.load(MU,sr=SR,mono=False,offset=8.359-2.84,duration=20.)[0];m=np.zeros_like(fx);n=min(m.shape[1],x.shape[1]);m[:,:n]=x[:,:n];m*=.12/np.sqrt((m**2).mean());y=np.tanh((m*np.minimum(1,T/.05)+fx)*1.05)*(1-ss(19.2,19.98,T));sf.write(O+'/t.wav',(y*.8).T[:20*SR],SR)
subprocess.run(f'ffmpeg -v error -y -framerate 12 -i {O}/f/%04d.jpg -i {O}/t.wav -af loudnorm=I=-16:TP=-1.5 -r 24 -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "{ZI}"',shell=True,check=True)
