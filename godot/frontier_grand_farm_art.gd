extends RefCounted
const ActualWheat=preload("res://frontier_realm_drilled_wheat.gd")
const EstateSoil=preload("res://frontier_estate_soil.gdshader")
## Original authored actual three-dimensional crop bed, not a berry proxy.
func material(color:Color)->StandardMaterial3D:
	var m:=StandardMaterial3D.new();m.albedo_color=color;m.roughness=.86;return m
func build(parent:Node3D,at:Vector3,full_rows:bool=false,estate:bool=false,estate_map=null,estate_cells:Array=[],realm_photographed:bool=false)->Node3D:
	if estate and (estate_map==null or estate_cells.is_empty()):return null
	var holder:=Node3D.new();holder.name="GrandCultivatedFarm";holder.position=at;parent.add_child(holder)
	if estate:estate_headland(holder,estate_map,estate_cells,.021,realm_photographed)
	if estate and realm_photographed and ActualWheat.attach(holder):return holder
	var soil:=PlaneMesh.new();soil.size=Vector2(3.90,2.90) if estate else Vector2(2.60,1.90)
	var base:=MeshInstance3D.new();base.mesh=soil;base.position.y=.045
	var m:=material(Color("#79613c"))
	var texture_path="res://art/landscape/forest.jpg"
	if ResourceLoader.exists(texture_path):m.albedo_texture=load(texture_path);m.uv1_scale=Vector3(2.8,2.0,1.0)
	base.material_override=m;holder.add_child(base)
	if full_rows or estate:
		stronghold_rows(holder,estate);return holder
	var stalk:=SurfaceTool.new();stalk.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng:=RandomNumberGenerator.new();rng.seed=6431
	for row:int in 5:
		for i:int in 17:
			var x:float=-1.17+float(i)*.146+rng.randf_range(-.019,.019);var z:float=-.77+float(row)*.385+rng.randf_range(-.03,.03)
			var h:float=rng.randf_range(.19,.31);var b:=Vector3(x,.055,z);var peak:=b+Vector3(.018,h,0)
			var tint:=Color("#a9a462").lerp(Color("#d8b66f"),rng.randf())
			for v:Vector3 in [b+Vector3(-.008,0,0),b+Vector3(.008,0,0),peak,b+Vector3(0,0,-.008),peak,b+Vector3(0,0,.008)]:
				stalk.set_color(tint);stalk.add_vertex(v)
			var ear:=peak+Vector3(0,.039,0)
			for j:int in 4:
				var a:=TAU*float(j)/4.;var c:=TAU*float(j+1)/4.;var q:=peak+Vector3(cos(a)*.025,-.025,sin(a)*.025);var r:=peak+Vector3(cos(c)*.025,-.025,sin(c)*.025)
				for v:Vector3 in [q,r,ear]:
					stalk.set_color(tint.lightened(.10));stalk.add_vertex(v)
	stalk.generate_normals();var crops:=MeshInstance3D.new();crops.mesh=stalk.commit()
	var cm:=material(Color.WHITE);cm.vertex_color_use_as_albedo=true;cm.cull_mode=BaseMaterial3D.CULL_DISABLED;crops.material_override=cm;holder.add_child(crops)
	return holder

# Dense actual rooted plants within original 2.60x1.90 bed. A single
# canopy mesh and a single physical furrow mesh, no new collision/stock.
func stronghold_rows(holder:Node3D,estate:bool=false):
	var ridges:=SurfaceTool.new();ridges.begin(Mesh.PRIMITIVE_TRIANGLES)
	var row_count:=7 if estate else 5
	var row_start:=-1.20 if estate else -.74
	var row_step:=.40 if estate else .37
	var estate_rows:=[-1.22,-.82,-.42,-.015,.40,.83,1.22]
	var half_x:=1.88 if estate else 1.24
	for row:int in row_count:
		var z:float=estate_rows[row] if estate else row_start+float(row)*row_step
		var a:=Vector3(-half_x,.062,z-.10);var b:=Vector3(half_x,.062,z-.10)
		var c:=Vector3(half_x,.062,z+.10);var d:=Vector3(-half_x,.062,z+.10)
		for pt in [a,b,c,a,c,d]:
			ridges.set_normal(Vector3.UP);ridges.add_vertex(pt)
	var bed:=MeshInstance3D.new();bed.name="CultivatedRows";bed.mesh=ridges.commit()
	var earth:=material(Color("#665234") if estate else Color("#8f7447"));earth.cull_mode=BaseMaterial3D.CULL_DISABLED
	bed.material_override=earth;holder.add_child(bed)
	var crop:=SurfaceTool.new();crop.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng:=RandomNumberGenerator.new();rng.seed=6431
	var plant_count:=24 if estate else 16
	var stem_count:=2 if estate else 3
	for row:int in row_count:
		for i:int in plant_count:
			var x:float=(-1.77+float(i)*.154) if estate else (-1.15+float(i)*.153)
			var z:float=estate_rows[row] if estate else row_start+float(row)*row_step
			for stem:int in stem_count:
				var lateral:float=(float(stem)-.5)*.070 if estate else float(stem-1)*.046
				var at:=Vector3(x+lateral+rng.randf_range(-.012,.012),.063,z+rng.randf_range(-.040 if estate else -.058,.040 if estate else .058))
				var high:float=rng.randf_range(.40,.59)
				var tip:=at+Vector3(rng.randf_range(-.022,.022),high,rng.randf_range(-.015,.015))
				var leaf_color:=Color("#7d8b42").lerp(Color("#bdab52"),rng.randf_range(.15,.8))
				var wheat:=Color("#d9bf67").lerp(Color("#b38a39"),rng.randf_range(.0,.47))
				if estate:
					var maturity:=clampf(.52+.27*sin(float(row)*1.57+.35)+.13*cos(float(i)*.73),.12,.94)
					wheat=Color("#929c60").lerp(Color("#c6ac66"),maturity).lerp(wheat,.10)
					leaf_color=Color("#71804a").lerp(Color("#a39a5a"),maturity*.74)
				for off:Vector3 in [Vector3(.024,0,0),Vector3(0,0,.018 if estate else .024)]:
					for pt in [at-off,at+off,tip]:
						crop.set_color(leaf_color);crop.add_vertex(pt)
					var mid:=at.lerp(tip,.45);var leaf:=mid+off*2.8+Vector3.UP*.13
					for pt in [mid-off*.40,leaf,mid+off*.40]:
						crop.set_color(leaf_color.lightened(.06));crop.add_vertex(pt)
				var ear_bottom:=tip-Vector3.UP*.055;var ear_top:=tip+Vector3.UP*.095
				for j:int in 4:
					var a:=TAU*float(j)/4.;var b:=TAU*float(j+1)/4.
					var ear_radius:=.029 if estate else .033
					var v:=tip+Vector3(cos(a)*ear_radius,0,sin(a)*ear_radius)
					var w:=tip+Vector3(cos(b)*ear_radius,0,sin(b)*ear_radius)
					for pt in [ear_bottom,v,w,v,ear_top,w]:
						crop.set_color(wheat);crop.add_vertex(pt)
	crop.generate_normals()
	var plant:=MeshInstance3D.new();plant.name="MatureWheatRows";plant.mesh=crop.commit()
	var mat:=material(Color.WHITE);mat.vertex_color_use_as_albedo=true;mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	plant.material_override=mat;holder.add_child(plant)

# Outer cultivated headland makes ALL physically occupied farm cells
# visibly unavailable. True cells only, not an extra collision proxy.
static func estate_headland(parent:Node3D,map,cells:Array,height:float,photographed:bool=false)->MeshInstance3D:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var unit:=.85
	var radius:=unit/sqrt(3.) if map.hex else unit/sqrt(2.)
	var sides:=6 if map.hex else 4
	var phase:=PI/6. if map.hex else PI/4.
	for cell:Vector2i in cells:
		var world:Vector2=map.world_position(cell,unit)
		var at:=Vector3(world.x,height,world.y)
		for i in sides:
			var a:=phase+TAU*float(i)/sides;var b:=phase+TAU*float(i+1)/sides
			var u:=Vector3(cos(a),0,sin(a))*radius*.997
			var v:=Vector3(cos(b),0,sin(b))*radius*.997
			# Actual previous plaza FRONT_FACING winding proof.
			for pt in [at,at+u,at+v]:
				st.set_normal(Vector3.UP);st.set_uv(Vector2(pt.x,pt.z)*.7);st.add_vertex(parent.to_local(pt))
	var node:=MeshInstance3D.new();node.name="EstateHeadland";node.mesh=st.commit()
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat:=ShaderMaterial.new();mat.shader=EstateSoil
	var center:=Vector2.ZERO
	for c:Vector2i in cells:center+=map.world_position(c,unit)
	center/=float(cells.size())
	mat.set_shader_parameter("field_center",center)
	mat.set_shader_parameter("axial_hex",map.hex)
	mat.set_shader_parameter("photographed",photographed)
	var earth_path:="res://art/civic/civic_earth.png"
	if ResourceLoader.exists(earth_path):
		mat.set_shader_parameter("earth_albedo",load(earth_path))
		mat.set_shader_parameter("use_earth",true)
	node.material_override=mat;parent.add_child(node)
	return node
