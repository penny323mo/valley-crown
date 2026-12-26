from pathlib import Path
import hashlib,json,sys,zipfile
Q,A,Z=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());m=J(Q/'actual-six-flag-archive-audit.json');audit=J(Q/'actual-six-flag-factory-audit.json');raw=Z.read_bytes();assert H(raw)==m['outer_sha256']=='855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263' and len(raw)==66502;assert H((Q/'actual-six-flag-factory-audit.json').read_bytes())=='cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a';assert audit['actual_flag_source_factory_audit'] and audit['actual_reusable_audit'] and not audit['public_admission'] and len(audit['rows'])==6
cat=J(A/'assembled-catalog.json');pins=J(A/'verified-assets.json');assert H((A/'assembled-catalog.json').read_bytes())==pins['catalog_sha256'];oldkeys={r['key'] for r in cat['statics']};members={n:(size,sha) for n,size,sha in m['members']};prefix='results/actual-6/'
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 for r in audit['rows']:
  b=z.read(prefix+r['file']);assert members[prefix+r['file']]==(len(b),H(b))==(r['bytes'],r['sha256']) and r['key'] not in oldkeys
  name='riverwood-flags/'+r['file'];dst=A/name;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();dst.write_bytes(b);pins['files'][name]={'bytes':len(b),'sha256':H(b)}
  row=dict(r,file=name,world_geometry=False);cat['statics'].append(row)
(A/'assembled-catalog.json').write_text(json.dumps(cat,sort_keys=True,indent=2)+'\n');pins['catalog_sha256']=H((A/'assembled-catalog.json').read_bytes());pins['riverwood_actual_flag_factory_sha256']=H((Q/'actual-six-flag-factory-audit.json').read_bytes());(A/'verified-assets.json').write_text(json.dumps(pins,sort_keys=True,indent=2)+'\n')
