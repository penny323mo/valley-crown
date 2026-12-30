from pathlib import Path
import hashlib,json
D=Path(__file__).parent;R=Path('/workspace/scratch/539b1a9434de/vc-r112-four-hd-performance-private-source');P=R/'project';N='frontier_r82_native_environment.gd';F=P/N;O=D/'overlay-final'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(F)=='be758a850e05a3a071aa2023f96d8ecd9bfd76328921776261f9c458b0b70016'
s=F.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a[:120];s=s.replace(a,b,1)
rep('var checked_tick:int=-1','''var checked_tick:int=-1
# Exact R113 bounded staged preparation. One heavy native operation per
# actual process frame, never a fabricated timer pulse or stale render lease.
const FOREST_LOAD_ORDER=["spruce_leaf","spruce_bark","beech_leaf","beech_bark"]
var forest_load_phase:String="idle"
var forest_load_index:int=0
var forest_load_compressed:=PackedByteArray()
var forest_load_raw:=PackedByteArray()
var forest_work_frame:int=-1
var forest_work_trace:Array[Dictionary]=[]
var forest_grove_job:Dictionary={}
var forest_failed_variants:Dictionary={}
var forest_job_generation:int=0''')
rep('\tmaterial=null;source_attempted=false;ground_error="";forest_error="";model_id=0;checked_tick=-1','''\tmaterial=null;source_attempted=false;ground_error="";forest_error="";model_id=0;checked_tick=-1
\tforest_load_phase="idle";forest_load_index=0;forest_load_compressed.clear();forest_load_raw.clear();forest_work_frame=-1
\tforest_work_trace.clear();forest_grove_job.clear();forest_failed_variants.clear();forest_job_generation=0''')
a='''# Lossless compressed transport of exact decoded official authored mips.
# No generated opacity, resize, UV or source geometry change.
func _r107_source_texture(pin:Dictionary,path:String)->Texture2D:
\tvar compressed:=FileAccess.get_file_as_bytes(path)
\tif compressed.size()!=pin.mip_bytes or FileAccess.get_sha256(path)!=pin.mip_sha:return null
\tvar raw:=compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
\tif raw.size()!=pin.raw_bytes:return null
\tvar ctx:=HashingContext.new()
\tif ctx.start(HashingContext.HASH_SHA256)!=OK or ctx.update(raw)!=OK or ctx.finish().hex_encode()!=pin.raw_sha:return null
\tvar im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,raw)
\tif im==null or not im.has_mipmaps() or im.get_mipmap_count()!=pin.mip_count:return null
\tvar tex:=ImageTexture.create_from_image(im)
\tif tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return null
\treturn tex'''
b='''# Exact decoded source only. No downsample, opacity changes or partial install.
func _r113_hash_matches(bytes:PackedByteArray,expected:String)->bool:
\tvar ctx:=HashingContext.new()
\treturn ctx.start(HashingContext.HASH_SHA256)==OK and ctx.update(bytes)==OK and ctx.finish().hex_encode()==expected

func _r113_begin_work()->int:
\tvar frame:int=Engine.get_process_frames()
\tif forest_work_frame==frame:return -1
\tforest_work_frame=frame
\treturn Time.get_ticks_usec()

func _r113_record_work(v,label:String,started:int,ok:bool):
\tif forest_work_trace.size()>=64:forest_work_trace.pop_front()
\tforest_work_trace.append({"actual_native_process_frame":forest_work_frame,"actual_native_tick":v.sim.ticks,"operation":label,"actual_duration_usec":maxi(0,Time.get_ticks_usec()-started),"completed":ok,"generation":forest_job_generation})

func _r113_clear_unmounted_source():
\tforest_load_compressed.clear();forest_load_raw.clear();species.clear();leaf_textures.clear();bark_textures.clear();bark_materials.clear();beech_shade=null

func _r113_source_hold(why:String):
\t# Source failure never retries within model. No authored grove is installed
\t# until complete source and mesh checks pass; prior actual photo stock stays.
\t_r113_clear_unmounted_source();forest_grove_job.clear()
\tforest_load_phase="held";source_attempted=true;forest_error=why

func _r113_cancel_incomplete():
\tforest_grove_job.clear()
\tif forest_load_phase not in ["idle","ready","held"]:
\t\t_r113_clear_unmounted_source()
\t\tforest_load_phase="idle";forest_load_index=0;source_attempted=false

func _r113_texture_step()->bool:
\tvar item:String=FOREST_LOAD_ORDER[forest_load_index]
\tvar role:String=item.get_slice("_",0)
\tvar leaf:bool=item.ends_with("_leaf")
\tvar pin:Dictionary=TREES[role] if leaf else BARKS[role]
\tvar path:String=FOREST_ROOT+String(pin.leaf_mips if leaf else pin.file)
\tmatch forest_load_phase:
\t\t"compressed":
\t\t\tforest_load_compressed=FileAccess.get_file_as_bytes(path)
\t\t\tif forest_load_compressed.size()!=pin.mip_bytes or not _r113_hash_matches(forest_load_compressed,pin.mip_sha):return false
\t\t\tforest_load_phase="decompress"
\t\t"decompress":
\t\t\tforest_load_raw=forest_load_compressed.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
\t\t\tforest_load_compressed.clear()
\t\t\tif forest_load_raw.size()!=pin.raw_bytes:return false
\t\t\tforest_load_phase="raw_sha"
\t\t"raw_sha":
\t\t\tif not _r113_hash_matches(forest_load_raw,pin.raw_sha):return false
\t\t\tforest_load_phase="upload"
\t\t"upload":
\t\t\tvar im:=Image.create_from_data(int(pin.width),int(pin.height),true,Image.FORMAT_RGBA8,forest_load_raw)
\t\t\tif im==null or not im.has_mipmaps() or im.get_mipmap_count()!=pin.mip_count:return false
\t\t\tvar tex:=ImageTexture.create_from_image(im)
\t\t\tif tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return false
\t\t\tif leaf:leaf_textures[role]=tex
\t\t\telse:bark_textures[role]=tex
\t\t\tforest_load_raw.clear();forest_load_index+=1
\t\t\tforest_load_phase="species_spruce" if forest_load_index==FOREST_LOAD_ORDER.size() else "compressed"
\t\t_:return false
\treturn true'''
rep(a,b)
rep('''\tif not bark_textures.has(role):
\t\tvar tex:=_r107_source_texture(pin,FOREST_ROOT+pin.file)
\t\tif tex==null:return null
\t\tbark_textures[role]=tex''','''\tif not bark_textures.has(role):return null''')
rep('''\tvar tex:=_r107_source_texture(pin,FOREST_ROOT+pin.leaf_mips)
\tif tex==null:return null''','''\tvar tex:=leaf_textures.get(role) as Texture2D
\tif tex==null or tex.get_width()!=pin.width or tex.get_height()!=pin.height:return null''')
a=s.index('func _load_species()->bool:');z=s.index('\nfunc _grove(',a);old=s[a:z]
# Preserve authored validation body exactly except former outer loop moved to
# single-role stage. Unindent one level of the old for body; final return changed.
lines=old.splitlines();assert lines[3]=='\tfor role:String in TREES:'
body=lines[4:-1];assert all(x.startswith('\t\t') for x in body)
body='\n'.join(x[1:] for x in body)
new='''func _r113_load_one_species(role:String)->bool:
'''+body+'''
\treturn true

func _r113_species_step(v)->bool:
\tif forest_load_phase=="ready":return species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2
\tif forest_load_phase=="held":return false
\tvar started:=_r113_begin_work()
\tif started<0:return false
\tif forest_load_phase=="idle":
\t\tsource_attempted=true;forest_load_phase="compressed";forest_load_index=0;forest_job_generation+=1
\tvar label:String=forest_load_phase
\tvar ok:=false
\tif forest_load_phase in ["species_spruce","species_beech"]:
\t\tvar role:String="spruce" if forest_load_phase=="species_spruce" else "beech"
\t\tok=_r113_load_one_species(role)
\t\tif ok:
\t\t\tforest_load_phase="species_beech" if role=="spruce" else "ready"
\t\t\tif forest_load_phase=="ready":ok=species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2
\telse:
\t\tlabel=String(FOREST_LOAD_ORDER[forest_load_index])+":"+forest_load_phase
\t\tok=_r113_texture_step()
\t_r113_record_work(v,label,started,ok)
\tif not ok:_r113_source_hold(forest_error if not forest_error.is_empty() else "exact staged forest source unavailable "+label)
\t# A later actual process frame may build geometry. No catch-up work here.
\treturn false
'''
rep(old,new+'\n')
a=s.index('func _grove(');z=s.index('\nfunc _current(',a);old=s[a:z]
# Build exact deterministic old geometry; retain original placement and
# material insertion order by copying the body verbatim into per-tree phase.
start=old.index('\tvar roots:Array[Vector2]');end=old.index('\tvar result:=ArrayMesh.new()');piece=old[start:end]
assert '\tfor k:int in range(GROVE_SPECIES.size()):\n' in piece
# New task takes one tree: remove the loop, keep its body and indent only to
# the surrounding phase. root/height arrays remain identical.
piece=piece.replace('\tfor k:int in range(GROVE_SPECIES.size()):\n','\tvar k:int=forest_grove_job.tree_index\n',1)
# Original loop body has two tabs; phase body is also two tabs, and root
# arrays need two tabs. Indent only one-tab declarations after replacement.
piece='\n'.join('\t'+x if x.startswith('\t') and not x.startswith('\t\t') else x for x in piece.splitlines())
new='''func _r113_grove_variant(key:int,max_height:float)->String:
\treturn "%d:%.1f"%[key,floorf(minf(max_height,3.35)*10.)/10.]

func _r113_grove_step(v,stock_id:int,key:int,max_height:float)->ArrayMesh:
\t# Exact overlapping authored trees and material groups, old transforms
\t# retained. Build privately over frames and never reveal partial geometry.
\tvar height:float=floorf(minf(max_height,3.35)*10.)/10.
\tvar id:String=_r113_grove_variant(key,max_height)
\tif height<1.5:forest_failed_variants[id]=true;return null
\tif variants.has(id):return variants[id]
\tif forest_failed_variants.has(id):return null
\tvar started:=_r113_begin_work()
\tif started<0:return null
\tif forest_grove_job.is_empty() or forest_grove_job.variant!=id or forest_grove_job.stock_id!=stock_id:
\t\tforest_grove_job={"variant":id,"stock_id":stock_id,"phase":"append","tree_index":0,"groups":{},"material_index":0}
\tvar phase:String=forest_grove_job.phase
\tvar groups:Dictionary=forest_grove_job.groups
\tif phase=="append":
'''+piece+'''
\t\tforest_grove_job.tree_index=k+1
\t\tif forest_grove_job.tree_index==GROVE_SPECIES.size():
\t\t\tforest_grove_job.phase="commit";forest_grove_job["result"]=ArrayMesh.new();forest_grove_job["material_keys"]=groups.keys()
\t\t_r113_record_work(v,"grove_append_tree:"+str(k),started,true)
\t\treturn null
\tvar result:ArrayMesh=forest_grove_job.result
\tif phase=="commit":
\t\tvar group_index:int=forest_grove_job.material_index
\t\tvar keys:Array=forest_grove_job.material_keys
\t\tvar mat:StandardMaterial3D=keys[group_index]
\t\tvar tool:SurfaceTool=groups[mat]
\t\ttool.index();tool.commit(result)
\t\tforest_grove_job.material_index=group_index+1
\t\tif forest_grove_job.material_index==keys.size():forest_grove_job.phase="verify"
\t\t_r113_record_work(v,"grove_commit_material:"+str(group_index),started,true)
\t\treturn null
\tvar tris:=0
\tfor j:int in range(result.get_surface_count()):
\t\tvar a:Array=result.surface_get_arrays(j)
\t\ttris+=int(a[Mesh.ARRAY_INDEX].size()/3)
\tvar ok:bool=phase=="verify" and tris==GROVE_TRIANGLES and result.get_surface_count()==GROVE_SURFACES
\t_r113_record_work(v,"grove_verify_complete",started,ok)
\tforest_grove_job.clear()
\tif not ok:forest_failed_variants[id]=true;return null
\tif variants.size()>=4:variants.erase(variants.keys()[0])
\tvariants[id]=result
\t# Mount only on a later actual frame after re-evaluating current stock.
\treturn null
'''
rep(old,new+'\n')
rep('''\tif not Scope.active_view(v) or v.sim.get_instance_id()!=model_id or checked_tick==v.sim.ticks:return
\tchecked_tick=v.sim.ticks''','''\tif not Scope.active_view(v) or v.sim.get_instance_id()!=model_id:
\t\t_r113_cancel_incomplete();return
\tif checked_tick==v.sim.ticks:return
\tchecked_tick=v.sim.ticks''')
rep('''\t\tinstalled.clear()
\t\treturn''','''\t\tinstalled.clear()
\t\t_r113_cancel_incomplete()
\t\treturn''')
rep('''\tif installed.size()>=MAX_FOREST_GROVES:return
\tvar current_ids:Array=[]''','''\tif installed.size()>=MAX_FOREST_GROVES:
\t\tforest_grove_job.clear();return
\tvar current_ids:Array=[]''')
rep('''\tfor id:int in current_ids:
\t\tif installed.size()>=MAX_FOREST_GROVES:break''','''\tif not forest_grove_job.is_empty() and current_ids.has(forest_grove_job.stock_id):
\t\tvar pending_id:int=forest_grove_job.stock_id
\t\tcurrent_ids.erase(pending_id);current_ids.push_front(pending_id)
\tvar has_eligible:=false
\tfor id:int in current_ids:
\t\tif installed.size()>=MAX_FOREST_GROVES:break''')
rep('''\t\tattempted[id]=true
\t\tif not _load_species():return
\t\tvar key:int=posmod(hash(pile.pos),4)
\t\tvar grove:=_grove(key,old.get_aabb().end.y)
\t\tif grove==null or not _within_stock(v,pile,grove):continue
\t\tif not _canopy_resolvable(v,pile,grove):attempted.erase(id);continue''','''\t\thas_eligible=true
\t\tif not _r113_species_step(v):return
\t\tvar key:int=posmod(hash(pile.pos),4)
\t\tvar height:float=old.get_aabb().end.y
\t\tvar variant:String=_r113_grove_variant(key,height)
\t\tvar grove:=_r113_grove_step(v,id,key,height)
\t\tif grove==null:
\t\t\tif forest_failed_variants.has(variant):attempted[id]=true;continue
\t\t\treturn
\t\tif not _within_stock(v,pile,grove):attempted[id]=true;continue
\t\tif not _canopy_resolvable(v,pile,grove):continue
\t\tvar install_started:=_r113_begin_work()
\t\tif install_started<0:return
\t\tattempted[id]=true''')
rep('''\t\tinstalled[id]={"mesh":grove,"piece":mi,"prior_photo":old}
\t\t# At most one new installed mesh per actual native tick; bounded work.
\t\tbreak''','''\t\tinstalled[id]={"mesh":grove,"piece":mi,"prior_photo":old}
\t\t_r113_record_work(v,"grove_atomic_full_mount",install_started,true)
\t\t# At most one new installed mesh per actual native tick; bounded work.
\t\tbreak
\tif not has_eligible:_r113_cancel_incomplete()''')
rep('''"forest_quality_hold":FOREST_QUALITY_HOLD''','''"forest_staged_work":{"schema":"vc-r113-native-forest-staged-work/1","phase":forest_load_phase,"texture_index":forest_load_index,"actual_current_work_frame":forest_work_frame,"current_compressed_bytes":forest_load_compressed.size(),"current_raw_bytes":forest_load_raw.size(),"current_private_grove_phase":forest_grove_job.get("phase","none"),"actual_trace":forest_work_trace.duplicate(true),"actual_source_loaded_only":forest_load_phase=="ready","partial_mesh_mount_allowed":false},"forest_quality_hold":FOREST_QUALITY_HOLD''')
assert '_r107_source_texture' not in s and 'func _load_species(' not in s and 'func _grove(' not in s
assert not O.exists();O.mkdir();(O/N).write_text(s)
q={'schema':'vc-r113-staged-native-forest-source-only/1','base_source':str(F),'base_sha256':sha(F),'new_sha256':sha(O/N),'base_actual_import_receipt_sha256':sha(R/'actual-import-receipt.json'),'actual_verified_source_payload_sizes':{'compressed_total_bytes':10160310,'raw_total_bytes':61516464,'max_one_raw_buffer_bytes':22369620},'source_art_or_geometry_assets_changed':0,'one_heavy_operation_per_actual_process_frame':True,'no_partial_grove_mesh_mount':True, 'each_complete_grove_mount_separate_actual_frame':True, 'offline_actual_mip_audit_sha256':'9c6d5df7159352ff3b56cfa3863a77efc13d2d872507017860db56d2b3350376','private_forest_quality_hold_retained':True,'actual_compile_runtime_or_raster':False,'public':False}
(D/'source-receipt-final.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(D/'source-receipt-final.json'),sha(O/N))
