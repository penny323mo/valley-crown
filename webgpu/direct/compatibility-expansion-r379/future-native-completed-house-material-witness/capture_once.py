#!/usr/bin/env python3
"""Future separately sealed one private six-player Web session, existing native HUD worker shortcut, genuine paid gameplay. Source only. No replay."""
import argparse,base64,hashlib,json,math,os,pathlib,shutil,tempfile,threading,time,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
CAP=[1280,720]
from house_art_gates import exact_housing_rows,exact_housing_preview,stage_row,stage_signature,eligibility_diagnostic,leather_rows,forest_rows,keep_scope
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
def pine_non_emissive(q):
 p=(q.get('n') or {}).get('r293_native_woodland',{}).get('r332_native_pine_fallback') or {};r=p.get('r343_non_emissive') or {};rows=r.get('actual_current_rows') or []
 if not (pine_fallback(q) and r.get('candidate_ready') is True and r.get('actual_raster_verified') is False and r.get('original_shared_material_unchanged') is True and abs(r.get('configured_original_energy',0)-.18)<.0001 and r.get('configured_clone_energy')==0 and 0<len(rows)<=2 and {x['stock'] for x in rows}=={x['stock'] for x in p.get('actual_current_fallback_rows',[])}):return None
 if not all(x.get('actual_same_native_mesh_pose_layers') is True and abs(x.get('actual_original_emission_energy',0)-.18)<.0001 and x.get('actual_clone_emission_energy')==0 and x.get('actual_same_albedo_color_and_shading_properties') is True and abs(x.get('actual_same_original_alpha_threshold',0)-.19)<.0001 for x in rows):return None
 return r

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
  return ((kind=='house' and x.get('text','').startswith('民居 45木')) or (kind=='spear' and x.get('text','').startswith('長槍兵')) or (kind=='worker_shortcut' and x.get('name')=='R119SelectVisibleWorker') or (kind=='training' and x.get('name')=='TrainingCategory') or (kind=='open' and x.get('name')=='CompactGridReopen') or (kind=='close' and x.get('name')=='CompactGridClose'))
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

def roof_row(q,site):
 h=(q.get('n') or {}).get('r301_native_hud') or {};x=h.get('r341_native_house_thatch') or {}
 if not (x.get('schema')=='vc-r341-six-current-paid-house-roof/1' and x.get('actual_scope') is True and x.get('geometry_query_authority_changed') is False and x.get('actual_raster_verified') is False and x.get('phone_verified') is False):return None
 rows=[r for r in x.get('actual_current_own_visible_roofs',[]) if r.get('actual_site')==site['id']]
 if len(rows)!=1 or any(e.get('site')==site['id'] for e in x.get('actual_current_errors',[])):return None
 r=rows[0]
 def close(v,target,tolerance):return isinstance(v,(float,int)) and math.isfinite(v) and abs(v-target)<=tolerance
 expected=['dd544436986e9be6ae80996fbd132c67b38c81e8ed1b7c4384a961efe87460b7','e7b71772b830fb1a45f82cb796ace9233e5c331f4c3410aba142d8c69a8710e0','1d843bd2cf4476d1ae00c55a5d43a8a29a2dbc6e2215779bb51cee957f5893e7']
 return r if r.get('actual_role')=='thatch_l2' and r.get('actual_source_triangles')==284 and r.get('actual_previous_pixels')==[128,0,32] and r.get('actual_original_2k_pixels')==[2048,2048,2048] and r.get('actual_original_sha256')==expected and close(r.get('actual_native_repeats_before'),1.7903121673694,.07) and close(r.get('actual_native_repeats_after'),1.8518518518518516,.0001) and close(r.get('actual_physical_tile_m'),.54,.0001) and close(r.get('actual_normal_scale'),.65,.0001) and r.get('actual_same_mesh_pose_layers_shadow') is True else None

def house_point(q,cell):
 g=q['n']['ground'];logical=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)]
 return logical,point(q,logical)

def house_crop_scope(q,cell):
 logical,css=house_point(q,cell);cx,cy=[round(x) for x in css];box=[cx-82,cy-105,cx+82,cy+56];v=q['r']['viewport'];c=q['canvas']['rect']
 exclusions=[]
 for x,y,w,h in q['n'].get('world_input_exclusions',[]):
  a,b=point(q,[x,y]);d,e=point(q,[x+w,y+h])
  if min(box[2],d)>max(box[0],a) and min(box[3],e)>max(box[1],b):exclusions.append([a,b,d,e])
 return {'cell':cell,'actual_ground_logical_center':logical,'actual_css_center':css,'actual_original_pixel_box':box,'inside_canvas':0<=box[0]<box[2]<=CAP[0] and 0<=box[1]<box[3]<=CAP[1],'actual_native_ui_exclusion_overlaps':exclusions,'manual_visible_roof_review_still_required':True}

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
def same_projection(q,b):
 a=q.get('n') or {};n=b.get('n') or {}
 return a.get('ground')==n.get('ground') and a.get('viewport')==n.get('viewport') and q.get('canvas',{}).get('backing')==b.get('canvas',{}).get('backing')==CAP
def optional_r379_art_pair(q,z):
 # Only read the same real raw's existing bracketing native observations.
 # No extra commands or waits; exact material/identity or honest HOLD.
 def scopes(x):
  n=x.get('n') or {};light=n.get('r142_native_lighting') or {};l=light.get('actual_live_light') or {}
  daylight=(light.get('schema')=='vc-r142-six-native-directional-depth/1' and light.get('daylight_revision')=='R368' and light.get('actual_current_light_properties_bound') is True and light.get('actual_model_instance')==str(n.get('actual_model_instance')) and light.get('configured_key_offset_from_fixed_native_camera_deg')==32 and light.get('configured_key_elevation_deg')==50 and isinstance(light.get('configured_target_rotation'),list) and isinstance(l.get('sun_rotation_degrees'),list) and len(light['configured_target_rotation'])==len(l['sun_rotation_degrees'])==3 and all(isinstance(x,(int,float)) and isinstance(y,(int,float)) and abs(x-y)<.0001 for x,y in zip(light['configured_target_rotation'],l['sun_rotation_degrees'])) and light.get('added_light_count')==0 and light.get('actual_projection_only_not_raster') is True and light.get('changed_native_visibility_or_caster_set') is False and l.get('actual_shadow_enabled') is True and all(isinstance(l.get(k),(int,float)) and abs(l[k]-v)<.0001 for k,v in [('ambient_energy',.67),('sun_energy',1.04),('shadow_opacity',.84),('shadow_blur',1.35)]))
  f={k:v['row'].get('r368_native_directional_shadow',{}) for k,v in forest_rows(x).items() if v['stage'].startswith('mature')}
  forests={k:v for k,v in f.items() if v.get('actual_mature_native_directional_caster_enabled') is True and v.get('actual_current_conservative_projection_cells',0)>0 and v.get('actual_source_shadow_node_count',0)==15 and v.get('actual_geometry_or_native_footprint_changed') is False and v.get('original_low_resolution_normal_ceiling_retained') is True}
  a=n.get('r368_native_six_authored_archer') or {};archers={r['id']:r for r in a.get('current_rows',[]) if type(r.get('id')) is int and r.get('actual_current_original_2k_color_normal_rough')==[2048]*3 and r.get('actual_same_skin_animation_selection_and_original_equipment') is True and r.get('actual_original_author_full_mesh_triangles')==5420 and r.get('actual_other_legacy_source_triangles')==4627 and r.get('actual_original_atlas_pixels')==1024 and r.get('full_archer_hd_claim') is False} if a.get('schema')=='vc-r368-six-original-native-archer-authored-wool/1' and a.get('actual_source_authenticated') is True and a.get('actual_gameplay_mutation') is False else {}
  s=(n.get('r301_native_hud') or {}).get('r368_native_paid_stable') or {};stables={str(r['site'])+':'+r['band']:r for r in s.get('actual_current_bound_bands',[]) if type(r.get('site')) is int and r.get('band') in ('wood','roof') and r.get('roles') and all(v.get('same_mesh_pose_layers_shadow') is True and v.get('actual_color_normal_arm_pixels')==([2048,2048,2048] if r['band']=='wood' else [2048,1024,1024]) for v in r['roles']) and r.get('all_three_maps_original_2k')==(r['band']=='wood') and r.get('clay_normal_and_arm_are_1k_derivatives')==(r['band']=='roof')} if s.get('schema')=='vc-r368-current-six-authored-stable-materials/1' and s.get('actual_gameplay_geometry_changed') is False and s.get('full_stable_2k_claim') is False else {}
  return {'light':light,'light_scope_qualified':bool(daylight),'forests':forests,'archers':archers,'stables':stables,'all_forest_caster_observations':f,'archer_observer':a,'stable_observer':s}
 a,b=scopes(q),scopes(z)
 common=lambda k:sorted(str(i) for i in set(a[k])&set(b[k]) if a[k][i]==b[k][i])
 return {'pre':a,'post':b,'actual_same_ground_projection':same_projection(q,z),'actual_light_properties_same_pair':a['light_scope_qualified'] and b['light_scope_qualified'] and a['light']['actual_live_light']==b['light']['actual_live_light'] and same_projection(q,z),'actual_same_mature_shadow_caster_stocks':common('forests'),'actual_same_native_archer_role_ids':common('archers'),'actual_same_paid_stable_material_bands':common('stables'),'actual_shadow_raster_verified':False,'actual_full_archer_or_stable_hd_claim':False,'same_raw_pointer_existing_bracket_only':True,'actual_no_additional_inputs_or_waits':True,'phone_verified':False}
def safe_optional_r379_art_pair(q,z):
 try:return optional_r379_art_pair(q,z)
 except Exception as e:return {'actual_optional_observation_HOLD':repr(e),'actual_raster_verified':False,'same_raw_pointer_existing_bracket_only':True,'actual_no_additional_inputs_or_waits':True,'phone_verified':False}
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args(); st=a.stage.resolve()
 pins=read(D/'frozen-pins.json')
 # Never reuse spent R341 or old R336 witness pins.
 need(pins.get('readback_version')=='R379' and pins.get('actual_R379_reviewed_compose_sha256')==sha(W/'vc-r379-integrated-product-prep/source-receipt.json') and pins.get('actual_R379_conditional_import_seal_sha256')==sha(W/'vc-r379-next-import-recipe-prep/seal.json') and pins.get('schema')=='vc-next-live-native-house-stages-witness-pins/1' and pins.get('actual_R367_roof_completion_source_sha256')=='b3f83072f2218df13fcc097519299d1a0189b49372997e730b082197eae24449' and pins.get('actual_prior_R361_house_HOLD_sha256')=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9' and pins.get('actual_R361_indentation_only_correction_sha256')=='8c2057093ea431643966bb137a373ba28242fe63ce7b226647475a58c848968c' and pins.get('actual_house_mask_offsets')==[[-2, 1], [-1, -1], [-1, 0], [-1, 1], [-1, 2], [0, -1], [0, 0], [0, 1], [1, -2], [1, -1], [1, 0], [1, 1], [2, -1]] and sha(D/'source-receipt.json')==pins.get('prep_receipt_sha256') and pins.get('actual_prior_R346_completed_house_receipt_sha256')=='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf' and pins.get('actual_prior_R354_compact_barracks_HOLD_sha256')=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e' and pins.get('actual_r341_worker_shortcut_observer_source_sha256') and pins.get('actual_prior_R341_raw_hold_receipt_sha256')=='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6','exact successor source/import + witness receipt independently sealed; no spent R346/R354 stage')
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
 prior354=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';h354=read(prior354);need(sha(prior354)==pins['actual_prior_R354_compact_barracks_HOLD_sha256'] and not h354['actual_paid_barracks_dispatch_pass'] and h354['actual_R354_dense_tree_bracket_qualified'],'exact actual R354 current dense forest reference and preplacement HOLD');prior354q=h354['receipts']['actual_R354_product_visual_before']
 prior_q=h330['receipts']['actual_six_native_active'];rp=st/'stage-receipt.json';r=read(rp);mp=st/'native-only-manifest.json';m=read(mp)
 need(sha(rp)==pins['stage_sha256'] and sha(mp)==r['manifest_sha256']==pins['manifest_sha256'],'exact sealed adopted stage')
 need(r.get('actual_current_source_receipt_sha256')==pins['source_sha256'] and r.get('actual_current_import_receipt_sha256')==pins['import_sha256'] and r.get('actual_export_sha256')==pins['export_sha256'] and r.get('transport_variant')=='r179-exclusive-verified-mainpack-adoption' and r.get('native_only_private') and not r.get('public'),'exact source/import/export/adoption')
 flags=m['private_user_args'];need(flags==pins['flags'] and flags[-1]=='--r272-private-six-balanced-web' and len(flags)==16 and not any('ibl' in x or 'msaa' in x for x in flags),'exact six private flags only')
 files=r['files'];need(set(files)=={p.relative_to(st).as_posix() for p in st.rglob('*') if p.is_file() and p!=rp},'exact closed stage files')
 for k,v in files.items():
  p=st/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'stage exact '+k)
 need(m['pack']['sha256']==r['pack_sha256']==pins['pack_sha256'] and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'actual pack and adoption glue')
 need(shutil.disk_usage(a.out.parent).free>=100*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'safe disk headroom')
 need(not (D/'single-local-witness-consumed.json').exists(),'one current R379 witness only')
 shared=W/'vc-r368-future-six-house-roof-witness-prep/single-local-witness-consumed.json'
 with shared.open('x') as attempt:attempt.write(json.dumps({'stage':pins['stage_sha256'],'pack':pins['pack_sha256'],'actual_one_browser_attempt_reserved':True,'phone_verified':False},sort_keys=True)+'\n')
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+690
 out={'schema':'vc-next-live-native-hud-worker-paid-house-stages/1','private':True,'public':False,'phone_verified':False,'stage_sha256':sha(rp),'source_sha256':pins['source_sha256'],'import_sha256':pins['import_sha256'],'export_sha256':pins['export_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_event_time_dispatch_authoritative':True,'actual_host_compact_age_diagnostic_only_at_down':True,'actual_compact_current_aim_age_limit_ms':100,'actual_native_selection_dispatch_pass':False,'actual_native_worker_shortcut_dispatch_pass':False,'actual_native_move_dispatch_pass':False,'actual_title_screenshot_pass':False,'actual_cap_bracket_qualified':False,'actual_worker_2k_bracket_qualified':False,'actual_native_locally_clear_candidate_observed':False,'actual_native_local_footprint_event_time_clear':False,'actual_title_font_source_coverage_qualified':True,'actual_title_font_runtime_binding_metadata_qualified':False,'actual_house_armed':False,'actual_paid_house_dispatch_pass':False,'actual_roof_binding_bracket_qualified':False,'actual_paid_spear_queue_pass':False,'actual_new_spear_observed':False,'actual_new_spear_selected':False,'actual_new_spear_move_pass':False,'actual_new_spear_arrived':False,'actual_exact_event_time_debit_seen':False,'actual_authoritative_site_completion_pass':False,'actual_foundation_visual_pending_manual_review':False,'actual_construction_progress_visual_pending_manual_review':False,'actual_construction_completion_unverified':True,'actual_build_mode_finished_observed':False,'actual_woodland_bracket_qualified':False,'actual_woodland_packed_auth_bracket_qualified':False,'actual_hud_geometry_bracket_qualified':False,'actual_hud_portrait_before_or_selected_qualified':False,'actual_native_route_compact_selected_crosscheck':False,'actual_masonry_bracket_qualified':False,'actual_forecourt_bracket_qualified':False,'actual_selection_aim_fresh_at_down':False,'actual_move_aim_fresh_at_down':False,'actual_stale_aim_inconclusive':False,'actual_worker_selection_pass':False,'actual_idle_soldier_selection_pass':False,'actual_terrain_bracket_qualified':False,'actual_same_R330_opening_ground_projection':False,'actual_route_pass':False,'actual_selection_pass':False,'actual_move_pass':False,'actual_arrival_pass':False,'actual_pause_return_pass':False,'actual_screenshot_pass':False,'actual_browser_run':True,'actual_R346_formation_verified':False,'actual_R346_paid_barracks_masonry_verified':False,'actual_R346_save_verified':False,'actual_R343_pine_non_emissive_opening_bracket_qualified':False,'pass':False,'failure':None,'blocked_phase':None,'errors':[],'receipts':{},'touches':{},'responses':[]}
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
    if label=='place_native_house':
     chosen=target['actual_chosen_ground_goal']
     need(chosen['cell']!=[47,-119] and chosen['actualSelectedId']==cfg['selected'] and chosen['css']==target['point'] and chosen['actualModelTick']==target['actual_local_preview_tick'] and chosen['actual_native_local_clear_footprint']==target['actual_current_native_local_placement'],'actual exact dynamically acquired current native house goal identity')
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
     ok=bool(old and new and down_native['before']['picked']==[actor['id']] and up_native['after']['picked']==[actor['id']] and down_native['before']['pending']=='housing' and up_native['after']['pending']=='' and old['mode']!='build' and ground==cfg['goal']['cell'] and down_native.get('native_current_visible_ground_cell')==ground and new.get('mode')=='build' and new.get('kind')=='worker')
     preview=up_native.get('r316_native_visible_placement_footprint') or {};out['actual_r316_event_time_footprint']=preview;out['actual_native_placement_feedback_detail']=up_native.get('r316_actual_native_placement_feedback_detail');out['actual_native_local_footprint_event_time_clear']=bool(preview.get('cell')==ground and preview.get('full_current_visible') is True and preview.get('native_local_clear_only') is True and preview.get('native_legal_permission_claimed') is False and exact_housing_preview(preview) and preview.get('actual_static_road_cells')==[] and preview.get('known_blocked_cells')==0 and all(not x.get('blockers') for x in preview.get('actual_native_footprint',[])))
     paid=up_native.get('r312_native_paid_transition') or {};site=paid.get('native_site') or {};b=site.get('actual_current_visible_assigned_builder') or {}
     ack=bool(ok and out['actual_native_local_footprint_event_time_clear'] and paid.get('native_paid_placement_ack') is True and paid.get('actual_new_owned_site_append') is True and paid.get('actual_placement_feedback_paid') is True and paid.get('requested_current_visible_cell')==ground and paid.get('requested_cell_equals_actual_site') is True and site.get('cell')==ground and site.get('owner')==0 and site.get('kind')=='housing' and site.get('done') is False and isinstance(site.get('id'),int) and site['id']>=0 and site.get('native_work_duration_spec')==12 and site.get('work_remaining')==12 and site.get('native_cost_spec')==[0,45,0] and site.get('footprint_count')==13 and site.get('legacy_pad') is False and exact_housing_rows(site.get('cell'),site.get('footprint')) and {tuple(z['cell']) for z in preview['actual_native_footprint']}=={tuple(z) for z in site['footprint']} and site.get('footprint_count')<=128 and b.get('id')==actor['id'] and b.get('kind')=='worker' and b.get('mode')=='build' and paid.get('payment_inferred_from_bank_delta') is False and paid.get('actual_pay_function_traced') is False and paid.get('native_payment_contract')=='native _build_site appends this site only after _pay succeeds')
     out['actual_paid_house_dispatch_pass']=ack;out['actual_native_construction_ground']=ground;out['actual_native_construction_pre_actor']=old;out['actual_native_construction_post_actor']=new;out['actual_r312_paid_site_event_time']=paid
     out['actual_exact_event_time_debit_seen']=ack and paid.get('observed_bank_delta_matches_cost_spec') is True and paid.get('observed_bank_delta')==[0,45,0] and len(paid.get('observed_bank_before',[]))==len(paid.get('observed_bank_after',[]))==3 and [x-y for x,y in zip(paid['observed_bank_before'],paid['observed_bank_after'])]==[0,45,0];persist()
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
    prior342=h342['receipts']['actual_six_native_active'];p0=pine_non_emissive(op);p1=pine_non_emissive(after);old342=h342['actual_opening_pine_fallback_pre_native'];priorstocks={x['stock'] for x in old342['actual_current_fallback_rows']}
    out['actual_R343_pine_non_emissive_opening_bracket_qualified']=bool(p0 and p1 and {x['stock'] for x in p0['actual_current_rows']}=={x['stock'] for x in p1['actual_current_rows']}==priorstocks)
    out['actual_R343_pine_non_emissive_opening_scope']={'actual_native_pre':p0,'actual_native_post':p1,'actual_prior_R342_baseline_raw_sha256':h342['screenshot']['sha256'],'actual_same_R342_ground_projection':same_projection(op,prior342) and same_projection(after,prior342),'actual_full_camera_pose_independently_measured':False,'actual_manual_brightness_comparison_pending':True,'actual_current_source_not_all_2k':True,'phone_verified':False}
    out['actual_opening_cartway_bracket_qualified']=cartway(op) and cartway(after);out['actual_opening_pine_fallback_bracket_qualified']=pine_fallback(op) and pine_fallback(after) and {x['stock'] for x in op['n']['r293_native_woodland']['r332_native_pine_fallback']['actual_current_fallback_rows']}=={x['stock'] for x in after['n']['r293_native_woodland']['r332_native_pine_fallback']['actual_current_fallback_rows']};out['actual_opening_pine_fallback_post_native']=after['n'].get('r293_native_woodland',{}).get('r332_native_pine_fallback');out['actual_screenshot_pass']=True;out['screenshot']={'path':img.name,'sha256':sha(img),'actual_native_tick_bracket':[op['r']['tick'],after['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True,'scope':'first genuine fresh six route before any optional art wait; later current native/draw bracket only; independent actual fallback/road scope'};out['actual_R379_opening_native_art_scope']=safe_optional_r379_art_pair(op,after);out['actual_opening_raster_raw']['actual_post_route_not_yet_bracketed']=False;out['actual_R357_opening_woodland_pre']=forest_rows(op);out['actual_R357_opening_woodland_post']=forest_rows(after);out['actual_R355_opening_leather_pre']=leather_rows(op);out['actual_R355_opening_leather_post']=leather_rows(after);persist();return True
   # A read-only immediate post observation is useful but never a wait or
   # gate to paid input. Archive if valid; selected state may close later.
   try:
    post_open=page.evaluate(obs)
    if opening_bracket(post_open):out['receipts']['actual_immediate_six_opening_raster_bracket']=post_open;persist()
   except Exception as e:out['actual_opening_post_observation_hold']=repr(e);persist()
   def art_binding_pair(op,after):
    # Independent later art screenshot proof; never changes input outcome.
    out['actual_independent_art_woodland_pre']=forest_rows(op);out['actual_independent_art_woodland_post']=forest_rows(after);out['actual_independent_art_leather_pre']=leather_rows(op);out['actual_independent_art_leather_post']=leather_rows(after);persist()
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
   # Primary roof qualification: one genuine paid housing only.
   # No training command in this independent variant.
   def visible_site(row,siteid):
    st=next((x for x in row.get('current_visible_own_sites',[]) if x.get('id')==siteid),None)
    return st if st and row.get('selected_facility')==siteid and st.get('kind')=='housing' and st.get('owner')==0 else None
   def close_grid_if_obscuring(label,q,logical):
    blocked=any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in q['n'].get('world_input_exclusions',[]))
    if not blocked:return q
    btn=hud_btn(q,'close');need(btn is not None,'native UI obscures site and no actual safe close button')
    tap(label+'_close_native_grid',q,btn,same,False)
    return wait(label+'_current_grid_closed',lambda z:active(z,m,same) and not any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in z['n'].get('world_input_exclusions',[])),25)
   def inspect_site(label,site):
    q=wait(label+'_actual_current_route',lambda z:active(z,m,same) and z['n'].get('pending')=='' and z['n'].get('ground') is not None,25)
    g=q['n']['ground'];cell=site['cell'];logical,p=house_point(q,cell)
    q=close_grid_if_obscuring(label,q,logical);need(q['n']['ground']==g,'actual current site projection unchanged')
    need(all(32<=p[i]<=CAP[i]-32 for i in range(2)),'actual visible site centre inside raster')
    # The prior separate evaluation returned false; exact failed subcondition was unobserved.
    # Re-acquire exact live raw center AND 13 footprint bytes, same native
    # model/epoch, current visibility and same projection in a single browser
    # callback. No extra evaluation/logging/persistence before one real touch.
    cfg={'model':same[1],'epoch':same[2],'site':site,'ground':g}
    expr='()=>{'+gates+(D/'site-inspection.js').read_text()+';return siteInspectionCandidate('+json.dumps(cfg,separators=(',',':'))+');}'
    need(label not in out['touches'],'one physical site inspection attempt')
    try:target=page.wait_for_function(expr,timeout=min(25000,int((deadline-time.monotonic())*1000)),polling='raf').json_value()
    except Exception as exc:
     out['blocked_phase']=label+'_fresh_site_visibility_acquisition';out['actual_current_site_visibility_HOLD']=repr(exc);persist();raise
    fog=target['site_fog'];need(fog['qualified'] and fog['site']==site['id'] and fog['cell']==cell and fog['model']==same[1] and fog['epoch']==same[2] and fog['footprint_count']==13 and exact_housing_rows(cell,[x['cell'] for x in fog['samples']]) and all(x['current_visibility_byte']>0 for x in fog['samples']) and fresh(fog['route_age_ms']) and fresh(fog['six_age_ms']) and target['ground']==g and target['actual_dom_canvas_hit'],'exact current native raw site centre and footprint acquisition')
    serial=target['serial'];before=target['event_count']
    page.touchscreen.tap(*target['point'])
    out['touches'][label]={'point':target['point'],'target':target,'actual_no_intervening_action':True,'actual_site_visibility_pre_touch_qualified':True};persist()
    obs_after=wait(label+'_events',lambda x:len(x['events'])>=before+2,15);ev=obs_after['events'][before:]
    out['touches'][label]['events']=ev;persist();need(len(ev)==2 and [x['type'] for x in ev]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in ev) and all(x['model']==same[1] and x['sixModel']==same[1] and x['routeEpoch']==same[2] for x in ev) and ev[0]['at']>=target['observed_browser_ms'],'one trusted native site touch, actual event identity')
    z=wait(label+'_native_pair',lambda x:native_pair(x,serial,ev,same[1],same[2]) is not None,35);pair=native_pair(z,serial,ev,same[1],same[2]);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()
    actual=visible_site(pair[-1]['after'],site['id']);need(actual and actual.get('cell')==site['cell'] and actual.get('footprint')==site['footprint'] and exact_housing_rows(site['cell'],actual['footprint']) and actual.get('native_cost_spec')==[0,45,0] and actual.get('footprint_count')==13 and actual.get('legacy_pad') is False,'actual same paid house native inspection identity and current full footprint');return z,pair[-1]['after'],actual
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
    if hud_btn(selected,'house') is None:
     q=wait('actual_native_command_reopen',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'open') is not None,25);tap('reopen_native_commands',q,hud_btn(q,'open'),same,False)
    q=wait('actual_native_paid_house_button',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'house') is not None,25)
    out['actual_native_house_button_bank']=q['n']['bank'];persist();tap('arm_native_house',q,hud_btn(q,'house'),same,False)
    armed=wait('actual_native_house_armed',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing',25);out['actual_house_armed']=True;persist()
    pic=snap('actual-next-six-armed-house-1280x720.png',armed);out['actual_house_armed_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP};persist()
    opt=wait('actual_native_visible_house_ground_candidates',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing' and bool(q.get('groundCandidates')),35)
    # Prefer old R330 centre only if it is among actual visible clear current
    # native candidates! Never force historical coordinate or cheat.
    goal=next((x for x in opt['groundCandidates'] if x['cell']==[42,-106]),opt['groundCandidates'][0]);need(goal['cell']!=[47,-119] and goal['actual_native_local_clear_footprint']['actual_static_road_cells']==[] and exact_housing_preview(goal['actual_native_local_clear_footprint']) and goal['native_legal_permission_claimed'] is False,'actual full visible clear 13-cell current candidate, not prior road')
    out['actual_native_locally_clear_candidate_observed']=True;out['actual_house_placement_candidate']=goal;out['actual_same_R330_house_cell_candidate']=goal['cell']==[42,-106];persist()
    # The earlier candidate is only a diagnostic of actual native eligibility,
    # never a frozen aiming coordinate once the moving worker changes cells.
    cfg={'model':same[1],'epoch':same[2],'selected':actor,'pending':'housing','ground':opt['n']['ground']};acquire_and_tap('place_native_house',cfg,30)
    out['actual_house_live_acquired_placement_candidate']=cfg['goal'];out['actual_prior_house_candidate_not_frozen']=True;persist()
    accepted=wait('actual_native_house_builder_current',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='' and q['r']['own_selected'][0]['mode']=='build',35);opening_bracket(accepted);out['actual_r328_paid_current_route_publication']=r328_route_observation(accepted)
    site=out['actual_r312_paid_site_event_time']['native_site'];pic=snap('actual-next-six-house-paid-foundation-1280x720.png',accepted);out['foundation_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':accepted['r']['tick']};persist()
    # Optional R356 current render sampling only in existing build wait loop.
    # Existing native completion observation remains the gameplay authority.
    # No art readiness polling or second placement; at most three stage raws.
    out['actual_R356_stage_samples']=[];out['actual_R356_observer_first']=(accepted['n'].get('r356_native_paid_house_progress') or {});persist()
    stage_open={};stage_attempted=set()
    def sample_stage(q):
     if out.get('actual_R356_stage_optional_HOLD'):return
     try:
      if not active(q,m,same):return
      row=stage_row(q,site)
      if row is None:return
      crop=house_crop_scope(q,site['cell'])
      if not crop['inside_canvas'] or crop['actual_native_ui_exclusion_overlaps']:return
      sig=stage_signature(row);phase=row['actual_current_phase']
      for s in out['actual_R356_stage_samples']:
       if s['phase']!=phase or s.get('actual_post_draw_bracket_qualified'):continue
       old=stage_open.get(phase)
       if old and same_projection(q,old) and q['draw']['count']>old['draw']['count'] and sig==s['native_role_signature']:
        s.update(actual_post_draw_bracket_qualified=True,actual_post_tick=q['r']['tick'],actual_post_row=row);persist()
      if len(stage_attempted)>=3 or phase in stage_attempted:return
      stage_attempted.add(phase)
      pic=snap(f'actual-next-six-house-stage-{phase}-1280x720.png',q);stage_open[phase]=q
      out['actual_R356_stage_samples'].append({'phase':phase,'path':pic.name,'sha256':sha(pic),'raster':CAP,'actual_pixels':True,'actual_pre_tick':q['r']['tick'],'actual_pre_row':row,'native_role_signature':sig,'actual_post_draw_bracket_qualified':False,'actual_crop_scope':crop,'actual_native_ground_projection':q['n']['ground'],'actual_native_viewport':q['n']['viewport'],'actual_canvas_backing':q['canvas']['backing'],'actual_full_camera_pose_independently_measured':False,'actual_manual_review_pending':True})
      persist()
     except Exception as exc:
      out['actual_R356_stage_optional_HOLD']=repr(exc);persist()
    def during_construction(q,test):
     sample_stage(q)
     return test(q)
    sample_stage(accepted)
    try:
     progress=wait('actual_current_house_builder_progress',lambda q:during_construction(q,lambda z:worker_selected(z,m,same,actor) and z['r']['tick']>=accepted['r']['tick']+25 and z['r']['own_selected'][0]['mode']=='build'),45);pic=snap('actual-next-six-house-progress-1280x720.png',progress);out['progress_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'actual_native_tick':progress['r']['tick'],'raster':CAP};persist()
    except Exception as e:out['optional_progress_hold']=repr(e);out['blocked_phase']=None;persist()
    done=wait('actual_native_house_builder_work_finished',lambda q:during_construction(q,lambda z:worker_selected(z,m,same,actor) and z['r']['tick']>accepted['r']['tick'] and z['r']['own_selected'][0]['mode']!='build'),155);pic=snap('actual-next-six-house-builder-finished-1280x720.png',done);out['actual_build_mode_finished_observed']=True;out['completion_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':done['r']['tick']};persist()
    # R355 eligibility + R341 actual binding are independent evidence.
    # Do not repeat the prior 45s roof wait. Capture only if already bound
    # in current raw done frame and then bundle the existing site inspection.
    out['actual_R355_roof_diagnostic_before_inspection']=eligibility_diagnostic(done,site)
    roof_before=roof_row(done,site)
    roof_crop=house_crop_scope(done,site['cell'])
    out['actual_R356_stage_observer_at_builder_finished']=done['n'].get('r356_native_paid_house_progress')
    persist()
    q,finished,actual=inspect_site('inspect_completed_house',site);out['actual_completed_site_event_time']=actual
    out['actual_R355_roof_diagnostic_after_inspection']=eligibility_diagnostic(q,site)
    out['actual_R367_roof_completion_schedule_observation']={'builder_finished':(out.get('actual_R355_roof_diagnostic_before_inspection') or {}).get('current_diagnostic',{}),'site_inspected':(out.get('actual_R355_roof_diagnostic_after_inspection') or {}).get('current_diagnostic',{}),'actual_observation_only':True,'actual_new_art_wait':False}
    out['actual_R355_completed_site_diagnostic_observed']=bool((out['actual_R355_roof_diagnostic_after_inspection'] or {}).get('site_row',{}).get('actual_done') is True)
    out['actual_R356_stage_observer_after_completion']=q['n'].get('r356_native_paid_house_progress')
    if roof_before and roof_crop['inside_canvas'] and not roof_crop['actual_native_ui_exclusion_overlaps'] and roof_row(q,site)==roof_before and same_projection(q,done) and q['draw']['count']>done['draw']['count']:
     out['actual_roof_screenshot']=dict(out['completion_screenshot'],actual_roof_row_pre=roof_before,actual_roof_row_post=roof_row(q,site),actual_crop_scope=roof_crop,actual_post_draw_bracket_qualified=True,actual_post_native_tick=q['r']['tick'],actual_native_ground_projection=done['n']['ground'],actual_native_viewport=done['n']['viewport'],actual_canvas_backing=done['canvas']['backing'],actual_full_camera_pose_independently_measured=False)
     out['actual_roof_binding_bracket_qualified']=True
    else:out['actual_roof_art_hold']='done-frame roof not yet bound; allow only the existing single post-inspection art capture, no art-readiness wait'
    out['actual_R356_qualified_stage_count']=sum(s.get('actual_post_draw_bracket_qualified') is True for s in out['actual_R356_stage_samples'])
    out['actual_R356_stage_HOLD_if_absent']=('no qualified current visible R356 roles in actual paid construction; original rendering not treated as staged' if not out['actual_R356_qualified_stage_count'] else '')
    persist()
    out['actual_authoritative_site_completion_literal_zero']=actual['work_remaining']==0;out['actual_authoritative_site_completion_pass']=actual.get('done') is True and 0<=actual['work_remaining']<=.00001 and not actual['actual_current_visible_assigned_builder'];out['actual_construction_completion_unverified']=not out['actual_authoritative_site_completion_pass'];persist();need(out['actual_authoritative_site_completion_pass'],'actual native same site done/remaining <= original threshold not observed')
   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()
   # Optional independent later art view, strictly after paid gameplay and
   # site completion observation. A single current route read and genuine
   # compositor only; never another user input or poll for art readiness.
   try:
    current_art=page.evaluate(obs)
    if active(current_art,m,same) and (worker_art(current_art) or caps(current_art) or terrain(current_art) or (out['actual_authoritative_site_completion_pass'] and roof_row(current_art,site))):
     art_img=snap('actual-next-six-later-art-1280x720.png',current_art);out['actual_later_art_screenshot']={'path':art_img.name,'sha256':sha(art_img),'actual_pixels':True,'raster':CAP,'actual_pre_native_tick':current_art['r']['tick'],'actual_post_draw_bracket_qualified':False,'actual_manual_review_pending':True};out['receipts']['actual_later_art_before']=current_art;persist()
     art_after=page.evaluate(obs)
     if active(art_after,m,same) and art_after['draw']['count']>current_art['draw']['count']:
      out['receipts']['actual_later_art_after']=art_after;out['actual_later_art_screenshot']['actual_post_draw_bracket_qualified']=True;out['actual_later_art_screenshot']['actual_post_native_tick']=art_after['r']['tick'];out['actual_later_art_screenshot']['actual_same_R330_opening_ground_projection']=same_projection(current_art,prior_q) and same_projection(art_after,prior_q);art_binding_pair(current_art,art_after)
    else:out['actual_later_optional_art_hold']='no current fresh route/art at one independent post-game observation';persist()
    # Source-authenticated current worker leather and woodland are separate
    # from house payment. Same actor/stock and matching material metadata
    # across a real raw screenshot + fresh draw; projected position/clip may move.
    if out.get('actual_later_art_screenshot',{}).get('actual_post_draw_bracket_qualified'):
     # Only the natural already-existing later raster and adjacent current draw.
     # Completed site must previously have passed one authoritative physical inspection.
     if out['actual_authoritative_site_completion_pass'] and not out['actual_roof_binding_bracket_qualified']:
      row=roof_row(current_art,site);crop=house_crop_scope(current_art,site['cell'])
      if row and crop['inside_canvas'] and not crop['actual_native_ui_exclusion_overlaps'] and roof_row(art_after,site)==row and same_projection(current_art,art_after) and house_crop_scope(art_after,site['cell'])==crop:
       out['actual_roof_screenshot']=dict(out['actual_later_art_screenshot'],actual_roof_row_pre=row,actual_roof_row_post=roof_row(art_after,site),actual_crop_scope=crop,actual_post_draw_bracket_qualified=True,actual_native_ground_projection=current_art['n']['ground'],actual_native_viewport=current_art['n']['viewport'],actual_canvas_backing=current_art['canvas']['backing'],actual_full_camera_pose_independently_measured=False,actual_roof_capture_ordinary_post_inspection=True)
       out['actual_roof_binding_bracket_qualified']=True;out['actual_roof_art_hold']=None
     lb,la=leather_rows(current_art),leather_rows(art_after);fb,fa=forest_rows(current_art),forest_rows(art_after);kb,ka=keep_scope(current_art),keep_scope(art_after)
     out['actual_R355_leather_scope']={'pre':lb,'post':la,'actual_current_overlay_actor_ids':sorted(set(lb)&set(la)),'actual_matching_material_actor_ids':sorted(k for k in set(lb)&set(la) if lb[k]==la[k]),'actual_raw':out['actual_later_art_screenshot'],'actual_full_body_hd_claim':False}
     out['actual_R360_keep_material_scope']={'pre':kb,'post':ka,'actual_same_ground_projection':same_projection(current_art,art_after),'actual_same_R354_current_projection':same_projection(current_art,prior354q) and same_projection(art_after,prior354q),'actual_wood_iron_bracket_qualified':kb.get('wood_iron_qualified') and ka.get('wood_iron_qualified') and kb.get('wood_iron_stable_slots')==ka.get('wood_iron_stable_slots'),'actual_slate_bracket_qualified':kb.get('slate_qualified') and ka.get('slate_qualified') and kb.get('slate_stable_maps')==ka.get('slate_stable_maps'),'actual_full_keep_hd_claim':False,'actual_raw':out['actual_later_art_screenshot']}
     out['actual_R379_later_native_art_scope']=safe_optional_r379_art_pair(current_art,art_after)
     out['actual_R357_woodland_scope']={'pre':fb,'post':fa,'actual_matching_material_stock_ids':sorted(k for k in set(fb)&set(fa) if fb[k]==fa[k]),'actual_same_ground_projection':same_projection(current_art,art_after),'actual_raw':out['actual_later_art_screenshot'],'actual_phone_verified':False}
     persist()
   except Exception as e:out['actual_later_optional_art_hold']=repr(e);persist()
   ctx.close()
 except Exception as e:out['failure']=repr(e);persist()
 finally:srv.shutdown();srv.server_close()
 out['actual_gameplay_paid_pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_native_worker_shortcut_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_paid_house_dispatch_pass'] and out['actual_exact_event_time_debit_seen'] and not out['errors'])
 out['actual_gameplay_house_completed_pass']=bool(out['actual_gameplay_paid_pass'] and out['actual_authoritative_site_completion_pass'])
 out['actual_roof_same_paid_site_proof_pass']=bool(out['actual_gameplay_house_completed_pass'] and out['actual_roof_binding_bracket_qualified'] and out.get('actual_roof_screenshot',{}).get('actual_post_draw_bracket_qualified'))
 out['pass']=bool(out['actual_gameplay_house_completed_pass'] and out['actual_screenshot_pass'] and not out['failure'] and not out['errors']);out['actual_R356_staged_product_pass']=bool(out['pass'] and out.get('actual_R356_qualified_stage_count',0)>=2);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_gameplay_house_completed_pass','actual_roof_binding_bracket_qualified','actual_roof_same_paid_site_proof_pass','actual_screenshot_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
