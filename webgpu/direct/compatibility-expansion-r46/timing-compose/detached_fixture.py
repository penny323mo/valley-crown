#!/usr/bin/env python3
"""Detached exact source/route pins and synthetic interval gates, no server/browser."""
import hashlib,json,copy,re,tempfile
from pathlib import Path
import ast
from overlay_verify import verify_overlay, OverlayHandler, ALLOWED
from reduce_profile import reduce
root=Path(__file__).resolve().parent
base=Path('/tmp/vc-r45-six-preview');stage=Path('/tmp/r45-six-stage-vc-r45-six-preview.json')
overlay=root/'overlay'
checks=[]
def ck(value,name):
    if not value:raise AssertionError(name)
    checks.append(name)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
contract=verify_overlay(base,overlay,root/'overlay-receipt.json',stage)
ck(contract['keep_source_contract']['triangles']==8570 and contract['keep_source_contract']['source_material_rows'] and contract['private'] is True,'exact scoped package + R45 rich keep + PCK/WASM pinned')
# New handler paths checked directly, no network or server startup.
handler=OverlayHandler.__new__(OverlayHandler);handler.base=base;handler.overlay=overlay;handler.pins=ALLOWED;handler.directory=str(base)
ck(all(Path(handler.translate_path('/'+p+'?example=1'))==overlay/p for p in ALLOWED),'six exact paths route to overlay')
for p in ('frontier-six-r45.html','frontier-six-r39.pck','frontier-six-r39.wasm','frontier-six-r39.js','runtime/compatibility-six-scene-r45.mjs','assets/strongholds/stone-keep-compound.glb'):
    ck(Path(handler.translate_path('/'+p))==base/p,'inherited path unchanged '+p)
ck(Path(handler.translate_path('/runtime/compatibility-six-other.mjs'))==base/'runtime/compatibility-six-other.mjs','non-allowlisted path never overlay')
# Exact import/config anchors: only modified engine JS filename, not the executable.
orig=(base/'frontier-six-r45.html').read_text();new=(overlay/'frontier-six-r46-profile.html').read_text()
ck(re.search(r'const GODOT_CONFIG = (.*?);',orig).group(1)==re.search(r'const GODOT_CONFIG = (.*?);',new).group(1),'native executable/config unchanged')
ck('frontier-six-r46-profile-engine.js' in new and 'installTimingProfile();installSixHost();' in new,'profile route explicit opt-in only')
old_engine=(base/'frontier-six-r39.js').read_text();new_engine=(overlay/'frontier-six-r46-profile-engine.js').read_text()
ck('MainLoop.runIter(iterFunc);if(!checkIsRunning())return;MainLoop.scheduler()' in new_engine,'native scheduling unchanged')
ck(old_engine.count('_godot_js_eval')==new_engine.count('_godot_js_eval'),'existing bridge native eval glue preserved')
scene=(overlay/'runtime/compatibility-six-scene-r46-profile.mjs').read_text()
ck('actualR45SixKeepCourt' in scene and 'courtAdmission.read()' in scene and 'nativeMutation:false' in scene,'retained R45 rich render marker/fit')
# Refuse wrong receipt and overlapping stage before writes; no base changes.
with tempfile.TemporaryDirectory(prefix='vc-r46-static-') as td:
    wrong=Path(td)/'wrong.json';wrong.write_text('{}')
    try:verify_overlay(base,overlay,wrong,stage)
    except ValueError:ck(True,'wrong receipt denied')
    else:ck(False,'wrong receipt must be denied')
    try:verify_overlay(base,base,root/'overlay-receipt.json',stage)
    except ValueError:ck(True,'overlapping base/overlay denied')
    else:ck(False,'overlapping base/overlay must be denied')
# Generated harness remains single planned release; no extra touch command.
runner=(root/'smoke_profile.py').read_text();ast.parse(runner)
ck(runner.count("session.send('Input.synthesizePinchGesture',params)")==1 and 'toggleLive(' not in runner,'one trusted pinch endpoint, no live toggle')
ck('durationMs:4000,userTiming:false' in runner and runner.count('.arm({durationMs:4000,userTiming:false})')==1,'one bounded diagnostic arm')
ck("collect_profile(page);persist()" in runner and 'timing_profile_same_page_time_origin_ms' in runner,'same-page bounded telemetry readback')
ck('frontier-six-r46-profile.html' in runner and 'page.goto(f"{origin}/frontier-six-r45.html"' not in runner,'diagnostic runner uses only private new route')
# Reducer fixture: same-page exact stamp s2/t3, source draw is 105ms, commit 145ms.
stamp={'session':1,'sequence':2,'tick':3}
def row(label,a,b,s=None,c=None):return {'label':label,'startMs':a,'endMs':b,'stamp':s,'consumedStamp':c}
rows=[row('native.iter',10,100),row('native.wasm-callback',12,98),row('host.receive',20,38,stamp),row('pump.queued',35,103,stamp,stamp),row('pump.run',103.1,150,stamp),row('pump.phase-draw',104,106,stamp),row('pump.draw',106,143,stamp),row('scene.render-submit',130,135,stamp),row('pump.phase-presented',143,149,stamp)]
receipt={'timing_profile_same_page_time_origin_ms':1234.0,'timing_profile':{'schema':'vc-r46-timing-profile/1','used':True,'clockTimeOriginMs':1234.0,'rows':rows},'interaction_result':{'exact_native_camera_ack':True,'request':{**stamp,'packetReceivedAt':26,'drawBeganAt':105,'drawCommittedAt':145}}}
r=reduce(receipt)
ck(r['status']=='joined-native-envelope' and r['intervals_ms']['native_callback_after_host_return']==60 and r['intervals_ms']['native_iter_end_to_run_start']==3.1,'exact containing native callback and post-host remainder')
ck(r['intervals_ms']['host_return_to_draw_start']==67 and r['exact_nested_scene_intervals_ms']['scene.render-submit']==[5],'distinct source draw and scene submission')
x=copy.deepcopy(receipt);x['timing_profile']['rows'][3]['stamp']={'session':1,'sequence':1,'tick':2}
ck(reduce(x)['coalesced'] is True,'coalesced source/consumed preserved, not mislabeled exact queue source')
x=copy.deepcopy(receipt);x['timing_profile']['rows']=x['timing_profile']['rows'][2:]
ck(reduce(x)['status']=='joined-host-pump-native-envelope-absent-or-ambiguous','absent native envelope explicitly unmeasured')
x=copy.deepcopy(receipt);x['timing_profile']['rows'].append(x['timing_profile']['rows'][2])
ck(reduce(x)['status']=='inconclusive','ambiguous host rejected')
x=copy.deepcopy(receipt);x['timing_profile_same_page_time_origin_ms']=5678
ck(reduce(x)['status']=='inconclusive','mismatched page clock rejected')
x=copy.deepcopy(receipt);x['interaction_result']['exact_native_camera_ack']=False
ck(reduce(x)['status']=='inconclusive','no exact native ACK rejected')
x=copy.deepcopy(receipt);x['timing_profile']['rows'][3]['consumedStamp']={'session':1,'sequence':9,'tick':4}
ck(reduce(x)['status']=='inconclusive','wrong consumed stamp rejected')
# No test can tell actual browser draw correctness or performance here.
print(json.dumps({'checks_passed':len(checks),'checks':checks,'scope':'detached source/route pins + synthetic interval fixtures only; no game, browser, HTTP server or native engine'},indent=2))
