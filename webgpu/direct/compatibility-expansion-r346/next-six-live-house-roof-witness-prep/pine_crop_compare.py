#!/usr/bin/env python3
"""After actual qualified next R346 frame only; compare matched fallback stock and fixed raw pixels."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys
W=Path(__file__).resolve().parent.parent;old=W/'vc-r342-six-house-roof-browser-proof';new=Path(sys.argv[1]);out=Path(sys.argv[2]);assert not out.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((old/'receipt.json').read_text());b=json.loads((new/'receipt.json').read_text());assert sha(old/'receipt.json')=='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9'
assert b['source_sha256']=='3f94475c5d98a7d53ae136e52a9d9b8873ba6421e492c52779f9334a1b9b54c2' and b['import_sha256']=='7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415'
assert a['actual_opening_pine_fallback_bracket_qualified'] and b['actual_screenshot_pass'] and b['actual_R343_pine_non_emissive_opening_bracket_qualified'] and b['actual_R343_pine_non_emissive_opening_scope']['actual_same_R342_ground_projection']
raw1=old/a['screenshot']['path'];raw2=new/b['screenshot']['path']
assert sha(raw1)==a['screenshot']['sha256']=='583f47396aeaf979178363ef9183f6e8046b6db9e3297016098a45ba334454c2' and sha(raw2)==b['screenshot']['sha256']
before=a['actual_opening_pine_fallback_pre_native']['actual_current_fallback_rows'];after=b['actual_R343_pine_non_emissive_opening_scope']['actual_native_pre']['actual_current_rows']
assert {x['stock'] for x in before}=={x['stock'] for x in after}=={1,4}
box=[681,473,802,621];out.mkdir();files={}
for p,n in [(raw1,'before-R342-fallback-original-pixels.png'),(raw2,'after-R346-nonemissive-fallback-original-pixels.png')]:
 im=Image.open(p);assert im.size==(1280,720) and im.format=='PNG'
 im.crop(box).save(out/n);files[n]=sha(out/n)
receipt={'schema':'vc-r346-original-pixel-fallback-light-comparison/1','pixel_box':box,'pixel_size':[121,148],'resized':False,'actual_same_native_ground_projection':True,'actual_full_camera_pose_independently_measured':False,'actual_same_stocks':[1,4],'actual_old_raw_sha256':sha(raw1),'actual_new_raw_sha256':sha(raw2),'actual_old_source_frame_ticks':a['screenshot']['actual_native_tick_bracket'],'actual_new_source_frame_ticks':b['screenshot']['actual_native_tick_bracket'],'actual_same_native_pine_source_crop_836x1708':True,'actual_no_native_albedo_or_alpha_change':True,'actual_new_source_native_emission_multiplier':0,'actual_manual_visual_review_required':True,'phone_verified':False,'files':files}
(out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(sha(out/'receipt.json'))
