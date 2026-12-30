#!/usr/bin/env python3
"""Read-only R342 material provenance audit. A name, package inclusion, imported size,
runtime binding, and raster are different evidence classes. Never infer HD from a name."""
import argparse, hashlib, json, re, struct
from pathlib import Path
from PIL import Image
PINS={
'vc-r342-integrated-private-source/actual-source-files.json':'ad792d8815deb3afd86786923dfb49db901b467bfb28b3e9b9c1cc3839ae83d4',
'vc-r342-six-house-roof-browser-proof/receipt.json':'bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9',
'vc-r342-native-stage-proof/native-only-manifest.json':'d12ab5371e09a818df3c9bc6f55c91b1c277f5582a0646af5ff4aa2f2af3844c',
'vc-r342-split-native-only-export/export-receipt.json':'d44b204206c33ec18ceeef23b6d0a2e57f16465e8b1bc93587b8043533b6ff87',
'vc-r342-native-adoption-proof/stage-receipt.json':'47fcaa6198324dd6d33a390650a20b1e782309f6bc1f71147276f7ed5e32e661',
'vc-r342-integrated-private-source/actual-import-receipt.json':'0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0'}
def require(ok,msg):
 if not ok:raise SystemExit('HOLD: '+msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
 return json.loads(p.read_text())
def exact(path,d):
 require(path.is_file() and not path.is_symlink() and sha(path)==d,'hash mismatch: '+str(path))
def actual_2k(d):return isinstance(d,list) and len(d)==2 and min(d)>=2048
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,default=Path(__file__).resolve().parent.parent);ap.add_argument('--claim',action='append',default=[],help='Require scoped claim ID with original >=2048² source, equal package bytes, actual current binding and matching raster bracket. Unknown, incomplete PBR, unbound or unbracketed claims fail closed.');args=ap.parse_args()
 W=args.workspace.resolve();data={}
 for path,d in PINS.items():exact(W/path,d);data[path]=read(W/path)
 p=W/'vc-r342-integrated-private-source/project';L=data[next(k for k in PINS if k.endswith('actual-source-files.json'))]
 B=data[next(k for k in PINS if k.endswith('browser-proof/receipt.json'))]
 E=data[next(k for k in PINS if k.endswith('export-receipt.json'))]
 M=data[next(k for k in PINS if k.endswith('native-only-manifest.json'))]
 A=E['audit'];require(B['pack_sha256']==E['pack_sha256']==M['pack']['sha256'],'exact pack receipt chain')
 require(B['export_sha256']==PINS[next(k for k in PINS if k.endswith('export-receipt.json'))] and B['stage_sha256']==PINS[next(k for k in PINS if k.endswith('stage-receipt.json'))] and B['import_sha256']==PINS[next(k for k in PINS if k.endswith('actual-import-receipt.json'))],'browser receipt chain')
 before=B['receipts']['actual_immediate_six_opening_raster_bracket']['n'];later=B['receipts']['actual_later_art_before']['n']
 require(before['actual_model_instance']==later['actual_model_instance'] and before['seats']==later['seats']==6 and before['active'] and later['active'],'actual same six route')
 # Direct screenshot byte verification, and only bracket booleans from actual browser receipt.
 browserdir=W/'vc-r342-six-house-roof-browser-proof'; screenshots={}
 for k in ('actual_opening_raster_raw','actual_later_art_screenshot'):
  q=B[k];exact(browserdir/q['path'],q['sha256']);require(list(Image.open(browserdir/q['path']).size)==q['raster'],'actual saved raster size')
  screenshots[k]={'sha256':q['sha256'],'dimensions':q['raster'],'name':q['path']}
 # Every source and credit must match the exact original imported source ledger.
 def source(rel):
  require(rel in L,'unpinned source '+rel);exact(p/rel,L[rel]);return L[rel]
 def credit(rel):
  return {'path':rel,'sha256':source(rel)}
 def raw(rel,credit_rel,kind):
  h=source(rel);require(A['raw_native_hd_sources'].get(rel)==h,'raw source not present in exact PCK audit '+rel)
  require(h in (p/credit_rel).read_text(),'material hash not stated in pinned provenance '+rel)
  with Image.open(p/rel) as im:d=list(im.size)
  return {'path':rel,'sha256':h,'actual_encoded_dimensions':d,'provenance':kind,'provenance_receipt':credit(credit_rel),'actual_exact_packed_raw':True}
 def imported(rel):
  h=source(rel);rim=source(rel+'.import');remap=(p/(rel+'.import')).read_text()
  paths=re.findall(r'path(?:\.[a-z0-9_]+)?="res://([^"]+\.ctex)"',remap)
  require(paths,'no exact .ctex remap '+rel);rows=[]
  for target in paths:
   if target not in A['packed_imports']:continue
   hd=A['packed_imports'][target];exact(p/target,hd)
   with (p/target).open('rb') as f:b=f.read(16)
   require(len(b)==16 and b[:4]==b'GST2' and struct.unpack('<I',b[4:8])[0]==1,'unknown ctex header '+target)
   d=list(struct.unpack('<II',b[8:16]));require(min(d)>0,'ctex dims')
   rows.append({'path':target,'sha256':hd,'actual_pack_import_target_dimensions':d})
  require(rows,'no verified packed .ctex '+rel)
  with Image.open(p/rel) as im:d=list(im.size)
  return {'path':rel,'sha256':h,'actual_encoded_dimensions':d,'remap_source_sha256':rim,'packed_import_targets':rows,'provenance':'authored donor extracted image; not full-resolution origin claim'}
 def mip(rel,receipt,entry,dimensions,kind):
  h=source(rel);require(A['raw_native_hd_sources'].get(rel)==h,'packed mip source '+rel)
  # This raw zstd RGBA bundle has no encoded image header. Pin its exact existing original-source receipt dimensions, distinguish them from independent PNG/JPEG/ctex headers.
  require(entry['sha256']==h and [entry['width'],entry['height']]==dimensions and entry['bytes']==(p/rel).stat().st_size,'mip provenance dimensions '+rel)
  return {'path':rel,'sha256':h,'receipt_dimensions':dimensions,'provenance':kind,'provenance_receipt':credit(receipt),'actual_exact_packed_raw':True,'independent_pixel_header':False}
 rows={}
 R70='art/native-r70-hd/';C70=R70+'SOURCE-CREDITS.json';R82='art/native-r82-environment/';C82=R82+'R95-ORIGINAL-NORMAL-SOURCE-CREDITS.json'
 def bundle(names,folder,cre,kind='exact original material'):
  return [raw(folder+f,cre,kind) for f in names]
 rows['ground-grass']={'maps':[raw(R70+'leafy_grass_diff_2k.jpg.bin',C70,'exact original material'),raw(R82+'leafy_grass_nor_gl_2k.jpg.bin',C82,'exact original material')],'native_opening_bound':before['r142_native_ground']['actual_bound'],'native_later_bound':later['r142_native_ground']['actual_bound'],'runtime_opening_map_dimensions':[before['r142_native_ground']['actual_diffuse_dimensions'],before['r142_native_ground']['actual_normal_dimensions']],'raster_bracket':B['actual_opening_cartway_bracket_qualified'],'missing_channels':['roughness'] if not before['r142_native_ground']['r289_original_roughness_map_bound'] else []}
 rows['ground-road']={'maps':[raw(R70+'grass_path_2_diff_2k.jpg.bin',C70,'exact original material'),raw(R82+'grass_path_2_nor_gl_2k.jpg.bin',C82,'exact original material')],'native_opening_bound':before['r142_native_ground']['r331_actual_cartway_channels_bound'],'native_later_bound':later['r142_native_ground']['r331_actual_cartway_channels_bound'],'runtime_opening_map_dimensions':[before['r142_native_ground']['actual_diffuse_dimensions'],before['r142_native_ground']['actual_normal_dimensions']],'raster_bracket':B['actual_opening_cartway_bracket_qualified'],'missing_channels':['roughness']}
 # Report each original-vs-derived keep phase from actual readback.
 a=before['r142_native_keep'];z=later['r142_native_keep'];castle=R70+'modular_fort_01_wall_'
 rows['keep-stone']={'maps':bundle(['modular_fort_01_wall_diff_2k.jpg.bin','modular_fort_01_wall_nor_gl_2k.jpg.bin','modular_fort_01_wall_arm_2k.jpg.bin'],R70,C70),'opening_derived_aux':bundle(['modular_fort_01_wall_nor_gl_derived_1k.png.bin','modular_fort_01_wall_arm_derived_1k.png.bin'],R70,C70,'downsampled 1K derivative'), 'native_opening_slots':a['native_2k_structural_slots']+a['actual_curtain_masonry'],'native_later_slots':z['r263_original_fort_masonry']['actual_roles'],'native_later_bound':z['r263_original_fort_masonry']['actual_current_bound'],'raster_bracket':B['actual_masonry_bracket_qualified'],'missing_channels':[]}
 Rarch='art/native-r82-architecture/';Carch=Rarch+'R198-ORIGINAL-DRESSED-STONE-CC0.json'
 rows['keep-dressed']={'maps':[raw(Rarch+'medieval_blocks_03_diff_2k.jpg.bin',Rarch+'SOURCE-MAPS.json','exact original material')]+bundle(['medieval_blocks_03_nor_gl_2k.jpg.bin','medieval_blocks_03_arm_2k.jpg.bin'],Rarch,Carch),'native_opening_bound':bool(a['r296_native_six_masonry_forecourt']['actual_dressed_original_2k_diffuse_normal_arm']),'native_later_map_widths':z['r296_native_six_masonry_forecourt']['actual_dressed_original_2k_diffuse_normal_arm'],'native_later_bound':z['r296_native_six_masonry_forecourt']['actual_dressed_source_mesh_unchanged'],'raster_bracket':B['actual_masonry_bracket_qualified'],'missing_channels':[]}
 R106='art/native-r106-cobblestone/';C106=next((k for k in L if k.startswith(R106) and k.endswith('.json') and ('RECEIPT' in k or 'SOURCE' in k)),None);require(C106,'cobble provenance')
 rows['forecourt']={'maps':bundle(['cobblestone_floor_001_diff_2k.jpg.bin','cobblestone_floor_001_nor_gl_2k.jpg.bin','cobblestone_floor_001_arm_2k.jpg.bin'],R106,C106),'native_later_map_widths':z['r296_native_six_masonry_forecourt']['actual_cobble_diffuse_normal_arm_pixels'],'native_later_bound':z['r296_native_six_masonry_forecourt']['actual_existing_court_bound'],'raster_bracket':B['actual_masonry_bracket_qualified'],'missing_channels':[]}
 # The keep's non-masonry surface slot import dimensions: actual pack bytes; do not infer binding for a role without runtime readback.
 rows['keep-other-donor']={'maps':[imported(k) for k in sorted(L) if re.fullmatch(r'art/native-r76-title/tevy-castle-keep-lod1-standard_(lead|iron|wood)_l1_(color|normal|orm)\.png',k)],'native_opening_mesh_roles':a['actual_mesh_roles'],'current_binding_unverified':True,'missing_channels':['actual per-role high resolution binding']}
 R145='art/native-r145-woven/';C145=R145+'source-files.json'
 ww=later['r316_native_worker_wool']; rows['worker-wool']={'maps':bundle(['Fabric019_2K-JPG_Color.jpg.bin','Fabric019_2K-JPG_NormalGL.jpg.bin','Fabric019_2K-JPG_Roughness.jpg.bin'],R145,C145),'native_opening_bound_count':len(before['r316_native_worker_wool']['actual_current_rows']),'native_later_rows':ww['actual_current_rows'],'full_body_hd_claim':ww['full_body_hd_claim'],'native_later_bound':bool(ww['actual_current_rows']),'raster_bracket':B['actual_worker_2k_bracket_qualified'],'missing_channels':[]}
 rows['worker-other-donor']={'maps':[imported(k) for k in sorted(L) if re.fullmatch(r'art/native-r83-workers/vinish-farmer-detail-body_(face_g|hair|hair_normal|leather|leather_normal|woodh|woodh_normal|wrap|wrap_normal)\.jpg',k)],'current_binding_unverified':True,'missing_channels':['actual per-role high resolution binding']}
 F='art/native-r96-forest/';CF=F+'R107-OFFICIAL-2K-ATLAS-PROVENANCE.json';f=read(p/CF);N=F+'R208-BARK-NORMAL-ORIGINAL-CC0.json';nr=read(p/N)
 leaf=mip(F+'beech-leaf-rgba8-full-mips.bin',CF,f['files']['beech-leaf-rgba8-full-mips.bin'],[2048,2048],'original authored atlas converted/colour graded, tiny alpha mip derivative, no upscale')
 bark=mip(F+'beech-bark-high-source-mips.bin',CF,f['files']['beech-bark-high-source-mips.bin'],[1024,2048],'original authored atlas converted, no upscale')
 pins=nr['pins'];pin=pins['beech'] if 'beech' in pins else next(v for k,v in pins.items() if 'beech' in k)
 # The bark normal receipt names compressed hash mip_sha rather than file sha in one older format.
 if 'sha256' not in pin:pin={'sha256':pin.get('mip_sha256',pin.get('mip_sha')),'bytes':pin.get('mip_bytes',pin.get('bytes')),'width':pin.get('width',512),'height':pin.get('height',1024)}
 bn=mip(F+'beech-bark-normal-original-mips.bin',N,pin,[512,1024],'original source normal, rectangular native resolution, no upscale')
 groves=later['r293_native_woodland']['actual_current_groves'];parts=[r for g in groves for r in g['actual_source_mesh_parts']];require(parts,'actual six beech parts')
 rows['beech-leaf']={'maps':[leaf,imported(F+'tevy-european-beech-lod2-standard_beech_leaves_normal.png')],'native_later_rows':[r for r in parts if r['actual_source_role']=='beech_leaves_lod2'],'raster_bracket':B['actual_woodland_bracket_qualified'],'missing_channels':['roughness']}
 rows['beech-bark']={'maps':[bark,bn],'native_later_rows':[r for r in parts if r['actual_source_role']=='beech_bark_lod2'],'raster_bracket':B['actual_woodland_bracket_qualified'],'missing_channels':['roughness']}
 pine=before['r293_native_woodland']['r332_native_pine_fallback'];rows['pine-fallback']={'maps':[raw(R82+'pine_source4k_crop_tinted_rgba.png.bin',R82+'R332-PINE-ALPHA-MIP-PROVENANCE.json','native 836x1708 crop from 4K donor, colour tint/alpha-aware derived mips, no upscale')],'native_opening_rows':pine['actual_current_fallback_rows'],'native_later_rows':later['r293_native_woodland']['r332_native_pine_fallback']['actual_current_fallback_rows'],'raster_bracket':B['actual_opening_pine_fallback_bracket_qualified'],'missing_channels':['normal','roughness']}
 # Stock donor files explicitly distinguish source availability and exact 6P binding; runtime receipt has no ore/berry material observer.
 O='art/native-r122-ore/';CO=O+'SOURCE-RECEIPT.json';rows['ore-donor']={'maps':[imported(k) for k in sorted(L) if re.fullmatch(r'art/landscape/photo-ore-cluster_boulder_01_(diff|nor_gl|arm)_1k\.jpg',k)],'four_route_available_original_maps':bundle(['boulder_01_diff_2k.jpg.bin','boulder_01_nor_gl_1k.jpg.bin','boulder_01_arm_1k.jpg.bin'],O,CO),'current_binding_unverified':True,'missing_channels':['native six-P binding; original 2K normal/roughness']}
 rows['berry-donor']={'maps':[imported(k) for k in sorted(L) if re.fullmatch(r'art/landscape/authentic-berry-shrub_branch-0[12]\.png',k)],'current_binding_unverified':True,'missing_channels':['native six-P binding; original 2K diffuse/normal/roughness']}
 T='art/native-r110-thatch/';CT=T+'SOURCE-RECEIPT.json';rows['house-thatch']={'maps':bundle(['thatch_roof_angled_diff_2k.jpg.bin','thatch_roof_angled_nor_gl_2k.jpg.bin','thatch_roof_angled_arm_2k.jpg.bin'],T,CT),'native_later_rows':later['r301_native_hud']['r341_native_house_thatch']['actual_current_own_visible_roofs'],'raster_bracket':B['actual_roof_binding_bracket_qualified'],'missing_channels':[]}
 # Strict fail-closed finish-quality claim; require all three >=2048² originals, actual binding, actual raster bracket. Source archive/receipt-only channels, donor textures and proxies never qualify. Scoped only: no blanket claim.
 claims={}
 for k,row in rows.items():
  maps=row['maps']; dims=[v.get('actual_encoded_dimensions') for v in maps]; original= len(maps)==3 and all(actual_2k(d) for d in dims) and all(m['provenance']=='exact original material' and m.get('actual_exact_packed_raw') for m in maps)
  claims[k]={'all_three_original_source_2k':original,'game_binding_and_raster_qualified':bool(row.get('native_later_bound') and row.get('raster_bracket') and not row.get('missing_channels')),'allowed_scoped_finished_2k_claim':original and bool(row.get('native_later_bound') and row.get('raster_bracket') and not row.get('missing_channels'))}
 for q in args.claim:require(q in claims and claims[q]['allowed_scoped_finished_2k_claim'],'false or unqualified finished 2K claim: '+q)
 print(json.dumps({'schema':'vc-r345-six-HD-provenance-audit/1','evidence':PINS,'native_code_pins':{k:source(k) for k in ['frontier_r70_native_four_hd.gd','frontier_r142_six_materials.gd','frontier_r142_six_detailed_keep.gd','frontier_r78_native_detailed_keep.gd','frontier_r316_six_worker_wool.gd','frontier_r193_native_worker_wool.gd','frontier_r293_six_woodland.gd','frontier_r338_six_beech_depth.gd','frontier_r332_six_pine_alpha.gd','frontier_team_view.gd','frontier_team_stock_art.gd','frontier_r122_native_ore_detail.gd','frontier_r341_six_house_thatch.gd']},'exact_browser_pack_sha256':B['pack_sha256'],'native_opening_tick':before['tick'],'native_later_tick':later['tick'],'actual_screenshots':screenshots,'claims':claims,'assets':rows,'read_only':True,'phone_test':False,'all_assets_finished_2k':False,'gpu_mip_or_texture_sampling_measured':False},sort_keys=True,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
