#!/usr/bin/env python3
"""Source-only exact R358 six-player actor visual overlay. No engine/import/export/browser."""
from pathlib import Path
import hashlib,json,sys,re,io,difflib
from PIL import Image
W=Path(__file__).resolve().parent.parent; O=Path(__file__).resolve().parent
B=W/'vc-r354-integrated-private-source'; P=B/'project'
R358=W/'vc-r358-integrated-product-prep/source-receipt.json'
R356=W/'vc-r356-six-house-construction-stages-prep/frontier_r46_parallel_fronts_view.gd'
R355=W/'vc-r355-six-worker-leather-source-prep/frontier_r316_six_worker_wool.gd'
EX=W/'vc-r354-split-native-only-export/export-receipt.json'
PACK=Path('/tmp/vc-r354-native-export-artifacts/output/frontier-r354-native-playable-private.pck')
H=lambda x:hashlib.sha256(x).hexdigest()
sha=lambda p:H(p.read_bytes())
def need(c,m):
 if not c:raise ValueError(m)
def put(p,data): p.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
def once(s,a,b,n=1):
 need(s.count(a)==n,'anchor count expected %d actual %d: %s'%(n,s.count(a),a[:80]))
 return s.replace(a,b)
src=json.loads((B/'actual-source-files.json').read_text()); imp=json.loads((B/'actual-import-files.json').read_text())
ex=json.loads(EX.read_text());r358=json.loads(R358.read_text())
need(sha(R358)=='eca57b8a8e93b40231736b347dc8edad043a84204585db6e952bb087dc1160aa','exact R358 overlay')
need(sha(B/'actual-import-receipt.json')=='63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6','actual R354 import')
need(ex['actual_export'] and not ex['public'] and ex['pack_sha256']=='9bdd653326a22cb9fd838097e83e576126572ae51fb6cf33a01efe72fd485186','exact R354 export')
need(sha(R356)=='f9afaf67d590803de84116bbbf6ecb44062d02f284da2d3308d1d756e8ce98c3','exact R358 changed view')
need(sha(R355)==json.loads((W/'vc-r358-integrated-product-prep/expected-source-files.json').read_text())['frontier_r316_six_worker_wool.gd'],'exact R358 worker provider')
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
pack=Pack(PACK)
prefixes=['art/frontier_units/spearman.','art/frontier_units/spearman_spearman_atlas','art/frontier_donor/man-at-arms','.godot/imported/spearman.glb','.godot/imported/spearman_spearman_atlas','.godot/imported/man-at-arms']
auth=[]
for k in sorted(pack.entries,key=lambda x:(not x.endswith('.import'),x)):
 if not any(k.startswith(x) for x in prefixes):continue
 b=pack.read(k);v=H(b)
 if k.startswith('.godot/'):
  need(imp[k]==v==sha(P/k)==ex['audit']['packed_imports'][k],'exact imported dependency '+k)
 else:
  need(k.endswith('.import'),'known imported remap only')
 auth.append(dict(path='res://'+k,sha=v,bytes=len(b)))
need(len(auth)==12,'12 exact donor+incumbent imported remap closure')
source_pins={k:src[k] for k in ['art/frontier_units/spearman.glb','art/frontier_units/spearman_spearman_atlas.png','art/frontier_donor/man-at-arms.glb','art/frontier_donor/man-at-arms_base.png','art/frontier_donor/man-at-arms_normal.png','art/frontier_donor/man-at-arms_metal-rough.png']}
for k,v in source_pins.items():need(sha(P/k)==v,'exact native source '+k)
original_maps={};other_pins={}
for name in ['actor_pilot_raw_closure','chainmail_raw_closure','woven_raw_closure','helmet_raw_closure']:
 for k,v in ex['audit'][name].items():
  need(src[k]==v==sha(P/k)==H(pack.read(k)),'exact retained raw source '+k)
  if k.endswith(('.jpg.bin','.png.bin')):
   raw=pack.read(k)
   with Image.open(io.BytesIO(raw)) as im:
    need(im.size==(2048,2048),'real original map resolution '+k)
    original_maps[k]=dict(sha256=v,bytes=len(raw),size=list(im.size),format=im.format,source='exact existing packed licensed CC0 bytes; Chainmail RMO lossless original decoded channel pack' if 'Roughness-Metalness-Opacity' in k else 'exact existing packed original licensed CC0 bytes')
  else:other_pins[k]=v
need(len(original_maps)==13,'all thirteen role maps present')
# Exact unchanged runtime shader sources & original model helper contracts.
guard=source_pins|other_pins|{k:v['sha256'] for k,v in original_maps.items()}
for k in ['frontier_r133_armored_leather.gd','frontier_r140_armored_chainmail.gd','frontier_r145_armored_woven.gd','frontier_r170_native_helmet.gd','frontier_r199_native_stitched_garment.gd','frontier_r133_armored_leather_detail.gdshader','frontier_r140_armored_chainmail_detail.gdshader','frontier_r145_armored_woven_detail.gdshader','frontier_r170_helmet_detail.gdshader','frontier_r199_stitched_garment.gdshader','frontier_r46_parallel_fronts_scope.gd','frontier_guard.gd','frontier_units.gd','frontier_team_view.gd','frontier_r224_native_worker_leather.gd','frontier_r193_native_worker_wool.gd']:
 guard[k]=src[k];need(sha(P/k)==guard[k],'unchanged exact inherited helper '+k)
for row in auth:
 k=row['path'].removeprefix('res://')
 if not k.startswith('.godot/'):
  guard[k]=src[k];need(sha(P/k)==guard[k],'original editor remap metadata '+k)
# Independent direct source-role counts vs published source derived native body data.
raw=(P/'art/native-r130-actor-body/man-at-arms-skinned-body.bin').read_bytes()
import struct
vertices,tex,constant=struct.unpack_from('<3I',raw,8)
need(raw[:8]==b'VCRIG130' and (vertices,tex//3,constant//3)==(10082,2949,2384),'exact retarget source header')
source_meta=json.loads((P/'art/native-r130-actor-body/SOURCE-RECEIPT.json').read_text())
native=source_meta['target_sources']['spearman.glb'];need(native['source_sha']==source_pins['art/frontier_units/spearman.glb'],'exact old native base rig')
need(native['retained_rows'][0]['keep_after_frontguard']==736 and native['retained_rows'][0]['retained_hand_triangles']==648 and native['retained_rows'][0]['retained_old_spear_triangles']==88 and native['retained_rows'][1]['board_removed']==44,'exact retained native hands and props')
for k,v in [('frontier_r133_armored_leather.gd','const LEATHER_TRIS=349'),('frontier_r140_armored_chainmail.gd','const MAIL_TRIANGLES=672'),('frontier_r145_armored_woven.gd','const WOVEN_TRIS=454'),('frontier_r170_native_helmet.gd','const TRIS=1840'),('frontier_r199_native_stitched_garment.gd','const TRIS=727')]:need(v in (P/k).read_text(),'exact role dimension '+k)
# All mutable code is confined to these two existing paths; R46 derived
# exact R358 view, R130 helper exact R354 unchanged through R358.
k='frontier_r130_native_armored_spear.gd'; old=(P/k).read_text();new=old
pins='const R359_WEB_AUTH:Array[Dictionary]=[\n'+''.join(' '+json.dumps(x,separators=(',',':'))+',\n' for x in auth)+']\n'
native_auth='const R359_NATIVE_AUTH:Array[Dictionary]=[\n'+''.join(' '+json.dumps(dict(path='res://'+k,sha=v,bytes=(P/k).stat().st_size),separators=(',',':'))+',\n' for k,v in source_pins.items())+']\n'
new=once(new,'const CAP=3\n','const CAP=3\n'+pins+native_auth+(O/'constants.txt').read_text())
new=once(new,' r195_progress_live=false;r195_last_action_frame=-1;r195_last_scan_tick=-1;r195_last_eligible_count=0;r195_reason="not_started"\n',' r195_progress_live=false;r195_last_action_frame=-1;r195_last_scan_tick=-1;r195_last_eligible_count=0;r195_reason="not_started"\n r359_auth_index=0;r359_verified.clear();r359_last_frame=-1;r359_next_tick=0;r359_first_bound_tick=-1;r359_reason="not_started";r359_shared_maps.clear()\n')
new=once(new,'func receipt(v)->Dictionary:\n',(O/'six-methods.txt').read_text()+'\nfunc receipt(v)->Dictionary:\n')
new=once(new,' if Scope.active_view(v) and enabled() and model_id==v.sim.get_instance_id():\n',' if (Scope.active_view(v) or (_r359_scope(v) and _r359_authenticated())) and enabled() and model_id==v.sim.get_instance_id():\n')
new=once(new,'   var r:Dictionary=bound[id];var n:=_current(v,id)\n','   var r:Dictionary=bound[id];var n:=_r359_actor(v,id,true) if _r359_scope(v) else _current(v,id)\n')
# Extra receipt does not rewrite historical 4P keys or previous semantics.
new=once(new,'func receipt(v)->Dictionary:\n','func receipt(v)->Dictionary:\n') # explicit path remains
view_old=R356.read_text();view=view_old
view=once(view,'var r316_worker=R316Worker.new()\n','var r316_worker=R316Worker.new()\nconst R359Spear=preload("res://frontier_r130_native_armored_spear.gd")\nvar r359_spear=R359Spear.new()\n')
view=once(view,'\tr316_worker.tick(self)\n','\tr316_worker.tick(self)\n\tr359_spear.tick_six(self)\n')
view=once(view,'r316_worker.reset();r293_woodland.reset();','r359_spear.reset();r316_worker.reset();r293_woodland.reset();',2)
view=once(view,'\t\tresult["r316_native_worker_wool"]=r316_worker.receipt(self)\n','\t\tresult["r316_native_worker_wool"]=r316_worker.receipt(self)\n\t\tresult["r359_native_six_authored_spear"]=r359_spear.six_receipt(self)\n')
pairs={k:(old,new),'frontier_r46_parallel_fronts_view.gd':(view_old,view)}
changed={}
patch=[]
for k,(old,new) in pairs.items():
 need(old!=new,'meaningful source '+k)
 fp=O/k;fp.write_text(new);before=H(old.encode());after=sha(fp)
 changed[k]={'before':before,'after':after,'from':str(fp.relative_to(W))};patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+k,tofile='b/'+k))
(O/'source.patch').write_text(''.join(patch))
rece={
 'schema':'vc-r359-six-authored-spear-source-overlay/1','base_actual_R354_import_sha256':sha(B/'actual-import-receipt.json'),'exact_R358_source_overlay_sha256':sha(R358),'exact_R358_worker_provider_sha256':sha(R355),'exact_actual_R354_export_receipt_sha256':sha(EX),'exact_actual_R354_pack_sha256':ex['pack_sha256'],
 'changed_source':changed,'actual_prior_packed_original_donor_and_native_rig_remap_closure':auth,'original_maps':original_maps,'source_guard_pins':guard,'patch_sha256':sha(O/'source.patch'),
 'role_triangles':{'leather':349,'chainmail':672,'woven_trouser':454,'iron_helmet':1840,'stitched_garment':727,'total_distinct_original_2k_role_triangles':4042,'original_authored_body_triangles':5333,'remaining_mixed_512_triangles':1291,'old_native_hands_spear_triangles_retained':736,'old_native_hand_triangles':648,'old_native_spear_triangles':88},
 'source_only':True,'actual_new_import':False,'actual_new_export':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False,'public':False,'full_body_hd_claim':False,'new_raw_assets':0,'new_source_paths':0,'new_uid':0,'changed_gameplay_authority':False,
 'scope':'R218 current six-player own visible Wardens native spearman only, base rig spearman.glb; exact existing private chain flags, close visible 18 logical px on /16 hold; max2 mounted; current own exact old selection/rig/animation/skin/weapon/board guards; no hidden or enemy readout; old original art retained on failure, no identical retries; R130 four-player scope and behavior unchanged',
 'texture_reuse':'Reuse identical authenticated texture objects from existing R355 worker leather and R193 worker wool where present; on exact successful load, share only absent identical objects back; all other actual 2K maps uploaded only per role once. 13 maps, up to 6 shared (three leather plus three woven); no new raw download or network. Actual GPU memory not measured.',
 'acceptance':'Exact source parser/import, real native six paid spear current identity plus same-current material receipt, native selection and motion; same-camera screenshot and comparison separately. No source-only visual quality claim. Source donor geometry CC BY 4.0 (Vinish.Dev), original native rig CC0, materials authentic existing CC0.'
}
put(O/'source-receipt.json',rece)
lane={'lane':'R359 six current own paid Wardens spearman upgrades exact authored native retarget 5333tri +736 native grip/weapon, 4042 role-tris authentic original 2K leather/mail/fabric/iron; old body and selection unchanged on held scope, max2, shares exact existing worker materials, source-only','base_actual_import_sha256':rece['base_actual_R354_import_sha256'],'files':changed,'guard_pins':guard,'import_guard_pins':{r['path'].removeprefix('res://'):r['sha'] for r in auth if r['path'].startswith('res://.godot/')},'patch':str((O/'source.patch').relative_to(W)),'patch_sha256':rece['patch_sha256'],'receipt':str((O/'source-receipt.json').relative_to(W)),'receipt_sha256':sha(O/'source-receipt.json'),'source_only':True}
put(O/'lane.json',lane)
print(json.dumps({'receipt_sha256':sha(O/'source-receipt.json'),'lane_sha256':sha(O/'lane.json'),'patch_sha256':rece['patch_sha256'],'changed_source':changed,'original_2k_map_count':len(original_maps)},indent=2))
