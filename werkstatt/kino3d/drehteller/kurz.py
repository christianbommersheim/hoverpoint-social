# 15-Sekunden-Fassung aus den fertigen Bildern: python3 kurz.py SCHNITTORDNER MUSIK.mp3 AUSGABE.mp4   (vorher ton.py laufen lassen, liefert /tmp/fx.npy)
import sys,os,subprocess,numpy as np,cv2,soundfile as sf,librosa
Q,MU,ZIEL=sys.argv[1:4];B=60/116.2;FPS=24;SR=48000
# (von Schlag, bis Schlag) im langen Film; Schnitte liegen auf Schlaegen
SEG=[(3.75,12.),(27.,38.75),(48.45,58.05)];BL=6
P=[]
for i,(a,b) in enumerate(SEG):P.append(list(range(round(a*B*FPS),min(720,round(b*B*FPS)))))
fr=[(f,None,0) for f in P[0]]
# Schnitt 1: kurzer Reisszoom, Schnitt 2: Ueberblendung
os.makedirs('/tmp/kz',exist_ok=True);lade=lambda f:cv2.imread(f'{Q}/{f:04d}.jpg').astype('f4');n=0;H0=138;H1=942
def zoom(im,z,k):
    b=im[H0:H1];o=0
    for i in range(7):o=o+cv2.warpAffine(b,cv2.getRotationMatrix2D((960,402),0,z*(1+k*i/6)),(1920,804),borderMode=cv2.BORDER_REFLECT)/7
    im=im.copy();im[H0:H1]=o;return im
for s,l in enumerate(P):
    for i,f in enumerate(l):
        im=lade(f);e=len(l)-1-i
        if s==0 and e<4:im=zoom(im,1+(4-e)*.10,.05*(4-e))
        if s==1 and i<4:im=zoom(im,1.40-.10*i,.05*(4-i))
        if s==2 and i<BL:k=(i+1)/(BL+1);im=im*k+lade(P[1][-1])*(1-k)
        if s==0 and i<5:im=im*(i+1)/6
        cv2.imwrite(f'/tmp/kz/{n:04d}.jpg',np.clip(im,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,96]);n+=1
D=n/FPS;N=int(D*SR);T=np.arange(N)/SR;fx=np.load('/tmp/fx.npy');o=np.zeros((2,N));p=0
for l in P:
    a=int(l[0]/FPS*SR);m=int(len(l)/FPS*SR);x=fx[:,a:a+m+2400];m=min(x.shape[1],N-p);h=np.minimum(1,np.arange(m)/1200)*np.minimum(1,(m-np.arange(m))/2400);o[:,p:p+m]+=x[:,:m]*h;p+=int(len(l)/FPS*SR)
t0=(8-SEG[0][0])*B;x=librosa.load(MU,sr=SR,mono=False,offset=8.359-t0,duration=D)[0];mu=np.zeros((2,N));m=min(N,x.shape[1]);mu[:,:m]=x[:,:m];mu*=.125/np.sqrt((mu**2).mean())
y=np.tanh((mu+o*.95)*1.05)*np.minimum(1,T/.05)*np.clip((D-T)/1.1,0,1)**.7;sf.write('/tmp/kz.wav',y.T*.8,SR)
L=float([l for l in subprocess.run('ffmpeg -hide_banner -i /tmp/kz.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -framerate 24 -i /tmp/kz/%04d.jpg -i /tmp/kz.wav -frames:v {n} -af "volume={-16-L}dB,alimiter=limit=0.84:level=false" -c:v libx264 -preset medium -b:v 10000k -maxrate 14000k -bufsize 20000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "{ZIEL}"',shell=True,check=True);print(n,'Bilder',round(D,2),'s')
