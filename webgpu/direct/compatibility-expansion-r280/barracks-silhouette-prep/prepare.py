from pathlib import Path
import hashlib,json,difflib
base=Path("vc-r276-integrated-private-source/project")
out=Path("vc-r280b-barracks-silhouette-prep")
p=base/"frontier_compact_production_architecture.gd"
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
edit('const Refinement=preload("res://frontier_compact_production_refinement.gd")','const Refinement=preload("res://frontier_compact_production_refinement.gd")\nconst RoleArt=preload("res://frontier_production_hall_role_art.gd")')
edit('static var pier_mesh:Mesh','static var pier_mesh:Mesh\nstatic var r280b_barn:Mesh\nstatic var r280b_source:Mesh')
edit('static func material(src:StandardMaterial3D', '''# R280b: static single-source six-surface height profile. Native ground
# coordinates and donor x/z are byte-identical; only the original upper
# gable and roof are lifted together above the door/trim. No new merged
# geometry, no dynamic rebuilding, no animation or query edits.
static func r280b_requested()->bool:
	return "--r280b-native-barracks-silhouette-private" in OS.get_cmdline_user_args()

static func r280b_barn_profile(source:Mesh)->Mesh:
	if r280b_barn!=null:return r280b_barn if r280b_source==source else null
	if source==null or source.get_surface_count()!=6:return null
	var expected:Dictionary={"Stone":592,"Stone_Trim":408,"Door_Wood":202,"Tile_Red":62,"Iron":560,"Window_Dark":352}
	var seen:Dictionary={};var changed:Dictionary={}
	var result:=ArrayMesh.new()
	for slot:int in source.get_surface_count():
		var mat:=source.surface_get_material(slot) as StandardMaterial3D
		if mat==null or not expected.has(mat.resource_name) or seen.has(mat.resource_name):return null
		var role:String=mat.resource_name
		var a:Array=source.surface_get_arrays(slot)
		var pp:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var nn:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		var ii:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		if pp.is_empty() or nn.size()!=pp.size() or ii.size()!=int(expected[role])*3:return null
		var tangents:PackedFloat32Array=a[Mesh.ARRAY_TANGENT] if a[Mesh.ARRAY_TANGENT]!=null else PackedFloat32Array()
		if not tangents.is_empty() and tangents.size()!=pp.size()*4:return null
		var count:=0
		for i:int in pp.size():
			var p:Vector3=pp[i]
			if p.y<=3.95:continue
			# Same smooth analytic transform on stone and roof preserves their
			# shared seam, avoiding a floating roof or detached gable.
			var u:float=clampf((p.y-3.95)/5.65,0.,1.)
			var delta:float=2.0*u*u*(3.-2.*u)
			var jac:float=1.+2.0*6.*u*(1.-u)/5.65
			p.y+=delta;pp[i]=p
			var n:Vector3=nn[i];n.y/=jac;nn[i]=n.normalized()
			if not tangents.is_empty():
				var j:int=i*4
				var tangent:=Vector3(tangents[j],tangents[j+1]*jac,tangents[j+2])
				tangent=(tangent-nn[i]*tangent.dot(nn[i])).normalized()
				tangents[j]=tangent.x;tangents[j+1]=tangent.y;tangents[j+2]=tangent.z
			count+=1
		if count>0 and role not in ["Stone","Tile_Red"]:return null
		changed[role]=count;seen[role]=true
		a[Mesh.ARRAY_VERTEX]=pp;a[Mesh.ARRAY_NORMAL]=nn
		if not tangents.is_empty():a[Mesh.ARRAY_TANGENT]=tangents
		result.add_surface_from_arrays(source.surface_get_primitive_type(slot),a)
		result.surface_set_material(slot,mat)
	if seen.size()!=6 or int(changed["Stone"])<4 or int(changed["Tile_Red"])<4 or tri_count(result)!=2176:return null
	var old_box:AABB=source.get_aabb();var new_box:AABB=result.get_aabb()
	if not Vector2(old_box.position.x,old_box.position.z).is_equal_approx(Vector2(new_box.position.x,new_box.position.z)) or not Vector2(old_box.size.x,old_box.size.z).is_equal_approx(Vector2(new_box.size.x,new_box.size.z)) or new_box.size.y<old_box.size.y+1.9:return null
	r280b_barn=result;r280b_source=source
	return result

# Existing authored escutcheon pennant, fitted to the actual gate pier
# front, facing the road instead of hidden on the main roof's gable.
static func r280b_pier_sign(holder:Node3D,team:int,side:float)->bool:
	var wrap:=Node3D.new();wrap.name="R280bGatePierPennantLeft" if side<0. else "R280bGatePierPennantRight"
	wrap.scale=Vector3(.30,.64,.36);wrap.rotation.y=-PI/2.
	wrap.position=Vector3(side*.655,0.,.88-2.185*.30)
	holder.add_child(wrap)
	return RoleArt.heraldry(wrap,team)

static func material(src:StandardMaterial3D''')
edit('var key:Array=[kind,map.hex,turn,str(relative),refined,holder.scale]','var key:Array=[kind,map.hex,turn,str(relative),refined,holder.scale,holder.get_meta("r280b_barracks_silhouette",false)]')
edit('var body_mesh:Mesh=source if kind=="barracks" else (Refinement.stable(source) if refined else stable_roof(source))','''var r280b:bool=kind=="barracks" and refined and r280b_requested()
	var body_mesh:Mesh=source if kind=="barracks" else (Refinement.stable(source) if refined else stable_roof(source))
	if r280b:
		var profile:Mesh=r280b_barn_profile(source)
		if profile==null:r280b=false
		else:body_mesh=profile''')
edit('var basis:=Basis.from_scale(Vector3(.32,.80,.26)/b.size)\n\t\t\t\tpier.transform=Transform3D(basis,Vector3(side*.655,.01,.74)-basis*anchor)','''var basis:=Basis.from_scale(Vector3(.32,1.18 if r280b else .80,.26)/b.size)
				pier.transform=Transform3D(basis,Vector3(side*.655,.01,.74)-basis*anchor)
				if r280b and not r280b_pier_sign(holder,team,side):holder.free();failure="exact paid pier pennant unavailable";return null''')
edit('var cells:Array=g.site_footprint(kind,site.pos,site.get("legacy_pad",false))\n\tif not strict_footprint','''if r280b:holder.set_meta("r280b_barracks_silhouette",true)
	var cells:Array=g.site_footprint(kind,site.pos,site.get("legacy_pad",false))
	if not strict_footprint''')
# Safe fallback when new art does not fit. Restore original body/pier pose and remove signs on complete held geometry before proving original.
edit('if not strict_footprint(holder,g.map,cells,site.pos,kind,turn,refined):holder.free();return null','''if not strict_footprint(holder,g.map,cells,site.pos,kind,turn,refined):
		if not r280b:holder.free();return null
		# Never substitute an out-of-footprint building or fail paid completion.
		var plain:=materialize(source,"AuthenticStoneDrillHall",kind,team,false,refined,roof_detail,facade)
		if plain==null:holder.free();return null
		holder.remove_child(mesh);mesh.free();holder.add_child(plain)
		plain.transform=normalized(source,.145,Vector3.ZERO)
		for side:float in [-1.,1.]:
			var sign_node:Node=holder.get_node_or_null("R280bGatePierPennantLeft" if side<0. else "R280bGatePierPennantRight")
			if sign_node!=null:holder.remove_child(sign_node);sign_node.free()
			var pier:MeshInstance3D=holder.get_node("AuthenticGuardPortalPierLeft" if side<0. else "AuthenticGuardPortalPierRight")
			var box:AABB=pier_mesh.get_aabb();var anchor:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
			var basis:=Basis.from_scale(Vector3(.32,.80,.26)/box.size)
			pier.transform=Transform3D(basis,Vector3(side*.655,.01,.74)-basis*anchor)
		holder.remove_meta("r280b_barracks_silhouette")
		failure=""
		if not strict_footprint(holder,g.map,cells,site.pos,kind,turn,refined):holder.free();return null''')
old=p.read_text();(out/"project"/p.name).write_text(s)
(out/"r280b.patch").write_text("".join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile="a/"+p.name,tofile="b/"+p.name)))
(out/"manifest.json").write_text(json.dumps({p.name:{"base_sha256":hashlib.sha256(old.encode()).hexdigest(),"candidate_sha256":hashlib.sha256(s.encode()).hexdigest()}},indent=2))
