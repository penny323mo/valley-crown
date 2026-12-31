#!/usr/bin/env python3
"""Future separately sealed one private six-player Web session, existing native HUD worker shortcut, genuine paid gameplay. Source only. No replay."""
import argparse,base64,hashlib,json,math,os,pathlib,shutil,tempfile,threading,time,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
CAP=[1280,720]
COMPACT_BARRACKS_OFFSETS={(0, 2), (1, 0), (-1, -1), (-2, 1), (-1, 1), (0, -1), (0, -2), (0, 1), (2, -2), (2, -1), (-2, 0), (-1, 0), (-2, 2), (0, 0), (1, 1), (2, 0), (1, -2), (1, -1), (-1, 2)}
def exact_compact_barracks_rows(center, rows):
 if not isinstance(center,list) or len(center)!=2 or not all(type(q) is int for q in center) or not isinstance(rows,list) or len(rows)!=19:return False
 if not all(isinstance(p,list) and len(p)==2 and all(type(q) is int for q in p) for p in rows):return False
 return {(p[0]-center[0],p[1]-center[1]) for p in rows}==COMPACT_BARRACKS_OFFSETS
def exact_compact_barracks_preview(x):
 rows=x.get('actual_native_footprint')
 return x.get('footprint_count')==19 and isinstance(rows,list) and all(isinstance(row,dict) for row in rows) and exact_compact_barracks_rows(x.get('cell'),[row.get('cell') for row in rows])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def fresh(x):return isinstance(x,(float,int)) and 0<=x<=1500
def ident(q):r=q['r'];return [r.get('scene_instance'),r.get('model_instance'),r.get('epoch')]
def base(q,m,route_fresh=True):
 r=q.get('r') or {};b=q.get('boot') or {};c=q.get('canvas') or {};ad=b.get('actualPackAdoption') or {}
 return b.get('booted') is True and r.get('schema')=='vc-r222-private-native-duel-route/1' and r.get('private') is True and r.get('public') is False and r.get('native_canvas_only') is True and r.get('native_duel_command_host') is False and r.get('web_admission')==[2,4,6] and (not route_fresh or fresh(q.get('routeAge'))) and not r.get('pending') and c.get('visible') and c.get('backing')==CAP and c.get('rect')==[0,0,*CAP] and not q.get('sw') and ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path']
def point(q,p):
 v=q['r']['viewport'];c=q['canvas']['rect'];return [c[0]+(p[0]-v[0])*c[2]/v[2],c[1]+(p[1]-v[1])*c[3]/v[3]]
def button(q,action):
 b=next((x for x in q['r']['buttons'] if x['action']==action),None)
 if not b:return None
 x,y,w,h=b['clip'];v=q['r']['viewport']
 if not all(math.isfinite(k) for k in (x,y,w,h)) or x<v[0] or y<v[1] or x+w>v[0]+v[2]+.01 or y+h>v[1]+v[3]+.01 or w*CAP[0]/v[2]<44 or h*CAP[1]/v[3]<44:return None
 return point(q,[x+w/2,y+h/2])
def hub(q,m,chosen,action=None):
 if not base(q,m):return False
 r=q['r'];t=r.get('title_modes') or {};o=r.get('title_observation') or {};rows=r.get('buttons') or []
 return r.get('state')=='hub' and r.get('current_count')==4 and o.get('schema')=='vc-r222-live-concrete-native-title/1' and o.get('actual_observed_script')==o.get('actual_expected_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(o.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and t.get('actual_router_admitted_modes')==[2,4,6] and t.get('actual_selected_count')==chosen and t.get('actual_layout_hold') is False and len(rows)==4 and {x.get('action') for x in rows}=={'mode_2','mode_4','mode_6','start_selected'} and all(x.get('actual_exact_connected_callback') is True and x.get('pressed_connections')==1 for x in rows) and sum(x.get('actual_selected') is True for x in rows)==1 and next(x for x in rows if x.get('actual_selected'))['action']=='mode_'+str(chosen) and next(x for x in rows if x['action']=='start_selected').get('actual_selected_count')==chosen and (action is None or button(q,action) is not None)
def r328_route_observation(q):
 r=(q.get('r') or {});n=q.get('n') or {};d=r.get('r328_current_route_observation') or {}
 ok=bool(d.get('actual_no_cached_timestamp_refresh') is True and isinstance(d.get('actual_exact_six_frame_callback'),bool) and d.get('native_publication_minimum_interval_ms')==350 and isinstance(d.get('actual_native_sample_started_ms'),(float,int)) and isinstance(d.get('actual_native_sample_finished_ms'),(float,int)) and d['actual_native_sample_started_ms']==r.get('native_observed_ms') and d['actual_native_sample_finished_ms']>=d['actual_native_sample_started_ms'] and r.get('model_instance')==n.get('actual_model_instance') and r.get('epoch')==n.get('route_epoch') and fresh(q.get('routeAge')) and fresh(q.get('sixAge')))
 return {'actual_current_route_publication_qualified':ok,'actual_route_age_ms':q.get('routeAge'),'actual_six_age_ms':q.get('sixAge'),'actual_compact_age_ms':q.get('compactAimAge'),'actual_route_tick':r.get('tick'),'actual_native_six_tick':n.get('tick'),'native':d}
def active(q,m,same=None):
 c=q.get('canvas') or {};g=q.get('draw') or {};gl=c.get('gl') or {}
 return base(q,m) and q.get('active') is True and (same is None or ident(q)==same) and gl.get('notLost') and gl.get('buffer')==CAP and g.get('count',0)>0 and fresh(g.get('age')) and not q.get('oldFour') and not q.get('oldDuel')
def actor_selected(q,m,same,actor,kind):
 return active(q,m,same) and q['r'].get('input_allowed') is True and q['n'].get('input_allowed') is True and q['n'].get('picked')==[actor] and len(q['r'].get('own_selected',[]))==1 and q['r']['own_selected'][0].get('id')==actor and q['r']['own_selected'][0].get('own') is True and q['r']['own_selected'][0].get('kind')==kind
def worker_selected(q,m,same,actor):return actor_selected(q,m,same,actor,'worker')
def compact_selected(q,m,same,actor):
 a=q.get('compactAim') or {};r=q.get('r') or {};n=q.get('n') or {}
 return worker_selected(q,m,same,actor) and a.get('schema')=='vc-r289-native-current-touch-aim/1' and a.get('model')==same[1] and a.get('route_epoch')==same[2] and a.get('picked')==[actor] and a.get('pending')=='' and fresh(q.get('compactAimAge')) and abs(a.get('tick',-100000)-r.get('tick',0))<=5 and abs(a.get('tick',-100000)-n.get('tick',0))<=5
def spear_compact_selected(q,m,same,actor):
 a=q.get('compactAim') or {};r=q.get('r') or {};n=q.get('n') or {}
 return actor_selected(q,m,same,actor,'spear') and a.get('schema')=='vc-r289-native-current-touch-aim/1' and a.get('model')==same[1] and a.get('route_epoch')==same[2] and a.get('picked')==[actor] and a.get('pending')=='' and fresh(q.get('compactAimAge')) and abs(a.get('tick',-100000)-r.get('tick',0))<=5 and abs(a.get('tick',-100000)-n.get('tick',0))<=5
def woodland_auth(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};ref=read(W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json')
 expected={x['path']:x['sha'] for x in ref['actual_packed_remaps_and_imported_dependencies']}
 return len(expected)==10 and w.get('r299_actual_verified_packed_paths')==expected and w.get('r299_source_auth_mode')=='packed_import_and_remap_chain' and w.get('r299_original_authored_glb_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and w.get('r299_actual_raw_glb_verified') is False and w.get('r299_web_raw_glb_verified') is False
def hud(q):
 h=(q.get('n') or {}).get('r301_native_hud') or {};rows=h.get('actual_native_buttons') or [];safe=h.get('actual_safe_rect') or [];scale=h.get('actual_css_scale')
 geometry=h.get('schema')=='vc-r301-six-native-field-hud/1' and h.get('actual_mounted') is True and h.get('actual_css_measurement') is True and isinstance(scale,(int,float)) and scale>0 and h.get('actual_all_visible_44css_targets') is True and h.get('actual_geometry_hold') is False and h.get('actual_all_native_pressed_signals_unchanged') is True and all(h.get(x) is True for x in ('actual_original_command_grid','actual_original_minimap','actual_original_pause','actual_city_actions_remain_native')) and len(rows)>0 and len(safe)==4 and h.get('actual_raster_verified') is False and h.get('phone_verified') is False
 if geometry:
  sx,sy,sw,sh=safe
  for row in rows:
   r=row.get('actual_rect') or [];p=row.get('actual_css_hit_size') or [];l=row.get('actual_logical_hit_size') or []
   if not (len(r)==4 and len(p)==len(l)==2 and all(math.isfinite(z) for z in r+p+l) and r[0]>=sx-.01 and r[1]>=sy-.01 and r[0]+r[2]<=sx+sw+.01 and r[1]+r[3]<=sy+sh+.01 and min(p)>=43.99 and all(abs(x-y*scale)<=.05 for x,y in zip(p,l)) and row.get('actual_inside_safe') is True and row.get('actual_44css_target_verified') is True and row.get('actual_native_pressed_signals_unchanged') is True):geometry=False;break
 assets=read(W/'vc-r301-six-native-hud-prep/receipt.json')['licensed_existing_portrait_assets'];pinned={'res://'+x['path']:x['actual_decoded_pixels'] for x in assets if x.get('role') and x.get('source_existing_rendered_role_portrait')}
 actual=[x for x in rows if x.get('actual_icon_source') in pinned and x.get('actual_icon_size')==pinned[x['actual_icon_source']]]
 return bool(geometry),actual
def terrain(q):
 g=(q.get('n') or {}).get('r142_native_ground') or {}
 return g.get('schema')=='vc-r142-six-native-2k-ground/1' and all(g.get(k) is True for k in ('actual_bound','actual_same_native_mesh_and_transform','actual_native_hex_mask','r289_actual_photo_parity')) and g.get('r289_actual_source_manifest_sha256')=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf' and g.get('r289_actual_layout_identity')=='v218_parallel_fronts_equal_service_geometry_v1' and g.get('r289_actual_road_mask_dimensions')==[674,674] and g.get('actual_mask_dimensions')==[337,337] and g.get('r289_actual_diffuse_and_normal_width')==[2048,2048] and g.get('actual_diffuse_dimensions')==[2048,2048] and g.get('actual_normal_dimensions')==[2048,2048] and g.get('source_shader_sha256')=='f6a07564ce0c7dd25b592e61d8454d97f8f78ff7bbe7c591e8e7fa98c3084a3a' and g.get('r366_actual_original_scan_relief_bound') is True and g.get('r366_original_diffuse_normal_dimensions')==[2048,2048] and g.get('r366_original_roughness_map_bound') is False and g.get('r366_terrain_geometry_changed') is False and g.get('source_normal_sha256')==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'] and g.get('actual_height_or_query_changed') is False and g.get('actual_raster_verified') is False and g.get('actual_primary_routes')==18 and isinstance(g.get('actual_native_home_feeders'),int) and g['actual_native_home_feeders']>0 and g.get('r289_original_roughness_map_bound') is False
def cartway(q):
 g=(q.get('n') or {}).get('r142_native_ground') or {}
 return terrain(q) and g.get('r331_actual_cartway_channels_bound') is True and g.get('r331_actual_cartway_mask_dimensions')==[674,674] and g.get('r331_actual_primary_track_writes',0)>0 and g.get('r331_actual_feeder_track_writes',0)>0 and g.get('r331_actual_world_track_centres_m')==[-.62,.62] and g.get('r331_original_photo_diffuse_normal_reused') is True and g.get('r331_new_roughness_map_claim') is False

def pine_fallback(q):
 p=(q.get('n') or {}).get('r293_native_woodland',{}).get('r332_native_pine_fallback') or {};rows=p.get('actual_current_fallback_rows') or []
 return p.get('schema')=='vc-r332-six-original-pine-alpha-aware-fallback/1' and p.get('actual_exact_original_source_verified') is True and p.get('actual_raw_source_sha256')=='2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4' and p.get('actual_derived_mip_sha256')=='a597c33c593fff8aa2233e60ff4ac59909c9e18c34ede9165051eb0c9cfb5b11' and p.get('source_crop_from_4k_no_upscale') is True and p.get('2k_fallback_claim') is False and p.get('native_alpha_to_coverage_claim') is False and p.get('actual_raster_verified') is False and 0<len(rows)<=2 and all(x.get('actual_same_native_mesh_pose_layers') is True and x.get('actual_source_crop_dimensions')==[836,1708] and x.get('actual_derived_mip_levels')==11 and abs(x.get('actual_existing_alpha_threshold',0)-.19)<.0001 for x in rows)
def woodland(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};groves=w.get('actual_current_groves',[]);m=w.get('actual_source_leaf_mips') or {}
 if not (woodland_auth(q) and w.get('schema')=='vc-r293-native-six-authored-beech-private/1' and 0<len(groves)<=2 and w.get('max_current_groves')==2 and w.get('actual_source_mesh_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and m.get('actual_original_raw_sha_verified')=='293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66' and m.get('actual_derived_raw_sha_verified')=='4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6' and m.get('actual_corrected_alpha_bytes')==4 and w.get('actual_raster_verified') is False and w.get('phone_verified') is False and w.get('native_geometry_or_economy_changed') is False):return False
 for g in groves:
  roles=g.get('actual_source_mesh_parts',[])
  if not (g.get('actual_triangles')==17124 and g.get('actual_tree_count')==3 and g.get('native_resource_mesh_and_query_retained') is True and 0<g.get('actual_grove_height',0)<=3.35+.001 and g.get('actual_grove_height',0)<=g.get('old_grove_height',0)+.001 and len(roles)==9 and all(x.get('actual_albedo_bound') is True for x in roles)):return False
  leaf=[x for x in roles if x.get('actual_source_role')=='beech_leaves_lod2'];bark=[x for x in roles if x.get('actual_source_role')=='beech_bark_lod2']
  if len(leaf)!=3 or len(bark)!=6 or not all(x.get('triangles')==3930 and x.get('actual_map_pixels')==[2048,2048] and x.get('actual_normal_pixels')==[512,512] and x.get('actual_alpha_scissor') is True for x in leaf) or sorted(x.get('triangles') for x in bark)!=[308]*3+[1470]*3 or not all(x.get('actual_map_pixels')==[1024,2048] and x.get('actual_normal_pixels')==[512,1024] for x in bark):return False
 return True
def castle(q):
 k=(q.get('n') or {}).get('r142_native_keep') or {};r=k.get('r296_native_six_masonry_forecourt') or {};rows=k.get('native_2k_structural_slots',[])
 same=k.get('schema')=='vc-r78-native-detailed-keep-bindings/1' and k.get('actual_visible_detail') is True and k.get('own_seat')==0 and k.get('source_asset_sha256')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k.get('original_visible_query_body_retained') is True and k.get('source_triangles')==15600 and k.get('old_query_triangles')==8570 and r.get('new_ground_or_query_geometry') is False and r.get('actual_raster_verified') is False
 masonry=same and r.get('actual_dressed_donor_6702_triangles')==6702 and r.get('actual_dressed_original_2k_diffuse_normal_arm')==[2048,2048,2048] and r.get('actual_dressed_source_mesh_unchanged') is True and r.get('dressed_error')=='' and r.get('actual_original_masonry_2k_slots')==3 and len(rows)==1 and all(rows[0].get(v)==2048 for v in ('diffuse_pixels','normal_pixels','arm_pixels')) and rows[0].get('role')=='stone_l1' and r.get('actual_same_curtain_material_slots')==2 and k.get('r263_original_fort_masonry',{}).get('actual_current_bound') is True and [(x.get('role'),x.get('triangles')) for x in k.get('r263_original_fort_masonry',{}).get('actual_roles',[])]==[('stone_l1',7232),('curtain_wall',400),('curtain_cap',2134)] and all(all(x.get(z)==2048 for z in ('diffuse_pixels','normal_pixels','arm_pixels')) and x.get('same_original_mesh_pose_layers_shadows') is True for x in k.get('r263_original_fort_masonry',{}).get('actual_roles',[]))
 court=same and all(r.get(v) is True for v in ('actual_existing_court_bound','actual_same_paving_mesh_pose','actual_existing_terrain_blend')) and r.get('actual_cobble_diffuse_normal_arm_pixels')==[2048,2048,2048] and r.get('actual_path_diffuse_normal_pixels')==[2048,2048] and r.get('reason')==''
 return bool(masonry),bool(court)
def keep_wood_iron(q):
 k=(q.get('n') or {}).get('r142_native_keep') or {};r=k.get('r351_native_six_keep_wood_iron') or {};rows=r.get('actual_current_four_slots') or []
 pins={'wood_color':'90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413','wood_normal':'499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56','wood_arm':'73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2','iron_color':'60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c','iron_normal':'9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7','iron_roughness':'d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138','iron_metalness':'cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4'}
 if not (k.get('actual_visible_detail') is True and k.get('own_seat')==0 and k.get('source_asset_sha256')=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k.get('source_triangles')==15600 and k.get('original_visible_query_body_retained') is True and r.get('schema')=='vc-r351-native-six-keep-materials/1' and r.get('actual_current_wood_triangles')==228 and r.get('actual_current_iron_triangles')==84 and r.get('actual_all_wood_aux_original_2k') is True and r.get('actual_iron_source_four_original_2k') is True and r.get('actual_current_native_map_pins')==pins and r.get('unchanged_lead_roof_94_triangles') is True and r.get('actual_raster_verified') is False and r.get('phone_verified') is False and r.get('full_keep_2k_claim') is False and len(rows)==4):return None
 expected={'body_iron':('iron_l1',24,64,17.6945,.28),'portcullis_iron':('iron_l1',60,64,17.5973,.28),'body_wood':('wood_l1',48,128,8.8537,.18),'portcullis_wood':('wood_l1',180,128,8.8538,.18)}
 if {x.get('name') for x in rows}!=set(expected):return None
 for x in rows:
  role,tri,old,old_repeat,mult=expected[x['name']]; keys=['wood_color','wood_normal','wood_arm'] if role=='wood_l1' else ['iron_color','iron_normal','iron_roughness','iron_metalness']; repeat=x.get('old_native_uv_repeats'); new=x.get('new_native_uv_repeats')
  if not (x.get('role')==role and x.get('triangles')==tri and x.get('original_donor_map_width')==old and x.get('actual_map_widths')==[2048]*len(keys) and x.get('actual_map_sha256')==[pins[key] for key in keys] and x.get('same_native_source_mesh_pose_layers_shadow') is True and isinstance(repeat,(int,float)) and isinstance(new,(int,float)) and math.isfinite(repeat) and math.isfinite(new) and abs(repeat-old_repeat)<=.05*old_repeat and abs(new-repeat*mult)<=.0001):return None
 return r
def dense_current_groves(q):
 w=(q.get('n') or {}).get('r293_native_woodland') or {};groves=w.get('actual_current_groves') or [];m=w.get('actual_source_leaf_mips') or {}
 if not (woodland_auth(q) and w.get('schema')=='vc-r293-native-six-authored-beech-private/1' and 0<len(groves)<=2 and w.get('max_current_groves')==2 and w.get('r353_max_authored_trees_per_grove')==5 and w.get('r353_max_authored_triangles_two_groves')==57080 and w.get('actual_source_mesh_sha256')=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f' and m.get('actual_original_raw_sha_verified')=='293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66' and m.get('actual_derived_raw_sha_verified')=='4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6' and m.get('actual_corrected_alpha_bytes')==4 and w.get('native_geometry_or_economy_changed') is False and w.get('actual_raster_verified') is False and w.get('phone_verified') is False):return {}
 result={}
 for g in groves:
  h=g.get('r353_actual_tree_heights_m') or [];roles=g.get('actual_source_mesh_parts') or [];leaf=[x for x in roles if x.get('actual_source_role')=='beech_leaves_lod2'];bark=[x for x in roles if x.get('actual_source_role')=='beech_bark_lod2']
  if not (g.get('r353_actual_dense_authored_grove') is True and g.get('actual_tree_count')==5 and g.get('actual_triangles')==g.get('r353_actual_source_triangle_budget')==28540 and g.get('native_resource_mesh_and_query_retained') is True and len(h)==5 and all(isinstance(x,(int,float)) and math.isfinite(x) and x>0 for x in h) and len(roles)==15 and len(leaf)==5 and len(bark)==10 and all(x.get('actual_albedo_bound') is True and x.get('r338_actual_same_mesh_and_source_vertices') is True for x in roles) and all(x.get('triangles')==3930 and x.get('actual_map_pixels')==[2048,2048] and x.get('actual_normal_pixels')==[512,512] and x.get('actual_alpha_scissor') is True for x in leaf) and sorted(x.get('triangles') for x in bark)==[308]*5+[1470]*5 and all(x.get('actual_map_pixels')==[1024,2048] and x.get('actual_normal_pixels')==[512,1024] for x in bark)):continue
  result[g['stock']]=g
 return result
def fixed_crop_clear(q,box):
 if not (0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1]):return False
 for x,y,w,h in (q.get('n') or {}).get('world_input_exclusions',[]):
  a,b=point(q,[x,y]);d,e=point(q,[x+w,y+h])
  if min(box[2],d)>max(box[0],a) and min(box[3],e)>max(box[1],b):return False
 return True
def caps(q):
 k=(q.get('n') or {}).get('r142_native_keep') or {};r=k.get('r306_six_authentic_coping_gate') or {};parts=r.get('actual_current_parts',[])
 return r.get('schema')=='vc-r306-authentic-six-keep-coping-arch/1' and len(parts)==3 and sorted((x.get('name'),x.get('actual_source_surface_triangles')) for x in parts)==[('AuthenticGateArchTrim',984),('AuthenticInnerCopingLeft',574),('AuthenticInnerCopingRight',574)] and all(x.get('actual_shared_2k_masonry')==[2048,2048,2048] and x.get('actual_source_role') for x in parts) and r.get('actual_total_source_triangles')==2132 and r.get('original_native_query_unchanged') is True and r.get('actual_source_fort_sha256')=='5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e' and r.get('actual_source_curtain_cap_sha256')=='4f371cb63a571edcf1dadd658b91f99ff511e7cd7f23554af387f9166ef133df' and r.get('actual_exact_source_authenticated') is True and r.get('actual_current_safe') is True and r.get('error')=='' and r.get('actual_retained_gate_aperture',{}).get('actual_retained_portcullis_mesh') is True and r.get('actual_retained_gate_aperture',{}).get('actual_portcullis_triangles')==180 and len(r.get('actual_source_deck_support',[]))==2 and r.get('actual_raster_verified') is False
def worker_art(q):
 w=(q.get('n') or {}).get('r316_native_worker_wool') or {};rows=w.get('actual_current_rows') or []
 if not (w.get('schema')=='vc-r316-six-original-authored-worker-wool/1' and w.get('source_geometry_sha256')=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca' and w.get('source_native_rig_sha256')=='771eaf071bb0f1b24004383fb05d6aef3a82f33ad277dabf1e768b5bfc341798' and w.get('actual_source_authenticated') is True and w.get('actual_web_packed_files_verified')==25 and w.get('bound_cap')==3 and 0<len(rows)<=3 and w.get('ready') is True and w.get('full_body_hd_claim') is False and w.get('actual_raster_verified') is False and w.get('actual_phone_verified') is False):return False
 for row in rows:
  roles=row.get('roles',[])
  if not (row.get('actual_original_body_triangles')==16816 and row.get('old_body_triangles')==5150 and row.get('native_tool_triangles')==264 and row.get('actual_same_skin_and_animation_object') is True and row.get('actual_same_body_pose_and_selection_node') is True and row.get('actual_native_clip') and isinstance(row.get('actual_native_clip_position'),(int,float)) and row.get('actual_logical_projected_height',0)>=10 and len(roles)==2 and sorted((x.get('role'),x.get('triangles'),x.get('actual_original_uv_degenerate_normal_gated')) for x in roles)==[('Wool_Cream',4828,228),('Wool_Green',1304,0)] and all(x.get('actual_original_2k_color_normal_rough')==[2048,2048,2048] for x in roles)):return False
 return True
def title_cards(q,m,chosen):
 t=(q.get('r') or {}).get('title_modes') or {}
 return hub(q,m,chosen,'start_selected') and t.get('r306_battlefield_cards')==3 and isinstance(t.get('r306_static_six_map_authenticated'),bool) and t.get('r306_columns') in (1,2,3) and t.get('r306_actual_raster_verified') is False and all(button(q,x) is not None for x in ('mode_2','mode_4','mode_6','start_selected'))
def title_atlas(q):
 t=(q.get('r') or {}).get('title_modes') or {};rows=t.get('r323_actual_atlas_layout') or {};v=(q.get('r') or {}).get('viewport') or [];buttons={b['action']:b for b in (q.get('r') or {}).get('buttons',[])}
 if set(rows)!={'2','4','6'} or len(v)!=4:return False
 def inside(r,c):return len(r)==len(c)==4 and all(math.isfinite(x) for x in r+c) and r[2]>0 and r[3]>0 and r[0]>=c[0]-.02 and r[1]>=c[1]-.02 and r[0]+r[2]<=c[0]+c[2]+.02 and r[1]+r[3]<=c[1]+c[3]+.02
 def overlap(a,b):return min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])>.02 and min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])>.02
 for count in (2,4,6):
  a=rows[str(count)];r=a.get('actual_rect') or [];c=buttons.get('mode_'+str(count),{}).get('clip') or [];labels=[x.get('rect') or [] for x in a.get('actual_visible_label_rects',[])]
  if not (a.get('actual_drawable') is True and inside(r,c) and inside(r,v) and min(r[2:])>=30 and r[2]>=37 and a.get('actual_hover_pressed_font_alpha')==0 and all(inside(x,c) and not overlap(r,x) for x in labels)):return False
  if count==6:
   if not (a.get('source_kind')=='authenticated_static_keep_and_objective_positions' and a.get('actual_authored_seats')==6 and a.get('actual_authored_objectives')==7 and t.get('r306_static_six_map_authenticated') is True):return False
  elif not (a.get('source_kind')=='team_formation_only' and a.get('actual_authored_seats')==a.get('actual_authored_objectives')==0):return False
 return True
def hud_btn(q,kind):
 rows=((q.get('n') or {}).get('r301_native_hud') or {}).get('actual_native_buttons',[])
 def matches(x):
  return ((kind=='barracks' and x.get('text')=='兵營') or (kind=='spear' and x.get('text','').startswith('長槍兵')) or (kind=='worker_shortcut' and x.get('name')=='R119SelectVisibleWorker') or (kind=='training' and x.get('name')=='TrainingCategory') or (kind=='open' and x.get('name')=='CompactGridReopen') or (kind=='close' and x.get('name')=='CompactGridClose'))
 found=[x for x in rows if x.get('actual_enabled') and x.get('actual_inside_safe') and x.get('actual_44css_target_verified') and x.get('actual_native_pressed_signals_unchanged') and matches(x)]
 if len(found)!=1:return None
 x,y,w,h=found[0]['actual_rect'];return point(q,[x+w/2,y+h/2])
def shortcut_observation(q):
 h=(q.get('n') or {}).get('r301_native_hud') or {};w=h.get('r341_native_worker_shortcut') or {}
 rows=[x for x in h.get('actual_native_buttons',[]) if x.get('name')=='R119SelectVisibleWorker']
 return w,rows[0] if len(rows)==1 else None

def shortcut_source_identity(q,same):
 w,b=shortcut_observation(q)
 return bool(b and w.get('schema')=='vc-r341-six-native-worker-shortcut-observer/1' and w.get('actual_current_model_instance')==same[1] and w.get('actual_button_name')==b.get('name')=='R119SelectVisibleWorker' and isinstance(w.get('actual_button_instance'),str) and w['actual_button_instance'] and w.get('actual_original_pressed_connections_unchanged') is True and w.get('actual_exact_existing_callback') is True and w.get('actual_pressed_connections')==1 and w.get('actual_observation_only') is True and b.get('actual_inside_safe') is True and b.get('actual_44css_target_verified') is True and b.get('actual_native_pressed_signals_unchanged') is True)

def shortcut_ready(q,m,same):
 w,b=shortcut_observation(q);r=q.get('r') or {};n=q.get('n') or {}
 return bool(active(q,m,same) and r.get('input_allowed') is True and n.get('input_allowed') is True and r.get('own_selected')==[] and n.get('picked')==[] and n.get('pending')=='' and shortcut_source_identity(q,same) and b.get('actual_enabled') is True and w.get('actual_last_native_selection')=={} and w.get('actual_last_selection_current_model') is False and hud_btn(q,'worker_shortcut') is not None)

def shortcut_selected(q,m,same,pre):
 w,b=shortcut_observation(q);p,_=shortcut_observation(pre);r=q.get('r') or {};n=q.get('n') or {};last=w.get('actual_last_native_selection') or {};a=last.get('actor')
 before=last.get('native_tick_before');after=last.get('native_tick_after')
 return bool(active(q,m,same) and shortcut_source_identity(q,same) and w.get('actual_button_instance')==p.get('actual_button_instance') and p.get('actual_last_native_selection')=={} and w.get('actual_last_selection_current_model') is True and last.get('model_instance')==same[1] and last.get('actual_pressed') is True and type(a) is int and a>=0 and last.get('actual_own_visible_at_press') is True and last.get('actual_cargo')==0 and isinstance(last.get('actual_mode'),str) and last.get('actual_mode')!='build' and type(before) is int and type(after) is int and before==after and before>=min(pre['r']['tick'],pre['n']['tick']) and r.get('tick',-1)>=after and n.get('tick',-1)>=after and last.get('actual_selected_before')==[] and last.get('actual_selected_after')==[a] and last.get('actual_bank_unchanged') is True and last.get('actual_actor_unchanged') is True and last.get('authority')=='native_local_selection_only' and len(last.get('actual_current_projected_point',[]))==2 and all(math.isfinite(x) for x in last['actual_current_projected_point']) and compact_selected(q,m,same,a))

def canonical_button_row_sha(b):
 return hashlib.sha256(json.dumps(b,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def native_pair(q,baseline,events,model,epoch):
 d=q.get('dispatch') or {};rows=[x for x in d.get('events',[]) if x.get('serial',-1)>baseline]
 if not (d.get('schema')=='vc-r291-native-unhandled-touch-dispatch/1' and d.get('model')==model and d.get('route_epoch')==epoch and d.get('actual_native_handler_observed') is True and d.get('actual_native_input_injected') is False and d.get('last_serial')==baseline+2 and len(rows)==2 and [x.get('serial') for x in rows]==[baseline+1,baseline+2] and [x.get('pressed') for x in rows]==[True,False] and rows[0].get('index')==rows[1].get('index')):return None
 for n,b in zip(rows,events):
  v=n.get('viewport');p=b.get('point');lp=n.get('logical_point');expected=[v[0]+p[0]*v[2]/CAP[0],v[1]+p[1]*v[3]/CAP[1]] if isinstance(v,list) and len(v)==4 and isinstance(p,list) and len(p)==2 else None
  if not (n.get('model')==model and n.get('route_epoch')==epoch and n.get('canceled') is False and isinstance(n.get('device'),int) and n['device']>=0 and n.get('same_native_tick') is True and n.get('before',{}).get('tick')==n.get('after',{}).get('tick') and isinstance(lp,list) and len(lp)==2 and expected and math.dist(lp,expected)<=1.0):return None
 return rows
def actorrow(state,actor):
 return next((x for x in state.get('actor_rows',[]) if x.get('id')==actor),None)
def actual_native_eligible_worker_transition(pair, aimed_id):
 # The actual non-emulated native pair is already rigorously validated by
 # native_pair against the two trusted canvas events. Accept *the actor the
 # engine actually classified and selected*, never rewrite the sampled aim.
 down,up=pair
 actual=down.get('native_direct_own_id');d=down.get('native_direct_own_actor') or {};u=up.get('native_direct_own_actor') or {}
 before=down.get('before') or {};mid=down.get('after') or {};ub=up.get('before') or {};after=up.get('after') or {}
 old=actorrow(before,actual);new=actorrow(after,actual)
 def eligible(a):return bool(a and a.get('id')==actual and a.get('kind')=='worker' and a.get('cargo')==0 and a.get('mode')!='build')
 qualified=type(actual) is int and actual>=0 and actual==up.get('native_direct_own_id') and all(eligible(x) for x in (d,u,old,new)) and before.get('picked')==mid.get('picked')==ub.get('picked')==[] and after.get('picked')==[actual] and all(x.get('pending')=='' for x in (before,mid,ub,after)) and up.get('canceled') is False and down.get('canceled') is False
 return {'qualified':bool(qualified),'actual_original_host_aim_actor_id':aimed_id,'actual_native_event_time_selected_actor_id':actual if qualified else None,'actual_native_classifier_down_id':actual,'actual_native_classifier_up_id':up.get('native_direct_own_id'),'actual_host_aim_identity_mismatch':actual!=aimed_id,'actual_native_before_row':old,'actual_native_after_row':new,'actual_authority_source':'same native non-emulated direct-own classifier and empty to single selection transition'}
def barracks_masonry_row(q,site):
 h=(q.get('n') or {}).get('r301_native_hud') or {};b=h.get('r345_native_paid_barracks_masonry') or {}
 expected={'stone':['de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041','86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f','41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de'],'dressed':['63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902','16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe','50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c']}
 if not (b.get('schema')=='vc-r345-six-native-paid-barracks-original-masonry/1' and b.get('actual_scope') is True and b.get('source_sha256')==expected and b.get('new_texture_upload_count')==0 and b.get('geometry_query_authority_changed') is False and b.get('actual_raster_verified') is False and b.get('phone_verified') is False):return None
 rows=[x for x in b.get('current_bound_halls',[]) if x.get('site')==site['id']]
 if len(rows)!=1 or any(x.get('site')==site['id'] for x in b.get('current_held_sites',[])):return None
 row=rows[0];roles=row.get('actual_native_current_paid_roles',[])
 roles_expected=[('AuthenticStoneDrillHall','Stone',592,'stone'),('AuthenticStoneDrillHall','Stone_Trim',408,'dressed'),('AuthenticStoneGuardPortal','modular_fort_01_wall_1',384,'stone'),('AuthenticStoneGuardPortal','modular_fort_01_trim_1',984,'dressed'),('AuthenticGuardPortalPierLeft','modular_fort_01_wall_1',128,'stone'),('AuthenticGuardPortalPierLeft','modular_fort_01_trim_1',314,'dressed'),('AuthenticGuardPortalPierRight','modular_fort_01_wall_1',128,'stone'),('AuthenticGuardPortalPierRight','modular_fort_01_trim_1',314,'dressed')]
 if row.get('source_triangles')!=3252 or len(roles)!=8 or sorted((x.get('node'),x.get('role'),x.get('triangles'),x.get('band')) for x in roles)!=sorted(roles_expected) or len({(x['node'],x.get('slot')) for x in roles})!=8 or not all(x.get('previous_pixels')==[512,512,512] and x.get('original_pixels')==[2048,2048,2048] and x.get('same_mesh_pose_layers_shadow') is True for x in roles):return None
 return row

def r366_finish_row(q,site):
 h=(q.get('n') or {}).get('r301_native_hud') or {};b=(h.get('r345_native_paid_barracks_masonry') or {}).get('r366_original_roof_door') or {}
 if not (b.get('schema')=='vc-r366-six-paid-barracks-original-roof-door/1' and b.get('new_texture_uploads')==0 and b.get('collision_gameplay_authority_changed') is False and b.get('full_hall_2k_claim') is False and b.get('actual_raster_verified') is False and b.get('phone_verified') is False):return None
 rows=[x for x in b.get('actual_current_bound_halls',[]) if x.get('site')==site['id']]
 if len(rows)!=1 or any(x.get('site')==site['id'] for x in b.get('current_held_sites',[])):return None
 r=rows[0];roles=r.get('roles',[])
 expected={'Tile_Red':(62,.55,['5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4','4ff2618aa5f2eac52f728b8b4f7e715d87c410719effc66eb6f528378ef9f49e','2696f42f9d3d021ce32fa7999bbb0b1e33dab673a5df2a334214526d1d456193']),'Door_Wood':(202,1.59,['90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413','499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56','73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2'])}
 if r.get('triangles')!=264 or len(roles)!=2 or {x.get('role') for x in roles}!=set(expected):return None
 for row in roles:
  n,f,p=expected[row['role']]
  if not (row.get('triangles')==n and row.get('prior_color_normal_pixels')==[512,512] and row.get('current_original_color_normal_arm_pixels')==[2048,2048,2048] and row.get('actual_source_sha256')==p and row.get('same_mesh_pose_layers_shadow') is True and isinstance(row.get('source_uv_repeats_per_world_metre'),(int,float)) and row['source_uv_repeats_per_world_metre']>0 and abs(row.get('target_repeats_per_world_metre',0)-f)<.0001):return None
 return {'site':r['site'],'roles':sorted(roles,key=lambda x:x['role']),'triangles':264}

def r359_spear_row(q,sid):
 r=(q.get('n') or {}).get('r359_native_six_authored_spear') or {}
 if not (r.get('schema')=='vc-r359-six-native-authored-spear/1' and r.get('current_source_scope') is True and r.get('actual_source_role_complete') is True and r.get('actual_original_source_auth_files')==12 and r.get('max_bound')==2 and r.get('original2k_role_triangles_per_current_actor')==4042 and r.get('original_author_body_triangles_per_current_actor')==5333 and r.get('retained_512_role_triangles_per_current_actor')==1291 and r.get('full_body_hd_claim') is False and r.get('actual_raster_verified') is False and r.get('actual_phone_verified') is False):return None
 rows=[x for x in r.get('actual_current_rows',[]) if x.get('id')==sid]
 roles=r.get('role_receipts',[])
 if len(rows)!=1 or len(roles)!=5 or not all(x.get('actual_current_bound') is True for x in roles):return None
 a=rows[0]
 if not (a.get('actual_author_body_triangles')==5333 and a.get('actual_native_hand_and_prop_triangles')==736 and a.get('actual_same_native_skin_animation_selection_shield') is True and a.get('actual_old_mesh_preserved_hidden') is True and a.get('full_hd_body_texture_claim') is False):return None
 return {k:a[k] for k in ('id','actual_author_body_triangles','actual_native_hand_and_prop_triangles','actual_same_native_skin_animation_selection_shield','actual_old_mesh_preserved_hidden','full_hd_body_texture_claim')}

def spear_crop(q,sid):
 # Native current logical actor anchor from the exact compact aim observer.
 # Source-visible only, never screen guess or host-side manufactured model.
 rows=[x for x in (q.get('compactAim') or {}).get('rows',[]) if x.get('id')==sid and x.get('kind')=='spear' and x.get('native_classifier_direct_id')==sid]
 if len(rows)!=1 or not fresh(q.get('compactAimAge')):return None
 row=rows[0];p=row.get('point')
 if not isinstance(p,list) or len(p)!=2 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in p):return None
 x,y=map(round,point(q,p));box=[x-32,y-65,x+32,y+24]
 if not (0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1] and fixed_crop_clear(q,box)):return None
 return {'native_actor_id':sid,'native_logical_anchor':p,'actual_original_pixel_box':box}

def barracks_masonry_crop(q,site):
 g=q['n']['ground'];cell=site['cell'];logical=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)]
 css=point(q,logical);cx,cy=[round(v) for v in css];box=[cx-124,cy-132,cx+124,cy+90];excluded=[]
 for x,y,w,h in q['n'].get('world_input_exclusions',[]):
  a,b=point(q,[x,y]);d,e=point(q,[x+w,y+h])
  if min(box[2],d)>max(box[0],a) and min(box[3],e)>max(box[1],b):excluded.append([a,b,d,e])
 return {'cell':cell,'logical_site_center':logical,'css_site_center':css,'actual_original_pixel_box':box,'inside_canvas':0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1],'actual_native_ui_exclusion_overlaps':excluded,'manual_visible_wall_portal_review_required':True}

def same_projection(q,b):
 a=q.get('n') or {};n=b.get('n') or {}
 return a.get('ground')==n.get('ground') and a.get('viewport')==n.get('viewport') and q.get('canvas',{}).get('backing')==b.get('canvas',{}).get('backing')==CAP
def main():
 # No browser import or session until exact separate future seal exists.
 need((D/'frozen-pins.json').is_file(),'HOLD: future exact R366 actual source/import/export/adoption seal required')
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args(); st=a.stage.resolve()
 pins=read(D/'frozen-pins.json')
 # Never reuse spent R341 or old R336 witness pins.
 need(pins.get('schema')=='vc-r366-live-native-compact-barracks-witness-pins/1' and pins.get('recipe_sha256')=='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed' and pins.get('actual_prior_R354_compact_barracks_HOLD_sha256')=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e' and pins.get('actual_prior_R361_source_receipt_sha256')=='ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d','exact distinct R366 future source seal; no R354 replay')
 prep=read(D/'source-receipt.json');need(sha(D/'source-receipt.json')==pins['prep_receipt_sha256'],'exact future witness prep receipt')
 for k,digest in prep['files'].items():need(sha(D/k)==digest,'exact future witness source '+k)
 source=pathlib.Path(pins['source_directory']);need(sha(source/'source-receipt.json')==pins['source_sha256'] and sha(source/'actual-import-receipt.json')==pins['import_sha256'],'exact actual imported source receipts')
 prior_house=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json';need(sha(prior_house)==pins['actual_prior_R361_house_receipt_sha256'] and isinstance(read(prior_house).get('elapsed_seconds'),(float,int)),'exact prior complete single R361 capture, no retry')
 r346=W/'vc-r346-six-live-house-roof-browser-proof/receipt.json';h346=read(r346);need(sha(r346)==pins.get('actual_prior_R346_completed_house_receipt_sha256')=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf' and h346['actual_gameplay_house_completed_pass'] and h346['actual_exact_event_time_debit_seen'] and not h346['actual_roof_binding_bracket_qualified'] and h346['actual_later_art_screenshot']['actual_post_draw_bracket_qualified'] and sha(r346.parent/h346['actual_later_art_screenshot']['path'])=='ee62c72fdd954c4a30e6626176c92b47fd99148f33ef0ca66d392e856a3fbb3a','prior actual R346 housing completed and real art reference; no housing retry')
 r342=W/'vc-r342-six-house-roof-browser-proof/receipt.json';h342=read(r342)
 need(sha(r342)==pins.get('actual_prior_R342_raw_hold_receipt_sha256')=='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9' and h342['actual_native_worker_shortcut_dispatch_pass'] and h342['actual_house_armed'] and not h342['actual_paid_house_dispatch_pass'] and h342['blocked_phase']=='place_native_house_fresh_compact_candidate' and 'place_native_house' not in h342['touches'] and h342['actual_gameplay_stopped_without_retry'] and h342['actual_opening_pine_fallback_bracket_qualified'] and sha(r342.parent/h342['screenshot']['path'])==h342['screenshot']['sha256']=='583f47396aeaf979178363ef9183f6e8046b6db9e3297016098a45ba334454c2','prior actual R342 frozen-candidate HOLD, no replay and exact fallback comparison')
 d344=W/'vc-r344-next-six-live-placement-witness-prep/source-receipt.json';need(sha(d344)==pins.get('actual_R344_live_placement_source_receipt_sha256')=='058b25749405c3ee0e422d00d32bba978b4b9a93cc82a2218a3a68b136944cef','new exact concurrent live acquisition lineage, not old stale candidate')
 q341=W/'vc-r341-six-barracks-training-browser-proof/receipt.json';need(sha(q341)=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6','exact spent R341 raw HOLD, no replay')
 prior_hold=W/'vc-r309-six-title-paid-construction-browser-proof/receipt.json';hold=read(prior_hold);need(sha(prior_hold)=='0d6dad38008ce29779cef03ee33a0f049edf52b7d7f888b8e72c86ef8a19fc34' and hold['failure']=="RuntimeError('actual single-screen 3 native battlefield cards, safe visible mode/start clips')" and not hold['actual_title_screenshot_pass'] and hold['receipts']['actual_native_hub_selected_six']['r']['title_modes']['r306_static_six_map_authenticated'] is False,'exact prior optional title atlas HOLD, no prior Start')
 need(sha(W/'vc-r289-six-current-touch-aim-prep/receipt.json')=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and sha(W/'vc-r289-six-current-touch-aim-prep/WITNESS.md')=='5728a714addc3d69087b63e208e5ac847505d4df8a82866d4c0449c7caa05c79','exact current aim source lineage')
 priord=W/'vc-r303-six-native-hud-woodland-browser-proof';prior=priord/'receipt.json';old=read(prior)
 need(sha(prior)=='f695e6144ccaff5b5a41b1f4158cefbe9997996c50e8754b9dee1d9a45ea6eb1' and old['pass'] and old['actual_native_move_dispatch_pass'] and old['actual_arrival_pass'] and old['actual_screenshot_pass'] and sha(priord/old['screenshot']['path'])=='c6ec29f3b497bcd2b722ca794db32aff510e2777c5d124b7c76b1ce339fef647','exact real R303 successful move and opening visual reference; no repeat move')
 r330=W/'vc-r330-six-gameplay-first-browser-proof/receipt.json';h330=read(r330);need(sha(r330)=='49d28f20158e4fbaa06db097164301bd0d5709ebce08a0cc8db23f0ccceb8050' and h330['actual_gameplay_paid_pass'] and h330['actual_exact_event_time_debit_seen'] and sha(r330.parent/'actual-native-completion-semantic-adjudication.json')=='2d38d02907a86f45b4f26bdfcf695fd58805fc5fc09b71637333e9e2bb3b23eb','exact previous house paid/semantic completed; next barracks not repeat')
 r327=W/'vc-r327-six-eligible-worker-paid-house-browser-proof/receipt.json';prior327=read(r327);need(sha(r327)=='e847ae56a6e6eaaade320359d4b9c40f258bff1f9d27997492eca03b30c96b99' and prior327['actual_route_pass'] and not prior327['actual_screenshot_pass'] and not prior327['actual_house_armed'] and prior327['blocked_phase']=='actual_current_six_base_after_terrain_hold','exact prior R327 route freshness HOLD; no replay')
 r322=W/'vc-r322-six-local-build-font-worker-browser-proof/receipt.json';prior322=read(r322);need(sha(r322)=='a8cdc5739a144c2e0f2209eb03f2fd580c172a7e783e02738d039117140734de' and prior322['failure']=="RuntimeError('actual native classifier or selection transition mismatch')" and prior322['actual_host_aim_stale_at_stable_worker_select'] is True and not prior322['actual_house_armed'],'exact prior real R322 host aim mismatch; not reused as live input');
 need(sha(W/'vc-r315-six-title-paid-native-dispatch-browser-proof/receipt.json')=='6238ab1cedef58a5af39f66ec7d64b7f4ae5c83a2b69f5d996646dd1de89f85b' and sha(W/'vc-r315-six-title-paid-native-dispatch-browser-proof/static-rejected-house-road-diagnostic.json')=='586c302b7a275b1b6ddfa01103e62cdaf91988ed8f15a52c8f2d7d4c7fdb3d9b','exact previous genuine rejected reserved-road house')
 need(sha(W/'vc-r316-six-placement-footprint-preview-prep/receipt.json')=='0d38e33e80b8370f7031dd9efd728c492f7bff2e1d536ddddc4c80be2c6e5ce8' and sha(W/'vc-r316-title-hk-glyph-spacing-prep/receipt.json')=='986c2e6d23d7e250ec76a336c2cf05e9b9afe4dc2630eb6de4d4f0ab3c740d67' and sha(W/'vc-r316-six-authentic-worker-wool-prep/receipt.json')=='95e7346ed3e61e06dfcfd9fabc7c5057e2c8b55bab2e4d34f4cd46e75c84d483' and sha(W/'vc-r317-six-caps-active-scene-correction-prep/receipt.json')=='2c037ab1e615eea61fda50394a56ab109c83d0c8881f101163c9a9db3eaa6ddd','exact local footprint/font/worker/cap source lanes')
 need(sha(W/'vc-r312-six-native-paid-dispatch-readback-prep/receipt.json')=='731659d92c46cedd7fd61133444cf96dd4781a2afcbc5593a4eeb08d92603762','exact new event-time paid dispatch observer')
 need(sha(W/'vc-r305-six-paid-construction-context-prep/receipt.json')=='ed02637bb689bf4d811114c19956151dce930f923c0159eac543a86179259a4f' and sha(W/'vc-r306-native-battlefield-title-prep/source-receipt.json')=='1d5b0b4310aea3fd08d3a63b08999654ff854b031b25118ff37a7d28a3beeb50' and sha(W/'vc-r306-six-authentic-fort-caps-prep/receipt.json')=='0f2228279c9ec9f8344ef01315c6bbfe173a5a403b451b23b0eee0fad375f36f','exact new title/paid context/caps')
 need(sha(W/'vc-r298-six-current-selected-readback-prep/source-receipt.json')=='c6690932857c0dc6f459d697f22b95536af1222f1e8e94ae4ce75985835faea5' and sha(W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json')=='c9a5cf569d701b1018f08a3915d00274293b1519691a36344ec107476d78b439' and sha(W/'vc-r301-six-native-hud-prep/receipt.json')=='2016afdacf46eab4bc19c589c1283815ace8d18196e313849f650f5f57b0ea68','exact new R298/R299/R301 sources')
 need(sha(W/'vc-r291-six-native-dispatch-receipt-prep/receipt.json')=='2edbe6b156b20a0b48c4dad23af332df435d50928e5002f346179b5162b15751' and sha(W/'vc-r291-six-native-dispatch-receipt-prep/WITNESS.md')=='9e3dd1c5c6aa3fdb2567d1956593f8e76b8a3118a2ac0434eb2e1ead60f607e3','exact dispatch source and witness instructions')
 prior_q=h330['receipts']['actual_six_native_active'];rp=st/'stage-receipt.json';r=read(rp);mp=st/'native-only-manifest.json';m=read(mp)
 need(sha(rp)==pins['stage_sha256'] and sha(mp)==r['manifest_sha256']==pins['manifest_sha256'],'exact sealed adopted stage')
 need(r.get('actual_current_source_receipt_sha256')==pins['source_sha256'] and r.get('actual_current_import_receipt_sha256')==pins['import_sha256'] and r.get('actual_export_sha256')==pins['export_sha256'] and r.get('transport_variant')=='r179-exclusive-verified-mainpack-adoption' and r.get('native_only_private') and not r.get('public'),'exact source/import/export/adoption')
 flags=m['private_user_args'];need(flags==pins['flags'] and flags[-1]=='--r272-private-six-balanced-web' and len(flags)==16 and not any('ibl' in x or 'msaa' in x for x in flags),'exact six private flags only')
 files=r['files'];need(set(files)=={p.relative_to(st).as_posix() for p in st.rglob('*') if p.is_file() and p!=rp},'exact closed stage files')
 for k,v in files.items():
  p=st/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'stage exact '+k)
 need(m['pack']['sha256']==r['pack_sha256']==pins['pack_sha256'] and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'actual pack and adoption glue')
 need(shutil.disk_usage(a.out.parent).free>=100*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'safe disk headroom')
 from playwright.sync_api import sync_playwright
 # Exclusive local consumed witness marker, never a network/release marker.
 with (W/'vc-r366-next-six-compact-barracks-witness-prep/single-local-witness-consumed.json').open('x') as once:once.write(json.dumps({'stage_sha256':pins['stage_sha256'],'pack_sha256':pins['pack_sha256'],'output':str(a.out.resolve())}))
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+690
 out={'schema':'vc-r366-live-native-compact-barracks-train-scout/1','private':True,'public':False,'phone_verified':False,'stage_sha256':sha(rp),'source_sha256':pins['source_sha256'],'import_sha256':pins['import_sha256'],'export_sha256':pins['export_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_event_time_dispatch_authoritative':True,'actual_host_compact_age_diagnostic_only_at_down':True,'actual_compact_current_aim_age_limit_ms':100,'actual_native_selection_dispatch_pass':False,'actual_native_worker_shortcut_dispatch_pass':False,'actual_native_move_dispatch_pass':False,'actual_title_screenshot_pass':False,'actual_cap_bracket_qualified':False,'actual_worker_2k_bracket_qualified':False,'actual_native_locally_clear_candidate_observed':False,'actual_native_local_footprint_event_time_clear':False,'actual_title_font_source_coverage_qualified':True,'actual_title_font_runtime_binding_metadata_qualified':False,'actual_barracks_armed':False,'actual_paid_barracks_dispatch_pass':False,'actual_paid_spear_queue_pass':False,'actual_new_spear_observed':False,'actual_new_spear_selected':False,'actual_new_spear_move_pass':False,'actual_new_spear_arrived':False,'actual_exact_event_time_debit_seen':False,'actual_authoritative_site_completion_pass':False,'actual_foundation_visual_pending_manual_review':False,'actual_construction_progress_visual_pending_manual_review':False,'actual_construction_completion_unverified':True,'actual_build_mode_finished_observed':False,'actual_woodland_bracket_qualified':False,'actual_woodland_packed_auth_bracket_qualified':False,'actual_hud_geometry_bracket_qualified':False,'actual_hud_portrait_before_or_selected_qualified':False,'actual_native_route_compact_selected_crosscheck':False,'actual_masonry_bracket_qualified':False,'actual_forecourt_bracket_qualified':False,'actual_selection_aim_fresh_at_down':False,'actual_move_aim_fresh_at_down':False,'actual_stale_aim_inconclusive':False,'actual_worker_selection_pass':False,'actual_idle_soldier_selection_pass':False,'actual_terrain_bracket_qualified':False,'actual_same_R330_opening_ground_projection':False,'actual_route_pass':False,'actual_selection_pass':False,'actual_move_pass':False,'actual_arrival_pass':False,'actual_pause_return_pass':False,'actual_screenshot_pass':False,'actual_browser_run':True,'actual_paid_barracks_masonry_bracket_qualified':False,'actual_R354_original_keep_wood_iron_bracket_qualified':False,'actual_R354_dense_tree_bracket_qualified':False,'actual_training_atomic_fee_callback_traced':False,'pass':False,'failure':None,'blocked_phase':None,'errors':[],'receipts':{},'touches':{},'responses':[]}
 def persist():(a.out/'receipt.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**kw):super().__init__(*x,directory=str(st),**kw)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
 ver=pins['readback_version']
 init=(D/'webgl-actual-target-witness.js').read_text()+"""
 const orig=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__vcR284GL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
 window.__vcR284Readback=()=>window.ValleyCrownVERSIONNativeOnlyReadback?.();
 window.__vcR284Touches=[];for(const type of ['pointerdown','pointerup'])document.addEventListener(type,e=>{const r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,a=window.ValleyCrownR289CurrentAim,at=performance.now();window.__vcR284Touches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,domHit:document.elementFromPoint(e.clientX,e.clientY)?.id==='canvas',point:[e.clientX,e.clientY],at,routeEpoch:r?.epoch,model:r?.model_instance,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,sixModel:n?.actual_model_instance,sixTick:n?.tick,picked:n?.picked,compactAge:a?at-a.published_browser_ms:null,compactModel:a?.model,compactEpoch:a?.route_epoch,compactSequence:a?.sequence,compactTick:a?.tick,compactViewport:a?.viewport,compactRows:a?.rows,compactPicked:a?.picked});},{capture:true,passive:true});
 """.replace('VERSION',ver)
 gates=(D/'proof-gates.mjs').read_text().replace('export function','function')
 # null guard for first initial frame: fresh(r,now) short-circuits.
 obs='()=>{'+gates+(D/'observe.js').read_text()+';return observeSix();}'
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r284-six-',dir=str(a.out)) as profile:
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')},args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();cdp=ctx.new_cdp_session(page)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(init)
   page.on('pageerror',lambda x:out['errors'].append(str(x)));page.on('console',lambda x:out['errors'].append(x.text[:1500]) if any(z in x.text.lower() for z in ('script error','shader error','parse error','shader compilation failed','invalid call. nonexistent')) else None);page.on('response',lambda x:out['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def wait(label,test,sec):
    end=min(deadline,time.monotonic()+sec);q=None
    while time.monotonic()<end:
     need(not out['errors'],'source/page error');q=page.evaluate(obs)
     if test(q):out['receipts'][label]=q;persist();return q
     page.wait_for_timeout(250)
    out['blocked_phase']=label;out['last_observation']=q;persist();raise RuntimeError('HOLD '+label)
   def tap(label,q,p,match=None,require_six_fresh=True):
    need(label not in out['touches'] and all(math.isfinite(x) for x in p) and page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",p),'exact actual DOM canvas hit')
    before=len(q['events']);out['touches'][label]={'point':p,'before_route_sequence':q['r']['sequence'],'screenshot_not_input':True};persist()
    page.touchscreen.tap(*p)
    after=wait(label+'_events',lambda z:len(z['events'])>=before+2,15);events=after['events'][before:]
    out['touches'][label]['events']=events;persist();need(len(events)==2 and [x['type'] for x in events]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in events),'one trusted actual canvas touch pair')
    down=events[0];need(down['routeEpoch']==q['r']['epoch'] and ((match and not require_six_fresh) or fresh(down['routeAge'])),'same native route touch; GUI age diagnostic only when followed by actual native state transition')
    if match:need(down['model']==match[1] and down['sixModel']==match[1] and (not require_six_fresh or fresh(down['sixAge'])),'same current six native model and event')
   # Fresh compact poll returns a candidate; issue input as next browser command.
   # No screenshot, native call, extra DOM evaluation, persistence or logging between.
   compact=(D/'compact.js').read_text()
   def acquire_and_tap(label,cfg,seconds):
    need(label not in out['touches'],'one physical attempt only')
    expr='()=>{'+compact+';return compactCandidate('+json.dumps(cfg,separators=(',',':'))+');}'
    try:target=page.wait_for_function(expr,timeout=min(int(seconds*1000),int((deadline-time.monotonic())*1000)),polling='raf').json_value()
    except Exception as e:out['blocked_phase']=label+'_fresh_compact_candidate';out['actual_stale_aim_inconclusive']=True;persist();raise
    if label=='place_native_barracks':
     chosen=target['actual_chosen_ground_goal']
     need(chosen['cell']!=[47,-119] and chosen['actualSelectedId']==cfg['selected'] and chosen['css']==target['point'] and chosen['actualModelTick']==target['actual_local_preview_tick'] and chosen['actual_native_local_clear_footprint']==target['actual_current_native_local_placement'],'actual exact dynamically acquired current native barracks goal identity')
     cfg['goal']=chosen
    out['touches'][label]={'actual_touch_attempted':True,'target':target}
    page.touchscreen.tap(*target['point'])
    # Persist only once the trusted touch was issued.
    out['touches'][label]={'target':target,'point':target['point'],'actual_no_intervening_action':True};persist()
    q=wait(label+'_events',lambda q:len(q['events'])>=2 and q['events'][-2]['type']=='pointerdown' and q['events'][-1]['type']=='pointerup' and q['events'][-2]['at']>=target['observed_browser_ms'],15)
    ev=q['events'][-2:];out['touches'][label]['events']=ev;persist()
    need(all(e['trusted'] and e['pointerType']=='touch' and e['target']=='canvas' and e['domHit'] for e in ev),'actual trusted physical canvas down/up')
    down=ev[0];aim=target['aim'];actor=target['actor'];need(down.get('model')==cfg['model'] and down.get('routeEpoch')==cfg['epoch'],'actual browser touch same native route identity; age diagnostic only')
    live=next((x for x in down.get('compactRows') or [] if x['id']==actor['id']),None)
    view=down.get('compactViewport') or [];point=down.get('point') or [];dt=down['at']-target['observed_browser_ms']
    fresh_aim=bool(live and down.get('compactModel')==aim['model']==cfg['model'] and down.get('compactEpoch')==aim['route_epoch']==cfg['epoch'] and isinstance(down.get('compactSequence'),int) and down['compactSequence']>=aim['sequence'] and isinstance(down.get('compactAge'),(float,int)) and 0<=down['compactAge']<=100 and fresh(down.get('routeAge')) and down.get('model')==cfg['model'] and down.get('routeEpoch')==cfg['epoch'] and 0<=dt<=100)
    if cfg['selected'] is None:
     actual_logical=[view[0]+point[0]*view[2]/CAP[0],view[1]+point[1]*view[3]/CAP[1]] if len(view)==4 and len(point)==2 else []
     dist=math.dist(actual_logical,live['point']) if live and len(actual_logical)==2 else None
     host_ok=fresh_aim and live.get('native_classifier_direct_id')==actor['id'] and live.get('stationary_across_ticks') is True and live.get('cell')==actor['cell'] and isinstance(dist,(float,int)) and dist<=1.0
     out['actual_selection_aim_fresh_at_down']=bool(host_ok);out['actual_selection_down_diagnostic']={'actual_down_minus_observation_ms':dt,'actual_compact_age_at_down_ms':down.get('compactAge'),'actual_point_delta_logical_px':dist,'actual_observed_selection_row':live}
    else:
     host_ok=fresh_aim and down.get('compactPicked')==[cfg['selected']] and live.get('cargo')==0
     out['actual_move_aim_fresh_at_down']=bool(host_ok);out['actual_move_down_diagnostic']={'actual_down_minus_observation_ms':dt,'actual_compact_age_at_down_ms':down.get('compactAge'),'actual_observed_selection_row':live}
    # Host aim freshness cannot substitute for actual R291 native event-time result.
    out['actual_host_aim_stale_at_'+label]=not bool(host_ok);persist()
    baseline=target['dispatch_baseline']['last_serial']
    try:q=wait(label+'_actual_native_dispatch_pair',lambda q:native_pair(q,baseline,ev,cfg['model'],cfg['epoch']) is not None,35)
    except Exception:
     out['actual_native_pair_missing_or_mismatched']=True;out['actual_stale_aim_inconclusive']=not bool(host_ok);persist();raise
    pair=native_pair(q,baseline,ev,cfg['model'],cfg['epoch']);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()
    down_native,up_native=pair
    if cfg['selected'] is None:
     if cfg.get('selectKind')=='spear':
      sid=cfg['selectId'];drow=down_native.get('native_direct_own_actor') or {};urow=up_native.get('native_direct_own_actor') or {};old=actorrow(down_native['before'],sid);new=actorrow(up_native['after'],sid)
      ok=bool(actor['id']==sid==down_native.get('native_direct_own_id')==up_native.get('native_direct_own_id') and all(x and x.get('id')==sid and x.get('kind')=='spear' for x in (drow,urow,old,new)) and down_native['before']['picked']==down_native['after']['picked']==up_native['before']['picked']==[] and up_native['after']['picked']==[sid] and all(x.get('pending')=='' for x in (down_native['before'],down_native['after'],up_native['before'],up_native['after'])))
      out['actual_new_spear_event_time_selection']={'qualified':ok,'actor':sid,'before':old,'after':new};persist();need(ok,'actual newly trained spear direct-own selection mismatch');target['actual_native_event_time_selected_actor_id']=sid
     else:
      transition=actual_native_eligible_worker_transition(pair,actor['id']);out['actual_native_selection_event_time_identity']=transition;out['touches'][label]['actual_native_selection_event_time_identity']=transition;out['actual_native_selection_dispatch_pass']=transition['qualified'];persist()
      need(transition['qualified'],'actual native direct-own eligible worker or empty-to-single selection transition mismatch');target['actual_native_event_time_selected_actor_id']=transition['actual_native_event_time_selected_actor_id']
    elif cfg.get('move'):
     sid=cfg['selected'];old=actorrow(down_native['before'],sid);new=actorrow(up_native['after'],sid);ground=up_native.get('native_current_visible_ground_cell')
     ok=bool(old and new and old.get('kind')==new.get('kind')=='spear' and down_native['before']['picked']==up_native['after']['picked']==[sid] and down_native['before']['pending']==up_native['after']['pending']=='' and ground==cfg['goal']['cell']==down_native.get('native_current_visible_ground_cell') and new.get('goal')==ground and new.get('mode')=='move' and new.get('path_count',0)>0 and old.get('cell')!=ground)
     out['actual_new_spear_move_event_time']={'qualified':ok,'actor':sid,'ground':ground,'old':old,'new':new};out['actual_new_spear_move_pass']=ok;persist();need(ok,'actual newly trained spear native goal/path not accepted; no retry')
    else:
     old=actorrow(down_native['before'],actor['id']);new=actorrow(up_native['after'],actor['id']);ground=up_native.get('native_current_visible_ground_cell')
     ok=bool(old and new and down_native['before']['picked']==[actor['id']] and up_native['after']['picked']==[actor['id']] and down_native['before']['pending']=='barracks' and up_native['after']['pending']=='' and old['mode']!='build' and ground==cfg['goal']['cell'] and down_native.get('native_current_visible_ground_cell')==ground and new.get('mode')=='build' and new.get('kind')=='worker')
     preview=up_native.get('r316_native_visible_placement_footprint') or {};out['actual_r316_event_time_footprint']=preview;out['actual_native_placement_feedback_detail']=up_native.get('r316_actual_native_placement_feedback_detail');out['actual_native_local_footprint_event_time_clear']=bool(preview.get('cell')==ground and preview.get('full_current_visible') is True and preview.get('native_local_clear_only') is True and preview.get('native_legal_permission_claimed') is False and exact_compact_barracks_preview(preview) and preview.get('actual_static_road_cells')==[] and preview.get('known_blocked_cells')==0 and all(not x.get('blockers') for x in preview.get('actual_native_footprint',[])))
     paid=up_native.get('r312_native_paid_transition') or {};site=paid.get('native_site') or {};b=site.get('actual_current_visible_assigned_builder') or {}
     ack=bool(ok and out['actual_native_local_footprint_event_time_clear'] and paid.get('native_paid_placement_ack') is True and paid.get('actual_new_owned_site_append') is True and paid.get('actual_placement_feedback_paid') is True and paid.get('requested_current_visible_cell')==ground and paid.get('requested_cell_equals_actual_site') is True and site.get('cell')==ground and site.get('owner')==0 and site.get('kind')=='barracks' and site.get('done') is False and isinstance(site.get('id'),int) and site['id']>=0 and site.get('native_work_duration_spec')==19 and site.get('work_remaining')==19 and site.get('native_cost_spec')==[0,70,0] and site.get('footprint_count')==19 and site.get('legacy_pad') is False and exact_compact_barracks_rows(site.get('cell'),site.get('footprint')) and {tuple(z['cell']) for z in preview['actual_native_footprint']}=={tuple(z) for z in site['footprint']} and site.get('footprint_count')<=128 and b.get('id')==actor['id'] and b.get('kind')=='worker' and b.get('mode')=='build' and paid.get('payment_inferred_from_bank_delta') is False and paid.get('actual_pay_function_traced') is False and paid.get('native_payment_contract')=='native _build_site appends this site only after _pay succeeds')
     out['actual_paid_barracks_dispatch_pass']=ack;out['actual_native_construction_ground']=ground;out['actual_native_construction_pre_actor']=old;out['actual_native_construction_post_actor']=new;out['actual_r312_paid_site_event_time']=paid
     out['actual_exact_event_time_debit_seen']=ack and paid.get('observed_bank_delta_matches_cost_spec') is True and paid.get('observed_bank_delta')==[0,70,0] and len(paid.get('observed_bank_before',[]))==len(paid.get('observed_bank_after',[]))==3 and [x-y for x,y in zip(paid['observed_bank_before'],paid['observed_bank_after'])]==[0,70,0];persist()
     need(ack,'actual native R312 paid feedback + appended owned site/assigned builder/work/fee contract not fully verified')
    persist();return target
   def snap(name,q):
    p=a.out/name;need(not p.exists(),'no capture overwrite');p.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True))
    with Image.open(p) as im:
     need(im.size==tuple(CAP) and im.format=='PNG','actual screenshot dimensions')
     im.verify()
    with Image.open(p) as im:
     rgb=im.convert('RGB');samples=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];luma=[(77*r+150*g+29*b)/256 for r,g,b in samples]
     need(len(set(samples))>=32 and max(luma)-min(luma)>=16,'actual nonuniform compositor frame')
    return p
   page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=60000)
   q=wait('actual_native_hub_default_four',lambda q:hub(q,m,4,'mode_6'),100)
   tap('choose_six',q,button(q,'mode_6'));q2=wait('actual_native_hub_selected_six',lambda q:hub(q,m,6,'start_selected'),25)
   need(q['r']['scene_instance']==q2['r']['scene_instance'] and q['r']['epoch']==q2['r']['epoch'],'same real title instance')
   need(title_cards(q2,m,6),'actual single-screen 3 native battlefield cards, safe visible mode/start clips')
   title_img=snap('actual-next-native-single-screen-title-1280x720.png',q2)
   title_after=wait('actual_single_screen_title_raster_bracket',lambda z:title_cards(z,m,6) and z['r']['scene_instance']==q2['r']['scene_instance'] and (z.get('draw') or {}).get('count',0)>(q2.get('draw') or {}).get('count',0),25)
   out['actual_title_screenshot_pass']=True;font_pre=q2['r']['title_modes'].get('r316_title_locale',{});font_post=title_after['r']['title_modes'].get('r316_title_locale',{});out['actual_title_font_runtime_binding_metadata_qualified']=font_pre==font_post and all(font_pre.get(k) is True for k in ('actual_title_local_only','actual_primary_font_retained','actual_owner_locale_unchanged')) and font_pre.get('actual_missing_hk_glyphs')==[];out['actual_title_font_scope']={'actual_static_font_source_and_import_pins_qualified':True,'actual_native_runtime_metadata_pre':font_pre,'actual_native_runtime_metadata_post':font_post,'prior_visible_missing_glyphs':['均','衡','編','腦','紀','錄','非'],'actual_manual_current_raster_glyph_review_pending':True};out['title_screenshot']={'path':title_img.name,'sha256':sha(title_img),'actual_pixels':True,'raster':CAP,'actual_native_battlefield_cards':3,'actual_native_route_admitted':[2,4,6],'actual_optional_static_six_map_authenticated_pre':q2['r']['title_modes']['r306_static_six_map_authenticated'],'actual_optional_static_six_map_authenticated_post':title_after['r']['title_modes']['r306_static_six_map_authenticated'],'actual_atlas_auth_is_not_start_gate':True,'actual_manual_status_review_pending':True,'actual_unavailable_modes_in_current_private_route':[]};persist()
   out['actual_title_atlas_geometry_bracket_qualified']=title_atlas(q2) and title_atlas(title_after);out['actual_title_atlas_scope']={'actual_independent_optional_gate':True,'pre':q2['r']['title_modes'].get('r323_actual_atlas_layout',{}),'post':title_after['r']['title_modes'].get('r323_actual_atlas_layout',{}),'actual_manual_diagram_pixels_pending':True,'actual_2_and_4_schematic_not_real_map':True,'actual_six_authored_keep_objective_map_not_current_battle':True};persist()
   tap('start_six',title_after,button(title_after,'start_selected'))
   op=wait('actual_six_native_active',lambda q:active(q,m),180);same=ident(op);out['actual_route_pass']=True;out['actual_r328_first_current_route_publication']=r328_route_observation(op);persist()
   # First already-valid current native six route, before *any* optional
   # art wait. Preserve genuine compositor immediately, even if the later
   # route freshness/capture bracket fails. No art settle delays gameplay.
   img=None
   try:
    img=snap('actual-next-six-opening-1280x720.png',op)
    out['actual_opening_cartway_pre_qualified']=cartway(op);out['actual_opening_pine_fallback_pre_qualified']=pine_fallback(op);out['actual_opening_pine_fallback_pre_native']=op['n'].get('r293_native_woodland',{}).get('r332_native_pine_fallback');out['actual_opening_cartway_pre_native']=op['n'].get('r142_native_ground');out['actual_opening_raster_captured_immediately']=True;out['actual_opening_raster_raw']={'path':img.name,'sha256':sha(img),'actual_pixels':True,'raster':CAP,'actual_pre_route_tick':op['r']['tick'],'actual_pre_route_age_ms':op['routeAge'],'actual_pre_six_age_ms':op['sixAge'],'actual_pre_draw_age_ms':op['draw']['age'],'actual_post_route_not_yet_bracketed':True};persist()
   except Exception as e:out['actual_opening_capture_hold']=repr(e);persist()
   def opening_bracket(after):
    # No polling, no art gate. Any actual later fresh same-match native
    # observation can close the opening real compositor bracket.
    if img is None or out['actual_screenshot_pass'] or not active(after,m,same) or after['draw']['count']<=op['draw']['count']:return False
    out['actual_same_R330_opening_ground_projection']=same_projection(op,prior_q) and same_projection(after,prior_q)
    out['actual_opening_cartway_bracket_qualified']=cartway(op) and cartway(after);out['actual_opening_pine_fallback_bracket_qualified']=pine_fallback(op) and pine_fallback(after) and {x['stock'] for x in op['n']['r293_native_woodland']['r332_native_pine_fallback']['actual_current_fallback_rows']}=={x['stock'] for x in after['n']['r293_native_woodland']['r332_native_pine_fallback']['actual_current_fallback_rows']};out['actual_opening_pine_fallback_post_native']=after['n'].get('r293_native_woodland',{}).get('r332_native_pine_fallback');out['actual_screenshot_pass']=True;out['screenshot']={'path':img.name,'sha256':sha(img),'actual_native_tick_bracket':[op['r']['tick'],after['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True,'scope':'first genuine fresh six route before any optional art wait; later current native/draw bracket only; independent actual fallback/road scope'};out['actual_opening_raster_raw']['actual_post_route_not_yet_bracketed']=False;persist();return True
   # A read-only immediate post observation is useful but never a wait or
   # gate to paid input. Archive if valid; selected state may close later.
   try:
    post_open=page.evaluate(obs)
    if opening_bracket(post_open):out['receipts']['actual_immediate_six_opening_raster_bracket']=post_open;persist()
   except Exception as e:out['actual_opening_post_observation_hold']=repr(e);persist()
   def art_binding_pair(op,after):
    # Independent later art screenshot proof; never changes input outcome.
    out['actual_worker_2k_bracket_qualified']=worker_art(op) and worker_art(after) and bool({x['id'] for x in op['n']['r316_native_worker_wool']['actual_current_rows']} & {x['id'] for x in after['n']['r316_native_worker_wool']['actual_current_rows']});out['actual_worker_art_scope']={'pre':op['n'].get('r316_native_worker_wool'),'post':after['n'].get('r316_native_worker_wool'),'actual_not_full_body_2k':True,'other_original_legacy_dimensions_source_only':[[1024,512],[256,256]]}
    out['actual_cap_bracket_qualified']=caps(op) and caps(after);out['actual_cap_scope']={'pre':op['n'].get('r142_native_keep',{}).get('r306_six_authentic_coping_gate'),'post':after['n'].get('r142_native_keep',{}).get('r306_six_authentic_coping_gate'),'actual_unique_source_triangles':2132 if out['actual_cap_bracket_qualified'] else None}
    out['actual_woodland_packed_auth_bracket_qualified']=woodland_auth(op) and woodland_auth(after)
    out['actual_hud_geometry_bracket_qualified']=hud(op)[0] and hud(after)[0];out['actual_hud_portrait_before_or_selected_qualified']=bool(hud(op)[1] and hud(after)[1]);out['actual_hud_opening_scope']={'pre':op['n'].get('r301_native_hud'),'post':after['n'].get('r301_native_hud'),'actual_pinned_visible_portraits_pre':hud(op)[1],'actual_pinned_visible_portraits_post':hud(after)[1]}
    out['actual_woodland_bracket_qualified']=woodland(op) and woodland(after) and {x['stock'] for x in op['n']['r293_native_woodland']['actual_current_groves']}=={x['stock'] for x in after['n']['r293_native_woodland']['actual_current_groves']}
    out['actual_masonry_bracket_qualified']=castle(op)[0] and castle(after)[0];out['actual_forecourt_bracket_qualified']=castle(op)[1] and castle(after)[1]
    out['actual_visual_binding_scope']={'woodland_pre':op['n'].get('r293_native_woodland'),'woodland_post':after['n'].get('r293_native_woodland'),'keep_pre':op['n'].get('r142_native_keep'),'keep_post':after['n'].get('r142_native_keep'),'actual_bark_and_leaf_normals_not_2k':True,'actual_optional_curtain_observed_current':castle(op)[0] and castle(after)[0],'manual_visual_quality_pending':True}
    out['actual_later_cartway_bracket_qualified']=cartway(op) and cartway(after);out['actual_later_pine_fallback_bracket_qualified']=pine_fallback(op) and pine_fallback(after);out['actual_terrain_bracket_qualified']=terrain(op) and terrain(after) and not out['errors'] and op['canvas']['gl'].get('maxTextureImageUnits',0)>0 and after['canvas']['gl'].get('maxTextureImageUnits',0)>0
    out['actual_terrain_scope']={'pre':op['n'].get('r142_native_ground'),'post':after['n'].get('r142_native_ground'),'original_roughness_bound':False,'actual_prior_R330_ground':prior_q['n'].get('r142_native_ground'),'prior_screenshot_sha256':h330['screenshot']['sha256'],'actual_same_projection_not_full_camera_pose':same_projection(op,prior_q) and same_projection(after,prior_q),'actual_existing_gl_limits_pre':op['canvas']['gl'],'actual_existing_gl_limits_post':after['canvas']['gl'],'source_declared_sampler2D_count':23,'actual_gpu_sampler_active_count_measured':False,'actual_shader_error_count':len(out['errors']),'source_road_rgba8_format_verified_by_pinned_source_only':True,'actual_gpu_texture_format_or_coverage_percent_measured':False,'actual_fog_route_and_current_road_binding_qualified':out['actual_terrain_bracket_qualified'],'actual_iPhone_compatible':False}
    persist()
   def current_product_visual(label,q):
    # At most one actual candidate capture once original 2K material or
    # 5-tree data already exists. No polling to wait for art to load.
    if out.get('actual_R354_product_visual_attempted') or not active(q,m,same):return
    keep=keep_wood_iron(q);trees=dense_current_groves(q)
    if keep is None and not trees:return
    out['actual_R354_product_visual_attempted']=True
    oldq=h346['receipts']['actual_later_art_before'];oldpost=h346['receipts']['actual_later_art_after'];oldtree=h346['receipts']['actual_native_house_builder_work_finished']
    keepbox=[780,275,1005,465];treebox=[681,473,802,621]
    shot=snap('actual-next-six-product-visual-1280x720.png',q)
    out['actual_R354_product_visual']={'actual_attempt_phase':label,'path':shot.name,'sha256':sha(shot),'actual_pixels':True,'raster':CAP,'actual_pre_tick':q['r']['tick'],'actual_post_draw_bracket_qualified':False,'actual_keep_pre':keep,'actual_dense_groves_pre':trees,'actual_keep_crop_box':keepbox,'actual_forest_crop_box':treebox,'actual_keep_crop_pre_clear':fixed_crop_clear(q,keepbox) and fixed_crop_clear(oldq,keepbox),'actual_forest_crop_pre_clear':fixed_crop_clear(q,treebox) and fixed_crop_clear(oldtree,treebox),'actual_full_camera_pose_independently_measured':False,'actual_manual_visual_review_needed':True};out['receipts']['actual_R354_product_visual_before']=q;persist()
    try:
     after=wait('actual_R354_product_visual_fresh_draw_bracket',lambda z:active(z,m,same) and z['draw']['count']>q['draw']['count'] and same_projection(z,q),8)
     after_keep=keep_wood_iron(after);after_trees=dense_current_groves(after);v=out['actual_R354_product_visual'];v.update(actual_post_tick=after['r']['tick'],actual_post_draw_bracket_qualified=True,actual_keep_post=after_keep,actual_dense_groves_post=after_trees,actual_same_prior_keep_native_projection=same_projection(q,oldq) and same_projection(after,oldpost),actual_same_prior_forest_native_projection=same_projection(q,oldtree) and same_projection(after,oldtree));out['receipts']['actual_R354_product_visual_after']=after
     out['actual_R354_original_keep_wood_iron_bracket_qualified']=bool(keep and keep==after_keep and v['actual_same_prior_keep_native_projection'] and v['actual_keep_crop_pre_clear'] and fixed_crop_clear(after,keepbox))
     out['actual_R354_dense_tree_bracket_qualified']=bool(trees and trees==after_trees and set(trees)=={1,4} and v['actual_same_prior_forest_native_projection'] and v['actual_forest_crop_pre_clear'] and fixed_crop_clear(after,treebox))
    except Exception as exc:out['actual_R354_product_visual_hold']=repr(exc);out['blocked_phase']=None
    persist()
   # Production progression: one physical command per semantic intention,
   # no repeated house/barracks/spear purchase or synthetic native calls.
   def visible_site(row,siteid):
    st=next((x for x in row.get('current_visible_own_sites',[]) if x.get('id')==siteid),None)
    return st if st and row.get('selected_facility')==siteid and st.get('kind')=='barracks' and st.get('owner')==0 else None
   def close_grid_if_obscuring(label,q,logical):
    blocked=any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in q['n'].get('world_input_exclusions',[]))
    if not blocked:return q
    btn=hud_btn(q,'close');need(btn is not None,'native UI obscures site and no actual safe close button')
    tap(label+'_close_native_grid',q,btn,same,False)
    return wait(label+'_current_grid_closed',lambda z:active(z,m,same) and not any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in z['n'].get('world_input_exclusions',[])),25)
   def inspect_site(label,site):
    q=wait(label+'_actual_current_route',lambda z:active(z,m,same) and z['n'].get('pending')=='' and z['n'].get('ground') is not None,25)
    g=q['n']['ground'];cell=site['cell'];logical=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)]
    q=close_grid_if_obscuring(label,q,logical);need(q['n']['ground']==g,'actual current site projection unchanged')
    p=point(q,logical);need(all(32<=p[i]<=CAP[i]-32 for i in range(2)),'actual visible site centre in safe raster')
    # The prior separate evaluation raced the selected fresh publication.
    # Re-acquire exact live raw center AND 19 footprint bytes, same native
    # model/epoch, current visibility and same projection in a single browser
    # callback. No extra evaluation/logging/persistence before one real touch.
    cfg={'model':same[1],'epoch':same[2],'site':site,'ground':g}
    expr='()=>{'+gates+(D/'site-inspection.js').read_text()+';return siteInspectionCandidate('+json.dumps(cfg,separators=(',',':'))+');}'
    need(label not in out['touches'],'one physical site inspection attempt')
    try:target=page.wait_for_function(expr,timeout=min(25000,int((deadline-time.monotonic())*1000)),polling='raf').json_value()
    except Exception as exc:
     out['blocked_phase']=label+'_fresh_site_visibility_acquisition';out['actual_current_site_visibility_HOLD']=repr(exc);persist();raise
    fog=target['site_fog'];need(fog['qualified'] and fog['site']==site['id'] and fog['cell']==cell and fog['model']==same[1] and fog['epoch']==same[2] and fog['footprint_count']==19 and exact_compact_barracks_rows(cell,[x['cell'] for x in fog['samples']]) and all(x['current_visibility_byte']>0 for x in fog['samples']) and fresh(fog['route_age_ms']) and fresh(fog['six_age_ms']) and target['ground']==g and target['actual_dom_canvas_hit'],'exact current native raw site centre and footprint acquisition')
    serial=target['serial'];before=target['event_count']
    page.touchscreen.tap(*target['point'])
    out['touches'][label]={'point':target['point'],'target':target,'actual_no_intervening_action':True,'actual_site_visibility_pre_touch_qualified':True};persist()
    obs_after=wait(label+'_events',lambda x:len(x['events'])>=before+2,15);ev=obs_after['events'][before:]
    out['touches'][label]['events']=ev;persist();need(len(ev)==2 and [x['type'] for x in ev]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in ev) and all(x['model']==same[1] and x['sixModel']==same[1] and x['routeEpoch']==same[2] for x in ev) and ev[0]['at']>=target['observed_browser_ms'],'one trusted native site touch, actual event identity')
    z=wait(label+'_native_pair',lambda x:native_pair(x,serial,ev,same[1],same[2]) is not None,35);pair=native_pair(z,serial,ev,same[1],same[2]);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()
    actual=visible_site(pair[-1]['after'],site['id']);need(actual and actual.get('cell')==site['cell'] and actual.get('footprint')==site['footprint'],'actual same paid barracks native inspection identity');return z,pair[-1]['after'],actual
   try:
    # One fixed native GUI control. Actual pressed callback recomputes
    # current visible owned cargo0 non-builder; no moving actor chase.
    q=wait('actual_native_worker_shortcut_visible_enabled',lambda z:shortcut_ready(z,m,same),55)
    before_observer,before_row=shortcut_observation(q);out['actual_worker_shortcut_before']={'observer':before_observer,'native_button_row':before_row,'canonical_button_row_sha256':canonical_button_row_sha(before_row),'route_tick':q['r']['tick'],'native_tick':q['n']['tick']};persist()
    tap('select_worker_via_native_hud',q,hud_btn(q,'worker_shortcut'),same,False)
    selected=wait('actual_native_worker_shortcut_callback_current_route_compact',lambda z:shortcut_selected(z,m,same,q),35)
    after_observer,after_row=shortcut_observation(selected);last=after_observer['actual_last_native_selection'];actor=last['actor']
    out['actual_worker_shortcut_after']={'observer':after_observer,'native_button_row':after_row,'canonical_button_row_sha256':canonical_button_row_sha(after_row),'route_tick':selected['r']['tick'],'native_tick':selected['n']['tick']};out['actual_native_worker_shortcut_event_time_callback']=last;out['actual_native_worker_shortcut_dispatch_pass']=True
    opening_bracket(selected);out['actual_r328_selected_current_route_publication']=r328_route_observation(selected);out['actual_selection_pass']=True;out['actual_worker_selection_pass']=True;out['actual_native_route_compact_selected_crosscheck']=True;persist()
    if hud_btn(selected,'barracks') is None:
     q=wait('actual_native_command_reopen',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'open') is not None,25);tap('reopen_native_commands',q,hud_btn(q,'open'),same,False)
    q=wait('actual_native_paid_barracks_button',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'barracks') is not None,25)
    out['actual_native_barracks_button_bank']=q['n']['bank'];persist();tap('arm_native_barracks',q,hud_btn(q,'barracks'),same,False)
    armed=wait('actual_native_barracks_armed',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='barracks',25);out['actual_barracks_armed']=True;persist()
    pic=snap('actual-next-six-armed-barracks-1280x720.png',armed);out['actual_barracks_armed_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_cartway_pre_capture':cartway(armed),'actual_native_pine_fallback_pre_capture':pine_fallback(armed)};persist()
    opt=wait('actual_native_visible_barracks_ground_candidates',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='barracks' and bool(q.get('groundCandidates')),35)
    try:current_product_visual('preplacement_current_if_ready',opt)
    except Exception as exc:out['actual_R354_product_visual_hold']=repr(exc);persist()
    goal=opt['groundCandidates'][0];need(goal['cell']!=[47,-119] and goal['actual_native_local_clear_footprint']['actual_static_road_cells']==[] and exact_compact_barracks_preview(goal['actual_native_local_clear_footprint']) and goal['native_legal_permission_claimed'] is False,'one genuinely locally clear current full barracks footprint, not old road')
    out['actual_native_locally_clear_candidate_observed']=True;out['actual_barracks_placement_candidate']=goal;persist()
    # Earlier candidate only diagnostic, never frozen aim as worker gathers.
    cfg={'model':same[1],'epoch':same[2],'selected':actor,'pending':'barracks','ground':opt['n']['ground']};acquire_and_tap('place_native_barracks',cfg,30)
    out['actual_barracks_live_acquired_placement_candidate']=cfg['goal'];out['actual_prior_barracks_candidate_not_frozen']=True;persist()
    accepted=wait('actual_native_barracks_builder_current',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='' and q['r']['own_selected'][0]['mode']=='build',35);opening_bracket(accepted);out['actual_r328_paid_current_route_publication']=r328_route_observation(accepted)
    site=out['actual_r312_paid_site_event_time']['native_site'];pic=snap('actual-next-six-barracks-paid-foundation-1280x720.png',accepted);out['foundation_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':accepted['r']['tick'],'actual_native_cartway_pre_capture':cartway(accepted),'actual_native_woodland_pre_capture':woodland(accepted),'actual_native_pine_fallback_pre_capture':pine_fallback(accepted)};persist()
    try:
     progress=wait('actual_current_barracks_builder_progress',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>=accepted['r']['tick']+25 and q['r']['own_selected'][0]['mode']=='build',55);pic=snap('actual-next-six-barracks-progress-1280x720.png',progress);out['progress_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'actual_native_tick':progress['r']['tick'],'raster':CAP,'actual_native_cartway_pre_capture':cartway(progress),'actual_native_woodland_pre_capture':woodland(progress),'actual_native_pine_fallback_pre_capture':pine_fallback(progress)};persist()
    except Exception as e:out['optional_progress_hold']=repr(e);out['blocked_phase']=None;persist()
    done=wait('actual_native_barracks_builder_work_finished',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>accepted['r']['tick'] and q['r']['own_selected'][0]['mode']!='build',200);pic=snap('actual-next-six-barracks-builder-finished-1280x720.png',done);out['actual_build_mode_finished_observed']=True;out['completion_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':done['r']['tick']};persist()
    q,finished,actual=inspect_site('inspect_completed_barracks',site);out['actual_completed_site_event_time']=actual
    out['actual_authoritative_site_completion_literal_zero']=actual['work_remaining']==0;out['actual_authoritative_site_completion_pass']=actual.get('done') is True and 0<=actual['work_remaining']<=.00001 and not actual['actual_current_visible_assigned_builder'];out['actual_construction_completion_unverified']=not out['actual_authoritative_site_completion_pass'];persist();need(out['actual_authoritative_site_completion_pass'],'actual native same site done/remaining <= original threshold not observed')
    # The existing actual builder-finished frame can bracket the current
    # authenticated native masonry only if the successor publishes its real
    # observer and the same actual owned completed site remains bound.
    before_masonry=barracks_masonry_row(done,site);after_masonry=barracks_masonry_row(q,site);crop=barracks_masonry_crop(done,site)
    has_observer='r345_native_paid_barracks_masonry' in (done['n'].get('r301_native_hud') or {}) and 'r345_native_paid_barracks_masonry' in (q['n'].get('r301_native_hud') or {})
    out['actual_paid_barracks_masonry_scope']={'actual_web_observer_present':has_observer,'actual_before_current_paid_site':before_masonry,'actual_after_current_paid_site':after_masonry,'actual_roof_door_iron_window_2k_claim':False,'actual_previous_pixels':[512,512,512],'actual_original_pixels':[2048,2048,2048],'actual_source_rows':8,'actual_source_triangles':3252,'actual_raw_screenshot':out['completion_screenshot'],'actual_crop_scope':crop,'actual_same_ground_projection':same_projection(done,q),'actual_phone_verified':False}
    out['actual_paid_barracks_masonry_bracket_qualified']=bool(has_observer and before_masonry and before_masonry==after_masonry and out['actual_authoritative_site_completion_pass'] and active(done,m,same) and active(q,m,same) and q['draw']['count']>done['draw']['count'] and same_projection(done,q) and crop['inside_canvas'] and not crop['actual_native_ui_exclusion_overlaps'])
    if not out['actual_paid_barracks_masonry_bracket_qualified']:out['actual_paid_barracks_masonry_HOLD']='R354 current actual native binder/observer not qualified, or current complete same-site/visibility/raw bracket/clear crop failed; no art claim'
    finish_pre=r366_finish_row(done,site);finish_post=r366_finish_row(q,site)
    out['actual_R366_paid_barracks_roof_door_scope']={'same_paid_site':site['id'],'before':finish_pre,'after':finish_post,'raw':out['completion_screenshot'],'crop':crop,'actual_independent_optional_gate':True,'actual_same_projection':same_projection(done,q),'actual_full_hall_hd_claim':False}
    out['actual_R366_paid_barracks_roof_door_bracket_qualified']=bool(finish_pre and finish_pre==finish_post and out['actual_authoritative_site_completion_pass'] and active(done,m,same) and active(q,m,same) and q['draw']['count']>done['draw']['count'] and same_projection(done,q) and crop['inside_canvas'] and not crop['actual_native_ui_exclusion_overlaps'] and fixed_crop_clear(q,crop['actual_original_pixel_box']))
    persist()
    # Do not stall paid training for optional material readiness.
    need(actual['queue_count']==0 and actual['queue']==[],'same completed barracks queue empty before paid training')
    out['actual_native_before_training_site']=actual;out['actual_native_before_training_bank']=finished['bank'];persist()
    # Actual current native Training tab and one enabled native long spear button.
    if hud_btn(q,'spear') is None:
     if hud_btn(q,'training') is None:
      q=wait('actual_completed_barracks_commands_reopen',lambda z:active(z,m,same) and hud_btn(z,'open') is not None,25);tap('open_barracks_commands_for_training',q,hud_btn(q,'open'),same,False)
     q=wait('actual_native_training_category',lambda z:active(z,m,same) and hud_btn(z,'training') is not None,25);tap('select_native_training_category',q,hud_btn(q,'training'),same,False)
    train=wait('actual_native_paid_long_spear_button',lambda z:active(z,m,same) and hud_btn(z,'spear') is not None,25);purse=train['n']['bank'];need(purse[0]>=30 and purse[1]>=20,'current normal spear resource requirement')
    # Actual native original initial visible troop roster from fresh match. New
    # human spear ID >54 is never initial worker/spear/bow; no prior human paid
    # training input was issued. Source pinned original owner 0 spawn order.
    baseline={x['id'] for x in (train.get('compactAim') or {}).get('rows',[]) if x.get('kind')=='spear'};baseline|={8};out['actual_before_training_native_visible_spear_ids']=sorted(baseline);out['actual_training_before_ui_bank']=purse;persist()
    tap('train_one_paid_long_spear',train,hud_btn(train,'spear'),same,False)
    # Read actual visible native queue by a single semantic world inspection.
    # Bank delta across distinct ticks is only net observation, not same-tick
    # atomic. Source native train appends queue iff normal _pay succeeds.
    q,queued,queuedsite=inspect_site('inspect_paid_barracks_queue',site);out['actual_native_training_queue_site']=queuedsite;out['actual_training_after_inspection_bank']=queued['bank'];delta=[x-y for x,y in zip(purse,queued['bank'])];out['actual_training_observed_net_delta']=delta;out['actual_training_exact_net_30food20wood_seen']=delta==[30,20,0];out['actual_training_atomic_fee_callback_traced']=False;out['actual_training_source_normal_fee']=[30,20,0];out['actual_training_normal_fee_contract']='native train appends one queue item only after _pay(seat,spec.cost) succeeds, exact mounted source; net UI bank observation is across ticks, not atomic runtime debit'
    out['actual_paid_spear_queue_pass']=queuedsite.get('done') is True and queuedsite.get('queue_count')==1 and len(queuedsite.get('queue',[]))==1 and queuedsite['queue'][0].get('kind')=='spear' and 0<=queuedsite['queue'][0].get('remaining',-1)<=6.0;persist();need(out['actual_paid_spear_queue_pass'],'actual same paid barracks spear queue not observed; no second training attempt')
    pic=snap('actual-next-six-paid-spear-queue-1280x720.png',q);out['actual_training_queue_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':q['r']['tick']};persist()
    def spawned_candidate(z):
     if not active(z,m,same):return None
     a=z.get('compactAim') or {};rows=[x for x in a.get('rows',[]) if x.get('kind')=='spear' and x.get('id',0)>54 and x['id'] not in baseline and x.get('native_classifier_direct_id')==x['id'] and x.get('mode')=='idle' and max(abs(x['cell'][0]-site['cell'][0]),abs(x['cell'][1]-site['cell'][1]),abs(sum(x['cell'])-sum(site['cell'])))<=5]
     return rows[0] if len(rows)==1 and fresh(z.get('compactAimAge')) else None
    # If command deck overlays spawn, close once to expose current scene.
    if hud_btn(q,'close') is not None:tap('close_native_training_deck_to_view_spawn',q,hud_btn(q,'close'),same,False)
    born=wait('actual_new_visible_native_spear_candidate',lambda z:spawned_candidate(z) is not None,100);new_spear=spawned_candidate(born);sid=new_spear['id'];out['actual_new_spear_observed']=True;out['actual_new_spear_visible_candidate']=new_spear;persist()
    # Same actual facility queue completed, no extra training. This semantic
    # inspection differs from prior queue observation and never repeats command.
    late_finish=r366_finish_row(born,site);late_crop=barracks_masonry_crop(born,site)
    late_raw=None
    if not out.get('actual_R366_paid_barracks_roof_door_bracket_qualified') and late_finish and late_crop['inside_canvas'] and not late_crop['actual_native_ui_exclusion_overlaps']:
     late=snap('actual-r366-six-current-paid-barracks-roof-door-1280x720.png',born);late_raw={'path':late.name,'sha256':sha(late),'actual_pixels':True,'raster':CAP};out['actual_R366_paid_barracks_later_raw']=late_raw;persist()
    q,afterqueue,completedqueue=inspect_site('inspect_barracks_queue_after_spawn',site);out['actual_native_queue_after_spawn']=completedqueue;out['actual_native_spear_queue_depleted']=completedqueue.get('queue_count')==0 and completedqueue.get('queue')==[];persist();need(out['actual_native_spear_queue_depleted'],'actual paid spear queue not yet empty; no retry')
    if late_raw:
     post_finish=r366_finish_row(q,site);qualified=bool(late_finish and late_finish==post_finish and active(born,m,same) and active(q,m,same) and q['draw']['count']>born['draw']['count'] and same_projection(born,q) and fixed_crop_clear(q,late_crop['actual_original_pixel_box']))
     out['actual_R366_paid_barracks_roof_door_scope']={'same_paid_site':site['id'],'before':late_finish,'after':post_finish,'raw':late_raw,'crop':late_crop,'actual_independent_optional_gate':True,'actual_same_projection':same_projection(born,q),'actual_full_hall_hd_claim':False};out['actual_R366_paid_barracks_roof_door_bracket_qualified']=qualified;persist()
    if hud_btn(q,'close') is not None:tap('close_native_deck_for_new_spear_selection',q,hud_btn(q,'close'),same,False)
    cfg={'model':same[1],'epoch':same[2],'selected':None,'pending':'','selectKind':'spear','selectId':sid};acquire_and_tap('select_new_paid_spear',cfg,60)
    sel=wait('actual_new_spear_current_native_route_compact',lambda z:spear_compact_selected(z,m,same,sid),35);out['actual_new_spear_selected']=True;pic=snap('actual-next-six-new-spear-selected-1280x720.png',sel);out['actual_new_spear_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP};persist()
    move=wait('actual_new_spear_current_visible_scout_ground',lambda z:spear_compact_selected(z,m,same,sid) and bool(z.get('moveCandidates')),30);goal=move['moveCandidates'][0];out['actual_new_spear_scout_goal_candidate']=goal;persist()
    sp=r359_spear_row(sel,sid);post=r359_spear_row(move,sid);sc=spear_crop(sel,sid)
    out['actual_R359_new_paid_spear_art_scope']={'id':sid,'before':sp,'after':post,'raw':out['actual_new_spear_screenshot'],'crop':sc,'actual_same_projection':same_projection(sel,move),'actual_full_body_hd_claim':False}
    out['actual_R359_new_paid_spear_art_bracket_qualified']=bool(sp and sp==post and sc and spear_crop(move,sid)==sc and active(sel,m,same) and active(move,m,same) and move['draw']['count']>sel['draw']['count'] and same_projection(sel,move));persist()
    cfg={'model':same[1],'epoch':same[2],'selected':sid,'pending':'','ground':move['n']['ground'],'goal':goal,'move':True};acquire_and_tap('move_new_paid_spear_toward_visible_front',cfg,30)
    reached=wait('actual_new_paid_spear_native_goal_arrival',lambda z:spear_compact_selected(z,m,same,sid) and z['r']['own_selected'][0].get('cell')==goal['cell'] and z['r']['own_selected'][0].get('mode')=='idle',90);out['actual_new_spear_arrived']=True;pic=snap('actual-next-six-new-spear-arrived-1280x720.png',reached);out['actual_new_spear_arrival_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':reached['r']['tick']};persist()
    # No additional cavalry order. Arrival is an already required normal
    # native gameplay observation; collect only a genuine existing art row.
    arr_art=r359_spear_row(reached,sid);arr_crop=spear_crop(reached,sid)
    out['actual_R359_new_paid_spear_arrival_art_current']={'id':sid,'row':arr_art,'crop':arr_crop,'raw':out['actual_new_spear_arrival_screenshot'],'actual_post_draw_bracket_qualified':False,'actual_full_body_hd_claim':False}
    out['actual_R366_horse_not_purchased_in_this_witness']=True;persist()
   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()
   # Optional independent later art view, strictly after paid gameplay and
   # site completion observation. A single current route read and genuine
   # compositor only; never another user input or poll for art readiness.
   try:
    current_art=page.evaluate(obs)
    try:current_product_visual('postgame_current_only',current_art)
    except Exception as exc:out['actual_R354_product_visual_hold']=repr(exc);persist()
    if active(current_art,m,same) and (worker_art(current_art) or caps(current_art) or terrain(current_art)):
     art_img=snap('actual-next-six-later-art-1280x720.png',current_art);out['actual_later_art_screenshot']={'path':art_img.name,'sha256':sha(art_img),'actual_pixels':True,'raster':CAP,'actual_pre_native_tick':current_art['r']['tick'],'actual_post_draw_bracket_qualified':False,'actual_manual_review_pending':True};out['receipts']['actual_later_art_before']=current_art;persist()
     art_after=page.evaluate(obs)
     if active(art_after,m,same) and art_after['draw']['count']>current_art['draw']['count']:
      out['receipts']['actual_later_art_after']=art_after;out['actual_later_art_screenshot']['actual_post_draw_bracket_qualified']=True;out['actual_later_art_screenshot']['actual_post_native_tick']=art_after['r']['tick'];out['actual_later_art_screenshot']['actual_same_R330_opening_ground_projection']=same_projection(current_art,prior_q) and same_projection(art_after,prior_q);art_binding_pair(current_art,art_after)
    else:out['actual_later_optional_art_hold']='no current fresh route/art at one independent post-game observation';persist()
   except Exception as e:out['actual_later_optional_art_hold']=repr(e);persist()
   ctx.close()
 except Exception as e:out['failure']=repr(e);persist()
 finally:srv.shutdown();srv.server_close()
 out['actual_gameplay_paid_pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_native_worker_shortcut_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_paid_barracks_dispatch_pass'] and out['actual_exact_event_time_debit_seen'] and not out['errors'])
 out['pass']=bool(out['actual_gameplay_paid_pass'] and out['actual_authoritative_site_completion_pass'] and out['actual_paid_spear_queue_pass'] and out.get('actual_native_spear_queue_depleted') and out['actual_new_spear_observed'] and out['actual_new_spear_selected'] and out['actual_new_spear_move_pass'] and out['actual_new_spear_arrived'] and out['actual_screenshot_pass'] and not out['failure'] and not out['errors']);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_selection_pass','actual_move_pass','actual_screenshot_pass','actual_pause_return_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
