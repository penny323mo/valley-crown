#!/usr/bin/env python3
"""Exact R336 source-only packing plan; refuses to claim not-yet-created import/UID/PCK."""
from pathlib import Path
import hashlib,json,re,sys,fnmatch,shutil,zstandard,struct
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r329-integrated-private-source';P=B/'project';O=W/'vc-r336-integrated-six-cartway-pine-growth-menu-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,x):need(sha(p)==x,'exact pin '+str(p));return json.loads(p.read_text())
a=read(B/'actual-import-receipt.json','37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00');b=read(B/'source-receipt.json','6eecfb62cba0acbdc3b2964d72d3486f158af7a131ecd981dcbe10c4c7744bb8')
o=read(O/'source-receipt.json','bf7abdea125aefc68ccad73d0e7f4e639765b3e85f0a5fbfe45acb8e2afae822')
need(o['final_sealed'] and not o['actual_import'] and not o['actual_export'] and o['base_actual_import_receipt_sha256']==sha(B/'actual-import-receipt.json') and o['base_source_receipt_sha256']==sha(B/'source-receipt.json') and a['actual_uid_path_to_id_map_exact'] and a['actual_uid_records']==1192,'actual R329 and sealed source-only R336')
s=read(B/'actual-source-files.json',a['source_files_sha256']);i=read(B/'actual-import-files.json',a['import_files_sha256']);f=read(B/'actual-full-files.json',a['full_files_sha256'])
need(len(s)==2643 and len(i)==810 and len(f)==3545 and s=={k:v for k,v in f.items() if not k.startswith('.godot/')} and i=={k:v for k,v in f.items() if k.startswith('.godot/imported/')},'exact old closure')
need(all(sha(P/k)==v for k,v in f.items()),'full original actual source and cache bytes retained')
target=read(O/'expected-source-files.json',o['expected_source_files_sha256']);full=read(O/'expected-pre-import-full-files.json',o['expected_pre_import_full_files_sha256'])
need(i==read(O/'expected-import-files.json',o['expected_import_files_sha256']) and target==s|{k:v['after'] for k,v in o['changed_source'].items()} and full==f|{k:v['after'] for k,v in o['changed_source'].items()},'closed exact source overlay and immutable previous810 imports')
for k,v in o['changed_source'].items():
 p=W/v['from'];need(sha(p)==v['after']==target[k] and p.stat().st_size==v['bytes'] and s.get(k)==v['before'],'exact review lane source '+k)
 if v['patch']:need(sha(W/v['patch'])==v['patch_sha256'],'exact patch '+k)
need(set(o['new_source_sidecars'])=={'frontier_r332_six_pine_alpha.gd.uid'} and not o['new_imports'],'new script UID only anticipated, no new import')
ex=read(W/'vc-r329-split-native-only-export/export-receipt.json','6bdd16da2bac9b4af16c46d3799bef3dab15d663bd728432f6cb70e467741b6a')
path=Path('/tmp/vc-r329-native-export-artifacts/output/frontier-r329-native-playable-private.pck');need(sha(path)==ex['pack_sha256']=='4dd3884007ce5d820bf6c0545cad502fbd6fc85a323d7027f0b04e3398317d55','exact retained actual R329 pack')
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration');from inspect_spacing_pck import Pack
pack=Pack(path);prior=ex['audit'];raw=prior['raw_native_hd_sources'];packed=prior['packed_imports']
need(len(raw)==145 and sum(k.endswith('.bin') for k in raw)==77 and len(packed)==405 and all(h(pack.read(k))==v==s[k] for k,v in raw.items()) and all(h(pack.read(k))==v==i[k] for k,v in packed.items()),'all previous actual packed original sources/imports')
delta={}
for k,v in o['changed_source'].items():
 if k.endswith('.gd'):
  if v['before'] is None:
   need(k not in pack.entries and k+'.remap' not in pack.entries and k.removesuffix('.gd')+'.gdc' not in pack.entries,'new helper absent prior PCK')
   delta[k]={'prior_packed_absent':True,'candidate_source_sha256':v['after'],'actual_new_compiled_unverified':True}
  else:
   p=pack.remap(k);data=pack.read(p);need(data.startswith(b'GDSC'),'actual prior compiled '+k)
   delta[k]={'prior_packed_path':p,'prior_packed_sha256':h(data),'prior_packed_bytes':len(data),'candidate_source_sha256':v['after'],'actual_new_compiled_unverified':True}
need(len(delta)==6 and sum(x.get('prior_packed_absent',False) for x in delta.values())==1,'five existing compiled changed plus new pine helper')
shader='frontier_r142_six_ground.gdshader';need(h(pack.read(shader))==s[shader]=='8e6f01e6fbfd886de23a90ad63b281a5027c162ee834db02073e5fa9aa75ca4b' and target[shader]=='0093a5c15acb6f3811a7b4f061fb7d46341f13fa3e64207e582cb5a8f69c96c2','actual prior packed raw ground shader and exact candidate source')
forecourt='frontier_r296_six_forecourt.gdshader';need(h(pack.read(forecourt))==s[forecourt] and forecourt not in o['changed_source'],'retained prior exact forecourt shader')
preset=(P/'export_presets.cfg').read_text();filters=re.search(r'^include_filter="([^"]*)"$',preset,re.M).group(1).split(',');need('art/native-r82-environment/*.bin' in filters and 'art/native-r82-environment/*.json' in filters and target['export_presets.cfg']==s['export_presets.cfg'],'existing raw include patterns already exact; no extra preset change')
raw_new={k:v['after'] for k,v in o['changed_source'].items() if k.startswith('art/')}
need(len(raw_new)==2 and all(k not in pack.entries and any(fnmatch.fnmatch(k,pat) for pat in filters) for k in raw_new),'two source raw additions existing exact wildcard include')
new_helper=(W/o['changed_source']['frontier_r332_six_pine_alpha.gd']['from']).read_text();wood=(W/o['changed_source']['frontier_r293_six_woodland.gd']['from']).read_text()
orig='art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin';need(h(pack.read(orig))==s[orig]=='2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4','exact original packed pine photo crop')
need('owner._r293_scope(v)' in new_helper and 'OS.get_cmdline_user_args()' not in new_helper and 'r218_identity()' in wood,'new pine preview existing exact six route scope; no new flag')
reg=read(D/'pine-regeneration-receipt.json','775ea79feaf846dbfbd90de0c54dce6f03b071eae6f6992b9dd2ec1e43826218')
for k,v in raw_new.items():need(reg['outputs'][Path(k).name]['sha256']==v and reg['outputs'][Path(k).name]['independent_regeneration_byte_exact'],'independent exact original derivative replay')
binpath=next(k for k in raw_new if k.endswith('.bin'));provenance=next(k for k in raw_new if k.endswith('.json'))
j=json.loads((W/o['changed_source'][provenance]['from']).read_text());z=(W/o['changed_source'][binpath]['from']).read_bytes();d=zstandard.ZstdDecompressor().decompress(z,max_output_size=j['raw_bytes'])
need(h(d)==j['raw_sha256']=='d4391d3378ed304d600cf6827a074e453cf8533e79755606e77c5f9fa80d84d0' and len(d)==j['raw_bytes']==7614332 and j['lower_mip_count']==10 and j['actual_top_visible_rgba_unchanged'] and j['actual_top_alpha_unchanged'],'exact derived compression and original alpha/top visible pixels')
# Retained original UID map: no claim the R336 generator has created a UID.
from importlib import util
spec=util.spec_from_file_location('prior_recipe',W/'vc-r329-split-private-six-web-prep/recipe.py');prior_recipe=util.module_from_spec(spec);spec.loader.exec_module(prior_recipe)
rows=prior_recipe.uid_rows(pack.read('.godot/uid_cache.bin'));actual_rows=prior_recipe.uid_rows((P/'.godot/uid_cache.bin').read_bytes())
mp=read(B/'actual-uid-path-map-files.json',a['actual_uid_semantic_map_sha256'])
need(rows==actual_rows==mp and len(rows)==1192 and h(pack.read('.godot/uid_cache.bin'))==a['actual_post_uid_cache_sha256'],'exact prior1192 UID rows and prior packed raw bytes')
need('res://frontier_r332_six_pine_alpha.gd' not in rows,'new UID not generated yet')
flags=prior_recipe.FLAGS;need(len(flags)==16 and flags[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'],'exact unchanged flags')
for name,closure in [('beech',prior['compiled_resources']['actual_R299_woodland_packed_auth_closure']),('worker',prior['compiled_resources']['actual_R316_worker_packed_pins']),('cap',prior['compiled_resources']['actual_R317_active_cap_packed_pins'])]:
 for k,v in closure.items():need(h(pack.read(k))==v,'exact prior '+name+' '+k)
for k,v in prior['compiled_resources']['actual_R316_title_font_packed_closure'].items():
 need(h(pack.read(k+'.import'))==v['packed_remap_sha256'] and prior_recipe.validate_font_payload(pack.read(next(x for x in packed if x.startswith('.godot/imported/'+Path(k).name+'-') and x.endswith('.fontdata'))),(P/k).read_bytes())==v['actual_uncompressed_sha256'],'exact prior genuine HK font')
# Conservative next sizing only. Actual importer/UID and export's cache
# may differ slightly; recompute original guard on actual R336 after receipt.
workspace=sum((P/k).stat().st_size for k in f if not prior_recipe.immutable_art_link(k))+prior_recipe.Z.stat().st_size+128*1024**2
for k,v in o['changed_source'].items():
 if not prior_recipe.immutable_art_link(k):workspace+=v['bytes']-((P/k).stat().st_size if v['before'] else 0)
workspace+=1024**2
tmp=sum(v['bytes'] for v in ex['files'].values())+sum(o['changed_source'][k]['bytes'] for k in raw_new)+4*1024**2+128*1024**2
fw=shutil.disk_usage(W).free;ft=shutil.disk_usage('/tmp').free
o2={'schema':'vc-r336-source-only-split-packing-compatibility-plan/1','exact_source_overlay_receipt_sha256':sha(O/'source-receipt.json'),'exact_actual_prior_source_receipt_sha256':sha(B/'source-receipt.json'),'exact_actual_prior_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'exact_actual_prior_pack_sha256':sha(path),'exact_actual_prior_export_receipt_sha256':sha(W/'vc-r329-split-native-only-export/export-receipt.json'),'candidate_changed_compiled_scripts_expected':delta,'expected_new_uid_path_only':'res://frontier_r332_six_pine_alpha.gd','existing_uid_count':1192,'expected_post_uid_count':1193,'actual_new_uid_value':None,'actual_new_uid_bytes':None,'exact_prior_uid_semantic_map_sha256':a['actual_uid_semantic_map_sha256'],'expected_existing_810_imports_unchanged':True,'expected_packed_405_imports_unchanged':True,'expected_packed_raw_asset_count':147,'expected_packed_raw_binary_count':78,'expected_new_raw_packed_paths':raw_new,'exact_existing_include_patterns':['art/native-r82-environment/*.bin','art/native-r82-environment/*.json'],'export_preset_change_required':False,'actual_new_raw_packed_verified':False,'actual_new_shader_packed_verified':False,'actual_new_compiled_verified':False,'candidate_changed_shader':{'path':shader,'prior_packed_sha256':s[shader],'candidate_source_sha256':target[shader]},'retained_actual_forecourt_shader_sha256':s[forecourt],'exact_original_pine_photo_crop_sha256':s[orig],'exact_pine_regeneration_receipt_sha256':sha(D/'pine-regeneration-receipt.json'),'expected_import_scope':'new helper .gd.uid only; no resource importer for .bin/json with existing exact explicit wildcard, no actual new UID/cache claim','private_user_args':flags,'default_web':[2,4],'explicit_private_web':[2,4,6],'disk_preflight_estimate_only':{'workspace_required_estimate':workspace,'workspace_free':fw,'tmp_required_estimate':tmp,'tmp_free':ft,'guard_pass_estimate':fw>=workspace and ft>=tmp,'fresh_actual_import_export_guard_required':True},'actual_export':False,'actual_stage':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'public':False}
(D/'source-only-packing-plan.json').write_text(json.dumps(o2,sort_keys=True,indent=2)+'\n')
print(sha(D/'source-only-packing-plan.json'))
