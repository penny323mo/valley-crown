from pathlib import Path
import sys,zipfile,json,hashlib,io
from importlib.machinery import SourceFileLoader
from importlib.util import spec_from_loader,module_from_spec
p=Path(__file__).parent;loader=SourceFileLoader('immutable_package',str(p/'immutable-package.py'));spec=spec_from_loader(loader.name,loader);mod=module_from_spec(spec);loader.exec_module(mod)
outer,expected_outer,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]);H=lambda b:hashlib.sha256(b).hexdigest()
assert H(outer.read_bytes())==expected_outer
with zipfile.ZipFile(outer) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={'package.zip','package-receipt.json'} and len(z.namelist())==2
 r=json.loads(z.read('package-receipt.json'));b=z.read('package.zip')
 assert r['actual_ci_source_package'] is True and r['private'] is True and r['public'] is False and r['publish'] is False and r['roundtrip_all_paths_crc_sha256'] is True
 assert r['ci']['GITHUB_SHA']=='4b093b785d1db5ce0486e566146f244242ccf81d' and r['ci']['GITHUB_RUN_ID']=='52040376956' and r['ci']['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and r['ci']['RUNNER_OS']=='Windows'
 assert len(b)==r['archive_bytes']==160868671 and H(b)==r['archive_sha256']=='12c320c62ce108b23ee7a562f3c09adf54f50780cac5a13b9025316c2ae3aa30'
 manifest='37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1'
 m=mod.check(io.BytesIO(b),manifest)
 assert m['file_count']==r['files']==844 and m['payload_bytes']==r['payload_bytes']==160557071 and m['pck']==r['pck']=={'bytes':57960340,'sha256':'35b171843fdbb5cf117702e9bc93ffd74fe3f53349ed105594b0391ed646a422'}
 out.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(b)) as inner:
  for n in inner.namelist():
   dest=out/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(inner.read(n))
 (out/'package-receipt.json').write_bytes(z.read('package-receipt.json'))
print('Exact immutable actual source archive verified',m['file_count'])
