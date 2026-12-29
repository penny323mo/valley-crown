#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r21.html');p.add_argument('--kind',choices=['housing','barracks'],default='barracks');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def end_headers(self):
  if a.loopback:self.send_header('Cross-Origin-Opener-Policy','same-origin');self.send_header('Cross-Origin-Embedder-Policy','require-corp')
  self.send_header('Cache-Control','no-store');super().end_headers()
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0 if a.loopback else 18443),partial(H,directory=a.package))
cert_dir=tempfile.TemporaryDirectory(prefix='vc-r6-tls-')
if a.loopback:origin=f'http://127.0.0.1:{srv.server_port}'
else:
 origin='https://vc-host.test:18443'
 crt=Path(cert_dir.name)/'cert.pem';key=Path(cert_dir.name)/'key.pem'
 subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=vc-host.test','-addext','subjectAltName=DNS:vc-host.test','-keyout',str(key),'-out',str(crt)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(crt,key);srv.socket=tls.wrap_socket(srv.socket,server_side=True)
threading.Thread(target=srv.serve_forever,daemon=True).start()
data={'steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
try:
 with sync_playwright() as p:
  env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
  b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'])
  page=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
  page.on('pageerror',lambda e:data['errors'].append(str(e)))
  page.goto(f'{origin}/{a.entry}',wait_until='domcontentloaded',timeout=60000)
  data['host']=page.evaluate('()=>({origin:location.origin,secure:isSecureContext,isolation:crossOriginIsolated,sharedArrayBuffer:typeof SharedArrayBuffer,crypto:!!crypto.subtle,qualification:window.ValleyCrownR6HostStatus})')
  assert data['host']['qualification']['admitted'],data['host']
  def step(domain,action,count=None,lineage=None):
   spec={'domain':domain,'action':action,'count':count,'lineage':lineage}
   q=page.wait_for_function("""({domain,action,count,lineage})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;return {token:rows[0].token,generation:s.generation}}""",arg=spec,timeout=60000).json_value()
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled();loc.tap(timeout=30000)
   ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();return q?.replies.find(r=>r.token===token&&r.generation===generation&&r.accepted===true)||false}""",arg={'domain':domain,**q},timeout=60000).json_value()
   data['steps'].append({'action':action,'reason':ack['reason']});print(action,ack['accepted'],flush=True)
  def capture(name):
   q=page.wait_for_function("""()=>{for(const o of [window.ValleyCrownEntryTitleStatus,window.ValleyCrownTitleStatus]){const r=o?.read();if(r?.visible&&!r?.pending&&r?.snapshot?.active)return {visible:r.visible,rows:r.snapshot.rows.map(q=>({action:q.action,enabled:q.enabled,label:q.label}))}}return false}""",timeout=60000).json_value()
   page.wait_for_timeout(700)
   q["buttons"]=page.evaluate("""()=>[...document.querySelectorAll('button[data-actual-entry-token],button[data-actual-title-token]')].filter(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.height>0}).map(b=>{const r=b.getBoundingClientRect(),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {text:b.innerText,disabled:b.disabled,width:r.width,height:r.height,screen:r.top>=0&&r.bottom<=innerHeight,hit:b.contains(hit)}})""")
   page.screenshot(path=str(a.out/(name+".png")),timeout=20000);data[name]=q;print(name,q,flush=True)
  capture('actual-main-menu')
  step('entry','open_maps')
  capture('actual-map-menu')
  page.set_viewport_size({'width':393,'height':852})
  page.wait_for_timeout(1000)
  capture('actual-map-portrait')
  data['pass']=True
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
if not data.get('pass'):raise SystemExit(1)
