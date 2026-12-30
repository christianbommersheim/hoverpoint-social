import random,re,json,os
exec(open('gen.py').read().split("def tear")[0])
INK='#15181C';RED='#E2001A';YEL='#FFE100';BLU='#0A3E8C';TEAL='#007886';PAP='#FBF8F0'
B='font-weight:900;font-stretch:70%;'
ab=lambda x,y,w=None,h=None:f'position:absolute;left:{x}px;top:{y}px;'+(f'width:{w}px;' if w else '')+(f'height:{h}px;' if h else '')
KORN='<div style="position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;opacity:.09"><img src="{korn}" alt="" style="width:1080px;height:1350px;display:block"></div>'
DRUCK=bool(os.environ.get('DRUCK'))
if DRUCK: KORN=''
def falz(s):
    if DRUCK: return ''
    return f'<div style="position:absolute;top:0;{s}:0;width:90px;height:1350px;pointer-events:none;background:linear-gradient(to {"right" if s=="left" else "left"},rgba(0,0,0,.34),rgba(0,0,0,.08) 45%,rgba(0,0,0,0))"></div>'
def logo(c,h=44,f=28): return f'<div style="display:flex;align-items:center;gap:10px"><img src="{{logo1}}" alt="" style="height:{h}px;width:auto;display:block"><span style="font-size:{f}px;font-weight:800;color:{c}">Hoverpoint</span></div>'
def dots(n,c=RED): return '<span style="display:inline-flex;gap:5px">'+''.join(f'<span style="width:15px;height:15px;border-radius:50%;box-sizing:border-box;border:2px solid {c};background:{c if i<n else "transparent"}"></span>' for i in range(3))+'</span>'
S={}
# ---------- Titel
bars=random.Random(7);x=0;bc=''
while x<196:
    w=bars.choice([2,3,4,6]);bc+=f'<div style="position:absolute;left:{x}px;top:0;width:{w}px;height:78px;background:#000"></div>';x+=w+bars.choice([2,3,5])
def teaser(k,t,u,col): return f'<div style="width:322px;background:#fff;border:6px solid #fff;box-sizing:border-box;box-shadow:0 6px 16px rgba(0,0,0,.4)"><img src="{{{k}}}" alt="" style="width:310px;height:128px;object-fit:cover;display:block"><div style="background:{col};color:{INK if col==YEL else "#fff"};padding:8px 12px 10px"><div style="font-size:23px;font-weight:700">{u}</div><div style="{B}font-size:39px;line-height:1;white-space:nowrap">{t}</div></div></div>'
S['Main']=('Titelseite',f'''
<div style="{ab(-300,-60,1680,1680)}background:repeating-conic-gradient(from 0deg at 50% 47%,#12A9DC 0deg 7deg,#0B8CC4 7deg 14deg)"></div>
<div style="{ab(0,0,1080,56)}background:{YEL};color:{INK};display:flex;align-items:center;justify-content:space-between;padding:0 40px;box-sizing:border-box;font-size:27px;font-weight:800"><span>Nr. 1 · 2027</span><span>Alle Reels · Alle Sender · Null Werbepause</span><span>0,00 €</span></div>
<div style="{ab(30,78,1020,226)}background:{RED};box-shadow:0 8px 20px rgba(0,0,0,.35)"></div>
<div style="{ab(30,72,1020)}text-align:center;color:#fff;font-size:190px;line-height:1.06;font-weight:900;font-stretch:70%;letter-spacing:-3px">ABGEHOBEN</div>
<div style="{ab(30,258,1020)}text-align:center;color:#fff;font-size:30px;font-weight:700">Die Fernsehzeitschrift für alles, was fliegt</div>
<img src="{{griff}}" alt="Drohnie hält eine Fernsteuerung" style="{ab(190,292,800)}filter:drop-shadow(0 18px 20px rgba(0,0,0,.4))">
<div style="{ab(24,336,236,236)}border-radius:50%;background:{YEL};color:{INK};display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;transform:rotate(-12deg);box-shadow:0 6px 14px rgba(0,0,0,.35)"><span style="{B}font-size:60px;line-height:.95">4 neue<br>Filme</span><span style="font-size:27px;font-weight:800;margin-top:4px">in 3D!</span></div>
<div style="{ab(0,786,1080,212)}background:{INK};transform:rotate(-2.2deg) scaleX(1.05)"></div>
<h1 style="{ab(38,776,1000)}margin:0;color:{YEL};{B}font-size:146px;line-height:1;transform:rotate(-2.2deg);white-space:nowrap">Huch! Seite 3 war</h1>
<div style="{ab(40,912,1000)}color:#fff;font-size:50px;line-height:1.1;font-weight:800;transform:rotate(-2.2deg);text-align:right">noch gar nicht freigegeben!</div>
<div style="{ab(34,1040)}display:flex;gap:23px">{teaser('t_top','Allein im Funkloch','Thriller-Tipp',RED)}{teaser('t_dro','Drohnie schreibt','Drohnie-Serie',YEL)}{teaser('t_raet','Das Fliegerrätsel','Zum Mitmachen',BLU)}</div>
<div style="{ab(0,1288,1080,62)}background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 40px;box-sizing:border-box">{logo(INK,42,30)}<span style="font-size:28px;font-weight:800;color:{RED}">Bitte umblättern →</span></div>
{falz('left')}{KORN}''','#0B8CC4')
# ---------- Programm
CH=[('LUFT 1',RED,'#fff','t_luft',[('27.11.','12:00','Wie hoch darf ich fliegen?','Höhenkrimi','55'),('29.11.','20:00','Darfst du hier fliegen?','Krimi','90'),('02.12.','20:00','Darf ich hier fliegen?','Noch ein Krimi','45'),('07.12.','12:00','Was ist eine Geozone?','Grenzdrama','50'),('11.12.','12:00','Darf ich dort fliegen?','Auslandskrimi','90'),('19.12.','12:00','Prüfung bald?','Quizshow','45')]),
('WIND & WEG',BLU,'#fff','t_wind',[('04.12.','12:00','Zu windig zum Fliegen?','Katastrophe','45'),('06.12.','20:00','Drohne mit in den Urlaub?','Reisemagazin','45'),('12.12.','18:00','So hoch sind 120 Meter','Bergfilm','29'),('17.12.','20:00','Kein Signal','Thriller','30'),('22.12.','18:30','Siehst du sie noch?','Mystery','41'),('20.12.','20:00','Alles dabei?','Countdown','35')]),
('DROHNIE TV',YEL,INK,'t_dro',[('08.12.','18:30','Filmt die Drohne mich?','Nachbarkrimi','51'),('10.12.','20:00','Drohne unterm Baum','Weihnachtsfilm','26'),('14.12.','18:00','Chat mit Drohnie','Soap, Teil 1','34'),('21.12.','18:00','Der Winter-Chat','Soap, Teil 2','36'),('24.12.','14:30','Drohnie schmückt den Baum','Familienfilm','40'),('26.12.','19:30','Chat, Tag 2','Soap, Teil 3','40')])]
def balken(*w): return ''.join(f'<div style="width:{x}px;height:23px;background:#15181C;margin-top:6px"></div>' for x in w)
def spalten(zu=False):
    o=''
    for n,bg,fg,ph,li in CH:
        o+=f'<div style="width:322px;border-right:2px solid #B9B4A6;padding-right:12px;box-sizing:border-box"><div style="background:{bg};color:{fg};{B}font-size:40px;line-height:54px;height:52px;text-align:center">{n}</div>'
        o+=f'<div style="width:310px;height:118px;background:#15181C"></div>' if zu else f'<img src="{{{ph}}}" alt="" style="width:310px;height:118px;object-fit:cover;display:block">'
        for j,(d,t,h,g,s) in enumerate(li):
            hot=h in('Kein Signal','Chat mit Drohnie','Darf ich hier fliegen?')
            o+=f'<div style="display:flex;gap:10px;padding:8px 6px 9px;border-bottom:2px solid #D6D0C0;background:{"#FFF3A0" if hot else "transparent"}"><div style="width:74px;flex:none"><div style="{B}font-size:33px;line-height:1;color:{RED}">{"??:??" if zu else t}</div><div style="font-size:21px;font-weight:700;color:#4A4A45;margin-top:3px">{"geheim" if zu else d}</div></div><div style="min-width:0">'+(balken(200,140) if zu else f'<div style="font-size:29px;line-height:1;font-weight:900;font-stretch:72%;color:{INK}">{h}</div><div style="font-size:21px;line-height:1.15;font-weight:500;font-stretch:88%;color:#3E3E3A;margin-top:4px">{g} <span style="white-space:nowrap">· {s} Sek.</span></div>')+'</div></div>'
        o+='</div>'
    return o
def kopf(t,r): return f'<div style="{ab(0,0,1080,96)}background:{RED}"></div><div style="{ab(44,12)}color:#fff;{B}font-size:72px;line-height:1">{t}</div><div style="{ab(700,24,336)}display:flex;justify-content:flex-end">{r}</div>'
def fuss(n,c=INK,t='ABGEHOBEN 1/2027'): return f'<div style="{ab(44,1304,992)}display:flex;justify-content:space-between;font-size:23px;font-weight:700;color:{c}"><span>{t}</span><span style="{B}font-size:32px;line-height:28px">{n}</span></div>'
tage=''.join(f'<span style="flex:1;text-align:center;background:{YEL if d=="DO" else "#fff"};border-right:2px solid #B9B4A6;line-height:40px">{d}</span>' for d in 'MO DI MI DO FR SA SO'.split())
tipp=f'''<div style="{ab(44,152,992,286)}background:{YEL}"></div><img src="{{t_top}}" alt="Standbild aus dem Reel Kein Signal" style="{ab(56,164,406,262)}object-fit:cover;display:block"><div style="{ab(56,164)}background:{RED};color:#fff;{B}font-size:34px;line-height:46px;padding:0 14px">TIPP DER REDAKTION</div>
<div style="{ab(482,164,544)}"><div style="font-size:23px;font-weight:700;color:{INK}">17.12. · 20:00 · WIND &amp; WEG · Thriller · 30 Sek.</div><div style="{B}font-size:72px;line-height:.98;color:{INK}">Kein Signal</div><div style="font-size:29px;line-height:1.2;font-weight:500;color:{INK};margin-top:6px">Das Bild friert ein, die Drohne ist weg. Die längsten Sekunden im Leben.</div><div style="display:flex;gap:22px;margin-top:13px;font-size:22px;font-weight:700;color:{INK}"><span style="display:flex;gap:8px;align-items:center">Spannung {dots(3)}</span><span style="display:flex;gap:8px;align-items:center">Humor {dots(1)}</span></div></div>'''
tippzu=f'<div style="{ab(44,152,992,286)}background:{YEL}"></div><div style="{ab(56,164,406,262)}background:{INK}"></div><div style="{ab(56,164)}background:{RED};color:#fff;{B}font-size:34px;line-height:46px;padding:0 14px">TIPP DER REDAKTION</div><div style="{ab(482,172,530)}">{balken(420,520,470,500,300)}</div>'
weis=f'<div style="{ab(44,1236,992,50)}background:{INK};color:#fff;display:flex;align-items:center;gap:16px;padding:0 16px;box-sizing:border-box"><span style="color:{YEL};{B}font-size:29px;white-space:nowrap">DROHNIES TV-WEISHEIT</span><span style="font-size:24px;font-weight:600;white-space:nowrap">Wer zu spät landet, den bestraft der Akku.</span></div>'
prog=lambda kt,zu=False:f'''{weis}{kopf(kt,logo('#fff'))}<div style="{ab(0,96,1080,42)}background:#fff;display:flex;{B}font-size:28px;color:{INK};border-bottom:3px solid {INK}">{tage}</div>{tippzu if zu else tipp}<div style="{ab(44,454)}display:flex;gap:13px">{spalten(zu)}</div>'''
ecke='<div style="'+ab(900,1170,180,180)+'background:url({knick}) 0 0/180px 180px"></div>'
S['Seite-2']=('Seite 2: Das lief bisher',f'''{prog('Das lief bisher')}{fuss(2)}{falz('right')}{KORN}''',PAP)
# ---------- Ups
def loch(seed,gr):
    r=random.Random(seed);import math;p=[]
    N=74
    for i in range(N):
        a=2*math.pi*i/N;ca,sa=math.cos(a),math.sin(a)
        ex=2.7;k=(abs(ca)**ex+abs(sa)**ex)**(-1/ex)
        j=r.uniform(-20,20)+(26 if i%7==0 else 0)
        p.append((round(545+(438+gr+j)*k*ca),round(716+(486+gr+j)*k*sa)))
    return p
def clip(p): return "clip-path:path(evenodd,'M0 0H1080V1350H0Z M"+' L'.join(f'{x} {y}' for x,y in p)+"Z')"
S['Seite-3']=('Seite 3: Ups',f'''
<img src="{{pr}}" alt="Drohne ganz nah, Standbild aus einem neuen Reel" style="{ab(0,0,1080,1350)}display:block">
<div style="{ab(0,0,1080,760)}background:linear-gradient(rgba(8,16,20,.72),rgba(8,16,20,0))"></div>
<div style="{ab(0,0,1080,1350)}filter:drop-shadow(0 0 22px rgba(0,0,0,.85))"><div style="{ab(0,0,1080,1350)}background:#fff;{clip(loch(5,-16))}"></div></div>
<div style="{ab(0,0,1080,1350)}background:{PAP};{clip(loch(5,0))}">{prog('Das kommt 2027',True)}{fuss(3)}{KORN}</div>
<h1 style="{ab(236,300)}margin:0;color:#fff;font-size:240px;line-height:.9;font-weight:900;font-stretch:80%;letter-spacing:-8px">Ups.</h1>
<div style="{ab(470,150)}transform:rotate(-7deg);border:9px solid {RED};color:{RED};background:rgba(251,248,240,.95);{B}font-size:62px;line-height:1;padding:12px 24px">STRENG GEHEIM</div>
<img src="{{schreck}}" alt="Drohnie erschrickt" style="{ab(610,936,410)}">
<div style="{ab(112,960,500)}background:{YEL};color:{INK};border-radius:22px;padding:22px 28px;box-sizing:border-box;font-size:43px;line-height:1.1;font-weight:900;font-stretch:80%">Wer hat die Seite rausgerissen? Das kommt doch erst noch!</div>
{falz('left')}''','#0b1114')
# ---------- Filme
FI=[('1','f1','Das Unsichtbare','MYSTERY','#6A1B9A','Überall Grenzen, die keiner sieht. Bis jemand genau hinschaut.',3,3,1),('2','f2','Dein Moment','DRAMA',BLU,'Nebel. Regen. Warten. Dann reißt endlich der Himmel auf.',2,3,1),('3','f3','Welt im Handy','FANTASY',TEAL,'Ein Fingertipp, und ein ganzes Dorf wächst aus dem Display.',2,3,2),('4','f4','Von 0 auf 120','ACTION',RED,'Eine Drohne steigt. Und steigt. Und wo ist Schluss?',3,2,1)]
def film(n,k,t,g,c,x,a,b,h): return f'''<div style="width:486px"><div style="position:relative"><img src="{{{k}}}" alt="Standbild aus dem neuen Reel {t}" style="width:486px;height:322px;object-fit:cover;display:block"><div style="{ab(0,0)}background:{YEL};color:{INK};{B}font-size:56px;line-height:64px;width:62px;text-align:center">{n}</div><div style="position:absolute;right:0;bottom:0;background:{c};color:#fff;{B}font-size:30px;line-height:42px;padding:0 14px">{g}</div></div><div style="{B}font-size:55px;line-height:1;color:{INK};margin-top:9px">{t}</div><div style="font-size:22px;font-weight:700;color:#4A4A45;margin-top:2px">3D-Kurzfilm · D 2027 · ohne Altersgrenze</div><div style="font-size:26px;line-height:1.18;font-weight:500;color:{INK};margin-top:6px">{x}</div><div style="display:flex;justify-content:space-between;margin-top:10px;font-size:20px;font-weight:700;color:{INK}"><span style="display:flex;gap:6px;align-items:center">Spannung {dots(a)}</span><span style="display:flex;gap:6px;align-items:center">Bilder {dots(b)}</span><span style="display:flex;gap:6px;align-items:center">Humor {dots(h)}</span></div></div>'''
S['Seite-4']=('Seite 4: Die Filmseite',f'''<div style="{ab(0,0,1080,96)}background:{BLU}"></div><div style="{ab(44,12)}color:#fff;{B}font-size:72px;line-height:1">Die Filmseite</div><div style="{ab(700,24,336)}display:flex;justify-content:flex-end">{logo('#fff')}</div>
<div style="{ab(0,96,1080,58)}background:{YEL};color:{INK};{B}font-size:37px;line-height:58px;text-align:center">DEMNÄCHST: Vier Neustarts, komplett in 3D</div>
<div style="{ab(44,176)}display:grid;grid-template-columns:486px 486px;column-gap:20px;row-gap:24px">{''.join(film(*f) for f in FI)}</div>
{fuss(4,t='ABGEHOBEN 1/2027 · Zonen im Bild sind Beispiele')}{falz('right')}{KORN}''',PAP)
# ---------- Rätsel
W=[('SONNE',0,'Steht zur goldenen Stunde tief'),('NOTAM',2,'Befristete Meldung für die Luftfahrt'),('AKKU',0,'Sollte vor dem Flug voll sein'),('PROPELLER',1,'Dreht sich und hält dich oben'),('WETTER',2,'Schaust du dir vor jedem Flug an')]
assert ''.join(w[p] for w,p,_ in W)=='START'
Z=50;g=''
for i,(w,p,_) in enumerate(W):
    g+=f'<div style="{ab((2-p)*Z-34,i*Z+9,30)}text-align:right;{B}font-size:30px;line-height:1;color:{RED}">{i+1}</div>'
    for j in range(len(w)): g+=f'<div style="{ab((2-p+j)*Z,i*Z,Z+3,Z+3)}box-sizing:border-box;border:3px solid {INK};background:{YEL if j==p else "#fff"}"></div>'
S['Seite-5']=('Rückseite: Rätsel',f'''<div style="{ab(0,0,1080,96)}background:{TEAL}"></div><div style="{ab(44,12)}color:#fff;{B}font-size:72px;line-height:1">Rätsel &amp; Leserpost</div><div style="{ab(700,24,336)}display:flex;justify-content:flex-end">{logo('#fff')}</div>
<div style="{ab(78,130,520,260)}">{g}</div>
<div style="{ab(616,126,424)}color:{INK}"><div style="{B}font-size:42px;line-height:1">Das kleine Fliegerrätsel</div>{''.join(f'<div style="display:flex;gap:10px;font-size:24px;line-height:1.12;font-weight:600;margin-top:7px"><span style="color:{RED};font-weight:900">{i+1}</span><span>{c}</span></div>' for i,(_,_,c) in enumerate(W))}</div>
<div style="{ab(44,408,992)}display:flex;justify-content:space-between;align-items:center;border-top:3px solid {INK};border-bottom:3px solid {INK};height:46px;font-size:24px;font-weight:700;color:{INK}"><span>Gelbe Kästchen von oben nach unten = Lösungswort</span><span style="transform:rotate(180deg);font-weight:500">Lösung: START</span></div>
<div style="{ab(44,478,992,464)}background:{RED}"></div>
<div style="{ab(74,492,930)}white-space:nowrap;color:#fff;{B}font-size:88px;line-height:.98">Die große Leserfrage</div>
<div style="{ab(74,584,930)}color:#fff;font-size:35px;font-weight:700">Welchen Film willst du zuerst sehen?</div>
<div style="{ab(74,642)}display:flex;gap:18px">{''.join(f'<div style="width:219px"><div style="position:relative"><img src="{{f{n}}}" alt="{t}" style="width:219px;height:166px;object-fit:cover;object-position:58% 50%;display:block"><div style="{ab(0,0)}background:{YEL};color:{INK};{B}font-size:60px;line-height:66px;width:64px;text-align:center">{n}</div></div><div style="color:#fff;font-size:30px;font-weight:900;font-stretch:74%;margin-top:6px">{t}</div></div>' for n,_,t,*r in FI)}</div>
<div style="{ab(74,868,932,56)}background:{YEL};color:{INK};{B}font-size:42px;line-height:57px;text-align:center">Schreib 1, 2, 3 oder 4 in die Kommentare!</div>
<div style="{ab(44,962,992,326)}background:{INK}"></div><div style="{ab(44,962)}background:#fff;color:{INK};font-size:20px;font-weight:700;padding:3px 12px;border:2px solid {INK}">ANZEIGE in eigener Sache</div>
<div style="{ab(78,1010)}"><div style="display:flex;align-items:center;gap:16px"><img src="{{logo1}}" alt="" style="height:78px;width:auto"><span style="font-size:60px;font-weight:900;color:#fff">Hoverpoint</span></div><div style="margin-top:12px;font-size:36px;line-height:1.14;font-weight:700;color:#fff">Alles für deinen Flug.<br>An einem Punkt.</div><div style="margin-top:12px;font-size:28px;line-height:1.3;font-weight:700;color:{YEL}">App Store · Google Play<br>web.hoverpoint.info</div></div>
<img src="{{zwinkert}}" alt="Drohnie zwinkert" style="{ab(620,1000,390)}">
{fuss(5)}{falz('left')}{KORN}''',PAP)
if DRUCK:
    b=S['Seite-3'][1]
    k=b.index('<div style="position:absolute;left:470px;top:150px')
    S={'d1':S['Main'],'d2':S['Seite-2'],'d4':S['Seite-4'],'d5':S['Seite-5'],
     'd3p':('p',prog('Das kommt 2027',True)+fuss(3),PAP),
     'd3u':('u',b[:b.index('<div style="position:absolute;left:0px;top:0px;width:1080px;height:1350px;filter:drop-shadow')]+b[b.index('<h1'):b.index('</h1>')+5],'#0b1114'),
     'd3f':('f',b[k:],'transparent')}
src=open('gen.py').read();src=src[src.index("blobs=json"):].replace("'lacht','schreck'","'griff','lacht','schreck'").replace("Archivo,Arial","Archivo,Arial Narrow,Arial")
exec(src)
