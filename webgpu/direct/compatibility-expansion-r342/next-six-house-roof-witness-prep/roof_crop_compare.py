#!/usr/bin/env python3
"""After actual proof only: original-pixel comparison. Different location never treated as exact matched pose."""
import hashlib,json,pathlib,sys
from PIL import Image
D=pathlib.Path(__file__).resolve().parent; W=D.parent
new=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); assert not out.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=W/'vc-r330-six-gameplay-first-browser-proof'; oldr=old/'receipt.json'; oldp=old/'actual-r330-six-builder-work-finished-1280x720.png'
assert sha(oldr)=='49d28f20158e4fbaa06db097164301bd0d5709ebce08a0cc8db23f0ccceb8050' and sha(oldp)=='fdbc75e24a1bf485f384feb2f45d8b8472560e4c52b6ccd8df0d326a5665ab66'
a=json.loads(oldr.read_text()); b=json.loads((new/'receipt.json').read_text()); assert b['actual_roof_same_paid_site_proof_pass'];r=b['actual_roof_screenshot']; n=new/r['path']; assert sha(n)==r['sha256'] and r['actual_pixels'] and r['actual_post_draw_bracket_qualified']
site=a['actual_completed_site_event_time']; assert site['cell']==[42,-106] and site['kind']=='housing' and site['footprint_count']==13 and site['done'] and site['owner']==0
q=a['receipts']['actual_native_builder_work_finished'];g=q['n']['ground'];v=q['r']['viewport'];c=q['canvas']['rect'];cell=site['cell'];p=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)];cx,cy=[round(c[i]+(p[i]-v[i])*c[i+2]/v[i+2]) for i in range(2)];box=[cx-82,cy-105,cx+82,cy+56]
scope=r['actual_crop_scope']; nb=scope['actual_original_pixel_box']; assert scope['inside_canvas'] and not scope['actual_native_ui_exclusion_overlaps'] and 0<=box[0]<box[2]<=1280 and 0<=box[1]<box[3]<=720
assert [box[2]-box[0],box[3]-box[1]]==[nb[2]-nb[0],nb[3]-nb[1]]==[164,161]
out.mkdir();files={}
for path,rect,name in [(oldp,box,'before-original-pixels.png'),(n,nb,'after-original-pixels.png')]:
 im=Image.open(path);assert im.size==(1280,720);im.crop(rect).save(out/name);files[name]=sha(out/name)
same_cell=scope['cell']==cell
receipt={'schema':'vc-r342-house-roof-original-pixel-comparison/1','actual_old_native_cell':cell,'actual_new_native_cell':scope['cell'],'same_cell':same_cell,'same_crop_coordinates':box==nb,'actual_same_ground_projection':r.get('actual_same_R330_opening_ground_projection',False),'old_box':box,'new_box':nb,'actual_old_raw_sha256':sha(oldp),'actual_new_raw_sha256':sha(n),'pixel_size':[164,161],'resized':False,'actual_matching_pose_unverified_until_manual_review':True,'position_label':'same native cell' if same_cell else 'different placement, translated crops; not same position or exact matched pose','files':files,'manual_review_required':True,'phone_verified':False}
(out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(sha(out/'receipt.json'))
