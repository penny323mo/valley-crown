#!/usr/bin/env python3
"""Exact source-only composition; never copies or modifies the R121 base.
Prepare small overlay and manifest. Apply only to an independently copied,
unmodified exact imported project. No Godot, browser, export or network."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,tempfile
D=Path(__file__).resolve().parent
ROOT=D.parent
B=ROOT/'vc-r121-four-passive-performance-private-source'
BASE=B/'project'
ORE=ROOT/'vc-r122-native-ore-detail'
FORGE=ROOT/'vc-r121-prep/paid-forge-authored'
TITLE=ROOT/'vc-r122-prep/cinematic-native-direct-title'
BACK=Path('/tmp/vc-r121-prep/passive-observer-native-proof')
OUT=D/'overlay'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def check(p,h):
 assert Path(p).is_file() and not Path(p).is_symlink() and sha(p)==h,(str(p),h)
def load(p,h):
 check(p,h);return json.loads(Path(p).read_text())
def patch_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def add_hook(s,a,addition):
 return patch_once(s,a,a+addition)
def filters(s):
 lines=[x for x in s.splitlines() if x.startswith('include_filter=')]
 assert len(lines)==1 and lines[0].endswith('"')
 return lines[0],lines[0].split('=',1)[1].strip('"').split(',')
def relative(p):return str(Path(p).relative_to(ROOT)) if Path(p).is_relative_to(ROOT) else str(p)
def scan(p):
 result={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():result[f.relative_to(p).as_posix()]=sha(f)
 return result
def prepare():
 base_receipt=load(B/'actual-import-receipt.json','1adbbb838cc9f0d2860efb7cd0e0b00cb5be1fa32ae23a20962fd6f93029441a')
 bs=load(B/'actual-source-files.json','9b9c01e18a93dde9ff19e69cdf9538655a8b6179253c73e2e3e8813e86793cf0')
 bi=load(B/'actual-import-files.json','4aa22f415c191051b2928e56bd60ed04e8c934f283640b661c185b256fc26628')
 bf=load(B/'actual-full-files.json','8063699f2f086d92a20a69d03ee99bf44067db35464aec2d242da3bdecae31df')
 assert len(bs)==2304 and len(bi)==708 and len(bf)==3098
 assert all(bf[k]==v for k,v in (bs|bi).items())
 o=load(ORE/'overlay-receipt.json','cd063685c43cf0686f9771073084d6fef899cb2e2a98fc6d148b2d6ed122092b')
 f=load(FORGE/'source-receipt.json','b33d52db2cb8b2e056ef5ff3ab4e1abe4fe4bf36d8df8dc8ba097c21bb9d7596')
 t=load(TITLE/'source-receipt.json','687516800a0a7003ae596d74001754d44782903bcfd3fa35b48cc086b3e696d7')
 c=load(BACK/'backfill-source-receipt.json','3cc5c7351a46a3089e0e85029198b2f3d75627fdd7c2bb0571f161eef6a917be')
 hooks=load(FORGE/'view-hooks.json',f['view_hooks_sha256'])
 view='frontier_r51_spacing_view.gd';preset='export_presets.cfg';query='frontier_realm_resource_inspection.gd';bridge='frontier_r53_spacing_artist_bridge.gd'
 for k in [view,preset,query,bridge]:check(BASE/k,bs[k])
 assert bs[view]==hooks['base_view_sha256']==o['replacements'][0]['old']==f['exact_replacements'][view]['before']
 assert bs[preset]==o['replacements'][2]['old']==f['exact_replacements'][preset]['before']
 assert bs[query]==o['replacements'][1]['old']
 assert bs[bridge]==c['before']
 # Validate entire original respective overlays and their exact additive logic.
 for row in o['replacements']:check(ROOT/row['source'],row['new'])
 for k,v in f['exact_replacements'].items():check(FORGE/'overlay'/k,v['after'])
 for k,v in t['source_files'].items():check(TITLE/k,v)
 base_view=(BASE/view).read_text()
 forge_view=base_view
 for h in hooks['hooks']:
  a=h['anchor'];forge_view=patch_once(forge_view,a,h.get('before','')+a+h.get('after',''))
 assert hashlib.sha256(forge_view.encode()).hexdigest()==hooks['result_view_sha256']
 ore_hooks=[
 ('var r116_market_hd=R116MarketHD.new()','\nconst R122Ore=preload("res://frontier_r122_native_ore_detail.gd")\nvar r122_ore=R122Ore.new()'),
 ('\tr116_market_hd.tick(self)','\n\tr122_ore.tick(self)'),
 ('\tr116_market_hd.reset()','\n\tr122_ore.reset()'),
 ('\t\tresult["native_market_semantic_hd"]=r116_market_hd.receipt(self)','\n\t\tresult["native_original_ore_detail"]=r122_ore.receipt(self)')]
 ore_view=base_view
 for anchor,after in ore_hooks:ore_view=add_hook(ore_view,anchor,after)
 assert hashlib.sha256(ore_view.encode()).hexdigest()==o['replacements'][0]['new']
 # Merge exact unique anchors, preserve each source's relative call order.
 merged=forge_view
 for anchor,after in ore_hooks:merged=add_hook(merged,anchor,after)
 merged=patch_once(merged,t['view_anchor']['before'],t['view_anchor']['after'])
 # Title source must not add any artwork bytes or reintroduce old screenshot.
 for k,v in [(t['approved_existing_keyart']['path'],t['approved_existing_keyart']['sha256']),('art/native-r76-title/valley-crest.png',t['existing_crest_sha256'])]:
  if k not in bs:
   # Exact existing crest path is resolved by its pinned digest, not guessed.
   matches=[key for key,value in bs.items() if value==v]
   assert len(matches)==1,matches;k=matches[0]
  assert bs[k]==v
  check(BASE/k,v)
 # Append exact six filter entries with no change to other preset content.
 bp=(BASE/preset).read_text();base_line,bfilters=filters(bp)
 all_filters=list(bfilters)
 for candidate in [FORGE/'overlay'/preset,ORE/preset]:
  s=candidate.read_text();line,more=filters(s)
  assert s.replace(line,base_line)==bp and more[:len(bfilters)]==bfilters
  for item in more[len(bfilters):]:
   assert item not in all_filters;all_filters.append(item)
 assert len(bfilters)==68 and len(all_filters)==74
 merged_preset=patch_once(bp,base_line,'include_filter="'+','.join(all_filters)+'"')
 OUT.mkdir(exist_ok=True)
 (OUT/view).write_text(merged)
 (OUT/preset).write_text(merged_preset)
 # No other replacement than the exact bounded query fallback and R61 backfill.
 shutil.copyfile(ORE/query,OUT/query)
 cp=BACK/'frontier_r53_spacing_artist_bridge.backfill-preserved.gd';check(cp,c['after']);shutil.copyfile(cp,OUT/bridge)
 replacements=[]
 for k in [view,preset,query,bridge]:
  replacements.append({'source':relative(OUT/k),'target':k,'old':bs[k],'new':sha(OUT/k)})
 additions=list(o['additions'])
 # Distinct R123 read-only projected AABB witness. Original R122 source
 # receipt stays frozen. No change to actual binding or visibility logic.
 ore_helper=OUT/'frontier_r122_native_ore_detail.gd'
 original_ore=ORE/ore_helper.name
 check(original_ore,o['new_helper'])
 ore_text=original_ore.read_text()
 rect_helpers="""func _r123_project(v,n:MeshInstance3D,pose:Transform3D)->Dictionary:
	var box:=n.mesh.get_aabb()
	var rect:=Rect2()
	for i:int in range(8):
		var p:Vector3=pose*box.get_endpoint(i)
		if v.camera.is_position_behind(p):return {"actual":false,"rect":[]}
		var screen:Vector2=v.camera.unproject_position(p)
		if not screen.is_finite():return {"actual":false,"rect":[]}
		rect=Rect2(screen,Vector2.ZERO) if i==0 else rect.expand(screen)
	return {"actual":rect.size.x>0. and rect.size.y>0.,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"native_rect":rect}

func _r123_crop_witness(v,rec:Dictionary,old:Dictionary)->Dictionary:
	var n:MeshInstance3D=rec.node
	var visual:=_r123_project(v,n,n.global_transform)
	var original:=_r123_project(v,n,rec.holder.global_transform*old.old_pose)
	var viewport:Rect2=v.get_viewport().get_visible_rect()
	var hud:Dictionary=v.r70_native_hud_receipt()
	var overlaps:Array=[]
	var inside:bool=visual.actual and viewport.encloses(visual.native_rect)
	if visual.actual and hud.get("actual_mounted",false):
		for key:String in hud.get("actual_controls",{}):
			var row:Dictionary=hud.actual_controls[key]
			if not row.get("visible",false):continue
			var rr:Array=row.get("rect",[])
			if rr.size()!=4:continue
			var r:=Rect2(rr[0],rr[1],rr[2],rr[3])
			if visual.native_rect.intersects(r):overlaps.append(key)
	return {"projection_space":"native_logical_viewport_not_raster","actual_projected_visual_rect":visual.rect,"actual_projected_original_query_rect":original.rect,"actual_viewport_rect":[viewport.position.x,viewport.position.y,viewport.size.x,viewport.size.y],"actual_projected_visual_in_viewport":inside,"actual_native_hud_observed":hud.get("actual_mounted",false),"actual_projected_hud_overlaps":overlaps,"actual_projected_visual_hud_clear":inside and hud.get("actual_mounted",false) and overlaps.is_empty()}

"""
 ore_text=patch_once(ore_text,'func receipt(v)->Dictionary:',rect_helpers+'func receipt(v)->Dictionary:')
 ore_text=patch_once(ore_text,'"source_pins":PINS.duplicate(true)})','"source_pins":PINS.duplicate(true),"actual_crop_witness":_r123_crop_witness(v,rec,old)})')
 ore_helper.write_text(ore_text)
 for i,row in enumerate(additions):
  if row['target']==ore_helper.name:
   additions[i]={'source':relative(ore_helper),'target':ore_helper.name,'sha256':sha(ore_helper),'bytes':ore_helper.stat().st_size}
 for k,v in f['asset_manifest'].items():
  additions.append({'source':v['source'],'target':f['asset_destination']+'/'+k,'sha256':v['sha256'],'bytes':v['bytes']})
 helper=FORGE/'overlay'/'frontier_r121_paid_forge_art.gd';check(helper,f['new_helper_sha256'])
 additions.append({'source':relative(helper),'target':helper.name,'sha256':sha(helper),'bytes':helper.stat().st_size})
 helper=TITLE/'frontier_r122_cinematic_direct_title.gd'
 additions.append({'source':relative(helper),'target':helper.name,'sha256':t['source_files'][helper.name],'bytes':helper.stat().st_size})
 assert len(additions)==17
 seen=set()
 for x in additions:
  check(ROOT/x['source'],x['sha256'])
  assert (ROOT/x['source']).stat().st_size==x['bytes'] and x['target'] not in bf and x['target'] not in seen
  seen.add(x['target'])
 expected_source=bs|{x['target']:x['new'] for x in replacements}|{x['target']:x['sha256'] for x in additions}
 expected_full=bf|{x['target']:x['new'] for x in replacements}|{x['target']:x['sha256'] for x in additions}
 assert len(expected_source)==2321 and len(expected_full)==3115
 dump(D/'expected-source-files.json',expected_source)
 dump(D/'expected-full-files.json',expected_full)
 dump(D/'expected-inherited-import-files.json',bi)
 preserved={}
 for key,h in bs.items():
  if key in {x['target'] for x in replacements}:continue
  assert expected_source[key]==h
  if key in ['frontier_r83_native_worker_detail.gd','frontier_team_view.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r90_native_compact_aim.gd','frontier_r118_four_manual_slot.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_spacing_records_title.gd','frontier_r78_native_detailed_keep.gd','frontier_r82_native_architecture.gd','frontier_r83_startup_transition_bridge.gd','frontier_r89_native_courtyard.gd','frontier_r95_native_lead_roof.gd']:
   check(BASE/key,h);preserved[key]=h
 binaries=[x for x in additions if Path(x['target']).suffix in ['.bin','.glb']]
 assert len(binaries)==7
 report={'schema':'vc-r123-four-combined-visible-art-entry-source-overlay/1','source_only':True,'canonical_untouched':True,'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_manifest_sha256':sha(B/'actual-source-files.json'),'base_full_manifest_sha256':sha(B/'actual-full-files.json'),'base_import_manifest_sha256':sha(B/'actual-import-files.json'),'source_component_receipts':{'ore':sha(ORE/'overlay-receipt.json'),'forge':sha(FORGE/'source-receipt.json'),'title':sha(TITLE/'source-receipt.json'),'construction_backfill':sha(BACK/'backfill-source-receipt.json')},'ore_projection_variant':{'original_r122_helper_sha256':o['new_helper'],'combined_r123_helper_sha256':sha(ore_helper),'read_only_native_logical_visual_and_original_query_AABB_rect_and_visible_HUD_overlap':True,'no_raster_claim':True},'replacements':replacements,'additions':additions,'binary_additions':binaries,'binary_new_bytes':sum(x['bytes'] for x in binaries),'preserved_native_source_pins':preserved,'preserved_inherited_import_count':len(bi),'expected_source_count':len(expected_source),'expected_full_count':len(expected_full),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_full_files_sha256':sha(D/'expected-full-files.json'),'expected_inherited_import_files_sha256':sha(D/'expected-inherited-import-files.json'),'no_multiroute_or_save_proof':True,'no_runtime_import_export_browser_or_remote':True}
 dump(D/'overlay-receipt.json',report)
 return report
def apply(dest):
 dest=Path(dest).resolve()
 assert dest.is_dir() and dest!=BASE.resolve() and dest.is_relative_to(ROOT.resolve()) and not dest.is_relative_to(BASE.resolve()) and not BASE.resolve().is_relative_to(dest)
 report=json.loads((D/'overlay-receipt.json').read_text())
 base=load(B/'actual-full-files.json',report['base_full_manifest_sha256'])
 desired=load(D/'expected-full-files.json',report['expected_full_files_sha256'])
 assert scan(dest)==base,'destination not exact independent imported R121 tree'
 # Before any write, verify all component bytes and old dest targets.
 for x in report['replacements']:
  check(ROOT/x['source'],x['new']);check(dest/x['target'],x['old'])
 for x in report['additions']:
  check(ROOT/x['source'],x['sha256']);assert not (dest/x['target']).exists()
 # Atomic replacement breaks hard links and never alters frozen base inode.
 for x in report['replacements']:
  target=dest/x['target']
  fd,name=tempfile.mkstemp(prefix='.r123-',dir=target.parent)
  os.close(fd)
  try:
   shutil.copyfile(ROOT/x['source'],name);os.replace(name,target)
  finally:
   if Path(name).exists():Path(name).unlink()
 for x in report['additions']:
  target=dest/x['target'];target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f,(ROOT/x['source']).open('rb') as src:shutil.copyfileobj(src,f)
 assert scan(dest)==desired,'exact applied source closure mismatch'
 # Check only canonical bytes touched by replacement, no canonical edits.
 for x in report['replacements']:check(BASE/x['target'],x['old'])
 print('APPLIED exact independent source overlay',dest,report['expected_source_files_sha256'])
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--apply',metavar='INDEPENDENT_PROJECT')
 args=parser.parse_args();r=prepare()
 print('PREPARED',sha(D/'overlay-receipt.json'),'new binary bytes',r['binary_new_bytes'],'source',r['expected_source_files_sha256'])
 if args.apply:apply(args.apply)
