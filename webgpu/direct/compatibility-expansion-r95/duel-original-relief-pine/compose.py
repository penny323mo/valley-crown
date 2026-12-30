"""R95 planned additive source overlay. No game, export, browser, push or full copy."""
from pathlib import Path
import argparse,hashlib,json,os,tempfile
W=Path('/workspace/scratch/539b1a9434de')
D=Path(__file__).resolve().parent
BASE=W/'vc-r91-duel-courtyard-light-aim-web-source'
BASE_RECEIPT=W/'vc-r91-duel-courtyard-light-aim-web-source-receipt.json'
GROUND=W/'vc-r94-duel-ground-relief-web-source'
GROUND_RECEIPT=W/'vc-r94-duel-ground-relief-proof-output/receipt.json'
GROUND_SOURCE=W/'vc-r94-duel-ground-relief-proof-output/fixture-free-source-receipt.json'
GROUND_LOG=W/'vc-r94-duel-ground-relief-proof-output/raw.log'
PINE=W/'vc-r94-four-art-clarity-source/project'
PINE_RECEIPT=W/'vc-r93-pine-photo-detail/overlay-receipt.json'
FOUR_RECEIPT=PINE.parent/'source-receipt.json'
FOUR_ACTUAL=W/'vc-r94-four-art-clarity-proof/actual-native-r95-receipt.json'
PINS={BASE_RECEIPT:'ff7cebc46857cce5a328f39e2f765067d8761e244ea028f5e5838bf73aa6ad04',GROUND_RECEIPT:'355ee13fb6822bddb8d71cd4700d82cc4862009e7678a5274a6b1baf1042bfb6',GROUND_SOURCE:'a94074b00df61c8020e6434d580082b84907a1ec2d64359337fa32a9d9386c70',GROUND_LOG:'d12cb1e417c041ff372624e4d01569eb3c3dcd69d00bcb131a9b3cb7b310de98',PINE_RECEIPT:'a8d2aa71ae2ce182a70166111e48c53623803cb9dec5ea33d8aac07b9630bace',FOUR_RECEIPT:'2ccdcdc189c5f360ff0f1bf3cb19edb90e3382f0c9e9a408f6a4c9f455a4d1c9',FOUR_ACTUAL:'3847896bef59f0030ad66aa84f320167c04b1d0dc3eb47c33076a977921f328a'}
VIEW='frontier_r62_duel_art_view.gd'
PRESET='export_presets.cfg'
PINE_PATHS=['frontier_flora.gd','frontier_recovery_pine_grove.gd','frontier_r93_pine_photo_detail.gd','art/native-r82-environment/R93-PINE-SOURCE-MANIFEST.json','art/native-r82-environment/pine_source2k_bark.jpg.bin','art/native-r82-environment/pine_source4k_crop_rgba.png.bin','art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin']
def bsha(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(ok,msg):
 if not ok:raise ValueError(msg)
def entries(root,imported=False):
 rows={}
 for p in root.rglob('*'):
  need(not p.is_symlink(),'source symlink')
  if not p.is_file():continue
  n=p.relative_to(root)
  if imported:
   if not str(n).startswith('.godot/imported/'):continue
  elif any(q.startswith('.') for q in n.parts):continue
  rows[str(n)]=sha(p)
 return rows
def manifest(rows):return {'count':len(rows),'sha256':bsha(''.join(f'{n}\0{d}\n' for n,d in sorted(rows.items())).encode())}
def change_once(text,a,b):
 need(text.count(a)==1,'unique additive anchor '+a[:100]);return text.replace(a,b,1)
def plan():
 for p,h in PINS.items():need(sha(p)==h,'exact input pin '+str(p))
 r=read(BASE_RECEIPT);g=read(GROUND_RECEIPT);gs=read(GROUND_SOURCE);f=read(FOUR_RECEIPT);p=read(PINE_RECEIPT);fa=read(FOUR_ACTUAL)
 base=entries(BASE);imports=entries(BASE,True)
 need(manifest(base)==r['candidate_source'] and manifest(imports)==r['candidate_import'],'exact frozen R91 closure')
 need(g['actual_native_pass'] and g['actual_native_exit']==0 and g['actual']['pass'] and g['actual']['authority_unchanged'] and g['actual']['fallback_and_rebind'] and g['actual']['material']['actual_ground_normals_bound'] and g['actual']['material']['ground_normal_sizes']==[2048,2048],'actual R94 native original ground relief')
 need(gs['actual_native_proof_receipt_sha256']==PINS[GROUND_RECEIPT] and gs['proof_only_scripts_absent'],'fixture-free exact donor')
 need(fa['actual']['pass'] and fa['exit']==0 and fa['actual']['native_current_forest'] and fa['source_receipt_sha256']==PINS[FOUR_RECEIPT],'actual 4P pine source proof only')
 out={}
 donors={}
 for k,h in g['product_source_pins'].items():
  donor=GROUND/k;delta=gs['candidate_source_delta_from_base'][k]
  need(base.get(k)==delta['before'] and sha(donor)==h==delta['after'],'same exact R91 base ground patch '+k)
  out[k]=donor.read_bytes();donors[k]=str(donor)
 pm={x['path']:x['sha256'] for x in p['overlay']}
 for k in PINE_PATHS:
  change=f['changes'][k];donor=PINE/k
  need(base.get(k)==change['old'] and sha(donor)==change['new']==pm[k],'exact same legacy pine source '+k)
  out[k]=donor.read_bytes();donors[k]=str(donor)
 # Exact active duel inherits TeamView, starts belt/plain, and directly calls legacy Flora and BeltPhotoPine.
 chain=['frontier_r62_duel_art_view.gd','frontier_v15_civic_crossroads_product_preview_view.gd','frontier_v9_pocket_console_restore_base.gd','frontier_v9_roster_preview_view.gd','frontier_team_view.gd']
 for a,b in zip(chain,chain[1:]):need((BASE/a).read_text().startswith('extends "res://'+b+'"'),'exact active class chain')
 need('g.setup(2,"grand_estates_realm","stronghold","belt","plain"' in (BASE/'frontier_r47_duel_private.gd').read_text(),'actual scoped duel belt route')
 team=(BASE/'frontier_team_view.gd').read_text()
 for a in ['const Flora=preload("res://frontier_flora.gd")','const BeltPhotoPine=preload("res://frontier_recovery_pine_grove.gd")','flora.load_assets()','photo=BeltPhotoPine.make(grove_key,p)','piece.get_meta("belt_photo_mesh") if fully_seen else piece.get_meta("belt_original_mesh")']:
  need(a in team,'unchanged native legacy forest selection '+a)
 # Exact source includes only genuine raw files/credits, not unrelated 4/6 dense-shell or architecture helpers.
 preset=(BASE/PRESET).read_text()
 extra=['art/duel-r67-hd/R93-NORMAL-SOURCE-CREDITS.json']+[k for k in PINE_PATHS if k.startswith('art/')]
 anchor='art/duel-r67-hd/SOURCE-CREDITS.json'
 need(all(k not in preset for k in extra),'new raw credits only')
 out[PRESET]=change_once(preset,anchor,anchor+','+','.join(extra)).encode()
 # Add read-only existing actual full-sight photo mesh receipts to the slow full readback only.
 view=(BASE/VIEW).read_text();method=(D/'forest_readback.gd.txt').read_text()
 anchor='func _publish_web_readback():\n'
 view=change_once(view,anchor,method+'\n'+anchor)
 anchor='\tJavaScriptBridge.eval("window.ValleyCrownR87NativeReadback=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)'
 view=change_once(view,anchor,'\t\tresult["native_current_photo_groves"]=r95_current_photo_groves()\n'+anchor)
 out[VIEW]=view.encode()
 # Explicit preservation of compact observer and native inputs/gameplay.
 before=(BASE/VIEW).read_text()
 for block in ['func r89_publish_current_aim():','func refresh(delta:float):','func point(screen:Vector2):']:
  old=before.split(block,1)[1].split('\nfunc ',1)[0];new=view.split(block,1)[1].split('\nfunc ',1)[0];need(old==new,'unchanged '+block)
 expected=base|{k:bsha(b) for k,b in out.items()}
 result={'schema':'vc-r95-duel-original-ground-relief-pine-source-plan/1','input_receipts':{str(k):v for k,v in PINS.items()},'base_source':manifest(base),'base_import':manifest(imports),'expected_source':manifest(expected),'expected_import':manifest(imports),'overlay':{k:{'before':base.get(k),'after':bsha(b),'bytes':len(b),'donor':donors.get(k,'generated additive text')} for k,b in sorted(out.items())},'actual_native_ground_relief_donor_proof':True,'actual_native_pine_four_donor_proof':True,'actual_integrated_duel_source':False,'actual_integrated_duel_runtime':False,'actual_integrated_duel_raster':False,'camera_input_model_ai_unchanged':True,'compact_touch_observer_unchanged':True,'full_readback_additive_only':True,'old_full_sight_fallback_unchanged':True,'public':False,'browser':False,'export':False,'push':False}
 return base,imports,out,expected,result
def atomic(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix='.r95-',dir=path.parent)
 with os.fdopen(fd,'wb') as f:f.write(data)
 os.replace(tmp,path) # don't mutate shared inode on a hardlink copy
def main():
 a=argparse.ArgumentParser();a.add_argument('--target',type=Path,help='already-copied fresh independent R91 checkout only');a=a.parse_args()
 base,imports,out,expected,r=plan()
 if a.target is None:
  print(json.dumps(r,indent=2,sort_keys=True));return
 target=a.target.resolve()
 need(target.is_relative_to(W) and target.name.startswith('vc-r95-') and target not in [BASE,GROUND,PINE] and target.is_dir(),'fresh independent R95 target only')
 need(entries(target)==base and entries(target,True)==imports,'target exact pristine R91 copy')
 for k,data in out.items():atomic(target/k,data)
 need(entries(target)==expected and entries(target,True)==imports,'integrated exact source manifest and original import cache')
 need(entries(BASE)==base and entries(BASE,True)==imports,'old R91 source untouched')
 r.update({'actual_integrated_duel_source':True,'actual_integrated_path':str(target)})
 print(json.dumps(r,indent=2,sort_keys=True))
if __name__=='__main__':main()
