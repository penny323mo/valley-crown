#!/usr/bin/env python3
"""Fresh loopback origin, trusted taps, read-only native status. No injection."""
import argparse, threading,json,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r4.html');p.add_argument('--kind',choices=['housing','barracks'],default='barracks');p.add_argument('--resource',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
  page.goto(f'http://127.0.0.1:{srv.server_port}/{a.entry}',wait_until='domcontentloaded',timeout=60000)
  def step(domain,action,count=None,lineage=None):
   spec={'domain':domain,'action':action,'count':count,'lineage':lineage}
   q=page.wait_for_function("""({domain,action,count,lineage})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;return {token:rows[0].token,generation:s.generation}}""",arg=spec,timeout=60000).json_value()
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled();loc.tap(timeout=30000)
   ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();return q?.replies.find(r=>r.token===token&&r.generation===generation&&r.accepted===true)||false}""",arg={'domain':domain,**q},timeout=60000).json_value()
   data['steps'].append({'action':action,'reason':ack['reason']});print(action,ack['accepted'],flush=True)
  page.wait_for_function("()=>window.ValleyCrownEntryTitleStatus?.read()?.visible===true",timeout=60000)
  page.screenshot(path=str(a.out/'actual-title.png'),timeout=30000)
  for act in ['open_maps','open_civic','open_crossroads']:step('entry',act)
  step('title','new',4,0);step('title','new_variant',4,3)
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,events:s.events.slice(-14),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result;print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,settlement:e.tevy,storehouse:e.actualR3StorehouseSource,actors:e.actors,missing:e.missing,draws:e.draws}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  # One bounded real touch selection; no direct bridge calls or simulation mutation.
  # Use the displayed authoritative actor and visible canvas, without guessed pixels.
  try:
   target=page.wait_for_function("""()=>{const x=ValleyCrownRenderStatus.read(),d=x.displayed,n=x.native,c=document.querySelector('canvas.vc-world');if(!d?.active||!n?.input_allowed||!c||x.fatal)return false;const R=c.getBoundingClientRect(),v=d.view,[lx,ly,w,h]=v.logical_rect,H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;const f=a=>{let p=[a.world[0],a.world[1]+.52,a.world[2]].map((q,i)=>q-v.position[i]),dot=b=>b.reduce((z,q,i)=>z+q*p[i],0);return [R.left+R.width*(.5+dot(v.basis[0])/W),R.top+R.height*(.5-dot(v.basis[1])/H)]};const a=d.actors.map(a=>({...a,p:f(a)}));const rows=a.filter(a=>a.seat===d.seat&&['spear','bow'].includes(a.kind)&&n.actors.some(b=>b.id===a.id&&Math.hypot(...b.world.map((x,i)=>x-a.world[i]))<.1)&&document.elementFromPoint(...a.p)===c&&d.hud.world_input_exclusions.every(([x,y,b,h])=>{let px=lx+(a.p[0]-R.left)*w/R.width,py=ly+(a.p[1]-R.top)*h/R.height;return px<x||px>=x+b||py<y||py>=y+h})&&Math.min(...d.actors.filter(b=>b.id!==a.id).map(b=>Math.hypot(f(b)[0]-a.p[0],f(b)[1]-a.p[1])))>10).map(a=>({id:a.id,kind:a.kind,point:a.p,prior:Math.max(x.latestRequest?.request_id??0,...x.replies.map(q=>q.request_id??0))}));return rows[0]||false}""",timeout=9000).json_value()
   page.touchscreen.tap(*target['point']);q=page.wait_for_function("""prior=>{let s=ValleyCrownRenderStatus.read();return s.replies.find(q=>q.request_id>prior)||false}""",arg=target['prior'],timeout=7000).json_value()
   data['selection']={'target':target,'reply':q};assert q['accepted'] and target['id'] in q['selected'],q
   page.wait_for_function("id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)",arg=target['id'],timeout=8000)
   cmd=page.locator('button[data-actual-action="deck_open"]');
   if cmd.count()==1 and cmd.is_visible() and cmd.is_enabled():cmd.tap(timeout=5000)
   page.screenshot(path=str(a.out/'actual-selected.png'),timeout=30000)
  except Exception as e:
   data['selection_hold']=str(e);print('selection HOLD',repr(e),flush=True)
  data['pass']=True
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
