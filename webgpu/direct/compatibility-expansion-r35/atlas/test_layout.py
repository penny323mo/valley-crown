"""Detached Chromium DOM fixture: synthetic topology, not actual gameplay proof."""
import json, sys, pathlib, tempfile, shutil
from apply import overlay
from playwright.sync_api import sync_playwright
source=pathlib.Path(sys.argv[1]).absolute()
# Derive the exact additive R35 module from R34 package, or use assembled
# R35 if already present. All dependencies link read-only in this temporary fixture.
temp=tempfile.TemporaryDirectory(prefix='vc-atlas-r35-fixture-')
base=pathlib.Path(temp.name)
(base/'runtime').mkdir()
for module in (source/'runtime').glob('*.mjs'):
    (base/'runtime'/module.name).symlink_to(module)
target='runtime/compatibility-strategic-atlas-r35.mjs'
if not (base/target).exists():
    (base/target).write_bytes(overlay(source)[target])
shutil.copyfile(pathlib.Path(__file__).with_name('fixture.html'),base/'fixture.html')
data=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--allow-file-access-from-files','--disable-dev-shm-usage'])
 for w,h in [(844,390),(390,844),(568,320),(320,568),(740,260)]:
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,is_mobile=True,has_touch=True)
  errs=[];page.on('pageerror',lambda err: errs.append(str(err)))
  page.goto((base/'fixture.html').as_uri(),timeout=15000)
  page.wait_for_function("!!window.mock")
  def center(selector):
   return page.evaluate("""sel=>{let n=document.querySelector(sel),r=n.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,e=document.elementFromPoint(x,y);return {x,y,w:r.width,h:r.height,visible:!!e&&n.contains(e),scroll: n.parentElement.scrollTop}}""",selector)
  launch=center('.vc-atlas-launch');assert launch['visible'];page.touchscreen.tap(launch['x'],launch['y'])
  selector='[data-atlas-filter="scout"]'
  scout=center(selector);assert scout['visible'] and scout['h']>=44 and scout['scroll']==0, (w,h,scout)
  page.evaluate('mock.fresh();mock.fresh();')
  before=int(page.locator('.vc-strategic-atlas').get_attribute('data-atlas-scout-samples'));assert before==0
  page.touchscreen.tap(scout['x'],scout['y']);page.wait_for_function("document.querySelector('[data-atlas-filter=scout]').getAttribute('aria-pressed')==='true'")
  page.evaluate('mock.fresh();mock.fresh()')
  row=center('.vc-r16-survey-row:not([hidden])');assert row['visible'] and row['h']>=44 and row['scroll']==0,(w,h,row)
  count=int(page.locator('.vc-strategic-atlas').get_attribute('data-atlas-scout-samples'))
  maxms=float(page.locator('.vc-strategic-atlas').get_attribute('data-atlas-scout-ms-max'))
  assert count>=3 and count<=5
  target=page.locator('.vc-r16-survey-row:not([hidden])').first
  targetId=target.get_attribute('data-atlas-target-id');targetCell=json.loads(target.get_attribute('data-atlas-target-cell'))
  assert targetId and target.get_attribute('data-atlas-target-kind')=='scout'
  page.touchscreen.tap(row['x'],row['y'])
  page.wait_for_function('mock.requests.length===1')
  result=page.evaluate('({requests:mock.requests,events:mock.events})')
  assert result['events'][0]['source']=='survey-scout-'+targetId and result['events'][0]['cell']==targetCell and result['requests'][0]['n']==1
  assert page.locator('[data-atlas-target-id]').count()==0
  assert not errs,errs
  data.append({'viewport':[w,h],'scout':scout,'first_row':row,'inactive_scans':before,'active_samples':count,'max_frontier_ms':maxms,'mock_camera_only':True,'exact_target_readback':True,'hidden_attrs_cleared':True})
  page.close()
 browser.close()
print(json.dumps({'scope':'detached DOM mock with trusted Chromium taps and synthetic topology, no actual browser game/native request; 5 mobile geometries','results':data},ensure_ascii=False,indent=2))
