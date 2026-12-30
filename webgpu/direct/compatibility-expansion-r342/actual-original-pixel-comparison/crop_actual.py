from PIL import Image
import json,hashlib,pathlib
out=pathlib.Path(__file__).resolve().parent; W=out.parent; new=W/'vc-r342-six-house-roof-browser-proof';old=W/'vc-r341-six-barracks-training-browser-proof'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((new/'receipt.json').read_text()); prior=json.loads((old/'receipt.json').read_text())
assert sha(new/'receipt.json')=='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9'
assert sha(old/'receipt.json')=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6'
def crop(src,h,box,fn):
 assert sha(src)==h
 im=Image.open(src); assert im.size==(1280,720) and im.format=='PNG'
 dest=out/fn; region=im.crop(box)
 if dest.exists(): assert Image.open(dest).tobytes()==region.tobytes()
 else: region.save(dest)
 return {'source':str(src.relative_to(W)),'source_sha256':h,'box':box,'output_sha256':sha(dest),'output':fn,'original_pixels':True,'resized':False}
openp=new/'actual-next-six-opening-1280x720.png';later=new/'actual-next-six-later-art-1280x720.png';prev=old/'actual-next-six-opening-1280x720.png'
b=r['receipts']['actual_six_native_active'];c=r['receipts']['actual_later_art_before'];before=prior['receipts']['actual_six_native_active']
s=lambda a,b:a['n']['ground']==b['n']['ground'] and a['n']['viewport']==b['n']['viewport'] and a['canvas']['backing']==b['canvas']['backing']==[1280,720]
assert s(b,c) and s(before,b)
treebox=[681,473,802,621]
tree={'scope':'Same private R342 real opening fallback to later native beech, exact fixed coordinates; no full pose claim, unit placement and building preview changed; post-draw bracket of later screenshot did not pass','same_native_ground_projection':s(b,c),'same_full_camera_pose_independently_measured':False,'before_native_tick':3,'before_qualified_tick_bracket':[3,19],'after_pre_native_tick':118,'after_draw_bracket_qualified':False,'after_native_source_material_ready':c['n']['r293_native_woodland']['r338_native_beech_depth']['actual_source_material_ready'],'after_native_current_groves':len(c['n']['r293_native_woodland']['actual_current_groves']),'before':crop(openp,r['screenshot']['sha256'],treebox,'tree-opening-fallback-r342-tick3.png'),'after':crop(later,r['actual_later_art_screenshot']['sha256'],treebox,'tree-later-beech-r342-pretick118.png')}
dockbox=[1095,615,1275,714]
def row(q): return next(x for x in q['n']['r301_native_hud']['actual_native_buttons'] if x['name']=='CompactGridReopen')
dold=row(before); dnew=row(b)
dock={'scope':'R341 versus R342 real native opening collapsed dock at same coordinates and same native projection; no full pose claim; actual button width mapped from native receipt; actual opened command behavior confirmed','same_native_ground_projection':s(before,b),'same_full_camera_pose_independently_measured':False,'before_native_tick':before['r']['tick'],'after_native_tick':b['r']['tick'],'before_native_css_hit_size':dold['actual_css_hit_size'],'after_native_css_hit_size':dnew['actual_css_hit_size'],'actual_button_width_reduction_pct':100*(1-dnew['actual_css_hit_size'][0]/dold['actual_css_hit_size'][0]),'before':crop(prev,prior['screenshot']['sha256'],dockbox,'dock-before-r341-opening.png'),'after':crop(openp,r['screenshot']['sha256'],dockbox,'dock-after-r342-opening.png')}
result={'schema':'vc-r342-actual-opening-dock-and-fallback-beech-original-crop/1','raw_hold_receipt_sha256':sha(new/'receipt.json'),'prior_hold_receipt_sha256':sha(old/'receipt.json'),'source_raster':[1280,720],'no_interpolation_no_redraw':True,'tree':tree,'dock':dock,'actual_roof_render_verified':False,'phone_verified':False}
f=out/'receipt.json';assert not f.exists();f.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(f)); print(json.dumps(result))
