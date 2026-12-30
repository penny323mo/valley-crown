#!/usr/bin/env python3
"""Light lightweight localhost / no Pages resources; actual Chromium navigation."""
from pathlib import Path
import json,threading,tempfile,time,base64,hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from fresh_entry import launcher_html,pointer,stage_fresh_entry,sha,ART_FILE,ART_SHA

root='/valley-crown/'
state={'release':'r21','requests':[],'invalid':False,'offline':False,'delay':1.4}
def build(r): return ('a' if r=='r21' else 'b')*64
def entry_bytes(r):return ("<p>"+root+"play/compatibility-expansion-"+r+".html</p>").encode()
def entry_sha(r):return hashlib.sha256(entry_bytes(r)).hexdigest()
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_GET(self):
  p=self.path.split('?')[0]
  if p==root or p==root+'index.html':
   return self.send(launcher_html(), "text/html")
  if p==root+'play/compatibility-expansion-r15.html':
   return self.send(launcher_html("../"),"text/html")
  if p==root+ART_FILE:return self.send(base64.b64decode((Path(__file__).parent/'vc-splash-keyart-v1.b64').read_text()),'image/webp')
  if p==root+'latest.json':
   state['requests'].append((self.path,self.headers.get('Cache-Control')))
   if state['offline']:return self.send("unavailable","text/plain",503)
   time.sleep(state['delay']);r=state['release'];d=pointer(r,f"play/compatibility-expansion-{r}.html",build(r),entry_sha(r))
   if state['invalid']: d['entry']='https://example.invalid/'
   return self.send(json.dumps(d),"application/json")
  if p in (root+'play/compatibility-expansion-r21.html',root+'play/compatibility-expansion-r22.html'):
   return self.send("<p>"+p+"</p>","text/html")
  return self.send("missing","text/plain",404)
 def send(self,value,mime,code=200):
  b=value.encode() if isinstance(value,str) else value;self.send_response(code);self.send_header('Content-Type',mime);self.send_header('Cache-Control','public, max-age=600');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)

with tempfile.TemporaryDirectory() as t:
 site=Path(t)
 (site/'play').mkdir()
 (site/'play/compatibility-expansion-r21.html').write_text('<html><head></head><body>current21</body></html>')
 (site/'play/common.js').write_text('shared')
 old={'staged_files':{'play/common.js':{'sha256':sha(site/'play/common.js')},'play/compatibility-expansion-r15.html':{'sha256':'0'*64}}}
 value=stage_fresh_entry(site,'r21','a'*64,old,['play/compatibility-expansion-r15.html','builds/vc-e34dd7caadc3/index.html'])
 assert sha(site/ART_FILE)==ART_SHA
 assert 'vc-launch-menu-skin' in (site/'play/compatibility-expansion-r21.html').read_text()
 assert json.loads((site/'latest.json').read_text())==value and value['entry_sha256']==sha(site/'play/compatibility-expansion-r21.html')
 assert (site/'play/compatibility-expansion-r15.html').read_text()==launcher_html('../')
 (site/'play/common.js').write_text('different')
 (site/'play/compatibility-expansion-r21.html').write_text('<html><head></head><body>current21</body></html>')
 try:stage_fresh_entry(site,'r21','a'*64,old)
 except ValueError as e:assert 'shared resource URL changed bytes' in str(e)
 else:raise AssertionError('silent stale shared URL')
 print('stage pointer, alias, shared digest fail-closed PASS')

from playwright.sync_api import sync_playwright
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
  page=browser.new_page(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
  target=page.locator('#launch')
  page.goto(origin+root,wait_until='domcontentloaded')
  page.locator("h1").wait_for(timeout=4000)
  assert page.locator("#launch").is_hidden()
  page.wait_for_function("""()=>document.fonts.status==='loaded'&&document.querySelector('h1').getBoundingClientRect().width>0""")
  page.screenshot(path="/tmp/vc-fresh-entry/actual-splash-portrait.png",timeout=5000)
  page.wait_for_url('**/compatibility-expansion-r21.html?release='+build('r21')+'&entry_sha256='+entry_sha('r21'),timeout=10000)
  # Stable root is cacheable for 600s, but checks fresh pointer and auto-navigates every open.
  state['release']='r22'
  page.goto(origin+root,wait_until='domcontentloaded')
  page.wait_for_url('**/compatibility-expansion-r22.html?release='+build('r22')+'&entry_sha256='+entry_sha('r22'),timeout=10000)
  assert len(state['requests'])>=2 and len({x[0] for x in state['requests']})==len(state['requests'])
  assert all('no-cache' in (x[1] or '') or 'max-age=0' in (x[1] or '') for x in state['requests']),state['requests']
  print('cached root, automatic latest release navigation PASS')
  page.set_viewport_size({'width':844,'height':390})
  page.goto(origin+root+'play/compatibility-expansion-r15.html',wait_until='domcontentloaded')
  page.locator("h1").wait_for(timeout=4000);page.screenshot(path="/tmp/vc-fresh-entry/actual-splash-landscape.png",timeout=5000)
  page.wait_for_url('**/compatibility-expansion-r22.html?release='+build('r22')+'&entry_sha256='+entry_sha('r22'),timeout=10000)
  print('old link alias and actual landscape no-click transition PASS')
  state['offline']=True
  page.goto(origin+root,wait_until='domcontentloaded')
  page.get_by_text('未能核對版本').wait_for(timeout=10000)
  assert target.is_visible()
  target.tap(timeout=10000)
  page.get_by_text('未能核對版本').wait_for(timeout=10000)
  assert page.url==origin+root
  print('online check 503 refuses stale launch PASS')
  state['offline']=False;state['invalid']=True
  target.tap(timeout=10000)
  page.get_by_text('未能核對版本').wait_for(timeout=10000)
  assert page.url==origin+root
  print('invalid/foreign destination refuses navigation PASS')
  state['invalid']=False
  target.tap(timeout=10000)
  page.wait_for_url('**/compatibility-expansion-r22.html?release='+build('r22')+'&entry_sha256='+entry_sha('r22'),timeout=10000)
  print('retry after online recovery enters latest automatically PASS')
  browser.close()
finally:server.shutdown()
