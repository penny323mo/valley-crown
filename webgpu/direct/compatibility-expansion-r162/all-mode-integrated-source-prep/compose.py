from pathlib import Path
import hashlib,json,re,shutil,importlib.util
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
B=W/'vc-r160-integrated-product-slate-source-prep';P=W/'vc-r143-four-chainmail-ridge-private-source/project'
R=W/'vc-r157-all-map-native-prep';A=W/'vc-r144-six-hd-paid-growth-native-actual/project'
T=W/'vc-r158-native-direct-mode-title-prep';U=Path('/tmp/vc-r128-prep/combined-current-import-native')
O=D/'overlay';O.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
def check(p,z):assert sha(p)==z,(p,sha(p),z);return json.loads(p.read_text())
b=check(B/'receipt.json','acf4a8120461b26b6e796046959f19e8d92ec91380ecd2cd340ab05b3132c0b3')
r=check(R/'source-receipt.json','04787cd76f221d8b5b61c40654dc123b89acae90b38545c270ba3ea2704d5f53')
t=check(T/'source-receipt.json','4a2c31fe051c1a37000ffdedccb1e59073711646f80f0716b34da3a951984807')
prior=check(W/'vc-r128-current-R127-combined-native-actual/actual-native-receipt.json','37e40f5337900898ee53339a1ed9141194e2e4f55091f28b1a75bb18134bd0dc')
assert prior['verdict']=='PASS'
u=json.loads((U/'source-receipt.json').read_text())
base=check(B/'expected-source-files.json',b['expected_source_files_sha256']);full=check(B/'expected-pre-import-full-files.json',b['expected_pre_import_full_files_sha256']);imports=check(B/'expected-import-files.json',b['expected_import_files_sha256'])
routes=check(R/'expected-source-files.json',r['expected_source_sha256']);ri=check(R/'expected-import-files.json',r['expected_import_sha256'])
assert imports==ri and len(imports)==788 and len(base)==2442 and len(routes)==2450
def current(n):
 p=B/'overlay'/n if n in b['changed_source'] else P/n
 assert sha(p)==base[n],n
 return p
def alt(n):
 if n in r['overlay']:
  x=r['overlay'][n];p=W/x['folder']/n
 else:p=A/n
 assert sha(p)==routes[n],n
 return p
rows={}
def put(n,p,role,raw=None):
 assert n not in rows
 dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True)
 if raw is None:shutil.copyfile(p,dst)
 else:dst.write_text(raw)
 rows[n]={'before':base.get(n),'after':sha(dst),'bytes':dst.stat().st_size,'role':role}
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
# Shared source always from current R160; every old-only route file uses the exact R157 ledger.
differ={n:(base[n],routes[n]) for n in base.keys()&routes.keys() if base[n]!=routes[n]}
assert set(differ)=={'export_presets.cfg','frontier_r106_native_cobblestone.gd','frontier_r118_spacing_records_title.gd','frontier_r122_native_ore_detail.gd','frontier_r51_spacing_view.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r70_native_four_hd.gd','frontier_r82_native_environment.gd','frontier_r89_native_courtyard.gd','frontier_r95_native_lead_roof.gd','frontier_v14_civic_product_district_ground.gdshader','frontier_v14_civic_product_ground.gdshader','frontier_v19_timber_gate_forecourt_ground.gdshader','project.godot'}
router='frontier_r121_native_match_router.gd'
for n in sorted(routes.keys()-base.keys()):
 if n==router:continue
 put(n,alt(n),'exact_R157_route_only')
assert len(rows)==44
# Keep native private admission, Web4, and strengthen current hub predicate to avoid a route while verified Continue/load/save owns title.
old=alt(router).read_text()
assert 'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}' in old and 'const WEB_ADMITTED:Dictionary={4:true}' in old
new=replace(old,'and not v.lab_new_pending and is_instance_valid(v.lab_menu)','and not v.lab_new_pending and not v.r148_continue_busy and not v.save_busy and is_instance_valid(v.lab_menu)')
put(router,None,'R157_private_router_plus_R148_busy_fence',new)
# Actual prior route-only observer hook; prior modal is superseded by R158 direct choices, never reinsert legacy modal.
n='frontier_r51_spacing_view.gd';current_view=current(n);assert sha(current_view)==t['view_variants']['r148_forward']['base_view_sha256']
r158=T/'r148-forward'/n;assert sha(r158)==t['view_variants']['r148_forward']['view_sha256']
spec=importlib.util.spec_from_file_location('r158_compose',T/'compose.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
s=mod.rebase_view(current_view.read_text());assert s.encode()==r158.read_bytes()
needle='\tJavaScriptBridge.eval("window.ValleyCrownSpacingReadback="+JSON.stringify(result)'
s=replace(s,needle,'\tvar router:Node=get_node_or_null("/root/R121NativeMatchRouter")\n\tif router!=null and router.admitted_rows().size()>=2:result["route_epoch"]=router.r122_route_epoch\n'+needle)
assert 'r148_request_continue' in s and 'r147_' in s and '_r122_open_match_selector' not in s
put(n,None,'R160_exact_view_plus_R158_inline_and_R128_route_observer',s)
# Existing title artwork/presentation only replaced from exact R158 over old title; R148 records subclass remains R160.
for n,c in t['changes'].items():
 assert base.get(n)==c['before'] and sha(T/n)==c['after']
 put(n,T/n,'R158_exact_native_inline_selector')
n='project.godot';s=current(n).read_text();assert '[autoload]' not in s
put(n,None,'R128_router_autoload_replay',replace(s,'[display]','[autoload]\nR121NativeMatchRouter="*res://frontier_r121_native_match_router.gd"\n[display]'))
n='export_presets.cfg';s=current(n).read_text();m=re.search(r'^include_filter="([^"]*)"$',s,re.M);assert m
extra='candidate-layout-balanced-r102.json,art/duel-r67-hd/*.json';assert extra not in m.group(1)
put(n,None,'R128_exact_filter_replay_preserve_R160_assets',s[:m.end(1)]+','+extra+s[m.end(1):])
assert len(rows)==50
# Current exact shared material APIs used by route-exclusive helpers, not stale shader pins.
assert base['frontier_r70_native_four_hd.gd']!=routes['frontier_r70_native_four_hd.gd']
old_hd= (A/'frontier_r70_native_four_hd.gd').read_text();new_hd=current('frontier_r70_native_four_hd.gd').read_text()
for k in ('BASE_SHADER','FORECOURT_SHADER'):
 old_hd=re.sub(r'^const '+k+r'="[^"]*"$','',old_hd,flags=re.M);new_hd=re.sub(r'^const '+k+r'="[^"]*"$','',new_hd,flags=re.M)
assert old_hd==new_hd
old_ct=(A/'frontier_r89_native_courtyard.gd').read_text();new_ct=current('frontier_r89_native_courtyard.gd').read_text()
def normalize_c(s):return re.sub(r'("res://frontier_r51_spacing_view.gd":\{"count":4,"width":257,"shader":")[^"]*("})',r'\1CURRENT\2',s)
assert normalize_c(old_ct)==normalize_c(new_ct)
# Confirm exact source contents for all current shared differing paths, and no current R160 art/records/authority overwritten except three merges.
for n in differ:
 current(n)
expected={**base,**{n:x['after'] for n,x in rows.items()}};assert len(expected)==2488
expected_full={**full,**{n:x['after'] for n,x in rows.items()}}
assert {n:z for n,z in expected_full.items() if not n.startswith('.godot/')}==expected
assert {n:z for n,z in expected_full.items() if n.startswith('.godot/imported/')}==imports
for n in base:
 if n not in rows:assert expected[n]==base[n]
for n in routes.keys()-base.keys():
 if n!=router:assert expected[n]==routes[n]
for n,obj in [('expected-source-files.json',expected),('expected-pre-import-full-files.json',expected_full),('expected-import-files.json',imports)]:save(D/n,obj)
save(D/'receipt.json',{'schema':'vc-r162-unified-all-mode-native-source-only/1','base_R160_receipt_sha256':sha(B/'receipt.json'),'base_R157_receipt_sha256':sha(R/'source-receipt.json'),'base_R158_receipt_sha256':sha(T/'source-receipt.json'),'prior_R128_actual_native_sha256':sha(W/'vc-r128-current-R127-combined-native-actual/actual-native-receipt.json'),'prior_R128_recipe_sha256':sha(U/'source-receipt.json'),'new_overlay':rows,'shared_conflicts_preserve_R160':{n:[*v] for n,v in differ.items() if n not in rows},'merged_current_sources':[n for n in rows if n in base],'expected_source_count':len(expected),'expected_source_sha256':sha(D/'expected-source-files.json'),'expected_pre_import_full_count':len(expected_full),'expected_pre_import_full_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_import_count':len(imports),'expected_import_sha256':sha(D/'expected-import-files.json'),'native_private_admitted':[2,4,6],'web_admitted':[4],'source_only':True,'actual_import':False,'actual_runtime':False,'actual_browser':False,'public':False})
print('R162 recipe',sha(D/'receipt.json'),len(expected),len(expected_full),len(rows))
