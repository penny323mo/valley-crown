#!/usr/bin/env python3
"""Distinct independent R84 source assembly after actual R83 proof.
No native run/export/browser/push. The fixture remains in recipe, never product."""
from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path('/workspace/scratch/539b1a9434de')
HERE=Path(__file__).resolve().parent
PARENT=ROOT/'vc-r83-six-paid-storehouse-native-export-source'
PROOF=ROOT/'vc-r83-six-paid-storehouse-native-proof'
DEST=ROOT/'vc-r84-six-paid-production-native-candidate-source'
R82=ROOT/'vc-r82-exact-six-stage/stage'
CHANGED='frontier_r46_parallel_settlement_authority.gd'
FIXTURE='proof_r84_six_paid_production.gd'
PINS={PARENT/'source-receipt.json':'cb138e2dcb03b7f1c903a5e97202801a8fb3997d501f5ded2db1c04b6bdd489f',PROOF/'actual-native-receipt.json':'02c5068cd39d32ee635e1f8e1f5f9da05395e1acf047980f60980f74744b68fa',PROOF/'native.log':'91b4d8c115d05ef83f39177c6779eb7b9f813a2ddaf25edcfa39da65cd38f3e2',PARENT/'project'/CHANGED:'6e93e5db5e9276157a6bbe1fc356c5acfe1335fc60ed6a215735600ffeb96fa1',R82/'parallel-depth-native-first-stage-receipt-r82.json':'14e2ecce00ba0b73a184cf7c388c1c0a458b4332ff5529c84359c23ef7dcba33',R82/'assets/barracks/barracks-source.json':'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9',R82/'assets/barracks/independent-barracks-source-audit.json':'12444aa29a709307e187590bebd3534296f8dd86154ff99740f35235fb510ab6',R82/'assets/barracks/geometry.bin':'3f56d3aa5e81fdde86adeafff91af036bcefecd9c4f4d61db175970000a1f424',R82/'assets/mounted-current/stable-current-site8.glb':'5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0',R82/'assets/mounted-current/ACTUAL-STABLE-INDEPENDENT-AUDIT.json':'37487b9a902012fd32e2cd488f807a2f7897667c40aec03c78cad38dd923917a',R82/'assets/mounted-current/ACTUAL-STABLE-SEMANTIC-DEDUP.json':'bff468eb957934387670b9afd2ed2f254a181519572f6723ba3eceecee744a61',R82/'assets/mounted-current/ACTUAL-STABLE-SOURCE-MATRIX.json':'d61bb0e67edea6496731ca62ad3a64347a7d2ff34a96a2cd7a7c645beb0947bd'}
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 result={}
 for p in root.rglob('*'):
  assert not p.is_symlink()
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(k.startswith('.') for k in r.parts):continue
  result[str(r)]=sha(p)
 return result
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 assert not DEST.exists()
 for p,h in PINS.items():assert sha(p)==h,p
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=HERE,check=True)
 proof=json.loads((PROOF/'actual-native-receipt.json').read_text());old=json.loads((PARENT/'source-receipt.json').read_text())
 assert proof['pass'] and proof['actual_native_run'] and proof['actual']['actual_paid_completed'] and not proof['errors'] and proof['actual']['storehouse']['cost']==[0,65,10] and len(proof['actual']['storehouse']['mask'])==31
 source,imports,allfiles=[rows(PARENT/'project',m) for m in ('source','imports','all')]
 assert source==json.loads((PARENT/'source-files.json').read_text()) and imports==json.loads((PARENT/'import-files.json').read_text()) and manifest(source)==old['source']
 # Exact staged R82 artwork identity, including official original 2K photo
 # diffuse, exact 1K derived normals and credits: do not copy assets.
 stage=json.loads((R82.parent/'stage-manifest-r82.json').read_text());assets={}
 for n,pin in stage.items():
  if n.startswith(('assets/architecture-r66/','assets/barracks/','assets/mounted-current/')) and (n.startswith(('assets/architecture-r66/','assets/barracks/')) or 'STABLE' in n or 'stable-current' in n):
   f=R82/n;assert sha(f)==pin['sha256'] and f.stat().st_size==pin['bytes'];assets[n]=pin
 assert any('medieval_wood_diff_2k' in k for k in assets) and any('roof_slates_02_diff_2k' in k for k in assets)
 DEST.mkdir();p=DEST/'project';shutil.copytree(PARENT/'project',p,copy_function=shutil.copy2)
 assert rows(p,'all')==allfiles and all((PARENT/'project'/k).stat().st_ino!=(p/k).stat().st_ino for k in allfiles)
 shutil.copy2(HERE/'native'/CHANGED,p/CHANGED)
 cand=rows(p)
 assert set(cand)==set(source) and all(cand[k]==h for k,h in source.items() if k!=CHANGED) and cand[CHANGED]!=source[CHANGED]
 assert FIXTURE not in cand and 'proof_r83_six_paid_storehouse.gd' not in cand and rows(p,'imports')==imports and rows(PARENT/'project','all')==allfiles
 write(DEST/'source-files.json',cand);write(DEST/'import-files.json',imports);write(DEST/'existing-media-pins.json',assets)
 rec={'schema':'vc-r84-six-paid-production-candidate-source/1','actual_r83_native_proof_sha256':sha(PROOF/'actual-native-receipt.json'),'r83_parent_source_sha256':sha(PARENT/'source-receipt.json'),'source':manifest(cand),'imports':manifest(imports),'changed_only':CHANGED,'changed_sha256':cand[CHANGED],'prior_sha256':source[CHANGED],'native_candidate_unqualified':True,'fixture_not_in_product':True,'future_fixture_sha256':sha(HERE/'native'/FIXTURE),'existing_art_pins_sha256':sha(DEST/'existing-media-pins.json'),'r83_storehouse_preserved':True,'no_actual_native_r84':True,'no_export':True,'no_browser':True,'no_push':True,'public':False}
 write(DEST/'source-receipt.json',rec);print('R84 INDEPENDENT CANDIDATE SOURCE ONLY',DEST,sha(DEST/'source-receipt.json'),'source',rec['source'],'imports',rec['imports'],'assets',len(assets))
if __name__=='__main__':main()
