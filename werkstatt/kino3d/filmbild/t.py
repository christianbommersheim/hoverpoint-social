import http.server,threading,functools,base64
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/bp'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000);g.on('console',lambda m:print(m.text[:400]) if 'GPU stall' not in m.text else 0);g.on('pageerror',lambda e:print('E',e))
    g.goto(f'http://127.0.0.1:{sv.server_port}/test.html');g.wait_for_function('window.ready')
    for n in('vor','nach'):open(f'{n}.png','wb').write(base64.b64decode(g.evaluate(n+'()').split(',')[1]))
