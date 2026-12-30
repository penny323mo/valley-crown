#!/usr/bin/env python3
"""Future exact private stage, only after actual R88 export + source replay."""
from native_export import *
from post_export import POST,audit_export,valid
BASE_STAGE=ROOT/'vc-r82-exact-six-stage/stage'
BASE_STAGE_PIN='14e2ecce00ba0b73a184cf7c388c1c0a458b4332ff5529c84359c23ef7dcba33'
ROUTE='frontier-six-r88-integrated-native-first-pilot.html'
RECEIPT='parallel-integrated-native-first-stage-receipt-r88.json'
MANIFEST='parallel-pilot-manifest-r88.json'
def row(f):return {'bytes':f.stat().st_size,'sha256':sha(f)}
def inventory(p):return {str(f.relative_to(p)):row(f) for f in sorted(p.rglob('*')) if f.is_file()}
def once(s,a,b):assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def audit_all():
 er,content,cand,imports=audit_export();post=POST/'post-export-native-receipt.json';q=json.loads(post.read_text())
 assert q['pass'] and q['actual_native_run'] and q['source_replay_bound_to_exact_actual_pack_and_export'] and not q['actual_packed_runtime'] and q['pack_sha256']==er['pack_sha256'] and q['export_receipt_sha256']==sha(RUN/'export-receipt.json') and q['prior_native_proof_sha256']==PROOF_SHA and q['source_audit_sha256']==sha(DEST/'source-receipt.json') and q['pack_and_outputs_unchanged'] and valid(q['actual'])
 parent=BASE_STAGE/'parallel-depth-native-first-stage-receipt-r82.json';assert sha(parent)==BASE_STAGE_PIN;r=json.loads(parent.read_text());expected=json.loads((BASE_STAGE.parent/'stage-manifest-r82.json').read_text());actual=inventory(BASE_STAGE);actual.pop(parent.name);assert actual==expected and sha(BASE_STAGE.parent/'stage-manifest-r82.json')==r['stage_manifest_sha256'] and r['native_pack']['sha256']==OLD_PACK
 return er,content,post,q,expected
def package(output):
 er,content,post,q,expected=audit_all();assert not output.exists()
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=HERE,check=True)
 output.mkdir(parents=True);stage=output/'stage';stage.mkdir();evidence=output/'evidence';evidence.mkdir()
 keep={k:v for k,v in expected.items() if k.startswith(('assets/','runtime/','vendor/','licenses/')) or k=='.nojekyll'}
 for n,v in keep.items():
  dest=stage/n;dest.parent.mkdir(parents=True,exist_ok=True);os.link(BASE_STAGE/n,dest)
  assert row(dest)==v
 for label,src in [('native-proof.json',PROOF/'actual-native-receipt.json'),('r83-native-proof.json',ROOT/'vc-r83-six-paid-storehouse-native-proof/actual-native-receipt.json'),('source-audit.json',DEST/'source-receipt.json'),('export-receipt.json',RUN/'export-receipt.json'),('packed-resource-proof.json',RUN/'packed-resource-proof.json'),('post-export-proof.json',post)]:
  shutil.copy2(src,evidence/label);assert sha(src)==sha(evidence/label)
 digest=er['pack_sha256'];packname='frontier-six-r88-integrated-'+digest+'.pck'
 for n,v in er['outputs'].items():
  if n==STEM+'.html':continue
  dest=stage/(packname if n==STEM+'.pck' else n);os.link(content/n,dest);assert row(dest)==v
 manifest={'schema':'r88-private-parallel-six-integrated-pilot/1','private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'saveMode':MODE,'semanticInputProfile':SEMANTIC,'priorNativeProofSha256':er['prior_native_proof_sha256'],'targetNativeProofSha256':PROOF_SHA,'buildReceiptSha256':sha(RUN/'export-receipt.json'),'packedResourceProofSha256':sha(RUN/'packed-resource-proof.json'),'postExportNativeProofSha256':sha(post),'mainScene':SCENE,'executable':STEM,'pack':{'path':packname,'sha256':digest,'bytes':(stage/packname).stat().st_size}}
 (stage/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
 for f in (HERE/'runtime').glob('*.mjs'):
  target=stage/'runtime'/f.name;assert not target.exists();shutil.copy2(f,target)
 # Generated new exact manifest/pack admission, no old pack substitution.
 constants={'EXPECTED_PACK_SHA':digest,'EXPECTED_MANIFEST_SHA':sha(stage/MANIFEST),'EXPECTED_NATIVE_PROOF_SHA':manifest['priorNativeProofSha256'],'EXPECTED_PROFILE':PROFILE,'EXPECTED_GEOMETRY':GEOMETRY,'EXPECTED_MODEL':MODEL,'EXPECTED_SCHEMA':manifest['schema'],'EXPECTED_MANIFEST_FILE':MANIFEST,'EXPECTED_PACK_PATH':packname,'EXPECTED_PACK_BYTES':manifest['pack']['bytes'],'EXPECTED_MAIN_SCENE':SCENE,'EXPECTED_EXECUTABLE':STEM,'EXPECTED_TARGET_NATIVE_PROOF_SHA':PROOF_SHA,'EXPECTED_BUILD_RECEIPT_SHA':manifest['buildReceiptSha256'],'EXPECTED_PACKED_RESOURCE_PROOF_SHA':manifest['packedResourceProofSha256'],'SEMANTIC_INPUT_PROFILE':SEMANTIC}
 prior=(BASE_STAGE/'runtime/parallel-pack-admission-r73.mjs').read_text();suffix=prior[prior.index('export const SHA='):].replace('HOLD R75','HOLD R88')
 f=stage/'runtime/parallel-pack-admission-r88.mjs';f.write_text('/** Generated only from actual new R88 pack + manifest and real proof files. */\n'+''.join('export const '+k+'='+json.dumps(v,separators=(',',':'))+';\n' for k,v in constants.items())+suffix)
 old=(BASE_STAGE/'frontier-six-r82-depth-native-first-pilot.html').read_text();generated=(content/(STEM+'.html')).read_text();cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',generated)[0]);cfg={**cfg,'mainPack':packname,'fileSizes':{STEM+'.wasm':cfg['fileSizes'][STEM+'.wasm'],packname:manifest['pack']['bytes']}}
 page,nsub=re.subn(r'const GODOT_CONFIG = (\{[^\n]+\});','const GODOT_CONFIG = '+json.dumps(cfg,separators=(',',':'))+';',old);assert nsub==1
 page=page.replace('frontier-parallel-r75-semantic-context',STEM);page=once(page,'boot_verified_parallel_r82_depth.mjs','boot_verified_parallel_r88_integrated.mjs')
 assert 'frontier-parallel-r75-semantic-context' not in page and 'frontier-six-r75-semantic-context-' not in page and 'engine.startGame(' not in page
 (stage/ROUTE).write_text(page)
 assert list(stage.glob('*.pck'))==[stage/packname] and list(stage.glob('*.html'))==[stage/ROUTE]
 actual=inventory(stage);assert all(actual[n]==v for n,v in keep.items())
 added={n:v for n,v in actual.items() if n not in keep}
 for n in added:
  f=stage/n
  if f.suffix=='.mjs':
   subprocess.run(['node','--check',str(f)],check=True)
   for link in re.findall(r"""(?:from\s*|import\s*\()?['"]([.]{1,2}/[^'"]+?\.mjs)['"]""",f.read_text()):
    dest=(f.parent/link).resolve();assert dest.is_relative_to(stage) and dest.is_file(),(n,link)
 m=output/'stage-manifest-r88.json';m.write_text(json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
 r={'schema':'vc-r88-private-six-integrated-native-first-stage/1','route':ROUTE,'private':True,'public':False,'browser':False,'push':False,'deployment':False,'native_pack':manifest['pack'],'native_manifest_sha256':sha(stage/MANIFEST),'stage_manifest_sha256':sha(m),'prior_r82_stage_sha256':BASE_STAGE_PIN,'prior_native_proof_sha256':er['prior_native_proof_sha256'],'native_proof_sha256':PROOF_SHA,'post_export_native_proof_sha256':sha(post),'export_receipt_sha256':sha(RUN/'export-receipt.json'),'packed_resource_proof_sha256':sha(RUN/'packed-resource-proof.json'),'semanticInputProfile':SEMANTIC,'actual_new_pack_no_old_fallback':True,'inherited_files':len(keep),'added':added,'evidence':inventory(evidence),'new_visual_asset_transfer_bytes':0}
 write(stage/RECEIPT,r);print('R88 exact stage',stage,'receipt',sha(stage/RECEIPT),'manifest',sha(m),'new pack',digest)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.output.resolve())
