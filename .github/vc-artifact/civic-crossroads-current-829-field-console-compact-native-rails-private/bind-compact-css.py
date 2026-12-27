#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,shutil
P,M,CSS,O=map(Path,sys.argv[1:]);assert not O.exists()
H=lambda x:hashlib.sha256(x).hexdigest();R=lambda x:{'bytes':len(x),'sha256':H(x)}
mb=M.read_bytes();m=json.loads(mb);assert H(mb)=='a89380ce6903569f193c4b91525c85b1a2efc023f4f1db47f78654cacafc361f'
assert m['file_count']==829 and m['public'] is False and m['publish'] is False
assert {f.relative_to(P).as_posix():R(f.read_bytes())for f in P.rglob('*')if f.is_file()}==m['files']
k='runtime/premium-current-console.css';old=(P/k).read_bytes();a=CSS.read_bytes()
assert H(old)=='4f66d4b9ebdaeda0bf833aad3adde238edc76f2c687d48c999d58ae35afaf5fe' and H(a)=='343c01722ef6627a7b89d60f8077033f4d734e9fdfe7f08276496c1dd62f4f5f'
assert m['files']['runtime/battle-console-portraits.mjs']['sha256']=='4261fe0c9f0e63249aad169077dfd045663575f80e580103a99e90af6835657c'
b=old+b'\n'+a;assert R(b)=={'bytes':25816,'sha256':'bfd6f1878a8d3a629676ab986e3e0094ca6bbe09e42385b8b332a59cef701bc1'}
m['schema']='vc-private-exact-829-field-console-compact-native-rails-candidate/1';m['actual_compact_source_prior_manifest_sha256']=H(mb);m['actual_compact_only_css_pending']=True;m['actual_only_compact_source_changes']=[k];m['files'][k]=R(b);m['payload_bytes']=sum(x['bytes']for x in m['files'].values());n=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
assert H(n)=='9bea99106f844d8c1371856b0e323db445b59f7365f8c8f1d655c29339237bb0'
shutil.copytree(P,O/'package');(O/'package'/k).write_bytes(b);(O/'manifest.json').write_bytes(n)
assert {f.relative_to(O/'package').as_posix():R(f.read_bytes())for f in (O/'package').rglob('*')if f.is_file()}==m['files']
print('Exact 829 CSS-only grouped→compact source, actual browser pending')
