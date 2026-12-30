import random,re,sys,json,os
F='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap">'
def tear(x0,amp,seed,step=26):
    r=random.Random(seed);p=[];y=0;x=x0
    while y<1350:
        x=x0+r.uniform(-amp,amp)*.5+(amp*.6 if int(y/190)%2 else -amp*.4)
        p.append((round(x),y));y+=r.randint(int(step*.5),int(step*1.5))
    p.append((round(x0),1350));return p
poly=lambda pts:'polygon('+', '.join(f'{x}px {y}px' for x,y in pts)+')'
INK='#14202A';RED='#D8231F';YEL='#FFD21F';TEAL='#007886'
def brand(c,l='{logo1}'):
    return f'<div style="display:flex;align-items:center;gap:14px"><img src="{l}" alt="" style="height:52px;width:auto;display:block"><span style="font-size:32px;font-weight:800;color:{c}">Hoverpoint</span></div>'
def foot(n,c='#14202A',extra=''):
    return f'<div style="position:absolute;left:56px;right:56px;bottom:40px;display:flex;justify-content:space-between;align-items:center;color:{c};font-size:26px;font-weight:600"><span>ABGEHOBEN 1/2027 · Seite {n}</span>{extra}</div>'
S={}
S['Main']=('Titelseite',f'''
<div style="position:absolute;left:0;top:0;width:1080px;height:330px;background:{RED}"></div>
<div style="position:absolute;left:56px;right:56px;top:36px;display:flex;justify-content:space-between;color:#fff;font-size:28px;font-weight:700"><span>Nr. 1 · 2027</span><span>Deine Reel-Zeitschrift</span><span>0,00 €</span></div>
<div style="position:absolute;left:0;top:90px;width:1080px;text-align:center;color:#fff;font-size:162px;line-height:1;font-weight:900;font-stretch:88%;letter-spacing:-5px">ABGEHOBEN</div>
<div style="position:absolute;left:0;top:268px;width:1080px;text-align:center;color:#fff;font-size:31px;font-weight:700">Das Programm für alles, was fliegt</div>
<img src="{{lacht}}" alt="Drohnie lacht" style="position:absolute;left:70px;top:372px;width:940px;height:auto">
<div style="position:absolute;left:740px;top:850px;width:284px;height:284px;border-radius:50%;background:{RED};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;transform:rotate(9deg)"><span style="font-size:76px;line-height:1;font-weight:900">Huch!</span><span style="font-size:29px;line-height:1.15;font-weight:700;margin-top:8px">Zu früh<br>gedruckt</span></div>
<h1 style="position:absolute;left:56px;top:950px;width:700px;margin:0;color:{INK};font-size:112px;line-height:.95;font-weight:900;font-stretch:88%;letter-spacing:-2px">Seite 3 war<br>noch geheim.</h1>
<div style="position:absolute;left:0;bottom:0;width:1080px;height:140px;background:{INK};display:flex;align-items:center;justify-content:space-between;padding:0 56px;box-sizing:border-box;color:#fff">{brand('#fff')}<span style="font-size:34px;font-weight:700">Umblättern →</span></div>
''',YEL)
rows=[('Fr 27.11.','12:00','hoehe','Höhenkrimi','Wie hoch darf ich?','120 Meter. Aber ab wo gemessen?'),
('Mi 02.12.','20:00','hier','Krimi','Darf ich hier?','Der Luftraum-Check ermittelt.'),
('Fr 04.12.','12:00','windig','Katastrophenfilm','Zu windig?','Böen in Flughöhe, vor dem Start.'),
('So 06.12.','20:00','urlaub','Reisemagazin','Drohne im Urlaub?','Jedes Land hat eigene Regeln.'),
('Sa 19.12.','12:00','pruefung','Quizshow','Prüfung bald?','Üben mit dem Prüfungstrainer.')]
R=''.join(f'''<div style="display:flex;gap:24px;align-items:center;height:200px;border-top:3px solid {INK}"><div style="width:122px;flex:none;color:{RED};font-weight:900;line-height:1.05"><div style="font-size:28px;font-stretch:84%;white-space:nowrap">{d}</div><div style="font-size:46px;font-stretch:80%">{t}</div></div><img src="{{o_{i}}}" alt="Standbild aus dem Reel {h}" style="width:270px;height:170px;object-fit:cover;flex:none;display:block"><div style="min-width:0"><div style="font-size:26px;font-weight:700;color:{TEAL}">{g}</div><div style="font-size:42px;line-height:1.05;font-weight:900;font-stretch:84%;color:{INK};margin:3px 0 6px">{h}</div><div style="font-size:27px;line-height:1.2;font-weight:500;color:#3C4A55">{x}</div></div></div>''' for d,t,i,g,h,x in rows)
t2=tear(968,34,4); 
S['Seite-2']=('Seite 2: Das lief bisher',f'''
<img src="{{pl}}" alt="" style="position:absolute;left:860px;top:0;width:220px;height:1350px;display:block">
<div style="position:absolute;left:0;top:0;width:1080px;height:1350px;filter:drop-shadow(10px 0 14px rgba(0,0,0,.55))"><div style="position:absolute;left:0;top:0;width:1080px;height:1350px;background:#fff;clip-path:{poly([(0,0)]+[(x+13+(y*7%9),y) for x,y in t2]+[(0,1350)])}"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:1350px;background:#F4F1EA;clip-path:{poly([(0,0)]+t2+[(0,1350)])}">
<div style="position:absolute;left:0;top:0;width:1080px;height:200px;background:{TEAL}"></div>
<div style="position:absolute;left:56px;top:34px">{brand('#fff')}</div>
<h1 style="position:absolute;left:56px;top:92px;margin:0;font-size:92px;line-height:1;font-weight:900;font-stretch:88%;color:#fff">Das lief bisher</h1>
<div style="position:absolute;left:56px;top:226px;width:866px">{R}<div style="border-top:3px solid {INK}"></div></div>
{foot(2)}</div></div>
''','#0b1114')
S['Seite-3']=('Seite 3: Ups',f'''
<img src="{{pr}}" alt="Drohne ganz nah, Standbild aus einem neuen Reel" style="position:absolute;left:0;top:0;width:1080px;height:1350px;display:block">
<div style="position:absolute;left:0;top:0;width:1080px;height:620px;background:linear-gradient(rgba(8,16,20,.78),rgba(8,16,20,0))"></div>
<div style="position:absolute;left:56px;top:40px">{brand('#fff')}</div>
<h1 style="position:absolute;left:50px;top:112px;margin:0;font-size:290px;line-height:.9;font-weight:900;font-stretch:88%;letter-spacing:-8px;color:#fff">Ups.</h1>
<div style="position:absolute;left:0;top:890px;width:1080px;height:460px;background:linear-gradient(rgba(8,16,20,0),rgba(8,16,20,.85) 62%)"></div>
<img src="{{schreck}}" alt="Drohnie erschrickt" style="position:absolute;left:640px;top:968px;width:400px;height:auto">
<div style="position:absolute;left:56px;top:1010px;width:560px;background:#fff;color:{INK};border-radius:28px;padding:28px 34px;box-sizing:border-box;font-size:44px;line-height:1.12;font-weight:800">Das solltet ihr noch gar nicht sehen!</div>
{foot(3,'#fff')}
''','#0b1114')
P=[('1','Mystery','Das Unsichtbare','k1'),('2','Drama','Dein Moment','k2'),('3','Fantasy','Welt im Handy','k3'),('4','Action','Von 0 auf 120','k4')]
G=''.join(f'''<div><div style="position:relative;width:472px;height:425px;overflow:hidden"><img src="{{{k}}}" alt="Standbild aus dem neuen Reel {h}" style="width:472px;height:425px;display:block"><div style="position:absolute;left:0;bottom:0;width:66px;height:66px;background:{YEL};color:{INK};font-size:44px;font-weight:900;display:flex;align-items:center;justify-content:center">{n}</div></div><div style="display:flex;align-items:baseline;justify-content:space-between;margin-top:12px"><span style="font-size:40px;font-weight:900;font-stretch:86%;color:#fff">{h}</span><span style="font-size:27px;font-weight:600;color:{YEL}">{g}</span></div></div>''' for n,g,h,k in P)
S['Seite-4']=('Seite 4: Das kommt',f'''
<div style="position:absolute;left:56px;top:40px">{brand('#fff')}</div>
<h1 style="position:absolute;left:56px;top:104px;margin:0;font-size:104px;line-height:1;font-weight:900;font-stretch:88%;color:#fff">Und das kommt</h1>
<div style="position:absolute;left:56px;top:236px;display:grid;grid-template-columns:repeat(2,472px);column-gap:24px;row-gap:28px">{G}</div>
{foot(4,'#fff','<span>Beispielzonen</span>')}
''','#0B1A20')
S['Seite-5']=('Rückseite',f'''
<div style="position:absolute;left:0;top:0;width:1080px;height:150px;background:{RED};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 56px;box-sizing:border-box"><span style="font-size:64px;font-weight:900;font-stretch:88%">ABGEHOBEN</span><span style="font-size:32px;font-weight:700">Die Leserfrage</span></div>
<h1 style="position:absolute;left:56px;top:196px;width:968px;margin:0;font-size:116px;line-height:.95;font-weight:900;font-stretch:88%;letter-spacing:-2px;color:{INK}">Welches willst du zuerst sehen?</h1>
<div style="position:absolute;left:56px;top:452px;width:968px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px">'''+''.join(f'<div style="position:relative;height:300px;overflow:hidden"><img src="{{m{n}}}" alt="{h}" style="width:230px;height:300px;object-fit:cover;object-position:50% 100%;display:block"><div style="position:absolute;left:0;bottom:0;width:78px;height:78px;background:{INK};color:{YEL};font-size:54px;font-weight:900;display:flex;align-items:center;justify-content:center">{n}</div></div>' for n,g,h,k in P)+f'''</div>
<div style="position:absolute;left:56px;top:786px;font-size:44px;font-weight:800;color:{INK}">Schreib 1, 2, 3 oder 4 in die Kommentare.</div>
<div style="position:absolute;left:0;top:880px;width:1080px;height:470px;background:{INK}"></div>
<img src="{{zwinkert}}" alt="Drohnie zwinkert" style="position:absolute;left:606px;top:946px;width:430px;height:auto">
<div style="position:absolute;left:56px;top:926px"><div style="display:flex;align-items:center;gap:18px"><img src="{{logo1}}" alt="" style="height:88px;width:auto"><span style="font-size:62px;font-weight:900;color:#fff">Hoverpoint</span></div>
<div style="margin-top:20px;font-size:38px;line-height:1.18;font-weight:700;color:#fff">Alles für deinen Flug.<br>An einem Punkt.</div>
<div style="margin-top:24px;font-size:31px;line-height:1.35;font-weight:600;color:{YEL}">App Store · Google Play<br>web.hoverpoint.info</div></div>
{foot(5,'#fff','<span>hoverpoint.info</span>')}
''',YEL)
blobs=json.load(open('blobs.json')) if os.path.exists('blobs.json') else {}
boards={}
for i,(k,(t,h,bg)) in enumerate(S.items()):
    # Platzhalter {name} ersetzen
    ext=lambda n:n+('.png' if n in('lacht','schreck','zwinkert','logo1') else '.jpg')
    body=f'<div style="position:relative;width:1080px;height:1350px;overflow:hidden;background:{bg};font-family:Archivo,Arial,sans-serif">{h}</div>'
    def page(f,head): return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{t}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{head}
<style>
body{{margin:0}}
a{{color:#007886}}a:hover{{color:#14202A}}
</style>
</helmet>
{re.sub(r'\{(\w+)\}',lambda m:f(m[1]),body)}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1080,"height":1350}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
    open(f'l_{k}.html','w').write(page(lambda n:'a/'+ext(n),'<style>'+open('font/l.css').read()+'</style>'))
    if blobs: open(f'root/project/{k}.dc.html','w').write(page(lambda n:blobs[ext(n)],F))
    boards[k+'.dc.html']=dict(x=i*1160,y=0,w=1080,h=1350,title=t)
json.dump({"v":3,"createdOnFiles":{"v":1,"at":"2026-12-30T15:00:00Z"},"title":"Abgehoben: die Reel-Zeitschrift","launch":{"view":"canvas"},"pages":[],"boards":boards,"order":list(boards),"notes":{},"designSystems":[]},open('root/project/canvas.json','w'),ensure_ascii=False,indent=1)
