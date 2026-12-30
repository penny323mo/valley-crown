#!/usr/bin/env python3
"""Detached small byte-fixtures, no real game staging or network."""
import argparse,contextlib,hashlib,io,json,tempfile,zipfile
from pathlib import Path
from types import SimpleNamespace as NS
from transport import seal,restore,rec,digest,expected_rows,RECEIPT,ROOT
p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
checks=[]
def yes(label,fn):
 with contextlib.redirect_stdout(io.StringIO()):r=fn()
 checks.append({'name':label,'pass':True});return r
def no(label,fn,match):
 try:
  with contextlib.redirect_stdout(io.StringIO()):fn()
 except ValueError as e:assert match in str(e),(label,e)
 else:raise AssertionError(label+' unexpectedly admitted')
 checks.append({'name':label,'pass':True,'denied':match})
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);site=d/'site';site.mkdir()
 commit='1'*40;manifest='2'*64;prior='3'*64
 rows={'index.html':b'launcher root','play/index.html':b'launcher play','manifest.webmanifest':b'{}','apple-touch-icon.png':b'icon1','favicon.png':b'icon2','.nojekyll':b'','play/compatibility-expansion-r46.html':b'exact entry','play/assets/樹葉.bin':b'detached unicode fixture'}
 ptr={'schema':'valley-crown-latest/1','release':'r46','entry':'play/compatibility-expansion-r46.html','source_manifest_sha256':manifest,'entry_sha256':rec(rows['play/compatibility-expansion-r46.html'])['sha256']}
 rows['latest.json']=json.dumps(ptr).encode()
 r={'schema':'valley-crown-pages-playtest-stage/3','host':ROOT,'scope':'4P Timber / WebGL2 compatibility only','staging_only':True,'target_public_access':True,'public_access':None,'live_access_verified':False,'commercial_release':False,'source_commit':commit,'source_manifest_sha256':manifest,'prior_live_receipt_sha256':prior,'save_namespace':'vc-three-v1','prior_url_closure':{'missing_prior_paths':[],'changed_immutable_prior_paths':[],'prior_path_count':5},'latest_pointer':ptr,'entry':ROOT+ptr['entry'],'staged_files':{n:rec(b) for n,b in rows.items()},'staged_file_count_excluding_receipt':len(rows),'staged_payload_bytes_excluding_receipt':sum(map(len,rows.values()))}
 raw=json.dumps(r,sort_keys=True).encode();rows[RECEIPT]=raw
 for n,b in rows.items():q=site/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 opts=dict(receipt_sha=rec(raw)['sha256'],manifest_sha=manifest,source_commit=commit,prior_sha=prior)
 archive=d/'a.zip';yes('exact fixture ZIP sealed deterministically, no source edits',lambda:seal(NS(site=site,archive=archive,**opts)))
 a2=d/'b.zip';yes('second fixture seal identical bytes',lambda:seal(NS(site=site,archive=a2,**opts)));assert digest(archive)==digest(a2)
 z=digest(archive);ropts=dict(archive_sha=z['sha256'],archive_bytes=z['bytes'],**opts)
 out=d/'restored';yes('exact archive path/byte restore',lambda:restore(NS(site=out,archive=archive,**ropts)))
 assert {p.relative_to(out).as_posix():p.read_bytes() for p in out.rglob('*') if p.is_file()}==rows
 no('wrong archive SHA refuses before extraction',lambda:restore(NS(site=d/'bad',archive=archive,**dict(ropts,archive_sha='9'*64))),'SHA/length mismatch')
 no('refuses overwriting existing staged destination',lambda:restore(NS(site=out,archive=archive,**ropts)),'fresh restore directory')
 no('wrong source manifest pin rejects',lambda:expected_rows(raw,NS(**dict(opts,manifest_sha='9'*64))),'source/prior/save identity')
 no('wrong receipt SHA rejects',lambda:expected_rows(raw,NS(**dict(opts,receipt_sha='9'*64))),'receipt exact digest')
 changed=json.loads(raw);changed['staged_files']['play/frontier-six-r46-parallel-pilot.html']=rec(b'x');b=json.dumps(changed).encode()
 no('private six pilot path rejects even when repinned',lambda:expected_rows(b,NS(**dict(opts,receipt_sha=rec(b)['sha256']))),'private pilot path denied')
 changed=json.loads(raw);changed['prior_url_closure']['missing_prior_paths']=['some/old'];b=json.dumps(changed).encode()
 no('missing prior path denies release',lambda:expected_rows(b,NS(**dict(opts,receipt_sha=rec(b)['sha256']))),'no prior closure proof')
 changed=json.loads(raw);changed['staged_files']['../outside']=rec(b'x');b=json.dumps(changed).encode()
 no('bad path in repinned receipt rejects',lambda:expected_rows(b,NS(**dict(opts,receipt_sha=rec(b)['sha256']))),'unsafe row')
 (site/'unexpected.txt').write_text('x')
 no('extra site file denies seal',lambda:seal(NS(site=site,archive=d/'extra.zip',**opts)),'site closure mismatch')
 (site/'unexpected.txt').unlink()
 (site/'play/index.html').write_bytes(b'X'*len(rows['play/index.html']))
 no('same-size altered payload denies seal',lambda:seal(NS(site=site,archive=d/'tampered.zip',**opts)),'payload bytes mismatch')
 # malicious ZIP extra row is rejected even when external archive digest repinned.
 malicious=d/'malicious.zip';malicious.write_bytes(archive.read_bytes())
 with zipfile.ZipFile(malicious,'a') as zf:zf.writestr('../outside','x')
 zr=digest(malicious)
 no('traversal archive row rejects despite correct external archive pin',lambda:restore(NS(site=d/'mal',archive=malicious,**dict(ropts,archive_sha=zr['sha256'],archive_bytes=zr['bytes']))),'unsafe/noncanonical ZIP member')
a.out.write_text(json.dumps({'scope':'detached tiny ZIP/receipt fixtures only, no real site staging or transfer','checks':checks,'pass_count':len(checks)},indent=2,sort_keys=True)+'\n')
print('PASS',len(checks))
