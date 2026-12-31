#!/usr/bin/env python3
"""Distinct R379 source correction for R374 incompatible woodland and daylight lanes."""
from pathlib import Path
import hashlib,json,difflib,tempfile,subprocess
D=Path(__file__).resolve().parent;W=D.parent;C=W/'vc-r374-integrated-product-prep';B=W/'vc-r366-integrated-private-source';P=B/'project';F='frontier_r293_six_woodland.gd';V='frontier_r46_parallel_fronts_view.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError('HOLD '+m)
R='fdbc569d93977cb78663a06f215fde38ca0ef6a03083f5628d7f929cfc7ff7d2'
need(sha(C/'source-receipt.json')==R,'exact reviewed R374 hold');r=json.loads((C/'source-receipt.json').read_text());need(sha(C/'candidate'/F)==r['changed_source'][F]['after']=='709b33661d1090ee9943218dad5b9aed69cd6f8f4c557670cbb69676224f7d56' and sha(C/'candidate'/V)==r['changed_source'][V]['after']=='c075a1a2ec210488aa72aaca5eb9a3b5566e2d10be5de2474f4e53dcc8db26fd','exact composed woodland/daylight')
view=(C/'candidate'/V).read_text();before=(P/F).read_text();src=(C/'candidate'/F).read_text();need(sha(P/F)==r['changed_source'][F]['before'],'direct actual R366 base')
for token in ['R368_AMBIENT_COLOR=Color("#c5c9c7")','R368_AMBIENT_ENERGY:=.67','R368_KEY_COLOR=Color("#fff0de")','R368_KEY_ENERGY:=1.04','R368_KEY_ELEVATION:=50.','R368_KEY_SHOULDER:=32.','R368_SHADOW_OPACITY:=.84','R368_SHADOW_BLUR:=1.35','camera.global_transform.basis.z','r368_light_rotation=Vector3(-R368_KEY_ELEVATION,wrapf(camera_yaw+R368_KEY_SHOULDER,-180.,180.),0.)','"actual_current_light_properties_bound":active']:
 need(view.count(token)==1,'exact composed daylight view '+token)
old='const R368_SHADOW_LIGHT_ROTATION:=Vector3(-47.,40.,0.)';new='const R379_DAYLIGHT_ELEVATION:=50.\nconst R379_DAYLIGHT_SHOULDER:=32.';need(src.count(old)==1,'incompatible obsolete fixed old sun constant');target=src.replace(old,new,1)
line='\tif not is_instance_valid(sun) or sun.get_parent()!=v.world or v.r142_light_light_model!=v.sim.get_instance_id() or not sun.shadow_enabled or not sun.rotation_degrees.is_equal_approx(R368_SHADOW_LIGHT_ROTATION) or (sun.light_cull_mask & int(row.layers))==0:'
need(target.count(line)==1,'exact obsolete guard');target=target.replace(line,'\tif not _r379_daylight_current(v,sun) or (sun.light_cull_mask & int(row.layers))==0:',1)
anchor='func _r368_update_native_shadow(v,id:int,row:Dictionary):';need(target.count(anchor)==1,'exact update anchor');helper=(D/'daylight-auth.gdpart').read_text();target=target.replace(anchor,helper+'\n'+anchor,1)
old='\t\tactual=not cells.is_empty() and cells.all(func(c):return _current(v,c))';new='\t\tactual=_r379_daylight_current(v,v.r142_light_sun) and not cells.is_empty() and cells.all(func(c):return _current(v,c))';need(target.count(old)==1,'exact receipt readback');target=target.replace(old,new,1)
# Retain exact swept projection, full cell guards and existing ready/caps.
for fn,next_fn in [('_r368_shadow_projection_cells','_r368_shadow_mode'),('_r368_shadow_mode','_r379_daylight_current')]:
 start='func '+fn;end='func '+next_fn
 if fn=='_r368_shadow_mode':
  a=src.split(start,1)[1].split('func _r368_update_native_shadow',1)[0].split('# Called every refresh',1)[0]
  b=target.split(start,1)[1].split(end,1)[0].split('# Called every refresh',1)[0]
 else:a=src.split(start,1)[1].split(end,1)[0];b=target.split(start,1)[1].split(end,1)[0]
 need(a==b,'exact untouched swept geometry '+fn)
need('R368_SHADOW_LIGHT_ROTATION' not in target and 'R368_SHADOW_MARGIN_M:=1.70' in target and 'R368_MAX_SHADOW_CELLS:=256' in target and target.count('if not _current(v,cell):')==src.count('if not _current(v,cell):'),'full native projection/visibility unchanged')
need(not any(s.startswith(' ') for s in target.splitlines() if s.strip()),'no mixed indentation')
need(not (D/F).exists(),'fresh output');(D/F).write_text(target)
for name,base in [('r379-direct-r366.patch',before),('r379-only-correction.patch',src)]:
 p=D/name;p.write_text(''.join(difflib.unified_diff(base.splitlines(keepends=True),target.splitlines(keepends=True),fromfile='a/'+F,tofile='b/'+F)))
 with tempfile.TemporaryDirectory(dir=D) as t:
  q=Path(t)/F;q.write_text(base)
  for opts,want in [(['--forward'],target),(['-R'],base)]:
   z=subprocess.run(['patch','--batch','--fuzz=0','-p1',*opts,'-i',str(p)],cwd=t,text=True,capture_output=True);need(z.returncode==0 and 'offset' not in z.stdout and 'fuzz' not in z.stdout and q.read_text()==want,'exact reversibility '+name)
rec={'schema':'vc-r379-r374-light-shadow-composition-correction-source-only/1','held_r374_source_receipt_sha256':R,'held_woodland_candidate_sha256':r['changed_source'][F]['after'],'exact_combined_daylight_view_sha256':r['changed_source'][V]['after'],'same_authored_geometry_sweep_native_visibility_and_budget':True,'fixed_camera_native_heading_from_existing_default_match_camera_offset':True,'daylight_view_rotation_composed_from_exact_native_camera_plus_32_at_50_elevation':True,'active_sun_environ_projected_target_and_original_owner_same':True,'full_1_7m_padding_256cell_900scan_57080tri_cap_preserved':True,'old_incompatible_rotation_rejected':True,'direct_actual_r366_before_sha256':r['changed_source'][F]['before'],'changed_source':{F:{'before':r['changed_source'][F]['before'],'after':sha(D/F),'path':str((D/F).relative_to(W)),'patch_sha256':sha(D/'r379-direct-r366.patch'),'exact_forward_inverse':True}},'exact_r374_correction_patch_sha256':sha(D/'r379-only-correction.patch'),'source_only':True,'actual_import':False,'actual_parser':False,'actual_runtime':False,'actual_raster':False,'phone_verified':False,'new_raw':False,'new_uid':False,'hold_reason':'R374 woodland assumed obsolete fixed -47,40,0 while composed daylight uses actual native fixed heading+32, elevation50; no R374 native import/export attempted'};(D/'source-receipt.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print('R379 EXACT CORRECTION SOURCE ONLY',sha(D/'source-receipt.json'),sha(D/F))
