# Ton „Der Schatten“: python3 ton.py Weitblick.mp3. Bausteine aus Reel 08 (ton.py). Ziel -20 LUFS.
T_=open('/home/claude/tueren/ton.py').read();exec(T_[:T_.index('K=42*B')])
K=46*B                                              # Musikeinsatz nach dem Scan, wenn der Schatten vom Handy weicht
def schritt(t,g,pan=0):                              # Stiefel auf trockenem Feldweg: Ferse, dann Kies unter der Sohle
    put(boom(62,.35),t,g*.55,pan,.1);n=int(.26*SR);u=np.arange(n)/SR;k=np.repeat(rg.random(n//160+1)**3,160)[:n];put(flt(nz(n),[900,6500],'band')*k*np.minimum(1,u/.008)*np.exp(-u*13),t+.02,g*1.5,pan,.1)
def tritte(weg,t0,t1):                               # Zeiten, zu denen in gehen.py ein Fuss aufsetzt (alle 0,60 m)
    x=np.linspace(t0,t1,4000);w=np.array([weg(a) for a in x]);return [x[np.argmax(w>=s)] for s in np.arange(.24,w[-1],.60) if w[0]<s]
def papier(t0,d,g,pan):n=int(d*SR);u=np.arange(n)/n;k=np.interp(u,np.linspace(0,1,40),.45+.55*rg.random(40));put(flt(nz(n),[1400,7800],'band')*k*np.sin(np.pi*u)**.6,t0,g,pan,.15)
fx+=bett(200,1300,an(-1,V,.4)*(.6+.4*np.sin(T*.8)))*.010
gr=np.zeros(N)
for f,r,p in((4350,2.7,0),(4720,3.3,1)):gr+=np.sin(2*np.pi*f*T)*np.clip(np.sin(2*np.pi*r*T+p),0,1)**3*(.5+.5*np.sin(2*np.pi*38*T))
fx+=np.array([gr,np.roll(gr,900)])*an(-1,V,.6)*.0028;vogel(.1,1.8,7,.012);vogel(C[5]+.4,V,8,.013)
# A Drohne schwebt, Schritte kommen naeher, der Schatten erreicht die Matte
fx+=rotor(1.5*an(-1,C[1],.1)+.35*an(C[1],C[2],.15)+.95*ss(C[2]-.1,C[2]+.1,T)*(1-ss(C[2]+3.9,C[2]+4.6,T)))*.036
for i,t in enumerate(tritte(lambda x:4.2*(1-(1-min(1,x/3.9))**1.5),0,3.9)):schritt(t,.045+.014*i,.55)
put(boom(41,2.8),1.55,.24,.2,.6)
# B Stiefel bleiben stehen, Herzklopfen im Takt der Kamera
sm_=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
for i,t in enumerate(tritte(lambda x:2.0*sm_(-.9,2.15,x),0,2.2)):schritt(C[1]+t,.15+.03*i,.35)
schritt(C[1]+2.08,.13,.3);put(boom(38,2.6),C[1]+2.2,.20,0,.6)
for i in range(4):
    for d,g in((.10,1),(.33,.62)):
        t=C[1]+2.2+i*.98+d
        if t<C[2]-.15:put(boom(50,.42),t-.03,.42*g)
# C Aufsetzen, Motoren aus
put(klack(240,.16,34),C[2]+3.88,.14,0,.1)
# D vier Unterlagen
for t,f,p in((.25,1500,.35),(2.35,1400,-.35)):put(whoosh(.45,700,4200),C[3]+t,.035,p);put(klack(f,.07,70),C[3]+t+.45,.17,p,.1)
papier(C[3]+.95,.55,.075,-.3);put(klack(620,.06,90),C[3]+1.42,.07,-.1,.1)
put(whoosh(.45,700,4200),C[3]+1.65,.035,.3);put(klack(1900,.16,30),C[3]+2.10,.15,.3,.25);put(glocke(2350,.5),C[3]+2.10,.020,.3,.3)
# E Knopf, QR-Code, Scan, Licht
put(klack(1500,.06,85),C[4]+1.04,.24,0,.1);put(whoosh(.7,500,4200),C[4]+1.25,.05);[put(glocke(g_,1.2),C[4]+d,.035,0,.6) for d,g_ in((2.0,587.33),(2.12,880))]
t=q(.13);put(np.sin(2*np.pi*1760*t)*np.minimum(1,np.minimum(t,.13-t)/.008),K-.30,.07,.25,.2);put(np.sin(2*np.pi*2349*t)*np.minimum(1,np.minimum(t,.13-t)/.008),K-.15,.07,.25,.2)
put(boom(38,3.),K,.28,0,.6);put(whoosh(1.5,250,5200)[:, ::-1],K+.05,.06)
# F er geht
for i,t in enumerate(tritte(lambda x:1.16*(x+.75),0,V-C[5]-.5)):schritt(C[5]+t,.10*.86**i,-.1)
[put(glocke(g_,2.4),C[5]+1.35+.09*i,.018,(-.4,0,.4)[i],1.) for i,g_ in enumerate((587.33,739.99,880))]
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
T_=T_.replace('seg(M,26*B,16*B,.04,.04,.78)','seg(M,26*B,16*B+.04,.04,.04,.78);seg(M,42*B,4*B+.04,.04,.04,.78);mu*=1-.62*ss(C[1]+1.9,C[1]+2.3,T)*(1-ss(C[2]-.3,C[2]+.3,T))').replace('/tmp/k','/tmp/h');exec(T_[T_.index('mu=np.zeros'):])
