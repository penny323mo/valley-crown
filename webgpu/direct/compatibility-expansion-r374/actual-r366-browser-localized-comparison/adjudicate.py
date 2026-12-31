#!/usr/bin/env python3
"""Compare genuine prior R361/native R366 opening pixels and paid building, only post-actual witness. Never resize or synthesize game imagery."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent
sys.path.insert(0,str(W/'vc-r367-six-site-fog-witness-correction-prep'))
from capture_once import terrain,cartway,same_projection,fixed_crop_clear,barracks_masonry_crop,exact_compact_barracks_rows
CAP=[1280,720]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(z,m):
 if not z:raise ValueError(m)
def crop(folder,row,box,name):
 p=folder/row['path'];need(sha(p)==row['sha256'] and row['actual_pixels'] and row['raster']==CAP,'exact actual original PNG receipt')
 with Image.open(p) as im:
  need(list(im.size)==CAP and im.format=='PNG','original raster')
  need(all(type(x) is int for x in box) and 0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1],'exact inside crop')
  dst=D/name;need(not dst.exists(),'refuse overwrite existing proof');cut=im.crop(box).convert('RGB');cut.save(dst)
 return {'raw':str(p.relative_to(W)),'raw_sha256':sha(p),'path':dst.name,'sha256':sha(dst),'original_box':box,'original_size':list(cut.size),'no_resize_or_redraw':True}
def montage(rows,labels,name):
 imgs=[Image.open(D/x['path']).convert('RGB') for x in rows]; w=sum(i.width for i in imgs)+12*(len(imgs)+1);h=max(i.height for i in imgs)+48
 out=Image.new('RGB',(w,h),(22,28,27));d=ImageDraw.Draw(out);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);x=12
 for label,img in zip(labels,imgs):
  d.text((x,8),label,fill=(240,233,218),font=font);out.paste(img,(x,34));x+=img.width+12
 p=D/name;need(not p.exists(),'refuse montage overwrite');out.save(p)
 return {'path':p.name,'sha256':sha(p),'dimensions':list(out.size),'actual_source_pixels_unresized':True,'labels_outside_game_pixels':True}
def fresh(q):
 return bool(q.get('active') and q.get('canvas',{}).get('visible') and q['canvas']['gl']['notLost'] and q['canvas']['backing']==CAP and q['canvas']['rect']==[0,0,*CAP] and all(0<=q[k]<=1500 for k in ('sixAge','routeAge')) and 0<=q['draw']['age']<=1500 and q['draw']['count']>0 and q['r']['model_instance']==q['n']['actual_model_instance'] and q['r']['epoch']==q['n']['route_epoch'] and not q['sw'])
def bracket(r):
 s=r['screenshot'];need(s['qualified'] and r['actual_screenshot_pass'],'genuine opening bracket required');pre,post=s['actual_native_tick_bracket'];p=r['receipts']['actual_six_native_active'];need(p['r']['tick']==pre and fresh(p),'exact opening pre readback')
 rows=[v for v in r['receipts'].values() if isinstance(v,dict) and isinstance(v.get('r'),dict) and v['r'].get('tick')==post and fresh(v) and v['draw']['count']>p['draw']['count'] and v['r']['model_instance']==p['r']['model_instance'] and v['r']['epoch']==p['r']['epoch'] and same_projection(p,v)]
 need(bool(rows),'actual compatible post native/draw observer absent');return p,rows[0]
def main():
 B=W/sys.argv[1];prior=W/'vc-r361-six-paid-house-stages-browser-proof';bp=B/'receipt.json';op=prior/'receipt.json'
 need(sha(op)=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9','exact prior actual receipt')
 r,o=read(bp),read(op)
 need(r['actual_browser_run'] and r['private'] and not r['public'] and not r['phone_verified'] and r['schema']=='vc-r366-live-native-compact-barracks-train-scout/1' and r['source_sha256']=='d8d7d45428fb4d9512064ba65d1345d4fe616d5a71d4b027f2cf77418f0c5d38' and r['import_sha256']=='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db' and isinstance(r.get('elapsed_seconds'),(float,int)),'fresh completed R366 actual proof required')
 result={'schema':'vc-r374-actual-r366-localized-product-comparison/1','actual_receipt_sha256':sha(bp),'prior_actual_receipt_sha256':sha(op),'actual_gameplay_pass':r['pass'],'actual_failure':r.get('failure'),'phone_verified':False,'actual_no_resize_or_redraw_of_game_pixels':True}
 try:
  a,b=bracket(o);c,e=bracket(r);box=[815,115,1215,275];need(all(same_projection(a,z) and fixed_crop_clear(z,box) for z in (a,b,c,e)),'cross-release same ground projection and native UI-clear crop required')
  old=o['screenshot'];current=r['screenshot'];rows=[crop(prior,old,box,'ground-R361-before-original.png'),crop(B,current,box,'ground-R366-after-original.png')]
  now=terrain(c) and terrain(e);cart=cartway(c) and cartway(e)
  result['actual_ground']={'actual_same_native_ground_projection':True,'actual_same_full_camera_pose_independently_measured':False,'old_native_tick_bracket':[a['r']['tick'],b['r']['tick']],'new_native_tick_bracket':[c['r']['tick'],e['r']['tick']],'actual_R366_original_diffuse_normal_shader_runtime_bracket':now,'actual_R366_cartway_runtime_bracket':cart,'actual_R366_roughness_map_bound':False,'crops':rows,'montage':montage(rows,['R361: previous grass/cartway','R366: revised grass/cartway'],'ground-comparison.png')}
 except Exception as exc:result['actual_ground_hold']=repr(exc)
 try:
  p=r['actual_r312_paid_site_event_time'];site=p['native_site'];need(r['actual_paid_barracks_dispatch_pass'] and r['actual_exact_event_time_debit_seen'] and site['kind']=='barracks' and site['owner']==0 and site['native_cost_spec']==[0,70,0] and exact_compact_barracks_rows(site['cell'],site['footprint']),'exact paid 19-cell human barracks evidence')
  names=[('foundation_screenshot','actual_native_barracks_builder_current','barracks-foundation-original.png','Paid foundation'),('progress_screenshot','actual_current_barracks_builder_progress','barracks-progress-original.png','Construction progress'),('completion_screenshot','actual_native_barracks_builder_work_finished','barracks-finished-original.png','Builder finished')]
  samples=[]
  for pic,k,filename,label in names:
   if pic not in r or k not in r['receipts']:continue
   q=r['receipts'][k];s=r[pic]
   if not (fresh(q) and s['actual_native_tick']==q['r']['tick']):continue
   box=barracks_masonry_crop(q,site)['actual_original_pixel_box']
   if not fixed_crop_clear(q,box):continue
   if samples and not(same_projection(samples[0][0],q) and samples[0][3]==box):continue
   samples.append((q,s,filename,box,label))
  need(len(samples)>=2,'two same projection unobscured genuine construction captures required')
  rows=[crop(B,s,box,filename) for q,s,filename,box,label in samples]
  result['actual_barracks_paid_site']={'site':site['id'],'actual_paid_wood':70,'actual_same_ground_projection':True,'actual_strict_completed_site_inspection':r['actual_authoritative_site_completion_pass'],'actual_roof_door_2k_bracket_qualified':r.get('actual_R366_paid_barracks_roof_door_bracket_qualified',False),'actual_whole_building_2k_claim':False,'crops':rows,'montage':montage(rows,[label+' / '+str(q['r']['tick']) for q,s,filename,box,label in samples],'barracks-comparison.png')}
 except Exception as exc:result['actual_barracks_hold']=repr(exc)
 p=D/'receipt.json';need(not p.exists(),'preserve original receipts');p.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(p));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
