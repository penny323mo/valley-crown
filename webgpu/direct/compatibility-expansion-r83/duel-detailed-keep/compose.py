"""Independent R80 source copy overlay only. No Godot/import/browser/export."""
import argparse,pathlib,json,hashlib,shutil
D=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r80-duel-web-export-source')
ROOT=BASE.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ck(ok,msg):
 if not ok:raise ValueError(msg)
def one(s,a,b):
 ck(s.count(a)==1,'exact anchor '+a);return s.replace(a,b)
ap=argparse.ArgumentParser();ap.add_argument('project',type=pathlib.Path);ap.add_argument('--apply',action='store_true');ap.add_argument('--proof',action='store_true');a=ap.parse_args();p=a.project.resolve()
ck(ROOT in p.parents and not p.is_relative_to(BASE) and not BASE.is_relative_to(p) and 'vc-r80-duel' not in str(p),'independent project required')
r=json.loads((D/'source-receipt.json').read_text())
for n,h in r['input_pins'].items():ck(sha(p/n)==h,'exact R80 source '+n)
for n in ['frontier_r62_duel_art_view.gd','frontier_r83_duel_detailed_keep.gd','proof_r83_duel_native_keep.gd']:
 ck(sha(D/n)==r['output_pins'][n],'exact overlay '+n)
 if n!='frontier_r62_duel_art_view.gd':ck(not(p/n).exists(),'new path '+n)
 ck(not(p/n).is_symlink(),'no shared symlink')
ck((p/'frontier_r62_duel_art_view.gd').stat().st_nlink==1 and (p/'export_presets.cfg').stat().st_nlink==1,'no shared source mutation')
closure=D/'new-asset-closure.json';ck(sha(closure)==r['asset_closure_sha256'],'exact asset closure')
rows=json.loads(closure.read_text())['rows']
for n,x in rows.items():
 src=pathlib.Path(x['source']);ck(src.stat().st_size==x['bytes'] and sha(src)==x['sha256'] and not(p/n).exists(),'exact new asset '+n)
s=(p/'export_presets.cfg').read_text()
s=one(s,'art/duel-r67-hd/SOURCE-CREDITS.json"','art/duel-r67-hd/SOURCE-CREDITS.json,art/native-r82-architecture/medieval_blocks_03*.bin,art/native-r82-architecture/SOURCE-CREDITS.md,art/native-r76-title/TEVY-CASTLE-CC0.json,art/native-r76-title/ASSET-CONVERSION-RECEIPT.json"')
s=one(s,'proof_r80_duel_touch_context*,','proof_r80_duel_touch_context*,proof_r83_duel_native_keep*,')
files=['frontier_r62_duel_art_view.gd','frontier_r83_duel_detailed_keep.gd']+(['proof_r83_duel_native_keep.gd'] if a.proof else [])
if a.apply:
 for n,x in rows.items():
  dest=p/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(x['source'],dest)
 for n in files:shutil.copyfile(D/n,p/n)
 (p/'export_presets.cfg').write_text(s)
 for n,x in rows.items():ck(sha(p/n)==x['sha256'],'postcopy exact asset '+n)
 for n in files:ck(sha(p/n)==r['output_pins'][n],'postcopy source '+n)
print(json.dumps({'source_only':True,'applied':a.apply,'proof':a.proof,'new_assets':len(rows),'asset_bytes':sum(x['bytes'] for x in rows.values()),'source_files':files,'preset_sha256':hashlib.sha256(s.encode()).hexdigest()},indent=2))
