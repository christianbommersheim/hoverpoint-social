import threading,http.server,functools,os
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
os.chdir('/home/claude/w/ov');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='.'));threading.Thread(target=sv.serve_forever,daemon=True).start();os.makedirs('o/end4',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1920));g.goto(f'http://127.0.0.1:{sv.server_port}/end3d.html');g.evaluate("draw(5)");g.evaluate("document.fonts.ready");g.wait_for_timeout(900)
    for i in range(57):g.evaluate(f"draw({i/24})");g.screenshot(path=f'o/end4/{i:04d}.png',omit_background=True)
    for i in range(57,144):
        if not os.path.exists(f'o/end4/{i:04d}.png'):os.link('o/end4/0056.png',f'o/end4/{i:04d}.png')
