"""Actual qualified future R71 stage only. No old pack or synthetic proof."""
from pathlib import Path
import json,re
from package_r71 import HERE,BASE,ROUTE,RECEIPT,MANIFEST,PROFILE,GEOMETRY,MODEL,MODE,SEMANTIC,NATIVE_PIN,SOURCE_AUDIT_PIN,OLD_PACKS,actual_semantic,inventory,sha,row,source_pin,SOURCE_PINS
import scope_r68 as old
from scope_r68 import native_gate,strict_visual_gate,bracket,trusted,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops,architecture_evidence,bracket_architecture
STAGE_RECEIPT=RECEIPT
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve()
 assert receipt==web/RECEIPT and re.fullmatch('[a-f0-9]{64}',pin) and sha(receipt)==pin
 r=json.loads(receipt.read_text());assert r['schema']=='vc-r71-private-six-semantic-native-first-stage/1' and r['private'] is True and r['public'] is False and r['browser'] is False and r['new_native_export'] is True and r['semanticInputProfile']==SEMANTIC and r['route']==ROUTE and r['native_proof_sha256']==NATIVE_PIN and r['omitted_all_old_root_packs_and_routes'] is True
 parent=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA);assert r['prior_r68_stage_sha256']==old.STAGE_SHA
 manifest_file=web.parent/'stage-manifest-r71.json';assert sha(manifest_file)==r['stage_manifest_sha256']
 expected=json.loads(manifest_file.read_text());actual=inventory(web);actual.pop(RECEIPT);assert actual==expected
 evidence=web.parent/'evidence';assert inventory(evidence)==r['evidence']
 n=json.loads((evidence/'native-proof.json').read_text());post=json.loads((evidence/'post-export-proof.json').read_text());ex=json.loads((evidence/'export-receipt.json').read_text())
 assert sha(evidence/'native-proof.json')==NATIVE_PIN and n['pass'] is True and actual_semantic(n) and post['pass'] is True and actual_semantic(post)
 assert sha(evidence/'source-audit.json')==r['source_audit_sha256']==SOURCE_AUDIT_PIN and post['source_audit_sha256']==SOURCE_AUDIT_PIN and post['source_replay_bound_to_exact_actual_pack_and_export'] is True and post['actual_packed_runtime'] is False
 assert sha(evidence/'post-export-proof.json')==r['post_export_native_proof_sha256'] and sha(evidence/'export-receipt.json')==r['export_receipt_sha256'] and sha(evidence/'packed-resource-proof.json')==r['packed_resource_proof_sha256']
 assert all(source_pin(ex,k)==v for k,v in SOURCE_PINS.items())
 mfile=web/MANIFEST;assert sha(mfile)==r['native_manifest_sha256']
 m=json.loads(mfile.read_text());pack=m['pack'];assert m['profile']==PROFILE and m['geometry']==GEOMETRY and m['model']==MODEL and m['saveMode']==MODE and m['semanticInputProfile']==SEMANTIC and m['targetNativeProofSha256']==NATIVE_PIN and m['postExportNativeProofSha256']==r['post_export_native_proof_sha256'] and m['buildReceiptSha256']==r['export_receipt_sha256'] and m['packedResourceProofSha256']==r['packed_resource_proof_sha256']
 assert pack==r['native_pack'] and pack['sha256'] not in OLD_PACKS and pack['path']=='frontier-six-r71-semantic-'+pack['sha256']+'.pck' and row(web/pack['path'])=={'sha256':pack['sha256'],'bytes':pack['bytes']} and post['pack_sha256']==pack['sha256']==ex['pack_sha256']
 assert list(web.glob('*.pck'))==[web/pack['path']] and list(web.glob('*.html'))==[web/ROUTE]
 inherited={k:v for k,v in actual.items() if k not in r['added']}
 assert len(inherited)==r['inherited_asset_runtime_vendor_license_files'] and all(row(BASE/k)==v and (BASE/k).stat().st_ino==(web/k).stat().st_ino for k,v in inherited.items())
 assert all(actual[k]==v for k,v in r['added'].items())
 # New pack and source identity pinned; do not inherit stage receipt as native proof.
 return {**parent,'stage_receipt_sha256':pin,'stage_manifest_sha256':r['stage_manifest_sha256'],'prior_stage_receipt_sha256':old.STAGE_SHA,'route':ROUTE,'manifest_sha256':r['native_manifest_sha256'],'pack':pack,'semanticInputProfile':SEMANTIC,'target_native_proof_sha256':NATIVE_PIN,'post_export_native_proof_sha256':r['post_export_native_proof_sha256'],'export_receipt_sha256':r['export_receipt_sha256'],'packed_resource_proof_sha256':r['packed_resource_proof_sha256'],'new_visual_asset_transfer_bytes':0}
def frame_gate(d,pack):
 return bool(old.frame_gate(d,pack) and d['presentation'].get('semanticInputProfile')==SEMANTIC)
def compare_and_crop(before,after,architecture,new_png,out):
 result=old.compare_and_crop(before,after,architecture,new_png,out)
 if result.get('eligible'):
  current=out/result['after']['path'];new=out/'actual-r71-keep-after.png'
  assert not new.exists();current.rename(new);result['after']['path']=new.name
 return result
