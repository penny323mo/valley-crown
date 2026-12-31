#!/usr/bin/env python3
"""Freeze future exact independently imported R366; no engine/network/actions."""
from pathlib import Path
import json,hashlib,re,argparse,sys
D=Path(__file__).resolve().parent;W=D.parent
SOURCE_RECIPE=W/'vc-r366-integrated-product-prep/source-receipt.json'
SEAL=W/'vc-r366-next-import-recipe-prep/seal.json'
R='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed';SE='e950f46a399cce590fbc25768ee80430bded571ca403c89ff671d051c78f1e5e'
BASE=W/'vc-r361-integrated-private-source';OLD_EXPORT=W/'vc-r361-split-native-only-export/export-receipt.json'
OLD_PACK=Path('/tmp/vc-r361-native-export-artifacts/output/frontier-r359-native-playable-private.pck')
OLD_EXPORT_SHA='8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655';OLD_PACK_SHA='9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5'
PARENT_PINS='346241b5e5336fb96dd7fb647398cc48c0c0dd4508e324eccd22c721ad275cd5'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,msg):
 if not v:raise ValueError('HOLD '+msg)
def read(p,h=None):
 if h:need(sha(p)==h,'exact SHA '+str(p))
 return json.loads(p.read_text())
def scan(path):
 out={}
 for f in sorted(path.rglob('*')):
  need(not f.is_symlink(),'no symlink')
  if f.is_file():out[f.relative_to(path).as_posix()]=sha(f)
 return out
def static():
 q=read(SOURCE_RECIPE,R);s=read(SEAL,SE)
 need(q['source_only'] and not any(q[k] for k in ('actual_import','actual_export','actual_runtime','actual_raster','public','new_imports','new_raw_paths','new_source_paths','new_uid_paths')) and s['compose_receipt_sha256']==R and not s['actual_import'] and s['source_only'],'exact conditional source-only overlay')
 base=read(BASE/'actual-import-receipt.json',q['base_actual_import_receipt_sha256']);need(base['actual_import_exit']==0 and base['actual_uid_records']==1201 and base['actual_uid_binary_exact'] and base['actual_uid_path_to_id_map_exact'] and not base['changed_imports'],'actual retained R361 base')
 old=read(BASE/'actual-source-files.json',q['base_source_files_sha256']);full=read(BASE/'actual-full-files.json',q['base_full_files_sha256']);imp=read(BASE/'actual-import-files.json',q['base_import_files_sha256'])
 need(scan(BASE/'project')==full and len(old)==2667 and len(full)==3569 and len(imp)==810,'exact current R361 actual base disk bytes')
 ov=SOURCE_RECIPE.parent;new=read(ov/'expected-source-files.json',q['expected_source_files_sha256']);nf=read(ov/'expected-pre-import-full-files.json',q['expected_pre_import_full_files_sha256']);ni=read(ov/'expected-import-files.json',q['expected_import_files_sha256'])
 delta={k:{'before':old.get(k),'after':new.get(k)} for k in set(old)|set(new) if old.get(k)!=new.get(k)}
 need(ni==imp and nf==full|{k:v['after'] for k,v in delta.items()} and new=={k:v for k,v in nf.items() if not k.startswith('.godot/')} and len(delta)==7==len(q['changed_source']) and set(delta)==set(q['changed_source']),'exact closed R366 source-only successor')
 for k,v in q['changed_source'].items():need(sha(W/v['from'])==v['after']==delta[k]['after'] and v['before']==delta[k]['before'] and sha(W/v['patch'])==v['patch_sha256'] and v['exact_forward_inverse'],'exact changed path bytes/patch '+k)
 need(sha(OLD_PACK)==OLD_PACK_SHA and read(OLD_EXPORT,OLD_EXPORT_SHA)['pack_sha256']==OLD_PACK_SHA,'exact actual R361 PCK/export')
 return q,s,old,full,imp,new,nf,delta
def inspect_actual(S,source_sha,import_sha):
 need(S.resolve()==W/'vc-r366-integrated-private-source' and S.is_dir(),'exact future isolated R366 source directory')
 q,se,old,bf,bi,new,nf,delta=static()
 s=read(S/'source-receipt.json',source_sha);i=read(S/'actual-import-receipt.json',import_sha)
 need(s['schema']=='vc-r366-integrated-private-source/1' and i['schema']=='vc-r366-integrated-product-actual-semantic-uid-import/1' and s['actual_materialization'] and not s['public'] and not i['public'] and s['candidate_overlay_receipt_sha256']==i['candidate_overlay_receipt_sha256']==R and s['conditional_import_seal_sha256']==i['conditional_import_seal_sha256']==SE and i['source_receipt_sha256']==source_sha and i['base_actual_import_receipt_sha256']==q['base_actual_import_receipt_sha256'],'exact actual source/compose/seal/import lineage')
 need(i['actual_import_exit']==0 and i['godot_version']=='4.6.3.stable.official.7d41c59c4' and (i['source_count'],i['import_count'],i['full_count'])==(2667,810,3569) and i['no_import_rerun'] and i['shared_mutable_inode_count']==0 and not i['new_source_sidecars'] and not i['changed_imports'],'one actual clean import')
 full=read(S/'actual-full-files.json',i['full_files_sha256']);src=read(S/'actual-source-files.json',i['source_files_sha256']);imports=read(S/'actual-import-files.json',i['import_files_sha256'])
 need(scan(S/'project')==full and src==new and imports==bi and set(full)==set(nf) and {k for k in full if full[k]!=nf[k]}<= {'.godot/editor/filesystem_cache10'},'exact actual all frozen source/cache bytes; bounded editor metadata only')
 need(sha(S/'pre-import-source-files.json')==q['expected_source_files_sha256'] and sha(S/'pre-import-full-files.json')==q['expected_pre_import_full_files_sha256'] and sha(S/'pre-import-import-files.json')==q['expected_import_files_sha256'],'exact preimport frozen ledgers')
 base=read(BASE/'actual-import-receipt.json',q['base_actual_import_receipt_sha256'])
 need(i['actual_uid_path_to_id_map_exact'] and i['actual_uid_binary_exact'] and i['actual_uid_records']==1201 and not any(i[k] for k in ('actual_uid_added','actual_uid_removed','actual_uid_changed','actual_uid_serialization_order_changed','actual_new_uid_cache_rows')) and i['actual_uid_semantic_map_sha256']==base['actual_uid_semantic_map_sha256']==sha(S/'actual-uid-path-map-files.json') and i['actual_prior_uid_cache_sha256']==i['actual_post_uid_cache_sha256']==base['actual_post_uid_cache_sha256']==sha(S/'project/.godot/uid_cache.bin')==sha(S/'actual-uid-cache.bin'),'exact 1201 UID path/id/map/order/raw bytes')
 c=read(S/'actual-preimport-check-receipt.json',i['actual_direct_checks_receipt_sha256'])
 need(c['actual_all_pass'] and c['candidate_overlay_receipt_sha256']==R and c['conditional_import_seal_sha256']==SE and c['actual_source_sha256']==q['expected_source_files_sha256'] and set(c['checks'])==set(se['required_direct_parser_checks']) and len(c['checks'])==8,'exact actual eight direct checker coverage')
 error=re.compile(rb'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):')
 for k,v in c['checks'].items():need(v['exit']==0 and v['actual_error_free'] and sha(S/v['log'])==v['sha256'] and not error.search((S/v['log']).read_bytes()),'actual check log '+k)
 need((S/'actual-import.exit').read_text().strip()=='0' and sha(S/'actual-import.exit')==i['actual_import_exit_sha256'] and sha(S/'actual-import.log')==i['actual_import_log_sha256'] and not error.search((S/'actual-import.log').read_bytes()),'actual clean official import status/log')
 return full,s,i,delta
def freeze(S,source_sha,import_sha):
 full,s,i,delta=inspect_actual(S,source_sha,import_sha)
 p=read(W/'vc-r361-split-private-six-web-prep/frozen-pins.json',PARENT_PINS)
 p.update({'actual_r366_import_frozen':True,'source_directory':'vc-r366-integrated-private-source','source_receipt_sha256':source_sha,'source_schema':s['schema'],'import_receipt_sha256':import_sha,'import_schema':i['schema'],'source_overlay_receipt_sha256':R,'conditional_import_seal_sha256':SE,'actual_preimport_check_receipt_sha256':i['actual_direct_checks_receipt_sha256'],'source_files_sha256':i['source_files_sha256'],'import_files_sha256':i['import_files_sha256'],'full_files_sha256':i['full_files_sha256'],'import_log_sha256':i['actual_import_log_sha256'],'uid_count':1201,'uid_cache_sha256':i['actual_post_uid_cache_sha256'],'actual_uid_semantic_map_sha256':i['actual_uid_semantic_map_sha256'],'base_semantic_import_receipt_sha256':i['base_actual_import_receipt_sha256'],'prior_export_receipt_sha256':OLD_EXPORT_SHA,'prior_pack_sha256':OLD_PACK_SHA,'pack_delta_against_actual_r361':delta,'actual_changed_source_pins':read(SOURCE_RECIPE)['changed_source'],'actual_changed_shader_pins':{'frontier_r142_six_ground.gdshader':delta['frontier_r142_six_ground.gdshader']['after']},'actual_new_imports':{},'actual_new_source_paths':{},'actual_new_uid_cache_rows':{},'new_source_sidecar_pins':{},'actual_current_new_raw_paths':{},'actual_prior_slate_map_pins_are_retained_not_new_this_release':True})
 out=D/'frozen-pins.json'
 with out.open('x') as f:json.dump(p,f,indent=2,sort_keys=True);f.write('\n')
 print('R366 actual import frozen',sha(out))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--source-sha',required=True);ap.add_argument('--import-sha',required=True);x=ap.parse_args();freeze(x.source,x.source_sha,x.import_sha)
