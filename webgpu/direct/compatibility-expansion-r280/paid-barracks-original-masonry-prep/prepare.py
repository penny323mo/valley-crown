from pathlib import Path
import hashlib,json,difflib
base=Path("vc-r270-integrated-private-source/project")
out=Path("vc-r280-paid-barracks-original-masonry-prep")
def change(s,a,b):
 assert s.count(a)==1, a
 return s.replace(a,b)
a=base/"frontier_r82_native_architecture.gd"
s=a.read_text()
t=change(s,'func _r198_receipt_pin(key:String,band:String,role:String)->Dictionary:\n\treturn R198_CASTLE_MAP_PINS[key] if R198_CASTLE_MAP_PINS.has(key) else _r107_pin(band,role)', '''# R280: reuse already verified live originals, never decode a duplicate.
# Only explicit private candidate; normal R82/R184 routes remain unchanged.
func r280_requested()->bool:
	return "--r280-native-paid-barracks-masonry-private" in OS.get_cmdline_user_args()

func r280_ready(v)->bool:
	if not r280_requested() or not v.r78_detailed_keep.r263_committed:return false
	var pins:Dictionary=v.r78_detailed_keep.R263_MAPS
	for role:String in ["normal","arm"]:
		var t:Texture2D=v.r78_detailed_keep.r263_textures.get(role)
		if t==null or t.get_size()!=Vector2(2048,2048) or not t.resource_name.contains(str(pins[role].sha)):return false
		var d:Texture2D=textures.get("r198_dressed_"+role)
		if d==null or d.get_size()!=Vector2(2048,2048) or not d.resource_name.contains(str(R198_CASTLE_MAP_PINS["r198_dressed_"+role].sha)):return false
	for band:String in ["stone","dressed"]:
		var diffuse:Texture2D=textures.get(band+"_diff")
		if diffuse==null or diffuse.get_size()!=Vector2(2048,2048) or not diffuse.resource_name.contains(str(_r107_pin(band,"diff").sha)):return false
	textures["r280_stone_normal"]=v.r78_detailed_keep.r263_textures.normal
	textures["r280_stone_arm"]=v.r78_detailed_keep.r263_textures.arm
	return true

func r280_keys(band:String)->Array[String]:
	if band=="stone":return ["stone_diff","r280_stone_normal","r280_stone_arm"]
	if band=="dressed":return ["dressed_diff","r198_dressed_normal","r198_dressed_arm"]
	return [band+"_diff",band+"_normal",band+"_arm"]

func r280_own_barracks(v,i:int,rows:Array)->bool:
	if i<0 or v.sim.sites[i].owner!=v.seat or v.sim.sites[i].kind!="barracks":return false
	var counts:Dictionary={}
	for row:Dictionary in rows:
		if row.role in ["Stone","Stone_Trim"]:counts[row.role]=row.triangles
	return counts=={"Stone":592,"Stone_Trim":408}

func _r198_receipt_pin(key:String,band:String,role:String)->Dictionary:
	if key=="r280_stone_normal":return {"sha":"86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f","size":2048}
	if key=="r280_stone_arm":return {"sha":"41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de","size":2048}
	return R198_CASTLE_MAP_PINS[key] if R198_CASTLE_MAP_PINS.has(key) else _r107_pin(band,role)''')
t=change(t,'func _apply(i:int,rows:Array)->bool:', 'func _apply(i:int,rows:Array,r280:bool=false)->bool:')
t=change(t,'var keys:Array[String]=_r198_castle_keys(band) if i==-1 else [band+"_diff",band+"_normal",band+"_arm"]','var keys:Array[String]=_r198_castle_keys(band) if i==-1 else r280_keys(band) if r280 and row.role in ["Stone","Stone_Trim"] else [band+"_diff",band+"_normal",band+"_arm"]')
t=change(t,'if row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)','if r280 and row.role in ["Stone","Stone_Trim"]:cache_key+=":r280-original-2k"\n\t\tif row.has("r107_uv_scale"):cache_key+=":granary:"+str(row.r107_uv_scale)')
t=change(t,'if not _apply(i,rows):errors[i]="native material override mismatch"','if not _apply(i,rows,r280_own_barracks(v,i,rows) and r280_ready(v)):errors[i]="native material override mismatch"')
# Existing bound site migration, preserving the exact active material as rollback target.
t=change(t,'\t# A single candidate per refresh. Old scene stays rendered until all','''	# Upgrade an earlier paid completed visible hall once its original maps
	# become available. Copy row dictionaries; never mutate old receipt rows.
	if r280_ready(v):
		for key:Variant in bound:
			var id:int=int(key)
			if id<0 or not r280_own_barracks(v,id,bound[id]) or _eligible(v,id)==null or errors.has(id):continue
			var old_rows:Array=bound[id]
			if old_rows.any(func(r):return r.r198_texture_keys.has("r280_stone_normal")):continue
			var next_rows:Array=[]
			var valid:=true
			for row:Dictionary in old_rows:
				if not is_instance_valid(row.mesh) or row.mesh.get_active_material(row.slot)!=row.material:valid=false;break
				next_rows.append(row.duplicate())
			if not valid:continue
			if not _apply(id,next_rows,true):
				for old:Dictionary in old_rows:old.mesh.set_surface_override_material(old.slot,old.material)
				errors[id]="R280 exact paid body upgrade held; prior materials restored"
			return
	# A single candidate per refresh. Old scene stays rendered until all''')
# avoid calling r280_ready every frame when false flag; built in.
b=base/"frontier_r184_native_barracks_portal.gd"
u=b.read_text()
v=change(u,'func _material(v,row:Dictionary)->StandardMaterial3D:', 'func _material(v,row:Dictionary,original:bool=false)->StandardMaterial3D:')
v=change(v,'var key:String=str(old.get_instance_id())+":"+band','var key:String=str(old.get_instance_id())+":"+band+(":r280-original-2k" if original else "")')
v=change(v,'var source=v.r82_native_architecture.textures\n var m:=old.duplicate()', 'var source=v.r82_native_architecture.textures\n var keys:Array[String]=v.r82_native_architecture.r280_keys(band) if original else [band+"_diff",band+"_normal",band+"_arm"]\n var m:=old.duplicate()')
v=change(v,'m.albedo_texture=source[band+"_diff"]\n m.normal_texture=source[band+"_normal"];m.normal_enabled=true\n m.roughness_texture=source[band+"_arm"];m.ao_texture=source[band+"_arm"]','m.albedo_texture=source[keys[0]]\n m.normal_texture=source[keys[1]];m.normal_enabled=true\n m.roughness_texture=source[keys[2]];m.ao_texture=source[keys[2]]')
v=change(v,'func _bind(v,id:int,h:Node3D)->bool:\n var rows:=_candidate(v,h)\n if rows.is_empty():return false','''func _r280_body_ready(v,id:int)->bool:
 var architecture=v.r82_native_architecture
 return architecture.r280_ready(v) and architecture.bound.has(id) and architecture.bound[id].any(func(r):return r.r198_texture_keys.has("r280_stone_normal"))
func _bind(v,id:int,h:Node3D)->bool:
 var rows:=_candidate(v,h)
 return _assign(v,id,rows,_r280_body_ready(v,id))
func _assign(v,id:int,rows:Array,original:bool)->bool:
 if rows.is_empty():return false''')
v=change(v,'var m:=_material(v,row)\n  if m==null:return false\n  row["mat"]=m','var m:=_material(v,row,original)\n  if m==null:return false\n  row["mat"]=m\n  row["r280_original"]=original')
v=change(v,' if bound.size()>=MAX_ACTIVE or not _maps(v):return',''' # Existing live portal can follow its upgraded exact paid main body.
 # Copy receipt rows, restoring old active mats if atomic assignment fails.
 if _maps(v):
  for id:int in bound.keys():
   if held.has(id) or bound[id][0].get("r280_original",false) or not _r280_body_ready(v,id):continue
   var original_rows:Array=bound[id]
   var rows:Array=[]
   for row:Dictionary in original_rows:rows.append(row.duplicate())
   if not _assign(v,id,rows,true):
    for old:Dictionary in original_rows:old.node.set_surface_override_material(old.slot,old.mat)
    held[id]="R280 exact portal upgrade held; prior materials restored"
   return
 if bound.size()>=MAX_ACTIVE or not _maps(v):return''')
v=change(v,'var band:String=row.band;var source=v.r82_native_architecture.textures','var band:String=row.band;var source=v.r82_native_architecture.textures\n    var keys:Array[String]=v.r82_native_architecture.r280_keys(band) if row.get("r280_original",false) else [band+"_diff",band+"_normal",band+"_arm"]')
v=change(v,'m.albedo_texture!=source[band+"_diff"] or m.normal_texture!=source[band+"_normal"] or m.roughness_texture!=source[band+"_arm"]','m.albedo_texture!=source[keys[0]] or m.normal_texture!=source[keys[1]] or m.roughness_texture!=source[keys[2]]')
v=change(v,'"actual_diffuse_sha256":v.r82_native_architecture._r107_pin(band,"diff").sha','"actual_diffuse_sha256":v.r82_native_architecture._r198_receipt_pin(keys[0],band,"diff").sha,"actual_normal_sha256":v.r82_native_architecture._r198_receipt_pin(keys[1],band,"normal").sha,"actual_arm_sha256":v.r82_native_architecture._r198_receipt_pin(keys[2],band,"arm").sha,"r280_original_aux":row.get("r280_original",false)')
manifest={}
patch=""
for p,old,new in [(a,s,t),(b,u,v)]:
 (out/"project"/p.name).write_text(new)
 patch+="".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile="a/"+p.name,tofile="b/"+p.name))
 manifest[p.name]={"base_sha256":hashlib.sha256(old.encode()).hexdigest(),"candidate_sha256":hashlib.sha256(new.encode()).hexdigest()}
(out/"r280.patch").write_text(patch)
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
