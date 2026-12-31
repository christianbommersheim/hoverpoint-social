import http.server,threading,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/ov'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=485,height=992),device_scale_factor=3);g.goto(f'http://127.0.0.1:{sv.server_port}/schirm04.html');g.wait_for_timeout(1200);[(g.evaluate(f'zeig({i/16},{min(1,i/2) if i<14 else (16-i)/2})'),g.screenshot(path=f'/home/claude/w/r04/sch/{i:02d}.png')) for i in range(17)]
