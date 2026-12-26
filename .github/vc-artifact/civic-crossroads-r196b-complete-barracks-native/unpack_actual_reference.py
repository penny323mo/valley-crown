from pathlib import Path
import hashlib,io,json,zipfile,sys
assert len(sys.argv)==4
outer,audit,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
a=json.loads(audit.read_bytes());assert a['actual_independent_artifact_pass'] and a['source_commit']=='d4dcc3c14ba90c815af107ec609257bd6d757786' and a['source_tree']=='2e055eaece0fe541ead99efa2b7e6c0d843010ca' and a['entry_count']==1743 and a['uid_count']==840 and not a['publish'] and not a['release_ready']
assert row(outer.read_bytes())==a['outer']
assert not out.exists();out.mkdir(parents=True);site=out/'site';site.mkdir()
with zipfile.ZipFile(outer) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 meta=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
 assert H(meta)==a['official_audit_sha256'] and row(inner)==a['inner']
 assert H(z.read('pack-audit.json'))==a['pack_audit_sha256'] and H(z.read('cache-application.json'))==a['cache_application_sha256']
 m=json.loads(meta);assert m['files']==a['files'] and m['pack']==a['pack'] and m['source_commit']==a['source_commit'] and m['source_tree']==a['source_tree']
 with zipfile.ZipFile(io.BytesIO(inner)) as zz:
  assert zz.testzip() is None and set(zz.namelist())==set(a['files']) and len(zz.namelist())==len(a['files'])==60
  for f in zz.namelist():
   p=Path(f);assert not p.is_absolute() and '..' not in p.parts
   b=zz.read(f);assert row(b)==a['files'][f],f
   dst=site/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 (out/'reference-audit.json').write_bytes(meta)
