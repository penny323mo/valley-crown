from pathlib import Path
import hashlib,json,shutil
ROOT=Path('/workspace/scratch/539b1a9434de')
BASE=ROOT/'vc-r87-duel-camera-web-source'
RECEIPT=ROOT/'vc-r87-duel-camera-web-source-receipt.json'
OUT=ROOT/'vc-r90-duel-lightweight-web-source'
OBS=Path('/tmp/vc-r89-prep/duel-lightweight-touch-observation')
VIEW='frontier_r62_duel_art_view.gd'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def entries(root,imported=False):
 rows={}
 for p in root.rglob('*'):
  assert not p.is_symlink()
  if not p.is_file():continue
  n=p.relative_to(root)
  if imported:
   if not str(n).startswith('.godot/imported/'):continue
  elif any(q.startswith('.') for q in n.parts):continue
  rows[str(n)]=sha(p)
 return rows
def manifest(rows):
 raw=''.join(f'{n}\0{d}\n' for n,d in sorted(rows.items())).encode();return {'count':len(rows),'sha256':hashlib.sha256(raw).hexdigest()}
assert sha(RECEIPT)=='12c6feeee22c3b6aaddd5699113feb5967aab0472fa53cdd279222962ba92715'
assert sha(OBS/'source-receipt.json')=='69ccc2f5daf10211738ce753492f91eb93318313575e797bb0690ef83a468814'
r=json.loads(RECEIPT.read_text());o=json.loads((OBS/'source-receipt.json').read_text())
assert sha(BASE/VIEW)==o['prior_view_sha256']
for f in o['files']:assert sha(OBS/f['path'])==f['sha256'] and (OBS/f['path']).stat().st_size==f['bytes']
old=entries(BASE);imports=entries(BASE,True)
assert manifest(old)==r['candidate_source'] and manifest(imports)==r['candidate_import']
assert not OUT.exists()
shutil.copytree(BASE,OUT)
(OUT/VIEW).write_bytes((OBS/VIEW).read_bytes())
new=entries(OUT);ni=entries(OUT,True)
assert set(new)==set(old) and {k for k in old if old[k]!=new[k]}=={VIEW} and ni==imports
assert entries(BASE)==old and entries(BASE,True)==imports
r.update({'schema':'vc-r90-duel-lightweight-aim-web-source/1','source_path':str(OUT),'candidate_source':manifest(new),'candidate_import':manifest(ni),'prior_r87_source_receipt_sha256':sha(RECEIPT),'r89_observer_source_receipt_sha256':sha(OBS/'source-receipt.json'),'prior_native_camera_paid_house_proof_unchanged':True,'exact_new_observer_runtime_verified':False,'native_actual_source_exact_except_proof_and_preset_exclusion':False,'observer_only_view_delta':{'before':old[VIEW],'after':new[VIEW]},'r89_readonly_helper_sha256':sha(OBS/'runtime/wait-current-duel-aim-r89.mjs'),'model_camera_ai_unchanged':True})
r['source_overlay_pins'][VIEW]=new[VIEW]
r['actual_native_camera_touch_verified']='prior R87 actual exact gameplay source only; new observer branch web-only, no new actual native run'
p=OUT.parent/(OUT.name+'-receipt.json');p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('new receipt',sha(p),'source',r['candidate_source'],'imports',r['candidate_import'])
