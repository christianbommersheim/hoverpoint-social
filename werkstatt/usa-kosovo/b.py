from playwright.sync_api import sync_playwright
from PIL import Image
T={'de':('Neu in Hoverpoint','26 Länder.','Jetzt auch die USA.','Amtliche Geozonen der FAA auf der Karte und im Check. Dazu neu: der Kosovo.',['Freigabehöhen','Sperrungen (TFR)','Nationalparks']),
'en':('New in Hoverpoint','26 countries.','Now with the USA.','Official FAA geozones on the map and in the check. Also new: Kosovo.',['Authorization altitudes','TFRs','National parks']),
'fr':('Nouveau dans Hoverpoint','26 pays.','Et maintenant les États-Unis.','Géozones officielles de la FAA sur la carte et dans le contrôle. Nouveau aussi : le Kosovo.',['Hauteurs d’autorisation','TFR','Parcs nationaux']),
'nl':('Nieuw in Hoverpoint','26 landen.','Nu ook de VS.','Officiële geozones van de FAA op de kaart en in de check. Ook nieuw: Kosovo.',['Toestemmingshoogtes','TFR’s','Nationale parken'])}
C='''<meta charset=utf8><style>@font-face{font-family:A;src:url(@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62%% 125%%}@font-face{font-family:P;src:url(@fontsource-variable/ibm-plex-sans/files/ibm-plex-sans-latin-wght-normal.woff2);font-weight:100 700}
*{box-sizing:border-box;margin:0}body{width:%dpx;height:%dpx;overflow:hidden;position:relative;background:radial-gradient(1000px 760px at %s,#0e4650,#12232b 55%%,#12151a);font-family:P;color:#f0f6f8}
.l{position:absolute;display:flex;flex-direction:column}.b{display:flex;align-items:center;gap:14px;font:900 36px A;font-stretch:90%%}.b img{width:60px}.k{color:#3fc9d8;font:600 23px P;margin-top:40px}
h1{font:800 %dpx/1.02 A;font-stretch:88%%;letter-spacing:-.012em;margin-top:8px}h1 em{font-style:normal;color:#0db5cb;display:block}p{font:400 %dpx/1.4 P;color:#c2d0d7;margin-top:22px}
.c{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}.c span{font:600 %dpx P;padding:9px 17px;border-radius:99px;background:#ffffff14;border:1px solid #ffffff26;white-space:nowrap}
.ph{position:absolute;border:9px solid #05080b;background:#05080b;overflow:hidden;box-shadow:0 30px 70px #000a}.ph img{width:100%%;display:block}
.f{position:absolute;left:64px;right:64px;bottom:44px;font:600 25px P;color:#c2d0d7}</style>'''
def body(l): 
    k,a,e,t,c=T[l]; return f'<div class=b><img src=logo1.png>Hoverpoint</div><div class=k>{k}</div><h1>{a}<em>{e}</em></h1><p>{t}</p><div class=c>'+''.join(f'<span>{x}</span>' for x in c)+'</div>'
def ph(l,n,x,y,w,h,r): return f'<div class=ph style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px"><img src={l}_{n}.png></div>'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    def shot(html,w,h,f):
        open('t.html','w').write(html); g=b.new_page(viewport={"width":w,"height":h}); g.goto('file:///home/claude/work/akt/t.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500); g.screenshot(path=f,type='jpeg',quality=90); g.close()
    for l in T: shot(C%(1200,750,'86% 40%',66 if l!='fr' else 58,26,21)+f'<div class=l style="left:64px;top:56px;width:590px">{body(l)}</div>'+ph(l,'xk',905,120,280,606,40)+ph(l,'ny',690,56,290,628,42),1200,750,f'geozonen-usa-kosovo-{l}.jpg')
    shot(C%(1080,1350,'50% 75%',92,33,27)+f'<div class=l style="left:64px;top:58px;width:950px">{body("de")}</div>'+ph('de','ny',90,690,430,931,56)+ph('de','xk',560,760,430,931,56),1080,1350,'usa-kosovo-post.jpg')
s=Image.new('RGB',(1840,750+0),'#888')
for i,l in enumerate(T): s.paste(Image.open(f'geozonen-usa-kosovo-{l}.jpg').resize((590,369)),(i%2*600,i//2*379))
s.paste(Image.open('usa-kosovo-post.jpg').resize((600,750)),(1220,0)); s.save('all.png')
