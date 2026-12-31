#!/usr/bin/env python3
"""Future actual corrected R379 import only, no engine in this recipe."""
from pathlib import Path
import json,hashlib,sys,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r379-integrated-private-source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def req(x,m):
 if not x:raise ValueError('HOLD '+m)
def read(p):return json.loads(p.read_text())
def main():
 req(len(sys.argv)==3 and all(re.fullmatch('[0-9a-f]{64}',s) for s in sys.argv[1:]),'actual import and actual source receipt pins from future executor')
 req(not (D/'lanes.json').exists() and not (D/'actual-base-pins.json').exists(),'fresh exact config only');cfg=read(D/'lanes-draft.json')
 ar=B/'actual-import-receipt.json';sr=B/'source-receipt.json';a=read(ar);s=read(sr);req(sha(ar)==sys.argv[1] and sha(sr)==sys.argv[2],'actual pins')
 req(a['candidate_overlay_receipt_sha256']==s['candidate_overlay_receipt_sha256']==cfg['expected_r379_source_overlay_receipt_sha256'] and a['conditional_import_seal_sha256']==s['conditional_import_seal_sha256']==cfg['expected_r379_next_import_seal_sha256'],'actual direct R379 corrected source, not preimport R374 HOLD')
 req(a['source_receipt_sha256']==sys.argv[2] and a['source_files_sha256']==sha(B/'actual-source-files.json')==cfg['expected_r379_source_files_sha256'] and a['import_files_sha256']==sha(B/'actual-import-files.json')==cfg['expected_r379_import_files_sha256'] and a['full_files_sha256']==sha(B/'actual-full-files.json'),'actual exact ledger closure')
 req(a['godot_version']=='4.6.3.stable.official.7d41c59c4' and a['actual_import_exit']==0 and a['actual_uid_records']==1201 and a['actual_uid_binary_exact'] and a['actual_uid_path_to_id_map_exact'] and not a['actual_uid_serialization_order_changed'] and a['actual_uid_added']==a['actual_uid_removed']==a['actual_uid_changed']==0 and not a['changed_imports'] and not a['new_source_sidecars'] and a['no_import_rerun'] and a['shared_mutable_inode_count']==0,'actual official direct clean R379 import')
 files=['actual-import-receipt.json','source-receipt.json','actual-full-files.json','actual-source-files.json','actual-import-files.json','actual-uid-cache.bin','actual-uid-path-map-files.json']
 pins={n:sha(B/n) for n in files}
 req(pins['actual-uid-cache.bin']==a['actual_post_uid_cache_sha256'] and pins['actual-uid-path-map-files.json']==a['actual_uid_semantic_map_sha256'],'exact actual UID receipt pins')
 with (D/'actual-base-pins.json').open('x') as f:json.dump(pins,f,indent=2,sort_keys=True);f.write('\n')
 with (D/'lanes.json').open('x') as f:json.dump({'base_actual_import_sha256':sys.argv[1],'base_source_receipt_sha256':sys.argv[2],'lanes':cfg['lanes']},f,indent=2,sort_keys=True);f.write('\n')
 print('R382 exact actual base config',sha(D/'lanes.json'))
if __name__=='__main__':main()
