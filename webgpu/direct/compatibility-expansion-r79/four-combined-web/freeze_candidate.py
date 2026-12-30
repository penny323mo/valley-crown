"""Create exact combined source pin and independent proof copy. No actual runtime."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
HERE=Path(__file__).resolve().parent
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'no symlink '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if mode=='imports' and rel.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  d[str(rel)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,d):
 with p.open('x') as f:json.dump(d,f,sort_keys=True,indent=2);f.write('\n')
FIXTURE=HERE/'native/proof_r79_native_combined.gd'
def proof_config(project):
 b=(project/'export_presets.cfg').read_bytes();marker=b'proof_r62_native_lease.gd.uid"'
 need(b.count(marker)==1,'exact proof-only export fence anchor')
 return b.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r79_native_combined.gd,proof_r79_native_combined.gd.uid"')
def candidate_pins(project):
 source=rows(project);imports=rows(project,'imports');full=rows(project,'full')
 pins={'frontier_r77_startup_transition_bridge.gd':'6024bcfa77cea81c15527054d658a973eef4b3ad5bfb201423c0b5f3617ead7e','frontier_r67_native_immersive_title.gd':'078267ec0dd8010863b4c6f8c4bbe68705e10e22549a3515321018f20d7d9f84','frontier_r50_timber_reserved_contacts_candidate.gd':'7544981dbd067a9b39ee2c18a3f76d7a82ff0f2c074abc20c189e369d92c6754','frontier_r76_research_ai_policy.gd':'5f1ddde6aaf54e71d824ceeb46834fcf59f1a248ab7f21e06f03db9db2717cc6','frontier_r51_spacing_ai.gd':'85d2ded37a4bc3b85e5020dde1234f34f342439d56aa1fe9792d9a8b64767996','frontier_r76_competitive_growth.gd':'f694b61a24aabec4e84e35872698baf8857c42c56828079484612bc2a834d6c7','art/native-r76-title/tevy-castle-keep-lod1-standard.glb':'111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'}
 pins['frontier_r78_native_detailed_keep.gd']=sha(Path('/tmp/vc-r78-prep/native-detailed-keep/frontier_r78_native_detailed_keep.gd'))
 # If final tech or art lane fixes change exact pins, root supplies newly admitted source receipt; do not loosen automatically.
 need(all(source.get(k)==v for k,v in pins.items()),'merged exact lane source pins mismatch (requires actual new lane receipt)')
 view=(project/'frontier_r51_spacing_view.gd').read_text();need(all(x in view for x in ('frontier_r77_startup_transition_bridge.gd','frontier_r78_native_detailed_keep.gd','r78_detailed_keep_receipt','native_detailed_keep')),'actual merged view hooks')
 need(any(k.startswith('.godot/imported/tevy-castle-keep-lod1-standard.glb-') and k.endswith('.scn') for k in imports),'actual imported R76 title/detailed keep GLB')
 need(FIXTURE.name not in source,'fixture absent from actual export source')
 return source,imports,full
def prepare(project,receipt,receipt_pin,expected,target):
 need(sha(receipt)==receipt_pin,'exact root supplied merged receipt')
 source,imports,full=candidate_pins(project)
 need([manifest(source),manifest(imports),manifest(full)]==expected,'exact root supplied merged source/import/full manifests')
 target=target.absolute();need(not target.exists() and target.parent.is_dir() and str(target.resolve()).startswith('/workspace/scratch/') and not target.resolve().is_relative_to(project.resolve()),'new independent proof target')
 need(shutil.disk_usage(target.parent).free>=sum(f.stat().st_size for f in project.rglob('*') if f.is_file())+128*1024**2,'disk guard')
 target.mkdir();dst=target/'project';shutil.copytree(project,dst,copy_function=shutil.copy2)
 need(rows(dst,'full')==full,'exact independent copy')
 for f in project.rglob('*'):
  if f.is_file():need((f.stat().st_dev,f.stat().st_ino)!=((dst/f.relative_to(project)).stat().st_dev,(dst/f.relative_to(project)).stat().st_ino),'no hardlink')
 shutil.copy2(FIXTURE,dst/FIXTURE.name);(dst/'export_presets.cfg').write_bytes(proof_config(project))
 proof_full={**full,FIXTURE.name:sha(FIXTURE),'export_presets.cfg':sha(dst/'export_presets.cfg')}
 need(rows(dst,'full')==proof_full and rows(project,'full')==full,'exact proof-only closure and source unchanged')
 for n in ['data','cache','config']:(target/n).mkdir()
 out={'schema':'vc-r79-exact-combined-candidate-pin/1','source_project':str(project),'root_receipt':str(receipt),'root_receipt_sha256':receipt_pin,'source':manifest(source),'imports':manifest(imports),'full':manifest(full),'native_proof_target':str(target),'proof_full':manifest(proof_full),'fixture_sha256':sha(FIXTURE),'actual_native_run':False,'actual_gpu':False,'actual_export':False}
 write(HERE/'candidate-pin.json',out);write(target/'proof-target-receipt.json',out);print(json.dumps(out,indent=2));print('candidate_sha256',sha(HERE/'candidate-pin.json'))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--root-receipt',type=Path,required=True);p.add_argument('--root-receipt-sha',required=True);p.add_argument('--manifests',required=True,help='JSON array containing exact root source/import/full manifests');p.add_argument('--proof-target',type=Path,required=True);a=p.parse_args()
 try:prepare(a.project.absolute(),a.root_receipt.absolute(),a.root_receipt_sha,json.loads(a.manifests),a.proof_target)
 except Exception as e:sys.exit(str(e))
