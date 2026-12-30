"""Additive source only: destination MUST be independent candidate, not frozen R57/R58 base."""
import argparse,hashlib,json,subprocess,sys,shutil
from pathlib import Path
root=Path(__file__).parent
p=argparse.ArgumentParser();p.add_argument('destination',type=Path);p.add_argument('--mode',required=True,choices=['full-2k','mobile-balanced-2k-diffuse']);a=p.parse_args()
d=a.destination.resolve();assert d.is_dir() and d.name not in ('vc-r57-four-private-aaf880380c856951','vc-r58-four-private-aaf880380c856951')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f,h in json.loads((root/'source-pins.json').read_text()).items():assert sha(d/'runtime'/f)==h,(f,'inherited runtime source differs')
for f in (root/'runtime').glob('*.mjs'):
 q=d/'runtime'/f.name
 if q.exists():assert sha(f)==sha(q),(f.name,'immutable destination differs')
 else:shutil.copyfile(f,q)
preset='full' if a.mode=='full-2k' else 'balanced'
subprocess.run([sys.executable,'/tmp/vc-r54-prep/hd-assets/stage_assets.py',str(d),'--wall',preset,'--ground',preset],check=True)
print('Candidate source port copied; boot still requires explicit r58HDMode, not active or deployed.')
