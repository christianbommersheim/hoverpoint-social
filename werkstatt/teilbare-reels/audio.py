import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
S=48000;r=np.random.default_rng(1)
def buf(d):return np.zeros((int(d*S)+S,2))
def add(b,x,t,g=1,p=0):
    i=int(t*S);n=min(len(x),len(b)-i)
    if n>0:b[i:i+n,0]+=x[:n]*g*(1-max(0,p));b[i:i+n,1]+=x[:n]*g*(1+min(0,p))
T=lambda d:np.arange(int(d*S))/S
env=lambda t,a,d:np.minimum(t/a,1)*np.exp(-t/d)
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=S,output='sos'),x)
m=lambda n:440*2**((n-69)/12)
def pluck(n,d=.5,br=.35):t=T(d*3);f=m(n);return sum(np.sin(2*np.pi*f*h*t)*br**(h-1)*np.exp(-t*(h-1)*5) for h in(1,2,3,4))*env(t,.004,d*.5)
def bell(n,d=.9):t=T(2);f=m(n);return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12))*env(t,.002,d*.45)
def kick(f0=120,f1=45,d=.16):t=T(.5);return np.sin(2*np.pi*(f1*t+(f0-f1)*.04*(1-np.exp(-t/.04))))*env(t,.002,d)
def nz(d,lo,hi,de,a=.002):t=T(d);return flt(r.standard_normal(len(t)),[lo,hi],'band')*env(t,a,de)
def popp(f=520):t=T(.12);return np.sin(2*np.pi*(f*t+f*3*t*t))*env(t,.003,.035)
def whoosh(d=.5):t=T(d);x=r.standard_normal(len(t));return flt(x,[300,3500],'band')*np.sin(np.pi*t/d)**2
def sub(b,t,g=1):tt=T(1.3);add(b,np.sin(2*np.pi*(38*tt+50*.12*(1-np.exp(-tt/.12))))*env(tt,.003,.4),t,g);add(b,nz(.4,100,2500,.06),t,g*.6)
def bass(n,d=.22):t=T(d*2);f=m(n);return np.tanh(2*np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t))*env(t,.005,d*.6)
def beat(b,a,e,bpm,ch,g=1,pl=True):
    q=60/bpm;t=a;i=0
    while t<e-.05:
        if i%4==0:add(b,kick(),t,.55*g)
        if i%8==4:add(b,nz(.2,900,6000,.05),t,.32*g)
        if i%2==1 or i%4==2:add(b,nz(.06,7000,14000,.015),t,.16*g,.3)
        c=ch[(i//16)%len(ch)]
        if i%8 in(0,3,6):add(b,bass(c[0]-24),t,.22*g)
        if pl and i%2==0:add(b,pluck(c[(i//2)%len(c)]+12,.3),t,.11*g,-.4 if i%4 else .4)
        t+=q/4*1;i+=1
def out(b,n,d):
    b=b[:int(d*S)];b=np.tanh(b*1.15);f=int(.15*S);b[-f:]*=np.linspace(1,0,f)[:,None];b/=np.abs(b).max()*1.12
    wavfile.write(f'out/{n}.wav',S,(b*32767).astype(np.int16))
    subprocess.run(f'ffmpeg -v error -y -i out/{n}.wav -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 out/{n}_n.wav',shell=True,check=True)

import json,sys
W=json.load(open('warp.json'));X=lambda n:(lambda t:float(np.interp(t,[w[0] for w in W[n]],[w[1] for w in W[n]])))
def arp(b,ns,t,g,d=.06):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def pad(b,c,t,d,g=.07):
    x=T(d)
    for n in c:add(b,flt(np.sign(np.sin(2*np.pi*m(n)*x)),900)*np.sin(np.pi*x/d)**.6,t,g)
# hoehe
x=X('hoehe');D=29;b=buf(D);A=[57,60,64,67]
for k,(a,e) in enumerate([(0,1.7),(1.7,3.5),(3.5,5.2),(5.2,6.9),(6.9,8.5),(8.5,9.2)]):beat(b,x(a),x(e),112,[[y+k*2 for y in A],[y+k*2 for y in[53,57,60,64]]],.75)
for k,t in enumerate([2.6,4.3,6.0,7.6]):arp(b,[72+k*2,76+k*2,79+k*2],x(t),.2)
for t in[1.75,3.5,5.2,6.95]:add(b,whoosh(1),x(t),.28)
t0=x(9.2);sub(b,t0,1.1);t=T(.9);add(b,np.sign(np.sin(2*np.pi*196*t))*env(t,.005,.3),t0,.16)
w=flt(r.standard_normal(int(2.7*S)),[200,900],'band');add(b,w*np.hanning(len(w)),t0+.1,.6)
add(b,whoosh(1.2),x(10.7),.4);sub(b,x(11.6),.7);add(b,whoosh(1.2),x(12.9),.4);sub(b,x(13.8),.9)
pad(b,[45,57,60,64],x(10.9),3.4);pad(b,[41,53,57,60],x(13.0),4.0)
add(b,popp(),x(14.95),.5);beat(b,25.05,29,112,[[60,64,67,72],[57,60,64,69]],.75);out(b,'hoehe',D)
# chats
def chat(n,D,me,dr,e0,br,end,bpm,ch):
    x=X(n);b=buf(D);beat(b,0,x(br),bpm,ch,.42)
    for t in me:add(b,popp(640),max(.02,x(t)),.6,.3)
    for t in dr:add(b,popp(430),x(t),.6,-.3);add(b,popp(610),x(t)+.07,.5,-.3)
    sub(b,x(br)+.02,.3);beat(b,x(end),D,bpm,ch,.5);add(b,whoosh(.45),x(e0)-.1,.4);add(b,bell(84),x(e0)+.35,.2);out(b,n,D)
chat('chat',29,[0,2.4,6.7,9.9,13.9,15],[1.2,3.8,5.1,8.2,11.2,12.4,16.3],17.6,11.2,15.0,104,[[60,64,67,71],[57,60,64,67]])
chat('chat2',31.5,[0,2.8,6.6,9.1,11.8,16.1],[1.3,4.1,5.3,7.8,10.4,13.1,14.6,17.2],18.9,9.1,13.1,96,[[62,66,69,73],[59,62,66,69]])
# geschenk
x=X('geschenk');D=26;b=buf(D);q=.2
mel=[72,76,79,76,81,79,76,72, 74,77,81,77,79,76,74,71]
def mu(a,e,g=.13,full=1):
    i=0
    while a+i*q<e:
        t=a+i*q;add(b,bell(mel[i%16]),t,g,.3*(-1)**i);add(b,nz(.06,6500,12000,.02),t,.1)
        if full:
            if i%4==0:add(b,kick(),t,.4)
            if i%4==2:add(b,nz(.15,900,6000,.04),t,.22)
            if i%2==0:add(b,bass([48,45,41,43][(i//8)%4]),t,.2)
        i+=1
mu(0,3.35,.22,0)
for t in[.4,2.2]:
    for j in range(4):add(b,kick(200,90,.05),t+j*.08,.25)
t=x(2.3);add(b,popp(250),t,.9);add(b,whoosh(.6),t,.6);arp(b,[72,76,79,84,88],t+.05,.22,.05)
for j,n in enumerate([67,66,65,64]):add(b,pluck(n,.4,.6),x(2.9)+.1+j*.36,.3)
for j in range(6):add(b,nz(.05,2500,5000,.012),5.7+j*.28,.12)
sub(b,x(5.1),.9);add(b,whoosh(.6),x(5.7),.4);sub(b,x(6.05),.5)
for d in[0,.18]:add(b,nz(.05,1500,6000,.012),x(6.6)+d,.5)
pad(b,[48,55,60],x(6.1),2.6,.05);mu(x(7.9),x(13.35))
for k in range(3):add(b,kick(170,70,.1),x(8.62+k*1.15),.7);add(b,bell(79+k*4),x(8.62+k*1.15)+.04,.3)
add(b,whoosh(.5),x(13.3),.4);mu(x(13.5),D-.1,.17);out(b,'geschenk',D)
# signal
x=X('signal');D=25;b=buf(D)
def hum(d,f0,f1):
    t=T(d);f=np.linspace(f0,f1,len(t))*(1+.012*np.sin(2*np.pi*1.7*t)+.02*flt(r.standard_normal(len(t)),6)*8);ph=2*np.pi*np.cumsum(f)/S
    y=sum(np.sin(ph*h*k)/h for h in(1,2,3,4,6) for k in(1,1.013,.991));return flt(y,2200)+flt(r.standard_normal(len(t)),[400,3000],'band')*.6
add(b,hum(x(3.75),178,205),0,.11)
for t in[2.25,2.55,2.8,3.0,3.18,3.34,3.48,3.6]:y=T(.09);add(b,np.sign(np.sin(2*np.pi*1150*y))*env(y,.002,.06),x(t),.22)
d=x(4.7)-x(3.75);add(b,r.standard_normal(int(d*S)),x(3.75),.2);y=T(d-.05);add(b,np.sin(2*np.pi*440*y),x(3.8),.14)
u=4.9;d=.95;i=0
while u<12.2:add(b,kick(75,42,.12),x(u)+.06,.8+.015*i);add(b,kick(65,38,.1),x(u)+.24,.5);u+=d;d=max(.36,d*.9);i+=1
d=x(12.15)-x(4.8);y=T(d);add(b,np.sin(2*np.pi*np.cumsum(np.linspace(52,104,len(y)))/S)*(y/d)**2,x(4.8),.22);y=T(3);add(b,flt(r.standard_normal(len(y)),[800,5000],'band')*(y/3)**3,x(12.2)-3,.3)
add(b,hum(x(14.2)-x(12.2),165,120),x(12.2),.1);arp(b,[72,76,79,84],x(12.45),.35,.09);sub(b,x(14.2),.6)
for j,n in enumerate([60,64,67,72,67,72,76,79]):add(b,pluck(n,.7),x(14.2)+.15+j*.22,.2)
out(b,'signal',D)
# sicht: Motor wird leiser, Toene steigen
D=51;b=buf(D);h=hum(24,170,200);h*=np.interp(T(24),[0,3.4,9,14,20,24],[1,1,.6,.35,.15,.02]);add(b,h,0,.1)
beat(b,3.4,23.3,100,[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]],.5)
for k,t in enumerate([4.75,9.75,14.95,20.35]):add(b,whoosh(1.1),t-1.0,.3);arp(b,[69+k*3,73+k*3,76+k*3],t,.2)
add(b,whoosh(1),23.3,.5);sub(b,24.4,.8)
for j in range(11):add(b,popp(500+60*j),24.8+j*.11,.22)
pad(b,[45,52,57,60],24.5,5.0,.05);h2=hum(7,150,150);add(b,h2*np.interp(T(7),[0,1,6,7],[0,.5,.5,0]),29.4,.07);add(b,popp(),29.6,.5);sub(b,29.6,.4)
z=T(2);add(b,flt(np.sin(2*np.pi*np.cumsum(np.linspace(260,620,len(z)))/S)+.4*r.standard_normal(len(z)),2500)*np.sin(np.pi*z/2)**.5,30.9,.12);add(b,nz(.05,1500,6000,.012),32.9,.5);arp(b,[76,80,83],32.4,.2)
beat(b,32.9,36.4,100,[[57,60,64,69]],.5);sub(b,36.8,.7);[add(b,popp(500+16*j),37.1+j*.035,.14) for j in range(38)];pad(b,[45,52,57,60],36.9,4.8,.05)
sub(b,41.8,.5);pad(b,[53,57,60,64],41.8,4.6,.05);add(b,whoosh(.5),46.3,.4);beat(b,46.5,D,100,[[60,64,67,72],[57,60,64,69]],.65);out(b,'sicht',D)
# typen
D=49;b=buf(D);P=6.8;beat(b,0,3.6,118,[[57,60,64,67]],.55)
for i in range(6):
    a=3.6+i*P;k=[0,2,-2,3,-4,5][i];beat(b,a+.1,a+P,118,[[57+k,60+k,64+k,67+k],[53+k,57+k,60+k,64+k]],.6);add(b,whoosh(.5),a-.1,.5);add(b,kick(170,60,.12),a+.35,.6)
    for j in range(3):arp(b,[72+k+j*3],a+1.75+j*.95,.22);[add(b,popp(500+j*90),a+1.75+j*.95+z*.07,.12) for z in range(6)]
add(b,whoosh(.5),44.2,.5);sub(b,44.6,.5);beat(b,44.6,D,118,[[60,64,67,72],[57,60,64,69]],.65);out(b,'typen',D)
# quiz
D=36.5;b=buf(D);P=9.6;beat(b,0,2.7,124,[[60,63,67,70]],.6);add(b,whoosh(.5),2.6,.5)
for i in range(3):
    a=3+i*P;i and add(b,whoosh(.4),a-.1,.35);add(b,popp(450),a+.5,.5);add(b,popp(560),a+.62,.5);pad(b,[45+i,52+i,57+i],a+.2,5.6,.045)
    for z in range(12):add(b,nz(.05,2500,6000,.012),a+2.8+z*.25,.35 if z%4==0 else .16);z%4==0 and add(b,pluck(64,.2),a+2.8+z*.25,.35)
    if i==0:arp(b,[72,76,79,84],a+5.92,.32,.08)
    else:
        for j,f in enumerate([233,185]):y=T(.35);add(b,flt(np.sign(np.sin(2*np.pi*f*y)),1500)*env(y,.005,.2),a+5.92+j*.2,.3)
    sub(b,a+5.92,.4);add(b,popp(),a+6.65,.4);beat(b,a+6.6,a+P-.1,124,[[60+i,64+i,67+i,71+i]],.5)
beat(b,31.8,D,124,[[60,64,67,72],[57,60,64,69]],.65);out(b,'quiz',D)
