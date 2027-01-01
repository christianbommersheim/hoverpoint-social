# Handybild (48 Stufen) und Unterlagen aufnehmen; braucht /home/claude/w/ov mit base.css und node_modules, pip install segno
import http.server,threading,functools,shutil,os,segno
from playwright.sync_api import sync_playwright
from PIL import Image
T='/home/claude/schatten/';W='/home/claude/w/ov'
[shutil.copy(T+f,W) for f in('schirm11.html','papiere.html')];segno.make('https://hoverpoint.info',error='m',micro=False).save(W+'/qr11.png',scale=20,border=1)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=W));threading.Thread(target=sv.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{sv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch();os.makedirs(T+'schirm',exist_ok=True);g=b.new_page(viewport=dict(width=1800,height=1400),device_scale_factor=2);g.goto(u+'papiere.html');g.wait_for_timeout(800)
    for i,n in(('n','nachweis'),('w','ausweis'),('v','versicherung'),('e','plakette')):g.locator('#'+i).screenshot(path=f'{T}schirm/{n}.png')
    g=b.new_page(viewport=dict(width=485,height=992),device_scale_factor=2);g.goto(u+'schirm11.html');g.wait_for_timeout(1200)
    for i in range(48):g.evaluate(f'zeig({i/47})');g.screenshot(path='/tmp/s.png');Image.open('/tmp/s.png').convert('RGB').save(f'{T}schirm/{i:02d}.jpg',quality=93)
