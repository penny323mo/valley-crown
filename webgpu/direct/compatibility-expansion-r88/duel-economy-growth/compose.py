"""Exact independent R87 source overlay; no execution/export."""
from pathlib import Path
import hashlib,shutil,argparse,json
D=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r87-duel-camera-web-source')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
a=argparse.ArgumentParser();a.add_argument('project',type=Path);a.add_argument('--apply',action='store_true');a.add_argument('--proof',action='store_true');q=a.parse_args();p=q.project.resolve()
ck(BASE.parent in p.parents and not p.is_relative_to(BASE) and not BASE.is_relative_to(p) and 'vc-r87-duel' not in str(p),'new independent project required')
r=json.loads((D/'source-receipt.json').read_text())
for n,h in r['input_pins'].items():ck(sha(p/n)==h,'exact prior '+n)
replace=['frontier_r62_duel_art_scope.gd','frontier_r62_duel_art_view.gd']
add=['frontier_r88_duel_growth_ai.gd','frontier_r88_duel_growth_entry.gd','frontier_r88_duel_growth_policy.gd']
if q.proof:add.append('proof_r88_duel_paid_growth.gd')
for n in replace:ck((p/n).stat().st_nlink==1 and not (p/n).is_symlink(),'unshared source required')
for n in add:ck(not(p/n).exists(),'new source '+n)
for n in replace+add:ck(sha(D/n)==r['output_pins'][n],'exact new source '+n)
cfg=p/'export_presets.cfg';ck(cfg.stat().st_nlink==1 and not cfg.is_symlink(),'unshared preset')
s=cfg.read_text();old='proof_r87_duel_tactical_camera*,';ck(s.count(old)==1,'exact proof exclusion')
s=s.replace(old,old+'proof_r88_duel_paid_growth*,')
if q.apply:
 for n in replace+add:shutil.copyfile(D/n,p/n);ck(sha(p/n)==r['output_pins'][n],'postcopy '+n)
 cfg.write_text(s)
print(json.dumps({'source_only':True,'applied':q.apply,'proof':q.proof,'files':replace+add,'preset_sha256':hashlib.sha256(s.encode()).hexdigest()},indent=2))
