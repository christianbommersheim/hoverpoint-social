# Titel als PNG mit Transparenz: python3 titel.py ORDNER full | 2,6.5,...   (Ordner W/ov braucht base.css, base.js, img, node_modules)
import sys,http.server,threading,functools,os,shutil
from playwright.sync_api import sync_playwright
W='/home/claude/w/ov';N=719;HIER=os.path.dirname(os.path.abspath(__file__));shutil.copy(HIER+'/titel.html',W+'/landebahn.html')
out=sys.argv[1];os.makedirs(out,exist_ok=True);ts=range(N) if sys.argv[2]=='full' else [int(float(x)*24) for x in sys.argv[2].split(',')]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=W));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1920));g.on('pageerror',lambda e:print('E',e));g.goto(f'http://127.0.0.1:{sv.server_port}/landebahn.html');g.evaluate("Promise.all([600,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')]))");g.wait_for_timeout(500);last=pf=None
    for i in ts:
        sig=g.evaluate("t=>{draw(t);return document.body.innerHTML}",i/24);f=f'{out}/{i:04d}.png'
        if os.path.exists(f):os.remove(f)
        if sig==last:os.link(pf,f)
        else:g.screenshot(path=f,omit_background=True)
        last,pf=sig,f
