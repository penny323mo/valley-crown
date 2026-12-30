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
 fd,tmp=tempfile.mkstemp(prefix='.r229-',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as inp:shutil.copyfileobj(inp,out)
  need(sha(Path(tmp))==h,'atomic bytes '+str(src));os.replace(tmp,dest)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def main():
 need(len(sys.argv)==4 and sys.argv[1] in {'prepare','post-import'},'usage: materialize.py prepare|post-import <independent candidate root> <exact overlay receipt SHA>')
 mode=sys.argv[1];dest=Path(sys.argv[2]).resolve();R=sys.argv[3]
 r=read(D/'source-receipt.json',R);base=Path(r['base']);p=dest/'project'
 need(dest.is_relative_to(W) and dest!=W and not dest.is_relative_to(base.parent) and not base.is_relative_to(dest),'independent scratch destination only')
 bi=read(base.parent/'actual-import-receipt.json',r['base_actual_import_receipt_sha256'])
 need(sha(base.parent/'source-receipt.json')==r['base_source_receipt_sha256'] and bi['source_receipt_sha256']==r['base_source_receipt_sha256'],'actual R196 source receipt pin')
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
  if k in raw:need(x['before'] is None and immutable(k),'only new original raw')
 need(scan(base)==old,'original current actual bytes changed')
 if mode=='prepare':
  need(not dest.exists() and dest.parent.is_dir(),'destination exists or parent missing')
  need(base.stat().st_dev==dest.parent.stat().st_dev==D.stat().st_dev,'raw hardlinks on one filesystem')
  copies=sum((base/k).stat().st_size for k in old if not immutable(k))
  need(shutil.disk_usage(dest.parent).free>copies+sum(v['bytes'] for k,v in changes.items() if k not in raw)+64*1024*1024,'insufficient disk headroom')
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
  dump(dest/'source-receipt.json',{'schema':'vc-r229-integrated-private-source/1','candidate_overlay_receipt_sha256':R,'actual_materialization':True,'actual_import':False,'actual_native':False,'actual_raster':False,'public':False,'source_count':len(ts),'import_count':len(ti),'full_count':len(target),'source_files_sha256':sha(dest/'pre-import-source-files.json'),'import_files_sha256':sha(dest/'pre-import-import-files.json'),'full_files_sha256':sha(dest/'pre-import-full-files.json'),'immutable_link_receipt_sha256':sha(dest/'immutable-link-receipt.json')})
  print('R229_SOURCE_MATERIALIZED',sha(dest/'source-receipt.json'));return
 sr=read(dest/'source-receipt.json');need(sr['candidate_overlay_receipt_sha256']==R and sr['actual_materialization'] and not sr['actual_import'],'exact prepared source')
 for name,h in [('full',r['expected_pre_import_full_files_sha256']),('source',r['expected_source_files_sha256']),('import',r['expected_import_files_sha256'])]:read(dest/f'pre-import-{name}-files.json',h)
 links=read(dest/'immutable-link-receipt.json',sr['immutable_link_receipt_sha256'])
 log=dest/'actual-import.log';status=dest/'actual-import.exit'
 need(status.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()) is None,'actual clean native import required')
 current=scan(p);ns,ni=split(current)
 need(all(ns.get(k)==h for k,h in ts.items()) and all(ni.get(k)==h for k,h in ti.items()),'changed existing source or import')
 new={k:v for k,v in ns.items() if k not in ts}
 new_import={k:v for k,v in ni.items() if k not in ti}
 need(set(new)==set(r['predicted_new_source_sidecars']),'unexpected new source sidecars '+str(sorted(new)))
 need(set(new_import)==set(r['predicted_new_import_cache']),'unexpected actual new import cache '+str(sorted(new_import)))
 need(len(ns)==r['predicted_postimport_source_count'] and len(ni)==r['predicted_postimport_import_count'],'actual closure counts')
 from PIL import Image
 uids={}
 for k in new:
  if k.endswith('.uid'):
   need(re.fullmatch(r'uid://[a-z0-9]+\s*',(p/k).read_text()) is not None and k[:-4] in ts,'actual new script/shader UID invalid '+k)
   u=(p/k).read_text().strip();need(u not in uids.values(),'duplicate actual UID '+k);uids[k]=u;continue
  if not k.endswith('.import'):continue
  t=(p/k).read_text();src=k[:-7]
  u=re.search(r'(?m)^uid="(uid://[a-z0-9]+)"$',t)
  need(u is not None and u.group(1) not in uids.values(),'missing/duplicate actual UID '+k)
  uids[k]=u.group(1)
  pref='.godot/imported/'+Path(src).name+'-'+hashlib.md5(('res://'+src).encode()).hexdigest()
  ext='.scn' if src.endswith('.glb') else '.ctex'
  typ='PackedScene' if src.endswith('.glb') else 'CompressedTexture2D'
  need('type="'+typ+'"' in t and 'source_file="res://'+src+'"' in t and 'path="res://'+pref+ext+'"' in t,'bad actual importer remap '+k)
  md=(p/(pref+'.md5')).read_text()
  need('source_md5="'+hashlib.md5((p/src).read_bytes()).hexdigest()+'"' in md and 'dest_md5="'+hashlib.md5((p/(pref+ext)).read_bytes()).hexdigest()+'"' in md,'actual source/dest md5 mismatch '+k)
 need(len(uids)==7,'actual three new script/shader and four import UID count')
 for row in r['source_texture_rows']:
  k=row['anticipated_extracted_path'];im=Image.open(p/k).convert(row['decoded_mode'])
  need(sha(p/k)==row['encoded_sha256'] and list(im.size)==row['decoded_dimensions'] and hashlib.sha256(im.tobytes()).hexdigest()==row['decoded_pixel_sha256'],'actual horse extracted original image bytes/pixels mismatch '+k)
 for k in old:
  if not immutable(k) and (p/k).exists():need(not os.path.samefile(base/k,p/k),'shared mutable '+k)
 for k,src in links['links'].items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'linked original changed')
 need(scan(base)==old,'base changed during import')
 for name,data in [('full',current),('source',ns),('import',ni)]:dump(dest/f'actual-{name}-files.json',data)
 dump(dest/'actual-import-receipt.json',{'schema':'vc-r229-integrated-product-actual-import/1','candidate_overlay_receipt_sha256':R,'source_receipt_sha256':sha(dest/'source-receipt.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'actual_import_exit_sha256':sha(status),'godot_version':'4.6.3.stable.official.7d41c59c4','source_count':len(ns),'import_count':len(ni),'full_count':len(current),'source_files_sha256':sha(dest/'actual-source-files.json'),'import_files_sha256':sha(dest/'actual-import-files.json'),'full_files_sha256':sha(dest/'actual-full-files.json'),'new_source_sidecars':new,'new_import_cache':new_import,'changed_imports':{},'actual_import_uid_records':uids,'actual_extracted_pixels_verified':True,'shared_mutable_inode_count':0,'actual_native':False,'actual_raster':False,'public':False})
 print('R229_ACTUAL_IMPORT_FROZEN',sha(dest/'actual-import-receipt.json'))
if __name__=='__main__':main()
