#!/usr/bin/env python3
"""Audit actual R354 source/receipts, exact R357 successor and genuine atlas ceiling; no engine."""
from pathlib import Path
import hashlib,json,struct,subprocess,tempfile,re
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent;B=W/'vc-r354-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h):
 assert sha(p)==h,(p,h)
 return json.loads(p.read_text()) if p.suffix=='.json' else None
base=exact(B/'actual-import-receipt.json','63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6')
R=exact(W/'vc-r358-integrated-product-prep/source-receipt.json','eca57b8a8e93b40231736b347dc8edad043a84204585db6e952bb087dc1160aa')
r357=exact(W/'vc-r357-six-progressive-authored-woodland-prep/source-receipt.json','a860426026137c481fef5ef6a17f09b29ef8be69585125cd15e4268581cc2b72')
lane='frontier_r293_six_woodland.gd';before=W/'vc-r357-six-progressive-authored-woodland-prep'/lane
exact(before,R['changed_source'][lane]['after'])
S=exact(B/'actual-source-files.json',base['source_files_sha256'])
gp={}
for k in ['frontier_r338_six_beech_depth.gd','frontier_r338_beech_crown.gdshader','frontier_r82_native_environment.gd','frontier_r332_six_pine_alpha.gd','art/native-r96-forest/tevy-european-beech-lod2-standard.glb','art/native-r96-forest/beech-bark-high-source-mips.bin','art/native-r96-forest/beech-bark-normal-original-mips.bin','art/native-r96-forest/beech-leaf-rgba8-full-mips.bin','art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json','art/native-r96-forest/R208-BARK-NORMAL-ORIGINAL-CC0.json']:
 exact(P/k,S[k]);assert k not in R['changed_source'];gp[k]=S[k]
official=W/'vc-r107-official-tree-sources/european-beech-v1-lod0.glb'
exact(official,'f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526')
with official.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,t=struct.unpack('<II',f.read(8));assert t==0x4e4f534a;g=json.loads(f.read(n));n,t=struct.unpack('<II',f.read(8));assert t==0x004e4942;raw=f.read(n)
maps={}
for im in g['images']:
 b=g['bufferViews'][im['bufferView']];z=raw[b.get('byteOffset',0):b.get('byteOffset',0)+b['byteLength']];assert z[:12]==bytes.fromhex('ab4b5458203230bb0d0a1a0a')
 maps[im['name']]={'dimensions':list(struct.unpack_from('<II',z,20)),'sha256':hashlib.sha256(z).hexdigest()}
assert {k:x['dimensions'] for k,x in maps.items()}=={'beech_bark_normal':[512,1024],'beech_bark_color':[1024,2048],'beech_leaves_normal':[512,512],'beech_leaves_color':[2048,2048]}
p=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';J=json.loads(p.read_text());assert J['actual_browser_run'] and J['actual_opening_pine_fallback_bracket_qualified'] and J['actual_R354_dense_tree_bracket_qualified']
opening=J['receipts']['actual_immediate_six_opening_raster_bracket']['n']['r293_native_woodland'];later=J['receipts']['actual_later_art_before']['n']['r293_native_woodland']
assert opening['source_state']=='species_auth' and opening['actual_current_groves']==[]
assert sorted(x['stock'] for x in opening['r332_native_pine_fallback']['actual_current_fallback_rows'])==[1,4]
rows=later['actual_current_groves']; assert sorted(x['stock'] for x in rows)==[1,4] and all(x['actual_triangles']==28540 and x['actual_tree_count']==5 and x['r353_actual_dense_authored_grove'] for x in rows)
screens={}
for k,h in [('actual-next-six-opening-1280x720.png','f3547b09a1afc9490b63cabcbd78e61e1babb849b95685c85e1bad0350e03db3'),('actual-next-six-later-art-1280x720.png','f8dad0f71ac7a89b1d22ba7cf155a8da8adadedf3921adbc72bb7c24826fcde2')]:
 f=p.parent/k;exact(f,h);screens[k]={'path':str(f.relative_to(W)),'sha256':h,'actual_prior_raster':True}
patch=D/'source.patch';after=D/lane
def replay(src,reverse):
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td);(root/lane).write_bytes(src)
  q=subprocess.run(['patch','--batch','--fuzz=0','-p1','-R' if reverse else '--forward','-i',str(patch)],cwd=root,capture_output=True)
  assert q.returncode==0 and not re.search(rb'offset|fuzz',q.stdout+q.stderr),(q.stderr,q.stdout[:100])
  return (root/lane).read_bytes()
assert replay(before.read_bytes(),False)==after.read_bytes() and replay(after.read_bytes(),True)==before.read_bytes()
txt=after.read_text();old=before.read_text()
assert old.count('const R357_EARLY_MAX_GROVES:=1')==1 and txt.count('const R357_EARLY_MAX_GROVES:=2')==1 and all(x in txt for x in ['R357_BEHIND_FRAME_SOURCE_RAW_BUDGET:=36350636','R353_DENSE_TREES:=5','R293_MAX_GROVES:=2','R353_TREE_TRIANGLES:=5708','r360_early_depth.current(self,node,0)','r360_early_attempted_ids.size()<R357_EARLY_MAX_GROVES','r360_early_depth.pick(prior) if early else r338_beech.pick(prior)'])
receipt={'schema':'vc-r360-six-two-early-authentic-depth-lit-groves-source/1','source_only':True,'base_actual_R354_import_sha256':sha(B/'actual-import-receipt.json'),'base_R358_candidate_sha256':sha(W/'vc-r358-integrated-product-prep/source-receipt.json'),'base_R357_lane_sha256':sha(W/'vc-r357-six-progressive-authored-woodland-prep/source-receipt.json'),'source_delta':{lane:{'before':sha(before),'after':sha(after),'from':str(after.relative_to(W))}},'exact_forward_inverse':True,'patch_sha256':sha(patch),'guard_pins':gp,'actual_prior_R354_browser_receipt_sha256':sha(p),'actual_prior_R354_browser_receipt':str(p.relative_to(W)),'actual_prior_screenshots':screens,'actual_prior_R354_opening_is_fallback':True,'actual_prior_opening_native_stock_ids':[1,4],'actual_prior_opening_authored_groves':0,'actual_prior_later_authored_groves':2,'actual_prior_later_total_triangles':sum(x['actual_triangles'] for x in rows),'actual_prior_later_stock_ids':sorted(x['stock'] for x in rows),'official_original_beech_glb_sha256':sha(official),'official_original_maps':maps,'official_original_square_2k_bark_normal_available':False,'no_fake_upscale':True,'genuine_leaf_texture_reused_no_new_upload':True,'provisional_cap_before':1,'provisional_cap_after':2,'max_provisional_triangles_before':28540,'max_provisional_triangles_after':57080,'eventual_max_triangles_unchanged':57080,'source_budget_bytes_unchanged':36350636,'estimated_new_early_mount_operation_count_max':1,'actual_early_depth_shader_source_sha256':gp['frontier_r338_beech_crown.gdshader'],'interim_leaf_color_pixels':[2048,2048],'interim_leaf_normal_pixels':[512,512],'interim_bark_color_normal_pixels':[128,256],'interim_is_final_quality':False,'source_scope':'both real visible 19-cell owned wood stocks maximum two attempts and one mount per frame after existing exact source authentication and one genuine 2048 leaf upload; same exact R338 crown depth shader used on both early leaf variants, original temporary bark explicit; final source and promotion unchanged, zero extra eventual source trees or images. Does not improve instantaneous first fallback frame; replaces both fallback groves earlier when authenticated, timing/raster unverified.','unchanged_fog_stock_mesh_query_authority':True,'new_source_paths':[],'new_binary':[],'new_uid':[],'actual_import':False,'actual_runtime':False,'actual_raster':False,'actual_phone':False,'actual_performance':False,'no_external_network':True}
(D/'source-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('SOURCE_ONLY',sha(D/'source-receipt.json'),'patch',sha(patch),'candidate',sha(after))
