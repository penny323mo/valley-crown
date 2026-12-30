#!/usr/bin/env python3
"""Audit actual R72 actual combined source-only candidate and prepare a future one-shot private export.
Default READ-ONLY. --execute absent-target is explicit; no browser/deploy."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
import materialize as fc
TARGET=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-source')
NATIVE_PROOF=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-proof')
SOURCE=[2002,'f4b96c77a8e32eebe0a772e3858e7339aeee1b7c86d4d0c5483b342093313fe2']
IMPORTS=[514,'d131dd6b652cbaaa48583f62c89c85ca175f774af4dd35f1eb758411b6e9d782']
FULL=[2592,'0f587727dc23f8e499c2de52744177c70e8fe90d1f3d68c9605d9274f6b62cc0']
PROOF_FULL=[2593,'055e24c63e373840091343e30c3719986c19444ed2a11075af048a5d4f9a83e8']
PIN_PATH=TARGET/'target-receipt.json'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
HELPER=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
STEM='frontier-r83-native-pulse-product'
SCENE='res://frontier_r51_spacing_view.tscn'
OLD={'6a4b6921d4cc62fe5818a2b3c2825360a5764b8d96a420ce4c39f42d47a0f6f0','9f3acf515f29f47120d92aad797c30cbbe8813f717d44c38228b6f44e048f390','aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250','228312c098d7d6790a1114984f2a11d4ba7efa214f856f09ec4727fce10b935e'}
REQUIRED=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r53_spacing_current_terrain.gd','frontier_r53_spacing_district_contact.gd','frontier_r53_spacing_gate_forecourt.gd','frontier_r61_native_presentation_bridge.gd','frontier_r83_startup_transition_bridge.gd','frontier_r83_startup_pulse_clock.gd','frontier_r82_native_environment.gd','frontier_r82_native_architecture.gd','frontier_r78_native_detailed_keep.gd','frontier_r76_competitive_growth.gd','frontier_r76_research_ai_policy.gd','frontier_r70_native_four_hd.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r66_command_art_hud.gd','frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r67_committed_infantry_motion.gd','frontier_r67_native_immersive_title.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_compact_fortified_match.gd','frontier_team_match.gd','frontier_team_view.gd']
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd','proof_r55_spacing_three_native.gd','proof_r62_native_lease.gd','proof_r66_spacing_squad_formation.gd','proof_r68_product_native.gd','proof_r69_startup_transition.gd','proof_r72_native_combined.gd','proof_r74_native_combined.gd','proof_r77_native_combined.gd','proof_r78_native_detailed_keep.gd','proof_r79_native_combined.gd','proof_r81_native_combined_post.gd','proof_r83_native_watchdog_pulse.gd','proof_r76_paid_military_research.gd','qualify_competitive_growth.gd']
PROOF=PIN_PATH
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',TEMPLATE:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',HELPER:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',PIN_PATH:'3d441c515f2401ceea9e2e36ea489b3f28d8b0e8f71737e928391d5cd5793454',NATIVE_PROOF/'target-receipt.json':'2ef8e1d34da36df9bb3fae3cf155d36efdbb49989221ffc5305103a08b9e1fec',NATIVE_PROOF/'native.log':'4a9513a5e232bffe3bdbc4ae71fb55689e7797e8c2ca560120603a520e059a71',NATIVE_PROOF/'check-only.log':'a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da'}
def raw_hd(source):
 paths=[k for k in source if k.startswith('art/native-r70-hd/') and (k.endswith('.bin') or k.endswith('.json'))]
 need(len(paths)==6 and sum(k.endswith('.bin') for k in paths)==5,'exact raw five HD maps and credits')
 return {k:source[k] for k in paths}
def raw_new_art(source):
 paths=[k for k in source if k.startswith(('art/native-r80-paid-halls/','art/native-r82-architecture/','art/native-r82-environment/')) and k.endswith(('.bin','.json','.md'))]
 need(sum(k.endswith('.bin') for k in paths)==14,'exact new raw architecture and terrain normal maps')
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
 for p,h in PINS.items():need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact pin '+str(p))
 root,a,i,f=fc.audit()
 rec=json.loads(PIN_PATH.read_text());base=TARGET/'project';source=rows(base);currentimports=rows(base,True);allrows=rows(base,all_files=True)
 need(rec['source']==SOURCE and rec['imports']==IMPORTS and rec['full']==FULL and not rec['proof_only'] and rec['base_receipt_sha256']==fc.PIN,'exact source-only target receipt')
 need(manifest(source)==SOURCE and manifest(currentimports)==IMPORTS and manifest(allrows)==FULL and currentimports==i and allrows=={**f,**rec['changes']},'exact R82+R83 source/import closure')
 return base,source,currentimports,allrows
def validate_actual(q):
 need(q['schema']=='vc-r83-native-watchdog-pulse-product-proof/1' and q['pass'] is True and q['failures']==[] and q['synthetic_host_attestation_for_native_state_only'] is True and not q['actual_gpu'] and not q['actual_browser_overlay'] and not q['actual_pixels'],'actual native state only')
 hd=q['actual_native_hd'];hud=q['actual_native_hud'];k=q['actual_native_detailed_keep'];slots=k['native_2k_structural_slots']
 need(hd['native_ground_actual_bound'] and hd['ground_source_pixels']==[2048,2048] and hd['actual_own_warden_structural_slots']==[] and bool(hd['old_query_structural_slots_not_rendered']) and k['actual_visible_detail'] and k['original_visible_query_body_retained'] and k['source_asset_sha256']=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k['source_triangles']==15600 and k['old_query_triangles']==8570 and q['actual_old_query_surface_count']==23 and q['actual_old_query_mesh_triangles']==8570 and len(k['actual_mesh_roles'])==6 and k['actual_mesh_roles']['stone_l1']==7232 and len(slots)==1 and slots[0]['diffuse_pixels']==2048 and slots[0]['normal_pixels']==slots[0]['arm_pixels']==1024 and slots[0]['diffuse_sha256']=='de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041','actual active new detailed keep/ground, hidden old slots excluded')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'] and hud['actual_css_scale'] is None and not hud['actual_css_scale_measured'] and hud['actual_layout_scale']==1.0 and hud['actual_layout_scale_source']=='native_logical_reference_headless' and hud['actual_web_css_viewport']==[] and not hud['actual_touch_reference_hold'],'actual HUD logical geometry no invented CSS')
 env=q['actual_native_environment'];need(env['actual_normal_maps_bound'] and env['normal_source_pixels']==[1024,1024] and env['normal_source_sha256']==['c8591f9b01112d33c9227d62ec2a9d0cfccdb08bc7e24c204031d9456c14e957','a1225243fbb67d244bf36ab8493c7a961dfbe9f7461f5c3bdd8abf0685d86b12'] and 0<=env['actual_active_grove_count']<=6 and len(env['actual_current_groves'])==env['actual_active_grove_count'] and all(r['trees']==3 and r['surface_count']==5 and r['triangles']==6404 for r in env['actual_current_groves']),'actual new R82 terrain normal binding and bounded current grove source')
 ack=q['initial_accepted_watchdog_ack']
 need(q['stopped_clock_gates']['watchdog_running'] is False and q['actual_no_freeze_when_clock_stopped_after_intent'] is True and ack['actual_process_callback'] is True and ack['accepted_pulse']>ack['request_pulse'] and q['actual_accepted_gates']['watchdog_post_intent_native_process_pulse'] is True and all(v is True for v in q['actual_accepted_gates'].values()) and q['actual_rejected_gates']['explicit_opt_in'] is False and q['old_offer_tick']<q['native_tick_before_atomic_intent']<=q['frozen_tick'] and q['heartbeat_sequence']>q['frozen_sequence'] and re.fullmatch('[a-f0-9]{64}',q['frozen_digest']) and q['actual_expiry_reason']=='startup_transition_expired' and q['last_tick']>q['frozen_tick'],'actual native queued/unfrozen stopped watchdog and later real independent pulse freeze, digest, restore')

def verify_independent_art():
 art=Path('/workspace/scratch/539b1a9434de/vc-r82-four-combined-art-native-proof');rp=art/'actual-native-receipt.json';log=art/'native.log'
 need(sha(rp)=='c9c1a2ff52cc51fbdaf6fb25a3ef8ae408c4637c23046d0c1e761b592cdccc71' and sha(log)=='3ff7ab35fbd9f91154e57e9fdf8f66a7b31fa2736b8368e57e33563d2a3c8045','exact independent R82 actual native art evidence')
 r=json.loads(rp.read_text());q=r['actual'];a=q['castle_architecture'];h=q['hall'];e=q['environment']
 need(r['pass'] and r['actual_native_run'] and r['exit']==0 and r['errors']==[] and r['product_unchanged'] and r['source_imports_unchanged'] and r['exact_product_receipt_sha256']==fc.PIN and not r['actual_raster'] and not r['browser'],'actual independent exact R82 art receipt')
 need(q['pass'] and not q['failures'] and q['actual_r53_forecourt_mounted'] and q['keep_query_before']['layers']>0 and q['keep_query_after']['layers']==0 and q['keep_query_before']['seat']==q['keep_query_after']['seat']==0 and all(q['keep_query_before'][key]==q['keep_query_after'][key] for key in ('old_mesh','precinct','transform')) and q['keep']['actual_visible_detail'] and q['keep']['source_triangles']==15600 and q['keep']['old_query_triangles']==8570 and len(a['current_onscreen_castle_roles'])==3 and sorted(x['triangles'] for x in a['current_onscreen_castle_roles'])==[48,180,6702] and all(x['diffuse_pixels']==2048 and x['normal_pixels']==x['arm_pixels']==1024 for x in a['current_onscreen_castle_roles']) and e['actual_normal_maps_bound'] and e['actual_active_grove_count']==2 and h['status']=='actual_paid_completed' and h['paid_wood']==70 and h['actual_footprint_cells']==21 and h['construction_ticks']==204 and all(x['same_paid_source_mesh_and_transform'] for x in h['rows']) and {s['role'] for row in h['rows'] for s in row['material_slots']}=={'Door_Wood','Tile_Red'},'actual separate paid hall, architecture and environment binding evidence')
 return {'receipt_sha256':sha(rp),'raw_sha256':sha(log),'actual':q,'scope':'R82 art source identical in R83 except distinct startup pulse bridge/view preload; no opening paid hall claim, no actual raster'}
def verify_native():
 need((NATIVE_PROOF/'native.exit').read_text().strip()=='0','actual combined native proof passed before export')
 need(manifest(rows(NATIVE_PROOF/'project',all_files=True))==PROOF_FULL,'actual proof tree unchanged')
 log=NATIVE_PROOF/'native.log';text=log.read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean native proof')
 marks=[x.split('R83_NATIVE_WATCHDOG_PULSE_PRODUCT_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R83_NATIVE_WATCHDOG_PULSE_PRODUCT_PROOF ')]
 need(len(marks)==1,'one actual native combined proof marker')
 q=json.loads(marks[0]);validate_actual(q)
 return {'actual_native_run':True,'process_exit':0,'raw_native_log_sha256':sha(log),'proof_target_receipt_sha256':sha(NATIVE_PROOF/'target-receipt.json'),'actual':q,'independent_art_proof':verify_independent_art(),'actual_gpu':False,'browser':False}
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
 new_art=raw_new_art(source);need(all(hashlib.sha256(actual_pack.read(n)).hexdigest()==h for n,h in new_art.items()),'actual new raw architecture and environment map/credit bytes packed');packed['actual_new_art_raw_files']=new_art
 html=(dest/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'actual no-thread config')
 cfg=json.loads(m[0]);need(cfg.get('executable')==STEM and cfg.get('experimentalVK') is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size and cfg['fileSizes'][STEM+'.wasm']==(dest/(STEM+'.wasm')).stat().st_size,'exact export config')
 files={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in dest.iterdir() if p.is_file()}
 need(set(files)=={STEM+'.'+x for x in ('html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png')},'actual exact export closure')
 receipt={'schema':'vc-r83-actual-native-product-export/1','actual_export':True,'browser':False,'public':False,'pack_sha256':sha(pack),'source':manifest(after),'imports':manifest(imports),'actual_combined_source_receipt_sha256':PINS[PROOF],'actual_native_combined_proof':actual_native,'actual_combined_candidate_pin_sha256':sha(PIN_PATH),'actual_gpu_browser_pending':True,'export_log_sha256':sha(log),'packed_resource_proof':packed,'files':files,'config':cfg,'post_export_route_proof_pending':True}
 (out/'export-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
def main():
 p=argparse.ArgumentParser();p.add_argument('--execute',type=Path);a=p.parse_args()
 base,s,i,allrows=audit()
 result={'schema':'vc-r83-native-product-export-recipe-audit/1','audit_pass':True,'source':manifest(s),'imports':manifest(i),'full_tree':manifest(allrows),'actual_export':False,'browser':False,'public':False,'actual_combined_source_receipt_sha256':PINS[PROOF],'actual_gpu_browser_pending':True}
 if a.execute:result=execute(a.execute,base,s,i,allrows)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
