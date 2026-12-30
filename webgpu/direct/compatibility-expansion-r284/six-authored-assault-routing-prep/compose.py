#!/usr/bin/env python3
"""Narrow exact R284 source-only R218 six AI assault target/waypoint correction."""
from pathlib import Path
import hashlib,json,difflib,subprocess
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r284-integrated-private-source';P=B/'project';Q=W/'vc-r284-integrated-private-six-web-prep'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def add(a,b):return a[0]+b[0],a[1]+b[1]
def dist(a,b=(0,0)):
 x=a[0]-b[0];y=a[1]-b[1];return max(abs(x),abs(y),abs(x+y))
def local(a,i):return tuple(a) if i<3 else (-a[0],a[0]+a[1])
def rotate(a,i):
 for _ in range(i):a=(-a[1],a[0]+a[1])
 return a
bi=load(B/'actual-import-receipt.json','cb2953d6898bc795345234fade44e390999319f7be6b00de986743de52a07099');bs=load(B/'source-receipt.json','03a8b96d5ce776b0b7e0b9a277825f3e4d98f9b7b7d21f60ecff38d8f0884ef3');q=load(Q/'source-receipt.json','ba17b6dae273c372b43fe655e0e8d971e2f8df224e8c7a0e44cabc1089d5ed15')
need(bi['actual_import_exit']==0 and bi['changed_imports']=={} and bi['shared_mutable_inode_count']==0 and bi['candidate_overlay_receipt_sha256']==sha(Q/'source-receipt.json') and bi['source_receipt_sha256']==sha(B/'source-receipt.json') and bs['actual_materialization'],'exact actual R284 closure')
source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256']);full=load(B/'actual-full-files.json',bi['full_files_sha256']);need(len(source)==2626 and len(imports)==806 and len(full)==3522 and source=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'actual source/import/full closure')
need(source==load(Q/'expected-source-files.json',q['expected_source_files_sha256']) and imports==load(Q/'expected-import-files.json',q['expected_import_files_sha256']),'actual expected R284 sources/imports')
critical=['frontier_conquest_ai.gd','frontier_realm_ai.gd','frontier_team_match.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r46_parallel_fronts_scope.gd','frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_slot_fence.gd','frontier_v36_civic_crossroads_food_access_match_checkpoint.gd','frontier_v37_food_access_view_checkpoint.gd','frontier_r121_native_match_router.gd','frontier_r51_spacing_view.gd','frontier_r78_native_detailed_keep.gd','frontier_r178_native_meadow_understory.gd','frontier_r219_native_horse_detail.gd','export_presets.cfg','candidate-layout-balanced-r218.json']
need(all(source[k]==sha(P/k) for k in critical),'critical actual source byte pins')
base=(P/'frontier_conquest_ai.gd').read_text();geom=(P/'frontier_v45_civic_parallel_fronts_geometry_candidate.gd').read_text();codec=(P/'frontier_v36_civic_crossroads_food_access_match_checkpoint.gd').read_text()
need('map.rotate(Vector2i(match_state.map.base_ring,0),match_state.map.seat_turns(i))' in base and 'map.rotate(Vector2i(match_state.map.base_ring-6,offset),match_state.map.seat_turns(i))' in base and 'base_ring=0;inner_ring=0;central_gate_half_width=0' in geom and 'return 0 if seat<3 else 2' in geom,'exact inherited zero-ring defect')
need('if not match_state._visible(seat,expected):continue' in base and 'match_state.attack(seat,t.id,"keep",keep)' in base and 'match_state.order_move(seat,t.id,point)' in base,'unchanged native visibility/path/attack gates')
need('g.get_script()==Pocket' in codec and 'g.map.get_script()==OpenMap' in codec and 'g.satellite_fields.size()==5*g.players.size()' in codec and 'NEUTRAL_NODES:=49' in (P/'frontier_v45_civic_parallel_fronts_match_candidate.gd').read_text(),'save codec incompatible with parallel map')
m=load(P/'candidate-layout-balanced-r218.json','8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf');need(m['schema']=='v218_parallel_fronts_equal_service_geometry_v1' and m['map_size']==337 and len(m['seats'])==6 and len(m['neutral_stocks'])==49,'actual raw authored identity')
# Analytic exact static fixture: reconstruct all original authored blocking masks.
# No engine, dynamic route, fog or gameplay simulation is executed.
occupied=set(map(tuple,m['terrain_ridge_cells']))
for i,row in enumerate(m['seats']):
 keep=tuple(row['keep'])
 occupied.update(add(keep,local(a,i)) for a in m['keep_local_cells'])
 for s in m['local_stocks']:
  center=add(keep,local(s['cell'],i));r=s['radius']
  occupied.update(add(center,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if dist((x,y))<=r)
for s in m['neutral_stocks']:
 center=tuple(s['cell']);r=s['radius']
 occupied.update(add(center,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if dist((x,y))<=r)
rows=[];old_keep=set();new_keep=set();old_scout=set();new_scout=set()
for i,s in enumerate(m['seats']):
 keep=tuple(s['keep']);entry=tuple(s['entry']);old=rotate((0,0),0 if i<3 else 2);old_keep.add(old);new_keep.add(keep)
 drive={add(keep,local(p,i)) for p in m['local_muster_drive']}
 rr=[]
 for offset in [0,2,-2]:
  o=rotate((-6,offset),0 if i<3 else 2);n=add(entry,local((-1,max(-1,min(1,offset))),i));old_scout.add(o);new_scout.add(n)
  need(n in drive and n not in occupied and dist(n)<m['radius'] and dist(n,keep)<=8,'authored clear shoulder and original sight radius '+str(i)+','+str(offset))
  rr.append({'inherited_offset':offset,'old_ring_waypoint':o,'new_authored_waypoint':n,'authored_muster_drive':True,'static_blocker':False,'axial_distance_to_keep':dist(n,keep)})
 rows.append({'seat':i,'old_ring_keep':old,'authored_keep':keep,'authored_entry':entry,'scout_shoulders':rr})
need(len(old_keep)==1 and len(new_keep)==6 and len(old_scout)==6 and len(new_scout)==18,'exact old collapse and unique corrected static coordinates')
dump(D/'static-authored-coordinate-audit.json',{'schema':'vc-r284-six-assault-public-coordinate-audit/1','source_only':True,'no_runtime':True,'old_unique_keep_anchors':len(old_keep),'new_unique_keep_anchors':len(new_keep),'old_unique_scout_waypoints':len(old_scout),'new_unique_scout_waypoints':len(new_scout),'all_18_authored_drive_clear_at_initial_static_geometry':True,'rows':rows,'not_proven':'actual later dynamic building/path reachability, actual fog/combats/AI victories; inherited native acceptance remains sole authority'})
k='frontier_r46_parallel_fronts_ai.gd';old=P/k;need(source[k]==sha(old),'actual exact six AI bytes')
s=old.read_text();anchor='\treturn g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.parallel_identity_matches() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()\n'
need(s.count(anchor)==1 and 'func _known_keep_cell(' not in s and 'func _public_sector(' not in s,'unique exact six AI hook')
insert='''\n# Balanced axial R218 uses authored reflected rows, not the inherited ring.\n# The legacy ring helper resolves every keep to (0,0) because base_ring=0;\n# its scout points also cluster in the centre. Return only STATIC public\n# scenario anchors from the authenticated map. Inherited visibility checks\n# must still reveal the actual keep before reading its live health or issuing\n# an attack; native order_move remains the sole legal path authority.\nfunc _r284_authored_assault_scope(i:int)->bool:\n\tvar g=match_state\n\treturn i>=0 and i<6 and _lab_model(g) and g.r218_identity() and g.map.get_script()==ParallelModel.ParallelMap and g.map.seats.size()==6 and g.map.home_muster_cells.size()==6\n\nfunc _known_keep_cell(i:int)->Vector2i:\n\tif not _r284_authored_assault_scope(i):return super._known_keep_cell(i)\n\tvar row:Dictionary=match_state.map.seats[i]\n\treturn row.keep\n\nfunc _public_sector(i:int,offset:int=0)->Vector2i:\n\tif not _r284_authored_assault_scope(i):return super._public_sector(i,offset)\n\tvar map=match_state.map\n\tvar row:Dictionary=map.seats[i]\n\tvar entry:Vector2i=row.entry\n\t# Existing callers try offsets 0,+2,-2. The authentic three-cell\n\t# muster drive uses local shoulders +/-1. Mirror via seat_local,\n\t# never rotate a hidden target, inspect live blockers or guess a route.\n\tvar anchor:Vector2i=entry+map.seat_local(Vector2i(-1,clampi(offset,-1,1)),i)\n\treturn anchor if anchor in map.home_muster_cells[i] else entry\n'''
s=s.replace(anchor,anchor+insert);new=D/k;new.write_text(s);patch=D/(k+'.patch');patch.write_text(''.join(difflib.unified_diff(old.read_text().splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
for args,path,expected in [([],old,new),(['-R'],new,old)]:
 actual=subprocess.run(['patch','--batch','--fuzz=0','--silent',*args,'--output','-','--input',str(patch),str(path)],capture_output=True,check=True).stdout;need(actual==expected.read_bytes(),'exact forward/inverse')
change={k:{'before':sha(old),'after':sha(new),'from':str(new.relative_to(W)),'bytes':new.stat().st_size,'patch_sha256':sha(patch),'exact_forward_inverse':True}}
for name,data in [('source',source|{k:sha(new)}),('import',imports),('pre-import-full',full|{k:sha(new)})]:dump(D/('expected-'+name+'-files.json'),data)
dump(D/'source-receipt.json',{'schema':'vc-r284-authored-six-assault-ai-source-only/1','public':False,'source_only':True,'actual_runtime':False,'actual_import':False,'actual_export':False,'actual_raster':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':sha(B/'actual-source-files.json'),'base_import_files_sha256':sha(B/'actual-import-files.json'),'base_full_files_sha256':sha(B/'actual-full-files.json'),'changed_source':change,'unchanged_critical_source_pins':{k:source[k] for k in critical},'new_source_assets':[],'new_source_sidecars':[],'new_imports':[],'expected_source_count':2626,'expected_import_count':806,'expected_full_count':3522,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'actual_static_manifest_coordinate_audit_sha256':sha(D/'static-authored-coordinate-audit.json'),'legacy_save_resume_left_disabled':True,'legacy_save_incompatibility':'V36 exact V35 Pocket and OpenMap scripts, 30 satellite records, distinct format and setup identities; R218 parallel exact 49 stock rows plus different native controller state. Four-person R118 also exact R51/4. No widening identity or fake durable state.','private_scope':'Exact R218 balanced six only, existing explicit native/Web flag still required, R102 6 and 2/4 remain unchanged','scope':'Fix observed source-level zero-ring AI assault anchor bug: six authored keep coordinates instead of 1 central coordinate; 18 authored drive shoulders instead of 6 center-cluster waypoints. Native combat/visibility/path/defence/paid decisions unchanged; no hidden live state access, no fees/resources/terrain changes, no AI proof/run, no save claim.'})
print('SIX_ASSAULT_ROUTING_SOURCE_ONLY',sha(D/'source-receipt.json'),sha(D/'static-authored-coordinate-audit.json'))
