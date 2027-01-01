# Ton „Die Hecke“: python3 ton.py Weitblick.mp3. Bausteine aus Reel 08 (ton.py). Ziel -20 LUFS.
import re
T_=open('/home/claude/tueren/ton.py').read();exec(T_[:T_.index('K=42*B')])
K=44*B                                              # Musikeinsatz, wenn die Tuer aufgeht
def papier(t0,d,g,pan):n=int(d*SR);u=np.arange(n)/n;k=np.interp(u,np.linspace(0,1,40),.45+.55*rg.random(40));put(flt(nz(n),[1400,7800],'band')*k*np.sin(np.pi*u)**.6,t0,g,pan,.15)
def tropfen(t0,t1,n,g,pan=0):
    for _ in range(n):t=q(.11);f=rg.uniform(500,1500);put(np.sin(2*np.pi*np.cumsum(f*(1+6*t))/SR)*np.exp(-t*38)*np.minimum(1,t/.003),rg.uniform(t0,t1),g*rg.uniform(.3,1),pan+rg.uniform(-.3,.3),.4)
def platsch(t,g,pan=0,lo=300,hi=3200):n=int(1.1*SR);u=np.arange(n)/SR;put(flt(nz(n),[lo,hi],'band')*np.minimum(1,u/.02)*np.exp(-u*5),t,g,pan,.5);put(boom(85,.5),t,g*.5,pan,.3);tropfen(t+.15,t+1.1,12,g*.45,pan)
fx+=bett(200,1400,an(-1,C[4],.3)*(.6+.4*np.sin(T*.9)))*.010+bett(200,1200,an(C[5],V,.4)*(.6+.4*np.sin(T*.7)))*.010
vogel(.1,C[3],16,.010);vogel(C[5],V,8,.013)
# Garten hinter der Hecke: erst gedaempft, oben klar
platsch(1.0,.05,.3,150,900);platsch(2.6,.04,-.2,150,900);tropfen(.5,C[1],14,.010,.2)
auf=ss(C[1]+1.,C[1]+3.,T)*(1-ss(C[2]-.1,C[2]+.3,T));fx+=bett(350,1900,auf*(.45+.55*np.sin(T*3.7)**2)*(.7+.3*np.sin(T*1.3)))*.020;tropfen(C[1]+1.6,C[2],26,.022);platsch(C[1]+2.0,.07,.3)
# Drohne: schwebt vor der Hecke, bleibt zurueck, dreht ab und landet (Aufsetzen 4,3 s nach dem Schnitt)
fx+=rotor(2.6*an(-1,C[1],.1)+.16*an(C[1],C[2],.15)+.9*ss(C[2]-.1,C[2]+.1,T)*(1-ss(C[2]+4.25,C[2]+4.95,T)))*.040;put(klack(240,.16,34),C[2]+4.28,.13,-.1,.1)
# Kamera steigt, Grenze leuchtet auf
put(whoosh(1.6,250,2600),C[1]+.9,.09,0,.3);put(boom(40,2.6),C[1]+2.75,.26,0,.6);[put(glocke(g_,2.6),C[1]+2.75+.05*i,.022,(-.4,.4,0)[i],1.) for i,g_ in enumerate((293.66,349.23,440))]
fx+=np.array([np.sin(2*np.pi*(73.4+d)*T)+.5*np.sin(2*np.pi*(146.8+d)*T) for d in(0,.3)])*ss(C[1]+2.1,C[1]+3.,T)*(1-ss(C[2]-.1,C[2]+.25,T))*.014
# Handy: Knopf, Blatt faehrt hoch, Papier auf dem Tisch
put(klack(1500,.06,85),C[3]+1.18,.22,0,.1);put(whoosh(.8,500,4200),C[3]+1.35,.06);papier(C[3]+1.55,.8,.05,.1);[put(glocke(g_,1.2),C[3]+d,.045,0,.6) for d,g_ in((2.45,587.33),(2.57,880))];papier(C[3]+4.1,.5,.045,-.2)
# Klingel im Flur, Schritte, Schloss, Tuer
for d,g_ in((.35,659.25),(.85,523.25)):t=q(1.5);put(flt(sum(np.sin(2*np.pi*g_*m*t)/m**1.5*np.exp(-t*(2.2+.8*m)) for m in(1,2.01,3.02)),2600),C[4]+d,.085,.15,.8)
for i in range(5):put(flt(klack(110,.16,26)[None],700),C[4]+.95+i*.33,.06+.022*i,.1,.45)
fx+=bett(200,900,an(C[4],C[5],.15))*.006
put(klack(780,.14,38),C[4]+2.24,.22,.1,.35);put(klack(430,.16,30),C[4]+2.34,.18,.1,.35);put(whoosh(1.1,200,1800),C[4]+2.3,.05,-.1);put(boom(38,3.),K,.30,0,.6);put(whoosh(1.,300,5000),K-.95,.07)
# Am Zaun: Grenze wird tuerkis und loest sich auf, Drohne weit oben
[put(glocke(g_,2.4),C[5]+.25+.09*i,.024,(-.4,0,.4)[i],1.) for i,g_ in enumerate((587.33,739.99,880))];fx+=rotor(.55*ss(C[5]-.1,C[5]+.3,T)*(1-ss(V-.5,V+.1,T)),215)*.014;tropfen(C[5],V,8,.008,.5)
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
T_=T_.replace('seg(M,26*B,16*B,.04,.04,.78)','seg(M,26*B,16*B+.04,.04,.04,.78);seg(M,42*B,2*B+.04,.04,.04,.78)').replace('/tmp/k','/tmp/h');exec(T_[T_.index('mu=np.zeros'):])
