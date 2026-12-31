# Teaser "Jeder Ort hat eine Antwort": Tisch, drei Welten, durchgehender Kameraweg.
# python film.py tisch|innen0|innen1|innen2 BREITE SAMPLES ORDNER bilder       (Bilder: "12,40" oder "0:607", ohne passende Szene werden sie uebersprungen)
import sys,os,time;HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
from welt import *
from drohne import drohne,OBJEKTIV
FPS=24;B=60/116.2;b=lambda x:x*B
D0,D1=[b(6.),b(17.),b(29.)],[b(8.8),b(19.6),b(31.8)]      # Sturz hinein
U0,U1=[b(13.),b(25.),b(41.)],[b(14.5),b(26.5),b(42.8)]    # wieder heraus
FL=[0,b(14.35),b(26.35)];ENDE=b(48.5);S=lambda a,c,x:float(ss(a,c,x))
def welt(t):return 0 if t<FL[1] else 1 if t<FL[2] else 2
# ---------- Gelaende (Tisch und innen identisch)
def fein(x,y,k=1):return k*(.0030*(fbm(x*46,y*46,3)-.45)+.0008*(fbm(x*210,y*210,2)-.4))
def h0(x,y):return .006*fbm(x*3+5,y*3,4)+.12*ss(.80,1.5,np.hypot(x,y))*fbm(x*2,y*2+3,5)*ss(-.3,.7,y)+fein(x,y,.45)
def c0(x,y,z,s):
    c=np.zeros(x.shape+(3,))+np.array(lin('#51652c'));p=vn(np.floor(x*4+y*1.1)*3.7,np.floor(y*3.4-x*.8)*2.9);c=mischen(c,'#94823c',ss(.35,.6,p)*.65);c=mischen(c,'#33491f',ss(.42,.62,fbm(x*9,y*9,5))*.6);return mischen(c,'#6d7a3a',ss(.45,.7,fbm(x*70,y*70,3))*.45)
def kk(x,y):return y*.75+x*.55+.10+.34*(fbm(x*1.8+2,y*1.8+7,4)-.45)
def h1(x,y):
    k=kk(x,y);d=ss(-.42,.10,k)*.13-.085;dn=.085*ss(.02,.30,k)*fbm(x*6,y*6+2,5,True);kl=.17*ss(.42,.55,k+.10*fbm(x*7,y*7,3))+.20*ss(.9,2.6,k)*fbm(x*1.7,y*1.7,5);return d+dn+kl+fein(x,y,.6)*ss(-.12,.02,k)
def c1(x,y,z,s):
    c=np.zeros(x.shape+(3,))+np.array(lin('#d8c092'));c=mischen(c,'#c2a672',ss(.4,.7,fbm(x*60,y*60,4))*.5);g=ss(.050,.080,z+.03*fbm(x*14,y*14,4)-.012);c=mischen(c,'#7c8644',g);c=mischen(c,'#4d6a30',ss(.16,.2,z));c=mischen(c,'#55682f',g*ss(.5,.65,fbm(x*50,y*50,3))*.8);c=mischen(c,'#c9c2b0',ss(.86,.66,s)*ss(.06,.1,z));return mischen(c,'#8a744c',ss(.012,.003,z)*.75)
def h2(x,y):
    r=np.hypot(x*1.05,(y+.30)*1.15);m=ss(.30,.95,r);rd=fbm(x*1.5+4.2,y*1.5+1.7,5,True)+.10*(fbm(x*7,y*7,4)-.5)+.05*(fbm(x*24,y*24,4,True)-.4);h=m*(.05+.86*np.clip(rd,0,2)**1.35)*(1+.5*ss(1.,3.2,r));return h*ss(-1.05,.35,y+.25*np.abs(x))-.055*(1-ss(.16,.40,r))+.012*fbm(x*8,y*8,4)+fein(x,y)*ss(.36,.44,r)
def c2(x,y,z,s):
    c=np.zeros(x.shape+(3,))+np.array(lin('#5a7a31'));c=mischen(c,'#33501f',ss(.42,.6,fbm(x*8,y*8,5)));c=mischen(c,'#8d9148',ss(.5,.7,fbm(x*30,y*30,4))*.5);fe=np.clip(ss(.90,.70,s+.1*(fbm(x*20,y*20,3)-.5))+ss(.20,.30,z),0,1);c=mischen(c,'#857d72',fe);c=mischen(c,'#5b554e',fe*ss(.4,.65,fbm(x*26,y*26+z*30,5)));c=mischen(c,'#f4f7fa',ss(.27,.36,z+.12*(fbm(x*10,y*10,5)-.5))*ss(.30,.55,s));return mischen(c,'#a59a7c',ss(.012,.0,z))
HF=[h0,h1,h2];CF=[c0,c1,c2];hh=lambda n,x,y:float(HF[n](np.array(float(x)),np.array(float(y))))
# ---------- Wege der Drohne in den Welten
MID=[(D0[i]+D1[i])/2+.10 for i in range(3)]
def weg(n,t):
    s=t-MID[n]
    if n==0:
        q=1-math.exp(-1.75*max(s+.25,0));return Vector((.10+.012*math.sin(t*1.3),-1.02+.555*q,.092-.034*q+.0016*math.sin(t*3.1)))
    if n==1:
        q=(s+.3)/4.0;return Vector((-.50+.62*q,-.028-.335*q-.02*math.sin(q*5),.030+.0035*math.sin(t*2.2)+.02*S(2.6,4.,s)))
    q=s+.3;return Vector((.055*math.sin(q*1.35),-.74+.150*q,.085-.062*S(.0,1.35,q)+.36*S(2.6,6.2,q)**1.35+.0015*math.sin(t*4)))
def neben(n,t):
    "Kamera relativ zur Drohne, Blickversatz, Bildwinkel"
    s=t-MID[n]
    if n==0:k=S(.7,2.6,s);return Vector((-.017*k+.001,-.024+.008*k,.0058-.0052*k)),Vector((.0105*k,.018,.0040+.0062*k)),52
    if n==1:k=S(.3,3.2,s);return Vector((-.011+.018*k,-.0215,.0010+.0020*k)),Vector((.003,.02,.0050)),52
    k=S(2.8,5.6,s);return Vector((-.004+.020*k,-.0225+.003*k,.0060-.0100*k)),Vector((-.004*k,.02,.0040+.0050*k)),54-6*k
GR_INNEN=[.0165,.0165,.0165]
def rot(n,t):
    v=(weg(n,t+.05)-weg(n,t-.05))/.10;a=(weg(n,t+.12)-2*weg(n,t)+weg(n,t-.12))/.0144;sc=.14
    gier=[0,-.75,0][n]+(-math.atan2(v.x,max(.03,v.y))*.45 if n==2 else 0)
    nick=max(-.42,min(.38,-(v.y if n!=1 else v.x*.8)*1.25-a.y*.55 if n!=1 else -v.length*1.2));roll=max(-.45,min(.45,a.x*1.1*sc*10));return Vector((nick,roll,gier))
# ---------- Tischkamera
QT=[Vector((-.52,-.98,.50)),Vector((.50,-.80,.50)),Vector((-.10,-.66,.56))]
def feder(t):return 1-math.exp(-8*t)*math.cos(12*t) if t>0 else 0
def tischdrohne(t):
    st=(-.075*math.exp(-7*(t-b(28)))*math.sin(15*(t-b(28))) if t>b(28) else 0)
    p=Vector((-1.9,-1.5,1.25)).lerp(QT[0],1-(1-S(b(1.2),b(4.6),t))**1.0)
    for k in(1,2):p=p.lerp(QT[k],feder(t-FL[k]+.05))
    if t>b(41):p=Vector((.62,-1.02,.70))
    return p+Vector((.010*math.sin(t*1.9),.008*math.sin(t*1.3+1),.016*math.sin(t*3.0)+st))
def zitter(t):return Vector((math.sin(t*2.1)*.010+math.sin(t*5.3+1)*.003,math.sin(t*1.7+2)*.006,math.sin(t*2.6+.5)*.008+math.sin(t*6.1)*.002))
def tischkam(t):
    if t>b(41):
        k=1-math.exp(-1.5*max(0,t-b(42)));return Vector((.55+.42*k,-3.75+.55*k,1.15-.25*k))+zitter(t)*.6,Vector((.98,-.45,.52)),29
    k=S(0,b(6),t);c=Vector((-1.05+.85*k,-2.45-1.20*k,.80+.92*k)) if t<b(9) else Vector((-.10+.05*(t-FL[max(1,welt(t))]),-3.62+.10*(t-FL[max(1,welt(t))]),1.72))
    z=Vector((-.20+.45*k,-.10,.26+.02*k)) if t<b(9) else Vector((.25,0,.28));return c+zitter(t),z,29
LI0,LI1=b(28.0),b(30.0)      # Flug ins Objektiv, ab LI1 ist die Innenwelt durch das Objektiv zu sehen (linse.py bis b(33))
def linse_ort(t):return tischdrohne(t)+.60*Vector((-OBJEKTIV[0],-OBJEKTIV[1],OBJEKTIV[2]))
def lage(t):
    "liefert Kamera, Ziel, Winkel, Drohnenort, Groesse, Tiefe e (0 Tisch, 1 innen), Abstand"
    n=welt(t);e=0.
    if n==2 and t<U0[2]:e=1. if t>=LI1 else 0.
    elif t>D0[n]:
        u=min(1,(t-D0[n])/(D1[n]-D0[n]));e=u*u*u*(u*(u*6-15)+10)
        if t>U0[n]:u=min(1,(t-U0[n])/(U1[n]-U0[n]));e=1-u*u*(3-2*u)
    TC,TT,tf=tischkam(t);Q=tischdrohne(t)
    if n==2 and LI0<t<LI1:
        A=linse_ort(t);u=(t-LI0)/(LI1-LI0);q=.12*u+.88*u**2.6;a=TC-A;d0=a.length;d=d0**(1-q)*.0125**q;di=(a/d0).slerp(Vector((0,-1,0)),min(1,S(0,.8,u)));k=d/d0
        return n,A+di*d,A+(TT-A)*k**1.1,tf+9*q,Q,.60,0.,9.
    if e<=0:return n,TC,TT,tf,Q,.60,0.,9.
    F=weg(n,t);o,l,f=neben(n,t);a=TC-F;d0=a.length;d1=o.length;d=d0**(1-e)*d1**e;di=(a/d0).slerp(o/d1,e**1.15) if e<1 else o/d1
    di=di+Vector((0,0,.95*math.sin(math.pi*min(1,e))**1.3));di.normalize();C=F+di*d;k=(d-d1)/(d0-d1);Z=F+l*e+(TT-F)*k**1.15;P=F+(Q-F)*k
    m=.0045
    if e>.6:C.z=max(C.z,hh(n,C.x,C.y)+m,.0075)
    if e>.98:C+=Vector((math.sin(t*9.1)*.00022,0,math.sin(t*11.3)*.00024+math.sin(t*23)*.00008))
    return n,C,Z,tf+(f-tf)*e+13*math.sin(math.pi*e)**2,P,.60**(1-e)*GR_INNEN[n]**e,e,d
def anteil(t):
    "Anteil der Innenwelt am Bild"
    n,*_,e,d=lage(t);return S(.80,.36,d) if e>0 else 0.
def kipp(t):
    n=welt(t);k=0
    for s,g in((FL[1],1),(FL[2],-1)):
        if t>s-.05:k+=g*.5*math.exp(-6*(t-s+.05))*math.sin(min(1,(t-s+.05)*9)*math.pi/2)
    return k
def dreh(t):
    a=.05*S(0,b(6),t)
    for s in FL[1:]:
        u=(t-(s-.12))/.62
        if u>0:u=min(u,1);a+=2*math.pi*(1.6*u*u if u<.4 else 1-(1-.256)*(1-(u-.4)/.6)**2.6)
    return a
# ---------- Zusatzszenen: SZENE=jagd (Bergwald) oder SZENE=sturm (Kueste), Zeit laeuft ab 0
SZENE=os.environ.get('SZENE')
if SZENE:
    LEN={'jagd':7.5,'sturm':7.0}[SZENE];SN={'jagd':2,'sturm':1}[SZENE];ENDE=LEN;MID=[.4]*3;FL=[0,99,99] if SN==0 else [0,-1,99] if SN==1 else [0,-2,-1];D0=[-9]*3;D1=[-8]*3;U0=[99]*3;U1=[100]*3
    # ruhige Kamerafluege: weite Boegen, gleichmaessiges Tempo (Christian, 31.12.: muss zu einer Kameradrohne passen)
    PK={'jagd':[(-.64,-.62,.050),(-.53,-.55,.050),(-.41,-.485,.052),(-.29,-.425,.058),(-.17,-.36,.066),(-.05,-.285,.080),(.07,-.20,.100),(.18,-.105,.130),(.28,.00,.170)],
        'sturm':[(-.95,-.90,.30),(-.82,-.87,.42),(-.68,-.84,.56),(-.53,-.81,.68),(-.37,-.79,.78),(-.20,-.78,.85),(-.03,-.78,.90),(.14,-.79,.93),(.30,-.80,.95)]}[SZENE]
    def _bahn():
        n=400;K=[Vector(PK[0])*2-Vector(PK[1])]+[Vector(p) for p in PK]+[Vector(PK[-1])*2-Vector(PK[-2])];o=[]
        for i in range(n+1):
            u=i/n*(len(PK)-1);k=min(int(u),len(PK)-2);f=u-k;a,b_,c,d=K[k:k+4];o.append(.5*((2*b_)+(c-a)*f+(2*a-5*b_+4*c-d)*f*f+(3*b_-a-3*c+d)*f*f*f))
        xy=np.array([[p.x,p.y] for p in o]);g=HF[SN](xy[:,0],xy[:,1]);g=np.maximum(g,-.004 if SN==2 else .004);k=26;g=np.array([g[max(0,i-k):i+k+1].max() for i in range(n+1)]);w=np.hanning(121);w/=w.sum();g=np.convolve(np.pad(g,60,'edge'),w,'valid')
        for p,h in zip(o,g):p.z+=float(h)
        L_=np.cumsum([0]+[(o[i+1]-o[i]).length for i in range(n)]);return o,L_
    BAHN,BL=_bahn()
    def weg(n,t):
        u=(t+.35)/(LEN+.75);u=u*(.74+.26*u) if SZENE=='jagd' else u*(1.06-.06*u);u=min(max(u,0),1)*BL[-1];i=min(int(np.searchsorted(BL,u)),len(BAHN)-1);i=max(i,1);f=(u-BL[i-1])/max(1e-9,BL[i]-BL[i-1]);p=BAHN[i-1].lerp(BAHN[i],float(f))
        if SZENE=='sturm':
            for t0,a in((2.15,1.),(4.6,.55)):
                if t>t0:q=t-t0;p=p+Vector((.010*a*(1-math.exp(-5*q))*math.exp(-1.2*q),-.004*a*math.sin(4*q)*math.exp(-1.5*q),-.007*a*math.sin(min(math.pi,3.6*q))*math.exp(-.8*q)))
            p=p+Vector((.0011*math.sin(t*17),0,.0016*math.sin(t*13+1)))
        return p
    def _dir(t,e=.09):v=weg(SN,t+e)-weg(SN,t-e);return v
    def lage(t):
        P=weg(SN,t);v=_dir(t,.10).normalized();b4=weg(SN,t-(.17 if SZENE=='jagd' else .0));s_=Vector((v.y,-v.x,0)).normalized()
        if SZENE=='jagd':
            C=P-v*.031+Vector((0,0,.0075))+s_*(.009*math.sin(t*.45+.6));h=hh(2,C.x,C.y)+.008;C.z=max(C.z,h);Z=P+_dir(t+.18,.10).normalized()*.022+Vector((0,0,.001));f=56
            C+=Vector((math.sin(t*3.1)*.00012,0,math.sin(t*3.7)*.00012))
        else:
            ho=float(ss(.25,.75,P.z));v=Vector((v.x,v.y,v.z*.55)).normalized();C=P-v*.026-s_*(-.020)+Vector((0,0,.004+.010*ho+.004*math.sin(t*.8)));C.z=max(C.z,.022);Z=P+v*.022-s_*.012+Vector((0,0,.004-.017*ho));f=60;C+=Vector((math.sin(t*9)*.00025,0,math.sin(t*11)*.00025))
        return SN,C,Z,f,P,GR_INNEN[SN],1.,.03
    def anteil(t):return 1.
    def welt(t):return SN
    def rot(n,t):
        v=_dir(t);a=(weg(n,t+.11)-2*weg(n,t)+weg(n,t-.11))/.0121;g=-math.atan2(v.x,v.y);q=Vector((math.cos(g),math.sin(g),0));l=a.dot(q);nick=-.16+max(-.12,min(.12,math.atan2(v.z,Vector((v.x,v.y)).length)));roll=max(-.32,min(.32,l*1.0))
        if SZENE=='sturm':
            for t0,w in((2.15,1.),(4.6,.6)):
                if t>t0:u=t-t0;roll+=w*.50*math.sin(5.6*u)*math.exp(-1.5*u);nick+=w*.18*math.sin(4.6*u)*math.exp(-1.6*u);g+=w*.12*math.sin(3.6*u)*math.exp(-1.4*u)
        if SZENE=='sturm':roll+=.035*math.sin(7.1*t)+.03*math.sin(11.3*t+1);nick+=.02*math.sin(8.3*t+2)
        return Vector((nick,roll,g))
if __name__=='__main__':
    MODE,BR,SPP,OUT,WAS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]),sys.argv[5]
    bilder=list(range(*map(int,WAS.split(':')))) if ':' in WAS else[int(x) for x in WAS.split(',')]
    N=int(MODE[-1]) if MODE!='tisch' else -1;INN=N>=0
    bilder=[f for f in bilder if (anteil(f/FPS)>0 and welt(f/FPS)==N if INN else anteil(f/FPS)<1) and f/FPS<ENDE and not os.path.exists(f'{OUT}/{MODE}_{f:04d}.png')]
    if not bilder:sys.exit()
    os.makedirs(OUT,exist_ok=True);os.chdir(HIER);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(3);t00=time.time()
    wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;WT=wo.node_tree;BG=WT.nodes['Background']
    # ---- Material mit Dunst
    def dunst(M,d0,d1,c,mx):
        t=M.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];src=o.inputs[0].links[0].from_socket;m=t.nodes.new('ShaderNodeMixShader');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*lin(c),1);e.inputs[1].default_value=DS;cd=t.nodes.new('ShaderNodeCameraData');r=t.nodes.new('ShaderNodeMapRange')
        r.interpolation_type='SMOOTHSTEP'
        for i,v in enumerate((d0,d1,0,mx)):r.inputs[i+1].default_value=v
        t.links.new(cd.outputs['View Distance'],r.inputs[0]);t.links.new(r.outputs[0],m.inputs[0]);t.links.new(src,m.inputs[1]);t.links.new(e.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0]);return M
    DS=.55;DC=['#e6b894','#dccdb8','#b9cbe0'][max(0,N)];DU=(lambda M:dunst(M,.25,[5.5,6.,6.5][N],DC,[.55,.50,.50][N])) if INN else (lambda M:M)
    GM=DU(vcol('boden',.92,.45,170));BM=DU(vcol('laub',.75));BM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0
    # ---- Baeume mit Aesten statt Kegeln
    def netz(v,f,c):
        me=D.meshes.new('baum');me.from_pydata(v,[],f);a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');q=np.ones((len(v),4),'f');q[:,:3]=np.array(c);a.data.foreach_set('color',q.ravel());me.materials.append(BM);return me
    def stamm(v,f,c,h,r,co='#4a3828'):
        b0=len(v)
        for z,q in((-.05,r),(h,r*.25)):
            for i in range(7):v.append((q*math.cos(i*.8976),q*math.sin(i*.8976),z));c.append(np.array(lin(co)))
        f+=[(b0+i,b0+(i+1)%7,b0+7+(i+1)%7,b0+7+i) for i in range(7)]
    def fichte(sd):
        rn=random.Random(sd);v=[];f=[];c=[];stamm(v,f,c,.98,.016);L=24
        for k in range(L):
            z=.10+.86*k/L;r=.235*(1-k/L)**.8+.012;m=max(5,int(11-5*k/L))
            for i in range(m):
                a=2*math.pi*(i+rn.random()*.6)/m+k*1.3;rr=r*rn.uniform(.7,1.15);ca,sa=math.cos(a),math.sin(a);n=7;b0=len(v);hl=rn.uniform(.75,1.2)
                for j in range(n+1):
                    u=j/n;w=rr*.23*(1-u)**.6*(1. if j%2 else .45)+.002;x=rr*u;zz=z-.34*rr*u+.12*rr*u*u*1.6
                    for q in(-1,0,1):v.append((x*ca-q*w*sa,x*sa+q*w*ca,zz-(abs(q))*w*.55));c.append(np.array(lin('#1c3320'))*(1-u)*hl+np.array(lin('#4c6b3a'))*u*hl)
                for j in range(n):
                    for q in(0,1):f.append((b0+j*3+q,b0+j*3+q+1,b0+j*3+q+4,b0+j*3+q+3))
        return netz(v,f,c)
    def laub(sd):
        rn=random.Random(sd);v=[];f=[];c=[];stamm(v,f,c,.6,.028);bl=[(rn.uniform(-.17,.17),rn.uniform(-.17,.17),rn.uniform(.45,.78),rn.uniform(.15,.25)) for _ in range(8)]
        for _ in range(1900):
            x,y,z,R=rn.choice(bl);d=Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1))).normalized();R*=rn.uniform(.72,1.05);p=Vector((x,y,z))+d*R;s=rn.uniform(.018,.034);e=d.cross(Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1)))).normalized();g=(d+.5*Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1)))).normalized().cross(e).normalized();b0=len(v);h=rn.uniform(.55,1.25)*(.55+.45*(d.z*.5+.5))
            v+=[tuple(p-e*s),tuple(p-g*s*.6),tuple(p+e*s),tuple(p+g*s*.6)];c+=[np.array(lin('#5f7a30'))*h]*4;f.append((b0,b0+1,b0+2,b0+3))
        return netz(v,f,c)
    def buschel(sd,co='#77893c',n=16,lean=.5):
        rn=random.Random(sd);v=[];f=[];c=[]
        for _ in range(n):
            a=rn.random()*6.28;x,y=rn.gauss(0,.28),rn.gauss(0,.28);h=rn.uniform(.5,1.1);l=rn.uniform(.1,lean);w=.035;b0=len(v);q=rn.uniform(.6,1.25)
            for u in(0,.5,1):
                for s in(-1,1):v.append((x+math.cos(a)*l*u*u-s*math.sin(a)*w*(1-u*.95),y+math.sin(a)*l*u*u+s*math.cos(a)*w*(1-u*.95),h*u));c.append(np.array(lin(co))*q*(.35+.75*u))
            f+=[(b0,b0+1,b0+3,b0+2),(b0+2,b0+3,b0+5,b0+4)]
        return netz(v,f,c)
    FI=[fichte(i) for i in range(4)];LA=[laub(i) for i in range(4)]
    def punkte(sd,n,ok,s0,s1,hf,R0=0,R=.95):
        r=random.Random(sd);o=[];k=0
        while len(o)<n and k<n*30:
            k+=1;a=r.random()*6.283;q=math.sqrt(r.random()*(R*R-R0*R0)+R0*R0);x,y=q*math.cos(a),q*math.sin(a);s=r.uniform(s0,s1);z=float(hf(np.array(x),np.array(y)))
            if ok(x,y,z):o.append((x,y,z,s))
        return o
    F3=lambda x,y,f,a=0.,b_=0.,o=3:float(fbm(np.array(x*f+a),np.array(y*f+b_),o))
    WEG=[[weg(n,MID[n]+.1*i-.4) for i in range(64)] if not SZENE else [weg(n,LEN*i/160) for i in range(161)] for n in range(3)]
    def fern(n,x,y,d):return all((p.x-x)**2+(p.y-y)**2>d*d for p in WEG[n])
    ALU=mat('g1','#aebabd',.35)
    WELT=[None]*3;FLIEG=None;ZE=None
    TE=empty('teller')
    def boden(n,par):
        if not INN:return scheibe('g',HF[n],CF[n],GM,par,n=400 if n==2 else 260)
        m=WEG[n][60 if SZENE else 18];nr,na=(1000,1200) if n==2 else (640,1000);r=np.concatenate([[0],np.geomspace(.0012,.02,60),np.geomspace(.0204,9.,nr-61)]);a=np.linspace(0,2*np.pi,na,endpoint=False);X=np.outer(r,np.cos(a))+m.x;Y=np.outer(r,np.sin(a))+m.y;h=HF[n];Z=h(X,Y);g=np.maximum(1e-3,.004*r[:,None]);sl=1/np.sqrt(1+((h(X+g,Y)-Z)/g)**2+((h(X,Y+g)-Z)/g)**2);i=np.arange(nr-1)[:,None]*na+np.arange(na);j=np.arange(nr-1)[:,None]*na+(np.arange(na)+1)%na
        return mesh('g',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i,i+na,j+na,j],-1).reshape(-1,4),GM,True,CF[n](X,Y,Z,sl).reshape(-1,3),par)
    def wasser(n,par,z,R,tief,flach,bump):
        nr,na=(420,700) if INN else (120,300);m=WEG[n][60 if SZENE else 18] if INN else Vector((0,0,0));R=7. if INN and n==1 else R;c0_=(0,-.30) if n==2 and INN else (m.x,m.y);r=np.linspace(0,1,nr)**(2.6 if INN and n==1 else 1)*R;a=np.linspace(0,2*np.pi,na,endpoint=False);X=(np.outer(r,np.cos(a))+c0_[0]).ravel();Y=(np.outer(r,np.sin(a))+c0_[1]).ravel();h=HF[n](X,Y);k=np.exp(np.clip(h-z,-1,0)*30)[:,None];C=np.array(lin(tief))*(1-k)+np.array(lin(flach))*k
        if n==1:
            w=np.exp(-((h-z+.0045)/.0035)**2)*(.35+.65*ss(.35,.6,fbm(X*46,Y*46,4)))+.55*np.exp(-((h-z+.017)/.0022)**2)*ss(.42,.6,fbm(X*22,Y*22,4));w=np.clip(w,0,1)[:,None];C=C*(1-w)+w*.85
        f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nr-1) for j in range(na)]
        M=mat('w',r=.06 if not INN else .035);t=M.node_tree;q=t.nodes['Principled BSDF'];q.inputs['Specular IOR Level'].default_value=.65;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='Col';t.links.new(at.outputs['Color'],q.inputs['Base Color']);co=t.nodes.new('ShaderNodeTexCoord');vor=q.inputs['Normal']
        lk=None
        for sc_,st in((38,bump),(190,bump*.8)) if INN else ((38,bump),):
            no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=sc_;no.inputs['Detail'].default_value=4;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=.0026 if INN else .01;t.links.new(co.outputs['Object'],no.inputs['Vector']);t.links.new(no.outputs[0],u.inputs['Height'])
            if lk:t.links.new(lk,u.inputs['Normal'])
            lk=u.outputs[0]
        t.links.new(lk,vor);return mesh('w',np.c_[X,Y,np.full(len(X),z)],f,DU(M),True,C,par)
    def flieger(par,s,hell=False):
        g=empty('fl',par);g.scale=(s,)*3;Wm=mat('fw','#eef2f3',.22,**{'Coat Weight':.6});Bl=mat('lt','#0b6f7d',.25);Gr=mat('trieb','#9aa5a9',.25,.8)
        r=lathe('r',[(.0015,-.140),(.006,-.120),(.011,-.095),(.0165,-.055),(.0170,.085),(.0155,.108),(.0115,.126),(.0055,.137),(.0008,.140)],Wm,40,g);r.rotation_euler[0]=-math.pi/2
        def fluegel(pt,d,m):o=mesh('f',pt,[(0,1,2,3)],m,False,par=g);q=o.modifiers.new('s','SOLIDIFY');q.thickness=d;q.offset=0;q=o.modifiers.new('b','BEVEL');q.width=d*.45;q.segments=2;return o
        for s_ in(-1,1):
            fluegel([(s_*.010,.040,-.008),(s_*.140,-.048,.006),(s_*.141,-.062,.006),(s_*.010,-.026,-.008)],.0032,Wm);fluegel([(s_*.140,-.048,.006),(s_*.145,-.066,.021),(s_*.145,-.072,.021),(s_*.141,-.062,.006)],.0016,Bl);fluegel([(s_*.004,-.098,.006),(s_*.052,-.128,.010),(s_*.052,-.138,.010),(s_*.004,-.124,.006)],.002,Wm)
            e=lathe('t',[(.0060,-.018),(.0088,-.006),(.0092,.014),(.0080,.0175),(.0070,.0160),(.002,.006)],Gr,32,g);e.location=(s_*.047,.028,-.0155);e.rotation_euler[0]=-math.pi/2
            li=lathe('sl',[(.0022,0),(.0022,.001)],mat('sch',em='#fff3da',es=900 if hell else 40),16,g);li.location=(s_*.016,.045,-.010);li.rotation_euler[0]=-math.pi/2
            li=lathe('nl',[(.0016,0),(.0016,.002)],mat('nav',em='#ff2a1a' if s_<0 else '#25ff70',es=160),12,g);li.location=(s_*.145,-.060,.021)
            for i in range(26):box('fe',.0006,.0022,.0030,(s_*.01665,.088-i*.0062,.0042),mat('fen','#0b1418',.1) if i==0 else D.materials['fen'],g,0)
        fluegel([(0,-.090,.014),(0,-.128,.062),(0,-.143,.062),(0,-.130,.013)],.0024,Bl)
        box('cock',.016,.008,.0045,(0,.1235,.0052),D.materials['fen'],g,.001);return g
    def bau0(W):
        global FLIEG,ZE
        boden(0,W);AS=DU(korn_(mat('asphalt','#2a2f32',.78)));WE=DU(mat('strich','#dfe5e4',.6));RW=empty('rw',W);RW.rotation_euler[2]=.62;RW.scale=(.68,)*3;RW.location=(.02,.12,.004)
        box('bahn',.20,1.72,.008,(-.10,0,.010),AS,RW,.001);box('roll',.09,1.35,.008,(.18,0,.0095),AS,RW,.001)
        for q in(-.55,0,.55):box('quer',.30,.07,.008,(.04,q,.0090),AS,RW,.001)
        box('vorfeld',.42,.52,.008,(.40,.05,.0098),DU(korn_(mat('beton','#6b7476',.8))),RW,.001)
        for i in range(17):box('s',.008,.055,.0006,(-.10,-.8+i*.1,.0142),WE,RW,0)
        for y in(-.82,.82):
            for i in range(6):box('s',.012,.06,.0006,(-.175+i*.03,y,.0142),WE,RW,0)
        RL=mat('rl',em='#ffd9a0',es=30);RT=mat('rt',em='#39ff8c',es=30)
        for i in range(30):
            for x in(-.205,.005):box('l',.0026 if INN else .006,.0026 if INN else .006,.0036 if INN else .008,(x,-.85+i*.0586,.0158 if INN else .018),RL if 0<i<29 else RT,RW,0)
        GG=mat('fenster','#0c2b33',.06,em='#ffc98a',es=1.1);box('term',.12,.44,.085,(.60,.05,.055),ALU,RW,.008);box('termg',.123,.42,.035,(.60,.05,.060),GG,RW,.003)
        for i in range(22):box('st',.1245,.0025,.085,(.60,-.15+i*.019,.055),ALU,RW,0)
        tw=lathe('turm',[(.032,0),(.022,.03),(.020,.23),(.046,.26),(.050,.285)],ALU,56,RW);tw.location=(.45,.42,.01);tk=lathe('kanzel',[(.048,.285),(.060,.325)],GG,40,tw);lathe('dach',[(.063,.325),(.058,.338),(.004,.345),(.003,.40)],ALU,40,tw);lathe('rot',[(.006,.40),(.006,.41)],mat('rotl',em='#ff3b30',es=60),12,tw)
        for x,y in((.44,.17),(.44,-.04)):g=flieger(RW,.8);g.location=(x,y,.038);g.rotation_euler[2]=-1.57
        FLIEG=flieger(RW,1.05,True)
        c_,s_=math.cos(-.62),math.sin(-.62)
        def frei(x,y):
            x,y=(x-.02)/.68,(y-.12)/.68;u,v=x*c_-y*s_,x*s_+y*c_;return not(-.28<u<.74 and abs(v)<.96)
        ok=lambda x,y,z:frei(x,y) and F3(x,y,4.,9)>.40 and fern(0,x,y,.085)
        streu('b',LA+FI[:1],punkte(1,300,ok,.05,.09,h0),W,BM)
        if INN:
            streu('b',LA+FI[:2],punkte(2,3800,lambda x,y,z:F3(x,y,2.2,9)>.43 and (math.hypot(x,y)>1.0),.05,.10,h0,.95,5.5),W,BM);gr=[buschel(i) for i in range(5)]+[buschel(9,'#a89a50')];r=random.Random(4);pt=[]
            for _ in range(15000):
                p=WEG[0][r.randrange(8,60)];d=.12*r.random()**1.4;a=r.random()*6.28;x,y=p.x+d*math.cos(a),p.y+d*math.sin(a)
                if frei(x,y):pt.append((x,y,hh(0,x,y)-.0003,r.uniform(.0022,.0052)))
            streu('gr',gr,pt,W,BM)
        ZE=empty('ze',W);zone('ctr',form(0,.16,.62,.62,1.1,un=.09),0.,.56,'#ff3528',ZE,1.5,INN)
    def bau1(W):
        boden(1,W);wasser(1,W,.004,.999,'#04506a','#3fc6bd',.25 if not INN else .5);lx,ly=.42,.44;LT=empty('lt',W);LT.location=(lx,ly,hh(1,lx,ly)-.01);RO=mat('lrot','#b52a22',.4);WS=mat('lws','#eef0ec',.45)
        for i in range(5):lathe('l',[(.046-.004*i,.07*i),(.046-.004*(i+1),.07*(i+1))],RO if i%2 else WS,64,LT)
        lathe('l',[(.026,.35),(.040,.352),(.040,.357)],mat('sw','#15191b',.4),56,LT);lathe('l',[(.019,.358),(.019,.40)],mat('lamp',em='#ffd9a0',es=40),32,LT);lathe('l',[(.030,.40),(.018,.418),(.003,.43)],RO,40,LT)
        for i in range(16):q=lathe('g',[(.0008,.357),(.0008,.372)],D.materials['sw'],8,LT);q.location=(.0385*math.cos(i*.3927),.0385*math.sin(i*.3927),0)
        box('haus',.11,.08,.05,(.11,-.01,.025),WS,LT,.003);mesh('dach',[(.05,-.055,.05),(.17,-.055,.05),(.17,.035,.05),(.05,.035,.05),(.05,-.01,.09),(.17,-.01,.09)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],RO,False,par=LT)
        if not INN:
            sw=lathe('rand',[(1.0004,-.099),(1.0004,.0035)],mat('rand','#06566c',.12),200,W)
        streu('b',LA+FI,punkte(1,230,lambda x,y,z:z>.10 and math.hypot(x-.46,y-.43)>.15,.05,.10,h1),W,BM)
        if INN:
            streu('b',LA+FI,punkte(2,3600,lambda x,y,z:z>.075 and F3(x,y,2.6)>.40,.05,.11,h1,.95,4.5),W,BM);du=[buschel(i,'#a9a45c',18,.8) for i in range(6)]
            streu('d',du,punkte(5,9000,lambda x,y,z:.036<z<.16 and F3(x,y,16.,3)>.42,.007,.015,h1,0,1.),W,BM)
        zone('nsg',form(-.30,.42,.42,.27,2.2,un=.2),.03,.40,'#ffae1f',W,1.5,INN)
    def bau2(W):
        boden(2,W);wasser(2,W,-.004,.62,'#053c4c','#2aa39c',.12 if not INN else .30);ok=lambda x,y,z:.008<z<.23 and F3(x,y,5.,0,3)>.36 and fern(2,x,y,.017 if SZENE else .035)
        streu('b',FI,punkte(1,950,ok,.045,.085,h2),W,BM)
        if INN:
            if SZENE:streu('b',FI,punkte(7,2600,lambda x,y,z:.006<z<.26 and .017<min(math.hypot(p.x-x,p.y-y) for p in WEG[2])<.20,.055,.10,h2,0,1.2),W,BM)
            streu('b',FI,punkte(2,4600,lambda x,y,z:.012<z<.30 and F3(x,y,2.4,0,3)>.36 and fern(2,x,y,.017),.05,.09,h2,.95,4.5),W,BM);gr=[buschel(i,'#7f9340') for i in range(6)];streu('g',gr,punkte(3,9000,lambda x,y,z:.004<z<.05,.003,.0075,h2,0,.75),W,BM)
        else:zone('frei',form(-.02,-.30,.40,.32,.6,un=.12),.012,.05,'#28f08c',W,1.4)
    def korn_(M):
        t=M.node_tree;q=t.nodes['Principled BSDF'];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=260;n.inputs['Detail'].default_value=5;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.3;u.inputs['Distance'].default_value=.0006;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],q.inputs['Normal']);return M
    BAU=[bau0,bau1,bau2]
    for i in range(3):
        if not INN or i==N:WELT[i]=empty(f'w{i}',TE);BAU[i](WELT[i])
    LIC=[]
    def fl(n,loc,ziel,w,h,e,c):
        l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=lin(c);o=D.objects.new(n,l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(ziel)-Vector(loc)).to_track_quat('-Z','Y').to_euler();LIC.append((l,e));return o
    TAF=[];TEL=None;RL_=None
    if not INN:
        BG.inputs[0].default_value=(.0022,.0040,.0058,1)
        def bildmat(n,file,es,r=.5):
            M=mat(n,'#05080a',r);t=M.node_tree;q=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(os.path.abspath(file));t.links.new(i.outputs[0],q.inputs['Emission Color']);q.inputs['Emission Strength'].default_value=es;return M
        def flaeche(n,w,h,mt,loc,par=None):
            o=mesh(n,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],mt,False,par=par);u=o.data.uv_layers.new();[setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];o.location=loc;return o
        H=mat('holz','#5a3420',.38,**{'Coat Weight':.25,'Coat Roughness':.25});t=H.node_tree;Nn=t.nodes.new;K=t.links.new;q=t.nodes['Principled BSDF'];co=Nn('ShaderNodeTexCoord');mp=Nn('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,7,1);n1=Nn('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=2.2;n1.inputs['Detail'].default_value=9;n1.inputs['Distortion'].default_value=.9
        cr=Nn('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.33;cr.color_ramp.elements[0].color=(*lin('#24120a'),1);cr.color_ramp.elements[1].position=.68;cr.color_ramp.elements[1].color=(*lin('#6b4327'),1);bu=Nn('ShaderNodeBump');bu.inputs['Strength'].default_value=.12
        K(co.outputs['Object'],mp.inputs[0]);K(mp.outputs[0],n1.inputs['Vector']);K(n1.outputs[0],cr.inputs[0]);K(cr.outputs[0],q.inputs['Base Color']);K(n1.outputs[0],bu.inputs['Height']);K(bu.outputs[0],q.inputs['Normal'])
        box('tisch',12,5.6,.16,(0,.1,-.31),H,None,.03);box('matteK',5.0,2.90,.022,(0,0,-.221),mat('gummi','#07090a',.75),None,.008);flaeche('matte',3.96,2.64,bildmat('mt','matte.png',.55,.7),(0,0,-.2085))
        lathe('fuss',[(1.02,-.208),(1.05,-.20),(1.05,-.15),(1.04,-.142)],mat('alu_','#1c2226',.28,1),160);RL_=mat('ring',em='#19d3ea',es=7);lathe('licht',[(1.043,-.141),(1.043,-.128)],RL_,160);lathe('platte',[(1.03,-.127),(1.045,-.12),(1.045,-.085),(1.035,-.078)],mat('alu2','#39434a',.22,1),160,TE)
        def rahmen(x,y,z,ry,w,h,mt,n):g=empty(n);g.location=(x,y,z);g.rotation_euler=(math.pi/2-.06,0,ry);flaeche(n,w,h,mt,(0,0,.012),g);box(n+'r',w+.03,h+.03,.02,(0,0,0),mat('rahm','#0a1012',.2,.6),g,.006);return g
        TAF=[rahmen(1.50,.80,.36,-.30,.80,.96,bildmat(f'tf{i}',f't{i}.png',1.5,.25),f'tafel{i}') for i in range(3)]
        TEL=empty('telefon');TEL.location=(1.42,-.60,.44);TEL.rotation_euler=(math.pi/2-.10,0,-.10);box('gehaeuse',.62,1.262,.052,(0,0,-.002),mat('titan','#565e62',.28,1),TEL,.085);box('glasr',.606,1.248,.054,(0,0,.0005),mat('glasr','#030506',.05),TEL,.079);flaeche('schirm',.570,1.163,bildmat('sch','karte.png',.85,.12),(0,0,.0285),TEL)
        box('hoerer',.10,.014,.002,(0,.602,.028),mat('hoe','#020303',.3),TEL,.004)
        for y in(.12,.26):box('knopf',.006,.10,.018,(.312,y,-.002),D.materials['titan'],TEL,.003)
        fl('haupt',(-2.6,1.6,3.4),(0,0,.1),1.0,1.0,300,'#ffd9b0');fl('kante',(3.2,1.9,2.2),(0,0,.2),.6,1.8,85,'#5fd0ff');fl('oben',(0,-1.2,4.2),(0,0,0),2.2,2.2,70,'#dfeeff');fl('vorn',(-1.6,-4.2,1.9),(0,-.4,.3),1.2,1.2,45,'#ffe9d0')
    else:
        # Himmel mit Wolken
        sk=WT.nodes.new('ShaderNodeTexSky');ty=[i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items];sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in ty else ty[0];el=math.radians([15,19,27][N]);az=math.atan2(-2.6,[1.6,1.0,-1.5][N])
        for k,v in dict(sun_elevation=el,sun_rotation=az,sun_disc=False,altitude=600,air_density=1.1,ozone_density=2.).items():
            try:setattr(sk,k,v)
            except Exception as e:print('sky',k,e)
        Nn=WT.nodes.new;K=WT.links.new;co=Nn('ShaderNodeTexCoord');sp=Nn('ShaderNodeSeparateXYZ');K(co.outputs['Generated'],sp.inputs[0]);mz=Nn('ShaderNodeMath');mz.operation='MAXIMUM';mz.inputs[1].default_value=.02;K(sp.outputs[2],mz.inputs[0]);ad=Nn('ShaderNodeMath');ad.inputs[1].default_value=.10;K(mz.outputs[0],ad.inputs[0]);cx=[]
        for i in(0,1):q=Nn('ShaderNodeMath');q.operation='DIVIDE';K(sp.outputs[i],q.inputs[0]);K(ad.outputs[0],q.inputs[1]);cx.append(q)
        cb=Nn('ShaderNodeCombineXYZ');K(cx[0].outputs[0],cb.inputs[0]);K(cx[1].outputs[0],cb.inputs[1]);cb.inputs[2].default_value=3.1+N*4;nz=Nn('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.85;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.56;nz.inputs['Distortion'].default_value=.35;K(cb.outputs[0],nz.inputs['Vector']);mr=Nn('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP'
        for i,v in enumerate((.47,.72,0,.85)):mr.inputs[i+1].default_value=v
        K(nz.outputs[0],mr.inputs[0]);hr=Nn('ShaderNodeMapRange');[setattr(hr.inputs[i+1],'default_value',v) for i,v in enumerate((.0,.10,.15,1))];K(sp.outputs[2],hr.inputs[0]);mu=Nn('ShaderNodeMath');mu.operation='MULTIPLY';K(mr.outputs[0],mu.inputs[0]);K(hr.outputs[0],mu.inputs[1])
        sd=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)));dp=Nn('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=sd;K(co.outputs['Generated'],dp.inputs[0]);gl=Nn('ShaderNodeMapRange');[setattr(gl.inputs[i+1],'default_value',v) for i,v in enumerate((.35,1.,0,1))];K(dp.outputs['Value'],gl.inputs[0])
        wc=Nn('ShaderNodeMix');wc.data_type='RGBA';wc.inputs[6].default_value=(*[v*7 for v in lin(['#c98a86','#dfe3ea','#cfd9e8'][N])],1);wc.inputs[7].default_value=(*[v*17 for v in lin(['#ffb070','#ffe2b8','#ffe0b4'][N])],1);K(gl.outputs[0],wc.inputs[0]);mi=Nn('ShaderNodeMix');mi.data_type='RGBA';K(mu.outputs[0],mi.inputs[0]);K(sk.outputs[0],mi.inputs[6]);K(wc.outputs[2],mi.inputs[7]);K(mi.outputs[2],BG.inputs[0]);BG.inputs[1].default_value=[.13,.115,.17][N]
        if SZENE=='sturm':
            [setattr(mr.inputs[i+1],'default_value',v) for i,v in enumerate((.34,.70,0,1.))];wc.inputs[6].default_value=(.55,.72,.90,1);wc.inputs[7].default_value=(1.5,1.55,1.5,1);nz.inputs['Distortion'].default_value=.25;nz.inputs['Scale'].default_value=1.3;[WT.links.remove(k_) for k_ in list(mi.inputs[6].links)];mi.inputs[6].default_value=(2.6,3.0,3.4,1);BG.inputs[1].default_value=.16
        l=D.lights.new('s','SUN');SO=l;l.energy=[8.5,8.,9.][N];l.angle=math.radians(.8);l.color=lin(['#ffb679','#ffd6a4','#ffd29c'][N]);o=D.objects.new('s',l);bpy.context.collection.objects.link(o);o.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
    DR,PR,GI=drohne();FW=fl('fuell',(0,0,0),(0,1,0),1,1,1,'#fff0dc') if INN else None
    if INN:
        # Aufheller fuer die Drohne, winzig wie sie selbst
        FW.data.size=FW.data.size_y=.03;FW.data.energy=.0026
    cam=D.cameras.new('c');CO=D.objects.new('c',cam);bpy.context.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.dof.use_dof=True;cam.clip_start=.0008 if INN else .003;cam.clip_end=60
    def pose(t):
        n,C,Z,f,P,g,e,d=lage(t);TE.rotation_euler[2]=dreh(t) if not INN else dreh(min(t,U0[n]))
        if e>0:TE.rotation_euler[2]=dreh(D0[n])
        TE.rotation_euler[2]=round(TE.rotation_euler[2]/(2*math.pi))*2*math.pi*(0 if INN else 1)+(TE.rotation_euler[2]-round(TE.rotation_euler[2]/(2*math.pi))*2*math.pi)*(0 if e>0 else 1) if e>0 or INN else TE.rotation_euler[2]
        DR.location=P;DR.scale=(g,)*3;tk=Vector((-.06*math.sin(t*1.7)-.10*(1-S(b(3.4),b(5),t)),kipp(t),[.45,-.65,.25][n] if t<b(41) else -.45));sturz=Vector((-.9*math.sin(math.pi*min(1,max(0,e))),0,0)) if not SZENE else Vector((0,0,0));DR.rotation_euler=tuple(tk.lerp(rot(n,t),e)+sturz*(1 if t<U0[n] else -.3))
        if n==2 and e<=0 and t<b(31):
            v=feder(t-b(27.75)) if t<b(28.6) else 1+(feder(t-b(27.75))-1)*(1-S(b(28.6),b(29.2),t));w=1-S(b(28.5),b(29.1),t);DR.rotation_euler=(tk[0]*w+.30*w*math.exp(-6*max(0,t-b(28)))*(t>b(28)),tk[1]*w,.25+(math.pi-.25)*v)
        for k,(q,s_) in enumerate(PR):q.rotation_euler[2]=s_*(t*(61+k*3.1)+k)
        GI.rotation_euler[0]=(.10*math.sin(t*.9)-DR.rotation_euler[0]*.6) if not(n==2 and b(28)<t<b(31)) else -DR.rotation_euler[0]
        CO.location=C;CO.rotation_euler=(Z-C).to_track_quat('-Z','Y').to_euler()
        if SZENE:R_=rot(n,t);e_=CO.rotation_euler.copy();e_.rotate_axis('Z',-R_[1]*(.42 if SZENE=='jagd' else .22));CO.rotation_euler=e_
        cam.lens=12/math.tan(math.radians(f)/2);cam.dof.focus_distance=max(.004,(linse_ort(t)-C).length if n==2 and LI0<t<LI1 else (P-C).length*.98 if t<b(41.5) or e>0 else (Vector((1.42,-.6,.5))-C).length)
        blende=.012*(1-e)*(1 if e<=0 else (d/4.6))*(min(1,(linse_ort(t)-C).length/3.2) if n==2 and LI0<t<LI1 else 1)+(.00022 if e>.0 else 0);cam.dof.aperture_fstop=max(.15,cam.lens/1000/(2*max(blende,1e-5)))
        if FLIEG and n==0:
            s_=t-MID[0];u=max(0,s_-.05)/2.0;y=.60-1.75*u*(.55+.45*u);hoch=S(.34,1.25,u)**1.6;FLIEG.location=(-.10,y,.040+.46*hoch);FLIEG.rotation_euler=(.20*S(.22,.5,u),0,math.pi)
        if ZE:ZE.scale=(1,1,max(.004,S(b(2.6),b(4.6),t)**.8))
        if FW:FW.location=P+Vector((-.03,-.05,.035));FW.rotation_euler=(P-FW.location).to_track_quat('-Z','Y').to_euler()
        return n,e
    beweg=[TE,DR,CO,GI,*[q for q,_ in PR]]+([FLIEG] if FLIEG else [])+([ZE] if ZE else [])+([FW] if FW else [])
    def rec(w):
        for c in w.children:yield c;yield from rec(c)
    GRU=[[*rec(WELT[i]),*(rec(TAF[i]) if TAF else [])] for i in range(3)] if not INN else []
    if SZENE=='sturm':
        SO.energy=.9;SO.angle=.3;SO.color=(.62,.78,1.);see=[o for o in D.objects if o.name=='w' and o.type=='MESH'][0];SV=np.empty(len(see.data.vertices)*3,'f');see.data.vertices.foreach_get('co',SV);SV=SV.reshape(-1,3);SD=np.exp(np.clip(h1(SV[:,0],SV[:,1])-.004,-1,0)*-1)*0+np.clip((.004-h1(SV[:,0],SV[:,1]))/.05,0,1);BLZ=D.lights.new('blz','SUN');BLZ.energy=0;BLZ.color=(.75,.85,1);o=D.objects.new('blz',BLZ);bpy.context.collection.objects.link(o);o.rotation_euler=(.9,-.5,0);ca=see.data.color_attributes['Col'];CV=np.empty(len(SV)*4,'f');ca.data.foreach_get('color',CV);CV=CV.reshape(-1,4)
        CV[:,:3]*=np.array([.30,.24,.20])
        LK=D.materials.new('kegel');LK.use_nodes=True;t=LK.node_tree;t.nodes.clear();a=t.nodes.new('ShaderNodeOutputMaterial');m=t.nodes.new('ShaderNodeMixShader');m.inputs[0].default_value=.10;e_=t.nodes.new('ShaderNodeEmission');e_.inputs[0].default_value=(1,.86,.6,1);e_.inputs[1].default_value=2.2;t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],m.inputs[1]);t.links.new(e_.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],a.inputs[0]);tc_=t.nodes.new('ShaderNodeTexCoord');sx_=t.nodes.new('ShaderNodeSeparateXYZ');mp_=t.nodes.new('ShaderNodeMapRange');mp_.interpolation_type='SMOOTHSTEP';[setattr(mp_.inputs[i_+1],'default_value',v_) for i_,v_ in enumerate((0,3.2,.09,0.))];t.links.new(tc_.outputs['Object'],sx_.inputs[0]);t.links.new(sx_.outputs[2],mp_.inputs[0]);t.links.new(mp_.outputs[0],m.inputs[0]);LF=empty('feuer');LF.location=(.42,.44,hh(1,.42,.44)+.369)
        for s_ in(0,1):k=lathe('kegel',[(.006,.02),(.62,6.2)],LK,40,LF);k.rotation_euler=(math.pi/2,0,s_*math.pi)
        def seegang(t):
            x,y=SV[:,0],SV[:,1];z=np.zeros(len(x));dx=np.zeros(len(x));dy=np.zeros(len(x))
            for a,wl,ri,sp in((.0105,.34,.5,.17),(.0062,.19,.95,.14),(.0040,.11,.15,.11),(.0021,.055,.8,.08),(.0011,.027,.35,.06)):
                k=2*np.pi/wl;p=k*(x*math.cos(ri)+y*math.sin(ri)-sp*t)+1.5*vn(x*3+a*900,y*3);z+=a*np.sin(p);dx-=.75*a*math.cos(ri)*np.cos(p);dy-=.75*a*math.sin(ri)*np.cos(p)
            q=SD;V_=SV.copy();V_[:,0]+=dx*q;V_[:,1]+=dy*q;V_[:,2]+=z*q;see.data.vertices.foreach_set('co',V_.ravel().astype('f'));see.data.update();g=np.clip((z-.0105)/.007,0,1)*q*(.35+.65*(vn(x*70-t*.5,y*70)>.5));C_=CV.copy();C_[:,:3]=CV[:,:3]*(1-g[:,None])+.78*g[:,None];ca.data.foreach_set('color',C_.ravel().astype('f'))
    be_=set()
    for w in beweg:be_|={w.name,*[q.name for q in rec(w)]}
    if not INN:be_|={q.name for q in rec(TE)}
    else:be_-={q.name for q in rec(WELT[N])}-({FLIEG.name,*[q.name for q in rec(FLIEG)]} if FLIEG else set())
    r=sc.render;r.engine='CYCLES'
    for o in D.objects:
        if o.type=='MESH' and o.name not in be_ and INN:o.cycles.use_motion_blur=False
        elif o.type=='MESH':o.cycles.use_deform_motion=False;c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.09;c.use_denoising=True;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=1;c.transparent_max_bounces=8;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False
    r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_motion_blur=True;r.motion_blur_shutter=.30 if SZENE else .5;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.compression=30;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.45 if not INN else [.60,.30,.45][N]
    print('gebaut',round(time.time()-t00),'s,',len(bilder),'Bilder',flush=True);letzte=None
    for f in bilder:
        t0=time.time();t=f/FPS
        for o in beweg:o.animation_data_clear()
        cam.animation_data_clear()
        for k in(-1,1,0):
            n,e=pose(t+k/FPS)
            for o in beweg:
                for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=10+k)
            cam.keyframe_insert('lens',frame=10+k)
        for o in beweg+[cam]:
            a=o.animation_data.action
            try:cs=a.fcurves
            except Exception:cs=[q for l_ in a.layers for s_ in l_.strips for cb_ in s_.channelbags for q in cb_.fcurves]
            for q in cs:
                for kp in q.keyframe_points:kp.interpolation='LINEAR'
        cam.dof.keyframe_insert('focus_distance',frame=10);cam.dof.keyframe_insert('aperture_fstop',frame=10)
        if not INN:
            if n!=letzte:
                for g in range(3):
                    for o in GRU[g]:o.hide_render=g!=n
                letzte=n
            k=S(b(1.6),b(4.4),t);RL_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=7*S(b(.3),b(1.3),t)*(1 if t>b(1.2) or int(t*24)%5!=2 else .25)
            for l,en in LIC:l.energy=en*(.02+.98*k)
            for o in rec(TEL):o.hide_render=t<b(40.5)
            for i in range(3):
                for o in rec(TAF[i]):o.hide_render=i!=n or t<b(3.2) or t>b(40.5)
        if SZENE=='sturm':
            seegang(t);LF.rotation_euler[2]=t*1.5+2.2;bl_=sum(max(0,1-(t-q)/.16)*(1 if int(t*24)%3!=1 else .35) for q in() if 0<=t-q<.16);BLZ.energy=14*bl_;BG.inputs[1].default_value=.16+.55*bl_
        sc.frame_set(10);fn=f'{OUT}/{MODE}_{f:04d}.png';r.filepath=OUT+f'/_{MODE}.png';bpy.ops.render.render(write_still=True);os.rename(r.filepath,fn);print('BILD',f,round(time.time()-t0,1),flush=True)
