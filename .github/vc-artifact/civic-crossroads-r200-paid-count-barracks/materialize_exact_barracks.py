"""Materialize only exact prior real source artifact members and all pins."""
import sys,json,hashlib,zipfile
from pathlib import Path
P,Z,OUT,ASSETS=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();p=J(P)
raw=Z.read_bytes();assert len(raw)==p['outer_bytes'] and H(raw)==p['outer_sha256']
OUT.mkdir(exist_ok=False)
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 names=z.namelist();assert len(names)==len(set(names))
 for src,r in p['actual_member_pins'].items():
  b=z.read(src);assert len(b)==r['bytes'] and H(b)==r['sha256'];d=OUT/r['file'];assert d.parent==OUT and not d.exists();d.write_bytes(b)
a=J(OUT/'independent-barracks-source-audit.json');assert a['actual_geometry_texture_audit'] and a['source_triangles']==4856 and a['source_degenerate_triangles']==0 and a['manifest_sha256']==p['source_geometry_manifest_sha256'] and H((OUT/'independent-barracks-source-audit.json').read_bytes())==p['source_independent_audit_sha256']
m=J(OUT/'barracks-source.json');assert m['source_id']==3 and m['source_tick']==601 and m['source_cell']==[64,10]
pins=J(ASSETS/'verified-assets.json');old=pins['files'].copy();dst=ASSETS/'barracks';dst.mkdir(exist_ok=False)
for src,r in p['actual_member_pins'].items():
 if r['file']=='native-benchmark-receipt.json':continue
 b=(OUT/r['file']).read_bytes();(dst/r['file']).write_bytes(b);k='barracks/'+r['file'];assert k not in pins['files'];pins['files'][k]={'bytes':len(b),'sha256':H(b)}
assert all(pins['files'][k]==v for k,v in old.items())
pins['actual_r196b_barracks_source_manifest_sha256']=p['source_geometry_manifest_sha256'];pins['actual_r196b_barracks_source_independent_audit_sha256']=p['source_independent_audit_sha256'];(ASSETS/'verified-assets.json').write_text(json.dumps(pins,indent=2)+'\n')
