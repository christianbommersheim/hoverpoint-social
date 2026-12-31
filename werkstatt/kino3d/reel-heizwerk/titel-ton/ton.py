# Ton: fertige Tonspur des alten Reels (Suno „Hoverpoint 2027 A Cockpit lang“, gleiche Schnittzeiten) plus Geräusche. python3 ton.py ZIEL.wav
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;ALT='/home/claude/hoverpoint-social/reels/2026-12-29-business-cockpit/Hoverpoint-Reel-Wer-fliegt-morgen-3D.mp4'
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ALT,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float).copy();n=len(y);rng=np.random.default_rng(5);fx=np.zeros_like(y)
def put(z,at,g,pan=0):i=int(at*SR);z=z[:max(0,n-i)];fx[i:i+len(z),0]+=z*g*(1-max(0,pan));fx[i:i+len(z),1]+=z*g*(1+min(0,pan))
bp=lambda z,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),z)
def pop():u=np.arange(int(.16*SR))/SR;return np.sin(2*np.pi*(520*u+900*u*u))*np.exp(-u*32)*np.minimum(1,u*600)
for t in(4.45,5.25,6.05,6.75):put(pop(),t,.13,.1)
def klick():u=np.arange(int(.05*SR))/SR;return bp(rng.standard_normal(len(u)),1500,7000)*np.exp(-u*220)
for t in(12.05,16.25,22.45):put(klick(),t,.30,-.1);put(klick(),t+.085,.18,-.1)
u=np.arange(int(.62*SR))/SR;b=(np.sin(2*np.pi*148*u)+.5*np.sin(2*np.pi*296*u)+.25*np.sin(2*np.pi*444*u))*(((u<.24)|(u>.36))*1.);b=np.convolve(b,np.ones(200)/200,'same');put(b,24.80,.16,.1)
# draussen: leiser Wind ab der Ankunft
m=int(11.4*SR);u=np.arange(m)/SR;put(bp(rng.standard_normal(m),120,700)*np.interp(u,[0,.4,10.6,11.4],[0,1,1,0])*(.7+.3*np.sin(u*1.1)),28.05,.055)
# Drohne ueber dem Dach, kommt naeher, dann fern im Schlussbild
def drohne(d,h):
  u=np.arange(int(d*SR))/SR;ph=2*np.pi*np.cumsum(1+.012*np.sin(u*2.1)+.006*np.sin(u*7.3))/SR;z=sum(np.sin(ph*f*(1+.0035*j)+j)/(j+1)**.8 for j,f in enumerate((176,181,187,352,365,540,728,1090)));z=z*.22+bp(rng.standard_normal(len(u)),900,4200)*.35;return z*np.interp(u,*h)
put(drohne(4.35,([0,.15,3.6,4.25,4.35],[.35,.45,1,1,0])),31.05,.15,.15);put(drohne(4.2,([0,.2,3.4,4.2],[.5,.5,.2,0])),35.35,.06,.2)
y=y+fx;y/=max(1,np.abs(y).max()*1.05);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-1.5:LRA=9','-ar','48000',sys.argv[1]],input=y.astype(np.float32).tobytes(),check=True);print('Dauer',n/SR)
