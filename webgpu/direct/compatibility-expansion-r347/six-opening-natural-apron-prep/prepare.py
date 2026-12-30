#!/usr/bin/env python3
"""R347 source-only patch and static admission/photographic source proof."""
from pathlib import Path
import difflib, hashlib, json, subprocess, tempfile, math
from PIL import Image
root=Path(__file__).resolve().parent
base=root.parent/'vc-r342-integrated-private-source'
src=base/'project'
out=root/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
fwd='';rev=''
for p in sorted(out.iterdir()):
 a=src/p.name
 assert a.exists()
 b=a.read_text();c=p.read_text()
 fwd+=''.join(difflib.unified_diff(b.splitlines(keepends=True),c.splitlines(keepends=True),fromfile='a/'+p.name,tofile='b/'+p.name))
 rev+=''.join(difflib.unified_diff(c.splitlines(keepends=True),b.splitlines(keepends=True),fromfile='a/'+p.name,tofile='b/'+p.name))
 rows.append(dict(path=p.name,prior_sha256=sha(a),candidate_sha256=sha(p),prior_bytes=a.stat().st_size,candidate_bytes=p.stat().st_size))
(root/'r347.patch').write_text(fwd)
(root/'r347-inverse.patch').write_text(rev)
with tempfile.TemporaryDirectory(dir=root) as d:
 t=Path(d)
 for r in rows:(t/r['path']).write_bytes((src/r['path']).read_bytes())
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r347.patch')],cwd=t,check=True,capture_output=True)
 assert all(sha(t/r['path'])==r['candidate_sha256'] for r in rows)
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r347-inverse.patch')],cwd=t,check=True,capture_output=True)
 assert all(sha(t/r['path'])==r['prior_sha256'] for r in rows)
# Actual observation from exact R342 real private browser, not mock.
witness=root.parent/'vc-r342-six-house-roof-browser-proof'
receipt=witness/'receipt.json'; screenshot=witness/'actual-next-six-opening-1280x720.png'
r=json.loads(receipt.read_text())['receipts']
def capture(k):
 n=r[k]['n'];k=n['r142_native_keep']['r296_native_six_masonry_forecourt']
 return dict(actual_tick=n['tick'],ground_photo_native_bound=n['r142_native_ground']['actual_bound'],actual_current_court_bound=k['actual_existing_court_bound'],actual_terrain_blend_bound=k['actual_existing_terrain_blend'],actual_cobble_pixels=k['actual_cobble_diffuse_normal_arm_pixels'],actual_path_pixels=k['actual_path_diffuse_normal_pixels'],native_reason=k['reason'])
prior_open=capture('actual_immediate_six_opening_raster_bracket')
prior_later=capture('actual_native_visible_house_ground_candidates')
assert prior_open['actual_tick']==19 and not prior_open['actual_current_court_bound'] and prior_open['ground_photo_native_bound']
assert prior_later['actual_tick']==58 and prior_later['actual_current_court_bound'] and prior_later['actual_cobble_pixels']==[2048]*3
with Image.open(screenshot) as im: assert im.size==(1280,720)
pins=[
 ('art/native-r70-hd/grass_path_2_diff_2k.jpg.bin','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79',2788295,'grass_path_2','diff'),
 ('art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e',2506245,'grass_path_2','nor_gl'),
 ('art/native-r106-cobblestone/cobblestone_floor_001_diff_2k.jpg.bin','cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc',2394580,'cobblestone_floor_001','diff'),
 ('art/native-r106-cobblestone/cobblestone_floor_001_nor_gl_2k.jpg.bin','f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b',3683849,'cobblestone_floor_001','nor_gl'),
 ('art/native-r106-cobblestone/cobblestone_floor_001_arm_2k.jpg.bin','933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a',769599,'cobblestone_floor_001','arm')
]
assets=[]
for path,d,size,source,role in pins:
 p=src/path
 assert p.stat().st_size==size and sha(p)==d
 with Image.open(p) as im:assert im.format=='JPEG' and im.size==(2048,2048)
 assets.append(dict(path=path,bytes=size,sha256=d,dimensions=[2048,2048],role=role,source='https://polyhaven.com/a/'+source,source_url='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/'+source+'/'+p.name.removesuffix('.bin'),license='CC0-1.0'))
# Conservative source geometry only. Existing actual mesh requires 366 triangles;
# 60 authoritative mask omits (-4,0) but entire radius-4 apron is legacy 61-cell.
# Verify proposed max cutoff against BOTH independent boundary shapes. Tiny .997
# triangle shrink .001472m and anisotropy .96 treated conservatively.
man=json.loads((src/'candidate-layout-balanced-r218.json').read_text())
mask=set(map(tuple,man['keep_local_cells']))
full={(q,r) for q in range(-4,5) for r in range(-4,5) if max(abs(q),abs(r),abs(q+r))<=4}
assert len(mask)==60 and len(full)==61 and full-mask=={(-4,0)}
def calc(mask):
 edges={};radius=.85/math.sqrt(3.)
 for q,r in mask:
  p=((q+.5*r)*.85,r*math.sqrt(3)/2*.85)
  hull=[(round(p[0]+radius*math.cos(math.pi/6+math.pi/3*i),7),round(p[1]+radius*math.sin(math.pi/6+math.pi/3*i),7)) for i in range(6)]
  for a,b in zip(hull,hull[1:]+hull[:1]):
   e=tuple(sorted((a,b)));edges[e]=edges.get(e,0)+1
 vals=[]
 for (a,b),n in edges.items():
  if n==1:
   dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,-(a[0]*dx+a[1]*dy)/(dx*dx+dy*dy)))
   vals.append(math.hypot(a[0]+dx*t,a[1]+dy*t))
 lo=min(vals); lower=lo*.96-.003
 assert lower>2.67+.105
 return dict(cell_count=len(mask),outer_edges=len(vals),minimum_unscaled_outer_distance_m=lo,conservative_radial_lower_bound_m=lower,fade_cutoff_m=2.775,clearance_m=lower-2.775)
static_edges=[calc(mask),calc(full)]
s=(out/'frontier_r142_six_detailed_keep.gd').read_text()
early=s[s.index('func _r347_early_court'):s.index('func _r347_complete_cobble')]
assert '_load(' not in early and 'ImageTexture.create' not in early and 'FileAccess.get' not in early and 'exact_texture("' not in early
assert 'r142_ground.receipt(v)' in early and 'r289_actual_photo_parity' in early
assert 'if ok:_r347_early_court(v)' in s and 'if r347_edge_stage:return _r347_complete_cobble(v,frame)' in s
proof={
 'schema':'vc-r347-six-opening-authentic-natural-apron-source-only/1',
 'base_actual_import_receipt_sha256':sha(base/'actual-import-receipt.json'),
 'base_source_ledger_sha256':sha(base/'actual-source-files.json'),'base_full_ledger_sha256':sha(base/'actual-full-files.json'),
 'actual_prior_browser_receipt_sha256':sha(receipt),'actual_prior_opening_screenshot_sha256':sha(screenshot),'actual_prior_opening_size_px':[1280,720],
 'actual_prior_opening_readback':prior_open,'actual_prior_later_readback':prior_later,
 'prior_actual_visual_problem':'At opening tick 19, actual R296 feather court not bound although native original 2K landscape was already bound. Screenshot displays bright jagged old opaque hex foundation around keep. At tick 58 the original R296 full 2K court and terrain blend were actually bound, showing opening frame scheduler delay (no later raster claimed).',
 'candidate':'At exact six R218 successful native keep mount, before gameplay clock, guard exact original authored OccupiedPaving node and 366 triangles, current own full visibility and exact old 512 cobble material paths, home/entry, existing current terrain and authenticated native path caches. Bind existing R296 edge shader immediately, borrow original 2K path diffuse+normal objects with no new texture IO/upload. Retain historical 512 center cobble temporarily without false HD claim. Later original R296 scheduler decodes one verified full 2K cobble map per frame and atomically updates all three center maps on the same shader/geometry. Phase aligned original path .41cycles/m, natural photo grain fades core soil tint before the serrated border with no mesh/map/nav/fog/query changes. Missing early source keeps prior unchanged; actual full cobble load failure retains early shader and emits HOLD rather than retries/additional uploads.',
 'source_assets':assets,'license_ledger_sha256':{name:sha(src/name) for name in ['art/native-r70-hd/SOURCE-CREDITS.json','art/native-r82-environment/R95-ORIGINAL-NORMAL-SOURCE-CREDITS.json','art/native-r106-cobblestone/SOURCE-RECEIPT.json']},
 'native_boundary_source_only':{'manifest_sha256':sha(src/'candidate-layout-balanced-r218.json'),'existing_paving_mesh_guard_triangles':366,'source_clearance':static_edges,'alpha_fade_world_m':[1.86,2.67],'max_absolute_photographic_edge_variation_m':.105,'source_boundary_not_raster':True},
 'changed_paths':rows,'source_patch_sha256':sha(root/'r347.patch'),'source_inverse_patch_sha256':sha(root/'r347-inverse.patch'),'exact_patch_forward_reverse_byte_replay':True,'new_source_uid_expected':False,
 'new_asset_bytes':0,'new_early_texture_uploads':0,'runtime_receipt':'r142_native_keep.r347_native_six_natural_apron separates early unchanged 512 center and later actual original 2K center; actual same native mesh/pose. Native R296 full-stage receipt remains unchanged.',
 'source_only':True,'actual_parser_import_export_runtime':False,'actual_candidate_raster_verified':False,'phone_verified':False,'remote_write':False,
 'required_future_checks':['Exact parser/import for two modified source files, same UID/import closure.','Actual current same-camera opening tick<=20 before original keep stone/cap scheduler; real R347 receipt edge=true and [2048,2048] path; early center exactly prior 512 explicitly. Later original full cobble center [2048,2048,2048] under same shader/pose.','Localized real raw before/after foundation crop; check no bright jagged outer apron, no new surface/geometry/nav or hidden fog leak. If guard fails, say HOLD, no raster or delivery claim.']
}
(root/'source-receipt.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print(sha(root/'source-receipt.json'))
