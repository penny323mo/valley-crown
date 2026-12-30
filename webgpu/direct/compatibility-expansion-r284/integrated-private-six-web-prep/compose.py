#!/usr/bin/env python3
"""Exact R283 source/import + reviewed private six source. No clone/import/export/runtime or Git."""
import hashlib,json,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r283-integrated-private-source';P=B/'project';Q=W/'vc-r283-integrated-round-towers-placement-prep';R=W/'vc-r272-reviewed-six-web-over-r276-prep';A=W/'vc-r276-integrated-private-source'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
a=load(B/'actual-import-receipt.json','93673cc9760978902e2056e5007d094a38f165d44385ab117990899bc2fe1b45');b=load(B/'source-receipt.json','15d6b79a55178fbbd197f4149334bd4821cb55d2978f91a6d77728aed16443d8');q=load(Q/'source-receipt.json','3f47cbe76c2ab2bfc31aaf57a9c6c10db32cdcfe334f0ea3df8f9e202ae78334');r=load(R/'source-receipt.json','030d10412146fb249fdb80c025867ac57e0a6b19e12d2e7256135509245954d2')
need(a['actual_import_exit']==0 and a['changed_imports']=={} and a['shared_mutable_inode_count']==0 and a['candidate_overlay_receipt_sha256']==sha(Q/'source-receipt.json') and b['candidate_overlay_receipt_sha256']==a['candidate_overlay_receipt_sha256'] and b['actual_materialization'] and a['source_receipt_sha256']==sha(B/'source-receipt.json'),'actual R283 source closure')
src=load(B/'actual-source-files.json',a['source_files_sha256']);imp=load(B/'actual-import-files.json',a['import_files_sha256']);full=load(B/'actual-full-files.json',a['full_files_sha256'])
need(len(src)==2626 and len(imp)==806 and len(full)==3522 and src=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imp=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'actual R283 full ledger closure')
need(src==load(Q/'expected-source-files.json',q['expected_source_files_sha256']) and imp==load(Q/'expected-import-files.json',q['expected_import_files_sha256']),'actual R283 expected source/import exact')
a276=load(A/'actual-import-receipt.json',r['base_actual_import_receipt_sha256']);s276=load(A/'actual-source-files.json',a276['source_files_sha256']);need(imp==load(A/'actual-import-files.json',a276['import_files_sha256']),'same actual R276 import ledger')
changed283={k for k in set(src)|set(s276) if src.get(k)!=s276.get(k)}
need(changed283==set(q['changed_source'])=={'frontier_r51_spacing_view.gd','frontier_r78_native_detailed_keep.gd'} and not (changed283&set(r['changed_source'])),'exact disjoint source changes')
need(all(src[k]==q['changed_source'][k]['after']==sha(P/k) for k in changed283),'actual placement and round-tower sources preserved')
# Explicit original R218 JSON remains unchanged and is included by prior exact review patch.
manifest='candidate-layout-balanced-r218.json';need(src[manifest]==sha(P/manifest)=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf','original R218 raw bytes')
need(r['default_private_web_admitted']==[2,4] and r['default_native_admitted']==[2,4,6] and r['six_web_only_argument']=='--r272-private-six-balanced-web','prior explicit private gate')
changes={}
for k,row in r['changed_source'].items():
 old=P/k;new=R/k;patch=R/(k+'.patch')
 need(src[k]==s276[k]==row['before']==sha(old) and row['after']==sha(new) and row['patch_sha256']==sha(patch),'reviewed R272 actual unchanged R283 base '+k)
 for args,path,expected in [([],old,new),(['-R'],new,old)]:
  actual=subprocess.run(['patch','--batch','--fuzz=0','--silent',*args,'--output','-','--input',str(patch),str(path)],capture_output=True,check=True).stdout
  need(actual==expected.read_bytes(),'exact no-fuzz forward/inverse '+k)
 changes[k]={**row,'exact_forward_inverse_restores_actual_r283':True,'from':str(new.relative_to(W))}
newsrc=src|{k:v['after'] for k,v in changes.items()};newfull=full|{k:v['after'] for k,v in changes.items()}
for name,data in [('source',newsrc),('import',imp),('pre-import-full',newfull)]:dump(D/('expected-'+name+'-files.json'),data)
need(len(changes)==7 and len(newsrc)==2626 and len(imp)==806 and len(newfull)==3522,'exact expected scope')
keep=['frontier_r51_spacing_view.gd','frontier_r78_native_detailed_keep.gd','frontier_r178_native_meadow_understory.gd','frontier_r219_native_horse_detail.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r51_spacing_ai.gd','frontier_r50_timber_reserved_contacts_candidate.gd',manifest]
need(all(newsrc[k]==src[k]==sha(P/k) for k in keep),'actual tower/placement, horse/understory, maps, rules, art preserved')
# Ensure no implicit mode admission change and exact raw include token; not actual pack proof.
router=(R/'frontier_r121_native_match_router.gd').read_text();preset=(R/'export_presets.cfg').read_text()
need('const WEB_ADMITTED:Dictionary={2:true,4:true}' in router and 'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}' in router and 'const R272_WEB_ARG="--r272-private-six-balanced-web"' in router and 'candidate-layout-balanced-r102.json,candidate-layout-balanced-r218.json,' in preset,'guarded explicit source option and export filter')
out={'schema':'vc-r284-r283-reviewed-private-six-web-source-only/1','public':False,'source_only':True,'actual_runtime':False,'actual_import':False,'actual_export':False,'actual_raster':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':sha(B/'actual-source-files.json'),'base_import_files_sha256':sha(B/'actual-import-files.json'),'base_full_files_sha256':sha(B/'actual-full-files.json'),'source_component_receipt_pins':{str(p.relative_to(W)):sha(p) for p in [Q/'source-receipt.json',R/'source-receipt.json',A/'actual-import-receipt.json']},'changed_source':changes,'unchanged_critical_source_pins':{k:src[k] for k in keep},'new_immutable_raw':{},'new_source_sidecars':[],'new_imports':[],'expected_source_count':2626,'expected_import_count':806,'expected_full_count':3522,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'default_private_web_admitted':[2,4],'default_native_admitted':[2,4,6],'six_web_only_argument':'--r272-private-six-balanced-web','exact_r218_raw_manifest':{manifest:sha(P/manifest)},'source_observation_predicates_sha256':sha(R/'proof-gates.mjs'),'scope':'Exact actual R283 round tower+placement candidate plus seven reviewed R272 private six Web source changes. Original R218 raw manifest explicitly included in export preset; exact R218 model/tick0 input and no-save gate, default 2/4 unchanged. No new actual pack or runtime. Prior R218 opening lane distance equality is not six Web qualification, no gameplay/balance claims.'}
dump(D/'source-receipt.json',out)
print('R284_SOURCE_ONLY',sha(D/'source-receipt.json'),len(changes),len(newsrc),len(imp),len(newfull))
