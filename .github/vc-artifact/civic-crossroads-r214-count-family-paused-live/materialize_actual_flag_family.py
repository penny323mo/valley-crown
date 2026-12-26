"""Exact actual R213 asset-only native six factory artifacts, no synthetic owner/world."""
from pathlib import Path
import json,hashlib,zipfile,sys,io
D,Z,ASSETS=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
auditp=D/'actual-r213-independent-factory-audit.json';outerp=D/'actual-r213-independent-archive-audit.json'
assert H(auditp.read_bytes())=='cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a'
a=J(auditp);outer=J(outerp);raw=Z.read_bytes();assert len(raw)==66502 and H(raw)==outer['outer_sha256']=='855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263'and outer['artifact']==17896132360
assert a['actual_flag_source_factory_audit']and a['actual_prior_observed_donor_geometry_exact']and a['actual_prior_team_material_exact']and a['actual_neutral_source_palette_exact'] and a['actual_source_factory_only'] and not a['world_geometry'] and not a['public_admission']
p=ASSETS/'verified-assets.json';c=ASSETS/'assembled-catalog.json';pins=J(p);old_catalog=J(c);assert H(c.read_bytes())==pins['catalog_sha256'] and not pins['public'] and not old_catalog['public_admission']
assert len(a['rows'])==6 and len({r['key']for r in a['rows']})==6
old_files=pins['files'].copy();before=old_catalog['statics'][:];target=ASSETS/'flag-family';target.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 assert set(z.namelist())=={x[0]for x in outer['members']}
 for n,size,sha in outer['members']:
  b=z.read(n);assert len(b)==size and H(b)==sha
 assert z.read('results/actual-6/independent-factory-audit.json')==auditp.read_bytes()
 for r in a['rows']:
  f=r['file'];b=z.read('results/actual-6/'+f);assert len(b)==r['bytes']and H(b)==r['sha256']
  assert r['actual_source_team_material_exact'] and r['actual_existing_same_shape_all_accessor_bytes_exact'] and r['actual_flag_source_factory_audit'] and r['actual_reusable_audit'] and not r['world_geometry']
  (target/f).write_bytes(b);key='flag-family/'+f;assert key not in pins['files'];pins['files'][key]={'bytes':len(b),'sha256':H(b)}
  old_catalog['statics'].append({**r,'file':key})
assert old_catalog['statics'][:len(before)]==before and all(pins['files'][k]==v for k,v in old_files.items())
old_catalog['actual_flag_family_source_factory_audited']=True;old_catalog['actual_flag_family_source_factory_manifest_sha256']=H(auditp.read_bytes());old_catalog['actual_flag_family_source_archive_sha256']=H(raw)
c.write_text(json.dumps(old_catalog,indent=2,sort_keys=True)+'\n');pins['catalog_sha256']=H(c.read_bytes());pins['actual_flag_family_source_factory_manifest_sha256']=H(auditp.read_bytes());pins['actual_flag_family_source_archive_sha256']=H(raw)
p.write_text(json.dumps(pins,indent=2)+'\n')
print('actual exact six source factory flag GLBs, original catalog assets preserved')
