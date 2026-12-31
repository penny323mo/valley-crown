#!/usr/bin/env python3
"""Conditional independent R366 materialization and postimport exact receipt.
No engine invocation here. Fresh sealed compose receipt and caller-known seal hash required."""
from pathlib import Path
import hashlib,json,os,re,shutil,struct,sys,tempfile
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r361-integrated-private-source';P=B/'project'
C=W/'vc-r366-integrated-product-prep'
DEST=W/'vc-r366-integrated-private-source'
BASE_PINS={
 'actual-import-receipt.json':'176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1',
 'source-receipt.json':'ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d',
 'actual-full-files.json':'ba2b55c40b31f6eee1f372300c05f3efbabfb4674f92b724f70b71c398f2eb50',
 'actual-source-files.json':'d7396a67514c9530ca0c560c6ba33e731ca0e62c2ddf52961c8ebbc20d01acc2',
 'actual-import-files.json':'d98e491c274cb36d5252573116f5f383751832594845eb97d543038d19bbdffb',
 'actual-uid-cache.bin':'7a1a6294dcb2a80948f0f8937d126332e7e49d72adecce186b59fdec9b518588',
 'actual-uid-path-map-files.json':'847b9a2f96e034deea957bc44f20bbc1618e02fbef661af8627342f24ebf7174'}
def need(v,why):
 if not v:raise ValueError('R366 HOLD '+why)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h is not None:need(p.is_file() and sha(p)==h,'exact pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def scan(p):
 need(p.is_dir(),'exact project missing')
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
 fd,tmp=tempfile.mkstemp(prefix='.r366-',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as inp:shutil.copyfileobj(inp,out)
  need(sha(Path(tmp))==h,'atomic overlay bytes '+str(src));os.replace(tmp,dest)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def uid_rows(data):
 need(len(data)>=4,'UID framing');n=struct.unpack_from('<I',data)[0];need(n==1201,'exact 1201 UID rows')
 at=4;out={};used=set()
 for _ in range(n):
  need(at+12<=len(data),'UID record header');uid,size=struct.unpack_from('<QI',data,at);at+=12
  need(0<size<=8192 and at+size<=len(data),'UID record extent')
  path=data[at:at+size].decode('utf-8','strict');at+=size
  need(path.startswith('res://') and path not in out and uid not in used,'unique UID path and id');out[path]=uid;used.add(uid)
 need(at==len(data),'UID trailing bytes');return out
def base_ledgers():
 for n,h in BASE_PINS.items():need((B/n).is_file() and sha(B/n)==h,'actual R361 '+n)
 bi=read(B/'actual-import-receipt.json')
 need(bi['actual_import_exit']==0 and bi['godot_version']=='4.6.3.stable.official.7d41c59c4' and bi['actual_uid_records']==1201 and bi['actual_uid_binary_exact'] and bi['actual_uid_path_to_id_map_exact'] and not bi['actual_uid_serialization_order_changed'] and bi['actual_uid_added']==bi['actual_uid_removed']==bi['actual_uid_changed']==0 and not bi['changed_imports'] and not bi['new_source_sidecars'] and bi['no_import_rerun'] and bi['shared_mutable_inode_count']==0,'actual R361 successful independent official import')
 need(bi['source_receipt_sha256']==BASE_PINS['source-receipt.json'] and bi['full_files_sha256']==BASE_PINS['actual-full-files.json'] and bi['source_files_sha256']==BASE_PINS['actual-source-files.json'] and bi['import_files_sha256']==BASE_PINS['actual-import-files.json'] and bi['actual_post_uid_cache_sha256']==BASE_PINS['actual-uid-cache.bin'] and bi['actual_uid_semantic_map_sha256']==BASE_PINS['actual-uid-path-map-files.json'],'actual R361 receipt links')
 old=read(B/'actual-full-files.json');ts=read(B/'actual-source-files.json');ti=read(B/'actual-import-files.json')
 need(split(old)==(ts,ti) and (len(old),len(ts),len(ti))==(3569,2667,810),'exact R361 count and ledger partitions')
 uidmap=read(B/'actual-uid-path-map-files.json')
 need(uid_rows((B/'actual-uid-cache.bin').read_bytes())==uidmap and sha(P/'.godot/uid_cache.bin')==BASE_PINS['actual-uid-cache.bin'],'exact actual base UID raw/map')
 return old,ts,ti,uidmap

def composed(receipt_sha):
 old,old_source,old_import,uidmap=base_ledgers()
 r=read(C/'source-receipt.json',receipt_sha)
 need(r['schema']=='vc-r366-reviewed-source-only-compose/1' and r['source_only'] and not any(r[k] for k in ['actual_import','actual_export','actual_runtime','actual_raster','public','new_source_paths','new_uid_paths','new_imports','new_raw_paths']) and r['all_lanes_existing_exact_base'] and r['exact_reverse_patch_per_path'],'sealed existing-code-only R366 source receipt')
 need(r['base_actual_import_receipt_sha256']==BASE_PINS['actual-import-receipt.json'] and r['base_source_receipt_sha256']==BASE_PINS['source-receipt.json'] and r['base_full_files_sha256']==BASE_PINS['actual-full-files.json'] and r['base_source_files_sha256']==BASE_PINS['actual-source-files.json'] and r['base_import_files_sha256']==BASE_PINS['actual-import-files.json'],'compose actual R361 parent')
 need(sha(C/'compose.py')==r['compose_sha256'] and sha(C/'lanes.json')==r['config_sha256'],'exact compose and lane config')
 changes=r['changed_source'];need(changes,'nonempty reviewed changed paths')
 for lane in r['lanes']:
  path=(W/lane['receipt']).resolve();need(path.is_relative_to(W) and path.is_file() and sha(path)==lane['sha256'],'exact reviewed lane '+lane['lane'])
 target=read(C/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256']);ts=read(C/'expected-source-files.json',r['expected_source_files_sha256']);ti=read(C/'expected-import-files.json',r['expected_import_files_sha256'])
 need(split(target)==(ts,ti) and ti==old_import and set(target)==set(old) and set(ts)==set(old_source) and (len(target),len(ts),len(ti))==(3569,2667,810) and (r['expected_full_count'],r['expected_source_count'],r['expected_import_count'])==(3569,2667,810),'unchanged exact source/import path count')
 need(target==old|{k:x['after'] for k,x in changes.items()},'closed source ledger exact changed set')
 for k,x in changes.items():
  src=(W/x['from']).resolve();patch=(W/x['patch']).resolve()
  need(k in old_source and Path(k).suffix in {'.gd','.gdshader'} and not immutable(k) and old[k]==x['before'] and x['after']!=x['before'] and sha(P/k)==x['before'],'exact prior current code '+k)
  need(src.is_relative_to(C/'candidate') and patch.is_relative_to(C/'candidate') and sha(src)==x['after'] and src.stat().st_size==x['bytes'] and sha(patch)==x['patch_sha256'] and x['exact_forward_inverse'],'exact changed bytes and reversible compose patch '+k)
 return r,old,target,ts,ti,uidmap

def sealed(seal_sha):
 seal=read(D/'seal.json',seal_sha)
 need(seal['schema']=='vc-r366-conditional-next-import-seal/1' and seal['source_only'] and not seal['actual_materialization'] and not seal['actual_import'],'exact conditional seal only')
 need(seal['base_pins']==BASE_PINS and seal['materialize_sha256']==sha(D/'materialize.py') and seal['runner_sha256']==sha(D/'run_exact_parser_import.py') and seal['seal_recipe_sha256']==sha(D/'seal.py'),'exact sealed recipes')
 r,old,target,ts,ti,uidmap=composed(seal['compose_receipt_sha256'])
 need(seal['source_files_sha256']==r['expected_source_files_sha256'] and seal['full_files_sha256']==r['expected_pre_import_full_files_sha256'] and seal['import_files_sha256']==r['expected_import_files_sha256'],'seal exact ledger links')
 need(set(seal['required_direct_parser_checks'])>={k for k in r['changed_source'] if k.endswith('.gd')} and all(k in ts and k.endswith('.gd') for k in seal['required_direct_parser_checks']),'all changed code direct parser entry set')
 return seal,r,old,target,ts,ti,uidmap

def main():
 need(len(sys.argv)==3 and sys.argv[1] in {'prepare','post-import'},'usage materialize.py prepare|post-import <exact seal SHA>')
 mode=sys.argv[1];S=sys.argv[2];s,r,old,target,ts,ti,uidmap=sealed(S);p=DEST/'project';R=s['compose_receipt_sha256']
 if mode=='prepare':
  need(not DEST.exists() and DEST.parent.is_dir() and P.stat().st_dev==DEST.parent.stat().st_dev,'fresh independent candidate on same cloud filesystem')
  need(scan(P)==old,'entire actual base bytes exact')
  copies=sum((P/k).stat().st_size for k in old if not immutable(k))
  minimum=copies+sum(x['bytes'] for x in r['changed_source'].values())+97*1024*1024
  need(shutil.disk_usage(DEST.parent).free>minimum,f'insufficient workspace guard: need > {minimum:,} bytes fresh; no clone started')
  DEST.mkdir();p.mkdir()
  links={};independents={}
  for k,h in old.items():
   src=P/k;dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if immutable(k):
    need(k not in r['changed_source'],'original mutable overlay prohibited');os.link(src,dst);links[k]=str(src)
   else:
    shutil.copy2(src,dst);need(not os.path.samefile(src,dst),'shared mutable inode');independents[k]=h
  for k,x in r['changed_source'].items():atomic(p/k,W/x['from'],x['after'])
  need(scan(p)==target and scan(P)==old,'entire exact independent candidate and base')
  need(all(os.path.samefile(src,p/k) and sha(p/k)==target[k] for k,src in links.items()),'linked immutable originals exact')
  need(all(not os.path.samefile(P/k,p/k) for k in independents),'zero shared mutable inodes')
  dump(DEST/'immutable-link-receipt.json',{'links':links,'independent_count':len(independents),'independent_bytes':copies,'fresh_guard_minimum_bytes':minimum,'shared_mutable_inode_count':0,'all_imports_independently_copied':True})
  for name,data in [('full',target),('source',ts),('import',ti)]:dump(DEST/f'pre-import-{name}-files.json',data)
  (DEST/'pre-import-uid-cache.bin').write_bytes((p/'.godot/uid_cache.bin').read_bytes())
  dump(DEST/'pre-import-uid-path-map-files.json',uidmap)
  need(sha(DEST/'pre-import-uid-cache.bin')==BASE_PINS['actual-uid-cache.bin'] and sha(DEST/'pre-import-uid-path-map-files.json')==BASE_PINS['actual-uid-path-map-files.json'],'preimport untouched UID cache bytes and map preserved')
  dump(DEST/'source-receipt.json',{'schema':'vc-r366-integrated-private-source/1','candidate_overlay_receipt_sha256':R,'conditional_import_seal_sha256':S,'actual_materialization':True,'actual_import':False,'actual_native':False,'actual_raster':False,'public':False,'source_count':len(ts),'import_count':len(ti),'full_count':len(target),'source_files_sha256':sha(DEST/'pre-import-source-files.json'),'import_files_sha256':sha(DEST/'pre-import-import-files.json'),'full_files_sha256':sha(DEST/'pre-import-full-files.json'),'immutable_link_receipt_sha256':sha(DEST/'immutable-link-receipt.json')})
  print('R366_SOURCE_MATERIALIZED',sha(DEST/'source-receipt.json'));return
 need(not (DEST/'actual-import-receipt.json').exists(),'post-import actual receipt already exists')
 sr=read(DEST/'source-receipt.json')
 need(sr['schema']=='vc-r366-integrated-private-source/1' and sr['candidate_overlay_receipt_sha256']==R and sr['conditional_import_seal_sha256']==S and sr['actual_materialization'] and not sr['actual_import'],'exact materialization receipt')
 for name,h in [('full',r['expected_pre_import_full_files_sha256']),('source',r['expected_source_files_sha256']),('import',r['expected_import_files_sha256'])]:read(DEST/f'pre-import-{name}-files.json',h)
 links=read(DEST/'immutable-link-receipt.json',sr['immutable_link_receipt_sha256'])
 checks=read(DEST/'actual-preimport-check-receipt.json')
 need(checks['schema']=='vc-r366-distinct-exact-direct-check/1' and checks['candidate_overlay_receipt_sha256']==R and checks['conditional_import_seal_sha256']==S and checks['actual_all_pass'] and checks['actual_source_sha256']==r['expected_source_files_sha256'] and set(checks['checks'])==set(s['required_direct_parser_checks']),'all distinct actual direct parser checks')
 for rel,row in checks['checks'].items():
  need(row['exit']==0 and row['actual_error_free'] and sha(DEST/row['log'])==row['sha256'],'actual successful direct parser log '+rel)
 log=DEST/'actual-import.log';status=DEST/'actual-import.exit'
 need(status.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()) is None,'actual clean native import')
 current=scan(p);ns,ni=split(current)
 need(ns==ts and ni==ti and set(current)==set(target),'no new sidecars, no changed imports or source after actual clean import')
 pre_bytes=(DEST/'pre-import-uid-cache.bin').read_bytes();post_bytes=(p/'.godot/uid_cache.bin').read_bytes()
 need(pre_bytes==post_bytes and sha(DEST/'pre-import-uid-cache.bin')==BASE_PINS['actual-uid-cache.bin'] and uid_rows(pre_bytes)==uid_rows(post_bytes)==uidmap and read(DEST/'pre-import-uid-path-map-files.json',BASE_PINS['actual-uid-path-map-files.json'])==uidmap,'exact same 1201 UID cache bytes, ordered semantic map, zero additions/changes')
 metadata={k:{'before':target[k],'after':current[k]} for k in target if current[k]!=target[k]}
 need(set(metadata)<={'.godot/editor/filesystem_cache10'},'only bounded editor metadata allowed')
 need(all(not os.path.samefile(P/k,p/k) for k in old if not immutable(k)) and all(os.path.samefile(src,p/k) and sha(p/k)==target[k] for k,src in links['links'].items()),'no shared mutable inode, exact linked originals')
 need(scan(P)==old,'base changed during import')
 (DEST/'actual-uid-cache.bin').write_bytes(post_bytes);dump(DEST/'actual-uid-path-map-files.json',uidmap)
 need(sha(DEST/'actual-uid-cache.bin')==BASE_PINS['actual-uid-cache.bin'] and sha(DEST/'actual-uid-path-map-files.json')==BASE_PINS['actual-uid-path-map-files.json'],'actual exact UID files')
 for name,data in [('full',current),('source',ns),('import',ni)]:dump(DEST/f'actual-{name}-files.json',data)
 dump(DEST/'actual-import-receipt.json',{'schema':'vc-r366-integrated-product-actual-semantic-uid-import/1','candidate_overlay_receipt_sha256':R,'conditional_import_seal_sha256':S,'source_receipt_sha256':sha(DEST/'source-receipt.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'actual_import_exit_sha256':sha(status),'godot_version':'4.6.3.stable.official.7d41c59c4','source_count':len(ns),'import_count':len(ni),'full_count':len(current),'source_files_sha256':sha(DEST/'actual-source-files.json'),'import_files_sha256':sha(DEST/'actual-import-files.json'),'full_files_sha256':sha(DEST/'actual-full-files.json'),'new_source_sidecars':{},'changed_imports':{},'actual_metadata_only_changes':metadata,'actual_uid_path_to_id_map_exact':True,'actual_uid_records':1201,'actual_uid_added':0,'actual_new_uid_cache_rows':{},'actual_uid_removed':0,'actual_uid_changed':0,'actual_uid_binary_exact':True,'actual_uid_serialization_order_changed':False,'actual_prior_uid_cache_sha256':BASE_PINS['actual-uid-cache.bin'],'actual_post_uid_cache_sha256':sha(DEST/'actual-uid-cache.bin'),'actual_uid_semantic_map_sha256':sha(DEST/'actual-uid-path-map-files.json'),'actual_direct_checks_receipt_sha256':sha(DEST/'actual-preimport-check-receipt.json'),'no_import_rerun':True,'base_actual_import_receipt_sha256':BASE_PINS['actual-import-receipt.json'],'shared_mutable_inode_count':0,'actual_native':False,'actual_raster':False,'public':False})
 print('R366_ACTUAL_IMPORT_FROZEN',sha(DEST/'actual-import-receipt.json'))
if __name__=='__main__':main()
