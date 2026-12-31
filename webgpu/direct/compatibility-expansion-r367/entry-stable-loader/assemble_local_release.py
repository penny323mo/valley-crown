#!/usr/bin/env python3
"""Explicitly isolated private staging only. No network/publish/live pointer.
verify-source is read-only; future materialize/build require exact external
source receipt pin and separately authorized local staging. Never a full PCK copy.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,shutil,sys,tempfile,importlib.util
import prepare as p
D=p.D;W=p.W
METHOD_SHA='57d71f7c542cd12239f1e18a6490e35177e2492f3ec703cc67b2161dcb8885ce'
PARENT_METHOD_SHA='1b581b2f9747db637505d01d57c1320b75ac074c04e27c7f40fc34634039f58c'
def need(v,m):p.need(v,m)
def safe(n):
 q=PurePosixPath(n)
 need(isinstance(n,str) and not q.is_absolute() and all(x not in ('','.','..') for x in n.split('/')) and '\\' not in n,'safe relative path')
 return q
def method(path,sha,name):
 need(p.sha(path)==sha,'exact independent plan recipe '+name)
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.dont_write_bytecode=True;spec.loader.exec_module(m);return m
def source(pin):
 receipt=D/'receipt.json'
 need(isinstance(pin,str) and len(pin)==64 and p.sha(receipt)==pin,'explicit exact frozen source receipt')
 r=p.get(receipt);need(r['schema']=='vc-r367-entry-stable-loader-source-only/1' and not r['actual_public'] and not r['actual_materialized_chunks'] and not r['actual_network'],'source only')
 for n,v in r['files'].items():
  q=D/safe(n);need(q.is_file() and not q.is_symlink() and p.row(q)==v,'exact candidate source '+n)
 s,om,c=p.inputs()
 independent=method(p.PLAN/'derive_entry_stable.py',METHOD_SHA,'entry_stable_method')
 prior=method(W/'vc-r366-r361-chunk-cache-source-prep/derive.py',PARENT_METHOD_SHA,'anchor_parent')
 q=prior.load_prior_method()
 pack=p.CUR/om['pack']['path']
 exact,metadata=independent.entry_plan(q,pack,p.CUR_PACK)
 need(exact==p.get(D/'chunk-plan.json')==c and metadata['fixed_offset_split_count']==0,'independently recomputed exact whole and segmented pack')
 manifest_path=D/'candidate/native-only-manifest.json'
 manifest=p.get(manifest_path);latest=p.get(D/'latest-selector.candidate.json');required=p.get(D/'candidate/release-files-required.json')
 need(p.sha(manifest_path)==r['candidate_manifest_sha256']==latest['manifest_sha256'] and manifest['pack_chunks']==c and manifest['pack']['sha256']==p.CUR_PACK and latest['release_path']=='releases/'+latest['manifest_sha256']+'/' and latest['entry']==s['entry'] and latest['manifest_bytes']==manifest_path.stat().st_size and latest['manifest_bytes']<=131072,'exact immutable release selector')
 files={s['entry']:D/'candidate'/s['entry'],'native-only-manifest.json':manifest_path,'passive-host-source.json':D/'candidate/passive-host-source.json','runtime/native-only-boot.mjs':D/'candidate/runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs':D/'candidate/runtime/r83-startup-admission.mjs'}
 for n,v in required.items():
  f=p.CUR/safe(n);need(p.row(f)==v,'exact retained private staged asset '+n);files[n]=f
 need(set(files)==set(s['files'])-{om['pack']['path']} and not any(n.endswith('.pck') for n in files),'only full PCK replaced, no duplicate write')
 need(files[om['stem']+'.js']==p.CUR/(om['stem']+'.js'),'actual current exclusive adopted engine retained')
 return r,latest,c,files,pack
def isolated(root):
 root=root.absolute()
 need(root.is_relative_to(W) and root.parent==W and root.name.startswith('vc-r367-private-stage-') and root.resolve()==root and root.is_dir() and not root.is_symlink(),'explicit isolated existing local workspace destination')
 need(not(root/'latest.json').exists(),'no live pointer')
 return root
def chunk_tree(root,c):
 store=root/'packs/sha256'
 need(store.is_dir() and store.resolve()==store and not(root/'packs').is_symlink() and not store.is_symlink(),'exact isolated chunk store')
 for x in c['chunks']:
  f=root/safe(x['path']);need(not f.is_symlink() and f.is_file() and p.row(f)=={'bytes':x['bytes'],'sha256':x['sha256']},'exact verified chunk '+x['path'])
def materialize(root,pin):
 r,latest,c,files,pack=source(pin);root=isolated(root)
 store=root/'packs/sha256';need(not(root/'packs').is_symlink() and not store.is_symlink(),'no symlink chunk root')
 store.mkdir(parents=True,exist_ok=True);need(store.resolve()==store,'exact private hash-addressed store')
 new={}
 for x in c['chunks']:
  dst=root/safe(x['path']);need(not dst.is_symlink(),'no chunk symlink')
  if dst.exists():need(p.row(dst)=={'bytes':x['bytes'],'sha256':x['sha256']},'immutable existing chunk')
  else:new[x['sha256']]=x['bytes']
 need(shutil.disk_usage(root).free>=sum(new.values())+64*1024**2,'fresh isolated disk guard')
 with pack.open('rb') as src:
  for x in c['chunks']:
   dst=root/safe(x['path'])
   if dst.exists():continue
   src.seek(x['offset']);fd,tmp=tempfile.mkstemp(dir=store,prefix='.verified-');rem=x['bytes'];dig=hashlib.sha256()
   try:
    with os.fdopen(fd,'wb') as f:
     while rem:
      b=src.read(min(rem,1024**2));need(bool(b),'actual complete source extent');f.write(b);dig.update(b);rem-=len(b)
    need(dig.hexdigest()==x['sha256'],'actual source hash before local link')
    os.link(tmp,dst);need(p.row(dst)=={'bytes':x['bytes'],'sha256':x['sha256']},'actual local verified chunk')
   finally:Path(tmp).unlink(missing_ok=True)
 chunk_tree(root,c)
 print(json.dumps({'schema':'vc-r367-local-chunks-only/1','actual_local_chunks_verified':len(c['chunks']),'actual_local_new_chunk_bytes':sum(new.values()),'actual_full_pck_written':False,'actual_public':False,'actual_live_pointer':False}))
def verify_tree_inputs(root,pin,latest,c,files):
 release=root/safe(latest['release_path'].rstrip('/'))
 need(release.resolve()==release and release.is_dir(),'exact isolated release root')
 actual={x.relative_to(release).as_posix() for x in release.rglob('*') if x.is_file()}
 need(actual==set(files),'complete exact release files')
 for n,q in files.items():
  dst=release/safe(n);need(not dst.is_symlink() and p.row(dst)==p.row(q),'exact local release file '+n)
 chunk_tree(root,c)
 need(not(root/'latest.json').exists(),'no live pointer')
 for n in ['latest-index.html','latest.mjs']:
  need(not(root/n).is_symlink() and p.row(root/n)==p.row(D/'candidate'/n),'exact inactive selector file '+n)
 need(p.row(root/'latest-selector.READY-NOT-LIVE.json')==p.row(D/'latest-selector.candidate.json'),'exact inactive pointer only')
 return {'schema':'vc-r367-local-entry-stable-release-only/1','source_receipt_sha256':pin,'actual_local_release_tree_verified':True,'actual_chunk_count':len(c['chunks']),'actual_release_file_count':len(files),'actual_private_browser':False,'actual_public':False,'actual_live_pointer_created':False,'actual_full_pck_written':False,'pack_sha256':c['whole_sha256'],'manifest_sha256':latest['manifest_sha256']}
def verify_tree(root,pin):
 r,latest,c,files,pack=source(pin);return verify_tree_inputs(isolated(root),pin,latest,c,files)
def build(root,pin):
 r,latest,c,files,pack=source(pin);root=isolated(root)
 release=root/safe(latest['release_path'].rstrip('/'))
 need(release.parent.resolve()==release.parent and not release.parent.is_symlink(),'no symlink release parent')
 need(not release.exists() and not(root/'latest-selector.READY-NOT-LIVE.json').exists() and not(root/'latest.mjs').exists() and not(root/'latest-index.html').exists(),'fresh inactive staging only')
 chunk_tree(root,c)
 cost=sum(v.stat().st_size for v in files.values() if v.stat().st_dev!=root.stat().st_dev)
 need(shutil.disk_usage(root).free>=cost+64*1024**2,'fresh isolated copy headroom')
 release.mkdir(parents=True)
 for n,q in files.items():
  dst=release/safe(n);dst.parent.mkdir(parents=True,exist_ok=True)
  if q.stat().st_dev==root.stat().st_dev:os.link(q,dst)
  else:shutil.copy2(q,dst)
  need(p.row(dst)==p.row(q),'exact staged file')
 for n in ['latest-index.html','latest.mjs']:shutil.copy2(D/'candidate'/n,root/n)
 shutil.copy2(D/'latest-selector.candidate.json',root/'latest-selector.READY-NOT-LIVE.json')
 result=verify_tree_inputs(root,pin,latest,c,files)
 report=root/'private-local-build-receipt.json';need(not report.exists(),'fresh local report')
 report.write_bytes(p.bjson(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='cmd',required=True)
 q=sub.add_parser('verify-source');q.add_argument('receipt')
 for n in ['materialize','build','verify-tree']:
  q=sub.add_parser(n);q.add_argument('receipt');q.add_argument('root',type=Path)
 v=a.parse_args()
 if v.cmd=='verify-source':
  r,latest,c,files,pack=source(v.receipt);print(json.dumps({'exact_source_and_current_pack_reverified':True,'actual_required_release_files':len(files),'actual_no_chunks_written':True,'actual_full_pck_written':False,'actual_chunk_count':len(c['chunks']),'current_manifest':latest['manifest_sha256']}))
 elif v.cmd=='materialize':materialize(v.root,v.receipt)
 elif v.cmd=='build':build(v.root,v.receipt)
 else:print(json.dumps(verify_tree(v.root,v.receipt),sort_keys=True))
