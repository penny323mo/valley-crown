"""Strict source-specific read-only proof gates. No native mutation."""
from pathlib import Path
import math,json
D=Path(__file__).resolve().parent;W=D.parent
MASK={tuple(x) for x in json.loads((D/'verified-house-mask.json').read_text())['offsets']}
def exact_housing_rows(center,rows):
 if not isinstance(center,list) or len(center)!=2 or not all(type(x) is int for x in center) or not isinstance(rows,list) or len(rows)!=13:return False
 if not all(isinstance(p,list) and len(p)==2 and all(type(q) is int for q in p) for p in rows):return False
 return {(p[0]-center[0],p[1]-center[1]) for p in rows}==MASK
def exact_housing_preview(x):
 rows=x.get('actual_native_footprint')
 return x.get('footprint_count')==13 and isinstance(rows,list) and all(isinstance(row,dict) for row in rows) and exact_housing_rows(x.get('cell'),[row.get('cell') for row in rows])
ROLE={
 'timber-frame-house/body_plank':(1,[32],[2048,2048,2048]),
 'R94StaticWoodCombined':(2,[92],[2048,2048,2048]),
 'timber-frame-house/body_oak':(2,[964],[2048,2048,2048]),
 'timber-frame-house/body_stone':(3,[30,60],[2048,2048,2048]),
 'timber-frame-house/body_dressed':(3,[24],[2048,2048,2048]),
 'timber-frame-house/body_daub':(4,[520],[2048,1024,1024])}
def stage_row(q,site):
 s=(q.get('n') or {}).get('r356_native_paid_house_progress') or {}
 if s.get('schema')!='vc-r356-six-current-paid-house-progress/1' or s.get('native_cost_time_footprint_and_query_unchanged') is not True or s.get('actual_raster_verified') is not False or s.get('max_current_houses')!=3:return None
 rows=s.get('actual_current_rows',[])
 if not isinstance(rows,list) or len(rows)>3:return None
 rows=[r for r in rows if r.get('site')==site['id']]
 if len(rows)!=1:return None
 r=rows[0];left=r.get('actual_native_remaining');f=r.get('actual_native_fraction');phase=r.get('actual_current_phase');rows=r.get('actual_authored_visible_roles',[])
 if r.get('cell')!=site['cell'] or r.get('actual_own_visible_only') is not True or r.get('actual_paid_footprint_cells')!=13 or r.get('actual_native_total')!=12 or not isinstance(left,(int,float)) or not math.isfinite(left) or not 0<left<=12.00001 or not isinstance(f,(int,float)) or not math.isfinite(f) or abs(f-max(0.,min(1.,(12-left)/12)))>0.00001 or not isinstance(r.get('actual_partial_donor_scale'),(int,float)) or abs(r['actual_partial_donor_scale']-.2)>.000001:return None
 expected_phase=0 if f<=.00001 else 1 if f<.12 else 2 if f<.55 else 3 if f<.82 else 4
 if phase!=expected_phase or r.get('actual_native_builder_state') not in ('delivery','approaching','working','unassigned') or r.get('actual_native_builder') not in (-1,site['actual_current_visible_assigned_builder']['id']) or r.get('actual_supply_stacks_visible')!=(phase==0) or r.get('actual_plinth_visible')!=(phase in (1,2)):return None
 expected={k for k,v in ROLE.items() if phase>=v[0] and (v[0]!=4 or r.get('actual_original_plaster_bound') is True)}
 if not isinstance(rows,list) or len(rows)!=len(expected) or {u.get('source') for u in rows}!=expected:return None
 for rr in rows:
  ph,tris,maps=ROLE[rr['source']]
  if rr.get('triangles')!=tris or rr.get('actual_bound_map_widths')!=[maps]*len(tris) or not isinstance(rr.get('actual_original_uv_mesh'),str) or not rr['actual_original_uv_mesh']:return None
 if r.get('actual_visible_authored_geometry_phase')!=max([ROLE[k][0] for k in expected],default=0):return None
 return r
def stage_signature(r):
 return {'phase':r['actual_current_phase'],'visible_authored_phase':r['actual_visible_authored_geometry_phase'],'supplies':r['actual_supply_stacks_visible'],'plinth':r['actual_plinth_visible'],'authored_roles':sorted(r['actual_authored_visible_roles'],key=lambda x:x['source']),'plaster_bound':r['actual_original_plaster_bound']}
def eligibility_diagnostic(q,site):
 root=((q.get('n') or {}).get('r301_native_hud') or {}).get('r341_native_house_thatch') or {}
 d=root.get('r355_current_eligibility_diagnostic') or {}
 if d.get('schema')!='vc-r355-current-visible-owned-house-eligibility-diagnostic/1' or d.get('actual_observation_only') is not True or d.get('actual_game_authority_changed') is not False or d.get('actual_max_rows')!=2 or d.get('actual_facility_scan_cap')!=64 or d.get('actual_raster_verified') is not False or d.get('phone_verified') is not False:return None
 rows=d.get('actual_rows') or []
 if len(rows)>2 or d.get('actual_facilities_scanned',65)>64:return None
 site_rows=[x for x in rows if x.get('site')==site['id'] and x.get('actual_owner')==0 and x.get('actual_center_current_visible') is True and isinstance(x.get('first_gate'),str)]
 return {'current_diagnostic':d,'site_row':site_rows[0] if len(site_rows)==1 else {},'actual_roof_binding_not_implied':True}
LEATHER_PINS=['b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8','3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98','8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2bebe83']
def leather_rows(q):
 w=(q.get('n') or {}).get('r316_native_worker_wool') or {};out={};rows=w.get('actual_current_rows',[])
 if not (w.get('schema')=='vc-r316-six-original-authored-worker-wool/1' and w.get('actual_source_authenticated') is True and w.get('source_geometry_sha256')=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca' and w.get('source_native_rig_sha256')=='771eaf071bb0f1b24004383fb05d6aef3a82f33ad277dabf1e768b5bfc341798' and w.get('r355_exact_original_leather_enabled') is True and w.get('r355_exact_original_leather_uploaded')==3 and w.get('r355_exact_original_leather_error')=='' and w.get('full_body_hd_claim') is False and w.get('ready') is True and 0<len(rows)<=3):return out
 for r in rows:
  a=r.get('r355_actual_current_original_leather') or {};height=a.get('actual_projected_height',0)
  if not (a.get('role')=='Leather_Brown' and a.get('actual_source_triangles')==1128 and a.get('actual_original_color_normal_dimensions')==[256,256] and a.get('actual_original_2k_photo_color_normal_rough')==[2048]*3 and a.get('actual_source_sha256')==LEATHER_PINS and a.get('actual_source_uv_same') is True and a.get('actual_original_uv_degenerate_normal_gated')==8 and a.get('actual_same_native_body_skin_animation_tools') is True and r.get('actual_same_skin_and_animation_object') is True and r.get('actual_same_body_pose_and_selection_node') is True and type(r.get('id')) is int and isinstance(height,(int,float)) and height>=18):continue
  # Actor moves/animates. Compare only true stable source/material identity.
  out[r['id']]={k:v for k,v in a.items() if k!='actual_projected_height'}
 return out
PACKED={x['path']:x['sha'] for x in json.loads((W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json').read_text())['actual_packed_remaps_and_imported_dependencies']}
def forest_rows(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};out={}
 if not (len(PACKED)==10 and w.get('r299_source_auth_mode')=='packed_import_and_remap_chain' and w.get('r299_actual_verified_packed_paths')==PACKED and w.get('r299_original_authored_glb_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and w.get('native_geometry_or_economy_changed') is False):return out
 p=w.get('r357_progressive_native_beech') or {}
 if p.get('provisional_is_final_quality') is False and not p.get('platform_memory_or_phone_FPS_claim'):
  for r in p.get('actual_provisional_current_groves',[]):
   if r.get('actual_authored_tree_count')==5 and r.get('actual_authored_triangles')==28540 and r.get('actual_genuine_leaf_color_pixels')==[2048,2048] and r.get('actual_original_leaf_normal_pixels')==[512,512] and r.get('temporary_authored_bark_color_normal_pixels')==[128,256] and r.get('actual_leaf_parts')==5 and r.get('temporary_bark_parts')==10 and r.get('actual_full_footprint_current') is True and r.get('actual_native_resource_mesh_and_query_retained') is True and r.get('finished_materials') is False:
    out[r['stock']]={'stage':'provisional (bark deliberately unresolved)','row':r}
 for r in w.get('actual_current_groves',[]):
  parts=r.get('actual_source_mesh_parts',[]);leaf=[x for x in parts if x.get('actual_source_role')=='beech_leaves_lod2'];bark=[x for x in parts if x.get('actual_source_role')=='beech_bark_lod2']
  if r.get('actual_tree_count')==5 and r.get('actual_triangles')==28540 and r.get('r353_actual_dense_authored_grove') is True and r.get('native_resource_mesh_and_query_retained') is True and r.get('r338_actual_finished_leaf_parts')==5 and r.get('r338_actual_finished_bark_parts')==10 and len(leaf)==5 and len(bark)==10 and all(x.get('actual_map_pixels')==[2048,2048] and x.get('actual_normal_pixels')==[512,512] and x.get('r338_actual_source_luminance_lighting') is True for x in leaf) and all(x.get('actual_map_pixels')==[1024,2048] and x.get('actual_normal_pixels')==[512,1024] and x.get('r338_actual_bark_photo_pbr') is True for x in bark):
   out[r['stock']]={'stage':'mature (mixed native material resolutions, not all 2K)','row':r}
 return out if len(out)<=2 else {}
KEEP_PINS={'wood_color':'90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413','wood_normal':'499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56','wood_arm':'73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2','iron_color':'60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c','iron_normal':'9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7','iron_roughness':'d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138','iron_metalness':'cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4'}
SLATE_PINS={'roof_diff':'5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4','roof_normal':'4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e','roof_arm':'2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193'}
def keep_scope(q):
 k=(q.get('n') or {}).get('r142_native_keep') or {};r=k.get('r351_native_six_keep_wood_iron') or {};rows=r.get('actual_current_four_slots') or []
 ret={'actual_native_binder_readback':r,'wood_iron_qualified':False,'slate_qualified':False,'actual_full_keep_hd_claim':False}
 if not(k.get('actual_visible_detail') is True and k.get('own_seat')==0 and k.get('source_asset_sha256')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k.get('source_triangles')==15600 and k.get('original_visible_query_body_retained') is True and r.get('schema')=='vc-r351-native-six-keep-materials/1'):return ret
 expected={'body_iron':('iron_l1',24,64,17.6945,.28),'portcullis_iron':('iron_l1',60,64,17.5973,.28),'body_wood':('wood_l1',48,128,8.8537,.18),'portcullis_wood':('wood_l1',180,128,8.8538,.18)}
 ok=(r.get('actual_current_wood_triangles')==228 and r.get('actual_current_iron_triangles')==84 and r.get('actual_all_wood_aux_original_2k') is True and r.get('actual_iron_source_four_original_2k') is True and r.get('actual_current_native_map_pins')==KEEP_PINS and r.get('full_keep_2k_claim') is False and len(rows)==4 and {x.get('name') for x in rows}==set(expected))
 if ok:
  for x in rows:
   role,tri,old,rept,mult=expected[x['name']];keys=['wood_color','wood_normal','wood_arm'] if role=='wood_l1' else ['iron_color','iron_normal','iron_roughness','iron_metalness'];repeat=x.get('old_native_uv_repeats');new=x.get('new_native_uv_repeats')
   if not (x.get('role')==role and x.get('triangles')==tri and x.get('original_donor_map_width')==old and x.get('actual_map_widths')==[2048]*len(keys) and x.get('actual_map_sha256')==[KEEP_PINS[key] for key in keys] and x.get('same_native_source_mesh_pose_layers_shadow') is True and isinstance(repeat,(int,float)) and isinstance(new,(int,float)) and math.isfinite(repeat) and math.isfinite(new) and abs(repeat-rept)<=.05*rept and abs(new-repeat*mult)<=.0001):ok=False;break
 ret['wood_iron_qualified']=bool(ok)
 if ok:ret['wood_iron_stable_slots']=sorted(rows,key=lambda z:z['name'])
 s=r.get('r359_current_slate_roof') or {}
 ret['slate_qualified']=bool(s.get('schema')=='vc-r359-native-six-current-original-2k-slate/1' and s.get('actual_original_2k_trio') is True and s.get('actual_role')=='lead_l1' and s.get('actual_triangles')==94 and s.get('original_donor_map_dimensions')==[128,128,128] and s.get('same_native_mesh_pose_layers_shadow') is True and s.get('source_license')=='CC0 1.0' and s.get('actual_current_maps')=={k:{'sha256':v,'width':2048,'height':2048} for k,v in SLATE_PINS.items()})
 if ret['slate_qualified']:ret['slate_stable_maps']=s['actual_current_maps']
 return ret
