#!/usr/bin/env python3
"""Finalizes actual qualified public-mode bytes into a deterministic standalone Pages release ZIP.
No network, no GitHub writes. Requires independent actual browser proof on exact final preflight package.
"""
from pathlib import Path
import json,hashlib,sys,zipfile,re
P,M,Actual,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};C=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
mb=M.read_bytes();m=json.loads(mb);ab=Actual.read_bytes();a=json.loads(ab)
assert m['schema']=='vc-content-addressed-public-route-files-preflight/1' and not m['public_mode_qualified'] and m['public_deployment_pending']
assert a['schema']=='vc-actual-independent-public-mode-preflight-browser-scope/1' and a['actual_preflight_route_manifest_sha256']==H(mb) and a['route_map_sha256']==m['route_map_sha256'] and a['actual_native_pck_sha256']==m['native_pck_sha256']
for k in ('actual_signed_webgpu','actual_private_public_mode_browser_pass','actual_no_product_injection','actual_exact_all_route_files','actual_real_title_new','actual_same_profile_physical_close_reopen_continue_resume','actual_legacy_slots_unchanged','actual_core_raw_playability','actual_no_unexpected_safe_hold'):
 assert a[k] is True,k
assert not a['public_deployment_claim'] and not a['actual_physical_iphone']
assert a['actual_qualified_scope'] and re.fullmatch('[0-9a-f]{64}',a['actual_independent_receipt_sha256']) and re.fullmatch('[0-9a-f]{40}',a['source_commit']) and re.fullmatch('[0-9a-f]{40}',a['source_tree'])
rows=m['files'];assert len(rows)==m['file_count'] and [x['path']for x in rows]==sorted(set(x['path']for x in rows))
assert H(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii'))==m['route_map_sha256']
assert {x.relative_to(P).as_posix():R(x.read_bytes())for x in P.rglob('*')if x.is_file()}=={x['path']:{'bytes':x['bytes'],'sha256':x['sha256']}for x in rows}
assert m['bytes']==sum(x['bytes']for x in rows)<995_000_000
out=Out;out.mkdir();route=m['route_map_sha256'];archive=out/('webgpu-'+route+'.zip')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for x in rows:
  n=x['path'];assert n=='.nojekyll' or re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/-]*',n)
  assert Path(n).as_posix()==n and not any(p in ('.','..','.git','.github','browser-profile','user-data','disposable-slots','node_modules')for p in Path(n).parts)
  assert not n.lower().endswith(('.log','.transport.json','.cjs','.py','.yml','.yaml','.env','.pem','.key'))
  b=(P/n).read_bytes();info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;info.create_system=3;z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and z.namelist()==[x['path']for x in rows] and all(R(z.read(x['path']))=={k:x[k]for k in ('bytes','sha256')}for x in rows)
final=dict(m);final.update(schema='vc-content-addressed-public-route-files/1',public_mode_qualified=True)
fb=C(final);(out/'public-route-manifest.json').write_bytes(fb)
ad={'schema':'vc-actual-independent-public-mode-admission/1','actual_private_public_mode_browser_pass':True,'actual_webgpu':True,'public_deployment_pending':True,'no_product_injection':True,'source_commit':a['source_commit'],'source_tree':a['source_tree'],'release_manifest_sha256':H(fb),'namespace':'vc-three-v1','legacy_slots_unchanged':True,'actual_qualified_scope':a['actual_qualified_scope'],'actual_independent_receipt_sha256':a['actual_independent_receipt_sha256'],'actual_public_mode_preflight_audit_sha256':H(ab),'native_pck_sha256':m['native_pck_sha256']}
(out/'actual-admission.json').write_bytes(C(ad))
print(json.dumps({'private_materialization_only':True,'route_map_sha256':route,'archive':R(archive.read_bytes()),'actual_admission_sha256':H(C(ad)),'release_manifest_sha256':H(fb),'asset_name':archive.name,'public_release_pending':True}))
