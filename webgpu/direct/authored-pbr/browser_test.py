#!/usr/bin/env python3
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse, threading,json,functools
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
study=Path(__file__).resolve().parent
class H(SimpleHTTPRequestHandler):
 def translate_path(self,path):
  if path.startswith('/study/'):return str(study/path.removeprefix('/study/').split('?')[0])
  return super().translate_path(path)
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=a.package));threading.Thread(target=srv.serve_forever,daemon=True).start()
a.out.mkdir(parents=True,exist_ok=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage'])
  page=b.new_page(viewport={'width':880,'height':720},device_scale_factor=1);page.on('pageerror',lambda e:print('BROWSER ERROR',e,flush=True))
  page.goto(f'http://127.0.0.1:{srv.server_port}/study/preview.html',wait_until='domcontentloaded');page.wait_for_function('window.ready===true',timeout=60000)
  out=page.evaluate('window.receipt')
  for model in ['house','barracks','market']:
   comparisons={}
   for variant in ['old','new']:
    comparisons[variant]=page.evaluate('v=>window.drawVariant(...v)',[model,variant]);page.locator('canvas').screenshot(path=str(a.out/(model+'-'+variant+'.png')))
   assert comparisons['old']==comparisons['new'], comparisons
   out['models'][model]['render_stats']=comparisons
  (a.out/'receipt.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2));b.close()
finally:srv.shutdown()
