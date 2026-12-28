from playwright.sync_api import sync_playwright
O=[('0','Heute','Türkis kommt fast nur in der Schrift über dem Foto vor. Knöpfe schwarz, Grund warmgrau.',['#10161B','#0B5E66','#F5F5F2']),
('A','A · Frisch','Alles hell und luftig, Knöpfe und aktive Punkte in Türkis, türkise Linie unter der Kopfzeile.',['#007886','#00A8C0','#EAF5F7']),
('B','B · Flagge zeigen','Kopfzeile und Menü in tiefem Petrol, aktive Punkte leuchten im Logo-Türkis. Inhalt bleibt hell.',['#053D45','#0DB5CB','#007886','#EAF5F7']),
('C','C · Volltürkis','Die Kopfzeile trägt die Logofarbe über die ganze Breite, das Menü ist hell türkis.',['#00A8C0','#006F7C','#D9F0F4'])]
def row(k,t,d,c): return f'<section><h2>{t}</h2><p>{d}</p><div class=s>'+''.join(f'<i style="background:{x}"></i><b>{x}</b>' for x in c)+f'</div><div class=g><img class=d src={k}_start.png><img class=m src={k}_handy.png></div></section>'
H='''<meta charset=utf8><style>@font-face{font-family:A;src:url(fonts/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900}@font-face{font-family:P;src:url(fonts/ibm-plex-sans/files/ibm-plex-sans-latin-wght-normal.woff2);font-weight:100 700}
body{margin:0;padding:48px;width:2304px;background:#fff;font:400 24px/1.4 P;color:#0c1f26}h1{font:800 52px A;margin:0 0 36px}h2{font:800 38px A;margin:0}p{margin:6px 0 12px;color:#4d626b}
main{display:grid;grid-template-columns:1fr 1fr;gap:56px 48px}.s{display:flex;align-items:center;gap:8px;font-size:18px;margin-bottom:16px}.s i{width:34px;height:34px;border-radius:9px;border:1px solid #0002}.s b{font-weight:500;margin-right:14px}
.g{display:flex;gap:14px;align-items:flex-start}.d{width:820px;height:512px}.m{height:512px}img{border-radius:12px;box-shadow:0 0 0 1px #0c1f2622}</style>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);g=b.new_page(viewport={"width":2400,"height":900})
    html=H+'<h1>Hoverpoint-Farben: heute und drei Richtungen</h1><main>'+''.join(row(*o) for o in O)+'</main>'
    html+='<section style="margin-top:56px"><h2>B im dunklen Design</h2><p>Tiefes Petrol statt Grauschwarz, damit auch die dunkle Ansicht nach Hoverpoint aussieht.</p><div class=g><img class=d src=Bd_start.png><img class=m src=Bd_handy.png></div></section>'
    open('b.html','w').write(html);g.goto('file:///home/claude/work/farben/b.html');g.wait_for_timeout(1500);g.screenshot(path='hoverpoint-farbrichtungen.png',full_page=True)
