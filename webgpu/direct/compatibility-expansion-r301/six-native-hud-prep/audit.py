from pathlib import Path
from PIL import Image
import hashlib,json,tempfile,subprocess,shutil,math
B=Path('vc-r294-integrated-private-source');P=B/'project';O=Path('vc-r301-six-native-hud-prep')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assets=[]
for kind in ['villager','archer','barracks','stable','house','farm','storehouse']:
 folder='r93' if kind in ['villager','archer'] else 'r104'
 path=f'ui/portraits/{folder}/{kind}.png';p=P/path;im=Image.open(p);im.load();assert im.size==(512,512)
 assets.append({"role":kind,"path":path,"sha256":sha(p),"actual_decoded_pixels":im.size,"actual_encoding":im.format,"source_existing_rendered_role_portrait":True})
 source=P/f'ui/portraits/{folder}/SOURCE-CREDITS.md';assert source.exists()
assets.append({"path":"ui/folios/command-folio-atlas.png","sha256":sha(P/'ui/folios/command-folio-atlas.png'),"actual_decoded_pixels":Image.open(P/'ui/folios/command-folio-atlas.png').size})
for folder in ['r93','r104']:
 assets.append({"source_credit_file":f'ui/portraits/{folder}/SOURCE-CREDITS.md',"sha256":sha(P/f'ui/portraits/{folder}/SOURCE-CREDITS.md')})
source_legacy=["frontier_r70_native_battle_hud_layout.gd","frontier_r126_native_field_skin.gd","frontier_grand_controls.gd","frontier_team_view.gd","frontier_v7_field_command_hud.gd","frontier_r46_parallel_fronts_scope.gd"]
legacy={p:sha(P/p) for p in source_legacy}
manifest=json.loads((O/'manifest.json').read_text());ledger=json.loads((B/'actual-source-files.json').read_text());full=json.loads((B/'actual-full-files.json').read_text());before=len(ledger)
for p,d in legacy.items():assert ledger[p]==d==full[p]
with tempfile.TemporaryDirectory(prefix='r301-forward-inverse-') as temp:
 t=Path(temp)
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:
   assert sha(P/name)==pin['base_sha256']==ledger[name]==full[name];shutil.copyfile(P/name,t/name)
  else:assert not (P/name).exists()
  ledger[name]=full[name]=pin['candidate_sha256']
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  r=subprocess.run(['patch','-p1','--batch',*flags],input=(O/'r301.patch').read_bytes(),cwd=t,capture_output=True);assert r.returncode==0,r.stdout
  for name,pin in manifest.items():
   if pin[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==pin[key]
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:assert sha(P/name)==pin['base_sha256']
(O/'candidate-source-files.json').write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n')
(O/'candidate-full-files.json').write_text(json.dumps(full,indent=2,sort_keys=True)+'\n')
math_only=[]
for scale in [.40,.50,.60,.75,1.,1.25]:
 target=math.ceil(max(54.,44./scale));physical=target*scale
 assert physical>=44
 math_only.append({"assumed_css_scale":scale,"derived_logical_touch_target":target,"calculated_minimum_css_touch":physical,"actual_browser_measurement":False})
rec={"schema":"vc-r301-six-native-field-hud-source-only/1","base_actual_r294_import_receipt_sha256":sha(B/'actual-import-receipt.json'),"licensed_existing_portrait_assets":assets,"unchanged_native_source_dependencies":legacy,"actual_source_files":manifest,"candidate_source_ledger_sha256":sha(O/'candidate-source-files.json'),"candidate_full_ledger_sha256":sha(O/'candidate-full-files.json'),"source_patch_sha256":sha(O/'r301.patch'),"source_before":before,"source_candidate":len(ledger),"unchanged_import_entries":len(json.loads((B/'actual-import-files.json').read_text())),"exact_forward_inverse":True,"math_only_touch_target_examples":math_only,"actual_native_buttons_and_signal_identity_intended":True,"actual_core_rules_or_input_handling_changed":False,"actual_import":False,"actual_runtime":False,"actual_browser":False,"actual_raster":False,"actual_phone":False,"actual_push":False}
(O/'receipt.json').write_text(json.dumps(rec,indent=2));print(json.dumps({k:v for k,v in rec.items() if k not in ('licensed_existing_portrait_assets','unchanged_native_source_dependencies','math_only_touch_target_examples')},indent=2))
