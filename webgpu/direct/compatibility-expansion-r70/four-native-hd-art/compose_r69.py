#!/usr/bin/env python3
"""R70 native art additive composition on exact R69 proven source, independent copy."""
from pathlib import Path
import hashlib,json,shutil,sys,subprocess,contextlib,io
import compose as art
P=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r69-startup-native-source/project')
DEST=Path('/workspace/scratch/539b1a9434de/vc-r70-four-native-hd-source')
R69=Path('/tmp/vc-r69-prep/startup-transition')
RECEIPT_SHA='04febb209b5fb4d53d8190454dbaa9c5a32a61a6f8d81608ca88cdce312c2bde'
PROOF_SHA='159a6ac1f196dfe093602a6a8fa2c4a6cf05e6522f79cf4d749acc5ddb9b0b56'
R69_SOURCE=[1890,'68569e863d2dc021728dcccf55ecc8c04024ad94e28cb560cb45080da056ee5f']
R69_IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
R69_FULL=[2420,'8c894d78cf2e46cbaed995c4695b54fbbac89c5a8005f212b8d96abe2d2a7909']
VIEW_PIN='f86a64c9cb86789aadb0662ee55f6bd3acd2b117645370e398c667e2afb874e9'
BRIDGE_PIN='c28534d93e986983eede28d317f0eda19a7d4ccfa01bdeaaca2646f5d3299d92'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(root,mode='source'):
 out={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'symlink '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='import' and rel.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def main():
 need(sha(R69/'source-receipt.json')==RECEIPT_SHA and sha(R69/'actual-native-startup-state-proof.json')==PROOF_SHA,'actual R69 source/proof identities')
 proof=json.loads((R69/'actual-native-startup-state-proof.json').read_text())
 need(proof['pass'] and proof['actual_exit_clean'] and proof['source']==R69_SOURCE and proof['imports']==R69_IMPORTS and proof['source_receipt_sha256']==RECEIPT_SHA and proof['actual']['actual_gpu'] is False,'R69 actual native-only prior proof')
 before=rows(BASE);imports=rows(BASE,'import');full=rows(BASE,'full')
 need(manifest(before)==R69_SOURCE and manifest(imports)==R69_IMPORTS and manifest(full)==R69_FULL,'exact parent source/import/full tree')
 need(before['frontier_r51_spacing_view.gd']==VIEW_PIN and before['frontier_r69_startup_transition_bridge.gd']==BRIDGE_PIN and all(not (BASE/name).exists() for name in ['proof_r69_startup_transition.gd','proof_r69_startup_transition.gd.uid','proof_r69_native_startup_state.gd']),'real R69 source, no proof-only fixture')
 need('proof_r62_native_lease.gd,proof_r62_native_lease.gd.uid' in (BASE/'export_presets.cfg').read_text(),'prior fixture exclude preserved')
 # Independent R69 additive recipe, original R67 recipe source not modified.
 art.PINS[art.VIEW]=VIEW_PIN;art.PINS['frontier_r69_startup_transition_bridge.gd']=BRIDGE_PIN
 if DEST.exists():raise FileExistsError(DEST)
 target=DEST/'project'
 DEST.mkdir();shutil.copytree(BASE,target,copy_function=shutil.copy2)
 need(rows(target,'full')==full,'exact initial independent copy')
 for name in full:
  a,b=(BASE/name).stat(),(target/name).stat();need((a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino),'not independent '+name)
 # Use exact additive old-art patch on the pinned new R69 source only.
 stream=io.StringIO()
 with contextlib.redirect_stdout(stream):art.main(target,'apply')
 overlay=json.loads(stream.getvalue());need(overlay['raw_assets']==5 and overlay['raw_unique_bytes']==15166415,'exact raw source byte delta')
 after=rows(target);new_full=rows(target,'full');new_imports=rows(target,'import')
 delta={n:{'old':before.get(n),'new':after.get(n)} for n in set(before)|set(after) if before.get(n)!=after.get(n)}
 need(set(delta)==set(overlay['changes']),'exact additive changes')
 for name,info in overlay['changes'].items():
  need(delta[name]['old']==info['old_sha256'] and delta[name]['new']==info['new_sha256'],'exact delta '+name)
 need(new_imports==imports and rows(BASE,'full')==full,'imports and parent unmodified')
 only_expected=set(delta);need(only_expected=={art.NEW,art.VIEW,art.PRESETS,'art/native-r70-hd/SOURCE-CREDITS.json',*[x['native_path'] for x in json.loads((P/'asset-manifest.json').read_text())['rows']]},'exact source closure')
 old=(BASE/art.VIEW).read_text();new=(target/art.VIEW).read_text()
 need(art.patch_view(old)==new and all(x in new for x in ['const SpacingBridge=preload("res://frontier_r69_startup_transition_bridge.gd")','web_readback_timer.process_mode=Node.PROCESS_MODE_ALWAYS','spacing_render_bridge._restore("native_pause_or_background")']),'R69 bridge, always timer and pause fallback exact')
 need(art.patch_preset((BASE/art.PRESETS).read_text())==(target/art.PRESETS).read_text(),'only export include additive')
 need('proof_r62_native_lease.gd,proof_r62_native_lease.gd.uid' in (target/art.PRESETS).read_text() and all(not (target/name).exists() for name in ['proof_r69_startup_transition.gd','proof_r69_startup_transition.gd.uid']),'fixture still excluded')
 # Five exact independent native raw data blobs and no duplicate native payload.
 assets=json.loads((P/'asset-manifest.json').read_text())['rows']
 for a in assets:
  src=Path(a['source_absolute']);dst=target/a['native_path']
  if (src.stat().st_dev,src.stat().st_ino)==(dst.stat().st_dev,dst.stat().st_ino):
   # Art recipe supports hardlinks generally; this candidate explicitly
   # requires independent raw bytes. Retain bytes; replace only target.
   tmp=dst.with_suffix(dst.suffix+'.independent');shutil.copy2(src,tmp);tmp.replace(dst)
  need(sha(dst)==a['sha256'] and dst.stat().st_size==a['bytes'],'exact raw asset '+str(dst))
  need((src.stat().st_dev,src.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),'independent raw')
 need(len(set(a['sha256'] for a in assets))==5 and rows(target,'full')==new_full,'all raw bytes unique and exact')
 for q in ('config','cache','data'):(DEST/q).mkdir()
 # Save portable candidate closure, distinct from previous runtime proof.
 write(DEST/'source-files.json',after);write(DEST/'import-files.json',new_imports);write(DEST/'full-files.json',new_full)
 out={'schema':'vc-r70-four-native-hd-on-r69-source-only/1','project':str(target),'base_r69_source_receipt_sha256':RECEIPT_SHA,'base_actual_r69_native_state_proof_sha256':PROOF_SHA,'base_proof_scope':'native state machine only; not current R70 runtime or pixels','base_source':R69_SOURCE,'base_imports':R69_IMPORTS,'base_full':R69_FULL,'source':manifest(after),'imports':manifest(new_imports),'full_tree':manifest(new_full),'exact_additive_delta':delta,'source_files_sha256':sha(DEST/'source-files.json'),'import_files_sha256':sha(DEST/'import-files.json'),'full_files_sha256':sha(DEST/'full-files.json'),'old_source_unchanged':True,'all_imports_unchanged':True,'independent_no_hardlinks':True,'r69_bridge_timer_watchdog_unchanged':True,'proof_fixture_excluded':True,'raw_asset_count':5,'raw_unique_bytes':15166415,'ground_source_original_diffuse_pixels':[2048,2048],'stone_diffuse_pixels':2048,'stone_normal_arm_pixels':[1024,1024],'actual_r70_native_runtime':False,'actual_r70_binding':False,'actual_r70_pixels':False,'browser':False,'export':False,'public':False}
 write(DEST/'target-receipt.json',out);write(P/'r69-target-receipt.json',out)
 for name in (art.VIEW,art.PRESETS):
  import difflib
  (P/(name+'.r69.patch')).write_text(''.join(difflib.unified_diff((BASE/name).read_text().splitlines(True),(target/name).read_text().splitlines(True),fromfile='a/'+name,tofile='b/'+name)))
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
