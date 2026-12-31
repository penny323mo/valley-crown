#!/usr/bin/env python3
"""Unresized source-raster crops only, after one actual run. Never synthesize pixels."""
from pathlib import Path
from PIL import Image
import argparse, hashlib, json, math
D=Path(__file__).resolve().parent; W=D.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
CAP=[1280,720]
a=argparse.ArgumentParser();a.add_argument('proof',type=Path);a.add_argument('out',type=Path);a=a.parse_args()
p=a.proof/'receipt.json';r=read(p);assert r['actual_browser_run'] and r['private'] and not r['public'] and not r['phone_verified'] and r.get('elapsed_seconds')
oldp=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';old=read(oldp);assert sha(oldp)=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e'
output={'schema':'vc-r368-actual-source-raster-local-comparison/1','current_receipt_sha256':sha(p),'prior_actual_R354_receipt_sha256':sha(oldp),'actual_no_resize_or_redraw':True,'actual_full_camera_pose_independently_measured':False,'phone_verified':False,'parts':[]}
def raw(src,row):
 x=src/row['path'];assert sha(x)==row['sha256'] and row['raster']==CAP and row['actual_pixels'];im=Image.open(x);assert im.format=='PNG' and list(im.size)==CAP;return x,im
def valid_box(box):return isinstance(box,list) and len(box)==4 and all(type(z) is int for z in box) and 0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1]
def clear(q,box):
 assert q['canvas']['rect']==[0,0,*CAP] and q['canvas']['backing']==CAP
 v=q['r']['viewport'];assert len(v)==4 and v[2]>0 and v[3]>0
 for x,y,w,h in q['n'].get('world_input_exclusions',[]):
  b=[(x-v[0])*CAP[0]/v[2],(y-v[1])*CAP[1]/v[3],(x+w-v[0])*CAP[0]/v[2],(y+h-v[1])*CAP[1]/v[3]]
  if min(b[2],box[2])>max(b[0],box[0]) and min(b[3],box[3])>max(b[1],box[1]):return False
 return True
def same(q,z):return q['n']['ground']==z['n']['ground'] and q['n']['viewport']==z['n']['viewport'] and q['canvas']['backing']==z['canvas']['backing']==CAP

def crop(src,row,box,name):
 assert valid_box(box);x,im=raw(src,row);a.out.mkdir(exist_ok=True,parents=True);dest=a.out/name;assert not dest.exists();im.crop(tuple(box)).save(dest)
 return {'raw_path':str(x),'raw_sha256':row['sha256'],'path':dest.name,'crop_sha256':sha(dest),'original_coordinates':box,'source_dimensions':CAP,'crop_dimensions':[box[2]-box[0],box[3]-box[1]],'no_resize':True}

# House sequence: strict native same site with real phase-bracketed raw images.
if r.get('actual_gameplay_house_completed_pass'):
 rows=[(f"phase-{s['phase']}",s) for s in r.get('actual_R356_stage_samples',[]) if s.get('actual_post_draw_bracket_qualified')]
 roof=r.get('actual_roof_screenshot')
 if roof and r.get('actual_roof_binding_bracket_qualified'):rows.append(('completed-roof',roof))
 if len(rows)>=2:
  s0=rows[0][1];box=s0['actual_crop_scope']['actual_original_pixel_box'];scope=s0['actual_crop_scope'];projection=[s0['actual_native_ground_projection'],s0['actual_native_viewport'],s0['actual_canvas_backing']]
  same_rows=[]
  for label,s in rows:
   c=s['actual_crop_scope']
   if c['actual_original_pixel_box']==box and c['cell']==scope['cell'] and c['inside_canvas'] and not c['actual_native_ui_exclusion_overlaps'] and [s['actual_native_ground_projection'],s['actual_native_viewport'],s['actual_canvas_backing']]==projection:same_rows.append((label,s))
  if len(same_rows)>=2:
   output['parts'].append({'scope':'same paid house, actual naturally observed current phase brackets; no historical/preview pixels','actual_same_native_ground_projection':True,'cell':scope['cell'],'comparison':[dict(crop(a.proof,s,box,label+'.png'),label=label) for label,s in same_rows]})
# Compare only actual later same-source evidence to the exact old material HOLD frame.
o=old['actual_R354_product_visual'];n=r.get('actual_later_art_screenshot',{});k=r.get('actual_R360_keep_material_scope',{});q0=old['receipts']['actual_R354_product_visual_before'];q1=old['receipts']['actual_R354_product_visual_after'];q2=r.get('receipts',{}).get('actual_later_art_before');q3=r.get('receipts',{}).get('actual_later_art_after')
if q2 and q3 and o['actual_post_draw_bracket_qualified'] and n.get('actual_post_draw_bracket_qualified') and all(same(q0,z) for z in (q1,q2,q3)):
 if k.get('actual_wood_iron_bracket_qualified') or k.get('actual_slate_bracket_qualified'):
  box=o['actual_keep_crop_box']
  if all(clear(z,box) for z in (q0,q1,q2,q3)):
   output['parts'].append({'scope':'R354 actual timber/iron bound HOLD versus current actual material bracket; native identical ground projection, visual difference may include other actors','actual_same_native_ground_projection':True,'new_wood_iron_bound':k.get('actual_wood_iron_bracket_qualified'), 'new_slate_bound':k.get('actual_slate_bracket_qualified'),'comparison':[dict(crop(oldp.parent,o,box,'keep-before-original.png'),label='R354 before'),dict(crop(a.proof,n,box,'keep-after-original.png'),label='new actual successor after')]})
# Never issue an invented comparison on missing valid pixels; record precise absence.
if not output['parts']:output['HOLD']='No independently qualified same-projection local before/after pair; retain all original raw captures and report only verified scope.'
a.out.mkdir(exist_ok=True,parents=True);f=a.out/'receipt.json';assert not f.exists();f.write_text(json.dumps(output,sort_keys=True,indent=2)+'\n'); print(sha(f));print(json.dumps([x['scope'] for x in output['parts']]))
