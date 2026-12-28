from playwright.sync_api import sync_playwright
T={'de':('Die Drohnen-App','Alles für deinen Flug.','An einem Punkt.','Amtliche Geozonen, NOTAMs in Klartext, Wetter in Flughöhe und Flugbuch – auf einer Karte.',['Geozonen direkt von den Behörden','Regeln für 140 Länder','Kostenlos starten']),
'en':('The drone app','Everything for your flight.','In one place.','Official geozones, NOTAMs in plain language, wind at flight altitude and a flight log – on one map.',['Geozones straight from the authorities','Rules for 140 countries','Start for free']),
'fr':('L’appli drone','Tout pour ton vol.','En un seul point.','Géozones officielles, NOTAM en clair, météo à l’altitude de vol et carnet de vol – sur une seule carte.',['Géozones issues des autorités','Règles de 140 pays','Commencer gratuitement']),
'nl':('De drone-app','Alles voor je vlucht.','Op één punt.','Officiële geozones, NOTAM’s in gewone taal, weer op vlieghoogte en een logboek – op één kaart.',['Geozones rechtstreeks van de autoriteiten','Regels voor 140 landen','Gratis beginnen'])}
H='''<meta charset=utf8><style>@font-face{font-family:A;src:url(archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62%% 125%%}@font-face{font-family:P;src:url(ibm-plex-sans/files/ibm-plex-sans-latin-wght-normal.woff2);font-weight:100 700}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;background:radial-gradient(900px 620px at 88%% 40%%,#0e4650,#12232b 55%%,#12151a);font-family:P;color:#f0f6f8;position:relative}
.l{position:absolute;left:64px;top:50px;width:690px;height:530px;display:flex;flex-direction:column}
.b{display:flex;align-items:center;gap:14px;font:900 34px A;font-stretch:90%%}.b img{width:58px}.k{color:#3fc9d8;font:600 21px P;margin-top:36px}
h1{font:800 65px/1.03 A;font-stretch:88%%;letter-spacing:-.012em;margin-top:8px}h1 em{font-style:normal;color:#0db5cb;display:block}
p{font:400 25px/1.4 P;color:#c2d0d7;margin-top:20px;max-width:640px}.c{display:flex;flex-wrap:wrap;gap:10px;margin-top:auto}.c span{font:600 19px P;padding:8px 16px;border-radius:99px;background:#ffffff14;border:1px solid #ffffff26;white-space:nowrap}
.ph{position:absolute;width:262px;height:570px;border-radius:38px;border:8px solid #05080b;background:#05080b;overflow:hidden;box-shadow:0 30px 70px #000a}.ph img{width:100%%;display:block;border-radius:30px}</style>
<div class=l><div class=b><img src=logo1.png>Hoverpoint</div><div class=k>%s</div><h1>%s<em>%s</em></h1><p>%s</p><div class=c>%s</div></div>
<div class=ph style="left:912px;top:96px"><img src=%s-wetter.webp></div><div class=ph style="left:764px;top:40px"><img src=%s-karte.webp></div>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]); g=b.new_page(viewport={"width":1200,"height":630})
    for l,(k,a,e,t,c) in T.items():
        open(l+'.html','w').write((H%(k,a,e,t,''.join(f'<span>{x}</span>' for x in c),l,l)).replace('url(','url(@fontsource-variable/')); g.goto(f'file:///home/claude/work/og/{l}.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500); g.screenshot(path=f'hoverpoint-vorschau-{l}.jpg',type='jpeg',quality=88)
from PIL import Image
s=Image.new('RGB',(1210,640)); 
for i,l in enumerate(T): s.paste(Image.open(f'hoverpoint-vorschau-{l}.jpg').resize((600,315)),(i%2*610,i//2*325))
s.save('all.png')
