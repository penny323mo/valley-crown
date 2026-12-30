#!/usr/bin/env python3
"""Audit actual R72 actual combined source-only candidate and prepare a future one-shot private export.
Default READ-ONLY. --execute absent-target is explicit; no browser/deploy."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
TARGET=Path('/workspace/scratch/539b1a9434de/vc-r74-four-native-hud-corrected-source')
NATIVE_PROOF=Path('/workspace/scratch/539b1a9434de/vc-r74-four-native-product-proof')
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
HELPER=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
STEM='frontier-r74-native-product-lease'
SOURCE=[1898,'0f387dcb98ed3932cfd888dfac38c74d69859f32e38e712e0ed6179d6204b772']
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
SCENE='res://frontier_r51_spacing_view.tscn'
OLD={'aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250','228312c098d7d6790a1114984f2a11d4ba7efa214f856f09ec4727fce10b935e'}
REQUIRED=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r53_spacing_current_terrain.gd','frontier_r53_spacing_district_contact.gd','frontier_r53_spacing_gate_forecourt.gd','frontier_r61_native_presentation_bridge.gd','frontier_r69_startup_transition_bridge.gd','frontier_r70_native_four_hd.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r66_command_art_hud.gd','frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r67_committed_infantry_motion.gd','frontier_r67_native_immersive_title.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_compact_fortified_match.gd','frontier_team_match.gd','frontier_team_view.gd']
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd','proof_r55_spacing_three_native.gd','proof_r62_native_lease.gd','proof_r66_spacing_squad_formation.gd','proof_r68_product_native.gd','proof_r69_startup_transition.gd','proof_r72_native_combined.gd','proof_r74_native_combined.gd']
import materialize as combined
PROOF=combined.R74/'source-receipt.json'
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',TEMPLATE:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',HELPER:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',PROOF:'4000540debba902cdc3607efceba12801e27c0c051ed67a081a4646316ffc9ab',NATIVE_PROOF/'proof-target-receipt.json':'7ceebeb6bb3046df1ed487cee23b0d92f76ddedd521cd387155f307f471a0abb'}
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
 src,imports,full,raw=combined.audit()
 base=TARGET/'project';source=rows(base);currentimports=rows(base,True);allrows=rows(base,all_files=True)
 need(source==src and currentimports==imports and manifest(allrows)==[2428,'39810536855f3bd565a00d6e6e8bc52480b5ff07f89954186952f0883152244d'],'exact actual corrected R74 source/import/full closure')
 need('proof_r74_native_combined.gd' not in source,'proof fixture absent from export candidate')
 return base,source,currentimports,allrows
def verify_native():
 need((NATIVE_PROOF/'native.exit').is_file() and (NATIVE_PROOF/'native.exit').read_text().strip()=='0','actual R74 native proof has not passed; export forbidden')
 need(manifest(rows(NATIVE_PROOF/'project',all_files=True))==[2429,'f94bc10acfd95e4bfc858dd8be44b4599eea754b8badfc014dba96b85c21b871'],'actual corrected proof tree unchanged')
 log=NATIVE_PROOF/'native.log';text=log.read_text();need('Godot Engine v4.6.3.stable.official.7d41c59c4' in text and not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',text),'actual clean native proof')
 marks=[x.split('R74_NATIVE_PRODUCT_HD_HUD_PROOF ',1)[1] for x in text.splitlines() if x.startswith('R74_NATIVE_PRODUCT_HD_HUD_PROOF ')]
 need(len(marks)==1,'one actual R74 native proof marker')
 q=json.loads(marks[0]);need(q['schema']=='vc-r74-native-product-hd-hud-startup-proof/1' and q['pass'] is True and q['failures']==[] and q['synthetic_host_attestation_for_native_state_only'] is True and not q['actual_gpu'] and not q['actual_browser_overlay'] and not q['actual_pixels'],'actual native state only')
 hd=q['actual_native_hd'];hud=q['actual_native_hud']
 need(hd['native_ground_actual_bound'] and hd['ground_source_pixels']==[2048,2048] and any(x['slot']==0 for x in hd['actual_own_warden_structural_slots']) and all(x['diffuse_pixels']==2048 and x['normal_pixels']==x['arm_pixels']==1024 for x in hd['actual_own_warden_structural_slots']),'actual native HD binding')
 need(hud['actual_mounted'] and not hud['actual_geometry_hold'] and hud['actual_native_command_identity_retained'] and hud['actual_css_scale'] is None and not hud['actual_css_scale_measured'] and hud['actual_layout_scale']==1.0 and hud['actual_layout_scale_source']=='native_logical_reference_headless' and hud['actual_web_css_viewport']==[] and not hud['actual_touch_reference_hold'],'actual corrected HUD logical geometry, no invented CSS')
 need(q['heartbeat_sequence']>q['frozen_sequence'] and q['actual_expiry_reason']=='startup_transition_expired' and q['last_tick']>q['frozen_tick'],'actual R69 native startup frozen heartbeat/resume/restore')
 return {'actual_native_run':True,'process_exit':0,'raw_native_log_sha256':sha(log),'proof_target_receipt_sha256':PINS[NATIVE_PROOF/'proof-target-receipt.json'],'actual':q,'actual_gpu':False,'browser':False}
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
 raw=combined.audit()[3];actual_pack=Pack(pack)
 need(all(hashlib.sha256(actual_pack.read(n)).hexdigest()==h for n,h in raw.items()),'all five real HD raw textures and credits packed exactly')
 packed['actual_raw_hd_files']=raw
 html=(dest/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'actual no-thread config')
 cfg=json.loads(m[0]);need(cfg.get('executable')==STEM and cfg.get('experimentalVK') is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size and cfg['fileSizes'][STEM+'.wasm']==(dest/(STEM+'.wasm')).stat().st_size,'exact export config')
 files={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in dest.iterdir() if p.is_file()}
 need(set(files)=={STEM+'.'+x for x in ('html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png')},'actual exact export closure')
 receipt={'schema':'vc-r74-actual-native-product-export/1','actual_export':True,'browser':False,'public':False,'pack_sha256':sha(pack),'source':manifest(after),'imports':manifest(imports),'actual_corrected_hud_source_receipt_sha256':PINS[PROOF],'actual_native_hd_hud_proof':actual_native,'actual_gpu_browser_pending':True,'export_log_sha256':sha(log),'packed_resource_proof':packed,'files':files,'config':cfg,'post_export_route_proof_pending':True}
 (out/'export-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
def main():
 p=argparse.ArgumentParser();p.add_argument('--execute',type=Path);a=p.parse_args()
 base,s,i,allrows=audit()
 result={'schema':'vc-r74-native-product-export-recipe-audit/1','audit_pass':True,'source':manifest(s),'imports':manifest(i),'full_tree':manifest(allrows),'actual_export':False,'browser':False,'public':False,'actual_corrected_hud_source_receipt_sha256':PINS[PROOF],'actual_gpu_browser_pending':True}
 if a.execute:result=execute(a.execute,base,s,i,allrows)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
