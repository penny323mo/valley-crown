#!/usr/bin/env python3
"""Read-only audit or independent native R69 source + proof-only copy.
Never invokes Godot, export, browser, network or deployment."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
HERE=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r67-four-native-product-source/project')
RECEIPTS=Path('/tmp/vc-r67-prep/four-product-integration')
RECEIPT=HERE/'source-receipt.json'
PIN='04febb209b5fb4d53d8190454dbaa9c5a32a61a6f8d81608ca88cdce312c2bde'
IMPORTS=[458,'3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e']
FULL=[2419,'ca41b688ca352d175746bfdb9a5e7555c432f0185b8ce9131728b46a9c6bc85f']
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def rows(root,mode='source'):
 out={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'symlink in exact tree '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='import':
   if rel.parts[:2]!=('.godot','imported'):continue
  elif mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):return [len(d),bsha(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode())]
def write(path,data):
 with path.open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def audit():
 need(sha(RECEIPT)==PIN,'exact R69 source receipt')
 need(sha(RECEIPTS/'source-receipt.json')=='802600da86c0c817c8baa9277f442aff7301b75efd6715267e2460eedc934852' and sha(RECEIPTS/'source-files.json')=='1d5af1636370a55833a90cb3d6247c9f997a9f69e99cc4ae9d6749cfd11d01ee' and sha(RECEIPTS/'import-files.json')=='4e8c49b905e52677da0b58bf550b3182b013c4d2b07824eb0dbb94d5ab4adbd3','actual R67 source receipt pins')
 r=json.loads(RECEIPT.read_text());src=rows(BASE);imports=rows(BASE,'import');full=rows(BASE,'full')
 need(src==json.loads((RECEIPTS/'source-files.json').read_text()) and imports==json.loads((RECEIPTS/'import-files.json').read_text()) and manifest(src)==r['base_r67_source'] and manifest(imports)==IMPORTS and manifest(full)==FULL,'exact actual R67 complete source/import/full tree')
 for n,h in r['native_overlay'].items():need(sha(HERE/'native'/n)==h,'exact R69 changed source '+n)
 fixture=HERE/'native/proof_r69_startup_transition.gd';need(sha(fixture)==r['proof_fixture_not_exported']['sha256'],'exact separate proof fixture')
 bridge=(HERE/'native/frontier_r69_startup_transition_bridge.gd').read_text()
 view=(HERE/'native/frontier_r51_spacing_view.gd').read_text()
 for text in ('transition_clock.process_mode=Node.PROCESS_MODE_ALWAYS','g.get_tree().root.add_child(transition_clock)','transition_clock.timeout.connect(_clock_tick)','FREEZE_MAX_MS=16000','g.process_mode=Node.PROCESS_MODE_DISABLED','g.process_mode=transition_prior_mode','packet["startup_transition"]=_transition_status()'):
  need(text in bridge,'static native transition anchor '+text)
 need('web_readback_timer.process_mode=Node.PROCESS_MODE_ALWAYS' in view and 'spacing_render_bridge._restore("native_pause_or_background")' in view,'static view watchdog/pause anchors')
 expected={**src,**r['native_overlay']};need(manifest(expected)==r['expected_native_preimport_source'],'exact R69 expected source')
 need('proof_r69_startup_transition.gd' not in expected and 'frontier_r61_native_presentation_bridge.gd' in expected,'proof separate; R61 authority preserved')
 return r,src,imports,full,expected
def fresh(target):
 need(not target.exists() and target.parent.is_dir() and str(target.resolve()).startswith('/workspace/scratch/') and not target.resolve().is_relative_to(BASE.resolve()) and not BASE.resolve().is_relative_to(target.resolve()),'fresh independent scratch target')
def copy_independent(src,dst):
 shutil.copytree(src,dst,copy_function=shutil.copy2)
 for p in src.rglob('*'):
  if p.is_file():
   q=dst/p.relative_to(src);need((p.stat().st_dev,p.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no hardlinks '+str(q))
def materialize(source_target,proof_target):
 r,src,imports,full,expected=audit();fresh(source_target);fresh(proof_target)
 need(not source_target.resolve().is_relative_to(proof_target.resolve()) and not proof_target.resolve().is_relative_to(source_target.resolve()),'independent source and proof targets')
 size=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file());need(shutil.disk_usage(source_target.parent).free>=2*size+128*1024**2,'disk guard')
 source_target.mkdir();project=source_target/'project';copy_independent(BASE,project);need(rows(project,'full')==full,'exact independent base before overlay')
 for n,h in r['native_overlay'].items():shutil.copy2(HERE/'native'/n,project/n);need(sha(project/n)==h,'exact overlay '+n)
 need(rows(project)==expected and rows(project,'import')==imports and rows(BASE,'full')==full,'exact new source / imports and unchanged base')
 source_full=rows(project,'full');need(set(source_full)-set(full)=={'frontier_r69_startup_transition_bridge.gd'},'one new native source file only')
 sr={'schema':'vc-r69-independent-native-source-target/1','source_only':True,'source_receipt_sha256':PIN,'actual_base_source':r['base_r67_source'],'source':manifest(expected),'imports':IMPORTS,'full_tree':manifest(source_full),'proof_fixture_present':False,'actual_native_run':False,'actual_export':False,'browser':False,'public':False,'project':str(project)}
 write(source_target/'target-receipt.json',sr)
 proof_target.mkdir();test=proof_target/'project';copy_independent(project,test);need(rows(test,'full')==source_full,'separate exact proof baseline')
 fixture=HERE/'native/proof_r69_startup_transition.gd';shutil.copy2(fixture,test/fixture.name)
 # Fixture excluded even if someone accidentally exports the *proof* copy.
 # Actual export candidate never contains the fixture at all.
 cfg=test/'export_presets.cfg';data=cfg.read_bytes();marker=b'proof_r62_native_lease.gd.uid"'
 need(data.count(marker)==1,'exact proof-only export fence anchor')
 data=data.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r69_startup_transition.gd,proof_r69_startup_transition.gd.uid"')
 cfg.write_bytes(data)
 test_expected={**source_full,fixture.name:sha(fixture),'export_presets.cfg':bsha(data)}
 need(rows(test,'full')==test_expected and rows(test,'import')==imports and rows(project,'full')==source_full and rows(BASE,'full')==full,'exact proof-only overlay; original source candidate unchanged')
 for n in ('data','cache','config'):(proof_target/n).mkdir()
 pr={'schema':'vc-r69-independent-native-state-proof-target/1','source_target_receipt_sha256':sha(source_target/'target-receipt.json'),'actual_source':manifest(expected),'actual_imports':IMPORTS,'proof_full_tree':manifest(test_expected),'proof_fixture_sha256':sha(fixture),'proof_fixture_export_excluded':True,'proof_copy_not_export_candidate':True,'actual_native_run':False,'actual_gpu':False,'browser':False,'project':str(test)}
 write(proof_target/'proof-target-receipt.json',pr)
 return {'source_target':sr,'proof_target':pr,'source_target_receipt_sha256':sha(source_target/'target-receipt.json'),'proof_target_receipt_sha256':sha(proof_target/'proof-target-receipt.json')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--source-target',type=Path);p.add_argument('--proof-target',type=Path);a=p.parse_args()
 if a.source_target or a.proof_target:
  need(a.source_target and a.proof_target,'both fresh targets required');result=materialize(a.source_target,a.proof_target)
 else:
  r,s,i,f,e=audit();result={'audit_pass':True,'base_source':manifest(s),'base_imports':manifest(i),'base_full_tree':manifest(f),'expected_new_source':manifest(e),'actual_native_run':False}
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
