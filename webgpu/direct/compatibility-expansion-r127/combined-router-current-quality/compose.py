from pathlib import Path
import json,hashlib,re,shutil
S=Path('/workspace/scratch/539b1a9434de')
A=S/'vc-r125-four-ground-ore-meta-private-source'; P=A/'project'
Q=S/'vc-r126-four-native-quality-hud-private-source'
R=Path('/tmp/vc-r127-prep/native-quality-indent-correction')
OLD=Path('/tmp/vc-r122-prep/native-combined-route-source')
D=Path(__file__).parent; O=D/'overlay'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A/'actual-source-files.json')=='a18bc7e14c923c10fd3ff5804af1d5d8f6dbd62559a2314a3fe1534566742f86'
assert sha(A/'actual-import-receipt.json')=='0117accd33fa238453fca611cfe4460a20cb52a2cdc527620e8e93eddfd1f964'
assert sha(A/'actual-import-files.json')=='3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b'
assert sha(Q/'source-receipt.json')=='4fe7d652ddd82d3ea7ce780faf798425220d7f4d09d4a5d0377f4ae39c4a1c05'
assert sha(Q/'actual-import-hold-receipt.json')=='81331a79a1fa5c60669d4d2db08bf28084bc01c1ca192f6089395c5f18ad9eb5'
assert sha(R/'source-receipt.json')=='0d2f81d749cd99eb0e142ee6d32738b78daea8a0661b547aef7e8d9f5bf14d04'
assert sha(OLD/'source-receipt.json')=='de324832435404bfd50908cdb56d2ce9bedf2b656d4334cbd31fd4bf82c6d3b4'
assert sha(OLD/'SHA256SUMS')=='cf06a7e7cb0c9b4df4bf715e4522867130e35f29a455daafa9db0e2b398654b9'
actual_prior=S/'vc-r126-combined-native-layout-actual/actual-native-receipt.json'
assert sha(actual_prior)=='55349c9809a334466c35dacdf7fc07754c098b53859412489624235cc6b0aa19'
prior=json.loads(actual_prior.read_text())
assert prior['verdict']=='PASS' and prior['source_unchanged'] and prior['actual']['duel_exact_hd_binding_qualified']
assert [r['count'] for r in prior['actual']['routes']]==[2,6]
base=json.loads((A/'actual-source-files.json').read_text())
for n,h in base.items():assert sha(P/n)==h,n
s126=json.loads((Q/'source-receipt.json').read_text())
r122=json.loads((OLD/'source-receipt.json').read_text())
# Preserve all already-verified shared raw atlas aliases in current R125.
for n,v in r122['exact_shared_raw_aliases'].items():
 p=P/v['path'][6:]
 assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],n
orig={}
def put(path,n=None):
 n=n or path.name; k=O/n;k.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(path,k);orig[n]={'path':str(path),'sha256':sha(path)}
 return k
def edit(n,a,b):
 p=O/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b,1))
# Actual native R122 2/6 scenes/providers exact, only router re-admission logic
# updated below. No older shared view/model/HD sources overwritten.
for n,v in r122['files'].items():
 assert sha(OLD/'overlay'/n)==v['new_sha256'],n
 if n in ['project.godot','export_presets.cfg','frontier_r51_spacing_view.gd']:continue
 assert not (P/n).exists(),n
 put(OLD/'overlay'/n,n)
# R126 held quality source, exact corrected view from independent R127
# indentation-only correction. Actual parser/runtime pending; retained truth.
for n,v in s126['changed_source'].items():
 assert base.get(n)==v['before'],n
 assert sha(Q/'project'/n)==v['after'],n
 if n=='frontier_r51_spacing_view.gd':
  assert sha(R/n)=='0aa836a2443feac5b48b09aadcd24939e13af78b02965950e76f4a9fd241c9b5'
  put(R/n,n)
 else:put(Q/'project'/n,n)
n='frontier_r51_spacing_view.gd'
anchor='const R118RecordsTitle=preload("res://frontier_r122_cinematic_direct_title.gd")'
edit(n,anchor,anchor+'\nconst R122MatchSelector=preload("res://frontier_r121_native_match_selector.gd")')
edit(n,'\ttitle_new.pressed.connect(request_lab_new.bind(4,true))','''	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	if router!=null and router.admitted_rows().size()>=2:
		title_new.name="OpenMatchSelector"
		title_new.text="選擇戰場"
		title_art.mode_name.text="單人戰局 · 選擇戰場"
		title_art.mode_meta.text="原生即時戰略 · 電腦對手"
		title_new.pressed.connect(_r122_open_match_selector.bind(title_art,router))
	else:title_new.pressed.connect(request_lab_new.bind(4,true))''')
edit(n,'\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)','\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null and router.admitted_rows().size()>=2:result["route_epoch"]=router.r122_route_epoch\n\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)')
with (O/n).open('a') as f:f.write('''
func _r122_open_match_selector(title_art,router:Node):
	if not title_active or transition_pending or lab_new_pending or not is_instance_valid(lab_menu) or lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)!=null or lab_menu.find_child("R121ActualModeSelector",true,false)!=null:return
	var selector=R122MatchSelector.new()
	if not selector.mount(title_art,self,router):selector.free()
''')
# Native actual prior qualification is historical evidence. New candidate
# defaults 4 both environments until exact new proof. Separate opt-in
# build constants only; no runtime flag, JS or saved admission.
n='frontier_r121_native_match_router.gd'
edit(n,'const ADMITTED:Dictionary={4:true}','''const NATIVE_ADMITTED:Dictionary={4:true}
const WEB_ADMITTED:Dictionary={4:true}''')
edit(n,'func admitted_rows()->Array:','''func _admitted(count:int)->bool:
	var table:Dictionary=WEB_ADMITTED if OS.has_feature("web") else NATIVE_ADMITTED
	return table.get(count,false)==true

func admitted_rows()->Array:''')
edit(n,'ADMITTED.get(count,false)==true and ResourceLoader.exists(r.scene)','_admitted(count) and ResourceLoader.exists(r.scene)')
edit(n,'ADMITTED.get(count,false)!=true or not MODES.has(count)','not _admitted(count) or not MODES.has(count)')
# New 4P current project/render/export options preserved; additive fields only.
put(P/'project.godot')
edit('project.godot','[display]','[autoload]\nR121NativeMatchRouter="*res://frontier_r121_native_match_router.gd"\n[display]')
put(P/'export_presets.cfg')
p=O/'export_presets.cfg';s=p.read_text();m=re.search(r'^include_filter="([^"]*)"$',s,re.M);assert m
new='candidate-layout-balanced-r102.json,art/duel-r67-hd/*.json'
assert new not in m.group(1)
p.write_text(s[:m.start(1)]+m.group(1)+','+new+s[m.end(1):])
# Source manifest expected before new import/UID generation.
rows={};expected=base.copy()
for p in sorted(O.rglob('*')):
 if not p.is_file():continue
 n=str(p.relative_to(O));new=sha(p);rows[n]={'base_sha256':base.get(n),'after_sha256':new,'bytes':p.stat().st_size,'source':orig.get(n)}
 expected[n]=new
(D/'expected-source-files.json').write_text(json.dumps(expected,indent=2,sort_keys=True)+'\n')
# Common literal dependencies of the two old routes vs current base retain
# exact new shared bytes. R126 new minimap themes are metadata-only.
def closure(root,start):
 todo=[start];seen=set();h={}
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);p=root/n
  if not p.is_file():continue
  x=p.read_bytes();h[n]=hashlib.sha256(x).hexdigest()
  if p.suffix in {'.gd','.tscn','.tres'}:
   todo.extend(q[6:] for q in re.findall(r'res://[^"\x27\s]+',x.decode(errors='replace')) if q[6:]!=n)
 return h
two=closure(S/'vc-r94-duel-ground-relief-web-source','frontier_r62_duel_art_view.tscn')
six=closure(S/'vc-r102-fair-six-native-proof/project','frontier_r46_parallel_fronts_view.tscn')
# Only compare previously existing shared paths, not the new route-exclusive
# exact namespace overlays (which intentionally have small route diffs).
shared={}
for mode,old in [('two',two),('six',six)]:
 shared[mode]={n:{'historical_sha256':old[n],'current_expected_sha256':expected[n],'base_R125_sha256':base[n],'resolution':'R126_quality_source' if n in rows else 'R125_exact_shared_source'} for n in sorted(set(old)&set(base)) if old[n]!=expected[n]}
# Exact carried native route code, art binds and neutral layout. Confirm
# no source drift from prior successful native product paths.
carry={}
for n in r122['files']:
 if n in ['project.godot','export_presets.cfg','frontier_r51_spacing_view.gd','frontier_r121_native_match_router.gd']:continue
 assert sha(O/n)==r122['files'][n]['new_sha256'],n
 carry[n]=sha(O/n)
receipt={'schema':'vc-r127-native-combined-router-current-quality-source/1','base':'vc-r125-four-ground-ore-meta-private-source/project','actual_R125_import_receipt_sha256':sha(A/'actual-import-receipt.json'),'source_base_count':len(base),'expected_source_count':len(expected),'expected_source_ledger_sha256':sha(D/'expected-source-files.json'),'R126_quality_hold_receipt_sha256':sha(Q/'actual-import-hold-receipt.json'),'R127_quality_indent_correction_sha256':sha(R/'source-receipt.json'),'R127_corrected_view_before_route_delta_sha256':sha(R/'frontier_r51_spacing_view.gd'),'actual_R126_prior_native_route_receipt_sha256':sha(actual_prior),'native_prior_route_status':'PASS_ONLY_OLD_R122_COMBINED_SOURCE','native_prior_duel_HD_qualified':True,'native_prior_actual_gameplay':[{k:r[k] for k in ['count','movement','gather','paid_house','returned_to_shared_title']} for r in prior['actual']['routes']],'default_native_admitted':[4],'default_web_admitted':[4],'private_native_candidate_admission_separate':True,'new_combined_runtime':False,'new_combined_web':False,'public':False,'all_old_R122_route_exclusive_sources_except_router_exact':carry,'files':rows,'shared_historical_differences':shared,'shared_raw_aliases':r122['exact_shared_raw_aliases'],'new_binary_bytes':0}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('files',len(rows),'bytes',sum(v['bytes'] for v in rows.values()),'expected count',len(expected),'shared mismatches', {k:len(v) for k,v in shared.items()},'receipt',sha(D/'source-receipt.json'))
