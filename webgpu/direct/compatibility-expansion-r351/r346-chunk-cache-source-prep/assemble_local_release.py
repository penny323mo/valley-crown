#!/usr/bin/env python3
"""Explicit private local release assembly ONLY. No network, no publishing or changing a real latest pointer.
Use verify-source by default; build later only with the exact approved source receipt and a fresh isolated workspace directory containing verified chunks.
"""
import argparse,hashlib,json,os,shutil,sys
from pathlib import Path,PurePosixPath
import plan as p
D=Path(__file__).resolve().parent;W=D.parent;RECEIPT_SHA='53c783649a356dd676e07fffbb38aea42c0743044d1964c5f1fa0bb71aef89fc'
def need(v,m):p.need(v,m)
def safe(path):
 q=PurePosixPath(path);need(not q.is_absolute() and all(x not in ('','.','..') for x in path.split('/')) and '\\' not in path,'safe relative path');return q
def source(pin):
 receipt=D/'receipt.json';need(pin==RECEIPT_SHA==p.sha(receipt),'exact explicit frozen source receipt');r=p.get(receipt);need(not r['actual_public'] and not r['actual_materialized_chunks'],'source only')
 for n,v in r['files'].items():q=D/safe(n);need(q.is_file() and not q.is_symlink() and p.row(q)==v,'exact candidate source '+n)
 old,m,pack=p.inputs();c=p.get(D/'chunk-plan.json');need(c==p.anchored(pack,p.CUR_PACK),'independent whole pack and segment proof')
 manifest_path=D/'candidate/native-only-manifest.json';manifest=p.get(manifest_path);latest=p.get(D/'latest-selector.candidate.json');required=p.get(D/'candidate/release-files-required.json');need(p.sha(manifest_path)==r['candidate_manifest_sha256']==latest['manifest_sha256'] and manifest['pack_chunks']==c and manifest['pack']['sha256']==p.CUR_PACK and latest['release_path']=='releases/'+latest['manifest_sha256']+'/' and latest['entry']==old['entry'],'exact immutable release route')
 files={old['entry']:D/'candidate'/old['entry'],'native-only-manifest.json':manifest_path,'passive-host-source.json':D/'candidate/passive-host-source.json','runtime/native-only-boot.mjs':D/'candidate/runtime/native-only-boot.mjs','runtime/r83-startup-admission.mjs':D/'candidate/runtime/r83-startup-admission.mjs'}
 for n,v in required.items():q=p.CUR/safe(n);need(p.row(q)==v,'exact retained private staged asset '+n);files[n]=q
 need(set(files)==set(old['files'])-{m['pack']['path']},'only full PCK replaced by chunks; all other exact paths retained');need(files[m['stem']+'.js']==p.CUR/(m['stem']+'.js'),'actual current adopted engine identity')
 return r,latest,c,files
def verify_tree(root,pin):
 r,latest,c,files=source(pin);release=root/latest['release_path'];need(release.resolve()==release and release.is_dir(),'exact local release root')
 actual={x.relative_to(release).as_posix() for x in release.rglob('*') if x.is_file()};need(actual==set(files),'complete release tree neither extra nor missing file')
 for n,q in files.items():dst=release/safe(n);need(not dst.is_symlink() and p.row(dst)==p.row(q),'exact final local release file '+n)
 for x in c['chunks']:q=root/safe(x['path']);need(not q.is_symlink() and p.row(q)=={'bytes':x['bytes'],'sha256':x['sha256']},'exact local chunk '+x['path'])
 need(not (root/'latest.json').exists(),'never create or modify live pointer');return {'schema':'vc-r346-local-release-only/1','source_receipt_sha256':pin,'actual_local_release_tree_verified':True,'actual_chunk_count':len(c['chunks']),'actual_release_file_count':len(files),'actual_private_browser':False,'actual_public':False,'actual_live_pointer_created':False,'pack_sha256':c['whole_sha256'],'manifest_sha256':latest['manifest_sha256']}
def build(root,pin):
 r,latest,c,files=source(pin);root=root.absolute();need(root.is_relative_to(W) and root.parent==W and root.name.startswith('vc-r346-') and root.resolve()==root and root.is_dir() and not root.is_symlink(),'explicit isolated local workspace destination')
 need(not(root/'latest.json').exists(),'no live pointer');release=root/latest['release_path'];need(not release.exists() and not (root/'latest-selector.READY-NOT-LIVE.json').exists(),'fresh release directory and inactive pointer only')
 # Materialized chunks are independently verified before any release files written.
 for x in c['chunks']:q=root/safe(x['path']);need(not q.is_symlink() and p.row(q)=={'bytes':x['bytes'],'sha256':x['sha256']},'must materialize approved chunks first')
 cost=sum(v.stat().st_size for v in files.values() if v.stat().st_dev!=root.stat().st_dev);need(shutil.disk_usage(root).free>=cost+64*1024**2,'actual local cross-filesystem copy headroom')
 release.mkdir(parents=True)
 for n,q in files.items():
  dst=release/safe(n);dst.parent.mkdir(parents=True,exist_ok=True)
  if q.stat().st_dev==root.stat().st_dev:os.link(q,dst)
  else:shutil.copy2(q,dst)
  need(p.row(dst)==p.row(q),'exact release materialization')
 for n in ['latest-index.html','latest.mjs']:
  need(not(root/n).exists(),'fresh local selector candidate');shutil.copy2(D/'candidate'/n,root/n)
 shutil.copy2(D/'latest-selector.candidate.json',root/'latest-selector.READY-NOT-LIVE.json');result=verify_tree(root,pin);p.put(root/'private-local-build-receipt.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest='command',required=True);v=s.add_parser('verify-source');v.add_argument('receipt');
 for name in ['build','verify-tree']:
  v=s.add_parser(name);v.add_argument('receipt');v.add_argument('root',type=Path)
 x=a.parse_args()
 if x.command=='verify-source':r,latest,c,files=source(x.receipt);print(json.dumps({'exact_source_and_current_pack_reverified':True,'candidate_small_source_files':len(r['files']),'actual_required_release_files':len(files),'actual_no_chunks_written':True,'current_manifest':latest['manifest_sha256']},sort_keys=True))
 elif x.command=='build':build(x.root,x.receipt)
 else:print(json.dumps(verify_tree(x.root.absolute(),x.receipt),sort_keys=True))
