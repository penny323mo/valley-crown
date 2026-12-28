#!/usr/bin/env python3
"""Fresh loopback origin, trusted taps, read-only native status. No injection."""
import argparse, threading,json,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
  page.goto(f'http://127.0.0.1:{srv.server_port}/compatibility.html',wait_until='domcontentloaded',timeout=60000)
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
  data['result']=result;print(json.dumps(result,ensure_ascii=False),flush=True)
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  # Observe actual trusted touch routing and the native response before asserting.
  def readback():
   return page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus?.read(),c=document.querySelector('canvas.vc-world');const snap=t=>t&&{sequence:t.sequence,tick:t.tick,seat:t.seat,input_allowed:t.input_allowed,view:t.view,selected:t.hud.selected,exclusions:t.hud.world_input_exclusions,actors:t.actors.filter(a=>a.seat===t.seat).map(a=>({id:a.id,kind:a.kind,world:a.world,cell:a.cell}))};return {native:snap(s.native),displayed:snap(s.displayed),evidence:{sequence:s.evidence?.sequence,status:s.evidence?.status,backend:s.evidence?.actual_backend},passive:s.passive.slice(-8),requests:s.requests.slice(-8),replies:s.replies.slice(-8),events:s.events.slice(-12),errors:s.errors,canvas:c?.getBoundingClientRect().toJSON()}}""")
  before=readback();data['before']=before
  selection=page.wait_for_function("""()=>{const st=window.ValleyCrownRenderStatus?.read(),s=st?.displayed,n=st?.native,c=document.querySelector('canvas.vc-world');if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2')return false;const v=s.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const rows=s.actors.map(a=>({id:a.id,kind:a.kind,mode:a.mode,seat:a.seat,point:project([a.world[0],a.world[1]+.52,a.world[2]])}));const candidates=rows.filter(a=>a.seat===s.seat&&a.kind==='bow'&&a.mode==='idle').map(a=>({...a,spacing:Math.min(...rows.filter(b=>b.id!==a.id).map(b=>Math.hypot(a.point[0]-b.point[0],a.point[1]-b.point[1])))})).filter(a=>{const [px,py]=a.point,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return px>=0&&py>=0&&document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)}).sort((a,b)=>b.spacing-a.spacing);return candidates[0]||false}""",timeout=45000).json_value()
  data['target']=selection;print('TARGET',selection,flush=True)
  page.touchscreen.tap(*selection['point'])
  data['immediate']=readback()
  print('IMMEDIATE',json.dumps({k:data['immediate'][k] for k in ('passive','requests','replies','errors')},ensure_ascii=False),flush=True)
  page.wait_for_timeout(4000)
  data['after']=readback()
  print('AFTER',json.dumps({k:data['after'][k] for k in ('passive','requests','replies','errors')},ensure_ascii=False),flush=True)
  page.screenshot(path=str(a.out/'actual-after-touch.png'),timeout=30000)
  assert selection['id'] in data['after']['native']['selected'],data['after']['native']['selected']
  data['selection']={'actor':selection['id'],'selected':data['after']['native']['selected'],'tick':data['after']['native']['tick']}
  # Context move: choose current empty ground well away from other visible actors,
  # stocks and facilities. The native model, not the UI, must report new coordinates.
  target=page.wait_for_function("""id=>{const st=window.ValleyCrownRenderStatus?.read(),s=st?.displayed,n=st?.native,c=document.querySelector('canvas.vc-world');if(!s?.active||!n?.input_allowed||!c||!s.hud.selected.includes(id))return false;const row=s.actors.find(a=>a.id===id),v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const occupied=[...s.actors,...s.stocks,...s.sites,...s.keeps,...s.flags].flatMap(q=>[q.cell,...(q.footprint??[]),...(q.cells??[])]).filter(a=>Array.isArray(a)&&a.length===2);for(const [dx,dz] of [[4,4],[4,-4],[-4,4],[-4,-4],[5,0],[0,5],[-5,0],[0,-5],[7,0],[0,7],[-7,0],[0,-7]]){const cell=[row.cell[0]+dx,row.cell[1]+dz],i=(cell[1]+t.radius)*t.width+cell[0]+t.radius;if(!t.current[i]||![1,2,3].includes(t.known[i])||occupied.some(a=>Math.hypot(a[0]-cell[0],a[1]-cell[1])<2))continue;const world=[row.world[0]+dx*t.cell_m,0,row.world[2]+dz*t.cell_m],pt=project(world),at=[x+(pt[0]-r.left)*w/r.width,y+(pt[1]-r.top)*h/r.height];if(document.elementFromPoint(...pt)!==c||[...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h))continue;return {cell,point:pt,world:row.world,tick:s.tick,priorRequest:st.latestRequest?.request_id??0}}return false}""",arg=selection['id'],timeout=40000).json_value()
  data['move_target']=target;print('MOVE TARGET',target,flush=True)
  page.touchscreen.tap(*target['point'])
  data['move_immediate']=readback()
  page.wait_for_timeout(7000)
  data['move_after']=readback()
  page.screenshot(path=str(a.out/'actual-after-move.png'),timeout=30000)
  after=data['move_after'];actor=next(q for q in after['native']['actors'] if q['id']==selection['id'])
  reply=next(q for q in after['replies'] if q['request_id']>target['priorRequest'] and q['accepted'])
  assert reply['reason']=='routed_native_input' and sum((actor['world'][i]-target['world'][i])**2 for i in [0,2])>=.16
  data['movement']={'actor':selection['id'],'from':target['world'],'to':actor['world'],'tick':after['native']['tick'],'reply':reply}
  data['pass']=True
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:data['diagnostic']=page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus?.read();return s?{started:s.started,fatal:s.fatal,errors:s.errors,events:s.events.slice(-16),native:s.native&&{tick:s.native.tick,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{backend:s.evidence.actual_backend,status:s.evidence.status,missing:s.evidence.missing}}:null}""");page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
if not data.get('pass'):raise SystemExit(1)
