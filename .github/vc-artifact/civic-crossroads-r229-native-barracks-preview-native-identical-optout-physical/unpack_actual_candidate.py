from pathlib import Path
import hashlib,io,json,zipfile,sys
outer,audit,pin,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{"bytes":len(b),"sha256":H(b)}
p=json.loads(pin.read_bytes());a=json.loads(audit.read_bytes());assert H(audit.read_bytes())==p['independentActualAuditSha256']
assert a['actual_independent_candidate_byte_proof_pass'] and a['actual_native_headless_admission_pending'] and not a['actual_official_or_release_admitted'] and a['source_commit']==p['sourceCommit'] and a['source_tree']==p['sourceTree'] and a['entry_count']==p['entryCount']==1753 and a['uid_count']==p['uidCount']==845 and not a['publish'] and not a['release_ready'] and p['actualPrivatePreAdmissionExportCandidateOnly'] and not p['actualPrivateOfficialReferenceOnly'] and not p['publish']
assert row(outer.read_bytes())==a['outer']
with zipfile.ZipFile(outer) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 meta=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
 assert H(meta)==a['official_audit_sha256'] and row(inner)==a['inner'] and H(z.read('pack-audit.json'))==a['pack_audit_sha256'] and H(z.read('cache-application.json'))==a['cache_application_sha256']
 m=json.loads(meta);assert m['files']==a['files'] and m['pack']==a['pack'] and m['source_commit']==a['source_commit'] and m['source_tree']==a['source_tree']
 with zipfile.ZipFile(io.BytesIO(inner)) as zz:
  assert zz.testzip() is None and set(zz.namelist())==set(a['files']) and len(zz.namelist())==len(a['files'])==60
  for f in zz.namelist():
   assert not Path(f).is_absolute() and '..' not in Path(f).parts
   b=zz.read(f);assert row(b)==a['files'][f],f
   if f=='index.pck':assert row(b)==a['pack']=={'bytes':p['pckBytes'],'sha256':p['pckSha256']};out.write_bytes(b)
assert out.is_file()
