#!/usr/bin/env python3
"""Optional after a future source-authenticated native masonry bracket only; no fake legacy before."""
import pathlib,hashlib,json,sys
from PIL import Image
D=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);assert not out.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((D/'receipt.json').read_text());assert r['actual_paid_barracks_masonry_bracket_qualified'] and r['actual_authoritative_site_completion_pass'] and r['actual_exact_event_time_debit_seen']
s=r['actual_paid_barracks_masonry_scope'];b=s['actual_before_current_paid_site'];a=s['actual_after_current_paid_site'];assert s['actual_web_observer_present'] and b==a and b['source_triangles']==3252 and len(b['actual_native_current_paid_roles'])==8 and b['site']==r['actual_completed_site_event_time']['id'] and not s['actual_roof_door_iron_window_2k_claim']
scope=s['actual_crop_scope'];box=scope['actual_original_pixel_box'];assert scope['inside_canvas'] and not scope['actual_native_ui_exclusion_overlaps'] and s['actual_same_ground_projection']
raw=D/s['actual_raw_screenshot']['path'];assert sha(raw)==s['actual_raw_screenshot']['sha256'] and s['actual_raw_screenshot']['actual_pixels'];img=Image.open(raw);assert img.size==(1280,720)
out.mkdir();p=out/'actual-authenticated-barracks-wall-and-portal-original-pixels.png';img.crop(box).save(p);r={'schema':'vc-r345-paid-barracks-authentic-masonry-actual-crop/1','actual_same_current_paid_site':b['site'],'actual_original_raw_sha256':sha(raw),'actual_crop_sha256':sha(p),'actual_native_world_projection':scope,'pixel_size':[box[2]-box[0],box[3]-box[1]],'resized':False,'actual_source_triangles':3252,'actual_authentic_old_new_diffuse_normal_arm_pixels':[[512,512,512],[2048,2048,2048]],'actual_no_roof_door_iron_window_hd_claim':True,'actual_old_matching_before_game_raster_available':False,'actual_manual_visual_review_required':True,'phone_verified':False}
(out/'receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(out/'receipt.json'))
