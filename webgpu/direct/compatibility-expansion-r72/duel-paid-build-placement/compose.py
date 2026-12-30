#!/usr/bin/env python3
"""Apply only R72 2P source and proof overlays on an independent R67 clone."""
from pathlib import Path
import argparse,json,hashlib,shutil
ROOT=Path(__file__).parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r67-duel-native-product-source')
RUN=BASE.parent/'vc-r67-duel-product-proof-run/run.log'
RECEIPT='dcceabd909bff4b69a41c5fc6bcc5737837de98edecea29d149310b511bc7cda'
LOG='9ddbe7440b722dec22a1bb613165583cf67096e82624f06ffb34044e67a9c37f'
VIEW='frontier_r62_duel_art_view.gd'
PINS={
 'frontier_v17_civic_crossroads_timber_match.gd':'0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691',
 'frontier_compact_satellite_match.gd':'53fb55dc8bb6cc3c045f8c8352588646c30cdd0f5a818a704137c496e54d86e4',
 'frontier_team_match.gd':'805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f',
 'frontier_team_view.gd':'3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3',
 VIEW:'a71834713f4a3ea47b46b6f0134411622f8391c051de8e7e0ffe4511c89bd950',
 'proof_r67_duel_native_product.gd':'4519597402ef189a9011647288f490ba353d0541c395756de3cea5a515bc53c9'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def ck(ok,m):
 if not ok:raise ValueError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('destination',nargs='?',type=Path);p.add_argument('--audit-only',action='store_true');a=p.parse_args()
 d=BASE if a.audit_only else a.destination.resolve()
 ck(a.audit_only or (d!=BASE and BASE not in d.parents and d not in BASE.parents),'fresh independent copy only')
 ck(sha(RUN)==LOG and 'FAIL native paid open-ground house' in RUN.read_text(),'exact real R67 failed proof')
 ck(sha(d/'r67-duel-source-receipt.json')==RECEIPT,'exact R67 stage receipt')
 base=json.loads((d/'r67-duel-source-receipt.json').read_text())
 ck(all(row(d/k)==v for k,v in base['source_overlay_rows'].items()),'R67 21 source overlay rows')
 ck(all(sha(d/k)==v for k,v in PINS.items()),'R67 exact model/view proof pins')
 added=['frontier_r72_duel_house_placement.gd','proof_r72_duel_native_house_placement.gd']
 ck(all(not (d/k).exists() for k in added),'additive helper/proof')
 newrows={k:row(ROOT/k) for k in [VIEW,*added]}
 result={'schema':'vc-r72-duel-house-placement-source-only/1','r67_stage_sha256':RECEIPT,'r67_actual_log_sha256':LOG,'past_actual_failure':'native paid open-ground house','actual_failed_plot_and_cause_recorded':False,'source_gap':'R67 fixture used _free plus current sight, ignored actual living actors/live flag stock/route/payment conditions; exact failing gate unknown','unchanged_authoritative_model':{k:v for k,v in PINS.items() if k not in [VIEW,'proof_r67_duel_native_product.gd']},'new_source_rows':newrows,'native_runtime_verified':False,'actual_placement_fix_verified':False,'actual_screenshot':False,'public':False}
 if not a.audit_only:
  # Replace one exact view in independent copy. Unlink inherited hardlink
  # before write; old R67 source remains untouched.
  dst=d/VIEW;dst.unlink();shutil.copyfile(ROOT/VIEW,dst)
  for k in added:shutil.copyfile(ROOT/k,d/k)
  ck(all(row(d/k)==v for k,v in newrows.items()),'readback source overlay')
  ck(all(sha(BASE/k)==v for k,v in PINS.items()),'frozen original retained')
  (d/'r72-duel-placement-source-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
 else:(ROOT/'source-proof.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
