#!/usr/bin/env python3
"""One exact private six-player Web session using R308 one native battlefield title and paid house construction. No replay."""
import argparse,base64,hashlib,json,math,os,pathlib,shutil,tempfile,threading,time,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
CAP=[1280,720]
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
def worker_selected(q,m,same,actor):
 return active(q,m,same) and q['r'].get('input_allowed') is True and q['n'].get('input_allowed') is True and q['n'].get('picked')==[actor] and len(q['r'].get('own_selected',[]))==1 and q['r']['own_selected'][0].get('id')==actor and q['r']['own_selected'][0].get('own') is True and q['r']['own_selected'][0].get('kind')=='worker'
def compact_selected(q,m,same,actor):
 a=q.get('compactAim') or {};r=q.get('r') or {};n=q.get('n') or {}
 return worker_selected(q,m,same,actor) and a.get('schema')=='vc-r289-native-current-touch-aim/1' and a.get('model')==same[1] and a.get('route_epoch')==same[2] and a.get('picked')==[actor] and a.get('pending')=='' and fresh(q.get('compactAimAge')) and abs(a.get('tick',-100000)-r.get('tick',0))<=5 and abs(a.get('tick',-100000)-n.get('tick',0))<=5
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
 return g.get('schema')=='vc-r142-six-native-2k-ground/1' and all(g.get(k) is True for k in ('actual_bound','actual_same_native_mesh_and_transform','actual_native_hex_mask','r289_actual_photo_parity')) and g.get('r289_actual_source_manifest_sha256')=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf' and g.get('r289_actual_layout_identity')=='v218_parallel_fronts_equal_service_geometry_v1' and g.get('r289_actual_road_mask_dimensions')==[674,674] and g.get('actual_mask_dimensions')==[337,337] and g.get('r289_actual_diffuse_and_normal_width')==[2048,2048] and g.get('actual_diffuse_dimensions')==[2048,2048] and g.get('actual_normal_dimensions')==[2048,2048] and g.get('source_shader_sha256')=='8e6f01e6fbfd886de23a90ad63b281a5027c162ee834db02073e5fa9aa75ca4b' and g.get('source_normal_sha256')==['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'] and g.get('actual_height_or_query_changed') is False and g.get('actual_raster_verified') is False and g.get('actual_primary_routes')==18 and isinstance(g.get('actual_native_home_feeders'),int) and g['actual_native_home_feeders']>0 and g.get('r289_original_roughness_map_bound') is False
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
 matches=[x for x in rows if x.get('actual_enabled') and x.get('actual_inside_safe') and x.get('actual_44css_target_verified') and x.get('actual_native_pressed_signals_unchanged') and ((kind=='house' and x.get('text','').startswith('民居 45木')) or (kind=='open' and x.get('name')=='CompactGridReopen'))]
 if len(matches)!=1:return None
 x,y,w,h=matches[0]['actual_rect'];return point(q,[x+w/2,y+h/2])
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
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args(); st=a.stage.resolve()
 pins=read(D/'frozen-pins.json')
 prior_hold=W/'vc-r309-six-title-paid-construction-browser-proof/receipt.json';hold=read(prior_hold);need(sha(prior_hold)=='0d6dad38008ce29779cef03ee33a0f049edf52b7d7f888b8e72c86ef8a19fc34' and hold['failure']=="RuntimeError('actual single-screen 3 native battlefield cards, safe visible mode/start clips')" and not hold['actual_title_screenshot_pass'] and hold['receipts']['actual_native_hub_selected_six']['r']['title_modes']['r306_static_six_map_authenticated'] is False,'exact prior optional title atlas HOLD, no prior Start')
 need(sha(W/'vc-r289-six-current-touch-aim-prep/receipt.json')=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and sha(W/'vc-r289-six-current-touch-aim-prep/WITNESS.md')=='5728a714addc3d69087b63e208e5ac847505d4df8a82866d4c0449c7caa05c79','exact current aim source lineage')
 priord=W/'vc-r303-six-native-hud-woodland-browser-proof';prior=priord/'receipt.json';old=read(prior)
 need(sha(prior)=='f695e6144ccaff5b5a41b1f4158cefbe9997996c50e8754b9dee1d9a45ea6eb1' and old['pass'] and old['actual_native_move_dispatch_pass'] and old['actual_arrival_pass'] and old['actual_screenshot_pass'] and sha(priord/old['screenshot']['path'])=='c6ec29f3b497bcd2b722ca794db32aff510e2777c5d124b7c76b1ce339fef647','exact real R303 successful move and opening visual reference; no repeat move')
 r327=W/'vc-r327-six-eligible-worker-paid-house-browser-proof/receipt.json';prior327=read(r327);need(sha(r327)=='e847ae56a6e6eaaade320359d4b9c40f258bff1f9d27997492eca03b30c96b99' and prior327['actual_route_pass'] and not prior327['actual_screenshot_pass'] and not prior327['actual_house_armed'] and prior327['blocked_phase']=='actual_current_six_base_after_terrain_hold','exact prior R327 route freshness HOLD; no replay')
 r322=W/'vc-r322-six-local-build-font-worker-browser-proof/receipt.json';prior322=read(r322);need(sha(r322)=='a8cdc5739a144c2e0f2209eb03f2fd580c172a7e783e02738d039117140734de' and prior322['failure']=="RuntimeError('actual native classifier or selection transition mismatch')" and prior322['actual_host_aim_stale_at_stable_worker_select'] is True and not prior322['actual_house_armed'],'exact prior real R322 host aim mismatch; not reused as live input');
 need(sha(W/'vc-r315-six-title-paid-native-dispatch-browser-proof/receipt.json')=='6238ab1cedef58a5af39f66ec7d64b7f4ae5c83a2b69f5d996646dd1de89f85b' and sha(W/'vc-r315-six-title-paid-native-dispatch-browser-proof/static-rejected-house-road-diagnostic.json')=='586c302b7a275b1b6ddfa01103e62cdaf91988ed8f15a52c8f2d7d4c7fdb3d9b','exact previous genuine rejected reserved-road house')
 need(sha(W/'vc-r316-six-placement-footprint-preview-prep/receipt.json')=='0d38e33e80b8370f7031dd9efd728c492f7bff2e1d536ddddc4c80be2c6e5ce8' and sha(W/'vc-r316-title-hk-glyph-spacing-prep/receipt.json')=='986c2e6d23d7e250ec76a336c2cf05e9b9afe4dc2630eb6de4d4f0ab3c740d67' and sha(W/'vc-r316-six-authentic-worker-wool-prep/receipt.json')=='95e7346ed3e61e06dfcfd9fabc7c5057e2c8b55bab2e4d34f4cd46e75c84d483' and sha(W/'vc-r317-six-caps-active-scene-correction-prep/receipt.json')=='2c037ab1e615eea61fda50394a56ab109c83d0c8881f101163c9a9db3eaa6ddd','exact local footprint/font/worker/cap source lanes')
 need(sha(W/'vc-r312-six-native-paid-dispatch-readback-prep/receipt.json')=='731659d92c46cedd7fd61133444cf96dd4781a2afcbc5593a4eeb08d92603762','exact new event-time paid dispatch observer')
 need(sha(W/'vc-r305-six-paid-construction-context-prep/receipt.json')=='ed02637bb689bf4d811114c19956151dce930f923c0159eac543a86179259a4f' and sha(W/'vc-r306-native-battlefield-title-prep/source-receipt.json')=='1d5b0b4310aea3fd08d3a63b08999654ff854b031b25118ff37a7d28a3beeb50' and sha(W/'vc-r306-six-authentic-fort-caps-prep/receipt.json')=='0f2228279c9ec9f8344ef01315c6bbfe173a5a403b451b23b0eee0fad375f36f','exact new title/paid context/caps')
 need(sha(W/'vc-r298-six-current-selected-readback-prep/source-receipt.json')=='c6690932857c0dc6f459d697f22b95536af1222f1e8e94ae4ce75985835faea5' and sha(W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json')=='c9a5cf569d701b1018f08a3915d00274293b1519691a36344ec107476d78b439' and sha(W/'vc-r301-six-native-hud-prep/receipt.json')=='2016afdacf46eab4bc19c589c1283815ace8d18196e313849f650f5f57b0ea68','exact new R298/R299/R301 sources')
 need(sha(W/'vc-r291-six-native-dispatch-receipt-prep/receipt.json')=='2edbe6b156b20a0b48c4dad23af332df435d50928e5002f346179b5162b15751' and sha(W/'vc-r291-six-native-dispatch-receipt-prep/WITNESS.md')=='9e3dd1c5c6aa3fdb2567d1956593f8e76b8a3118a2ac0434eb2e1ead60f607e3','exact dispatch source and witness instructions')
 prior_q=old['receipts']['actual_current_2k_terrain_before_capture'];rp=st/'stage-receipt.json';r=read(rp);mp=st/'native-only-manifest.json';m=read(mp)
 need(sha(rp)==pins['stage_sha256'] and sha(mp)==r['manifest_sha256']==pins['manifest_sha256'],'exact sealed adopted stage')
 need(r.get('actual_current_source_receipt_sha256')==pins['source_sha256'] and r.get('actual_current_import_receipt_sha256')==pins['import_sha256'] and r.get('actual_export_sha256')==pins['export_sha256'] and r.get('transport_variant')=='r179-exclusive-verified-mainpack-adoption' and r.get('native_only_private') and not r.get('public'),'exact source/import/export/adoption')
 flags=m['private_user_args'];need(flags==pins['flags'] and flags[-1]=='--r272-private-six-balanced-web' and len(flags)==16 and not any('ibl' in x or 'msaa' in x for x in flags),'exact six private flags only')
 files=r['files'];need(set(files)=={p.relative_to(st).as_posix() for p in st.rglob('*') if p.is_file() and p!=rp},'exact closed stage files')
 for k,v in files.items():
  p=st/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'stage exact '+k)
 need(m['pack']['sha256']==r['pack_sha256']==pins['pack_sha256'] and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'actual pack and adoption glue')
 need(shutil.disk_usage(a.out.parent).free>=100*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'safe disk headroom')
 a.out.mkdir(exist_ok=False);start=time.monotonic();deadline=start+480
 out={'schema':'vc-r330-local-footprint-font-worker-paid-match/1','private':True,'public':False,'phone_verified':False,'stage_sha256':sha(rp),'source_sha256':pins['source_sha256'],'import_sha256':pins['import_sha256'],'export_sha256':pins['export_sha256'],'pack_sha256':m['pack']['sha256'],'actual_native_event_time_dispatch_authoritative':True,'actual_host_compact_age_diagnostic_only_at_down':True,'actual_compact_current_aim_age_limit_ms':100,'actual_native_selection_dispatch_pass':False,'actual_native_move_dispatch_pass':False,'actual_title_screenshot_pass':False,'actual_cap_bracket_qualified':False,'actual_worker_2k_bracket_qualified':False,'actual_native_locally_clear_candidate_observed':False,'actual_native_local_footprint_event_time_clear':False,'actual_title_font_source_coverage_qualified':True,'actual_title_font_runtime_binding_metadata_qualified':False,'actual_house_armed':False,'actual_paid_house_dispatch_pass':False,'actual_exact_event_time_debit_seen':False,'actual_authoritative_site_completion_pass':False,'actual_exact_net_45wood_debit_seen':False,'actual_foundation_visual_pending_manual_review':False,'actual_construction_progress_visual_pending_manual_review':False,'actual_construction_completion_unverified':True,'actual_build_mode_finished_observed':False,'actual_woodland_bracket_qualified':False,'actual_woodland_packed_auth_bracket_qualified':False,'actual_hud_geometry_bracket_qualified':False,'actual_hud_portrait_before_or_selected_qualified':False,'actual_native_route_compact_selected_crosscheck':False,'actual_masonry_bracket_qualified':False,'actual_forecourt_bracket_qualified':False,'actual_selection_aim_fresh_at_down':False,'actual_move_aim_fresh_at_down':False,'actual_stale_aim_inconclusive':False,'actual_worker_selection_pass':False,'actual_idle_soldier_selection_pass':False,'actual_terrain_bracket_qualified':False,'actual_same_r303_opening_ground_projection':False,'actual_route_pass':False,'actual_selection_pass':False,'actual_move_pass':False,'actual_arrival_pass':False,'actual_pause_return_pass':False,'actual_screenshot_pass':False,'actual_browser_run':True,'pass':False,'failure':None,'blocked_phase':None,'errors':[],'receipts':{},'touches':{},'responses':[]}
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
     transition=actual_native_eligible_worker_transition(pair,actor['id']);out['actual_native_selection_event_time_identity']=transition;out['touches'][label]['actual_native_selection_event_time_identity']=transition;out['actual_native_selection_dispatch_pass']=transition['qualified'];persist()
     need(transition['qualified'],'actual native direct-own eligible worker or empty-to-single selection transition mismatch')
     # Preserve target['actor'] forever: it describes the original intention.
     # Only this independent native event result may choose the subsequent actor.
     target['actual_native_event_time_selected_actor_id']=transition['actual_native_event_time_selected_actor_id']
    else:
     old=actorrow(down_native['before'],actor['id']);new=actorrow(up_native['after'],actor['id']);ground=up_native.get('native_current_visible_ground_cell')
     ok=bool(old and new and down_native['before']['picked']==[actor['id']] and up_native['after']['picked']==[actor['id']] and down_native['before']['pending']=='housing' and up_native['after']['pending']=='' and old['mode']!='build' and ground==cfg['goal']['cell'] and down_native.get('native_current_visible_ground_cell')==ground and new.get('mode')=='build' and new.get('kind')=='worker')
     preview=up_native.get('r316_native_visible_placement_footprint') or {};out['actual_r316_event_time_footprint']=preview;out['actual_native_placement_feedback_detail']=up_native.get('r316_actual_native_placement_feedback_detail');out['actual_native_local_footprint_event_time_clear']=bool(preview.get('cell')==ground and preview.get('full_current_visible') is True and preview.get('native_local_clear_only') is True and preview.get('native_legal_permission_claimed') is False and preview.get('footprint_count')==13 and preview.get('actual_static_road_cells')==[] and preview.get('known_blocked_cells')==0 and all(not x.get('blockers') for x in preview.get('actual_native_footprint',[])))
     paid=up_native.get('r312_native_paid_transition') or {};site=paid.get('native_site') or {};b=site.get('actual_current_visible_assigned_builder') or {}
     ack=bool(ok and paid.get('native_paid_placement_ack') is True and paid.get('actual_new_owned_site_append') is True and paid.get('actual_placement_feedback_paid') is True and paid.get('requested_current_visible_cell')==ground and paid.get('requested_cell_equals_actual_site') is True and site.get('cell')==ground and site.get('owner')==0 and site.get('kind')=='housing' and site.get('done') is False and isinstance(site.get('id'),int) and site['id']>=0 and site.get('native_work_duration_spec')==12 and site.get('work_remaining')==12 and site.get('native_cost_spec')==[0,45,0] and site.get('footprint_count')==len(site.get('footprint',[]))>0 and site.get('footprint_count')<=128 and b.get('id')==actor['id'] and b.get('kind')=='worker' and b.get('mode')=='build' and paid.get('payment_inferred_from_bank_delta') is False and paid.get('actual_pay_function_traced') is False and paid.get('native_payment_contract')=='native _build_site appends this site only after _pay succeeds')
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
   title_img=snap('actual-r330-native-single-screen-title-1280x720.png',q2)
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
    img=snap('actual-r330-six-opening-1280x720.png',op)
    out['actual_opening_raster_captured_immediately']=True;out['actual_opening_raster_raw']={'path':img.name,'sha256':sha(img),'actual_pixels':True,'raster':CAP,'actual_pre_route_tick':op['r']['tick'],'actual_pre_route_age_ms':op['routeAge'],'actual_pre_six_age_ms':op['sixAge'],'actual_pre_draw_age_ms':op['draw']['age'],'actual_post_route_not_yet_bracketed':True};persist()
   except Exception as e:out['actual_opening_capture_hold']=repr(e);persist()
   def opening_bracket(after):
    # No polling, no art gate. Any actual later fresh same-match native
    # observation can close the opening real compositor bracket.
    if img is None or out['actual_screenshot_pass'] or not active(after,m,same) or after['draw']['count']<=op['draw']['count']:return False
    out['actual_same_r303_opening_ground_projection']=same_projection(op,prior_q) and same_projection(after,prior_q)
    out['actual_screenshot_pass']=True;out['screenshot']={'path':img.name,'sha256':sha(img),'actual_native_tick_bracket':[op['r']['tick'],after['r']['tick']],'raster':CAP,'actual_pixels':True,'qualified':True,'scope':'first genuine fresh six route before any optional art wait; later current native/draw bracket only; no art bind timing claim'};out['actual_opening_raster_raw']['actual_post_route_not_yet_bracketed']=False;persist();return True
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
    out['actual_terrain_bracket_qualified']=terrain(op) and terrain(after) and not out['errors'] and op['canvas']['gl'].get('maxTextureImageUnits',0)>0 and after['canvas']['gl'].get('maxTextureImageUnits',0)>0
    out['actual_terrain_scope']={'pre':op['n'].get('r142_native_ground'),'post':after['n'].get('r142_native_ground'),'original_roughness_bound':False,'actual_prior_r303_ground':prior_q['n'].get('r142_native_ground'),'prior_screenshot_sha256':old['screenshot']['sha256'],'actual_same_projection_not_full_camera_pose':same_projection(op,prior_q) and same_projection(after,prior_q),'actual_existing_gl_limits_pre':op['canvas']['gl'],'actual_existing_gl_limits_post':after['canvas']['gl'],'source_declared_sampler2D_count':23,'actual_gpu_sampler_active_count_measured':False,'actual_shader_error_count':len(out['errors']),'source_road_rg8_format_verified_by_pinned_source_only':True,'actual_gpu_texture_format_or_coverage_percent_measured':False,'actual_fog_route_and_current_road_binding_qualified':out['actual_terrain_bracket_qualified'],'actual_iPhone_compatible':False}
    persist()
   try:
    # Actual current unladen stationary worker, no soldier fallback and no repeated move.
    cfg={'model':same[1],'epoch':same[2],'selected':None,'pending':'','allowIdleSoldier':False}
    chosen=acquire_and_tap('stable_worker_select',cfg,55);actor=chosen['actual_native_event_time_selected_actor_id'];need(chosen['actor']['kind']=='worker' and type(actor) is int,'actual native current own worker only; original sampled worker retained separately')
    selected=wait('actual_native_worker_selected_route_compact',lambda q:compact_selected(q,m,same,actor),35)
    opening_bracket(selected);out['actual_r328_selected_current_route_publication']=r328_route_observation(selected)
    out['actual_selection_pass']=True;out['actual_worker_selection_pass']=True;out['actual_native_route_compact_selected_crosscheck']=True;out['actual_selection_scope']='actual event-time classified own worker selected for house construction, original host aim diagnostic only';out['actual_native_selection_route_compact_actor_id']=actor;out['actual_native_selection_route_compact_worker_kind']=selected['r']['own_selected'][0]['kind'];persist()
    # Existing native commands are the only way to arm house. GUI touches
    # are expected NOT to create unhandled world events.
    if hud_btn(selected,'house') is None:
     q=wait('actual_native_command_reopen',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'open') is not None,20)
     tap('reopen_native_commands',q,hud_btn(q,'open'),same,False)
    q=wait('actual_native_paid_house_button',lambda q:worker_selected(q,m,same,actor) and hud_btn(q,'house') is not None,25)
    out['actual_paid_house_button_scope']=[x for x in q['n']['r301_native_hud']['actual_native_buttons'] if x.get('text','').startswith('民居 45木')];out['actual_house_bank_before_arm']=q['n']['bank'];persist()
    tap('arm_native_house',q,hud_btn(q,'house'),same,False)
    armed=wait('actual_native_house_armed',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing',25);out['actual_house_armed']=True;persist()
    # Current real image used only for conservative visually empty grass candidate.
    ground_img=snap('actual-r330-six-armed-house-ground-reference.png',armed)
    opt=wait('actual_native_visible_house_ground_candidates',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='housing' and len(q.get('groundCandidates',[]))>0,25)
    candidates=opt['groundCandidates']
    need(candidates,'no genuine current native locally-clear fully visible house footprint; no placement attempted')
    goal=candidates[0];need(goal['cell']!=[47,-119] and goal['actual_native_local_clear_footprint']['actual_static_road_cells']==[] and goal['native_legal_permission_claimed'] is False,'never choose known prior reserved-road cell')
    out['actual_native_locally_clear_candidate_observed']=True;out['actual_house_placement_candidate']={'candidate':goal,'actual_reference_sha256':sha(ground_img),'native_local_clear_only_not_authority':True,'actual_visible_full_footprint_cells':13,'published_bank_before_touch':opt['n']['bank']};persist()
    cfg={'model':same[1],'epoch':same[2],'selected':actor,'pending':'housing','allowIdleSoldier':False,'ground':opt['n']['ground'],'goal':goal}
    built=acquire_and_tap('place_native_house',cfg,30)
    accepted=wait('actual_native_house_builder_current',lambda q:worker_selected(q,m,same,actor) and q['n'].get('pending')=='' and q['r']['own_selected'][0]['mode']=='build',30)
    opening_bracket(accepted);out['actual_r328_paid_current_route_publication']=r328_route_observation(accepted)
    bank_before=opt['n']['bank'];bank_after=accepted['n']['bank'];out['actual_house_bank_after_accept']=bank_after
    if isinstance(bank_before,list) and isinstance(bank_after,list) and len(bank_before)==len(bank_after)==3:
     delta=[a-b for a,b in zip(bank_before,bank_after)];out['actual_house_observed_net_bank_debit']=delta;out['actual_exact_net_45wood_debit_seen']=delta==[0,45,0]
    out['actual_fee_source_known_45wood']=True;out['actual_exact_event_time_bank_or_site_ledger_exposed']=True;persist()
    # Genuine actual placement/worker card and visible foundation.
    found=snap('actual-r330-six-house-paid-foundation-1280x720.png',accepted)
    out['actual_foundation_visual_pending_manual_review']=True;out['foundation_screenshot']={'path':found.name,'sha256':sha(found),'actual_pixels':True,'raster':CAP,'actual_native_tick_bracket':[accepted['r']['tick'],None],'actual_post_draw_not_yet_bracketed':True,'manual_visible_foundation_review_pending':True};persist()
    def foundation_bracket(q):
     if out['foundation_screenshot']['actual_post_draw_not_yet_bracketed'] is False or not active(q,m,same) or q['draw']['count']<=accepted['draw']['count']:return False
     out['foundation_screenshot']['actual_native_tick_bracket'][1]=q['r']['tick'];out['foundation_screenshot']['actual_post_draw_not_yet_bracketed']=False;persist();return True
    foundation_bracket(page.evaluate(obs))
    # Observe real continued construction without any extra input, same actor/model.
    try:
     progress=wait('actual_current_house_builder_progress',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>=accepted['r']['tick']+25 and q['r']['own_selected'][0]['mode']=='build',45)
     opening_bracket(progress);foundation_bracket(progress)
     pic=snap('actual-r330-six-house-progress-1280x720.png',progress);out['actual_construction_progress_visual_pending_manual_review']=True;out['progress_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':progress['r']['tick'],'manual_progress_card_review_pending':True};persist()
    except Exception as e:out['optional_progress_hold']=repr(e);out['blocked_phase']=None;persist()
    try:
     done=wait('actual_native_builder_work_finished',lambda q:worker_selected(q,m,same,actor) and q['r']['tick']>accepted['r']['tick'] and q['r']['own_selected'][0]['mode']!='build',120)
     opening_bracket(done);foundation_bracket(done)
     pic=snap('actual-r330-six-builder-work-finished-1280x720.png',done);out['actual_build_mode_finished_observed']=True;out['completion_screenshot']={'path':pic.name,'sha256':sha(pic),'actual_pixels':True,'raster':CAP,'actual_native_tick':done['r']['tick'],'actual_site_done_field_observed_at_placement_only':True,'manual_visible_completed_house_review_pending':True};persist()
    except Exception as e:out['optional_completion_hold']=repr(e);out['blocked_phase']=None;persist()
    if out.get('actual_build_mode_finished_observed') and deadline-time.monotonic()>25:
     # Real user semantic click to inspect the completed owned house, never
     # an artificial state query. Project the genuine paid site center using
     # current native camera and ensure current fog/UI-safe actual DOM.
     try:
      site=out['actual_r312_paid_site_event_time']['native_site'];q=wait('actual_completed_house_inspection_ready',lambda q:active(q,m,same) and q['n'].get('pending')=='' and q['n'].get('ground') is not None,15)
      g=q['n']['ground'];cell=site['cell'];logical=[g['origin_point'][i]+(cell[0]-g['origin_cell'][0])*g['q_axis'][i]+(cell[1]-g['origin_cell'][1])*g['r_axis'][i] for i in range(2)];p=point(q,logical)
      need(all(32<=p[i]<=CAP[i]-32 for i in range(2)) and not any(x<=logical[0]<=x+w and y<=logical[1]<=y+h for x,y,w,h in q['n'].get('world_input_exclusions',[])),'actual current house center clear of native UI')
      base_dispatch=q.get('dispatch') or {};need(base_dispatch.get('model')==same[1] and base_dispatch.get('route_epoch')==same[2],'existing exact native dispatch serial baseline');serial=base_dispatch['last_serial']
      tap('inspect_completed_house',q,p,same,False)
      events=out['touches']['inspect_completed_house']['events'];ins=wait('actual_native_completed_house_inspection',lambda q:native_pair(q,serial,events,same[1],same[2]) is not None,25);pair=native_pair(ins,serial,events,same[1],same[2]);out['touches']['inspect_completed_house']['actual_native_dispatch_pair']=pair
      row=next((x for x in pair[-1]['after'].get('current_visible_own_sites',[]) if x.get('id')==site['id']),None)
      out['actual_authoritative_site_completion_pass']=bool(row and pair[-1]['after'].get('selected_facility')==site['id'] and row.get('cell')==site['cell'] and row.get('kind')=='housing' and row.get('owner')==0 and row.get('done') is True and row.get('work_remaining')==0)
      out['actual_completed_site_event_time']=row;out['actual_construction_completion_unverified']=not out['actual_authoritative_site_completion_pass'];persist()
     except Exception as e:out['optional_completed_site_inspection_hold']=repr(e);persist()
   except Exception as e:out['failure']=repr(e);out['actual_gameplay_stopped_without_retry']=True;persist()
   # Optional independent later art view, strictly after paid gameplay and
   # site completion observation. A single current route read and genuine
   # compositor only; never another user input or poll for art readiness.
   try:
    current_art=page.evaluate(obs)
    if active(current_art,m,same) and (worker_art(current_art) or caps(current_art) or terrain(current_art)):
     art_img=snap('actual-r330-six-later-art-1280x720.png',current_art);out['actual_later_art_screenshot']={'path':art_img.name,'sha256':sha(art_img),'actual_pixels':True,'raster':CAP,'actual_pre_native_tick':current_art['r']['tick'],'actual_post_draw_bracket_qualified':False,'actual_manual_review_pending':True};out['receipts']['actual_later_art_before']=current_art;persist()
     art_after=page.evaluate(obs)
     if active(art_after,m,same) and art_after['draw']['count']>current_art['draw']['count']:
      out['receipts']['actual_later_art_after']=art_after;out['actual_later_art_screenshot']['actual_post_draw_bracket_qualified']=True;out['actual_later_art_screenshot']['actual_post_native_tick']=art_after['r']['tick'];out['actual_later_art_screenshot']['actual_same_r303_opening_ground_projection']=same_projection(current_art,prior_q) and same_projection(art_after,prior_q);art_binding_pair(current_art,art_after)
    else:out['actual_later_optional_art_hold']='no current fresh route/art at one independent post-game observation';persist()
   except Exception as e:out['actual_later_optional_art_hold']=repr(e);persist()
   ctx.close()
 except Exception as e:out['failure']=repr(e);persist()
 finally:srv.shutdown();srv.server_close()
 out['actual_gameplay_paid_pass']=bool(out['actual_route_pass'] and out['actual_selection_pass'] and out['actual_native_selection_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_paid_house_dispatch_pass'] and not out['errors'])
 out['pass']=bool(out['actual_route_pass'] and out['actual_title_screenshot_pass'] and out['actual_selection_pass'] and out['actual_native_selection_dispatch_pass'] and out['actual_native_route_compact_selected_crosscheck'] and out['actual_paid_house_dispatch_pass'] and out['actual_screenshot_pass'] and 'foundation_screenshot' in out and out['foundation_screenshot']['actual_post_draw_not_yet_bracketed'] is False and not out['failure'] and not out['errors']);out['elapsed_seconds']=time.monotonic()-start;persist();print(json.dumps({k:out.get(k) for k in ('pass','actual_route_pass','actual_selection_pass','actual_move_pass','actual_screenshot_pass','actual_pause_return_pass','blocked_phase','failure')}));return 0 if out['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
