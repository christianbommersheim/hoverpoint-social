# Alte Aufnahme (schirm_alt.png) auf das Design „Morgenlicht“ umfaerben, Kopfzeile aus kopf.html
import http.server,threading,functools,numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/w/ov'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=485,height=56),device_scale_factor=2);g.goto(f'http://127.0.0.1:{sv.server_port}/kopf.html');g.wait_for_timeout(1200);g.screenshot(path='/tmp/kopf.png')
a=np.asarray(Image.open('schirm_alt.png').convert('RGB'),float);L=[.2126,.7152,.0722]
S=[np.array(c,float) for c in(a[900,10],a[1100,50],a[1200,860])];print(S);Z=[(18,23,31),(31,39,46),(43,50,57)]
l=a@L;sl=[s@L for s in S];ziel=np.stack([np.interp(l,[0]+sl,[8*r]+[z[i] for z in Z]) for i,r in enumerate((1,1.2,1.6))],-1)
hoch=np.clip((l-sl[2]-3)/60,0,1)[...,None];bunt=np.clip((a[...,2]-a[...,0]-95)/40,0,1)[...,None];grau=l[...,None]+(a-l[...,None])*.35
o=np.where(l[...,None]<=sl[2]+3,ziel,ziel*(1-hoch)+grau*hoch)
held=np.clip((640-np.arange(a.shape[0]))/120,0,1)[:,None,None];o=o*(1-bunt)+a*bunt;o=np.where(l[...,None]<120,o*(1-held*.45)+(l[...,None]*np.array([1.05,.97,.93])*.95)*held*.45,o)
o[:112]=np.asarray(Image.open('/tmp/kopf.png').convert('RGB'),float)[:112];o[30:82,106:158]=a[30:82,106:158]
Image.fromarray(o.clip(0,255).astype('uint8')).save('schirm.png')
