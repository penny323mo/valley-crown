"""Exact additive private R63 stage. No browser, network, export, or push."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,tempfile
import scope_gate as old
HERE=Path(__file__).parent
SOURCE=HERE.parent/'six-playable-progressive'
BASE=Path('/tmp/vc-r57-parallel-private')
STAGE=HERE/'stage'
ROUTE='frontier-six-r63-parallel-progressive-pilot.html'
RECEIPT='parallel-progressive-stage-receipt-r63.json'
PINS={'frontier-six-r63-parallel-progressive-pilot.html':'bcb90ba1c50e241bd3d43eb9e7676ba6290e46a3e70bcb6208c97b2498fa095b','runtime/boot_verified_parallel_r63_progressive.mjs':'d6b329bebb29a68d2c7fce387c94d42cb82da758317190fe5ce558be65536e4b','runtime/compatibility-parallel-host-r63-progressive.mjs':'56045a01ca2c465fc21ddf87577fbd96f3af98b925e3df4ad8c1ded4b66043a8','runtime/compatibility-parallel-scene-r63-progressive.mjs':'d88182a9dd0b6142a0196bdf78a06c6fc8bf092f5c9a0da5fcaf54caf40f1786','runtime/parallel-progressive-r63.mjs':'1c49995617f752bf338f6776bf111d33a464e5008cdda12426596fc911b4e343'}
def inventory(root):
 return {str(f.relative_to(root)):{'bytes':f.stat().st_size,'sha256':old.sha(f)} for f in sorted(root.rglob('*')) if f.is_file() and not f.is_symlink()}
def run():
 oldstage=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA)
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=SOURCE,check=True)
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t);subprocess.run(['python',str(SOURCE/'compose.py'),str(BASE),str(tmp/'runtime')],check=True)
  for name,pin in PINS.items():assert old.sha(tmp/name)==old.sha(SOURCE/name)==pin,name
  shutil.copytree(BASE,STAGE,copy_function=os.link)
  inherited=inventory(BASE)
  for name,row in inherited.items():assert (BASE/name).stat().st_ino==(STAGE/name).stat().st_ino,name
  for name,pin in PINS.items():
   f=STAGE/name;assert not f.exists();shutil.copy2(tmp/name,f);assert old.sha(f)==pin
   if f.suffix=='.mjs':subprocess.run(['node','--check',str(f)],check=True)
  current=inventory(STAGE)
  assert set(current)==set(inherited)|set(PINS)
  assert all(current[n]==r for n,r in inherited.items())
  (HERE/'stage-manifest-r63.json').write_text(json.dumps(current,sort_keys=True,separators=(',',':'))+'\n')
  oldreceipt=json.loads((BASE/old.STAGE_RECEIPT).read_text())
  receipt={'schema':'vc-r63-private-progressive-stage/1','private':True,'public':False,'browser':False,'export':False,'push':False,'route':ROUTE,'prior_stage_sha256':old.STAGE_SHA,'native_pack':oldstage['pack'],'native_manifest_sha256':oldstage['manifest_sha256'],'stage_manifest_sha256':old.sha(HERE/'stage-manifest-r63.json'),'inherited_files':len(inherited),'added':{n:current[n] for n in PINS},'new_visual_asset_transfer_bytes':0,'source_authority_unchanged':True,'inherited_2k_source_ledger':{k:v for k,v in oldreceipt.items() if k.startswith('inherited_r54_hd') or k.startswith('inherited_r55_visual')},'scope':'native gameplay readiness only; strict R57 art gate unchanged and independently reported'}
  (STAGE/RECEIPT).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
  print('stage receipt',old.sha(STAGE/RECEIPT))
if __name__=='__main__':run()
