#!/usr/bin/env python3
"""Bind R75 boot ONLY after actual native export/proof+pack; no export here.
All inputs are existing real evidence. No template or old pack can pass."""
from pathlib import Path
import argparse,hashlib,json,re
p=argparse.ArgumentParser()
for n in ('manifest','pack','native-proof','export-receipt','packed-resource-proof','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
SEMANTIC='vc-r73-six-semantic-context/1'
OLD={'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','19bd461f2c720e77b9e8fce182fbee30ad96b0ed1acaf8a0d26a318e77c9c4ad'}
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  while b:=r.read(1024*1024):h.update(b)
 return h.hexdigest()
def clean(n):return isinstance(n,str) and re.fullmatch('[a-zA-Z0-9_.-]+',n) and n not in ('.','..')
m=json.loads(a.manifest.read_text());pk=m['pack'];actual=sha(a.pack)
assert m.get('semanticInputProfile')==SEMANTIC and m['private'] is True and m['public'] is False and m['schema'].startswith(('r75-','vc-r75-')),'R75 semantic native manifest required'
assert m['profile']=='vc-r46-parallel-fronts-six/1' and m['geometry']=='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1' and m['model']=='v45_civic_parallel_fronts_6p_native_model_candidate_v1' and m['saveMode']=='fresh_only_codec_unqualified'
assert actual==pk['sha256'] and actual not in OLD and pk['bytes']==a.pack.stat().st_size>0 and clean(pk['path']) and pk['path']==a.pack.name and actual in pk['path'] and a.pack.open('rb').read(4)==b'GDPC'
assert clean(a.manifest.name) and clean(m['executable']) and isinstance(m['mainScene'],str) and m['mainScene'].startswith('res://')
for k,f in [('targetNativeProofSha256',a.native_proof),('buildReceiptSha256',a.export_receipt),('packedResourceProofSha256',a.packed_resource_proof)]:assert sha(f)==m[k],(k,'proof digest')
assert re.fullmatch('[a-f0-9]{64}',m['priorNativeProofSha256'])
constants={'EXPECTED_PACK_SHA':actual,'EXPECTED_MANIFEST_SHA':sha(a.manifest),'EXPECTED_NATIVE_PROOF_SHA':m['priorNativeProofSha256'],'EXPECTED_PROFILE':m['profile'],'EXPECTED_GEOMETRY':m['geometry'],'EXPECTED_MODEL':m['model'],'EXPECTED_SCHEMA':m['schema'],'EXPECTED_MANIFEST_FILE':a.manifest.name,'EXPECTED_PACK_PATH':pk['path'],'EXPECTED_PACK_BYTES':pk['bytes'],'EXPECTED_MAIN_SCENE':m['mainScene'],'EXPECTED_EXECUTABLE':m['executable'],'EXPECTED_TARGET_NATIVE_PROOF_SHA':m['targetNativeProofSha256'],'EXPECTED_BUILD_RECEIPT_SHA':m['buildReceiptSha256'],'EXPECTED_PACKED_RESOURCE_PROOF_SHA':m['packedResourceProofSha256'],'SEMANTIC_INPUT_PROFILE':SEMANTIC}
source='/** Generated only from exact real R75 pack/manifest and matching proof files. */\n'+''.join('export const '+k+'='+json.dumps(v,separators=(',',':'))+';\n' for k,v in constants.items())
source+='''
export const SHA=/^[a-f0-9]{64}$/;
export function assertParallelPackAdmission(a){
 if(!a||a.private!==true||a.public!==false||a.profile!==EXPECTED_PROFILE||a.geometry!==EXPECTED_GEOMETRY||a.model!==EXPECTED_MODEL||a.loadedPckSha256!==EXPECTED_PACK_SHA||a.manifestPckSha256!==EXPECTED_PACK_SHA||a.manifestSha256!==EXPECTED_MANIFEST_SHA||a.priorNativeProofSha256!==EXPECTED_NATIVE_PROOF_SHA||a.targetNativeProofSha256!==EXPECTED_TARGET_NATIVE_PROOF_SHA||a.buildReceiptSha256!==EXPECTED_BUILD_RECEIPT_SHA||a.packedResourceProofSha256!==EXPECTED_PACKED_RESOURCE_PROOF_SHA||a.semanticInputProfile!==SEMANTIC_INPUT_PROFILE)throw Error('HOLD R75 exact semantic pack admission');
 return true;
}
'''
a.output.mkdir(parents=True,exist_ok=True)
dest=a.output/'parallel-pack-admission-r73.mjs';assert not dest.exists();dest.write_text(source)
boot=Path(__file__).with_name('runtime')/'boot_verified_parallel_r73_semantic_context.mjs'
out=a.output/boot.name;assert not out.exists();out.write_bytes(boot.read_bytes())
print(json.dumps({'pack':pk,'manifestSHA':sha(a.manifest),'generatedAdmissionSHA':sha(dest),'bootSHA':sha(out),'semanticProfile':SEMANTIC},indent=2))
