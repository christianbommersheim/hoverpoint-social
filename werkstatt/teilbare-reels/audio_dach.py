# Musik für dach.html, durchgehend bis zum Ende des Schlussbilds (48,5 s, 120 BPM).
# Christians Vorgabe: peppig und treibend, kein Glockenspiel, keine getragenen Flächen.
# 120 BPM = zwei Schläge je Sekunde: jeder Schnitt (6, 13, 19, 25, 33, 38,5, 42,5)
# und die Auflösung bei 28,5 s liegen genau auf einem Schlag.
#   A House   = track() aus audio_schnitt.py
#   B Groove  = Tech-House: laufender Bass, Percussion, kurze Stabs, keine Melodie
import sys,subprocess,numpy as np,soundfile as sf
sys.argv=['x','{}'];exec(open('audio_schnitt.py').read())
D=48.5;CUTS=[6,13,19,25,28.5,33,38.5,42.5]
def groove():
    N=int((D+2)*SR);dr=np.zeros(N);bs=np.zeros(N);st=np.zeros(N);fx=np.zeros(N);side=np.ones(N);r=np.random.default_rng(4)
    K,C,H,HO=P.kick(),P.clap(),P.hat(),P.hat(True)
    def rim(f,d=30):t=np.arange(int(.09*SR))/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*d*2)+.3*flt(r.standard_normal(len(t)),2500,'high')*np.exp(-t*140)
    def tom(f):t=np.arange(int(.22*SR))/SR;return np.sin(2*np.pi*np.cumsum(f*(1+.6*np.exp(-t*30)))/SR)*np.exp(-t*16)
    def bass(n,d):
        x=P.saw(n,round(d,3));t=np.arange(len(x))/SR;y=flt(np.tanh(1.8*x),420)+.55*np.sin(2*np.pi*m(n)*t)+.3*flt(x,1500)*np.exp(-t*26)
        return y*np.minimum(1,t/.004)*np.exp(-t*5)*np.minimum(1,(t[-1]-t)/.01)
    def put(b,x,t,g=1):
        i=int(t*SR);e=min(N,i+len(x))
        if 0<=i<N:b[i:e]+=g*x[:e-i]
    R1,R2=rim(820),rim(1240,40);T1,T2=tom(150),tom(105)
    LINE=[None,0,None,0,None,12,0,None,None,0,3,None,None,10,7,None]           # 16tel über dem Grundton, die Eins gehört der Kick
    ROOT=[33,33,36,31];CH=[[57,60,64,67],[57,60,64,69],[55,60,64,67],[55,59,62,65]]
    edges=[0]+CUTS+[D]
    for seg,(a,c) in enumerate(zip(edges[:-1],edges[1:])):
        n=round((c-a)*2);last=seg==len(edges)-2
        for i in range(n):
            t=a+i*.5;fill=(i>=n-2) and not last;bar=int(t/2)%4
            if not(fill and i==n-1):
                put(dr,K,t,1.);j=int(t*SR);L=int(.17*SR);side[j:j+L]=np.minimum(side[j:j+L],.2+.8*np.linspace(0,1,L)**.8)
            if i%2 and not fill:put(dr,C,t,.5)
            put(dr,HO,t+.25,.2)
            for k in range(4):
                sw=.012 if k%2 else 0;pos=(i%4)*4+k;tt=t+k*.125+sw
                put(dr,H,tt,.07+.05*(k==2))
                if pos in(3,6,11,14):put(dr,R1 if pos in(3,11) else R2,tt,.2)
                if seg%2 and pos in(7,10,13):put(dr,T1 if pos!=13 else T2,tt,.22)
                if fill:put(dr,C,tt,.12+.09*(k+4*(i==n-1))/1.6)
                o=LINE[pos]
                if o is not None and not fill:put(bs,bass(ROOT[bar]+o,.12 if k%2 else .15),tt,.62)
                if pos in((2,5) if seg%2==0 else (2,5,8,13)) and not fill:
                    for x in CH[bar]:
                        y=flt(P.saw(x,.11,(-.007,0,.007)),1900+500*(seg%3));put(st,y*np.exp(-np.arange(len(y))/SR*16),tt,.17)
        if not last:put(fx,riser(1.),c-1.,.9)
    for c in CUTS:g=1.5 if c==28.5 else 1;put(fx,crash(),c,.38*g);put(fx,impact(),c,.55*g)
    e=int(.375*SR);st[e:]+=.3*st[:-e]
    y=(dr+bs*side+st*side+fx)[:int(D*SR)];L=int(.9*SR);y[-L:]*=np.linspace(1,0,L);y=np.tanh(y*1.3)/np.tanh(1.3)
    s=flt(st[:len(y)],900,'high')*.12;w=int(.011*SR);return np.stack([y+s,y+np.roll(s,w)*-1],1)
# Bass zurueckhaltend (Vorgabe 18.12.2026)
EQ={'A':'highpass=f=38,lowshelf=f=140:g=-8,treble=g=2:f=5000','B':'highpass=f=38,lowshelf=f=170:g=-13,equalizer=f=220:t=q:w=1:g=-3'}
for n,a in(('A',track(D,CUTS,CUTS,'c',120)),('B',groove())):
    a/=np.abs(a).max()*1.05;sf.write(f'/tmp/dach_{n}.wav',a,SR)
    subprocess.run(f'ffmpeg -v error -y -i /tmp/dach_{n}.wav -af {EQ[n]},loudnorm=I=-20:TP=-3:LRA=9 -ar 48000 out/dach_{n}.wav',shell=True,check=True)
