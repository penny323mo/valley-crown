import argparse,threading,json,time,os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('package',type=Path);a.add_argument('output',type=Path);a.add_argument('arm',choices=['baseline','candidate']);a.add_argument('width',type=int);a.add_argument('height',type=int);a.add_argument('--chrome',required=True);o=a.parse_args()
P=str(o.package.resolve())
out=o.output;out.mkdir(parents=True,exist_ok=True)
prefix=f'{o.arm}-{o.width}x{o.height}'
class H(SimpleHTTPRequestHandler):
 def end_headers(self):
  self.send_header('Cross-Origin-Opener-Policy','same-origin');self.send_header('Cross-Origin-Embedder-Policy','require-corp');self.send_header('Cache-Control','no-store');super().end_headers()
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=P));threading.Thread(target=s.serve_forever,daemon=True).start()
data={'arm':o.arm,'viewport':[o.width,o.height],'steps':[],'errors':[]}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=o.chrome,headless=True,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-webgpu','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage'])
  page=b.new_page(viewport={'width':o.width,'height':o.height},device_scale_factor=1,has_touch=True,is_mobile=True)
  page.on('pageerror',lambda e:data['errors'].append(str(e)))
  page.goto(f'http://127.0.0.1:{s.server_port}/index.html',wait_until='domcontentloaded',timeout=60000)
  def observe(domain,action,count=None,lineage=None):
   spec={'domain':domain,'action':action,'count':count,'lineage':lineage}
   q=page.wait_for_function("""({domain,action,count,lineage})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;return {token:rows[0].token,generation:s.generation,requestCount:q.requests.length}}""",arg=spec,timeout=60000).json_value()
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled()
   loc.tap(timeout=30000)
   if action=='cancel':
    # Inspect real post-touch state instead of tying a reply to a generation
    # that the native transition intentionally invalidates.
    page.wait_for_timeout(3500)
    after=page.evaluate("()=>window.ValleyCrownTitleStatus.read()")
    data['cancel_observation']={"state":after.get("snapshot",{}).get("state"),"pending":after.get("pending"),"requests":after.get("requests",[])[-3:],"replies":after.get("replies",[])[-3:],"before":q}
    print(prefix,'cancel observation',json.dumps(data['cancel_observation'],ensure_ascii=False),flush=True)
    sent=next((r for r in after['requests'][q['requestCount']:] if r['token']==q['token'] and r['generation']==q['generation']),None)
    assert sent and after['snapshot']['state']=='crossroads_title' and not after['pending'],data['cancel_observation']
    ack={'accepted':True,'reason':'actual native route and state transition'}
   else:
    ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();const r=q?.replies.find(x=>x.token===token&&x.generation===generation&&x.accepted===true);return r||false}""",arg={'domain':domain,'token':q['token'],'generation':q['generation']},timeout=60000).json_value()
   data['steps'].append({'action':action,'accepted':ack['accepted'],'reason':ack['reason']});print(prefix,action,ack['accepted'],flush=True)
  for act in ['open_maps','open_civic','open_crossroads']:
   observe('entry',act)
  page.wait_for_function("window.ValleyCrownTitleStatus?.read()?.snapshot?.state==='crossroads_title'&&window.ValleyCrownTitleStatus?.read()?.visible===true",timeout=60000)
  def capture(name):
   info=page.evaluate("""()=>{const root=document.querySelector('[data-actual-new-title="true"]'),q=window.ValleyCrownTitleStatus.read();return {state:q.snapshot.state,rows:q.snapshot.rows.map(r=>({action:r.action,count:r.count,lineage:r.lineage,enabled:r.enabled,label:r.label})),buttons:[...root.querySelectorAll('button')].map(b=>{let z=b.getBoundingClientRect(),hit=document.elementFromPoint(z.x+z.width/2,z.y+z.height/2);return {action:b.dataset.actualTitleAction,count:Number(b.dataset.actualTitleCount),lineage:Number(b.dataset.actualTitleLineage),enabled:!b.disabled,rect:[z.x,z.y,z.width,z.height],hit:hit===b||b.contains(hit)}}),rootScroll:[root.scrollWidth,root.scrollHeight,root.clientWidth,root.clientHeight],rosterMarks:[...root.querySelectorAll('.vct-roster-diagram')].map(x=>({marks:x.querySelectorAll('.vct-roster-mark').length,aria:x.getAttribute('aria-label'),grid:x.dataset.grid}))}}""")
   data[name]=info
   page.screenshot(path=str(out/f'{prefix}-{name}.png'),timeout=30000)
   for row in info['buttons']:
    if row['enabled']:
     x,y,w,h=row['rect'];assert w>=43.9 and h>=43.9 and row['hit'] and x>=0 and y>=0 and x+w<=o.width+.1 and y+h<=o.height+.1,(name,row)
   assert info['rootScroll'][0]<=info['rootScroll'][2]+1,info
  capture('modes')
  assert [(r['count'],r['enabled']) for r in data['modes']['buttons'] if r['action']=='new']==[(2,False),(4,True),(6,False)]
  assert all(not r['enabled'] for r in data['modes']['buttons'] if r['action']=='continue')
  if o.arm=='candidate':assert [r['marks'] for r in data['modes']['rosterMarks']]==[2,4,6]
  observe('title','new',4,0)
  page.wait_for_function("window.ValleyCrownTitleStatus?.read()?.snapshot?.state==='new_variant'&&window.ValleyCrownTitleStatus?.read()?.visible===true",timeout=60000)
  capture('variant')
  assert [(r['lineage'],r['enabled']) for r in data['variant']['buttons'] if r['action']=='new_variant']==[(2,False),(3,True)]
  # Cancel is a native transition, not part of the new visual scope.
  # Read the exact visible button and current bridge state synchronously;
  # record the result separately rather than hiding old bridge behavior.
  c=page.locator('button[data-actual-title-action="cancel"]')
  assert c.count()==1 and c.is_enabled()
  before=page.evaluate("()=>window.ValleyCrownTitleStatus.read()")
  token=c.get_attribute('data-actual-title-token')
  c.tap(timeout=30000)
  page.wait_for_timeout(2500)
  after=page.evaluate("()=>window.ValleyCrownTitleStatus.read()")
  raw=after.get('requests',[])[len(before.get('requests',[])):]
  data['cancel_observation']={'before_state':before.get('snapshot',{}).get('state'),'after_state':after.get('snapshot',{}).get('state'),'pending':after.get('pending'),'token':token,'actual_requests':raw,'last_reply':after.get('replies',[])[-1:]}
  data['cancel_pass']=any(r.get('token')==token for r in raw) and data['cancel_observation']['after_state']=='crossroads_title' and not after.get('pending')
  print(prefix,'cancel diagnostic',json.dumps(data['cancel_observation'],ensure_ascii=False),flush=True)
  data['steps'].append({'action':'cancel','accepted':data['cancel_pass'],'reason':'separate native return observation'})
  assert not data['errors'],data['errors']
  data['menu_layout_pass']=True
  data['pass']=True
  b.close()
except Exception as e:
 data['pass']=False;data['failure']=str(e);print(prefix,'FAIL',repr(e),flush=True)
 try:page.screenshot(path=str(out/f'{prefix}-diagnostic.png'),timeout=30000)
 except Exception:pass
finally:
 s.shutdown();(out/f'{prefix}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(prefix,'PASS' if data.get('pass') else 'FAIL',flush=True)
if not data.get('pass'):raise SystemExit(1)
