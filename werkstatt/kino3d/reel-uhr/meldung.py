from playwright.sync_api import sync_playwright
h='''<style>@import url();body{margin:0;background:#000;width:908px;height:908px;font-family:Roboto,"DejaVu Sans",Arial,sans-serif;color:#fff;text-align:center}
.i{width:120px;height:120px;border-radius:60px;background:#138FA1;margin:112px auto 0;display:flex;align-items:center;justify-content:center}.z{position:absolute;top:22px;width:100%;font-size:50px;color:#ddd}
.n{font-size:38px;color:#90A4AE;margin-top:18px}.t{font-size:80px;font-weight:700;line-height:92px;margin:16px 50px 0}.k{font-size:56px;line-height:70px;color:#FF5252;margin:24px 90px 0}</style>
<div class=z>19:24</div><div class=i><svg width=78 height=78 viewBox="0 0 24 24" fill=none stroke=#fff stroke-width=1.7 stroke-linecap=round><circle cx=5 cy=5 r=3 /><circle cx=19 cy=5 r=3 /><circle cx=5 cy=19 r=3 /><circle cx=19 cy=19 r=3 /><path d="M7 7l3 3M17 7l-3 3M7 17l3-3M17 17l-3-3"/><rect x=9.5 y=9.5 width=5 height=5 rx=1.5 fill=#fff /></svg></div>
<div class=n>Hoverpoint</div><div class=t>Luftfahrzeug kommt näher: HELI21</div><div class=k>NO · 2.9 km · 210 m · fliegt nach SW</div>'''
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=908,height=908));g.set_content(h);g.wait_for_timeout(300);g.screenshot(path='/home/claude/uhr/schirm/meldung.png');b.close()
