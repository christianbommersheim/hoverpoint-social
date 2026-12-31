# Ton „Landebahn zu“: python3 ton.py Musik.mp3 -> ton.wav. Bausteine wie Reel 06. Ohne Stimme, -20 LUFS.
import re,sys
q0=open('/home/claude/hoverpoint-social/werkstatt/kino3d/reel-06-zehntausend-runden/ton.py').read();exec(q0[:q0.index('KL=C[4]')])
C=[b*B for b in(0,8,20,26,36,50,58)];G0=2.0
def tropf(t,g,p=0):x=q(.12);put(np.sin(2*np.pi*(900+900*x/.12)*x)*np.exp(-x*38),t,g,p,.5)
see=an(-1,G0,.06)+an(C[1],C[2],.10)+an(C[3],V+.3,.15)                     # Ufer: leises Plaetschern, Wind im Schilf
fx+=bett(300,1500,see*(.55+.45*np.sin(T*1.15)*np.sin(T*.61+1)))*.016+bett(2500,7000,see*(.6+.4*np.sin(T*.8+2)))*.0035
[tropf(rg.uniform(a,b),rg.uniform(.004,.012),rg.uniform(-.8,.8)) for a,b,n in((0,2,4),(4.3,10,16),(19,29,18)) for _ in range(n)]
vogel(4.6,9.5,5,.010);vogel(26.5,29.5,4,.009)
rot=np.interp(T,[0,1.7,2.0,2.02,C[1],C[1]+.3,9.6,C[2]],[.75,.95,.95,0,0,.55,.16,.10]);fx+=rotor(rot)*.085       # Drohne nah, dann entfernt sie sich
put(boom(44,2.2),G0,.46,0,.5)                                               # harter Schnitt auf die Bahn, Lichter gehen aus
for i in range(9):put(klack(1500-90*i,.10,55),2.38+.165*i,.13+.012*i,(-1)**i*.35,.6)
bahnluft=an(G0,C[1],.05)+an(C[2],C[3],.05);fx+=bett(70,420,bahnluft*(.7+.3*np.sin(T*1.4)))*.030+np.array([np.sin(2*np.pi*(58+d)*T) for d in(0,.4)])*bahnluft*.012
put(boom(42,2.0),C[2],.34,0,.5)
for i in range(16):put(klack(2100 if i%2 else 1800,.035,140),10.5+2.5*i/16,.075,.3,.3)     # Uhr im Zeitraffer
put(whoosh(2.6,140,1300),C[3]+.05,.10);put(whoosh(1.2),C[3]+1.75-1.0,.14);ts=C[3]+2.2       # Zone erscheint
z=q(3.0);put((np.sin(2*np.pi*98*z)+.6*np.sin(2*np.pi*147*z)+.3*np.sin(2*np.pi*196.6*z))*np.minimum(1,z/.5)*np.exp(-np.maximum(0,z-.8)*1.1),ts-.35,.07,0,.6);put(boom(46,1.8),ts,.28,0,.4)
put(whoosh(.9),C[4]-.8,.12);TA=C[4]+2.7+.23;put(klack(900,.07,70),TA,.18,-.2,.15);put(whoosh(.7,300,2600),TA+.25,.09)       # Tipp, Briefing faehrt hoch
put(glocke(587.33,1.0),TA+.95,.05,0,.6);put(glocke(880,1.6),TA+1.10,.045,0,.7)
put(whoosh(.8),C[5]-.75,.14)
j=q(4.6);u=j/4.6;je=(flt(rg.standard_normal(len(j)),[110,900],'band')+.35*flt(rg.standard_normal(len(j)),[1200,3600],'band')*np.exp(-u*3))*np.sin(np.pi*np.clip(u*1.12,0,1))**1.2;put(np.stack([je*(1-.3*u),je*(.8+.1*u)]),C[5]-.35,.20,0,.4)    # Flugzeug zieht zum Landen weg
put(whoosh(1.0),V-.8,.14);put(boom(42,2.6),V+.1,.40,0,.4)
mu=np.zeros((2,N));import librosa;Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0]
i=q0.index('def seg(');exec(q0[i:q0.index('seg(74.47+8*B')])
A0=74.47                                                                    # Weitblick: voller Einsatz auf Schlag 16 nach A0, hier genau auf „Diesmal mit Hoverpoint“
seg(A0+4*B,0,G0-.02,.05,.05,.8);seg(A0+8*B,C[1],C[2]-C[1],.35,.15,.75)
seg(A0+16*B-(C[4]-C[3]),C[3],C[4]-C[3],1.2,.05,.7);seg(A0+16*B,C[4],V-C[4],.01,.10);seg(128.18,V-.02,D-V+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean());x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={-20-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton.wav',shell=True,check=True);print(round(D,2),'s',L('ton.wav'),'LUFS')
b=sf.read('ton.wav')[0].mean(1);print([ (round(s,1),round(20*np.log10(np.sqrt((b[int(s*SR):int((s+1)*SR)]**2).mean())+1e-9),1)) for s in range(0,35)])
