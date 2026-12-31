from playwright.sync_api import sync_playwright as S
import os
with S() as p:
  b=p.chromium.launch(channel='chrome',args=['--no-sandbox'])
  for n,w,h,k in(('chat',390,844,3),('excel',960,540,4),('note',500,500,2)):
    g=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=k);g.goto('file://'+os.getcwd()+f'/{n}.html');g.wait_for_timeout(500);g.screenshot(path=f't_{n}.png')
