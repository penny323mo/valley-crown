#!/usr/bin/env python3
"""Read-only R354 runtime receipt adjudication; strict independent original donor partition; source only."""
import hashlib,json,difflib,struct,re,subprocess
from pathlib import Path
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent;B=W/'vc-r354-integrated-private-source';P=B/'project'
SRC=P/'frontier_r351_six_keep_materials.gd';OLD=W/'vc-r359-keep-original-slate-prep/frontier_r351_six_keep_materials.gd';SLATE=W/'vc-r359-keep-original-slate-prep/source-receipt.json';R354=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json'
H=lambda b:hashlib.sha256(b).hexdigest()
sha=lambda p:H(p.read_bytes())
def need(x,msg):
 if not x:raise ValueError(msg)
def put(path,x):path.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def once(a,b,c):
 need(a.count(b)==1,'nonunique anchor '+b[:80])
 return a.replace(b,c)
need(sha(R354)=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e','exact actual R354 browser receipt')
need(sha(SLATE)=='01584b0abe88adecb554cc89ec6680a11ef88ba47ba70ae93e0ee2375abba057','exact previous slate candidate')
need(sha(OLD)=='eed01e685e92b290bf2870bb60b31496ed6e1ccb6a5db1a87e64eab9e09a59e6','exact slate candidate helper')
need(sha(B/'actual-import-receipt.json')=='63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6','exact actual R354 import')
actual=json.loads(R354.read_text());ledger=json.loads((B/'actual-source-files.json').read_text())
roles={"dark_l1":1260,"dressed_l1":6702,"iron_l1":84,"lead_l1":94,"stone_l1":7232,"wood_l1":228}
expected_caps={'AuthenticInnerCopingLeft':574,'AuthenticInnerCopingRight':574,'AuthenticGateArchTrim':984}
def obs(key):
 a=actual['receipts'][key]['n'];k=a['r142_native_keep'];c=k['r306_six_authentic_coping_gate'];r=k['r351_native_six_keep_wood_iron']
 need(k['actual_visible_detail'] and k['source_asset_sha256']=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and k['source_triangles']==15600 and k['actual_mesh_roles']==roles and k['original_visible_query_body_retained'],'actual strict current original donor '+key)
 out={'source_asset_sha256':k['source_asset_sha256'],'source_triangles':k['source_triangles'],'actual_original_roles':k['actual_mesh_roles'],'native_tick':a.get('tick',a.get('ticks')),'binder_reason':r['reason'],'bound_role_count':len(r['actual_current_four_slots']),'actual_owned_R306_parts':c['actual_current_parts'],'actual_R306_safe':c['actual_current_safe'],'actual_R306_source_authenticated':c['actual_exact_source_authenticated']}
 if c['actual_current_parts']:
  need({x['name']:x['actual_source_surface_triangles'] for x in c['actual_current_parts']}==expected_caps and c['actual_total_source_triangles']==2132 and c['actual_exact_source_authenticated'] and c['actual_current_safe'] and c['actual_retained_gate_aperture']['actual_retained_portcullis_mesh'],'exact authenticated current R306 count and independent query proof '+key)
 return out
observed={key:obs(key) for key in ['actual_immediate_six_opening_raster_bracket','actual_native_paid_barracks_button','actual_native_barracks_armed','actual_R354_product_visual_fresh_draw_bracket']}
need(observed['actual_immediate_six_opening_raster_bracket']['binder_reason']=='not_attempted' and not observed['actual_immediate_six_opening_raster_bracket']['actual_owned_R306_parts'],'opening original 8/caps0')
need(observed['actual_native_paid_barracks_button']['binder_reason']=='not_attempted' and len(observed['actual_native_paid_barracks_button']['actual_owned_R306_parts'])==3,'actual caps mount first')
for key in ['actual_native_barracks_armed','actual_R354_product_visual_fresh_draw_bracket']:
 need(observed[key]['binder_reason']=='exact current native timber/iron donor identity held' and observed[key]['bound_role_count']==0 and len(observed[key]['actual_owned_R306_parts'])==3,'actual current HOLD with 3 exact R306 parts '+key)
guard={}
for k in ['frontier_r78_native_detailed_keep.gd','frontier_r142_six_detailed_keep.gd','frontier_r306_six_fort_caps.gd','frontier_r46_parallel_fronts_scope.gd','frontier_r82_native_architecture.gd','art/native-r76-title/tevy-castle-keep-lod1-standard.glb']:
 guard[k]=ledger[k];need(sha(P/k)==ledger[k],'exact R354 retained source '+k)
r306=(P/'frontier_r306_six_fort_caps.gd').read_text();r142=(P/'frontier_r142_six_detailed_keep.gd').read_text();source=SRC.read_text()
need('holder=Node3D.new();holder.name="R306AuthenticCopingAndGateTrim";holder.hide();keep.donor.add_child(holder)' in r306 and 'parent.add_child(n);parts.append(n)' in r306,'actual source adds exact three extra MeshInstance3D under donor')
need(r142.index('if r306_caps.tick(v,self)')<r142.index('if r351_materials.tick(v,self,frame)'),'actual source processing order R306 before R351')
need('var mesh_nodes:Array=k.donor.find_children("*","MeshInstance3D",true,false)\n\tif mesh_nodes.size()!=8:return []' in source,'original exact recursive child guard')
graw=(P/'art/native-r76-title/tevy-castle-keep-lod1-standard.glb').read_bytes();n,t=struct.unpack_from('<II',graw,12);need(t==0x4e4f534a,'source glTF JSON')
g=json.loads(graw[20:20+n]);raw_expected={}
for i,mesh in enumerate(g['meshes']):
 node=g['nodes'][i];pr=mesh['primitives'][0];raw_expected[node['name']]=[g['materials'][pr['material']]['name'],g['accessors'][pr['indices']]['count']//3]
need(len(raw_expected)==8 and sum(x[1] for x in raw_expected.values())==15600 and g['nodes'][8]['children']==[6,7] and g['nodes'][9]['children']==[0,1,2,3,4,5,8],'exact original GLB topology 8 roles body/portcullis')
inc=(D/'partition.gd.inc').read_text()
for name,(role,count) in raw_expected.items():need(f'"{name}":["{role}",{count}]' in inc,'strict original node partition '+name)
for name,count in expected_caps.items():need(f'"{name}":{count}' in inc,'strict original R306 part closure '+name)
old=OLD.read_text();new=old
new=once(new,'func _candidate(v,k)->Array[Dictionary]:\n',inc+'\nfunc _candidate(v,k)->Array[Dictionary]:\n')
new=once(new,'model_id=0\n\nfunc _hold(why:String)','model_id=0;r360_gate_observation.clear()\n\nfunc _hold(why:String)')
new=once(new,'\tvar mesh_nodes:Array=k.donor.find_children("*","MeshInstance3D",true,false)\n\tif mesh_nodes.size()!=8:return []','''\tvar partition:=_r360_partition(k)
\tr360_gate_observation=partition.duplicate(false);r360_gate_observation.erase("originals")
\tif not partition.has("originals"):return []
\tvar mesh_nodes:Array=partition.originals''')
new=once(new,'if not ROLE_COUNTS.has(name) or names.has(name):return []','if not ROLE_COUNTS.has(name) or names.has(name):return _r360_held_role("exact target named role",n,src)')
new=once(new,'or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return []\n\t\tif not _old_map','or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return _r360_held_role("exact source material/UV/cull mode",n,src)\n\t\tif not _old_map')
new=once(new,'or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN:return []\n\t\tif n.get_surface_override_material(0)!=null or density_probe._triangles(n.mesh,0)!=count:return []','or src.roughness_texture_channel!=BaseMaterial3D.TEXTURE_CHANNEL_GREEN:return _r360_held_role("exact original low-resolution role map identity",n,src)\n\t\tif n.get_surface_override_material(0)!=null or density_probe._triangles(n.mesh,0)!=count:return _r360_held_role("exact target override/count",n,src)')
new=once(new,'if not is_finite(repeat) or absf(repeat-float(expected[3]))>.05*float(expected[3]):return []','if not is_finite(repeat) or absf(repeat-float(expected[3]))>.05*float(expected[3]):return _r360_held_role("exact role physical UV density",n,src,repeat)')
new=once(new,'if p.is_empty() or uv.size()!=p.size() or tangents.size()!=p.size()*4 or ids.size()!=count*3:return []','if p.is_empty() or uv.size()!=p.size() or tangents.size()!=p.size()*4 or ids.size()!=count*3:return _r360_held_role("exact role vertex UV tangent and index array closure",n,src,repeat)')
new=once(new,'if absf((uv[ids[i+1]]-uv[ids[i]]).cross(uv[ids[i+2]]-uv[ids[i]]))<1.e-10:return []','if absf((uv[ids[i+1]]-uv[ids[i]]).cross(uv[ids[i+2]]-uv[ids[i]]))<1.e-10:return _r360_held_role("exact original nondegenerate UV triangle",n,src,repeat)')
new=once(new,'if rows.size()!=4 or names.size()!=4 or not ROLE_COUNTS.keys().all(func(key):return names.has(key)):return []\n\treturn rows','if rows.size()!=4 or names.size()!=4 or not ROLE_COUNTS.keys().all(func(key):return names.has(key)):\n\t\tr360_gate_observation["first_rejecting_gate"]="exact four target role closure";return []\n\tr360_gate_observation["actual_four_role_candidate_count"]=rows.size()\n\treturn rows')
new=once(new,'if rows.size()!=4:return _hold("exact current native timber/iron donor identity held")','if rows.size()!=4:return _hold("exact current native timber/iron donor identity held: "+str(r360_gate_observation.get("error",r360_gate_observation.get("first_rejecting_gate","scope_or_role_held"))))')
new=once(new,'"r359_current_slate_roof":_roof_receipt(v,k),"reason":reason','"r359_current_slate_roof":_roof_receipt(v,k),"r360_current_original_partition_and_first_rejecting_gate":r360_gate_observation.duplicate(true) if _scope(v,k) and model_id==v.sim.get_instance_id() else {},"reason":reason')
# Roof candidate, shader and independent stage code remain byte-identical.
need(old[old.index('func _roof_hold'):old.index('func tick(v,k,frame:int)')]==new[new.index('func _roof_hold'):new.index('func tick(v,k,frame:int)')],'unchanged independent slate roof chain')
target=D/'frontier_r351_six_keep_materials.gd';target.write_text(new);patch=D/'source.patch';patch.write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+target.name,tofile='b/'+target.name)))
applied=subprocess.run(['patch','-s','--fuzz=0','-o','-','--',str(OLD),str(patch)],check=True,capture_output=True).stdout
need(applied==target.read_bytes(),'exact patch replay')
delta={target.name:{'before':sha(OLD),'after':sha(target),'from':str(target.relative_to(W))}}
r={'schema':'vc-r360-six-keep-strict-authored-partition-source-fix/1','source_only':True,'base_actual_import_sha256':sha(B/'actual-import-receipt.json'),'base_exact_prior_slate_source_receipt_sha256':sha(SLATE),'actual_R354_runtime_receipt':str(R354.relative_to(W)),'actual_R354_runtime_receipt_sha256':sha(R354),'actual_current_samples':observed,'proven_root_cause':'Original R351 exact recursive mesh cardinality 8 gate was evaluated after R306 attaches and verifies its 3 actual MeshInstance3D cap/gate parts under same donor; native actual receipts show 8 original roles plus exactly 3 current authenticated added parts before first HOLD. Old recursive count therefore at least 11; 8 requirement necessarily false. No conjectural material/UV cause.','original_author_glb_nodes':raw_expected,'original_author_triangle_total':15600,'R306_actual_verified_parts':expected_caps,'R306_added_total_triangles':2132,'candidate_strict_partition':'Allow exactly unchanged recursive 8 alone, OR 8 independently verified original named role/count meshes AND exactly three approved holder-owned R306 object-identical children with source auth, exact names/mesh refs/roles/index counts/material/layers/shadow/visibility. Extra unknown desc, altered old role/count, incorrect ownership/hierarchy all HOLD. Original four role material/UV gates remain identical. Bounded first rejection diagnostics exposed only current model. No removal/hide or mutation of R306.','changed_source':delta,'patch_sha256':sha(patch),'guard_pins':guard,'new_source_paths':0,'new_raw_paths':0,'new_uid':0,'actual_import':False,'actual_export':False,'actual_runtime_fixed_verified':False,'actual_raster':False,'actual_phone':False,'public':False,'actual_R354_wood_iron_HOLD_preserved':True,'remaining_other_role_gates_unverified':True,'unchanged_R359_independent_slate_code':True}
put(D/'source-receipt.json',r)
lane={'lane':'R360 actual R354 mesh-count HOLD proven: strict exact original eight + only verified R306 object-identical three authorized trim partition; retain original timber/iron material/UV gates and bounded actual first rejection; independent R359 slate unchanged','base_actual_import_sha256':r['base_actual_import_sha256'],'files':delta,'guard_pins':guard,'import_guard_pins':{},'patch':str(patch.relative_to(W)),'patch_sha256':sha(patch),'receipt':str((D/'source-receipt.json').relative_to(W)),'receipt_sha256':sha(D/'source-receipt.json'),'source_only':True}
put(D/'lane.json',lane)
print(json.dumps({'receipt':sha(D/'source-receipt.json'),'lane':sha(D/'lane.json'),'patch':sha(patch),'delta':delta},indent=2))
