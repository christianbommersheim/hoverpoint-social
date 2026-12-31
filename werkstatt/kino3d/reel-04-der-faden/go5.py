import sys,base64,threading,http.server,functools,time,json,os
from playwright.sync_api import sync_playwright
fid=sys.argv[1];W,H=int(sys.argv[2]),int(sys.argv[3]);times=sys.argv[4];S=int(sys.argv[5]);out=sys.argv[6];os.makedirs(out,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/v4'));threading.Thread(target=sv.serve_forever,daemon=True).start()
if ':' in times:
    a,b,c=map(int,times.split(':'));fr=[(i,i/24) for i in range(a,b,c)]
else: fr=[(int(float(x)*24),float(x)) for x in times.split(',')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog']);g=b.new_page();g.set_default_timeout(3000000)
    n=[0]
    def con(m):
        if m.type in('error','warning') and n[0]<4 and 'GPU stall' not in m.text:n[0]+=1;print('C',m.text[:1500],flush=True)
    g.on('console',con);g.on('pageerror',lambda e:print('E',str(e)[:800],flush=True))
    g.goto(f'http://127.0.0.1:{sv.server_port}/index5.html');g.wait_for_function('window.ready',timeout=240000)
    print('start',round(g.evaluate(f"start('{fid}',{W},{H})"),1),flush=True)
    for i,t in fr:
        f=f'{out}/{fid}{i:04d}.jpg'
        if S==0 and os.path.exists(f):continue
        t0=time.time();u,m=g.evaluate(f"frame({t},{S})")
        if len(u)<60000 or g.evaluate("document.getElementById('c').getContext('webgl2').isContextLost()"):print('KONTEXT WEG',i,flush=True);sys.exit(3)
        open(f+'.t','wb').write(base64.b64decode(u.split(',')[1]));json.dump(m,open(f[:-3]+'json','w'));os.rename(f+'.t',f)
        if ':' not in times or i%24==0:print(i,round(time.time()-t0,1),flush=True)
