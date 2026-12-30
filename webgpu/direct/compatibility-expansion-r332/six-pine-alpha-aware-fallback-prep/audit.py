from pathlib import Path
import json,hashlib,re,sys,subprocess,difflib,tempfile,shutil,zstandard
from PIL import Image
import numpy as np
B=Path('vc-r329-integrated-private-source');P=B/'project';O=Path('vc-r332-six-pine-alpha-aware-fallback-prep');C=O/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert sha(B/'actual-import-receipt.json')=='37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00'
R=Path('vc-r330-six-gameplay-first-browser-proof/receipt.json');r=json.loads(R.read_text())
assert r['actual_opening_raster_raw']['actual_pre_route_tick']==3 and r['actual_opening_raster_raw']['sha256']=='8911503be727e9c93da4531a09fde92500547275976859771d3d4f3fef4fb0d6'
assert sha(R.parent/r['actual_opening_raster_raw']['path'])==r['actual_opening_raster_raw']['sha256']
opening=r['receipts']['actual_six_native_active']['n']['r293_native_woodland'];later=r['receipts']['actual_native_command_reopen']['n']['r293_native_woodland']
assert opening['source_state']=='coverage' and not opening['actual_current_groves'] and not opening['r299_actual_verified_packed_paths']
assert len(later['actual_current_groves'])==2 and len(later['r299_actual_verified_packed_paths'])==10
sys.path.insert(0,'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r55/native-four-integration')
from inspect_spacing_pck import Pack
pack=Pack(next(Path('/tmp/vc-r329-native-export-artifacts/output').glob('*.pck')))
assert sha(pack.path)==r['pack_sha256']
source='art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin';assert sha(P/source)==digest(pack.read(source))=='2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4'
rawpath='art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin';prov='art/native-r82-environment/R332-PINE-ALPHA-MIP-PROVENANCE.json'
p=json.loads((C/prov).read_text());z=(C/rawpath).read_bytes();raw=zstandard.ZstdDecompressor().decompress(z)
assert digest(z)==p['compressed_sha256']=='a597c33c593fff8aa2233e60ff4ac59909c9e18c34ede9165051eb0c9cfb5b11'
assert digest(raw)==p['raw_sha256']=='d4391d3378ed304d600cf6827a074e453cf8533e79755606e77c5f9fa80d84d0' and len(raw)==p['raw_bytes']==7614332
a=np.array(Image.open(P/source).convert('RGBA'));h,w=a.shape[:2];top=np.frombuffer(raw[:w*h*4],dtype=np.uint8).reshape(h,w,4)
assert (w,h)==(836,1708) and np.array_equal(top[:,:,3],a[:,:,3]) and np.array_equal(top[a[:,:,3]>0],a[a[:,:,3]>0])
offs=0;dimensions=[]
for metric in p['per_level_metrics']:
 assert tuple(metric['dimensions'])==(w,h)
 offs+=w*h*4;dimensions.append([w,h]);w=max(1,w//2);h=max(1,h//2)
assert offs==len(raw) and len(dimensions)==11
assert p['actual_source_alpha_zero_pixels']==968607 and p['actual_source_alpha_zero_near_black_fraction']==1
assert p['per_level_metrics'][5]['candidate']['visible_dark_rgb_fraction']==0 and p['per_level_metrics'][5]['old_naive_box_reference']['visible_dark_rgb_fraction']>.07
assert p['per_level_metrics'][6]['candidate']['visible_dark_rgb_fraction']==0 and p['per_level_metrics'][6]['old_naive_box_reference']['visible_dark_rgb_fraction']>.09
# Ensure existing R293 authored beech fit, source, and current native stock
# authority bodies remained exact; new fallback only uses them.
old=(P/'frontier_r293_six_woodland.gd').read_text();new=(C/'frontier_r293_six_woodland.gd').read_text()
for start,end in [('func _r299_auth_source_step','func reset'),('func _r293_hold','func refresh')]:
 assert old.split(start,1)[1].split(end,1)[0]==new.split(start,1)[1].split(end,1)[0]
assert 'art/native-r82-environment/*.bin' in (P/'export_presets.cfg').read_text() and 'art/native-r82-environment/*.json' in (P/'export_presets.cfg').read_text()
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text())
delta={};patch='';binary={}
for f in sorted(C.rglob('*')):
 if not f.is_file():continue
 name=str(f.relative_to(C));base=P/name;before=sha(base) if base.exists() else None;after=sha(f)
 if before:assert before==S[name]==F[name]
 else:assert name not in S and name not in F
 delta[name]={'base_sha256':before,'candidate_sha256':after};S[name]=F[name]=after
 if f.suffix=='.bin':binary[name]={'sha256':after,'bytes':f.stat().st_size};continue
 patch+=''.join(difflib.unified_diff(base.read_text().splitlines(keepends=True) if before else [],f.read_text().splitlines(keepends=True),fromfile='a/'+name if before else '/dev/null',tofile='b/'+name))
(O/'r332.patch').write_text(patch);dump(O/'manifest.json',delta);dump(O/'binary-source-assets.json',binary);dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F)
with tempfile.TemporaryDirectory(prefix='r332-forward-reverse-') as t:
 t=Path(t)
 for name,d in delta.items():
  if d['base_sha256']:
   (t/name).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(P/name,t/name)
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  a=subprocess.run(['patch','--batch','-p1',*flags],cwd=t,input=(O/'r332.patch').read_bytes(),capture_output=True);assert a.returncode==0,a.stdout
  if not flags:
   for name,d in binary.items():(t/name).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(C/name,t/name)
  else:
   for name in binary:(t/name).unlink()
  for name,d in delta.items():
   if d[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==d[key]
assert all(F[k]==v for k,v in I.items())
receipt={'schema':'vc-r332-six-pine-alpha-aware-fallback-source-only/1','status':'source_only_no_runtime','actual_base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'actual_R330_receipt_sha256':sha(R),'actual_R330_pck_sha256':r['pack_sha256'],'actual_R330_opening_screenshot_sha256':r['actual_opening_raster_raw']['sha256'],'actual_R330_opening_tick':3,'actual_R330_opening_authored_beech_groves':0,'actual_R330_opening_source_state':opening['source_state'],'actual_R330_later_tick':r['receipts']['actual_native_command_reopen']['n']['tick'],'actual_R330_later_authored_groves':2,'actual_source_png_identical_from_previous_PCK':True,'alpha_mip_evidence':p,'source_delta':delta,'binary_source_assets':binary,'patch_sha256':sha(O/'r332.patch'),'candidate_source_ledger_sha256':sha(O/'candidate-source-files.json'),'candidate_full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_count':len(S),'full_count':len(F),'imports_unchanged':len(I),'original_source_alpha_all_preserved_top':True,'max_current_fallback_override_count':2,'no_new_geometry_native_query_or_fog_change':True,'old_2_4_and_legacy_6_routes_unchanged':True,'forward_inverse_patch_plus_binary_exact':True,'actual_runtime_or_raster_verified':False,'physical_phone_verified':False}
dump(O/'receipt.json',receipt);print(json.dumps({k:receipt[k] for k in ['source_delta','patch_sha256','candidate_source_ledger_sha256','candidate_full_ledger_sha256','source_count','full_count','imports_unchanged']},indent=2))
