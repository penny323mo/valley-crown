"""Prepare one external R186 native fixture on already actual-imported R189.
No project copy, engine invocation, source write or import here."""
from pathlib import Path
import json,hashlib,shutil,sys
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r189-integrated-portal-forestry-private-source';P=B/'project'
F=W/'vc-r186-six-paid-forestry-transition-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 out={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():out[str(f.relative_to(p))]=sha(f)
 return out
A=read(B/'actual-import-receipt.json','21b496c846a85c4ec83e33910edeea336c1f9e45a3c1d1540e078f1dff0288cd')
assert A['actual_import_exit']==0 and A['changed_imports']=={} and A['source_count']==2559 and A['import_count']==788
s=read(B/'actual-source-files.json','1513cc912d06a4b4ba95d7b83b5bc3bccc1fcefa2b6fcb9cdb8904c67b0a7121')
i=read(B/'actual-import-files.json','3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b')
f=read(B/'actual-full-files.json','13ea3faeab81e70ac9dce99734aedb738707df47963de19b9685b0905676ba41')
assert len(f)==3434 and len(s)==2559 and len(i)==788
R=read(F/'source-receipt.json','c7f16f9472cde261d95ab195817138ee4a1de24a18d58f99f8114964b0ee3be2')
n='frontier_r46_parallel_fronts_ai.gd'
assert s[n]==R['overlay'][n]['sha256']=='795698f4750166820fff2c4ee7bd4824a4e6ef84894aab4978a0c5dbc3d5a8ec'
for n,z in R['base_pins'].items():
 assert s[n]==(R['overlay'][n]['sha256'] if n in R['overlay'] else z),n
fixture=F/'proof_r186_parallel_paid_forestry.gd';assert sha(fixture)==R['fixture_sha256']=='325440cd297eba0249ccd880a3376ab4bbe9733fcc1524201ce76fee19695298'
actual=scan(P)
assert {n:z for n,z in actual.items() if not n.startswith('.godot/')}==s,'current actual source differs'
assert {n:z for n,z in actual.items() if n.startswith('.godot/imported/')}==i,'current actual import differs'
# An existing prior native-only run may change generated editor cache,
# but never silently change source/import. Freeze CURRENT full metadata
# as well; exact before/after non-import cache differences are separate.
O=Path(sys.argv[1]).resolve();assert O.is_relative_to(W) and O.name.startswith('vc-r189-') and not O.exists()
O.mkdir()
for sub in ['cache','config','data','home','tmp']:(O/sub).mkdir()
shutil.copy2(fixture,O/fixture.name)
save(O/'preflight-current-full-files.json',actual)
save(O/'preflight.json',{'schema':'vc-r189-current-actual-import-six-forestry-preflight/1','actual_R189_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'actual_source_sha256':A['source_files_sha256'],'actual_import_sha256':A['import_files_sha256'],'actual_source_count':len(s),'actual_import_count':len(i),'historical_actual_full_sha256':A['full_files_sha256'],'preflight_current_full_sha256':sha(O/'preflight-current-full-files.json'),'R186_source_receipt_sha256':sha(F/'source-receipt.json'),'R186_ai_sha256':s['frontier_r46_parallel_fronts_ai.gd'],'actual_fixture_sha256':sha(O/fixture.name),'isolated_external_fixture_and_userdirs':True,'project_copy':False,'actual_runtime':False,'actual_new_import':False,'public':False})
print('R189 current exact source/import external fixture prepared',sha(O/'preflight.json'))
