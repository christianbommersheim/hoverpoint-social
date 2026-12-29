# einbau.py <v> <ziel> [sekunden für Probebilder, Komma] : setzt das Reel in den Fernseher der jeweiligen Zeit
import cv2,numpy as np,subprocess,sys
v,ziel=sys.argv[1:3];probe=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
W,H,FPS=1080,1920,24;Y0,Y1=205,1585
D=[(0,'60'),(8.6,'90'),(23.6,'80'),(33.2,'90'),(35.2,'80'),(43.2,'90'),(45.8,'60'),(46.95,'80'),(48.1,'90'),(49.25,'60'),(50.4,'80'),(53.8,'90'),(56.4,'80'),(61.8,'90'),(67.7,'60'),(75.2,'90'),(80.4,'60'),(81.6,'80'),(82.8,'90')]
PLAN={'a':[(0,'80')],'b':[(0,'90')],'c':[(0,'60')],'d':D}[v]
TEILE={'a':[('a_1',0,312),('a_n1',0,120),('a_1',432,850),('a_n2',0,432),('a_2',274,1008)]}.get(v,[(f'{v}_1',0,1008),(f'{v}_2',0,1008)])+[('ende',0,144)]
def teile():
    for n,a,b in TEILE:
        p=subprocess.Popen(f'ffmpeg -v error -ss {a/FPS} -i out/{n}.mp4 -frames:v {b-a} -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=subprocess.PIPE)
        for i in range(b-a):
            d=p.stdout.read(W*H*3)
            if len(d)<W*H*3:print('zu kurz',n,i);yield last;continue
            last=np.frombuffer(d,np.uint8).reshape(H,W,3);yield last
        p.stdout.close();p.wait()
class TV:
    def __init__(s,e):
        A=cv2.imread(f'tv/{e}_a.png').astype(np.float32)/255;B=cv2.imread(f'tv/{e}_b.png').astype(np.float32)/255
        if A.shape[0]!=H:A=cv2.resize(A,(W,H),interpolation=cv2.INTER_CUBIC);B=cv2.resize(B,(W,H))
        s.e=e;l=B.min(2);m=(l>.93).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(m);k=1+int(np.argmax(st[1:,4]));x,y,w,h,_=st[k];m=(lab==k).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1.3);s.box=(x,y,w,h);print(e,s.box)
        s.M=m[y:y+h,x:x+w,None];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);u=(xx+.5)/w*2-1;q=(yy+.5)/h*2-1;r=u*u*.5+q*q*.5
        f=1-.018+.030*r;s.mx=((u*f*1.0+1)/2*W).astype(np.float32);s.my=(Y0+(q*f+1)/2*(Y1-Y0)).astype(np.float32)
        ed=np.minimum(np.minimum(1-abs(u),(1-abs(q))*h/w),.12)/.12;ed=np.clip(ed,0,1);s.V=(.45+.55*(ed*ed*(3-2*ed)))[...,None]
        a=A[y:y+h,x:x+w];s.R=np.clip((a-.16)*1.05,0,1)*.42+.012
        s.A=np.clip(A*1.0,0,1);g=B.copy();g[y:y+h,x:x+w]*=1-s.M;s.G=np.clip(g*1.35,0,1.2)
        s.A2=s.A.copy()
        if e=='80':q=s.A2[1700:1810,600:790];k=cv2.GaussianBlur(((q[...,1]-q[...,2])>.12).astype(np.float32),(0,0),3.5)*1.6;k=np.clip(k,0,1)[...,None];q[:]=q*(1-k*.88)
    def bild(s,f,t,an=1.):
        x,y,w,h=s.box
        if an<1:
            hh=max(3,int(h*an**2));ww=int(w*min(1,an*3+.05));im=np.zeros((h,w,3),np.float32);z=cv2.resize(f[Y0:Y1],(max(ww,4),hh),interpolation=cv2.INTER_AREA).astype(np.float32)/255;z=np.clip(z+(1-an)*1.2,0,1);a=(h-hh)//2;b=(w-z.shape[1])//2;im[a:a+hh,b:b+z.shape[1]]=z
        else:im=cv2.remap(f,s.mx,s.my,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
        c=cv2.resize(im,(1,1),interpolation=cv2.INTER_AREA)[0,0]
        o=(s.A if (t%1)<.5 else s.A2)
        o=1-(1-o)*(1-np.clip(s.G*(c*1.5+.02),0,1));p=o[y:y+h,x:x+w];i=1-(1-np.clip(im*1.06,0,1)*s.V)*(1-s.R);p[:]=p*(1-s.M)+i*s.M
        return (np.clip(o,0,1)*255+.5).astype(np.uint8)
T={e:TV(e) for e in {p[1] for p in PLAN}}
rn=np.random.default_rng(1);ns=[cv2.cvtColor(cv2.resize(rn.integers(20,235,(480,270),dtype=np.uint8),(W,H),interpolation=cv2.INTER_NEAREST),cv2.COLOR_GRAY2BGR) for _ in range(6)]
N=2160
if not probe:ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 14 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 {ziel}',shell=True,stdin=subprocess.PIPE)
for i,f in enumerate(teile()):
    t=i/FPS
    if probe and not any(abs(t-p)<.5/FPS for p in probe):continue
    s0,e=[p for p in PLAN if t>=p[0]-.02][-1]
    if v=='c' and i>=2016:g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);f=cv2.cvtColor(np.clip(g*1.05,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    if v=='d' and s0>0 and t-s0<.105:f=cv2.addWeighted(ns[i%6],.8,f,.2,0)
    o=T[e].bild(f,t,1 if t<89.62 else max(.0,1-(t-89.62)/.3))
    if probe:cv2.imwrite(f'{ziel}_{t:.1f}.jpg',o)
    else:ff.stdin.write(o.tobytes())
if not probe:ff.stdin.close();print(ff.wait(),i+1)
