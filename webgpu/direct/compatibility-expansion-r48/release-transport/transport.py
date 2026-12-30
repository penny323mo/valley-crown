#!/usr/bin/env python3
"""Future local-only exact 4P Pages ZIP seal/restore. Never contacts GitHub.
Run on an explicitly approved staged site only, not a source/private package.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,re,stat,zipfile
ROOT="https://penny323mo.github.io/valley-crown/"
LIMIT=1_000_000_000
RECEIPT="release-receipt.json"
HEX64=re.compile(r"[0-9a-f]{64}")
HEX40=re.compile(r"[0-9a-f]{40}")
def need(q,m):
 if not q:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":sha(b)}
def path_ok(n):
 return (isinstance(n,str) and n and not any(c in n for c in ('\\','?', '#',':','%','\0')) and
         PurePosixPath(n).as_posix()==n and not n.startswith('/') and
         all(c not in ('','.','..') for c in n.split('/')))
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def strict_json(raw):
 def pairs(seq):
  d={}
  for k,v in seq:need(k not in d,'duplicate JSON key '+k);d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs)
def expected_rows(raw,args):
 need(sha(raw)==args.receipt_sha and len(raw)<2_000_000,'receipt exact digest')
 d=strict_json(raw)
 need(d.get('schema')=='valley-crown-pages-playtest-stage/3' and d.get('host')==ROOT and d.get('scope')=='4P Timber / WebGL2 compatibility only','wrong stage scope')
 need(d.get('staging_only') is True and d.get('target_public_access') is True and d.get('public_access') is None and d.get('live_access_verified') is False and d.get('commercial_release') is False,'wrong staged-only authority')
 need(d.get('source_commit')==args.source_commit and d.get('source_manifest_sha256')==args.manifest_sha and d.get('prior_live_receipt_sha256')==args.prior_sha and d.get('save_namespace')=='vc-three-v1','wrong source/prior/save identity')
 c=d.get('prior_url_closure',{})
 need(c.get('missing_prior_paths')==[] and c.get('changed_immutable_prior_paths')==[] and type(c.get('prior_path_count')) is int and c['prior_path_count']>0,'no prior closure proof')
 rows=d.get('staged_files');need(isinstance(rows,dict) and RECEIPT not in rows,'invalid stage rows')
 for n,r in rows.items():
  need(path_ok(n) and isinstance(r,dict) and set(r)=={'bytes','sha256'} and type(r['bytes']) is int and 0<=r['bytes']<LIMIT and isinstance(r['sha256'],str) and HEX64.fullmatch(r['sha256']),'unsafe row '+str(n))
  need(not any(s in n for s in ('frontier-six-','frontier-parallel-','parallel-pilot-','parallel-art-stage-')),'private pilot path denied')
 necessary={'index.html','play/index.html','latest.json','manifest.webmanifest','.nojekyll','apple-touch-icon.png','favicon.png'}
 need(necessary<=set(rows),'missing root closure')
 ptr=d.get('latest_pointer',{});r=ptr.get('release')
 need(isinstance(r,str) and re.fullmatch(r'r[1-9][0-9]*',r) and ptr.get('entry')=='play/compatibility-expansion-'+r+'.html' and ptr.get('source_manifest_sha256')==args.manifest_sha and d.get('entry')==ROOT+ptr['entry'],'wrong latest pointer')
 need(rows.get(ptr['entry'],{}).get('sha256')==ptr.get('entry_sha256'),'wrong latest entry SHA')
 need(d.get('staged_file_count_excluding_receipt')==len(rows) and d.get('staged_payload_bytes_excluding_receipt')==sum(v['bytes'] for v in rows.values())<LIMIT,'receipt aggregate mismatch')
 rows=rows.copy();rows[RECEIPT]=rec(raw)
 need(sum(r['bytes'] for r in rows.values())<LIMIT,'site too large')
 return rows,ptr
def read_pointer(p,ptr):
 need(strict_json(p.read_bytes())==ptr,'latest.json differs from receipt')
def stream_copy(src,dst,expected):
 h=hashlib.sha256();n=0
 while b:=src.read(1024*1024):
  n+=len(b);need(n<=expected['bytes'],'payload exceeds receipt')
  h.update(b);dst.write(b)
 need({'bytes':n,'sha256':h.hexdigest()}==expected,'payload bytes mismatch')
def no_unsafe_fs(root):
 need(root.is_dir() and not root.is_symlink(),'expected ordinary stage directory')
 for p in root.rglob('*'):
  need(not p.is_symlink() and (p.is_dir() or p.is_file()),'nonregular stage entry '+str(p))
def zip_size(rows):
 return sum(r['bytes']+76+2*len(n.encode('utf8')) for n,r in rows.items())+22
def seal(args):
 s=args.site.resolve();out=args.archive.resolve()
 need(not out.exists() and not out.is_relative_to(s),'fresh output outside site required')
 no_unsafe_fs(s)
 raw=(s/RECEIPT).read_bytes();rows,ptr=expected_rows(raw,args);read_pointer(s/'latest.json',ptr)
 need(set(rows)=={p.relative_to(s).as_posix() for p in s.rglob('*') if p.is_file()},'site closure mismatch')
 need(zip_size(rows)<LIMIT,'ZIP exceeds conservative bound')
 # No generated source/archive directory extra rows; no compression and no ZIP64.
 with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_STORED,allowZip64=False) as z:
  for n,r in sorted(rows.items()):
   p=s/n;need(p.stat().st_size==r['bytes'],'site size mismatch '+n)
   info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.create_system=3
   info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_STORED;info.file_size=r['bytes']
   with p.open('rb') as src,z.open(info,'w') as dst:stream_copy(src,dst,r)
 need(out.stat().st_size==zip_size(rows),'noncanonical ZIP overhead')
 print(json.dumps({'scope':'local sealed stage only, not upload or publish','archive':str(out),**digest(out),'receipt_sha256':args.receipt_sha,'files':len(rows),'payload_bytes':sum(r['bytes'] for r in rows.values())},sort_keys=True))
def restore(args):
 out=args.site.resolve();zpath=args.archive.resolve()
 need(not out.exists() and not zpath.is_relative_to(out) and not out.is_relative_to(zpath),'fresh restore directory')
 need(zpath.is_file() and not zpath.is_symlink() and digest(zpath)=={'bytes':args.archive_bytes,'sha256':args.archive_sha},'archive SHA/length mismatch')
 with zipfile.ZipFile(zpath,'r') as z:
  infos=z.infolist();names=[i.filename for i in infos]
  need(not z.comment and len(names)==len(set(names)) and RECEIPT in names,'duplicate ZIP entry or no receipt')
  for i in infos:
   need(path_ok(i.filename) and not i.is_dir() and i.create_system==3 and stat.S_IFMT(i.external_attr>>16)==stat.S_IFREG and i.compress_type==zipfile.ZIP_STORED and not i.extra and not i.comment and i.date_time==(1980,1,1,0,0,0),'unsafe/noncanonical ZIP member '+i.filename)
  ri=z.getinfo(RECEIPT);need(ri.file_size<2_000_000,'oversize receipt')
  rows,ptr=expected_rows(z.read(ri),args)
  need(set(names)==set(rows) and names==sorted(names) and zpath.stat().st_size==zip_size(rows),'ZIP path closure/order/size mismatch')
  need(all(i.file_size==rows[i.filename]['bytes'] and i.compress_size==i.file_size for i in infos),'ZIP member size mismatch')
  out.mkdir(parents=True)
  for i in infos:
   r=rows[i.filename];p=out/i.filename;p.parent.mkdir(parents=True,exist_ok=True)
   with z.open(i,'r') as src,p.open('xb') as dst:stream_copy(src,dst,r)
  read_pointer(out/'latest.json',ptr)
 need(set(rows)=={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()},'restored closure mismatch')
 print(json.dumps({'scope':'local restore verified; not live deployment','receipt_sha256':args.receipt_sha,'archive_sha256':args.archive_sha,'files':len(rows),'payload_bytes':sum(r['bytes'] for r in rows.values())},sort_keys=True))
def cli():
 p=argparse.ArgumentParser();ss=p.add_subparsers(dest='op',required=True)
 for op in ('seal','restore'):
  a=ss.add_parser(op);a.add_argument('site',type=Path);a.add_argument('archive',type=Path)
  for flag in ('receipt-sha','manifest-sha','source-commit','prior-sha'):a.add_argument('--'+flag,required=True)
  if op=='restore':a.add_argument('--archive-sha',required=True);a.add_argument('--archive-bytes',required=True,type=int)
 x=p.parse_args()
 need(all(HEX64.fullmatch(v) for v in (x.receipt_sha,x.manifest_sha,x.prior_sha)) and HEX40.fullmatch(x.source_commit),'exact SHA pins required')
 if x.op=='restore':need(HEX64.fullmatch(x.archive_sha) and 0<x.archive_bytes<LIMIT,'exact archive pin required')
 {'seal':seal,'restore':restore}[x.op](x)
if __name__=='__main__':cli()
