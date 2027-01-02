# Handybild (72 Stufen) und Kaertchen aufnehmen; braucht /home/claude/w/ov mit base.css, img und node_modules
import http.server,threading,functools,shutil,os
from playwright.sync_api import sync_playwright
from PIL import Image
T=os.path.dirname(os.path.abspath(__file__))+'/';W='/home/claude/w/ov';N=72
[shutil.copy(T+f,W) for f in('schirm12.html','papiere.html')]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=W));threading.Thread(target=sv.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{sv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch();os.makedirs(T+'schirm',exist_ok=True);g=b.new_page(viewport=dict(width=2700,height=900),device_scale_factor=1.5);g.goto(u+'papiere.html');g.wait_for_timeout(800)
    for i,n in(('n','nachweis'),('v','versicherung'),('e','erlaubnis')):g.locator('#'+i).screenshot(path=f'{T}schirm/{n}.png')
    g=b.new_page(viewport=dict(width=485,height=992),device_scale_factor=2);g.goto(u+'schirm12.html');g.wait_for_timeout(1200)
    for i in range(N):g.evaluate(f'zeig({i/(N-1)})');g.screenshot(path='/tmp/s.png');Image.open('/tmp/s.png').convert('RGB').save(f'{T}schirm/{i:02d}.jpg',quality=93)
