from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch();g=b.new_page(viewport=dict(width=480,height=900),device_scale_factor=3,locale='de-DE',color_scheme='dark')
  g.goto('http://localhost:3111/de/zztest',timeout=150000);g.wait_for_timeout(9000)
  g.screenshot(path='/tmp/l/q_voll.png')
  g.evaluate("document.querySelectorAll('nextjs-portal').forEach(e=>e.remove())")
  btn=g.get_by_role('button',name='60 m',exact=True);d=btn.locator('xpath=..');print(d.bounding_box())
  d.screenshot(path='/home/claude/w/sq0.png');btn.click();g.wait_for_timeout(500);g.mouse.move(5,5);print(d.bounding_box());d.screenshot(path='/home/claude/w/sq1.png')
