#!/usr/bin/env python3
"""Recipe only. No Godot execution; independent actual import by root."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,tempfile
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
 fd,tmp=tempfile.mkstemp(prefix='.r270-',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as inp:shutil.copyfileobj(inp,out)
  need(sha(Path(tmp))==h,'atomic bytes '+str(src));os.replace(tmp,dest)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def main():
 need(len(sys.argv)==4 and sys.argv[1] in {'prepare','post-import'},'usage: materialize.py prepare|post-import <independent candidate root> <exact overlay receipt SHA>')
 mode=sys.argv[1];dest=Path(sys.argv[2]).resolve();R=sys.argv[3]
 r=read(D/'source-receipt.json',R);need(R==sha(D/'source-receipt.json') and r['schema']=='vc-r270-integrated-guarded-native-horse-tack-source/1','exact R270 frozen source receipt');need(r['private_web_admitted']==[2,4] and r['optional_flags_default_off'] and len(r['ordinary_private_launch_flags'])==11,'private route and default quality guards');base=Path(r['base']);p=dest/'project'
 need(dest.is_relative_to(W) and dest!=W and not dest.is_relative_to(base.parent) and not base.is_relative_to(dest),'independent scratch destination only')
 bi=read(base.parent/'actual-import-receipt.json',r['base_actual_import_receipt_sha256'])
 need(sha(base.parent/'source-receipt.json')==r['base_source_receipt_sha256'] and bi['source_receipt_sha256']==r['base_source_receipt_sha256'],'actual R269 source receipt pin')
 old=read(base.parent/'actual-full-files.json',r['base_full_files_sha256'])
 old_source=read(base.parent/'actual-source-files.json',r['base_source_files_sha256'])
 old_import=read(base.parent/'actual-import-files.json',r['base_import_files_sha256'])
 target=read(D/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256'])
 ts=read(D/'expected-source-files.json',r['expected_source_files_sha256'])
 ti=read(D/'expected-import-files.json',r['expected_import_files_sha256'])
 changes=r['changed_source'];raw=r['new_immutable_raw']
 need(split(old)==(old_source,old_import) and split(target)==(ts,ti) and old_import==ti and target==old|{k:v['after'] for k,v in changes.items()},'closed source/import ledger')
 for name,h in r['source_component_receipt_pins'].items():read(W/name,h)
 for k,x in changes.items():
  src=W/x['from'];need(old.get(k)==x['before'] and sha(src)==x['after'] and src.stat().st_size==x['bytes'],'overlay bytes '+k)
  if k in raw:need(x['before'] is None and immutable(k) and src.stat().st_dev==base.stat().st_dev and x['after']==raw[k]['sha256'] and x['bytes']==raw[k]['bytes'],'only new exact original raw on same filesystem')
 need(scan(base)==old,'original current actual bytes changed')
 if mode=='prepare':
  need(not dest.exists() and dest.parent.is_dir(),'destination exists or parent missing')
  need(base.stat().st_dev==dest.parent.stat().st_dev==D.stat().st_dev,'raw hardlinks on one filesystem')
  copies=sum((base/k).stat().st_size for k in old if not immutable(k))
  need(shutil.disk_usage(dest.parent).free>copies+sum(v['bytes'] for k,v in changes.items() if k not in raw)+80*1024*1024,'insufficient disk headroom')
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
  dump(dest/'source-receipt.json',{'schema':'vc-r270-integrated-private-source/1','candidate_overlay_receipt_sha256':R,'actual_materialization':True,'actual_import':False,'actual_native':False,'actual_raster':False,'public':False,'source_count':len(ts),'import_count':len(ti),'full_count':len(target),'source_files_sha256':sha(dest/'pre-import-source-files.json'),'import_files_sha256':sha(dest/'pre-import-import-files.json'),'full_files_sha256':sha(dest/'pre-import-full-files.json'),'immutable_link_receipt_sha256':sha(dest/'immutable-link-receipt.json')})
  print('R270_SOURCE_MATERIALIZED',sha(dest/'source-receipt.json'));return
 sr=read(dest/'source-receipt.json');need(sr['candidate_overlay_receipt_sha256']==R and sr['actual_materialization'] and not sr['actual_import'],'exact prepared source')
 for name,h in [('full',r['expected_pre_import_full_files_sha256']),('source',r['expected_source_files_sha256']),('import',r['expected_import_files_sha256'])]:read(dest/f'pre-import-{name}-files.json',h)
 links=read(dest/'immutable-link-receipt.json',sr['immutable_link_receipt_sha256'])
 checks=read(dest/'actual-preimport-check-receipt.json')
 need(checks['schema']=='vc-r270-distinct-exact-direct-check/1' and checks['candidate_overlay_receipt_sha256']==R and checks['actual_all_pass'] and checks['actual_source_sha256']==r['expected_source_files_sha256'] and set(checks['checks'])=={'frontier_r219_native_horse_detail.gd','frontier_r259_native_tack_pbr.gd','frontier_r51_spacing_view.gd','frontier_r121_native_match_router.gd'},'actual distinct direct parser check required')
 for rel,row in checks['checks'].items():
  need(row['exit']==0 and sha(dest/row['log'])==row['sha256'],'actual direct parser log '+rel)
 log=dest/'actual-import.log';status=dest/'actual-import.exit'
 need(status.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()) is None,'actual clean native import required')
 current=scan(p);ns,ni=split(current)
 need(all(ns.get(k)==h for k,h in ts.items()) and all(ni.get(k)==h for k,h in ti.items()),'changed prior source or imported cache')
 new={k:v for k,v in ns.items() if k not in ts}
 new_imports={k:v for k,v in ni.items() if k not in ti}
 need(set(new)==set(r['actual_expected_new_source_sidecars']),'unexpected source sidecars '+str(sorted(new)))
 need(set(new_imports)==set(r['actual_expected_new_import_paths']),'unexpected new derived imports '+str(sorted(new_imports)))
 need(len(ns)==r['expected_postimport_source_count'] and len(ni)==r['expected_postimport_import_count'],'postimport source/import expected counts')
 for k in new:
  if k.endswith('.uid'):need(k[:-4] in ts and re.fullmatch(r'uid://[a-z0-9]+\s*',(p/k).read_text()) is not None,'invalid actual UID '+k)
 der=next(iter(raw));side=(p/(der+'.import')).read_text()
 scn=next(k for k in new_imports if k.endswith('.scn'));md5=next(k for k in new_imports if k.endswith('.md5'))
 need(der.endswith('.glb') and der+'.import' in new and '[remap]' in side and '[deps]' in side,'actual compact scene import sidecar')
 need('importer="scene"' in side and 'type="PackedScene"' in side and re.search(r'(?m)^uid="uid://[a-z0-9]+"$',side) is not None,'actual scene import resource type')
 need('path="res://'+scn+'"' in side and 'source_file="res://'+der+'"' in side and 'dest_files=["res://'+scn+'"]' in side,'exact imported dependency path')
 m=(p/md5).read_text()
 need('source_md5="'+hashlib.md5((p/der).read_bytes()).hexdigest()+'"' in m,'actual raw source MD5')
 need('dest_md5="'+hashlib.md5((p/scn).read_bytes()).hexdigest()+'"' in m and (p/scn).stat().st_size>0,'actual scene resource MD5')
 # Old coat import files and donor source identities remain exact; runtime object
 # identity still needs its own qualifying test and is not established here.
 for k in old:
  if not immutable(k) and (p/k).exists():need(not os.path.samefile(base/k,p/k),'shared mutable '+k)
 for k,src in links['links'].items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'linked original changed')
 need(scan(base)==old,'base changed during import')
 for name,data in [('full',current),('source',ns),('import',ni)]:dump(dest/f'actual-{name}-files.json',data)
 dump(dest/'actual-import-receipt.json',{'schema':'vc-r270-integrated-product-actual-import/1','candidate_overlay_receipt_sha256':R,'source_receipt_sha256':sha(dest/'source-receipt.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'actual_import_exit_sha256':sha(status),'godot_version':'4.6.3.stable.official.7d41c59c4','source_count':len(ns),'import_count':len(ni),'full_count':len(current),'source_files_sha256':sha(dest/'actual-source-files.json'),'import_files_sha256':sha(dest/'actual-import-files.json'),'full_files_sha256':sha(dest/'actual-full-files.json'),'new_source_sidecars':new,'new_derived_imports':new_imports,'changed_imports':{},'actual_compact_glb_import_resource_check':True,'actual_native_coat_and_provider_object_identity_verified':False,'shared_mutable_inode_count':0,'actual_native':False,'actual_raster':False,'public':False})
 print('R270_ACTUAL_IMPORT_FROZEN',sha(dest/'actual-import-receipt.json'))
if __name__=='__main__':main()
