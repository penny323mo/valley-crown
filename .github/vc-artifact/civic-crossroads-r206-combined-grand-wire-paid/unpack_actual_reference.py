from pathlib import Path
import hashlib,io,json,zipfile,sys
assert len(sys.argv)==5
outer,audit,pin,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
p=json.loads(pin.read_bytes());a=json.loads(audit.read_bytes());assert p['actualNativeGrandSlotWireVerified'] and p['actualNativeGrandSlotOptOutParityVerified'] and p['actualNativeGrandSlotAuditSha256']=='25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91' and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady'] and H(audit.read_bytes())==p['independentActualAuditSha256'];assert a['actual_independent_artifact_pass'] and a['source_commit']==p['sourceCommit'] and a['source_tree']==p['sourceTree'] and a['entry_count']==p['entryCount'] and a['uid_count']==p['uidCount'] and a['pack']['sha256']==p['pckSha256'] and a['pack']['bytes']==p['pckBytes'] and not a['publish'] and not a['release_ready']
assert row(outer.read_bytes())==a['outer']
assert not out.exists();out.mkdir(parents=True);site=out/'site';site.mkdir()
with zipfile.ZipFile(outer) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 meta=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
 assert H(meta)==a['official_audit_sha256'] and row(inner)==a['inner']
 assert H(z.read('pack-audit.json'))==a['pack_audit_sha256'] and H(z.read('cache-application.json'))==a['cache_application_sha256']
 m=json.loads(meta);assert m['files']==a['files'] and m['pack']==a['pack'] and m['source_commit']==a['source_commit'] and m['source_tree']==a['source_tree']
 with zipfile.ZipFile(io.BytesIO(inner)) as zz:
  assert zz.testzip() is None and set(zz.namelist())==set(a['files']) and len(zz.namelist())==len(a['files'])==p['fileCount']
  for f in zz.namelist():
   p=Path(f);assert not p.is_absolute() and '..' not in p.parts
   b=zz.read(f);assert row(b)==a['files'][f],f
   dst=site/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 (out/'reference-audit.json').write_bytes(meta)
