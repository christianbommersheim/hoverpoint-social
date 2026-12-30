import http.server,threading,functools,glob,subprocess
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/ov'));threading.Thread(target=sv.serve_forever,daemon=True).start()
fs=sorted(glob.glob('p3/*.jpg'))
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1920));g.goto(f'http://127.0.0.1:{sv.server_port}/r01.html');g.evaluate('zeig(0)');g.evaluate("document.fonts.ready");g.wait_for_timeout(700)
    for i,f in enumerate(fs):
        g.evaluate(f'zeig({i})');g.wait_for_timeout(200);g.screenshot(path=f'/tmp/tt{i}.png',omit_background=True)
        subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-i',f'/tmp/tt{i}.png','-filter_complex','[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[a];[a][1]overlay',f'pr{i+1}.png'],check=True)
subprocess.run('ffmpeg -y -v error -i pr%d.png -vf "scale=720:-1,tile=3x2:padding=16:margin=16:color=0x0d1a1e" -frames:v 1 -q:v 2 "Der-Koffer-Probebilder.jpg"',shell=True,check=True)
