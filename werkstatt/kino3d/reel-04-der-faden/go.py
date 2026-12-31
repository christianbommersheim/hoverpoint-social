import sys,base64,threading,http.server,functools,time,os
from playwright.sync_api import sync_playwright
W,H,times,S,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5];os.makedirs(out,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(__file__))));threading.Thread(target=sv.serve_forever,daemon=True).start()
fr=[(i,i/24) for i in range(*map(int,times.split(':')))] if ':' in times else [(int(float(x)*24),float(x)) for x in times.split(',')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog']);g=b.new_page();g.set_default_timeout(3000000)
    g.on('console',lambda m:print('C',m.text[:900],flush=True) if m.type in('error','warning') and 'GPU stall' not in m.text else 0);g.on('pageerror',lambda e:print('E',str(e)[:600],flush=True))
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function('window.ready',timeout=240000);g.evaluate(f'start({W},{H})')
    for i,t in fr:
        f=f'{out}/{i:04d}.jpg'
        if ':' in times and os.path.exists(f):continue
        t0=time.time();u=g.evaluate(f'frame({t},{S})');open(f+'.t','wb').write(base64.b64decode(u.split(',')[1]));os.rename(f+'.t',f)
        if ':' not in times or i%24==0:print(i,round(time.time()-t0,1),flush=True)
