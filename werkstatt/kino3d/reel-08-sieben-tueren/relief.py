# Hoehenkarten der sieben Reliefs (eigene Zeichnungen, 1 Bildpunkt = 0,5 mm): python3 relief.py -> relief/NAME.png (16 Bit)
import cv2,numpy as np,os,math
from PIL import Image,ImageDraw,ImageFont
B,H=1240,2000;S=2;HIER=os.path.dirname(os.path.abspath(__file__))+'/'
class R:
    def __init__(s,seed=1):
        g=np.random.default_rng(seed);n=sum(cv2.resize(g.standard_normal((H//k+2,B//k+2)).astype('f4'),(B,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((160,.5),(50,.3),(14,.18)));s.h=.16+n*.022
    def lage(s,f,hoch,rund=26,auf=0,grund=None):
        # Form weich gewoelbt auf die vorhandene Flaeche setzen
        i=Image.new('L',(B,H),0);d=ImageDraw.Draw(i);f(d);m=np.array(i)>127;dt=cv2.distanceTransform(m.astype('u1'),cv2.DIST_L2,5);k=np.clip(dt/rund,0,1);p=np.sqrt(np.clip(1-(1-k)**2,0,1));b=(s.h if grund is None else grund) if auf else .14
        s.h=np.where(m,np.maximum(s.h*(1 if not auf else 0),b+hoch*p) if not auf else b+hoch*p,s.h);return s
    def ritz(s,f,tief,weich=3):
        i=Image.new('L',(B,H),0);d=ImageDraw.Draw(i);f(d);m=cv2.GaussianBlur(np.array(i).astype('f4')/255,(0,0),weich);s.h=s.h-tief*m;return s
    def raus(s,n):
        y,x=np.mgrid[0:H,0:B];r=np.minimum(np.minimum(x,B-1-x),np.minimum(y,H-1-y)).astype('f4')
        # Rahmen: Wulst, Kehle, Perlstab
        w=np.where(r<70,.62*np.sqrt(np.clip(1-((r-35)/35)**2,0,1))+.1,0);s.h=np.where(r<70,w,s.h*np.clip((r-70)/30,0,1)+.10*(1-np.clip((r-70)/30,0,1)));s.h=cv2.GaussianBlur(s.h.astype('f4'),(0,0),1.6);s.h=np.where(r<3,0,s.h)
        os.makedirs(HIER+'relief',exist_ok=True);cv2.imwrite(f"{HIER}relief/{n}.png",np.clip(s.h*65535,0,65535).astype("uint16"));return s.h
def li(d,p,w):d.line([tuple(q) for q in p],fill=255,width=w,joint='curve');[d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255) for x,y in(p[0],p[-1])]
def poly(*p):return lambda d:d.polygon([tuple(q) for q in p],fill=255)
def sonne(r,cx,cy,r0,r1,n=22,h=.10):
    def f(d):
        for i in range(n):
            a=math.pi+math.pi*(i+.5)/n;b=.045;d.polygon([(cx+r0*math.cos(a-b*.5),cy+r0*math.sin(a-b*.5)),(cx+r1*math.cos(a-b),cy+r1*math.sin(a-b)),(cx+r1*math.cos(a+b),cy+r1*math.sin(a+b)),(cx+r0*math.cos(a+b*.5),cy+r0*math.sin(a+b*.5))],fill=255)
    return r.lage(f,h,14)
def huegel(r,y,a,h,ph=0,f=1):return r.lage(lambda d:d.polygon([(0,H)]+[(x,y+a*math.sin(x/B*math.pi*2*f+ph)+a*.4*math.sin(x/B*9+ph*2)) for x in range(0,B+20,20)]+[(B,H)],fill=255),h,60)
def baum(r,x,y,g,h=.34,seed=0):
    q=np.random.default_rng(seed);r.lage(lambda d:d.polygon([(x-.06*g,y),(x+.06*g,y),(x+.03*g,y-.6*g),(x-.03*g,y-.6*g)],fill=255),h*.8,14)
    for i in range(16):
        a=q.random()*6.28;e=q.random()**.5*.30*g;cx,cy,w=x+e*math.cos(a),y-.72*g+e*math.sin(a)*.85,g*q.uniform(.10,.17);r.lage(lambda d:d.ellipse((cx-w,cy-w,cx+w,cy+w),fill=255),h*q.uniform(.75,1.05),w)
def turm():
    r=sonne(R(1),620,1330,330,1100,26,.07);huegel(r,1420,24,.10)
    r.lage(poly((560,1900),(680,1900),(930,2000),(310,2000)),.16,20);r.lage(lambda d:[d.polygon([(620-w,1500+i*0),(620+w,1500),(620+w*7,1990),(620-w*7,1990)],fill=255) for i,w in((0,46),)],.20,12)
    for i in range(7):y0=1560+i**1.5*30;k=(y0-1440)/500;r.ritz(lambda d:d.polygon([(620-7*k-2,y0),(620+7*k+2,y0),(620+9*k+3,y0+18+26*k),(620-9*k-3,y0+18+26*k)],fill=255),.14,2)
    r.lage(poly((535,1560),(560,830),(680,830),(705,1560)),.52,70);r.lage(poly((470,1590),(770,1590),(745,1480),(495,1480)),.46,24)
    for y in(960,1090,1220,1350):r.ritz(lambda d:d.rounded_rectangle((602,y,638,y+62),8,fill=255),.16,3)
    r.lage(poly((430,840),(810,840),(770,760),(470,760)),.66,26);r.lage(poly((452,765),(788,765),(862,560),(378,560)),.60,46)
    for i in range(6):
        a,b=i/6,(i+1)/6;X=lambda k,t:(470+300*k)*(1-t)+(404+432*k)*t;r.ritz(lambda d:d.polygon([(X(a,.08)+9,748),(X(b,.08)-9,748),(X(b,.9)-11,584),(X(a,.9)+11,584)],fill=255),.22,3)
    r.lage(poly((350,565),(890,565),(850,505),(390,505)),.72,24);r.lage(poly((520,508),(720,508),(690,440),(550,440)),.56,20);r.lage(lambda d:li(d,[(620,445),(620,250)],16),.5,8);r.lage(lambda d:li(d,[(575,350),(665,350)],11),.45,6)
    for q in(1,2,3):
        for s in(1,-1):r.lage(lambda d:d.arc((620-95*q,250-95*q,620+95*q,250+95*q),*((-38,38) if s>0 else (142,218)),fill=255,width=17),.34,9)
    return r.raus('turm')
def gleis():
    r=sonne(R(2),620,900,210,900,24,.10);r.lage(lambda d:d.pieslice((470,750,770,1050),180,360,fill=255),.26,150);huegel(r,900,34,.12,1);huegel(r,985,20,.10,3)
    P=lambda x,z:(620+x/z*1.0,905+1080/z)
    r.lage(poly(P(-620,1.0),P(620,1.0),P(620,40),P(-620,40)),.14,10)
    z=1.02
    while z<14:
        a,b=z,z+.17;r.lage(poly(P(-500,a),P(500,a),P(500,b),P(-500,b)),.24+.06/z,max(3,22/z));z+=.42
    for s in(1,-1):
        r.lage(poly(P(s*300-44,1),P(s*300+44,1),P(s*300+44,40),P(s*300-44,40)),.46,18);r.lage(poly(P(s*300-20,1),P(s*300+20,1),P(s*300+20,40),P(s*300-20,40)),.62,10)
    for zz in(6.5,3.4,1.9):
        x,y=P(-760 if zz>2 else -720,zz);t=1750/zz;w=max(8,46/zz);r.lage(lambda d:d.rectangle((x-w/2,y-t,x+w/2,y),fill=255),.34+.16/zz,w/2);r.lage(lambda d:li(d,[(x,y-t*.93),(x+800/zz,y-t*.93)],int(w*.6)),.34,6);r.lage(lambda d:li(d,[(x,y-t*.72),(x+560/zz,y-t*.92)],int(w*.5)),.32,6);r.lage(lambda d:li(d,[(x+720/zz,y-t*.93),(x+720/zz,y-t*.84)],int(w*.6)),.32,6)
    r.lage(lambda d:li(d,[(620,860),(600,500),(560,150),(540,0)],9),.30,5)
    return r.raus('gleis')
def fluss():
    r=sonne(R(3),620,760,220,800,22,.09);r.lage(lambda d:d.pieslice((455,595,785,925),180,360,fill=255),.24,160);huegel(r,790,46,.16,2);huegel(r,880,24,.14,4.4)
    for x,g,s in((190,250,1),(330,190,2),(1060,270,3),(930,180,4)):baum(r,x,905,g,.34,s)
    r.lage(poly((0,930),(B,930),(B,H),(0,H)),.10,20)
    for j in range(13):
        y=985+j*j*2.6+j*45;A=12+j*2.2;L=150+j*13
        def w(d,y=y,A=A,L=L,j=j):
            o=[(x,y+A*math.sin(x/L*6.28+j*1.9)+A*.5*math.sin(x/L*2.9+j)) for x in range(0,B+10,10)];u=[(x,b+A*1.25+9*math.sin(x/L*6.28+j*1.9+.9)) for x,b in o[::-1]];d.polygon(o+u,fill=255)
        r.lage(w,.20+.012*j,10+j)
    # Binnenschiff von der Seite
    r.lage(poly((120,1250),(1085,1250),(1150,1120),(1010,1135),(330,1135),(310,1105),(120,1105)),.64,46);r.ritz(lambda d:li(d,[(140,1182),(1100,1172)],9),.12,3)
    for i in range(5):r.lage(lambda d:d.rounded_rectangle((372+i*124,1072,484+i*124,1140),12,fill=255),.56,18)
    r.lage(lambda d:d.rounded_rectangle((150,975,300,1110),10,fill=255),.60,22);r.lage(poly((135,982),(318,982),(300,945),(150,945)),.66,14);[r.ritz(lambda d:d.rounded_rectangle((164+i*44,1000,198+i*44,1046),5,fill=255),.18,2) for i in range(3)];r.lage(lambda d:li(d,[(225,945),(225,840)],10),.5,5);r.lage(lambda d:li(d,[(1060,1130),(1060,1020)],10),.5,5)
    for j in(0,1):
        y=1236+j*66;r.lage(lambda d:d.polygon([(x,y+15*math.sin(x/24+j*2)) for x in range(0,B+8,8)]+[(x,y+38+12*math.sin(x/24+j*2+.8)) for x in range(B,-8,-8)],fill=255),.36-.05*j,14)
    return r.raus('fluss')
def klinik():
    r=sonne(R(4),620,1120,420,1120,26,.07);huegel(r,1560,20,.12)
    r.lage(poly((90,1640),(1150,1640),(1150,1060),(90,1060)),.34,20);r.lage(poly((330,1660),(910,1660),(910,760),(330,760)),.50,24);r.lage(poly((300,770),(940,770),(940,712),(300,712)),.60,18)
    for i in range(4):
        for j in range(5):
            x=392+i*122;y=840+j*128
            if j<4 or i in(0,3):r.ritz(lambda d:d.rounded_rectangle((x,y,x+90,y+84),7,fill=255),.20,3);r.lage(lambda d:d.rectangle((x+41,y,x+49,y+84),fill=255),.44,4)
    for x0 in(130,960):
        for i in range(2):
            for j in range(4):x=x0+i*92;y=1120+j*126;r.ritz(lambda d:d.rounded_rectangle((x-6,y,x+62,y+80),7,fill=255),.17,3)
    r.lage(poly((470,1420),(770,1420),(740,1350),(500,1350)),.66,18);r.ritz(lambda d:d.rounded_rectangle((540,1440,700,1652),6,fill=255),.24,3);r.lage(lambda d:d.rectangle((614,1440,626,1652),fill=255),.46,5)
    r.lage(lambda d:d.ellipse((430,290,810,670),fill=255),.44,60);r.lage(lambda d:d.ellipse((430,290,810,670),outline=255,width=34),.66,17);r.lage(lambda d:[d.rectangle((535,385,588,575),fill=255),d.rectangle((652,385,705,575),fill=255),d.rectangle((560,455,680,506),fill=255)],.78,16);r.lage(lambda d:d.rectangle((560,665,680,715),fill=255),.48,10)
    for x,g,s in((150,300,7),(1095,320,8)):baum(r,x,1800,g,.42,s)
    r.lage(poly((520,1660),(720,1660),(900,2000),(340,2000)),.22,18)
    return r.raus('klinik')
def natur():
    r=sonne(R(5),800,820,170,900,22,.09);r.lage(lambda d:d.ellipse((655,675,945,965),fill=255),.24,145);huegel(r,1240,40,.16,1);huegel(r,1400,26,.14,3)
    q=np.random.default_rng(3);r.lage(lambda d:d.polygon([(330,1760),(385,1500),(395,1150),(375,900),(470,900),(480,1150),(505,1500),(580,1760),(470,1700),(440,1770),(410,1705)],fill=255),.62,50)
    for a,b in(((425,1180),(200,920)),((450,1100),(690,850)),((420,980),(330,700)),((450,960),(540,660))):r.lage(lambda d:li(d,[a,b],38),.52,19)
    for i in range(150):
        a=q.random()*6.28;e=q.random()**.5;cx,cy=430+380*e*math.cos(a),700+400*e*math.sin(a)*.95;w=q.uniform(30,52);c=q.random()*3.14
        r.lage(lambda d:d.polygon([(cx+w*math.cos(t)*math.cos(c)-w*.52*math.sin(t)*math.sin(c)*(1-.3*math.cos(t)),cy+w*math.cos(t)*math.sin(c)+w*.52*math.sin(t)*math.cos(c)*(1-.3*math.cos(t))) for t in np.linspace(0,6.28,18)],fill=255),q.uniform(.46,.74),20)
    # Reiher im Schilf
    r.lage(lambda d:d.ellipse((800,1400,1010,1530),fill=255),.66,60);r.lage(poly((800,1470),(760,1560),(850,1510)),.6,18);r.lage(lambda d:li(d,[(985,1440),(1030,1370),(990,1300),(1020,1230)],34),.64,17);r.lage(lambda d:d.ellipse((992,1196,1062,1250),fill=255),.68,26);r.lage(poly((1050,1208),(1150,1236),(1050,1238)),.62,10);r.lage(poly((1000,1206),(930,1180),(1002,1222)),.5,8)
    for x in(890,930):r.lage(lambda d:li(d,[(x,1515),(x+6,1760)],13),.56,7)
    for i in range(38):x=q.uniform(560,1170);h=q.uniform(140,330);b=q.uniform(-40,40);r.lage(lambda d:d.polygon([(x-8,1850),(x+8,1850),(x+b,1850-h)],fill=255),q.uniform(.34,.56),8)
    for j in range(4):r.lage(lambda d:d.polygon([(x,1790+j*56+9*math.sin(x/60+j*2)) for x in range(0,B+10,10)]+[(x,1815+j*56+9*math.sin(x/60+j*2+.8)) for x in range(B,-10,-10)],fill=255),.30,12)
    return r.raus('natur')
def strom():
    r=sonne(R(6),620,1350,300,1200,26,.07);huegel(r,1400,46,.14,2);huegel(r,1560,24,.14,4)
    def mast(cx,y0,g,h,w):
        K=lambda d,a,b:li(d,[(cx+a[0]*g,y0-a[1]*g),(cx+b[0]*g,y0-b[1]*g)],w)
        def f(d):
            T=[(.20,0),(.105,.42),(.055,.72),(.030,1.0)]
            for s in(1,-1):
                for a,b in zip(T,T[1:]):K(d,(s*a[0],a[1]),(s*b[0],b[1]))
            z=0;q=lambda z:np.interp(z,[t[1] for t in T],[t[0] for t in T])
            while z<.97:n=min(1,z+.55*q(z)+.035);K(d,(-q(z),z),(q(n),n));K(d,(q(z),z),(-q(n),n));K(d,(-q(n),n),(q(n),n));z=n
            for y,b in((.62,.36),(.78,.30),(.92,.20)):
                for s in(1,-1):K(d,(0,y),(s*b,y));K(d,(0,y+.055),(s*b,y));K(d,(s*b,y),(s*b,y-.045));K(d,(s*b*.55,y),(s*b*.55,y+.025))
        r.lage(f,h,w/2)
    for x,y,g in((1010,1420,430),):mast(x,y,g,.34,7)
    for y,b in((.62,.36),(.78,.30),(.92,.20)):
        for s in(1,-1):
            a=(520+s*b*1420,1760-(y-.045)*1420);c=(1010+s*b*430,1420-(y-.045)*430);e=(a[0]-1100,a[1]-130)
            for p,q,sa in((a,c,60),(e,a,190)):r.lage(lambda d:li(d,[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t+sa*4*t*(1-t)) for t in np.linspace(0,1,30)],9),.30,5)
    mast(520,1760,1420,.66,22)
    for i in range(7):r.lage(lambda d:d.polygon([(0,1780+i*34),(B,1740+i*40),(B,1758+i*40),(0,1798+i*34)],fill=255),.26,9)
    return r.raus('strom')
def haus():
    r=sonne(R(7),620,1050,380,1150,26,.07);huegel(r,1330,44,.14,1);baum(r,190,1560,640,.44,5);baum(r,1090,1540,430,.40,6)
    r.lage(poly((300,1600),(950,1600),(950,1060),(300,1060)),.46,22);r.lage(poly((780,1000),(870,1000),(870,690),(780,690)),.5,16);r.lage(poly((225,1085),(1025,1085),(625,600)),.62,40)
    for i in range(8):y=690+i*50;k=(y-600)/485;r.ritz(lambda d:li(d,[(625-400*k,y),(625+400*k,y)],7),.09,3)
    for x in(365,770):r.ritz(lambda d:d.rounded_rectangle((x,1170,x+120,1330),6,fill=255),.22,3);r.lage(lambda d:[d.rectangle((x+55,1170,x+65,1330),fill=255),d.rectangle((x,1243,x+120,1253),fill=255)],.40,5)
    r.ritz(lambda d:d.rounded_rectangle((552,1270,698,1598),10,fill=255),.20,3);r.lage(lambda d:d.rounded_rectangle((566,1286,684,1598),8,fill=255),.38,14);r.lage(lambda d:d.ellipse((655,1440,675,1460),fill=255),.5,8)
    for i in range(12):x=70+i*100;r.lage(lambda d:d.polygon([(x,1790),(x,1612),(x+28,1578),(x+56,1612),(x+56,1790)],fill=255) if not 480<x<700 else None,.54,15)
    for y in(1650,1735):r.lage(lambda d:[d.rectangle((40,y,500,y+26),fill=255),d.rectangle((752,y,1200,y+26),fill=255)],.47,11)
    r.lage(poly((560,1600),(690,1600),(850,2000),(400,2000)),.24,18);r.lage(lambda d:[d.ellipse((560,300,690,430),outline=255,width=34)],.6,17);r.lage(lambda d:[d.rectangle((612,425,638,580),fill=255),d.rectangle((638,520,690,544),fill=255),d.rectangle((638,560,676,582),fill=255)],.6,13)
    return r.raus('haus')
A=dict(turm=turm,gleis=gleis,fluss=fluss,klinik=klinik,natur=natur,strom=strom,haus=haus)
if __name__=='__main__':
    im=[]
    for n,f in A.items():
        h=cv2.resize(f(),(310,500),interpolation=cv2.INTER_AREA);gx=cv2.Sobel(h,cv2.CV_32F,1,0)*.9;gy=cv2.Sobel(h,cv2.CV_32F,0,1)*.9;l=(gx*.8+gy*.45+.5)/np.sqrt(gx**2+gy**2+1);im.append(np.clip(l*255,0,255))
    cv2.imwrite('/tmp/reliefs.jpg',np.hstack(im))
