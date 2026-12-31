#!/usr/bin/env python3
"""Freeze only after independently supplied actual import receipt; no engine/export/network."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
D=Path(__file__).resolve().parent;W=D.parent
RECIPE='03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d'
PARENT_PINS='e5650bf8121ca8f5e0733a544b751ef7ff823fed8f98ca0bab3be4ad6f20987b'
PACK_SOURCE='d2091137bcfe21ff37359072f88f846ba445e6164e454cb24bda41fcf7e157f7'
PACK_EXPORT='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32'
PACK_SHA='9bdd653326a22cb9fd838097e83e576126572ae51fb6cf33a01efe72fd485186'
BASE_SOURCE='ee43c9347c78af80d7408416eb66deed16fe5c0a49aee3d7a89eb40d2ce03940'
BASE_IMPORT='4cd3c77c60138677d0fb9155d40a92261dfc93e52622adc5e7267934ed352086'
SLATE_RAW='40fcdd11a2cf65720e906ea453adfe5c97d995b46de8bf0534701a1efa0076bb'
ACTUAL_UID='7a1a6294dcb2a80948f0f8937d126332e7e49d72adecce186b59fdec9b518588'
SEMANTIC_UID='847b9a2f96e034deea957bc44f20bbc1618e02fbef661af8627342f24ebf7174'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,m):
 if not ok:raise ValueError('HOLD: '+m)
def get(p):return json.loads(p.read_text())
def freeze(source,source_sha,import_sha):
 # Require exact future actual receipt digests from actual materializer; do not auto-pick unknown artifacts.
 need(source.resolve()==W/'vc-r359-integrated-private-source' and source.resolve().is_dir(),'exact official isolated R359 source directory')
 need(all(re.fullmatch('[0-9a-f]{64}',x) for x in (source_sha,import_sha)),'explicit actual SHA256 pins')
 source=source.resolve();rpath=W/'vc-r359-integrated-product-prep/source-receipt.json';q=get(rpath)
 need(sha(rpath)==RECIPE and q['final_sealed'] and not q['actual_import'] and q['base_source_receipt_sha256']==BASE_SOURCE and q['base_actual_import_receipt_sha256']==BASE_IMPORT,'exact sealed R359 candidate and actual R358 base')
 sp=source/'source-receipt.json';ip=source/'actual-import-receipt.json'
 need(sp.is_file() and ip.is_file() and sha(sp)==source_sha and sha(ip)==import_sha,'actual future materialization/import receipts match provided pins')
 s,i=get(sp),get(ip);need(s['schema']=='vc-r359-integrated-private-source/1' and i['schema']=='vc-r359-integrated-product-actual-semantic-uid-import/1' and s['actual_materialization'] and not s['public'] and not i['public'] and i['source_receipt_sha256']==source_sha and s['candidate_overlay_receipt_sha256']==i['candidate_overlay_receipt_sha256']==RECIPE and i['base_actual_import_receipt_sha256']==BASE_IMPORT,'exact independently created receipt lineage')
 need(i['actual_import_exit']==0 and i['godot_version']=='4.6.3.stable.official.7d41c59c4' and i['source_count']==2667 and i['full_count']==3569 and i['import_count']==810 and i['no_import_rerun'] and not i['changed_imports'] and not i['new_source_sidecars'] and i['shared_mutable_inode_count']==0,'one exact actual clean import')
 need(i['actual_uid_path_to_id_map_exact'] and i['actual_uid_records']==1201 and i['actual_uid_added']==i['actual_uid_removed']==i['actual_uid_changed']==0 and i['actual_uid_binary_exact'] and not i['actual_uid_serialization_order_changed'] and i['actual_prior_uid_cache_sha256']==i['actual_post_uid_cache_sha256']==ACTUAL_UID and i['actual_uid_semantic_map_sha256']==SEMANTIC_UID and set(i['actual_metadata_only_changes'])<={'.godot/editor/filesystem_cache10'},'actual exact UID bytes/map/order, importer metadata only')
 need(i['source_files_sha256']==q['expected_source_files_sha256'] and i['import_files_sha256']==q['expected_import_files_sha256'],'actual expected unchanged imported and source ledger digest')
 ledger={x:get(source/f'actual-{x}-files.json') for x in ('source','import','full')}
 for x,v in ledger.items():need(sha(source/f'actual-{x}-files.json')==i[f'{x}_files_sha256'],'actual exact persisted ledger '+x)
 # Hash actual files from disk, not just reported receipts.
 root=source/'project';actual={}
 for p in sorted(root.rglob('*')):
  need(not p.is_symlink(),'no source symlink')
  if p.is_file():actual[p.relative_to(root).as_posix()]=sha(p)
 need(actual==ledger['full'] and {k:v for k,v in actual.items() if not k.startswith('.godot/')}==ledger['source'] and {k:v for k,v in actual.items() if k.startswith('.godot/imported/')}==ledger['import'],'all actual frozen source, import and full bytes independently verified')
 need(sha(root/'.godot/uid_cache.bin')==ACTUAL_UID and sha(source/'actual-uid-path-map-files.json')==SEMANTIC_UID,'actual persisted raw UID and semantic map')
 log=source/'actual-import.log';status=source/'actual-import.exit'
 need(sha(log)==i['actual_import_log_sha256'] and status.read_text().strip()=='0' and sha(status)==i['actual_import_exit_sha256'] and not re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()),'actual import exit/log exact clean')
 pre=source/'actual-preimport-check-receipt.json';j=get(pre)
 need(sha(pre)==i['actual_direct_checks_receipt_sha256'] and j['actual_all_pass'] and j['actual_source_sha256']==q['expected_source_files_sha256'] and j['candidate_overlay_receipt_sha256']==RECIPE and set(j['checks'])==set(q['required_direct_parser_checks']) and len(j['checks'])==13,'actual 13 parser checks')
 for k,v in j['checks'].items():need(v['exit']==0 and sha(source/v['log'])==v['sha256'],'actual parser result '+k)
 p=W/'vc-r358-split-private-six-web-prep/frozen-pins.json';need(sha(p)==PARENT_PINS,'exact previously checked frozen R358 source pins')
 pins=get(p)
 oldpath=W/'vc-r354-integrated-private-source/actual-source-files.json';need(sha(oldpath)==PACK_SOURCE,'exact last actually packed source R354')
 old=get(oldpath);new=ledger['source'];keys={k for k in set(old)|set(new) if old.get(k)!=new.get(k)}
 delta={k:{'before':old.get(k),'after':new.get(k)} for k in keys}
 need(len(keys)==11 and sum(k.endswith('.gd') for k in keys)==9 and sum(k.endswith('.jpg.bin') for k in keys)==2 and {k for k in keys if k.endswith('.jpg.bin')}==set(q['new_immutable_raw']),'exact cumulative R358+R359 actual pack delta nine existing scripts plus two raw')
 need(all(delta[k]['before'] is not None for k in keys if k.endswith('.gd')),'no new compiled script')
 prior=W/'vc-r354-split-native-only-export/export-receipt.json';need(sha(prior)==PACK_EXPORT and get(prior)['pack_sha256']==PACK_SHA and sha(Path('/tmp/vc-r354-native-export-artifacts/output/frontier-r354-native-playable-private.pck'))==PACK_SHA,'exact actual R354 packed predecessor')
 raw=W/'vc-r359-keep-original-slate-prep/raw-originals-receipt.json';need(sha(raw)==SLATE_RAW,'exact original slate provenance')
 from PIL import Image
 for k,v in q['new_immutable_raw'].items():
  a=get(raw)['raw_additions'][k];need(sha(root/k)==sha(W/a['source'])==v['sha256']==a['sha256'] and (root/k).stat().st_size==a['bytes']==v['bytes'] and a['license']=='CC0 1.0','exact actual raw CC0 slate source')
  with Image.open(root/k) as im:need(im.size==(2048,2048) and im.format=='JPEG','actual original 2K JPEG dimensions')
 pins.update({'actual_r359_import_frozen':True,'source_directory':'vc-r359-integrated-private-source','source_receipt_sha256':source_sha,'source_schema':s['schema'],'import_receipt_sha256':import_sha,'import_schema':i['schema'],'actual_uid_semantic_map_sha256':i['actual_uid_semantic_map_sha256'],'base_semantic_import_receipt_sha256':BASE_IMPORT,'source_overlay_receipt_sha256':RECIPE,'actual_preimport_check_receipt_sha256':sha(pre),'source_files_sha256':i['source_files_sha256'],'import_files_sha256':i['import_files_sha256'],'full_files_sha256':i['full_files_sha256'],'import_log_sha256':i['actual_import_log_sha256'],'uid_cache_sha256':ACTUAL_UID,'uid_count':1201,'new_source_sidecar_pins':{},'actual_new_uid_cache_rows':{},'actual_changed_source_pins':q['changed_source'],'actual_changed_shader_pins':{},'actual_new_raw_assets':q['new_immutable_raw'],'actual_new_raw_asset_pins':{k:v['sha256'] for k,v in q['new_immutable_raw'].items()},'actual_new_raw_receipt_sha256':SLATE_RAW,'pack_delta_against_actual_r354':delta,'actual_prior_export_boot_template_sha256':sha(W/'vc-r354-split-private-six-web-prep/native-only-boot.template.mjs')})
 out=D/'frozen-pins.json';need(not out.exists(),'fresh pins only, no changes to previous actual freezes')
 with out.open('x') as f:json.dump(pins,f,sort_keys=True,indent=2);f.write('\n')
 print('R359 actual import only frozen',sha(out))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--source-sha',required=True);ap.add_argument('--import-sha',required=True);a=ap.parse_args();freeze(a.source,a.source_sha,a.import_sha)
