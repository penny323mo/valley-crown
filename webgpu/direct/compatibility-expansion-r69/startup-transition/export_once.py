#!/usr/bin/env python3
"""Audit actual R69 actual native-qualified source and prepare a future one-shot private export.
Default READ-ONLY. --execute absent-target is explicit; no browser/deploy."""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
TARGET=Path('/workspace/scratch/539b1a9434de/vc-r69-startup-native-source')
NATIVE_PROOF=Path('/workspace/scratch/539b1a9434de/vc-r69-startup-native-proof')
RECEIPTS=Path('/tmp/vc-r69-prep/startup-transition')
PROOF=RECEIPTS/'actual-native-startup-state-proof.json'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
HELPER=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
STEM='frontier-r69-startup-lease'
SOURCE=[1890,'68569e863d2dc021728dcccf55ecc8c04024ad94e28cb560cb45080da056ee5f']
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
SCENE='res://frontier_r51_spacing_view.tscn'
OLD={'aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250'}
REQUIRED=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.gd','frontier_r53_spacing_artist_bridge.gd','frontier_r53_spacing_current_terrain.gd','frontier_r53_spacing_district_contact.gd','frontier_r53_spacing_gate_forecourt.gd','frontier_r61_native_presentation_bridge.gd','frontier_r69_startup_transition_bridge.gd','frontier_r66_command_art_hud.gd','frontier_r66_spacing_squad_formation.gd','frontier_r66_tactical_regroup.gd','frontier_r67_committed_infantry_motion.gd','frontier_r67_native_immersive_title.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_compact_fortified_match.gd','frontier_team_match.gd','frontier_team_view.gd']
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd','proof_r55_spacing_three_native.gd','proof_r62_native_lease.gd','proof_r66_spacing_squad_formation.gd','proof_r68_product_native.gd','proof_r69_startup_transition.gd']
PINS={ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',TEMPLATE:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',HELPER:'c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db',PROOF:'159a6ac1f196dfe093602a6a8fa2c4a6cf05e6522f79cf4d749acc5ddb9b0b56',RECEIPTS/'source-receipt.json':'04febb209b5fb4d53d8190454dbaa9c5a32a61a6f8d81608ca88cdce312c2bde',TARGET/'target-receipt.json':'c617c7cc16e693a85fc3630a23fa7d82e7b0831dc01cae7deb2d8f2b3a0839a3',NATIVE_PROOF/'proof-target-receipt.json':'c819193071297ab984f8ef9158deb90d921a5e34c58cd3a9ce76ad0ebea04c79',NATIVE_PROOF/'native.log':'877f3176698776033bef5c9e1fc43ae5fd569615e4d937d107cee9459c7fb69a'}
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
 a=json.loads(PROOF.read_text());r=a['actual'];need(a['pass'] and a['headless'] and a['actual_exit_clean'] and a['source_unchanged'] and a['source']==SOURCE and a['imports']==IMPORTS and r['pass'] and r['failures']==[] and r['synthetic_host_attestation_for_native_state_only'] and not r['actual_gpu'] and not r['actual_browser_overlay'] and not r['actual_pixels'] and r['heartbeat_sequence']>r['frozen_sequence'] and r['actual_expiry_reason']=='startup_transition_expired' and r['last_tick']>r['frozen_tick'],'actual R69 native watchdog/digest proof')
 need((NATIVE_PROOF/'native.exit').read_text().strip()=='0' and (NATIVE_PROOF/'native.log').stat().st_size==a['native_log_bytes'] and a['native_log_sha256']==PINS[NATIVE_PROOF/'native.log'],'actual R69 native run log')
 markers=[x.split('R69_NATIVE_STARTUP_STATE_PROOF ',1)[1] for x in (NATIVE_PROOF/'native.log').read_text().splitlines() if x.startswith('R69_NATIVE_STARTUP_STATE_PROOF ')]
 need(len(markers)==1 and json.loads(markers[0])==r,'exact actual native R69 state marker')
 base=TARGET/'project';source=rows(base);imports=rows(base,True);allrows=rows(base,all_files=True)
 need(manifest(source)==SOURCE and manifest(imports)==IMPORTS and manifest(allrows)==[2420,'8c894d78cf2e46cbaed995c4695b54fbbac89c5a8005f212b8d96abe2d2a7909'],'actual R69 independent source/import/full closure')
 need(manifest(rows(NATIVE_PROOF/'project',all_files=True))==[2421,'8df24321e10152b7e73092c2f79f7e528af11864aeb3c83fdda6537f5b3f5153'],'actual post-test proof-only independent full closure')
 need('proof_r69_startup_transition.gd' not in source and source['frontier_r69_startup_transition_bridge.gd']=='c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92','proof fixture absent in export candidate, exact R69 bridge')
 return base,source,imports,allrows
def execute(out,base,source,imports,allrows):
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
 html=(dest/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html);need(len(m)==1 and 'const GODOT_THREADS_ENABLED = false;' in html,'actual no-thread config')
 cfg=json.loads(m[0]);need(cfg.get('executable')==STEM and cfg.get('experimentalVK') is False and not cfg.get('serviceWorker') and not cfg.get('gdextensionLibs') and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size and cfg['fileSizes'][STEM+'.wasm']==(dest/(STEM+'.wasm')).stat().st_size,'exact export config')
 files={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in dest.iterdir() if p.is_file()}
 need(set(files)=={STEM+'.'+x for x in ('html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png')},'actual exact export closure')
 receipt={'schema':'vc-r69-actual-startup-lease-export/1','actual_export':True,'browser':False,'public':False,'pack_sha256':sha(pack),'source':manifest(after),'imports':manifest(imports),'actual_native_startup_state_proof_sha256':PINS[PROOF],'actual_gpu_browser_pending':True,'export_log_sha256':sha(log),'packed_resource_proof':packed,'files':files,'config':cfg,'post_export_route_proof_pending':True}
 (out/'export-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
def main():
 p=argparse.ArgumentParser();p.add_argument('--execute',type=Path);a=p.parse_args()
 base,s,i,allrows=audit()
 result={'schema':'vc-r69-startup-export-recipe-audit/1','audit_pass':True,'source':manifest(s),'imports':manifest(i),'full_tree':manifest(allrows),'actual_export':False,'browser':False,'public':False,'actual_native_startup_state_proof_sha256':PINS[PROOF],'actual_gpu_browser_pending':True}
 if a.execute:result=execute(a.execute,base,s,i,allrows)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
