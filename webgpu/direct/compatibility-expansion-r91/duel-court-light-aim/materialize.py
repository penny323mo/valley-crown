from pathlib import Path
import hashlib,json,shutil
ROOT=Path('/workspace/scratch/539b1a9434de')
BASE=ROOT/'vc-r90-duel-lightweight-web-source'
REC=ROOT/'vc-r90-duel-lightweight-web-source-receipt.json'
OUT=ROOT/'vc-r91-duel-courtyard-light-aim-web-source'
COURT=ROOT/'vc-r89-native-organic-courtyard'
VIEW='frontier_r62_duel_art_view.gd';CONTACT='frontier_r62_duel_district_contact.gd';HELPER='frontier_r89_native_courtyard.gd'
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
def replace(s,a,b):assert s.count(a)==1,a;return s.replace(a,b,1)
assert sha(REC)=='2893f012cc1ea0468de45d7e40f6d771b307c672b49995aae697813861e54491'
assert sha(COURT/'source-receipt.json')=='e4ae4caad99a51297dd1477c334871e9278991cdbb4d7a72357e4a1aea5cca8a'
r=json.loads(REC.read_text());c=json.loads((COURT/'source-receipt.json').read_text())
assert sha(BASE/VIEW)==r['observer_only_view_delta']['after'] and sha(BASE/CONTACT)==c['routes']['duel']['exact_base'][CONTACT]
assert sha(COURT/'duel'/CONTACT)==c['routes']['duel']['exact_output'][CONTACT] and sha(COURT/HELPER)==c['shared_helper_sha256']
old=entries(BASE);imports=entries(BASE,True)
assert manifest(old)==r['candidate_source'] and manifest(imports)==r['candidate_import'] and not OUT.exists()
shutil.copytree(BASE,OUT)
s=(BASE/VIEW).read_text()
s=replace(s,'var duel_product_materials=R67Materials.new()','var duel_product_materials=R67Materials.new()\nconst R89Court=preload("res://frontier_r89_native_courtyard.gd")\nvar r89_courtyard=R89Court.new()')
s=replace(s,'func _r62_release_landscape():\n','func _r62_release_landscape():\n\tr89_courtyard.reset()\n')
# Exact R56 courtyard logic, but keep R90 compact event LAST in refresh.
# This avoids inserting a dedented statement before the observer or adding
# expensive court work after the fresh observation event.
s=replace(s,'\t\tr84_sample_actual_pose()\n\t\tr89_publish_current_aim()','\t\tr89_courtyard.sync(self,true)\n\t\tr84_sample_actual_pose()\n\t\tr89_publish_current_aim()\n\telse:\n\t\tr89_courtyard.sync(self,false)')
s=replace(s,'"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),','"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),"native_organic_courtyard":r89_courtyard.receipt(self,DuelScope.active_view(self)),')
(OUT/VIEW).write_text(s);(OUT/CONTACT).write_bytes((COURT/'duel'/CONTACT).read_bytes());(OUT/HELPER).write_bytes((COURT/HELPER).read_bytes())
new=entries(OUT);ni=entries(OUT,True)
assert set(new)-set(old)=={HELPER} and not set(old)-set(new) and {k for k in old if old[k]!=new[k]}=={VIEW,CONTACT} and ni==imports
assert entries(BASE)==old and entries(BASE,True)==imports
r.update({'schema':'vc-r91-duel-courtyard-light-aim-source/1','source_path':str(OUT),'candidate_source':manifest(new),'candidate_import':manifest(ni),'prior_r90_source_receipt_sha256':sha(REC),'courtyard_source_receipt_sha256':sha(COURT/'source-receipt.json'),'courtyard_additive_delta':{k:{'before':old.get(k),'after':new[k]} for k in [VIEW,CONTACT,HELPER]},'courtyard_sync_before_compact_observation':True,'native_model_camera_ai_input_unchanged':True,'actual_courtyard_native_runtime_verified':False,'actual_courtyard_raster_verified':False})
for k in [VIEW,CONTACT,HELPER]:r['source_overlay_pins'][k]=new[k]
p=OUT.parent/(OUT.name+'-receipt.json');p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('new receipt',sha(p),'source',r['candidate_source'],'imports',r['candidate_import'])
