# Bildentwicklung: lineares EXR aus Blender -> kino.js -> 1080x1920. entw.py ein.exr aus.jpg [t] ...
import http.server,threading,functools,base64,sys,io,json
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
  def translate_path(s,p):
    p=p.split('?')[0];return p[4:] if p.startswith('/abs') else super().translate_path(p)
LOOK=dict(ex=1.18,look=dict(sat=1.22,vg=.7,bl=.10,korn=.03))
def lauf(jobs,LOOK=LOOK,gr=60):
  for k in range(0,len(jobs),gr):_lauf(jobs[k:k+gr],LOOK)
def _lauf(jobs,LOOK):
  sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/b3/kino'));threading.Thread(target=sv.serve_forever,daemon=True).start()
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(120000);g.on('pageerror',lambda e:print('E',e));g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function('window.ready')
    for e,a,t,W,H in jobs:
      d=g.evaluate('([u,t,W,H,o])=>look(u,t,W,H,o)',['/abs'+e,t,W,H,LOOK]);i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.1,45,2));assert max(x[1] for x in i.resize((54,96)).getextrema())>25,'schwarz '+a;i.save(a,quality=94)
if __name__=='__main__':
  import os
  P=int(os.environ.get('P','67'));W,H=round(1080*P/100),round(1920*P/100)
  if os.environ.get('EX'):LOOK['ex']=float(os.environ['EX'])
  lauf([(f'/tmp/l/k_{t}.exr',f'/tmp/l/b_{t}.jpg',float(t),W,H) for t in sys.argv[1].split(',')])
