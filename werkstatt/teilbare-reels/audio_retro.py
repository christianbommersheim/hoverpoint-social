# Eigene Synthwave-Musik, 80 BPM (Takt 3 s), alles selbst erzeugt
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
S=48000;D=43.5;r=np.random.default_rng(4);b=np.zeros((int((D+3)*S),2));wet=np.zeros_like(b)
T=lambda d:np.arange(int(d*S))/S
m=lambda n:440*2**((n-69)/12)
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=S,output='sos'),x)
def add(x,t,g=1,p=0,w=0):
    i=int(round(t*S));n=min(len(x),len(b)-i)
    if i<0 or n<=0:return
    y=np.stack([x[:n]*g*(1-max(0,p)),x[:n]*g*(1+min(0,p))],1);b[i:i+n]+=y;wet[i:i+n]+=y*w
def saw(f,t,det=0):
    p=f*(1+det)*t+r.random();return 2*(p%1)-1
def env(t,a,d):return np.minimum(t/a,1)*np.exp(-t/d)
def arp(n,cut):
    t=T(.42);x=.6*saw(m(n),t,.002)+.6*saw(m(n),t,-.002)+.35*np.sign(np.sin(2*np.pi*m(n)*t/2))
    return flt(flt(x,cut),cut*1.6)*env(t,.003,.11)
def pad(ns,d):
    t=T(d+1);x=sum(saw(m(n),t,q) for n in ns for q in(-.004,0,.0045));x=flt(x,[260,1500],'band')
    return x*np.minimum(t/.5,1)*np.minimum((d+1-t)/1,1)
def bass(n,d):t=T(d);return flt(saw(m(n),t)+saw(m(n),t,.004),620)*np.minimum(t/.005,1)*np.exp(-t/.35)
def kick():t=T(.4);return np.sin(2*np.pi*(52*t+90*.035*(1-np.exp(-t/.035))))*env(t,.001,.13)
def snare():
    t=T(.5);x=flt(r.standard_normal(len(t)),[700,7000],'band')*np.where(t<.24,np.exp(-t/.25),np.exp(-.96)*np.exp(-(t-.24)/.012))+.5*np.sin(2*np.pi*190*t)*np.exp(-t/.06);return x
def hat(d=.02):t=T(.12);return flt(r.standard_normal(len(t)),7500,'high')*np.exp(-t/d)
def lead(n,d):
    t=T(d+.6);v=1+.004*np.sin(2*np.pi*5.2*t)*np.minimum(t/.4,1);p=np.cumsum(m(n)*v)/S;x=(2*(p%1)-1)+(2*((p*1.004)%1)-1)
    return flt(x,2600)*np.minimum(t/.02,1)*np.where(t<d,1,np.exp(-(t-d)/.15))
def zap(d,a,z):t=T(d);f=a*(z/a)**(t/d);x=np.sin(2*np.pi*np.cumsum(f)/S);return flt(x+.4*r.standard_normal(len(t)),[300,5000],'band')*np.sin(np.pi*t/d)**.7
def crash():t=T(2);return flt(r.standard_normal(len(t)),[2500,12000],'band')*np.exp(-t/.5)
def rise(d):t=T(d);x=r.standard_normal(len(t));return flt(x,[900,6000],'band')*(t/d)**2.5
def tick():t=T(.03);return np.sign(np.sin(2*np.pi*1450*t))*np.exp(-t/.008)
# Dm  Bb  F  C  (je halber Takt 1,5 s) – eigene Folge
CH=[[50,57,62,65,69],[46,53,58,62,65],[53,57,60,65,69],[48,55,60,64,67]]
q=.75;s16=q/4
def ch(t):return CH[int(t//1.5)%4] if t<31.5 else [CH[1],CH[3],CH[0],CH[0]][int((t-31.5)//1.5)%4]
full=lambda t:not(24<=t<27) and t<42
t=0;i=0
while t<D-.3:
    c=ch(t);pat=[1,2,3,4,3,2,3,1][i%8];o=12 if (i//8)%2 else 0
    cut=1100+900*np.sin(t*.42)**2+(900 if t>=31.5 else 0)
    add(arp(c[pat]+o,cut),t,.15,(-.45 if i%2 else .45),.5)
    if i%2==0 and full(t) and t>=1.5:add(bass(c[0]-12,.36),t,.13)
    if i%4==0 and full(t) and t>=1.5:add(kick(),t,.30)
    if i%8==4 and full(t) and t>=1.5:add(snare(),t,.17,0,.5)
    if i%2==1 and t>=6 and full(t):add(hat(.05 if i%8==7 else .02),t,.07,.25)
    t+=s16;i+=1
for k in range(int(D//1.5)):
    if k*1.5<42.5:add(pad(ch(k*1.5)[1:4],1.5),k*1.5,.05,0,.5)
# Bild-Töne: Zeichnen, Aufbau, Treffer
for s in(0,6,12,18):
    add(zap(.9,240,1900),s+.05,.05,-.3,.6);add(rise(.9),s+1.75,.07,0,.3);add(zap(.35,3200,260),s+2.55,.07,.2,.7);add(crash(),s+2.7,.06,0,.6)
    if s:add(kick(),s,.3)
for tt in list(np.arange(24.25,24.85,.06))+[25.6+i*.3+j*.055 for i in range(4) for j in range(5)]:add(tick(),tt,.03,.1,.2)
for j,n in enumerate((81,86)):add(np.sin(2*np.pi*m(n)*T(.5))*env(T(.5),.004,.16),27.05+j*.13,.12,0,.8)
add(rise(1.5),30,.11,0,.4);add(crash(),31.5,.12,0,.6);add(crash(),32.9,.09,0,.6)
for tt,n,d in[(12+2.7,74,.7),(12+3.45,72,.7),(12+4.2,69,1.2),(18+2.7,77,.7),(18+3.45,76,.7),(18+4.2,72,1.3),(31.5,74,.72),(32.25,77,.72),(33,79,.72),(33.75,76,.72),(34.5,81,1.45),(36,77,.7),(36.75,74,1.2)]:add(lead(n,d),tt,.055,-.1,.9)
for j in range(4):add(np.sin(2*np.pi*m([74,77,81,86][j])*T(.4))*env(T(.4),.003,.12),37.55+j*.18,.10,-.4+.27*j,.7)
# Hall
L=int(1.9*S);ir=np.stack([flt(r.standard_normal(L),[350,5500],'band')*np.exp(-np.arange(L)/S/.5) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
from scipy.signal import fftconvolve
b+=.55*np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(b)] for k in(0,1)],1)
low=np.stack([flt(b[:,k],120) for k in(0,1)],1);b-=low*.5
b=b[:int(D*S)];b=np.tanh(b*1.3);b[-int(.4*S):]*=np.linspace(1,0,int(.4*S))[:,None];b/=abs(b).max()*1.1
x=b.mean(1);F=np.abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/S);bd=lambda a,z:10*np.log10(F[(f>=a)&(f<z)].sum())
print('Pegel gegen 300-1000 Hz: <120',round(bd(20,120)-bd(300,1000),1),' 120-300',round(bd(120,300)-bd(300,1000),1))
wavfile.write('out/retro.wav',S,(b*32767).astype(np.int16))
subprocess.run('ffmpeg -v error -y -i out/retro.wav -af loudnorm=I=-20:TP=-2:LRA=9 -ar 48000 out/retro_n.wav',shell=True,check=True)
