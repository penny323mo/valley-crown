from pathlib import Path
import sys
base=Path(sys.argv[1])
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
src=base/'runtime'
p=src/'r58-four-hd-integrate.mjs'
fence=Path(sys.argv[3]) if len(sys.argv)>3 else Path('/tmp/vc-r64-prep/four-fence-handoff/r58-four-hd-integrate.mjs')
s=fence.read_text()
assert 'awaitActualFenceReady(deadline,attempt' in s and 'actualFenceRetirement:actualFence' in s, 'must preserve frozen R64 fence correction'
a=s.index('  scene=await createDynamicBattle('); b=s.index('  if(scene.backend',a)
factory=s[a:b].replace('  scene=await createDynamicBattle({canvas:view.canvas,',' return createDynamicBattle({canvas,',1)
assert 'barracksAudit' in factory
s=s[:a]+'''  if(prepared){scene=prepared.scene;startupStage({stage:"title_prewarm_reused",phase:"settled",ok:true,actualPreparedStages:prepared.stages});}
  else scene=await constructScene({canvas:view.canvas,catalog,assetBase:local(),local,barracksAudit,r58HDMode,startupStage});
'''+s[b:]
# Extract exactly matching verified construction options; no fake world inputs.
insert=s.index('function exactLiveEvidence')
s=s[:insert]+'''const preparedHandles=new WeakMap();
const validMode=m=>["full-2k","mobile-balanced-2k-diffuse"].includes(m);
function sourceBase(assetBase){
 const base=new URL(assetBase,location.href);
 if(base.origin!==location.origin||!base.pathname.endsWith('/'))throw Error('R64 same-origin immutable asset directory required');
 return base;
}
async function constructScene({canvas,catalog,local,barracksAudit,r58HDMode,startupStage}){
'''+factory+'''}
async function prepareInputs(local,signal){
 // All input jobs settle before cleanup, so an early failure cannot leak portraits.
 const rows=await Promise.allSettled([
   actualJSON(local(),pins.catalog,signal),
   actualJSON(local('barracks/'),pins.barracks,signal),
   actualJSON(local('barracks/'),pins.barracksAudit,signal),
   loadVerifiedCommandPortraits({assetBase:local('portraits/'),manifestPin:pins.portraits})
 ]);
 const failed=rows.find(row=>row.status==='rejected');
 if(failed||signal?.aborted){if(rows[3].status==='fulfilled')rows[3].value.dispose();throw failed?.reason??new DOMException('Preparation cancelled','AbortError');}
 return {catalog:rows[0].value,barracksAudit:rows[2].value,portraits:rows[3].value};
}
function loseOwnContext(canvas){try{canvas.getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext();}catch{}}
// Only creates an off-DOM renderer + actual immutable source resources. Never
// calls sync/render/frame/paid asset gates or mounts a battle command console.
export async function prewarmFourTitle({client,nativeCanvas,assetBase,r58HDMode,signal,onStage=()=>{}}){
 if(!validMode(r58HDMode)||!isSpacingRendererHostAdmitted(window)||client?.snapshot?.active!==false||client.snapshot.session!==0||document.hidden||!(nativeCanvas instanceof HTMLCanvasElement)||signal?.aborted)throw Error("R64 title opt-in admission failed");
 const base=sourceBase(assetBase),local=(p='')=>new URL(p,base).href;
 const canvas=document.createElement('canvas');canvas.width=1;canvas.height=1;
 let inputs=null,scene=null;const stages=[];
 function stage(row){stages.push(row);if(!signal?.aborted)onStage(row);}
 try{
  stage({stage:"catalog_and_portraits",phase:"started"});
  inputs=await prepareInputs(local,signal);
  stage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  if(signal?.aborted)throw new DOMException('Preparation cancelled','AbortError');
  scene=await constructScene({canvas,catalog:inputs.catalog,local,barracksAudit:inputs.barracksAudit,r58HDMode,startupStage:stage});
  if(signal?.aborted||document.hidden||!isSpacingRendererHostAdmitted(window))throw Error('R64 title preparation cancelled or host changed');
  if(scene.backend!=='webgl2'||scene.deviceHealth().lost||scene.deviceHealth().uncaptured.length)throw Error('R64 prewarm renderer health HOLD');
  const handle=Object.freeze({dispose(){const p=preparedHandles.get(handle);if(!p)return;preparedHandles.delete(handle);try{p.scene.dispose();}finally{try{p.portraits.dispose();}finally{loseOwnContext(p.canvas);}}}});
  preparedHandles.set(handle,{client,nativeCanvas,base:base.href,mode:r58HDMode,scene,canvas,portraits:inputs.portraits,stages:stages.slice()});
  return handle;
 }catch(error){try{scene?.dispose();}finally{try{inputs?.portraits?.dispose();}finally{loseOwnContext(canvas);}}throw error;}
}
'''+s[insert:]
s=s.replace('async function actualJSON(base,pin){','async function actualJSON(base,pin,signal){').replace("fetch(url,{cache:'no-store',redirect:'error'})","fetch(url,{cache:'no-store',redirect:'error',signal})")
s=s.replace('r58HDMode,onEvidence=','r58HDMode,preparedTitle=null,onEvidence=',1)
pos=s.index(' const rootLayer=layer')
s=s[:pos]+''' const prepared=preparedTitle?preparedHandles.get(preparedTitle):null;
 if(preparedTitle&&(!prepared||prepared.client!==client||prepared.nativeCanvas!==nativeCanvas||prepared.base!==base.href||prepared.mode!==r58HDMode))throw Error('R64 single-use prepared source mismatch');
'''+s[pos:]
# Transfer ownership after layer created; immediate dispose ownership via close().
s=s.replace(' let scene=null,view=null,portraits=null,closed=false',' let scene=prepared?.scene??null,view=null,portraits=prepared?.portraits??null,closed=false')
s=s.replace(' const session=client.snapshot.session;',' if(preparedTitle)preparedHandles.delete(preparedTitle);\n const session=client.snapshot.session;',1)
a=s.index('  startupStage({stage:"catalog_and_portraits"',s.index('export async function openSpacingThreeGame'))
b=s.index('  if(!isAdmittedSpacingFrame(client.snapshot)',a)
s=s[:a]+'''  let catalog,barracksAudit;
  if(!prepared){
   startupStage({stage:"catalog_and_portraits",phase:"started"});
   const inputs=await prepareInputs(local);
   ({catalog,barracksAudit,portraits}=inputs);
   startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  }
'''+s[b:]
s=s.replace('mountBattleConsole({parent:root,client,verifiedPortraits:','mountBattleConsole({parent:root,client,...(prepared?{canvas:prepared.canvas}:{}),verifiedPortraits:',1)
s=s.replace('finally{root.remove();}}}', 'finally{if(prepared)loseOwnContext(prepared.canvas);root.remove();}}}',1)
(out/p.name).write_text(s)
p=src/'boot-verified-r56-four.mjs'
s=p.read_text()
s=s.replace('async function exactFetch(name,row){','async function exactFetch(name,row,signal){').replace("credentials:'same-origin',redirect:'error'}","credentials:'same-origin',redirect:'error',signal}")
s=s.replace("entryNote=document.getElementById('r56-three-note'),nativeCanvas", "entryNote=document.getElementById('r56-three-note'),cancelEntry=document.getElementById('r64-cancel-prewarm'),nativeCanvas")
s=s.replace('const events=[],replies=[];', '''const events=[],replies=[];
let warm=null,manifest=null;
const WARM_TTL_MS=300000;
const title=()=>booted&&client?.snapshot?.active===false&&client.snapshot.session===0&&isSpacingRendererHostAdmitted(window);
const current=()=>booted&&client?.isFresh?.()&&isAdmittedSpacingFrame(client.snapshot)&&client.snapshot.input_allowed===true&&!client.snapshot.paused;
function cancelWarm(why){
 if(!warm)return;
 const w=warm;clearTimeout(w.timer);warm=null;w.controller.abort();w.handle?.dispose();
 state='native-prewarm-cancelled';reason=String(why);
 reflect();
}
async function beginWarm(e,m,mode){
 if(!e.isTrusted||attempted||!title()||document.hidden||!Object.hasOwn(m.hdModes,mode))return;
 attempted=true;state='title-prewarming';reason='';
 const w={mode,controller:new AbortController(),handle:null,module:null,started:performance.now(),timer:0,stage:''};
 warm=w;reflect();
 try{
  w.timer=setTimeout(()=>cancelWarm('Preparation expired'),WARM_TTL_MS);
  await exactFetch('runtime/r58-four-hd-integrate.mjs',m.finalRendererFiles['runtime/r58-four-hd-integrate.mjs'],w.controller.signal);
  w.module=await import('./r58-four-hd-integrate.mjs');
  if(warm!==w||!title()||document.hidden)throw Error('R64 title changed before preparation began');
  w.handle=await w.module.prewarmFourTitle({client,nativeCanvas,assetBase:local('assets/assembled-catalog.json').href.replace(/assembled-catalog\\.json$/,''),r58HDMode:mode,signal:w.controller.signal,onStage:v=>{if(warm!==w)return;bounded(events,{kind:'actual-r64-title-prewarm-stage',...v,actualBattleRendered:false});w.stage=v.stage;reflect();}});
  if(warm!==w||document.hidden){w.handle.dispose();return;}
  state='title-prewarm-ready';reflect();maybeHandoff(m);
 }catch(error){if(warm===w){cancelWarm(error);console.error(error);}}
}
function maybeHandoff(m){
 // No automated native New, no native command issued. Only observe the user's
 // actual new active session and consume the single resource handle once.
 if(!warm?.handle||!current()||document.hidden||state!=='title-prewarm-ready')return;
 const w=warm;warm=null;clearTimeout(w.timer);state='opening-three';reflect();
 openThree(null,m,w.mode,w);
}
''')
s=s.replace(" const ready=booted&&client?.isFresh?.()&&isAdmittedSpacingFrame(client?.snapshot)&&client.snapshot.input_allowed===true&&!client.snapshot.paused;", " const ready=title()||current();")
s=s.replace(" entry.disabled=entry.hidden;balancedEntry.hidden=entry.hidden;balancedEntry.disabled=entry.disabled;",''' entry.disabled=entry.hidden;balancedEntry.hidden=entry.hidden;balancedEntry.disabled=entry.disabled;
 entry.textContent=title()?'預載高清 3D · 完整 2K':'試用 3D 戰場 · 完整 2K';
 balancedEntry.textContent=title()?'預載高清 3D · 2K 色圖／1K 細節':'省資源 · 2K 色圖／1K 細節';
 cancelEntry.hidden=!warm;cancelEntry.disabled=!warm;''')
s=s.replace("entryNote.textContent=state==='opening-three'?", "entryNote.textContent=state==='title-prewarming'?'高清素材準備中 · '+(warm?.stage?({'catalog_and_portraits':'驗證圖像','renderer_initialize':'準備渲染器','source_roles':'人物素材','settlement_pilot':'建築素材','native_terrain_pbr_pilot':'地形素材'}[warm.stage]??'載入實際來源'):'開始驗證')+' · 可如常開始原生戰局':state==='title-prewarm-ready'?'高清素材已準備 · 請於原生選單開始新戰局':state==='native-prewarm-cancelled'?'已取消高清素材準備 · 原生遊戲不受影響':state==='opening-three'?")
s=s.replace('async function openThree(e,m,mode){\n if(!e.isTrusted||attempted||!booted||document.hidden||!client.isFresh()||!isAdmittedSpacingFrame(client.snapshot))return;', '''async function openThree(e,m,mode,prepared=null){
 if(!prepared&&e?.isTrusted&&title())return beginWarm(e,m,mode);
 if((!prepared&&(!e?.isTrusted||attempted))||!current()||document.hidden){if(prepared){prepared.handle?.dispose();closeOverlay('R64 actual native packet lost before handoff');}return;}''')
s=s.replace("  await exactFetch('runtime/r58-four-hd-integrate.mjs',m.finalRendererFiles['runtime/r58-four-hd-integrate.mjs']);\n  const module=await import('./r58-four-hd-integrate.mjs');", "  if(!prepared)await exactFetch('runtime/r58-four-hd-integrate.mjs',m.finalRendererFiles['runtime/r58-four-hd-integrate.mjs']);\n  const module=prepared?.module??await import('./r58-four-hd-integrate.mjs');")
s=s.replace('client,nativeCanvas,r58HDMode:mode,assetBase:', 'client,nativeCanvas,r58HDMode:mode,preparedTitle:prepared?.handle??null,assetBase:')
s=s.replace(' }catch(error){closeOverlay(String(error));console.error(error);}', ' }catch(error){prepared?.handle?.dispose();closeOverlay(String(error));console.error(error);}')
s=s.replace('onSnapshot:s=>{latest=s;reflect();}', 'onSnapshot:s=>{latest=s;reflect();if(manifest)maybeHandoff(manifest);}')
s=s.replace("onHold:why=>{if(attempted)closeOverlay(why);", "onHold:why=>{if(warm)cancelWarm(why);else if(attempted)closeOverlay(why);")
s=s.replace("  entry.addEventListener('click',e=>openThree", "  manifest=m;cancelEntry.addEventListener('click',e=>{if(e.isTrusted)cancelWarm('User cancelled')});document.addEventListener('visibilitychange',()=>{if(document.hidden&&warm)cancelWarm('Document hidden')});window.addEventListener('pagehide',()=>{if(warm)cancelWarm('Page exit')},{once:true});\n  entry.addEventListener('click',e=>openThree")
(out/p.name).write_text(s)
p=base/'frontier-four-r61-HD-handoff-private.html'
s=p.read_text().replace('<div id="r56-three-note"', '<button id="r64-cancel-prewarm" type="button" hidden disabled>取消預載</button>\n<div id="r56-three-note"')
s=s.replace('#r56-three-toggle,#r59-balanced-toggle,#r56-three-note','#r56-three-toggle,#r59-balanced-toggle,#r56-three-note,#r64-cancel-prewarm')
s=s.replace('#r56-three-toggle[hidden],','#r64-cancel-prewarm{top:max(64px,calc(env(safe-area-inset-top) + 52px));min-height:44px;touch-action:manipulation} #r64-cancel-prewarm[hidden],#r56-three-toggle[hidden],')
(out.parent/p.name).write_text(s)
