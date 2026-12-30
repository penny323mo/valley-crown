"""Exact future canonical R86 native source pin and independent fixture copy.
Requires root supplied merged manifest digests; no native run/export.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
D=Path(__file__).parent
R83=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-source')
R82=Path('/workspace/scratch/539b1a9434de/vc-r82-four-combined-environment-source')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'unexpected symlink '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='imports' and rel.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(k.startswith('.') for k in rel.parts):continue
  d[str(rel)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
FIXTURE=D/'native/proof_r86_native_combined.gd'
def proof_config(p):
 b=(p/'export_presets.cfg').read_bytes();mark=b'proof_r62_native_lease.gd.uid"'
 need(b.count(mark)==1,'exact proof exclusion anchor');return b.replace(mark,b'proof_r62_native_lease.gd.uid,proof_r86_native_combined.gd,proof_r86_native_combined.gd.uid"')
def audit_candidate(p,worker_sha):
 source=rows(p);imports=rows(p,'imports');full=rows(p,'full')
 need(sha(R83/'target-receipt.json')=='3d441c515f2401ceea9e2e36ea489b3f28d8b0e8f71737e928391d5cd5793454','exact prior R83 source receipt')
 prev=rows(R83/'project');im=rows(R83/'project','imports')
 need(manifest(prev)==[2002,'f4b96c77a8e32eebe0a772e3858e7339aeee1b7c86d4d0c5483b342093313fe2'] and manifest(im)==[514,'d131dd6b652cbaaa48583f62c89c85ca175f774af4dd35f1eb758411b6e9d782'],'exact prior R83 source/imports')
 pinned={'frontier_r83_startup_transition_bridge.gd':'eec6993789558849a6d9efbc9cbb9a5af7abb80f201efcaf13a3ec4f49bfaef4','frontier_r83_startup_pulse_clock.gd':'be387dc8e3c7b2eaaa956de52bb94eb8a4ba4ecafc0daccbb92be5f055b74d80','frontier_r82_native_environment.gd':'f1a8c8eefa8edecb386ca91d998ab509580c24180f02d3e0d2d6a3625d3aac5d','frontier_r83_native_worker_detail.gd':worker_sha,'frontier_r86_tactical_camera.gd':'407bc9328a6e009029c36c35715289f456187293bbbbeb114ae6e66c19c5870e'}
 need(all(source.get(k)==v for k,v in pinned.items()),'exact intended R83 pulse/R85 forest/R86 worker/camera helpers')
 # Native shader/geometry authority and art source stay genuine. No new
 # authored tree pilot or altered model/query code silently merged.
 allowed={'frontier_r51_spacing_view.gd','frontier_r82_native_environment.gd','export_presets.cfg'}
 changed={k for k,v in prev.items() if source.get(k)!=v}
 need(changed<=allowed,'unexpected changed prior R83 source '+str(changed-allowed))
 need(all(imports.get(k)==v for k,v in im.items()),'prior imported art closure unchanged')
 view=(p/'frontier_r51_spacing_view.gd').read_text()
 need(all(x in view for x in ['frontier_r83_startup_transition_bridge.gd','frontier_r83_native_worker_detail.gd','frontier_r86_tactical_camera.gd','native_worker_detail','native_tactical_camera','r86_tactical_camera_receipt']),'actual merged view hooks')
 need(FIXTURE.name not in source and source.get('art/native-r83-workers/vinish-farmer-detail-body.glb')=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca','exact imported worker source and fixture exclusion')
 need(any(k.startswith('.godot/imported/vinish-farmer-detail-body.glb-') and k.endswith('.scn') for k in imports),'actual imported worker scene')
 return source,imports,full
def prepare(project,receipt,receipt_sha,expected,worker_sha,target):
 need(sha(receipt)==receipt_sha,'exact root merged source receipt')
 source,imports,full=audit_candidate(project,worker_sha)
 # R64 actually hashes complete canonical JSON manifest files, unlike
 # R83's path-NUL lineage digest. Verify those original files and every
 # row independently, then keep both digest conventions explicit.
 root_files=[project.parent/'source-files.json',project.parent/'import-files.json',project.parent/'full-files.json']
 need([[len(v),sha(f)] for f,v in zip(root_files,(source,imports,full))]==expected and all(json.loads(f.read_text())==v for f,v in zip(root_files,(source,imports,full))),'exact root JSON inventory files and every actual source row')
 target=target.absolute();need(not target.exists() and target.parent.is_dir() and str(target.resolve()).startswith('/workspace/scratch/') and not target.resolve().is_relative_to(project.resolve()),'fresh separate proof path')
 need(shutil.disk_usage(target.parent).free>=sum(f.stat().st_size for f in project.rglob('*') if f.is_file())+128*1024**2,'disk guard')
 target.mkdir();dest=target/'project';shutil.copytree(project,dest,copy_function=shutil.copy2);need(rows(dest,'full')==full,'exact copied full source')
 for f in project.rglob('*'):
  if f.is_file():
   c=dest/f.relative_to(project);need((f.stat().st_dev,f.stat().st_ino)!=(c.stat().st_dev,c.stat().st_ino),'no hardlinks')
 shutil.copy2(FIXTURE,dest/FIXTURE.name);(dest/'export_presets.cfg').write_bytes(proof_config(project))
 proof_full={**full,FIXTURE.name:sha(FIXTURE),'export_presets.cfg':sha(dest/'export_presets.cfg')}
 need(rows(dest,'full')==proof_full and rows(project,'full')==full,'exact fixture only and original immutable')
 for n in ['data','cache','config']:(target/n).mkdir()
 q={'schema':'vc-r86-combined-native-source-pin/1','root_receipt':str(receipt),'root_receipt_sha256':receipt_sha,'project':str(project),'root_json_manifest_pins':expected,'source':manifest(source),'imports':manifest(imports),'full':manifest(full),'worker_helper_sha256':worker_sha,'proof_target':str(target),'proof_full':manifest(proof_full),'proof_fixture_sha256':sha(FIXTURE),'actual_native_run':False,'actual_gpu':False,'actual_export':False}
 write(D/'candidate-pin.json',q);write(target/'target-receipt.json',q);print(json.dumps(q,indent=2));print('candidate-pin SHA',sha(D/'candidate-pin.json'))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--root-receipt',type=Path,required=True);p.add_argument('--root-receipt-sha',required=True);p.add_argument('--manifests',required=True);p.add_argument('--worker-sha',required=True);p.add_argument('--proof-target',type=Path,required=True);a=p.parse_args()
 try:prepare(a.project.absolute(),a.root_receipt.absolute(),a.root_receipt_sha,json.loads(a.manifests),a.worker_sha,a.proof_target)
 except Exception as e:sys.exit(str(e))
