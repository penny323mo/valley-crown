#!/usr/bin/env python3
"""Source-only immutable closure. No release, no browser action, no save/user data."""
import hashlib,json,os,stat,sys,zipfile,shutil
from pathlib import Path,PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()
MSHA='52b1961eb33c6db2c9279b2eb99f4fb3bf64db163c7066c547da58c33f72d9a2'
PCK='b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'
COLD={'run':52038707558,'job':160902140656,'artifact':17947003068,'bytes':1089772,'sha256':'968ba5a3dffe3df83ad84531272fa2d60e53fa9b2cb9b5cd913864105cf1da9b','receipt_sha256':'9307b506ab574ecfb702f56072703b460b9d06a7b2b45d377bf2b60165361612','head':'cda7f1299a62339032040398dd3a0429fcc7994a'}
def filehash(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(n):
 q=PurePosixPath(n);return n==q.as_posix() and not q.is_absolute() and '..' not in q.parts and not any(x in n for x in ['\\',':','\x00']) and len(n)<300 and bool(q.name)
def manifest(b):
 assert H(b)==MSHA;m=json.loads(b);assert m['schema']=='vc-private-current-833-ridge-cold-gate-compiled-native-live-pending/1' and m['private'] and not m['public'] and not m['publish'] and m['file_count']==len(m['files'])==833 and m['payload_bytes']==160773617 and m['files']['index.pck']=={'bytes':57966004,'sha256':PCK};assert sum(x['bytes']for x in m['files'].values())==m['payload_bytes'] and all(safe(n) for n in m['files'])
 assert len({n.casefold()for n in m['files']})==len(m['files'])
 return m
def verify_cold(p):
 assert p.stat().st_size==COLD['bytes'] and filehash(p)==COLD['sha256']
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  pre='integrated-727-source-art-single-windows/'
  b=z.read(pre+'actual/receipt.json');assert H(b)==COLD['receipt_sha256'];r=json.loads(b);assert r['complete'] and not r['errors'] and not r['actualUnexpectedSafeHoldMarkers'] and r['manifest_sha256']==MSHA and r['pck_sha256']==PCK and r['actualCold']['actual_cold_continue'] and r['actualCold']['actual_cold_resume'] and r['actualCold']['actual_no_storage_rewrite'] and not r['actualCold']['actual_prior_live_warm_same_profile_claim'] and r['actualSeed']['actual_seed_profile_process_closed'] and r['actualSeed']['actual_same_disposable_profile_reopened'] and z.read(pre+'actual.exit').strip()==b'0'
  assert H(z.read(pre+'actual-native-cold-fixed-833/manifest.json'))==MSHA
def verify_package(p,m):
 assert p.is_dir() and not p.is_symlink()
 listed={x.relative_to(p).as_posix() for x in p.rglob('*') if x.is_file()}
 assert listed==set(m['files']);assert not any(x.is_symlink() for x in p.rglob('*'))
 for n,row in m['files'].items():
  f=p/n;assert f.is_file() and f.stat().st_size==row['bytes'] and filehash(f)==row['sha256'],n
def verify_inner(p,m,out=None):
 with zipfile.ZipFile(p) as z:
  rows=z.infolist();assert len(rows)==len(m['files']) and [x.filename for x in rows]==sorted(m['files'])
  assert z.testzip() is None
  for i in rows:
   n=i.filename;row=m['files'][n];assert safe(n) and not i.is_dir() and i.file_size==row['bytes'] and i.flag_bits&1==0 and i.compress_type==zipfile.ZIP_STORED and i.date_time==(1980,1,1,0,0,0) and stat.S_IFMT(i.external_attr>>16)==stat.S_IFREG
   with z.open(i) as f:
    h=hashlib.sha256();count=0
    if out is not None:
     target=out/n;target.parent.mkdir(parents=True,exist_ok=True)
     with target.open('xb') as g:
      while b:=f.read(1024*1024):h.update(b);count+=len(b);g.write(b)
    else:
     while b:=f.read(1024*1024):h.update(b);count+=len(b)
   assert count==row['bytes'] and h.hexdigest()==row['sha256'],n
def build(pkg,mf,cold,out):
 b=mf.read_bytes();m=manifest(b);verify_package(pkg,m);verify_cold(cold);assert not out.exists();out.mkdir(parents=True)
 arc=out/'package.zip'
 with zipfile.ZipFile(arc,'x',compression=zipfile.ZIP_STORED,allowZip64=False) as z:
  for n in sorted(m['files']):
   i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_STORED
   with (pkg/n).open('rb') as f,z.open(i,'w') as g:shutil.copyfileobj(f,g,1024*1024)
 verify_inner(arc,m)
 (out/'manifest.json').write_bytes(b)
 r={'schema':'vc-private-current-833-native-ridge-fixed-immutable-package-closure/1','private':True,'public':False,'publish':False,'actual_source_package_complete':True,'actual_no_browser_replay':True,'actual_seeded_cold_scoped_prior_only':COLD,'actual_fresh_paid_live_same_profile_pending':True,'actual_no_storage_or_user_data_in_archive':True,'manifest_sha256':MSHA,'pck_sha256':PCK,'file_count':833,'payload_bytes':m['payload_bytes'],'inner_zip':{'bytes':arc.stat().st_size,'sha256':filehash(arc)}}
 (out/'closure-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n',encoding='utf8',newline='\n')
 print(json.dumps(r,sort_keys=True))
def restore(outer,outer_sha,outer_bytes,expected_receipt_sha,out):
 assert outer.stat().st_size==int(outer_bytes) and filehash(outer)==outer_sha and not out.exists()
 with zipfile.ZipFile(outer) as z:
  assert z.testzip() is None and set(z.namelist())=={'package.zip','manifest.json','closure-receipt.json'} and len(z.namelist())==3
  mb=z.read('manifest.json');m=manifest(mb);rb=z.read('closure-receipt.json');assert H(rb)==expected_receipt_sha;r=json.loads(rb)
  assert r['schema']=='vc-private-current-833-native-ridge-fixed-immutable-package-closure/1' and r['private'] and not r['public'] and not r['publish'] and r['actual_source_package_complete'] and r['actual_no_browser_replay'] and r['actual_no_storage_or_user_data_in_archive'] and r['actual_seeded_cold_scoped_prior_only']==COLD and r['manifest_sha256']==MSHA and r['pck_sha256']==PCK and r['file_count']==833 and r['payload_bytes']==160773617
  out.mkdir(parents=True)
  a=out/'package.zip'
  with z.open('package.zip') as f,a.open('xb') as g:shutil.copyfileobj(f,g,1024*1024)
  assert a.stat().st_size==r['inner_zip']['bytes'] and filehash(a)==r['inner_zip']['sha256'];p=out/'package';p.mkdir()
  verify_inner(a,m,p);verify_package(p,m)
  (out/'manifest.json').write_bytes(mb);(out/'closure-receipt.json').write_bytes(rb)
  print('Exact immutable private 833 closure verified; no live/public claim',MSHA)
if __name__=='__main__':
 if sys.argv[1]=='build':build(*map(Path,sys.argv[2:]))
 elif sys.argv[1]=='restore':restore(Path(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5],Path(sys.argv[6]))
 else:raise SystemExit('expected build or restore')
