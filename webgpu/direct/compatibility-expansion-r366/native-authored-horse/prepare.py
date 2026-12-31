#!/usr/bin/env python3
"""R366 source-only exact six native horse route. No engine/export/runtime."""
from pathlib import Path
import sys,json,hashlib,difflib,re,struct
from PIL import Image
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent
P=W/'vc-r358-integrated-private-source/project'
sha=lambda b:hashlib.sha256(b).hexdigest()
file_sha=lambda p:sha(p.read_bytes())
def need(x,m):
 if not x:raise ValueError(m)
def put(p,b):
 if p.exists():need(p.read_bytes()==b,'existing output mismatch '+str(p))
 else:p.write_bytes(b)
def dump(p,j):put(p,(json.dumps(j,indent=2,sort_keys=True)+'\n').encode())
recipe=W/'vc-r359-integrated-product-prep/source-receipt.json'
base=W/'vc-r359-integrated-private-source/source-receipt.json'
need(file_sha(recipe)=='03e85d2b978819e50d6ea46e7d5c69b798c57c6cd2e12d6428107de428495d3d','exact R359 source recipe')
need(json.loads(base.read_text())['candidate_overlay_receipt_sha256']==file_sha(recipe),'exact R359 materialized source')
previous=W/'vc-r354-split-native-only-export/export-receipt.json'
need(file_sha(previous)=='f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32','exact prior actual pack receipt')
old_proof=W/'vc-r229-integrated-private-source/actual-native-paid-horse-receipt.json'
proof=json.loads(old_proof.read_text());need(proof['actual_native_exit']==0 and not proof['actual_raster'],'actual existing R219 native paid horse proof only')
inspector=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
need(file_sha(inspector)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db','exact PCK inspector')
sys.path.insert(0,str(inspector.parent));from inspect_spacing_pck import Pack
pack=Pack(next(Path('/tmp/vc-r354-native-adoption-stage').glob('*.pck')))
old_audit=json.loads(previous.read_text())['audit'];need(pack.size==279384804,'actual prior pack size')
source='art/native-r219-mounted/original-author-horse-lod1.glb'
maps=[f'art/native-r219-mounted/original-author-horse-lod1_authored-coat-{n}.png' for n in ['basecolor','normal','rough-metal']]
def pin(path,data):return {'path':'res://'+path,'bytes':len(data),'sha':sha(data)}
native=[pin(p,(P/p).read_bytes()) for p in [source,*maps]]
need(native[0]['sha']=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70','exact original author geometry')
for p,row in zip(maps,native[1:]):
 with Image.open(P/p) as im:need(im.size==(2048,2048) and im.format=='PNG','true original 2K source')
need([r['sha'] for r in native[1:]]==['a21a240903f2a25ed1b8be174e8aa1085d47ea89ccb063c4734b188454f384e6','de653298e8adc7d4e5cb7e2ad7280d8762ef0c152e6152686c030464c0143475','1fc78c678f88e57479b71f75f080d00fe07e9d12852998f756954c75409f7e06'],'exact original source PBR')
web=[];imports={}
for p in [source,*maps]:
 key=p+'.import';r=old_audit['runtime_remaps'][key];data=pack.read(key);need(sha(data)==r['remap_sha256'],'actual current packed remap bytes');web.append(pin(key,data));need(len(r['packed_imports'])==1,'single runtime import')
 for dest,digest in r['packed_imports'].items():
  payload=pack.read(dest);need(sha(payload)==digest==file_sha(P/dest),'actual prior pack + exact current source import match');web.append(pin(dest,payload));imports[dest]=digest
raw=(P/source).read_bytes();magic,ver,total=struct.unpack_from('<4sII',raw);need((magic,ver,total)==(b'glTF',2,len(raw)),'exact glb header');n,k=struct.unpack_from('<II',raw,12);need(k==0x4e4f534a,'glb json');g=json.loads(raw[20:20+n]);triangles={}
for m in g['meshes']:
 for pr in m['primitives']:
  mat=g['materials'][pr['material']]['name'];ct=g['accessors'][pr['indices']]['count'];need(ct%3==0,'triangle index heading');triangles[mat]=triangles.get(mat,0)+ct//3
need(triangles=={'VC_Original_Mature_Anatomical_Coat_PBR':8808,'VC_Original_Woven_Oxblood_Cloth':240,'VC_Original_Warm_Tanned_Leather':868,'VC_Original_Dark_Oak_Saddle_Frame':344,'VC_Original_Aged_Steel_Fittings':184},'exact authored role geometries')
need(len(g['skins'])==1 and len(g['skins'][0]['joints'])==56,'exact source skeleton')
need(set(a['name'] for a in g['animations'])=={'Idle','Walk','Trot','Run','Rear','Death'},'exact actual source gait clips')
credits=['art/native-r219-mounted/SOURCE-CREDITS.md','art/native-r219-mounted/LICENSE-MESH2MOTION-CC0.MD','art/native-r219-mounted/MOUNTED-SOURCE-LICENSE-CLOSURE.json']
need(all(file_sha(P/x)==old_audit['horse_source_credits'][x] for x in credits),'exact source license closure')
# No source GLB deformation or texture manipulation. Existing known 4P adapter
# gets an isolated six-specific entry point and independent exact pack auth.
horse='frontier_r219_native_horse_detail.gd';view='frontier_r46_parallel_fronts_view.gd'
a=(P/horse).read_text();r359=json.loads(recipe.read_text())['changed_source'][view];bs=(W/r359['from']).read_bytes();need(sha(bs)==r359['after'],'exact sealed R359 six view');b=bs.decode();originals={horse:a,view:b}
def rep(s,old,new,count=1):
 need(s.count(old)==count,'exact patch anchor '+old[:90]);return s.replace(old,new)
constants='\n# R366 six-only exact original authored mount, prior actual packed imports.\nconst R366ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")\n'
for name,arr in [('R366_NATIVE_AUTH',native),('R366_WEB_AUTH',web)]:
 constants+=f'const {name}:Array[Dictionary]=[\n'+''.join(' '+json.dumps(x,separators=(',',':'))+',\n' for x in arr)+']\n'
constants+='var r366_auth_index:int=0\nvar r366_auth_verified:Dictionary={}\nvar r366_last_frame:int=-1\nvar r366_first_bound_tick:int=-1\nvar r366_reason:="not_started"\n'
a=rep(a,'var tack_error:=""\n','var tack_error:=""\n'+constants)
a=rep(a,' bound.clear();pack=null;session=0;last_load_frame=-1;source_raw_verified=false;error="";tack_pack_active=false;tack_error=""\n',' bound.clear();pack=null;session=0;last_load_frame=-1;source_raw_verified=false;error="";tack_pack_active=false;tack_error=""\n r366_auth_index=0;r366_auth_verified.clear();r366_last_frame=-1;r366_first_bound_tick=-1;r366_reason="not_started"\n')
# Keep 4P exact source path behavior unchanged. Six installs an additional
# strict coat identity check before hiding legacy geometry.
a=rep(a,'func _install(v,row:Dictionary)->bool:','func _install(v,row:Dictionary,six_exact:bool=false)->bool:')
a=rep(a,' if art.is_empty():root.queue_free();return false\n',' if art.is_empty() or (six_exact and not _tack_original_coat(art.coat)):root.queue_free();return false\n')
a+='''
# Separate exact 6P route. Reuse the prior authored horse visual only; no
# experimental chart, no raw remap claim on Web, no changes to native rider.
func _r366_scope(v)->bool:
 return enabled() and R366ParallelScope.active_view(v) and v.sim.r218_identity() and not v.orientation_suspended

func _r366_auth_pins()->Array:
 return R366_WEB_AUTH if OS.has_feature("web") else R366_NATIVE_AUTH

func _r366_authenticated()->bool:
 return r366_auth_index==_r366_auth_pins().size() and r366_auth_verified.size()==_r366_auth_pins().size()

func _r366_auth_step()->bool:
 var pins:Array=_r366_auth_pins()
 if r366_auth_index>=pins.size():return false
 var pin:Dictionary=pins[r366_auth_index]
 var f:=FileAccess.open(pin.path,FileAccess.READ)
 if f==null:return false
 var n:=f.get_length();f.close()
 if n!=int(pin.bytes) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
 r366_auth_verified[pin.path]=pin.sha;r366_auth_index+=1
 return true

func _r366_actor(v,id:int)->Dictionary:
 var own:Dictionary=v.sim._actor(v.seat,id,false)
 if own.is_empty() or own.kind!="horse":return {}
 return _current(v,id)

func _r366_same_actor(r:Dictionary,c:Dictionary)->bool:
 return not c.is_empty() and c.actor==r.actor and c.body==r.body and c.rider==r.rider and c.grip==r.grip and c.lance==r.lance and c.selection==r.selection and c.parts==r.parts

func _r366_row_current(r:Dictionary,c:Dictionary)->bool:
 if not _r366_same_actor(r,c) or not is_instance_valid(r.root) or not r.root.is_visible_in_tree() or r.root.get_parent()!=r.actor or not is_instance_valid(r.mesh) or not is_instance_valid(r.sk) or not is_instance_valid(r.anim):return false
 if r.mesh.skin==null or r.mesh.skin.get_bind_count()!=56 or r.mesh.get_node_or_null(r.mesh.skeleton)!=r.sk:return false
 if r.mesh.get_active_material(r.role_slots["VC_Original_Mature_Anatomical_Coat_PBR"])!=r.coat or r.mesh.get_active_material(r.cloth_slot)!=r.cloth or not _tack_original_coat(r.coat):return false
 return r.hidden.all(func(q):return is_instance_valid(q.node) and not q.node.visible)

func _r366_hold(why:String):
 for row:Dictionary in bound.values():_restore(row)
 bound.clear();error=why;r366_reason="held"

func tick_six(v):
 if not _r366_scope(v):
  if session!=0:reset()
  return
 if session!=v.sim.get_instance_id():reset();session=v.sim.get_instance_id()
 if v.sim.ticks<26 or not error.is_empty():return
 var candidates:Array=[]
 for id:int in v.units:
  var row:=_r366_actor(v,id)
  if not row.is_empty():candidates.append(row)
 candidates.sort_custom(func(x,y):return x.id<y.id if is_equal_approx(x.rank,y.rank) else x.rank<y.rank)
 var chosen:Array=candidates.slice(0,CAP)
 var ids:Array=chosen.map(func(r):return r.id)
 for id:int in bound.keys():
  if id not in ids:
   _restore(bound[id]);bound.erase(id);continue
  var r:Dictionary=bound[id]
  if not _r366_row_current(r,_r366_actor(v,id)):
   _r366_hold("exact current six mounted identity/material held; original restored");return
  if not _pose(v,r):
   _r366_hold("exact current native rider/socket registration held; original restored");return
 if chosen.is_empty():r366_reason="awaiting_close_current_own_cavalry";return
 # Paused/hidden menus may keep existing stable visual, never load new art.
 if v.match_paused or v.match_menu_open() or v.expanded_map_open() or v.debrief!=null:return
 var frame:int=Engine.get_process_frames()
 if r366_last_frame==frame:return
 if not _r366_authenticated():
  r366_last_frame=frame;r366_reason="exact_original_source_or_actual_prior_packed_import"
  if not _r366_auth_step():_r366_hold("exact six mounted source/import bytes held")
  return
 if pack==null:
  r366_last_frame=frame;r366_reason="loading_original_authored_mount"
  source_raw_verified=not OS.has_feature("web")
  if not _load_original():_r366_hold("exact original authored mount scene held")
  return
 for r:Dictionary in chosen:
  if bound.has(r.id):continue
  r366_last_frame=frame
  if not _install(v,r,true):_r366_hold("exact original mount coat/rig/socket held; native original remains");return
  if r366_first_bound_tick<0:r366_first_bound_tick=v.sim.ticks
  r366_reason="actual_native_candidate_bound";return
 r366_reason="current_native_candidates_settled"

func six_receipt(v)->Dictionary:
 var rows:Array=[]
 if _r366_scope(v) and v.sim.get_instance_id()==session and _r366_authenticated():
  for id:int in bound:
   var r:Dictionary=bound[id]
   if not _r366_row_current(r,_r366_actor(v,id)):continue
   rows.append({"id":id,"current_exact_authored_roles":ROLES.duplicate(),"actual_source_triangles":10444,"actual_original_coat_role_triangles":8808,"actual_original_coat_map_pixels":[2048,2048,2048],"actual_original_coat_texture_paths_exact":true,"actual_source_clip":str(r.anim.assigned_animation),"actual_source_phase":r.anim.current_animation_position,"actual_source_socket_native_rider_distance":r.actual_saddle_native_rider_distance,"actual_same_native_rider_body_lance_grip_selection_objects":true,"offline_source_ground_estimate_only":r.source_ground_estimate_only,"actual_native_gameplay_mutation":false,"full_cavalry_hd_claim":false,"human_rider_art_upgraded":false,"tack_high_resolution_claim":false})
 return {"schema":"vc-r366-six-exact-original-authored-cavalry/1","current_rows":rows,"actual_original_auth_verified":_r366_authenticated(),"actual_original_raw_source_verified":source_raw_verified,"actual_packed_import_verified":OS.has_feature("web") and _r366_authenticated(),"actual_source_auth_count":r366_auth_index,"first_bound_tick":r366_first_bound_tick,"reason":r366_reason,"error":error,"current_cap":CAP,"actual_raster_verified":false,"actual_phone_verified":false}
'''
# Fix inherited sentinel for first bind to match reset; zero is valid start but
# actual mount occurs after tick 26; -1 distinguishes no runtime bind.
a=a.replace('var r366_first_bound_tick:int=-1','var r366_first_bound_tick:int=-1')
b=rep(b,'var r359_spear=R359Spear.new()\n','var r359_spear=R359Spear.new()\nconst R366Horse=preload("res://frontier_r219_native_horse_detail.gd")\nvar r366_horse=R366Horse.new()\n')
b=rep(b,'\tr359_spear.tick_six(self)\n','\tr359_spear.tick_six(self)\n\tr366_horse.tick_six(self)\n')
b=rep(b,'r359_spear.reset();r316_worker.reset()','r359_spear.reset();r366_horse.reset();r316_worker.reset()',2)
b=rep(b,'\t\tresult["r359_native_six_authored_spear"]=r359_spear.six_receipt(self)\n','\t\tresult["r359_native_six_authored_spear"]=r359_spear.six_receipt(self)\n\t\tresult["r366_native_six_authored_cavalry"]=r366_horse.six_receipt(self)\n')
changes={horse:a,view:b};patch='';files={}
for name,text in changes.items():
 put(D/name,text.encode());old=originals[name];patch+=''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),'a/'+name,'b/'+name));files[name]={'before':sha(old.encode()),'after':sha(text.encode()),'from':str((D/name).relative_to(W))}
put(D/'source.patch',patch.encode())
# Static exact invariants and prior imported source role proof; no parser
# execution here, so parent can do one combined check after integration.
need(a.count('func tick(v):')==1 and a.count('func tick_six(v):')==1 and a.count('func receipt(v)')==1 and a.count('func six_receipt(v)')==1,'separate old/new scoped API')
for f in ['_pose','_old_parts','_current','_validate_tree','_load_original','_restore','_tack_original_coat','tick','receipt']:
 pat=r'^func '+f+r'\(.*?(?=^func |\Z)';old=re.search(pat,originals[horse],re.M|re.S);new=re.search(pat,a,re.M|re.S)
 if f=='receipt':need(new.group().startswith(old.group()),'exact old receipt preserved')
 else:need(old.group()==new.group(),'exact old horse function preserved '+f)
need('sim.' not in '\n'.join(line for line in a[a.index('func tick_six'):].splitlines() if 'sim.' in line and 'get_instance_id' not in line and 'ticks' not in line),'new read-only simulation access')
need('mount_rider' not in a[a.index('func tick_six'):],'no rider replacement')
need(b.count('r366_horse.reset()')==2 and b.count('r366_horse.tick_six(self)')==1,'separate six lifecycle')
receipt={'schema':'vc-r366-six-exact-original-authored-cavalry-source/1','base_source_recipe_sha256':file_sha(recipe),'base_materialized_source_receipt_sha256':file_sha(base),'prior_actual_R354_packed_export_sha256':file_sha(previous),'prior_actual_native_R229_paid_horse_receipt_sha256':file_sha(old_proof),'native_original_pins':native,'actual_prior_packed_remap_import_pins':web,'current_exact_native_import_pins':imports,'author_license_pins':{x:file_sha(P/x) for x in credits},'original_material_role_triangle_counts':triangles,'source_original_total_triangles':sum(triangles.values()),'source_original_coat_map_sizes':[[2048,2048]]*3,'source_original_skeleton_joint_count':56,'original_gait_clips':sorted(a['name'] for a in g['animations']),'new_asset_bytes':0,'one_existing_source_mount_or_one_hash_job_per_frame':True,'max_near_visible_own_horses':2,'retains_native_actor_rider_arms_weapon_selection_and_pose':True,'authored_coat_not_photographic_scan':True,'cc0_original_mesh2motion_rig_and_clips':True,'original_author_coat_not_upscaled':True,'tack_and_human_rider_hd_claim':False,'old_4p_source_logic_preserved':True,'actual_parser':False,'static_source_check':True,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'phone':False,'public':False,'files':files,'patch_sha256':file_sha(D/'source.patch')}
dump(D/'source-receipt.json',receipt)
dump(D/'lane.json',{'lane':'R366 exact native six-player close authenticated original horse coat and gait, 10,444 authored tris and 8,808 three true original 2K coat role tris, original native rider/weapon/selection/pose authority retained; source-only','base_source_recipe_sha256':file_sha(recipe),'files':files,'guard_pins':{x:file_sha(P/x) for x in [source,*maps,*credits,'frontier_mount.gd','frontier_units.gd','frontier_horse_sculpt.gd','frontier_r46_parallel_fronts_scope.gd']},'import_guard_pins':imports,'patch':str((D/'source.patch').relative_to(W)),'patch_sha256':file_sha(D/'source.patch'),'receipt':str((D/'source-receipt.json').relative_to(W)),'receipt_sha256':file_sha(D/'source-receipt.json'),'source_only':True})
print('PASS',file_sha(D/'source-receipt.json'),file_sha(D/'source.patch'))
