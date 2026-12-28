from playwright.sync_api import sync_playwright
import sys
R=':root[data-theme="light"]'
BASE=R+'''{--hp-cyan:#007886;--hp-cyan-deep:#00a8c0;--hp-bg:#eaf5f7;--hp-text:#0c1f26;--hp-muted:#4d626b;--hp-pro:#007886;--hp-border:rgba(0,90,104,.16);--hp-subtle:rgba(0,150,172,.08);--hp-fill:rgba(0,150,172,.14);--hp-map-water:#9ed3de}
%s body{background:#eaf5f7}
%s .hp-btn-primary{background:#007886!important;color:#fff!important;box-shadow:0 6px 16px -6px rgba(0,120,134,.55)}
%s .hp-chip[aria-pressed=true]{background:#007886!important}
[class*="linear-gradient(90deg,rgba(10,16,20"]{background:linear-gradient(90deg,rgba(2,52,60,.93) 0%%,rgba(0,96,110,.72) 50%%,rgba(0,168,192,.22) 88%%)!important}
[class*="linear-gradient(180deg,rgba(10,16,20"]{background:linear-gradient(180deg,rgba(2,52,60,.9),rgba(0,96,110,.72) 70%%,rgba(0,168,192,.3))!important}
'''%(R,R,R)
BADGE='header.hp-chrome img[src*="logo"]{background:#fff;border-radius:9px;padding:3px;height:34px!important;width:34px!important}'
DARKBAR='''
aside.hp-sidebar{background:%(s)s!important;border:0!important;color:#fff}
aside.hp-sidebar *{color:%(m)s!important;border-color:rgba(255,255,255,.16)!important}
aside.hp-sidebar a:hover,aside.hp-sidebar button:hover{background:rgba(255,255,255,.08)}
aside.hp-sidebar a[class*="bg-hp-cyan/12"]{background:#0db5cb!important}
aside.hp-sidebar a[class*="bg-hp-cyan/12"] *{color:#04262c!important}
aside.hp-sidebar a[class*="bg-hp-cyan/12"]>span:first-child{display:none}
header.hp-chrome{background:%(h)s!important;border:0!important;color:#fff}
header.hp-chrome a:not(.hp-btn),header.hp-chrome a:not(.hp-btn) *{color:#fff!important}
header.hp-chrome .hp-btn-ghost,header.hp-chrome button{background:rgba(255,255,255,.12)!important;color:#fff!important;border-color:rgba(255,255,255,.25)!important}
:root[data-theme] header.hp-chrome .hp-btn-primary,:root:not([data-theme="light"]) header.hp-chrome .hp-btn-primary{background:#0db5cb!important;color:#04262c!important}
'''
V={'0':'',
'A':BASE+'''header.hp-chrome{background:#fff!important;border-bottom:3px solid #00a8c0!important}
aside.hp-sidebar{background:#fff!important}
aside.hp-sidebar a[class*="bg-hp-cyan/12"]{background:#007886!important}aside.hp-sidebar a[class*="bg-hp-cyan/12"] *{color:#fff!important}aside.hp-sidebar a[class*="bg-hp-cyan/12"]>span:first-child{display:none}
aside.hp-sidebar li svg{color:#0091a6}''',
'B':BASE+BADGE+DARKBAR%dict(s='linear-gradient(180deg,#053d45,#04303a)',m='#d3ecf0',h='#053d45'),
'C':BASE+BADGE+DARKBAR%dict(s='#fff',m='#0c1f26',h='linear-gradient(90deg,#006f7c 0%,#0091a6 45%,#00a8c0 100%)')+'''aside.hp-sidebar{background:#d9f0f4!important}aside.hp-sidebar *{border-color:rgba(0,90,104,.2)!important}
aside.hp-sidebar li svg{color:#007886!important}:root[data-theme] header.hp-chrome a.hp-btn-primary{background:#04262c!important;color:#fff!important}'''}
D=':root:not([data-theme="light"])'
V['Bd']=D+'{--hp-bg:#04222a;--hp-card:#0a323b;--hp-cyan:#1cc3d8;--hp-pro:#1cc3d8;--hp-muted:#9dbdc4;--hp-border:rgba(120,220,235,.16);--hp-map-water:#0a5663;--hp-map-land:#2c4a52}'+D+' body{background:#04222a}[class*="linear-gradient(90deg,rgba(10,16,20"]{background:linear-gradient(90deg,rgba(2,42,50,.94),rgba(0,86,100,.7) 50%,rgba(0,168,192,.2) 88%)!important}'+BADGE+DARKBAR%dict(s='linear-gradient(180deg,#032c34,#021d23)',m='#cfe9ed',h='#032c34')
W=':is(html) '
def web(k):
    if k=='0': return ''
    return ''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for k in V:
        for n,w,h,u in(('start',1440,900,'/'),('regeln',1440,1250,'/regeln'),('handy',390,844,'/')):
            if k=='Bd' and n=='regeln': continue
            c=b.new_context(viewport={"width":w,"height":h},locale='de-DE',device_scale_factor=1 if w>400 else 2);g=c.new_page();th='dark' if k=='Bd' else 'light'
            g.add_init_script(f"localStorage.setItem('hp-theme','{th}')");g.goto('https://web.hoverpoint.info'+u,timeout=90000);g.wait_for_timeout(5500)
            try:g.get_by_role('button',name='Ablehnen',exact=True).click(timeout=1200)
            except Exception:pass
            if V[k]:g.add_style_tag(content=V[k])
            if n=='regeln' and k!='0': g.add_style_tag(content='#rules-map~* svg,section[aria-labelledby=rules-map] svg{background:var(--hp-map-water);border-radius:12px}')
            g.wait_for_timeout(700);g.screenshot(path=f'{k}_{n}.png');c.close()
