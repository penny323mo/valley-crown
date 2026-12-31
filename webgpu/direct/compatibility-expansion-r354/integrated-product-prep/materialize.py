#!/usr/bin/env python3
"""Recipe only. No Godot execution; independent actual import by root."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,tempfile,struct
D=Path(__file__).resolve().parent;W=D.parent
def need(v,why):
 if not v:raise ValueError('HOLD '+why)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h is not None:need(sha(p)==h,'pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def scan(p):
 need(p.is_dir(),'project missing')
 out={}
 for f in p.rglob('*'):
  need(not f.is_symlink(),'unauthorized symlink '+str(f))
  if f.is_file():out[f.relative_to(p).as_posix()]=sha(f)
 return out
def split(x):return {k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')}
def immutable(k):
 p=Path(k)
 return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
def atomic(dest,src,h):
 fd,tmp=tempfile.mkstemp(prefix='.r354-',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as inp:shutil.copyfileobj(inp,out)
  need(sha(Path(tmp))==h,'atomic bytes '+str(src));os.replace(tmp,dest)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def uid_rows(data):
 need(len(data)>=4,'actual UID cache framing');n=struct.unpack_from('<I',data)[0];need(1<=n<=20000,'bounded actual UID count')
 at=4;out={};used=set()
 for _ in range(n):
  need(at+12<=len(data),'actual UID record header');uid,size=struct.unpack_from('<QI',data,at);at+=12
  need(0<size<=8192 and at+size<=len(data),'actual UID record extent')
  path=data[at:at+size].decode('utf-8','strict');at+=size
  need(path.startswith('res://') and path not in out and uid not in used,'unique UID path/id');out[path]=uid;used.add(uid)
 need(at==len(data),'actual UID trailing bytes');return out
def main():
 need(len(sys.argv)==4 and sys.argv[1] in {'prepare','post-import'},'usage: materialize.py prepare|post-import <independent candidate root> <exact overlay receipt SHA>')
 mode=sys.argv[1];dest=Path(sys.argv[2]).resolve();R=sys.argv[3]
 r=read(D/'source-receipt.json',R);need(R==sha(D/'source-receipt.json') and r['schema']=='vc-r354-r346-reviewed-product-source-only/1' and r['final_sealed'],'exact R354 frozen source receipt');base=Path(r['base']);p=dest/'project'
 need(dest.is_relative_to(W) and dest!=W and not dest.is_relative_to(base.parent) and not base.is_relative_to(dest),'independent scratch destination only')
 semantic=base.parent;bi=read(semantic/'actual-import-receipt.json',r['base_actual_import_receipt_sha256'])
 need(bi['actual_import_exit']==0 and bi['actual_uid_path_to_id_map_exact'] and bi['actual_uid_records']==1198 and bi['actual_uid_added']==2 and bi['actual_uid_changed']==bi['actual_uid_removed']==0 and not bi['changed_imports'] and set(bi['new_source_sidecars'])=={'frontier_r345_six_military_formation.gd.uid','frontier_r345_six_paid_barracks_masonry.gd.uid'} and bi['shared_mutable_inode_count']==0 and bi['no_import_rerun'],'exact actual prior R346 receipt')
 need(sha(base.parent/'source-receipt.json')==r['base_source_receipt_sha256'] and bi['source_receipt_sha256']==r['base_source_receipt_sha256'],'actual R346 source receipt pin')
 old=read(semantic/'actual-full-files.json',r['base_full_files_sha256'])
 old_source=read(semantic/'actual-source-files.json',r['base_source_files_sha256'])
 old_import=read(semantic/'actual-import-files.json',r['base_import_files_sha256'])
 target=read(D/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256'])
 ts=read(D/'expected-source-files.json',r['expected_source_files_sha256'])
 ti=read(D/'expected-import-files.json',r['expected_import_files_sha256'])
 changes=r['changed_source'];raw=r['new_immutable_raw']
 need(set(raw)=={'art/native-r80-paid-halls/medieval_wood_nor_gl_2k.jpg.bin','art/native-r80-paid-halls/medieval_wood_arm_2k.jpg.bin'} and sum(x['bytes'] for x in raw.values())==3662178 and len(r['expected_new_uid_cache_paths'])==3 and all(k in r['explicit_new_raw_export_files'] for k in raw),'exact new timber raw pair and only three actual code UID records expected')
 need(split(old)==(old_source,old_import) and split(target)==(ts,ti) and old_import==ti and target==old|{k:v['after'] for k,v in changes.items()},'closed source/import ledger')
 for name,h in r['source_component_receipt_pins'].items():need(sha(W/name)==h,'source component or deterministic recipe pin '+name)
 for k,x in changes.items():
  src=W/x['from'];need(old.get(k)==x['before'] and sha(src)==x['after'] and src.stat().st_size==x['bytes'],'overlay bytes '+k)
  if k in raw:need(x['before'] is None and immutable(k) and src.stat().st_dev==base.stat().st_dev and src.stat().st_mode & 0o222 == 0 and x['after']==raw[k]['sha256'] and x['bytes']==raw[k]['bytes'] and raw[k]['source_dimensions']==[2048,2048] and raw[k]['license']=='CC0 1.0','only exact read-only original raw on same filesystem')
 need(scan(base)==old,'original current actual bytes changed')
 expected_uid=read(semantic/'actual-uid-path-map-files.json',r['exact_unchanged_uid_semantic_map_sha256'])
 need(uid_rows((base/'.godot/uid_cache.bin').read_bytes())==expected_uid and sha(base/'.godot/uid_cache.bin')==r['exact_base_uid_cache_sha256']==bi['actual_post_uid_cache_sha256'],'exact old semantic map and raw preimport cache')
 for k,v in r['unchanged_critical_source_pins'].items():need(old[k]==target[k]==v,'critical unchanged '+k)
 for k,v in r['exact_r218_raw_manifest'].items():need(old[k]==target[k]==v,'raw manifest exact '+k)
 need(all(x in (base/'export_presets.cfg').read_text() for x in ['candidate-layout-balanced-r218.json','art/native-r82-environment/*.bin','art/native-r82-environment/*.json','art/native-r80-paid-halls/*.bin','art/native-r80-paid-halls/SOURCE-MAPS.json','art/native-r80-paid-halls/SOURCE-CREDITS.md']) and old['export_presets.cfg']==target['export_presets.cfg'],'raw export include filter exact unchanged')
 for k,h in r['explicit_new_raw_export_files'].items():need(target[k]==h,'explicit new raw export file '+k)
 need(r['r291_exact_source_dispatch_block_retained'] and r['native_camera_mount_call_retained'],'exact retained native dispatch/camera source scope')
 for k,h in r['shader_export_exact_source_pins'].items():need(target[k]==h,'exact changed shader/export source pin '+k)
 need('const SHADER_SHA=\"'+target['frontier_r142_six_ground.gdshader']+'\"' in (base/'frontier_r142_six_materials.gd').read_text() and 'const SHADER_SHA=\"'+target['frontier_r338_beech_crown.gdshader']+'\"' in (base/'frontier_r338_six_beech_depth.gd').read_text(),'actual original cartway and retained beech binder exact shader locks')
 need(set(r['new_source_paths'])=={k for k,v in changes.items() if v['before'] is None} and set(r['new_source_sidecars'])=={k+'.uid' for k in r['new_source_paths'] if k.endswith(('.gd','.gdshader'))},'exact new source and expected UID set')
 need(len(ts)==r['expected_pre_import_source_count'] and len(target)==r['expected_pre_import_full_count'],'exact preimport counts with new source code and two original immutable raw binaries')
 for k,x in changes.items():need((k in raw and x['patch'] is None and x['patch_sha256'] is None and x['exact_forward_inverse']) or (k not in raw and sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse']),'exact source patch/raw pin '+k)
 if mode=='prepare':
  need(not dest.exists() and dest.parent.is_dir(),'destination exists or parent missing')
  need(base.stat().st_dev==dest.parent.stat().st_dev==D.stat().st_dev,'raw hardlinks on one filesystem')
  copies=sum((base/k).stat().st_size for k in old if not immutable(k))
  need(shutil.disk_usage(dest.parent).free>copies+sum(v['bytes'] for k,v in changes.items() if k not in raw)+97*1024*1024,'insufficient disk headroom')
  dest.mkdir();p.mkdir()
  links={};independents={}
  for k,h in old.items():
   src=base/k;dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if immutable(k):
    need(k not in changes,'changed immutable original cannot share');os.link(src,dst);links[k]=str(src)
   else:
    shutil.copy2(src,dst);need(not os.path.samefile(src,dst),'shared mutable inode');independents[k]=h
  for k,x in changes.items():
   src=W/x['from'];dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if k in raw:
    need(not dst.exists(),'new raw exists');os.link(src,dst);links[k]=str(src)
   else:atomic(dst,src,x['after'])
  need(scan(p)==target and scan(base)==old,'exact independent candidate or original changed')
  for k,src in links.items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'raw inode/pin '+k)
  need(all(not os.path.samefile(base/k,p/k) for k in independents),'mutable copied independently')
  dump(dest/'immutable-link-receipt.json',{'links':links,'independent_count':len(independents),'independent_bytes':copies,'shared_mutable_inode_count':0,'all_imports_independently_copied':True})
  for name,data in [('full',target),('source',ts),('import',ti)]:dump(dest/f'pre-import-{name}-files.json',data)
  (dest/'pre-import-uid-cache.bin').write_bytes((p/'.godot/uid_cache.bin').read_bytes());need(sha(dest/'pre-import-uid-cache.bin')==r['exact_base_uid_cache_sha256'],'actual untouched raw preimport cache preserved')
  dump(dest/'pre-import-uid-path-map-files.json',expected_uid);need(sha(dest/'pre-import-uid-path-map-files.json')==r['exact_unchanged_uid_semantic_map_sha256'],'actual preimport semantic cache map preserved')
  dump(dest/'source-receipt.json',{'schema':'vc-r354-integrated-private-source/1','candidate_overlay_receipt_sha256':R,'actual_materialization':True,'actual_import':False,'actual_native':False,'actual_raster':False,'public':False,'source_count':len(ts),'import_count':len(ti),'full_count':len(target),'source_files_sha256':sha(dest/'pre-import-source-files.json'),'import_files_sha256':sha(dest/'pre-import-import-files.json'),'full_files_sha256':sha(dest/'pre-import-full-files.json'),'immutable_link_receipt_sha256':sha(dest/'immutable-link-receipt.json')})
  print('R354_SOURCE_MATERIALIZED',sha(dest/'source-receipt.json'));return
 sr=read(dest/'source-receipt.json');need(sr['candidate_overlay_receipt_sha256']==R and sr['actual_materialization'] and not sr['actual_import'],'exact prepared source')
 for name,h in [('full',r['expected_pre_import_full_files_sha256']),('source',r['expected_source_files_sha256']),('import',r['expected_import_files_sha256'])]:read(dest/f'pre-import-{name}-files.json',h)
 links=read(dest/'immutable-link-receipt.json',sr['immutable_link_receipt_sha256'])
 checks=read(dest/'actual-preimport-check-receipt.json')
 need(checks['schema']=='vc-r354-distinct-exact-direct-check/1' and checks['candidate_overlay_receipt_sha256']==R and checks['actual_all_pass'] and checks['actual_source_sha256']==r['expected_source_files_sha256'] and set(checks['checks'])==set(r['required_direct_parser_checks']),'actual distinct direct parser check required')
 for rel,row in checks['checks'].items():
  need(row['exit']==0 and sha(dest/row['log'])==row['sha256'],'actual direct parser log '+rel)
 log=dest/'actual-import.log';status=dest/'actual-import.exit'
 need(status.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()) is None,'actual clean native import required')
 current=scan(p);ns,ni=split(current)
 need(all(ns.get(k)==h for k,h in ts.items()) and ni==ti,'changed source or imported cache')
 new={k:v for k,v in ns.items() if k not in ts}
 need(set(new)==set(r['new_source_sidecars']),'unexpected source sidecars '+str(sorted(new)))
 need(len(ns)==r['expected_source_count'] and len(ni)==r['expected_import_count'] and len(current)==r['expected_full_count'],'postimport exact source/import/full expected counts')
 need(sha(dest/'pre-import-uid-cache.bin')==r['exact_base_uid_cache_sha256'] and read(dest/'pre-import-uid-path-map-files.json',r['exact_unchanged_uid_semantic_map_sha256'])==expected_uid,'exact actual frozen pre-import UID bytes/map')
 pre_bytes=(dest/'pre-import-uid-cache.bin').read_bytes();post_bytes=(p/'.godot/uid_cache.bin').read_bytes();pre_uid=uid_rows(pre_bytes);post_uid=uid_rows(post_bytes)
 need(len(pre_uid)==1198 and pre_uid==expected_uid and {k:v for k,v in post_uid.items() if k in pre_uid}==pre_uid and set(post_uid)-set(pre_uid)==set(r['expected_new_uid_cache_paths']) and len(post_uid)==1198+len(r['expected_new_uid_cache_paths']),'exact unchanged 1198 UID path/id plus exact new registrations')
 uid_delta={k:post_uid[k] for k in set(post_uid)-set(pre_uid)}
 metadata={k:{'before':target[k],'after':current[k]} for k in target if current.get(k)!=target[k]}
 need(set(current)==set(target)|set(r['new_source_sidecars']) and set(metadata)<={'.godot/uid_cache.bin','.godot/editor/filesystem_cache10'},'only actual shader/helper UIDs and bounded editor metadata changes after clean import')
 need(sha(base/'.godot/uid_cache.bin')==r['exact_base_uid_cache_sha256'],'no mutation of original prior UID')
 (dest/'actual-uid-cache.bin').write_bytes(post_bytes)
 dump(dest/'actual-uid-path-map-files.json',post_uid)
 need(sha(dest/'actual-uid-cache.bin')==current['.godot/uid_cache.bin'] and read(dest/'actual-uid-path-map-files.json')==post_uid,'actual raw post-import UID and exact semantic map preserved')
 for k in new:
  need(k[:-4] in ts and re.fullmatch(r'uid://[a-z0-9]+\s*',(p/k).read_text()) is not None,'invalid actual UID '+k)
 for k in old:
  if not immutable(k) and (p/k).exists():need(not os.path.samefile(base/k,p/k),'shared mutable '+k)
 for k,src in links['links'].items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'linked original changed')
 need(scan(base)==old,'base changed during import')
 for name,data in [('full',current),('source',ns),('import',ni)]:dump(dest/f'actual-{name}-files.json',data)
 dump(dest/'actual-import-receipt.json',{'schema':'vc-r354-integrated-product-actual-semantic-uid-import/1','candidate_overlay_receipt_sha256':R,'source_receipt_sha256':sha(dest/'source-receipt.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'actual_import_exit_sha256':sha(status),'godot_version':'4.6.3.stable.official.7d41c59c4','source_count':len(ns),'import_count':len(ni),'full_count':len(current),'source_files_sha256':sha(dest/'actual-source-files.json'),'import_files_sha256':sha(dest/'actual-import-files.json'),'full_files_sha256':sha(dest/'actual-full-files.json'),'new_source_sidecars':new,'changed_imports':{},'actual_metadata_only_changes':metadata,'actual_uid_path_to_id_map_exact':True,'actual_uid_records':len(post_uid),'actual_uid_added':len(uid_delta),'actual_new_uid_cache_rows':uid_delta,'actual_uid_removed':0,'actual_uid_changed':0,'actual_uid_binary_exact':pre_bytes==post_bytes,'actual_uid_serialization_order_changed':list(pre_uid)!=[k for k in post_uid if k in pre_uid],'actual_prior_uid_cache_sha256':sha(dest/'pre-import-uid-cache.bin'),'actual_post_uid_cache_sha256':sha(dest/'actual-uid-cache.bin'),'actual_uid_semantic_map_sha256':sha(dest/'actual-uid-path-map-files.json'),'actual_direct_checks_receipt_sha256':sha(dest/'actual-preimport-check-receipt.json'),'no_import_rerun':True,'base_actual_import_receipt_sha256':r['base_actual_import_receipt_sha256'],'shared_mutable_inode_count':0,'actual_native':False,'actual_raster':False,'public':False})
 print('R354_ACTUAL_IMPORT_FROZEN',sha(dest/'actual-import-receipt.json'))
if __name__=='__main__':main()
