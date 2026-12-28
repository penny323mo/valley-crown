#!/usr/bin/env python3
"""Fresh loopback origin, trusted taps, read-only native status. No injection."""
import argparse, threading,json,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--castle',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def end_headers(self):
  self.send_header('Cross-Origin-Opener-Policy','same-origin');self.send_header('Cross-Origin-Embedder-Policy','require-corp');self.send_header('Cache-Control','no-store');super().end_headers()
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=a.package));threading.Thread(target=srv.serve_forever,daemon=True).start()
data={'steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage'])
  page=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True)
  page.on('pageerror',lambda e:data['errors'].append(str(e)))
  page.goto(f"http://127.0.0.1:{srv.server_port}/{'compatibility-expansion.html' if a.castle else 'compatibility.html'}",wait_until='domcontentloaded',timeout=60000)
  def step(domain,action,count=None,lineage=None):
   spec={'domain':domain,'action':action,'count':count,'lineage':lineage}
   q=page.wait_for_function("""({domain,action,count,lineage})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;return {token:rows[0].token,generation:s.generation}}""",arg=spec,timeout=60000).json_value()
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled();loc.tap(timeout=30000)
   ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();return q?.replies.find(r=>r.token===token&&r.generation===generation&&r.accepted===true)||false}""",arg={'domain':domain,**q},timeout=60000).json_value()
   data['steps'].append({'action':action,'reason':ack['reason']});print(action,ack['accepted'],flush=True)
  for act in ['open_maps','open_civic','open_crossroads']:step('entry',act)
  step('title','new',4,0);step('title','new_variant',4,3)
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,events:s.events.slice(-14),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  print('OPEN',result['started'],result['fatal'],result['message'],flush=True)
  data['actual']=page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus.read(),e=s.evidence,n=s.native,d=s.displayed;return {fatal:s.fatal,message:s.message,errors:s.errors,events:s.events.slice(-20),native:n&&{tick:n.tick,view:n.view,bank:n.hud.bank,keeps:n.keeps,authority:n.settlement_authority},displayed:d&&{tick:d.tick,view:d.view,bank:d.hud.bank,keeps:d.keeps,authority:d.settlement_authority},evidence:e&&{status:e.status,backend:e.actual_backend,sequence:e.sequence,draws:e.draws,missing:e.missing,tevy:e.tevy,contact:e.currentArchitectureContact,artProfile:e.artProfile,actualExplicitWebGL2MatureFortressCandidate:e.actualExplicitWebGL2MatureFortressCandidate,terrain:e.currentTerrainArt,actors:e.actors}}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  e=data['actual']['evidence'];row=next(x for x in e['tevy']['rendered'] if x['id']=='keep:0')
  assert row['actual_full_triangle_sat'] and not e['missing'] and not e['tevy']['held']
  if a.castle:
   assert e['actualExplicitWebGL2MatureFortressCandidate'] and row['actual_keep_court']['actual_original_warden_hall'] and row['triangles']==8824 and e['contact']['status']=='PRIVATE_ACTUAL_ARCHITECTURE_CONTACT'
  data['pass']=True
  print('CASTLE',row['triangles'],row['actual_current_occupied_cells'],flush=True)
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:data['diagnostic']=page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus?.read();return s?{started:s.started,fatal:s.fatal,errors:s.errors,events:s.events.slice(-16),native:s.native&&{tick:s.native.tick,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{backend:s.evidence.actual_backend,status:s.evidence.status,missing:s.evidence.missing}}:null}""");page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
if not data.get('pass'):raise SystemExit(1)
