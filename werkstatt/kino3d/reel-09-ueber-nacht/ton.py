# Ton „Über Nacht“: python3 ton.py Weitblick.mp3. Bausteine aus Reel 08 (ton.py). Ziel -20 LUFS.
import re
T_=open('/home/claude/tueren/ton.py').read();exec(T_[:T_.index('K=42*B')])
K=40*B                                              # Musikeinsatz mit den Fallschirmen
fx+=bett(200,1400,an(-1,C[1],.3)*(.6+.4*np.sin(T*.9)))*.011+bett(200,1200,an(C[2],V,.4)*(.6+.4*np.sin(T*.7)))*.010
vogel(.1,2.6,5,.010);vogel(C[1]+5.3,C[3],11,.014);vogel(C[3],C[4],3,.008)
gr=np.zeros(N)
for f,r,p in((4350,2.7,0),(4720,3.3,1)):gr+=np.sin(2*np.pi*f*T)*np.clip(np.sin(2*np.pi*r*T+p),0,1)**3*(.5+.5*np.sin(2*np.pi*38*T))
fx+=np.array([gr,np.roll(gr,900)])*ss(C[1]+.5,C[1]+1.6,T)*(1-ss(C[1]+4.6,C[1]+5.6,T))*.0055
# Drohne landet und laeuft aus (Aufsetzen bei 3,3 s)
fx+=rotor(ss(-.3,.2,T)*(1-ss(3.25,3.95,T)))*.045;put(klack(240,.16,34),3.28,.13,-.1,.1)
# Zeitraffer und Kuppel
put(whoosh(1.5,250,2600),C[1]+.0,.10,0,.3)
t0,t1=C[1]+1.35,C[1]+3.9;k=ss(t0,t1,T);f=150-78*k;ph=2*np.pi*np.cumsum(f)/SR;e=ss(t0,t0+.8,T)*(1-ss(C[1]+4.9,C[1]+6.1,T))
fx+=np.array([sum(np.sin(ph*m*(1+.002*c)+m)/m**1.2 for m in(1,1.5,2,3)) for c in(0,1)])*e*(.55+.45*k)*.018+bett(500,3800,e*(1-.7*ss(t1,t1+.8,T)))*.010
put(boom(36,3.2),t1,.34,0,.7);[put(glocke(g_,3.),t1+.03*i,.020,(-.4,.4,0)[i],1.2) for i,g_ in enumerate((293.66,440,587.33))]
# Handy: Treffer, Karte, Klartext, dann leuchtet die Kuppel auf
put(klack(1500,.06,85),C[3]+.28,.2,0,.1)
for dt,g_ in((1.05,587.33),(1.16,440)):put(glocke(g_,1.1),C[3]+dt,.05,0,.5)
put(klack(1900,.05,95),C[3]+2.0,.12,0,.1);put(whoosh(.9,300,2600),C[3]+1.75,.08);put(boom(44,2.0),C[3]+2.62,.20,0,.6)
fx+=np.array([np.sin(2*np.pi*(73.4+d)*T)+.5*np.sin(2*np.pi*(146.8+d)*T) for d in(0,.3)])*ss(C[3]+1.8,C[3]+2.8,T)*(1-ss(C[4]-.1,C[4]+.5,T))*.014
# Fallschirme: Rauschen im Fall, dann Knall des Stoffs; ferne leiser
for tz,g_,p in((.52,1,.05),(1.55,.7,.3),(2.06,.6,-.35),(3.10,.5,.1),(3.62,.55,.55)):
    put(whoosh(.55,300,3000),C[4]+tz-.35,.09*g_,p);n=int(.5*SR);u=np.arange(n)/SR;put(flt(nz(n),[120,2400],'band')*np.exp(-u*11)*np.minimum(1,u/.01)*(1+.6*np.sign(np.sin(2*np.pi*31*u))*np.exp(-u*7)),C[4]+tz+.16,.34*g_,p,.35);put(boom(70,.6),C[4]+tz+.18,.14*g_,p,.3)
fx+=bett(300,2200,an(C[5],V,.4)*(.6+.4*np.sin(T*3.1)**2))*.012
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
# Musik: ruhiger Teil bis zu den Fallschirmen, Einsatz auf Schlag 40
T_=T_.replace('seg(M,26*B,16*B,.04,.04,.78)','seg(M,26*B,14*B+.04,.04,.04,.78)').replace('/tmp/k','/tmp/n');exec(T_[T_.index('mu=np.zeros'):])
