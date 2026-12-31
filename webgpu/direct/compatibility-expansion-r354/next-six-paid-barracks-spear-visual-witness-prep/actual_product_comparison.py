#!/usr/bin/env python3
"""Only genuine R354 matched-coordinate/current binding capture. Original pixels, no interpolation."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent
new=Path(sys.argv[1]);out=Path(sys.argv[2]);assert not out.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text())
old=W/'vc-r346-six-live-house-roof-browser-proof';a=read(old/'receipt.json');b=read(new/'receipt.json')
assert sha(old/'receipt.json')=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf' and a['actual_gameplay_house_completed_pass'] and a['actual_later_art_screenshot']['actual_post_draw_bracket_qualified']
assert b['source_sha256']=='5e8476dfdbf6af4d96f19f2c5b0995b1705d797bd3e5b9b44db8d370b02fe85e' and b['import_sha256']=='63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6'
v=b['actual_R354_product_visual'];assert v['actual_post_draw_bracket_qualified'];rawnew=new/v['path'];assert sha(rawnew)==v['sha256']
oldpre=a['receipts']['actual_later_art_before'];oldpost=a['receipts']['actual_later_art_after'];oldtree=a['receipts']['actual_native_house_builder_work_finished'];newpre=b['receipts']['actual_R354_product_visual_before'];newpost=b['receipts']['actual_R354_product_visual_after']
def projection(q):return q['n']['ground'],q['n']['viewport'],q['r']['viewport'],q['canvas']['rect'],q['canvas']['backing']
scope={}
def pair(name,rawold,rawoldsha,box,notes):
 assert sha(rawold)==rawoldsha
 result={'original_coordinates':box,'source_dimensions':[1280,720],'crop_dimensions':[box[2]-box[0],box[3]-box[1]],'no_resize':True,'before_raw_sha256':rawoldsha,'after_raw_sha256':sha(rawnew),**notes}
 for raw,label in ((rawold,'before'),(rawnew,'after')):
  p=out/f'{name}-{label}-original-pixels.png';im=Image.open(raw);assert im.size==(1280,720) and im.format=='PNG';im.crop(box).save(p);result[label+'_crop_sha256']=sha(p)
 scope[name]=result
assert b.get('actual_R354_original_keep_wood_iron_bracket_qualified') or b.get('actual_R354_dense_tree_bracket_qualified')
out.mkdir()
if b.get('actual_R354_original_keep_wood_iron_bracket_qualified'):
 assert v['actual_keep_pre']==v['actual_keep_post'] and v['actual_keep_pre']['actual_current_wood_triangles']==228 and v['actual_keep_pre']['actual_current_iron_triangles']==84 and v['actual_keep_pre']['actual_all_wood_aux_original_2k'] and v['actual_keep_pre']['actual_iron_source_four_original_2k'] and projection(oldpre)==projection(oldpost)==projection(newpre)==projection(newpost)
 pair('keep-wood-iron',old/a['actual_later_art_screenshot']['path'],a['actual_later_art_screenshot']['sha256'],v['actual_keep_crop_box'],{'actual_matched_native_ground_projection':True,'actual_before_scope':'R346 real later post-draw bracket same native keep, R351 binder absent','actual_after_scope':'R354 four bound slots 228 wood+84 iron tris; seven maps actual originals2048; unchanged lead94 triangles, not full keep HD','old_tick_bracket':[a['actual_later_art_screenshot']['actual_pre_native_tick'],a['actual_later_art_screenshot']['actual_post_native_tick']],'new_tick_bracket':[v['actual_pre_tick'],v['actual_post_tick']]})
if b.get('actual_R354_dense_tree_bracket_qualified'):
 assert v['actual_dense_groves_pre']==v['actual_dense_groves_post'] and set(v['actual_dense_groves_pre'])=={'1','4'} and all(x['actual_tree_count']==5 and x['actual_triangles']==28540 for x in v['actual_dense_groves_pre'].values()) and projection(oldtree)==projection(newpre)==projection(newpost)
 oldrows=oldtree['n']['r293_native_woodland']['actual_current_groves'];assert {x['stock'] for x in oldrows}=={1,4} and all(x['actual_tree_count']==3 and x['actual_triangles']==17124 for x in oldrows)
 pair('beech-3-to-5',old/a['completion_screenshot']['path'],a['completion_screenshot']['sha256'],v['actual_forest_crop_box'],{'actual_matched_native_ground_projection':True,'actual_before_scope':'R346 real builder-finished current pre-observation 3 trees each; not independently immediate post-draw bracket; buildings/workers may differ','actual_after_scope':'R354 actual 5 trees each, 28540 tris, stocks1/4; original leaf color2048 normal512, bark1024×2048 normal512×1024; no full 2K claim','old_tick':a['completion_screenshot']['actual_native_tick'],'new_tick_bracket':[v['actual_pre_tick'],v['actual_post_tick']]})
receipt={'schema':'vc-r354-actual-original-pixel-product-comparison/1','actual_prior_R346_receipt_sha256':sha(old/'receipt.json'),'actual_r354_receipt_sha256':sha(new/'receipt.json'),'actual_full_camera_pose_independently_measured':False,'actual_no_resize_or_redraw':True,'actual_manual_review_required':True,'phone_verified':False,'scopes':scope}
(out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(sha(out/'receipt.json'))
