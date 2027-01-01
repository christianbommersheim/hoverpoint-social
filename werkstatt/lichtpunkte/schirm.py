from playwright.sync_api import sync_playwright as P
import os
os.makedirs('sch',exist_ok=True)
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport=dict(width=485,height=992),device_scale_factor=1.6);g.goto('file:///tmp/lp/schirm.html');g.wait_for_timeout(500)
    for i in range(70):g.evaluate(f'zeig({i/24})');g.screenshot(path=f'sch/{i:03d}.png')
