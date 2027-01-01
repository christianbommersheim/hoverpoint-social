from playwright.sync_api import sync_playwright
T={'t01': (1430, 'Er sieht nur noch<br>sein Bild.', ''), 't02': (240, 'Und trotzdem<br>weiß er alles.', ''), 't03': (290, '12 Minuten vorher.', ''), 't04': (290, 'Passt das Wetter?', ''), 't05': (290, 'Alles geprüft.', ''), 't06': (1490, 'Wie lange noch?', ''), 't07': (1490, 'Kommt da was?', ''), 't08': (270, 'Wie lange ist<br>es noch hell?', ''), 't09': (250, 'Ein Tipp, und der Flug<br>steht im Flugbuch.', ''), 't10': (250, 'Und wenn<br>jemand fragt?', ''), 't11': (240, 'Alles für deinen Flug.<br><b>Jetzt am Handgelenk.</b>', 'Flugverkehr per ADS-B gibt es mit Hoverpoint Pro.<br>Nicht jedes Luftfahrzeug sendet ADS-B.')}
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1920))
    for k,(y,t,u) in T.items():
        g.set_content(f'''<style>body{{margin:0;background:transparent;font-family:Roboto;color:#fff;text-align:center;text-shadow:0 2px 5px rgba(0,0,0,.45),0 0 38px rgba(0,0,0,.55)}}h1{{position:absolute;left:60px;right:60px;top:{y}px;margin:0;font-size:84px;line-height:102px;font-weight:500;letter-spacing:-.5px}}b{{font-weight:800}}p{{position:absolute;left:90px;right:90px;top:1440px;margin:0;font-size:36px;line-height:50px;font-weight:500}}</style><h1>{t}</h1><p>{u}</p>''');g.wait_for_timeout(250);g.screenshot(path=k+'.png',omit_background=True)
    b.close()
