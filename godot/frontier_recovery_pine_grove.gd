extends RefCounted
## Private stock grove, genuine existing photo-derived needles/bark from
## the project licensed CC0 landscape pack. No model/sight changes.
const PinePhotoDetail=preload("res://frontier_r93_pine_photo_detail.gd")
const Flora=preload("res://frontier_flora.gd")
static var flora
static var variants:Dictionary={}
static var green_finish:StandardMaterial3D
static var front_needles:Array[ArrayMesh]=[]
static func setup()->bool:
	if flora!=null:return true
	flora=Flora.new()
	if not flora.load_assets():return false
	green_finish=flora.needle.duplicate() as StandardMaterial3D
	var high:=PinePhotoDetail.tinted()
	if high!=null:green_finish.albedo_texture=high
	else:
		var img:Image=flora.needle.albedo_texture.get_image().duplicate() as Image
		if img.is_compressed():img.decompress()
		img.clear_mipmaps()
		# Keep the genuine photo detail/alpha; restore natural muted pine hue,
		# not the earlier saturated yellow-green. Correct light orientation
		# separately; bounded texture-multiplied leaf fill only.
		for y in img.get_height():
			for x in img.get_width():
				var c:=img.get_pixel(x,y)
				if c.a>.02:img.set_pixel(x,y,Color(clampf(.12+c.r*.84,0,1),clampf(.19+c.g*.96,0,1),clampf(.10+c.b*.75,0,1),c.a))
		img.generate_mipmaps()
		green_finish.albedo_texture=ImageTexture.create_from_image(img)
	green_finish.albedo_color=Color.WHITE
	green_finish.alpha_scissor_threshold=.19
	green_finish.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	green_finish.emission_enabled=true
	green_finish.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
	green_finish.emission_texture=green_finish.albedo_texture
	green_finish.emission=Color(.72,.82,.62)
	# The verified R332 texture already restores minified needle color.
	# Foliage must respond to directional light, not glow from a legacy fill.
	# If authentication fails preserve the exact old nonqualified fallback.
	green_finish.emission_energy_multiplier=0.0 if PinePhotoDetail.actual_alpha_aware(green_finish.albedo_texture) else .18
	for original:ArrayMesh in flora.trees:
		var a:Array=original.surface_get_arrays(1)
		var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		# Existing Flora.card uses mathematical CCW cross normal. Godot's
		# CW front face is opposite; double-sided card lighting otherwise
		# inverts visible horizontal leaves. Reverse copied normals only.
		for i in normals.size():normals[i]=-normals[i]
		a[Mesh.ARRAY_NORMAL]=normals
		var fixed:=ArrayMesh.new()
		fixed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		front_needles.append(fixed)
	return true

static func make(variant:int,at:Vector3)->MeshInstance3D:
	if not setup():return null
	var key:=posmod(variant,4)
	if not variants.has(key):
		var out:=ArrayMesh.new()
		var trunk:=SurfaceTool.new();trunk.begin(Mesh.PRIMITIVE_TRIANGLES);trunk.set_material(flora.bark)
		var needle:=SurfaceTool.new();needle.begin(Mesh.PRIMITIVE_TRIANGLES);needle.set_material(green_finish)
		# Exact prior five root positions, sizes, rotations and transforms.
		# Independent material-only variant: no new actor obstruction.
		var locations:=[Vector2(-.68,-.26),Vector2(.09,-.72),Vector2(.68,-.11),Vector2(.38,.61),Vector2(-.53,.55)]
		var sizes:=[1.50,1.68,1.28,1.20,1.43]
		for i in 5:
			var p:Vector2=locations[i].rotated(key*.31)
			var index:=posmod(i+key,4)
			var tr:=Transform3D(Basis(Vector3.UP,i*2.39996+key*.7)*Basis.from_scale(Vector3(1.10,sizes[i],1.10)),Vector3(p.x,0,p.y))
			trunk.append_from(flora.trees[index],0,tr)
			needle.append_from(front_needles[index],0,tr)
		trunk.index();trunk.commit(out)
		needle.index();needle.commit(out)
		variants[key]=out
	var n:=MeshInstance3D.new()
	n.name="PhotographedPineGrove";n.mesh=variants[key];n.position=at
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

# Private landscape composition: preserve old mesh byte-for-byte, share
# actual existing licensed materials and four variants, no new ground cells.
static var mature_meshes:Dictionary={}
static var mature_fit:Dictionary={}
static func make_mature(variant:int,at:Vector3,amount:float=1.0)->MeshInstance3D:
	if not setup():return null
	var key:=posmod(variant,4)
	var cache_key:="%d:%.2f"%[key,amount]
	if not mature_meshes.has(cache_key):
		var baseline:=make(key,Vector3.ZERO)
		if baseline==null:return null
		var previous_max:float=baseline.mesh.get_aabb().end.y
		baseline.free()
		var out:=ArrayMesh.new()
		var trunk:=SurfaceTool.new();trunk.begin(Mesh.PRIMITIVE_TRIANGLES);trunk.set_material(flora.bark)
		var needle:=SurfaceTool.new();needle.begin(Mesh.PRIMITIVE_TRIANGLES);needle.set_material(green_finish)
		var roots:=[Vector2(-.10,.00),Vector2(-.86,-.48),Vector2(.82,-.54),Vector2(.72,.72),Vector2(-.70,.79),Vector2(.03,-1.10),Vector2(-.96,.10)]
		var heights:=[1.68,1.58,1.56,1.42,1.44,1.32,.94]
		var widths:=[1.02,.97,.92,.88,.90,.88,.72]
		for i in roots.size():
			var p:Vector2=roots[i].rotated(key*.31)*amount
			var index:=posmod(i+key,4)
			var original_height:float=maxf(flora.trees[index].get_aabb().end.y,.01)
			var y_scale:float=minf(heights[i],previous_max/original_height)
			var w:float=widths[i]*amount
			var tr:=Transform3D(Basis(Vector3.UP,i*2.39996+key*.7)*Basis.from_scale(Vector3(w,y_scale,w)),Vector3(p.x,0,p.y))
			trunk.append_from(flora.trees[index],0,tr)
			needle.append_from(front_needles[index],0,tr)
		trunk.index();trunk.commit(out);needle.index();needle.commit(out)
		if out.get_surface_count()!=2 or out.get_aabb().end.y>previous_max+.001:return null
		mature_meshes[cache_key]=out
	var n:=MeshInstance3D.new();n.name="PhotographedPineGrove";n.mesh=mature_meshes[cache_key];n.position=at
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

# Validate the actual physical stock mask using the same inverse map cell
# function as gameplay; cache by mesh and exact translated cell geometry.
# All mesh vertices and triangle midpoints/centroids are checked; no new
# obstruction, territory or placement info is written into the model.
static func fits_stock(view,center:Vector2i,mesh:ArrayMesh)->bool:
	if not view.sim.map.stock_mask.has(center):return false
	var mask:Array=view.sim.map.stock_mask[center]
	var local:Array=[]
	for p:Vector2i in mask:local.append(p-center)
	local.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
	var key:String="%d:%s:%s"%[mesh.get_instance_id(),str(view.sim.map.hex),str(local)]
	if mature_fit.has(key):return mature_fit[key]
	for i in mesh.get_surface_count():
		var arrays:Array=mesh.surface_get_arrays(i)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		var at:Vector3=view.where(center)
		for a:Vector3 in vertices:
			if not view.cell_at(at+a) in mask:mature_fit[key]=false;return false
		var length:int=indices.size() if not indices.is_empty() else vertices.size()
		for t in range(0,length,3):
			var a:Vector3=vertices[indices[t] if not indices.is_empty() else t]
			var b:Vector3=vertices[indices[t+1] if not indices.is_empty() else t+1]
			var c:Vector3=vertices[indices[t+2] if not indices.is_empty() else t+2]
			for sample:Vector3 in [(a+b)*.5,(a+c)*.5,(b+c)*.5,(a+b+c)/3.]:
				if not view.cell_at(at+sample) in mask:mature_fit[key]=false;return false
	mature_fit[key]=true
	return true
