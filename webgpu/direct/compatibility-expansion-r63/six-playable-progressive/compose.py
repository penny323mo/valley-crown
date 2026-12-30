#!/usr/bin/env python3
"""Additive transform of exact private R57 source; never writes source tree."""
from pathlib import Path
import argparse,hashlib
p=argparse.ArgumentParser();p.add_argument('stage',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
src=a.stage/'runtime';dest=a.output
assert src.resolve()!=dest.resolve()
dest.mkdir(parents=True,exist_ok=True)
def replace(t,x,y):
 assert t.count(x)==1,(x[:100],t.count(x))
 return t.replace(x,y)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
scene=src/'compatibility-parallel-scene-r57-corrected-visual.mjs'
host=src/'compatibility-parallel-host-r57-corrected-visual.mjs'
assert digest(scene)=='ea2e8bf727cbce9ca2033625a8c3c0c3861e3a3e763cd9d04891791ba86796eb'
assert digest(host)=='b29270b4b5ff47eed6cbf6adf3c4bab50b950be393d1723f06f19a9ef02d4774'
assert digest(a.stage/'parallel-corrected-visual-stage-receipt-r57.json')=='2d9f43a2bfe246ce9941d5b0c20b205cd0535bb20ff47e0c9b89bfbb2cac27d2'
t=scene.read_text()
t=replace(t,"const CATALOG=", "import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';\nconst CATALOG=")
t=replace(t,"inputProjection=Object.freeze({actualFrame:true,session:q.session", "const scope=currentProgressiveScope(q);progressive.commit(scope);\n  canvas.style.visibility=scope.complete?'visible':'hidden';\n  inputProjection=Object.freeze({actualFrame:true,interactiveScope:scope.complete,session:q.session")
t=replace(t,"q.rendered.map(row=>Object.freeze({id:row.id}))","scope.input")
t=replace(t,"missingCount:q.missing.length,drawBeganAt","missingCount:q.missing.length,progressive:progressive.read(),drawBeganAt")
t=replace(t,"function clearNodes(){","const progressive=createProgressiveAdmission(pool);\n function clearNodes(){")
t=replace(t,"function resetWorld(){","function resetWorld(){progressive.reset();")
t=replace(t,"const p=pool.request(k,load)","const p=progressive.baseline(k,load)")
for key in ['actor:stone-helm-r47','settlement:keep-court-r48','settlement:warden-hall-r53','settlement:mature-dormer-house-r55','stock:woodland-hq-r55','stock:ore-outcrop-r46']:
 t=replace(t,"pool.request('"+key+"'","progressive.optional('"+key+"'")
# Don't expose before the exact synchronous pump commits the current frame.
t=replace(t,"  canvas.style.visibility='visible';\n  receipt=", "  receipt=")
t=replace(t,"stockFitCache:stockFitCache.read()","stockFitCache:stockFitCache.read(),progressive:progressive.read()")
# If projection commit itself fails, immediately relinquish visual/input surface.
t=replace(t,"catch(e){inputProjection=Object.freeze({actualFrame:false,error:String(e),invalidated:'projection-commit-fault'});}","catch(e){progressive.reset();canvas.style.visibility='hidden';inputProjection=Object.freeze({actualFrame:false,error:String(e),invalidated:'projection-commit-fault'});}")
(dest/'compatibility-parallel-scene-r63-progressive.mjs').write_text(t)
h=host.read_text()
h=replace(h,"./compatibility-parallel-scene-r57-corrected-visual.mjs","./compatibility-parallel-scene-r63-progressive.mjs")
h=replace(h,"if(hud){try{const h=interaction.hudState();if(attempt?.shown&&!attempt.fault&&last?.active)", "const projected=attempt?.shown&&!attempt.fault?readProjection(attempt):null;\n  const shown=projected?.interactiveScope===true&&attempt?.canvas.style.visibility==='visible'&&i.available;\n  if(attempt?.canvas&&!shown)attempt.canvas.style.visibility='hidden';\n  if(inputToggle){inputToggle.hidden=!shown;inputToggle.style.pointerEvents=shown?'auto':'none';}\n  if(inputNote)inputNote.hidden=!shown;\n  if(hud){try{const h=interaction.hudState();if(shown&&last?.active)")
# Keep HUD cache across transient exact-packet invalidation. Hidden visibility
# blocks the subtree without discarding local deck page and source portraits.
h=replace(h,"if(shown&&last?.active)hud.update(last,inputSurface,h,h.lastReply);else if(!hud.element.hidden)hud.clear();","if(shown&&last?.active){hud.element.style.visibility='visible';hud.update(last,inputSurface,h,h.lastReply);}else{hud.element.style.visibility='hidden';if(!attempt&&!hud.element.hidden)hud.clear();}")
h=replace(h,"status.textContent=r?.actualFrame?'六人戰場 · 同步預覽':'載入已核實美術…';","status.textContent=r?.interactiveScope&&a.canvas.style.visibility==='visible'?(r.progressive?.optionalPending?'六人戰場 · 高畫質載入中':'六人戰場 · 已載入來源'):'原生戰局可操作 · 3D 美術準備中';")
h=replace(h,"status.textContent='載入已核實美術…';","status.textContent='原生戰局可操作 · 3D 美術準備中';")
h=replace(h,"visibility:'hidden'});","visibility:'hidden',pointerEvents:'auto'});")
h=replace(h,"background:'#17201b',overflow:'hidden',touchAction:'none'","background:'transparent',overflow:'hidden',pointerEvents:'none'")
h=replace(h,"touchAction:'manipulation',zIndex:'4'});close","touchAction:'manipulation',pointerEvents:'auto',zIndex:'4'});close")
h=replace(h,"inputToggle.disabled=true;","inputToggle.disabled=true;inputToggle.hidden=true;")
h=replace(h,"previewOpen:!!a?.shown,","progressiveNativeFirst:true,actualThreeInteractiveScope:!!(a?.shown&&!a.fault&&readProjection(a)?.interactiveScope&&a.canvas.style.visibility==='visible'),nativeCanvasRetained:true,nativeFallbackActive:!a?.canvas||a.canvas.style.visibility!=='visible',previewOpen:!!a?.shown,")
# Canvas must consume gestures itself, not native overlay parent.
h=replace(h,"visibility:'hidden',pointerEvents:'auto'","visibility:'hidden',pointerEvents:'auto',touchAction:'none'")
(dest/'compatibility-parallel-host-r63-progressive.mjs').write_text(h)
(dest/'parallel-progressive-r63.mjs').write_bytes(Path(__file__).with_name('parallel-progressive-r63.mjs').read_bytes())
print('source pins',digest(scene),digest(host),'output',dest)
boot=src/'boot_verified_parallel_r57_corrected_visual.mjs'
route=a.stage/'frontier-six-r57-parallel-corrected-visual-pilot.html'
assert digest(boot)=='ae1764a68837dbffd098202604474973ef91cae750043d02350036ab1f8ee571'
assert digest(route)=='84e017c5a9adce12e242af55d35def13fc5066bdc6a36ed9dc2a83b70ec5baf9'
(dest/'boot_verified_parallel_r63_progressive.mjs').write_text(replace(boot.read_text(),'compatibility-parallel-host-r57-corrected-visual.mjs','compatibility-parallel-host-r63-progressive.mjs'))
(dest.parent/'frontier-six-r63-parallel-progressive-pilot.html').write_text(replace(route.read_text(),'boot_verified_parallel_r57_corrected_visual.mjs','boot_verified_parallel_r63_progressive.mjs'))
