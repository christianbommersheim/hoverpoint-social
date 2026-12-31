import http.server,threading,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/ov'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=485,height=992),device_scale_factor=2);g.goto(f'http://127.0.0.1:{sv.server_port}/schirm06.html');g.wait_for_timeout(1200);[(g.evaluate(f'zeig({.35+.65*i/47})'),g.screenshot(path=f'/home/claude/w/r06/sch/{i:02d}.png')) for i in range(48)]
