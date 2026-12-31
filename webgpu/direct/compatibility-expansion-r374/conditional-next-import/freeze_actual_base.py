#!/usr/bin/env python3
"""Freeze explicit verified R366 actual receipt pins and R374 exact lane config once; no engine."""
from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r366-integrated-private-source'; C=W/'vc-r374-integrated-product-prep'
def need(v,m):
 if not v:raise ValueError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def dump(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2,sort_keys=True);f.write('\n')
def main():
 need(len(sys.argv)==3 and all(re.fullmatch('[0-9a-f]{64}',s) for s in sys.argv[1:]),'exact actual import SHA and source SHA required')
 need(not (D/'actual-base-pins.json').exists() and not (C/'lanes.json').exists(),'fresh pins and config only')
 files=['actual-import-receipt.json','source-receipt.json','actual-full-files.json','actual-source-files.json','actual-import-files.json','actual-uid-cache.bin','actual-uid-path-map-files.json']
 pins={n:sha(B/n) for n in files}
 need(pins['actual-import-receipt.json']==sys.argv[1] and pins['source-receipt.json']==sys.argv[2],'actual import/source pins supplied by executor')
 a=read(B/files[0]);s=read(B/files[1]);cfg=read(C/'lanes-draft.json')
 need(pins['actual-source-files.json']==cfg['expected_r366_source_files_sha256'],'actual R366 source ledger exact reviewed draft baseline')
 need(a['candidate_overlay_receipt_sha256']==s['candidate_overlay_receipt_sha256']==cfg['expected_r366_source_overlay_receipt_sha256'],'actual R366 candidate exact original')
 need(a['source_receipt_sha256']==pins['source-receipt.json'] and a['full_files_sha256']==pins['actual-full-files.json'] and a['source_files_sha256']==pins['actual-source-files.json'] and a['import_files_sha256']==pins['actual-import-files.json'] and a['actual_post_uid_cache_sha256']==pins['actual-uid-cache.bin'] and a['actual_uid_semantic_map_sha256']==pins['actual-uid-path-map-files.json'],'exact receipt ledger/UID links')
 need(a['actual_import_exit']==0 and a['godot_version']=='4.6.3.stable.official.7d41c59c4' and a['actual_uid_records']==1201 and a['actual_uid_binary_exact'] and a['actual_uid_path_to_id_map_exact'] and not a['actual_uid_serialization_order_changed'] and a['actual_uid_added']==a['actual_uid_removed']==a['actual_uid_changed']==0 and not a['changed_imports'] and not a['new_source_sidecars'] and a['no_import_rerun'] and a['shared_mutable_inode_count']==0,'actual R366 strict official import')
 dump(D/'actual-base-pins.json',pins)
 dump(C/'lanes.json',{'base_actual_import_sha256':sys.argv[1],'base_source_receipt_sha256':sys.argv[2],'lanes':cfg['lanes']})
 print('R374 exact base pins',sha(D/'actual-base-pins.json'),'lane config',sha(C/'lanes.json'))
if __name__=='__main__':main()
