#!/usr/bin/env python3
"""Audit actual R72 actual combined source-only candidate and prepare a future one-shot private export.
Default READ-ONLY. --execute absent-target is explicit; no browser/deploy."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
import freeze_candidate as fc
PIN_PATH=HERE/'candidate-pin.json'
PIN=None
TARGET=None
NATIVE_PROOF=None
SOURCE=None
IMPORTS=None
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
HELPER=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
STEM='frontier-r79-native-product-lease'
SCENE='res://frontier_r51_spacing_view.tscn'
OLD={'9f3acf515f29f47120d92aad797c30cbbe8813f717d44c38228b6f44e048f390','aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250','228312c098d7d6790a1114984f2a11d4ba7efa214f856f09ec4727fce10b935e'}
REQUIRED=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r53_spacing_current_terrain.gd','frontier_r53_spacing_district_contact.gd','frontier_r53_spacing_gate_forecourt.gd','frontier_r61_native_presentation_bridge.gd','frontier_r77_startup_transition_bridge.gd','frontier_r78_native_detailed_keep.gd','frontier_r76_competitive_growth.gd','frontier_r76_research_ai_policy.gd','frontier_r70_native_four_hd.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r66_command_art_hud.gd','frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r67_committed_infantry_motion.gd','frontier_r67_native_immersive_title.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_compact_fortified_match.gd','frontier_team_match.gd','frontier_team_view.gd']
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd','proof_r55_spacing_three_native.gd','proof_r62_native_lease.gd','proof_r66_spacing_squad_formation.gd','proof_r68_product_native.gd','proof_r69_startup_transition.gd','proof_r72_native_combined.gd','proof_r74_native_combined.gd','proof_r77_native_combined.gd','proof_r78_native_detailed_keep.gd','proof_r79_native_combined.gd','proof_r81_native_combined_post.gd','proof_r76_paid_military_research.gd','qualify_competitive_growth.gd']
PROOF=None
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',TEMPLATE:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',HELPER:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'}
def load_pin(expected):
 global PIN,TARGET,NATIVE_PROOF,SOURCE,IMPORTS,PROOF
 need(re.fullmatch('[0-9a-f]{64}',expected) and sha(PIN_PATH)==expected,'exact combined source pin')
 PIN=json.loads(PIN_PATH.read_text());need(PIN['schema']=='vc-r79-exact-combined-candidate-pin/1' and not PIN['actual_native_run'] and not PIN['actual_gpu'] and not PIN['actual_export'],'source-only pin')
 PROOF=Path(PIN['root_receipt']);PINS[PROOF]=PIN['root_receipt_sha256'];TARGET=Path(PIN['source_project']).parent;NATIVE_PROOF=Path(PIN['native_proof_target']);SOURCE=PIN['source'];IMPORTS=PIN['imports']
 PINS[NATIVE_PROOF/'proof-target-receipt.json']=expected
def raw_hd(source):
 paths=[k for k in source if k.startswith('art/native-r70-hd/') and (k.endswith('.bin') or k.endswith('.json'))]
 need(len(paths)==6 and sum(k.endswith('.bin') for k in paths)==5,'exact raw five HD maps and credits')
 return {k:source[k] for k in paths}
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(root,in_imports=False,all_files=False):
 d={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'unexpected symlink '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if in_imports:
   if rel.parts[:2]!=('.godot','imported'):continue
  elif not all_files and any(q.startswith('.') for q in rel.parts):continue
  d[str(rel)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def audit():
 need(PIN is not None,'load actual merged source pin first')
 for p,h in PINS.items():need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact pin '+str(p))
 base=Path(PIN['source_project']);source,currentimports,allrows=fc.candidate_pins(base)
 need(manifest(source)==SOURCE and manifest(currentimports)==IMPORTS and manifest(allrows)==PIN['full'],'exact combined imported source closure')
 return base,source,currentimports,allrows
def validate_actual(q,independent_roles=None):
 need(q['schema']=='vc-r79-native-combined-art-live-intent-proof/1' and q['pass'] is True and q['failures']==[] and q['synthetic_host_attestation_for_native_state_only'] is True and not q['actual_gpu'] and not q['actual_browser_overlay'] and not q['actual_pixels'],'actual native state only')
 hd=q['actual_native_hd'];hud=q['actual_native_hud'];k=q['actual_native_detailed_keep'];slots=k['native_2k_structural_slots']
 need(hd['native_ground_actual_bound'] and hd['ground_source_pixels']==[2048,2048] and hd['actual_own_warden_structural_slots']==[] and bool(hd['old_query_structural_slots_not_rendered']) and k['actual_visible_detail'] and k['original_visible_query_body_retained'] and k['source_asset_sha256']=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k['source_triangles']==15600 and k['old_query_triangles']==8570 and q['actual_old_query_surface_count']==23 and q['actual_old_query_mesh_triangles']==8570 and len(independent_roles if independent_roles is not None else k['actual_mesh_roles'])==6 and (independent_roles if independent_roles is not None else k['actual_mesh_roles'])['stone_l1']==7232 and len(slots)==1 and slots[0]['diffuse_pixels']==2048 and slots[0]['normal_pixels']==slots[0]['arm_pixels']==1024 and slots[0]['diffuse_sha256']=='de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041','actual active new detailed keep/ground, hidden old slots excluded')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'] and hud['actual_css_scale'] is None and not hud['actual_css_scale_measured'] and hud['actual_layout_scale']==1.0 and hud['actual_layout_scale_source']=='native_logical_reference_headless' and hud['actual_web_css_viewport']==[] and not hud['actual_touch_reference_hold'],'actual HUD logical geometry no invented CSS')
 need(q['actual_rejected_gates']['explicit_opt_in'] is False and len(q['actual_accepted_gates'])>=17 and all(v is True for v in q['actual_accepted_gates'].values()) and q['old_offer_tick']<q['native_tick_before_atomic_intent']<=q['frozen_tick'] and q['heartbeat_sequence']>q['frozen_sequence'] and re.fullmatch('[a-f0-9]{64}',q['frozen_digest']) and q['actual_expiry_reason']=='startup_transition_expired' and q['last_tick']>q['frozen_tick'],'actual atomic current native scene, all gates, digest, resume restore')
def verify_native():
 need((NATIVE_PROOF/'native.exit').read_text().strip()=='0','actual combined native proof passed before export')
 need(manifest(rows(NATIVE_PROOF/'project',all_files=True))==PIN['proof_full'],'actual proof tree unchanged')
 log=NATIVE_PROOF/'native.log';text=log.read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean native proof')
 marks=[x.split('R79_NATIVE_COMBINED_PRODUCT_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R79_NATIVE_COMBINED_PRODUCT_PROOF ')]
 need(len(marks)==1,'one actual native combined proof marker')
 q=json.loads(marks[0])
 # Historical exact R81 state proof passed all assertions including 6 roles,
 # but its shallow receipt dictionary was cleared at scene teardown. Do not
 # modify or pretend the old log contained roles; require independent same-
 # source keep proof with actual roles, and actual direct query metrics.
 need(sha(log)=='cea3fb51965c731e847d98c43ee427d00d911731915b1a13aefa27d4834873af' and q['actual_native_detailed_keep']['actual_mesh_roles']=={},'exact prior transparent serialization omission')
 keep_dir=Path('/workspace/scratch/539b1a9434de/vc-r81-native-detailed-keep-proof')
 krp=keep_dir/'actual-native-receipt.json';kl=keep_dir/'native.log'
 need(sha(krp)=='8815854c6000ce7dfe4df55b6196203deea4f7af8c039904a903368b2e7934e3' and sha(kl)=='4c86dbfb1ba68aacad5cd9aafab415589501e0ffe71ad24400033ae4126f2830','exact independent actual keep evidence')
 krec=json.loads(krp.read_text());km=[x.split('R81_NATIVE_DETAILED_KEEP_PROOF ',1)[1] for x in kl.read_text().splitlines() if x.startswith('R81_NATIVE_DETAILED_KEEP_PROOF ')]
 need(krec['pass'] is True and krec['exit']==0 and krec['errors']==[] and krec['source_unchanged'] and krec['imports_unchanged'] and krec['product_source']==SOURCE and krec['product_imports']==IMPORTS and len(km)==1 and json.loads(km[0])==krec['actual'],'actual same-source keep proof')
 detail=krec['actual']['binding'];roles=detail['actual_mesh_roles']
 need(roles=={'dark_l1':1260,'dressed_l1':6702,'iron_l1':84,'lead_l1':94,'stone_l1':7232,'wood_l1':228} and sum(roles.values())==15600 and {k:v for k,v in detail.items() if k!='actual_mesh_roles'}=={k:v for k,v in q['actual_native_detailed_keep'].items() if k!='actual_mesh_roles'},'independent real exact same detail binding and all six material roles')
 validate_actual(q,roles)
 return {'actual_native_run':True,'process_exit':0,'raw_native_log_sha256':sha(log),'proof_target_receipt_sha256':sha(NATIVE_PROOF/'proof-target-receipt.json'),'actual':q,'independent_role_map_evidence':{'receipt_sha256':sha(krp),'raw_sha256':sha(kl),'actual_roles':roles,'reason':'combined raw omitted mutable nested dict after scene teardown; original log preserved, same-source standalone keep evidence separately verified'},'actual_gpu':False,'browser':False}
def execute(out,base,source,imports,allrows):
 actual_native=verify_native()
 out=out.absolute();need(not out.exists() and out.parent.is_dir() and not out.resolve().is_relative_to(TARGET.resolve()) and not TARGET.resolve().is_relative_to(out.resolve()),'fresh isolated target')
 bytes_total=sum(p.stat().st_size for p in base.rglob('*') if p.is_file())
 need(shutil.disk_usage(out.parent).free>=bytes_total+170*1024**2,'disk guard: independent source, export and reserve')
 out.mkdir();project=out/'project';shutil.copytree(base,project,copy_function=shutil.copy2)
 need(rows(project,all_files=True)==allrows,'exact independent native export copy')
 for p in base.rglob('*'):
  if p.is_file():need((p.stat().st_dev,p.stat().st_ino)!=((project/p.relative_to(base)).stat().st_dev,(project/p.relative_to(base)).stat().st_ino),'source hardlink forbidden')
 for name in ('data','cache','config','output'):(out/name).mkdir()
 templates=out/'data/godot/export_templates/4.6.3.stable';templates.mkdir(parents=True)
 template_target=templates/'web_nothreads_release.zip'
 if TEMPLATE.stat().st_dev==templates.stat().st_dev:os.link(TEMPLATE,template_target)
 else:shutil.copy2(TEMPLATE,template_target)
 need(sha(template_target)==PINS[TEMPLATE],'exact template copy across cloud filesystems')
 env=dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'))
 log=out/'export.log';dest=out/'output'
 with log.open('x') as f:subprocess.run([str(ENGINE),'--headless','--path',str(project),'--export-release','Web',str(dest/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
 need(not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log.read_text()),'actual export error, HOLD no retry')
 after=rows(project);need(all(after.get(k)==v for k,v in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(after)-set(source)) and rows(project,True)==imports,'exact post-export source/imports; HOLD on mismatch')
 need(rows(base,all_files=True)==allrows and sha(TEMPLATE)==PINS[TEMPLATE],'qualified native base unchanged')
 pack=dest/(STEM+'.pck');need(sha(pack) not in OLD,'old pack rejected')
 sys.path.insert(0,str(HELPER.parent));from inspect_spacing_pck import inspect_spacing
 packed=inspect_spacing(pack,SCENE,REQUIRED,EXCLUDED)
 from inspect_spacing_pck import Pack
 raw=raw_hd(source);actual_pack=Pack(pack)
 need(all(hashlib.sha256(actual_pack.read(n)).hexdigest()==h for n,h in raw.items()),'all five real HD raw textures and credits packed exactly')
 packed['actual_raw_hd_files']=raw
 title_credits={n:source[n] for n in ('art/native-r76-title/ASSET-CONVERSION-RECEIPT.json','art/native-r76-title/TEVY-CASTLE-CC0.json')}
 need(all(hashlib.sha256(actual_pack.read(n)).hexdigest()==h for n,h in title_credits.items()),'actual title source credits packed')
 packed['actual_title_credits']=title_credits
 html=(dest/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'actual no-thread config')
 cfg=json.loads(m[0]);need(cfg.get('executable')==STEM and cfg.get('experimentalVK') is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size and cfg['fileSizes'][STEM+'.wasm']==(dest/(STEM+'.wasm')).stat().st_size,'exact export config')
 files={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in dest.iterdir() if p.is_file()}
 need(set(files)=={STEM+'.'+x for x in ('html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png')},'actual exact export closure')
 receipt={'schema':'vc-r79-actual-native-product-export/1','actual_export':True,'browser':False,'public':False,'pack_sha256':sha(pack),'source':manifest(after),'imports':manifest(imports),'actual_combined_source_receipt_sha256':PINS[PROOF],'actual_native_combined_proof':actual_native,'actual_combined_candidate_pin_sha256':sha(PIN_PATH),'actual_gpu_browser_pending':True,'export_log_sha256':sha(log),'packed_resource_proof':packed,'files':files,'config':cfg,'post_export_route_proof_pending':True}
 (out/'export-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
def main():
 p=argparse.ArgumentParser();p.add_argument('--execute',type=Path);p.add_argument('--candidate-sha',required=True);a=p.parse_args();load_pin(a.candidate_sha)
 base,s,i,allrows=audit()
 result={'schema':'vc-r79-native-product-export-recipe-audit/1','audit_pass':True,'source':manifest(s),'imports':manifest(i),'full_tree':manifest(allrows),'actual_export':False,'browser':False,'public':False,'actual_combined_source_receipt_sha256':PINS[PROOF],'actual_gpu_browser_pending':True}
 if a.execute:result=execute(a.execute,base,s,i,allrows)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
