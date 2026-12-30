from pathlib import Path
import hashlib,json,re,shutil
S=Path('/workspace/scratch/539b1a9434de')
B=S/'vc-r127-four-native-quality-hud-private-source';P=B/'project'
I=Path('/tmp/vc-r127-prep/combined-router-current-quality')
D=Path(__file__).parent;O=D/'overlay'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'actual-import-receipt.json':'b1b5caaafb45bfe142d856a50a436042042673ad7b97f351fa452ceb877cd8df','actual-source-files.json':'6197fd80f7c28873be4b67ebfde45b20d52d4973a0f242b29a6ad9c6e719aa6f','actual-full-files.json':'0e8384b61fe2cff7787cba1217906a4e63624c9be08aece5feb2764e2a253645','actual-import-files.json':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b','actual-hud-native-receipt.json':'b555a33c837c05c60e7403c03b2e85ecf277d2d78010a63e1ea834a003d87493','source-receipt.json':'4ec1e3072085f18060c3d509aa07512f0fd3fa4c058e6d82cac61a7a36f20f86'}
for name,h in pins.items():assert sha(B/name)==h,name
assert sha(I/'source-receipt.json')=='1a58cdf4f8a1dc76a83cccb6a2ca750f1240859871923a33768643bc8508a038'
assert sha(I/'SHA256SUMS')=='fee17bb07efcce2986fc5c3f25c865d69d8fc5f8e82c8c9115eb9f5fd59c61e5'
base=json.loads((B/'actual-source-files.json').read_text());full=json.loads((B/'actual-full-files.json').read_text());imports=json.loads((B/'actual-import-files.json').read_text())
assert (len(base),len(full),len(imports))==(2405,3280,788)
for n,h in full.items():assert sha(P/n)==h,n
for n,h in {**base,**imports}.items():assert full[n]==h,n
old=json.loads((I/'source-receipt.json').read_text())
assert old['default_native_admitted']==[4] and old['default_web_admitted']==[4]
# Current actual quality/HUD source present verbatim and imported; do not
# include these 5 unchanged base paths in next route-only overlay.
already=[]
for n,v in old['files'].items():
 assert sha(I/'overlay'/n)==v['after_sha256']
 if base.get(n)==v['after_sha256']:
  already.append(n);continue
 # Existing paths only those explicitly rebased route anchors:
 if n in base:assert n in ['frontier_r51_spacing_view.gd','project.godot','export_presets.cfg'],n
 else:assert not (P/n).exists(),n
 q=O/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(I/'overlay'/n,q)
# Independently reproduce three changes from actual current source, not
# blindly trust old R125+manual generated result.
def transformed(n,rep,tail=''):
 s=(P/n).read_text()
 for a,b in rep:
  assert s.count(a)==1,(n,a,s.count(a))
  s=s.replace(a,b,1)
 s+=tail
 assert s.encode()==(O/n).read_bytes(),n
 return sha(O/n)
n='frontier_r51_spacing_view.gd'
view=transformed(n,[
 ('const R118RecordsTitle=preload("res://frontier_r122_cinematic_direct_title.gd")','const R118RecordsTitle=preload("res://frontier_r122_cinematic_direct_title.gd")\nconst R122MatchSelector=preload("res://frontier_r121_native_match_selector.gd")'),
 ('\ttitle_new.pressed.connect(request_lab_new.bind(4,true))','''	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null and router.admitted_rows().size()>=2:
		title_new.name="OpenMatchSelector"
		title_new.text="選擇戰場"
		title_art.mode_name.text="單人戰局 · 選擇戰場"
		title_art.mode_meta.text="原生即時戰略 · 電腦對手"
		title_new.pressed.connect(_r122_open_match_selector.bind(title_art,router))
	else:title_new.pressed.connect(request_lab_new.bind(4,true))'''),
 ('\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)','\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null and router.admitted_rows().size()>=2:result["route_epoch"]=router.r122_route_epoch\n\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)')
],'''
func _r122_open_match_selector(title_art,router:Node):
	if not title_active or transition_pending or lab_new_pending or not is_instance_valid(lab_menu) or lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)!=null or lab_menu.find_child("R121ActualModeSelector",true,false)!=null:return
	var selector=R122MatchSelector.new()
	if not selector.mount(title_art,self,router):selector.free()
''')
proj=transformed('project.godot',[('[display]','[autoload]\nR121NativeMatchRouter="*res://frontier_r121_native_match_router.gd"\n[display]')])
p=P/'export_presets.cfg';s=p.read_text();m=re.search(r'^include_filter="([^"]*)"$',s,re.M);assert m
new='candidate-layout-balanced-r102.json,art/duel-r67-hd/*.json'
assert new not in m.group(1)
assert (s[:m.start(1)]+m.group(1)+','+new+s[m.end(1):]).encode()==(O/'export_presets.cfg').read_bytes()
# Existing shared role exact authored and original texture data remain.
for n,x in old['shared_raw_aliases'].items():assert sha(P/x['path'][6:])==x['sha256'],n
assert len(already)==5 and len(list(p for p in O.rglob('*') if p.is_file()))==41
expected=base.copy();rows={}
for p in sorted(O.rglob('*')):
 if not p.is_file():continue
 n=str(p.relative_to(O));h=sha(p);rows[n]={'before_sha256':base.get(n),'after_sha256':h,'bytes':p.stat().st_size}
 expected[n]=h
router=O/'frontier_r121_native_match_router.gd'
router_old=router.read_bytes();origin=b'const NATIVE_ADMITTED:Dictionary={4:true}';private=b'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}'
assert router_old.count(origin)==1 and router_old.count(b'const WEB_ADMITTED:Dictionary={4:true}')==1
private_bytes=router_old.replace(origin,private,1)
private_sha=hashlib.sha256(private_bytes).hexdigest()
expected_private=expected.copy();expected_private[router.name]=private_sha
for name,value in [('expected-default-source-files.json',expected),('expected-private-native-source-files.json',expected_private)]:
 (D/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
fixture=I/'proof_r127_current_quality_native_routes.gd'
assert sha(fixture)=='f60c6b5c4074f7d18515ad1b0dc9022bdd8c3dbe1b4bdbcbcbeefcac6d0b25c7'
shutil.copyfile(fixture,D/fixture.name)
rec={'schema':'vc-r128-current-R127-combined-native-source-recipe/1','base':'vc-r127-four-native-quality-hud-private-source/project','actual_base_pins':pins,'current_actual_base_source_count':len(base),'current_actual_base_import_count':len(imports),'prior_actual_R122_combined_native_receipt':'55349c9809a334466c35dacdf7fc07754c098b53859412489624235cc6b0aa19','old_current_quality_overlay_receipt_sha256':sha(I/'source-receipt.json'),'unchanged_already_present_quality_files':already,'overlay_files':rows,'new_binary_bytes':0,'actual_current_source_full_verified':True,'expected_default_source_count':len(expected),'expected_default_source_sha256':sha(D/'expected-default-source-files.json'),'expected_private_native_source_sha256':sha(D/'expected-private-native-source-files.json'),'default_router_sha256':sha(router),'private_native_router_sha256':private_sha,'native_private_admission_only_one_line':True,'default_web_admitted':[4],'default_native_admitted':[4],'private_native_admitted':[2,4,6],'fixture_sha256':sha(D/fixture.name),'actual_materialize':False,'actual_runtime':False,'actual_browser':False,'public':False}
(D/'source-receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
print('overlay',len(rows),'expected',len(expected),'skipped existing quality',already,'bytes',sum(x['bytes'] for x in rows.values()),'receipt',sha(D/'source-receipt.json'))
print('default',sha(D/'expected-default-source-files.json'),'private',sha(D/'expected-private-native-source-files.json'),'private router',private_sha)
