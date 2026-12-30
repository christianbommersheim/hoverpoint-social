import sys,http.server,threading,functools,os
from playwright.sync_api import sync_playwright
k=sys.argv[1];n={'a':668,'b':706,'c':661,'d':713}[k];ts=range(n) if sys.argv[2]=='full' else [int(float(x)*24) for x in sys.argv[2].split(',')];out=f'/home/claude/w/ov/{sys.argv[3]}/{k}';os.makedirs(out,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/ov'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1920));g.on('pageerror',lambda e:print('E',e));g.goto(f'http://127.0.0.1:{sv.server_port}/kino.html?v={k}');g.evaluate("Promise.all([600,700,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')]))");g.wait_for_timeout(500);last=None
    for i in ts:
        sig=g.evaluate("t=>{draw(t);return X.innerHTML}",i/24);f=f'{out}/{i:04d}.png'
        if sig==last:
            if not os.path.exists(f):os.link(pf,f)
        else:g.screenshot(path=f,omit_background=True)
        last,pf=sig,f
print('ok',k)
