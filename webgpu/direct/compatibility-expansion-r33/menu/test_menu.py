"""Detached responsive DOM fixture: exact production title factory + synthetic bridge snapshots only."""
import argparse, json, re, tempfile, os, pathlib
from playwright.sync_api import sync_playwright
from apply import transform_launch, transform_html
args=argparse.ArgumentParser();args.add_argument('--package',default='/tmp/vc-r32-candidate/package');args.add_argument('--chromium',default='/tmp/chromium');args.add_argument('--result',default=str(pathlib.Path(__file__).parent/'test-result.json'));a=args.parse_args()
p=pathlib.Path(a.package).resolve(); source=pathlib.Path(__file__).parent; tmpdir=tempfile.TemporaryDirectory(prefix='vc-r33-menu-fixture-');out=pathlib.Path(tmpdir.name)
old=(p/'vc-compat-expansion-r32-launch.js').read_text()
new=transform_launch(old)
tmp=out/'fixture-check.js';tmp.write_text(new)
import subprocess
subprocess.run(['node','--check',str(tmp)],check=True)
tmp.unlink()
original_html=(p/'compatibility-expansion-r32.html').read_text()
transformed_html=transform_html(original_html)
styles=re.findall(r'<link rel="stylesheet" href="([^"]+)">',original_html)
styles=[(p/s).as_uri() for s in styles]
mural_css=(source/'royal-cinematic-entry-r33.css').read_text().replace('url("vc-loading-keyart-5749d0bb507d.webp")','url("'+(p/'runtime/vc-loading-keyart-5749d0bb507d.webp').as_uri()+'")').replace('url(vc-loading-keyart-5749d0bb507d.webp)','url("'+(p/'runtime/vc-loading-keyart-5749d0bb507d.webp').as_uri()+'")')
fixture_js="""
window.ValleyCrownNewEngineSaveNamespace='vc-three-v1';
window.clicks=0;window.routes=[];function r29MenuChanged(){}
function r29MountReleasePanel(main){const footer=document.createElement('footer');footer.className='vc-r29-release';
 footer.innerHTML='<span class="vc-r29-build">試玩版本 R33</span><span class="vc-r29-release-message"></span><button hidden>檢查更新</button><button hidden>更新</button><button class="vc-r29-restart">重新載入主選單</button>';main.append(footer);}
const bridge=makeStaticEntryTitle({enabled:true,saveNamespace:'vc-three-v1',expectedBackend:'webgl2',allowLegacy:false,quickStart:e=>{if(e.isTrusted)window.clicks++;}});
window.ValleyCrownEntryTitleBridge.attach(x=>window.routes.push(JSON.parse(x)),'entry:fixture');
function feed(state,seq,enabled=true){
 const r=state==='primary'?{name:'TitleCompactV5',action:'open_maps',label:'戰局選單',token:'entry_button:1',enabled,rect:[0,0,48,48]}:{name:'CompactV5CivicProduct',action:'open_civic',label:'城區攻防',token:'entry_button:2',enabled,rect:[0,0,48,48]};
 const s={schema:'vc-crossroads-entry-title/1',lease:'entry:fixture',generation:seq,sequence:seq,active:true,state,labels:{},rows:[r]};
 window.ValleyCrownEntryTitleBridge.receive(JSON.stringify({schema:s.schema,type:'snapshot',lease:s.lease,snapshot:s}),s.lease);
}
feed('primary',1);
"""
def fixture(src,after):
  entry=src[src.index('const makeStaticEntryTitle='):src.index('const makeStaticCrossroadsTitle=')]
  links=''.join(f'<link href="{s}" rel="stylesheet">' for s in styles)
  css=f'<style>{mural_css}</style>' if after else ''
  fp=out/('fixture-after.html' if after else 'fixture-before.html')
  fp.write_text(f'<!doctype html><html lang="zh-Hant"><head><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">{links}{css}</head><body style="margin:0"><script>{entry}{fixture_js}</script></body></html>')
  return fp
before=fixture(old,False);after=fixture(new,True)
cases=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=a.chromium,headless=True,args=['--no-sandbox','--disable-gpu','--allow-file-access-from-files'],env={**os.environ,'XDG_CONFIG_HOME':'/tmp/vc-r33-menu-chrome','XDG_CACHE_HOME':'/tmp/vc-r33-menu-chrome-cache'})
 for w,h in [(844,390),(667,375),(568,320),(390,844),(430,932),(768,1024),(1366,768)]:
  page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=True,is_mobile=True)
  page.goto(after.as_uri(),wait_until='load')
  page.locator('[data-vc-r28-start=timber4]').wait_for()
  report=page.evaluate("""()=>{let r=document.querySelector('[data-vc-r33-state="primary"]'),b=r.querySelector('[data-vc-r28-start]'),s=r.querySelector('[data-actual-entry-action="open_maps"]'),u=r.querySelector('.vc-r29-restart'),rect=e=>{let q=e.getBoundingClientRect();return {x:q.x,y:q.y,w:q.width,h:q.height,hit: e.contains(document.elementFromPoint(q.x+q.width/2,q.y+q.height/2))}};return {rootHeight:r.clientHeight,scroll:r.scrollHeight,rootWidth:r.clientWidth,scrollW:r.scrollWidth,background:getComputedStyle(r).backgroundImage.includes('vc-loading-keyart'),primary:rect(b),secondary:rect(s),release:rect(u),title:rect(r.querySelector('h1'))}}""")
  assert report['background'] and report['scrollW']==report['rootWidth'],report
  for field in ('primary','secondary'):
   q=report[field];assert q['h']>=44 and q['w']>=44 and q['hit'] and q['x']>=0 and q['y']>=0 and q['x']+q['w']<=w+1 and q['y']+q['h']<=h+1,(w,h,field,report)
  page.locator('[data-vc-r28-start]').tap()
  assert page.evaluate('window.clicks')==1
  page.evaluate("feed('primary',2,false)")
  assert page.locator('[data-vc-r28-start]').is_disabled()
  page.evaluate("feed('map_selector',3,true)")
  assert page.locator('[data-vc-r33-state=map_selector]').is_visible()
  assert page.locator('[data-vc-r28-start]').count()==0
  page.locator('[data-actual-entry-action=open_civic]').tap()
  assert page.evaluate('window.routes[0].token')=='entry_button:2'
  cases.append({'viewport':[w,h],'layout':report,'trusted_click':True,'disabled_exact_row':True,'secondary_native_token':True})
  page.close()
 b.close()
print(json.dumps({'scope':'detached exact title factory, synthetic bridge snapshots; not gameplay or device acceptance','cases':cases},indent=2))
pathlib.Path(a.result).write_text(json.dumps({'scope':'detached exact title factory, synthetic bridge snapshots; not gameplay or device acceptance','cases':cases},indent=2)+'\n')
