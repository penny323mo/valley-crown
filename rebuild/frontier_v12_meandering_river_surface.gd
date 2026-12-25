extends RefCounted
## Original physical channel geometry derived only from exact immutable layout.
## No actor, stock, fog source, model collision or picker writes.
const Surface=preload("res://frontier_v11_river_marches_surface.gdshader")
const River=preload("res://frontier_v12_meandering_river_match.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
const WATER_Y:=-.075
const CHUNK_LENGTH:=20.
var layout
var unit:=.85
var sight:Texture2D
var authority:ImageTexture
var image:Image
var trim_cells:Dictionary={}
var trim_edges:Array=[]
var corners:Array[Vector2]=[]
var shoreline_depth:Dictionary={}
var corner_use:Dictionary={}
var corner_depth:Dictionary={}
var mesh_rows:Array=[]
var failure:=""
func _supported()->bool:
	return layout!=null and layout.get_script()==(River.River2 if layout.player_count==2 else River.River46) and layout.mirror_layout_id==River.RIVER_MAP_IDS.get(layout.player_count,"") and layout.landscape_profile==River.RIVER_LANDSCAPE
func nearest(p:Vector2)->Vector2i:
	var y:float=p.y/unit/(sqrt(3.)*.5) if layout.hex else p.y/unit
	var x:float=p.x/unit-.5*y if layout.hex else p.x/unit
	var center:=Vector2i(roundi(x),roundi(y));var best:=center;var dist:=INF
	for c:Vector2i in layout.area(center,1):
		var d:float=layout.world_position(c,unit).distance_squared_to(p)
		if d<dist:dist=d;best=c
	return best
func _key(p:Vector2)->Vector2i:return Vector2i(roundi(p.x*100000.),roundi(p.y*100000.))
func _bed_y(depth:int)->float:
	return -.34 if depth==0 else -.58
func _center(c:Vector2i)->Vector2:return layout.world_position(c,unit)
func _chunk(c:Vector2i)->int:return floori(layout.longitudinal(c)/CHUNK_LENGTH)
func prepare(map,cell_size:float,texture:Texture2D)->bool:
	layout=map;unit=cell_size;sight=texture
	if not _supported() or sight==null or sight.get_width()!=layout.width or sight.get_height()!=layout.width or not is_equal_approx(unit,.85):failure="exact typed river/current sight production scale";return false
	if not Stone.ready():failure="existing licensed stone textures missing";return false
	corners.clear();trim_cells.clear();trim_edges.clear();shoreline_depth.clear();corner_use.clear();corner_depth.clear()
	if layout.hex:
		for i in 6:
			var th:=PI/6.+TAU*i/6.
			corners.append(Vector2(cos(th),sin(th))*unit/sqrt(3.))
	else:
		var h:=unit*.5
		corners=[Vector2(-h,-h),Vector2(h,-h),Vector2(h,h),Vector2(-h,h)]
	var dirs:Array=layout.HEX_DIRS if layout.hex else layout.SQUARE_DIRS
	var frontier:Array[Vector2i]=[]
	for c:Vector2i in layout.river_surface:
		if not (layout.river_blocked.has(c) or layout.bridge_cells.has(c)):failure="water footprint without physical authority";return false
		if dirs.any(func(q):return not layout.river_surface.has(c+q)):
			shoreline_depth[c]=0;frontier.append(c)
	var k:=0
	while k<frontier.size():
		var c:Vector2i=frontier[k];k+=1
		for q:Vector2i in dirs:
			var p:=c+q
			if layout.river_surface.has(p) and not shoreline_depth.has(p):
				shoreline_depth[p]=int(shoreline_depth[c])+1;frontier.append(p)
	if shoreline_depth.size()!=layout.river_surface.size():failure="river bank depth coverage";return false
	for c:Vector2i in layout.river_surface:
		var at:=_center(c);var y:=_bed_y(shoreline_depth[c])
		for corner:Vector2 in corners:
			var key:=_key(at+corner)
			corner_use[key]=int(corner_use.get(key,0))+1
			corner_depth[key]=float(corner_depth.get(key,0.))+y
	for c:Vector2i in layout.bridge_cells:
		if not layout.can_walk(c) or not layout.artery_cells.has(c):failure="deck not actual legal reserved route";return false
		var at:=_center(c)
		for i in corners.size():
			var a:Vector2=at+corners[i];var b:Vector2=at+corners[(i+1)%corners.size()]
			var middle:Vector2=(a+b)*.5;var outward:Vector2=(middle-at).normalized()
			var neighbour:=nearest(middle+outward*.06)
			if not layout.river_blocked.has(neighbour):continue
			trim_cells[neighbour]=true
			trim_edges.append({"cell":c,"neighbour":neighbour,"a":a,"b":b,"out":outward})
	image=Image.create_empty(layout.width,layout.width,false,Image.FORMAT_RGB8)
	image.fill(Color.BLACK)
	for c:Vector2i in layout.river_surface:
		image.set_pixelv(c+Vector2i.ONE*layout.radius,Color(1.,float(layout.bridge_cells.has(c)),float(trim_cells.has(c))))
	authority=ImageTexture.create_from_image(image)
	return authority!=null and not trim_edges.is_empty()
func _corner_y(p:Vector2,ground_height:Callable)->float:
	var key:=_key(p);var count:int=corner_use[key]
	if count<(3 if layout.hex else 4):return ground_height.call(p)
	return float(corner_depth[key])/float(count)
func _vertex(st:SurfaceTool,p:Vector2,h:float,color:Color,normal:Vector3=Vector3.UP):
	st.set_color(color);st.set_normal(normal);st.set_uv(p/2.4);st.add_vertex(Vector3(p.x,h,p.y))
func _mesh_tool(bucket:Dictionary,key:int)->SurfaceTool:
	if not bucket.has(key):
		var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);bucket[key]=st
	return bucket[key]
func _quad(st:SurfaceTool,a:Vector2,b:Vector2,c:Vector2,d:Vector2,ha:float,hb:float,hc:float,hd:float,tone:Color,normal:Vector3):
	_vertex(st,a,ha,tone,normal);_vertex(st,b,hb,tone,normal);_vertex(st,c,hc,tone,normal)
	_vertex(st,a,ha,tone,normal);_vertex(st,c,hc,tone,normal);_vertex(st,d,hd,tone,normal)
func _material(kind:int)->ShaderMaterial:
	var mat:=ShaderMaterial.new();mat.shader=Surface
	mat.set_shader_parameter("hex_layout",layout.hex);mat.set_shader_parameter("cell_size",unit);mat.set_shader_parameter("atlas_radius",float(layout.radius))
	mat.set_shader_parameter("surface_kind",kind);mat.set_shader_parameter("sight_cells",sight);mat.set_shader_parameter("river_authority",authority)
	mat.set_shader_parameter("bank_earth",load("res://art/civic/track_photo.jpg"))
	mat.set_shader_parameter("stone",load(Stone.COURT_DIFF));mat.set_shader_parameter("stone_arm",load(Stone.COURT_ARM));mat.set_shader_parameter("stone_normal",load(Stone.COURT_NORMAL))
	mat.set_shader_parameter("bridge_timber",load("res://art/strongholds/stone-keep-compound_planks.jpg"))
	return mat
func _commit(root:Node3D,name:String,st:SurfaceTool,mat:ShaderMaterial,kind:int,chunk:int)->void:
	if kind==0:st.generate_normals()
	st.index()
	var mesh:=st.commit();var node:=MeshInstance3D.new();node.name=name
	node.mesh=mesh;node.material_override=mat;node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(node)
	var arr:=mesh.surface_get_arrays(0)
	mesh_rows.append({"node":node,"kind":kind,"chunk":chunk,"triangles":arr[Mesh.ARRAY_INDEX].size()/3,"vertices":arr[Mesh.ARRAY_VERTEX].size()})
func mount(parent:Node3D,ground_height:Callable)->bool:
	if authority==null or not ground_height.is_valid():failure="unprepared channel geometry";return false
	var beds:Dictionary={};var waters:Dictionary={};var decks:Dictionary={}
	for c:Vector2i in layout.river_surface:
		var at:=_center(c);var group:=_chunk(c)
		var bed:=_mesh_tool(beds,group);var water:=_mesh_tool(waters,group)
		var y:=_bed_y(shoreline_depth[c])
		for i in corners.size():
			var a:Vector2=at+corners[i];var b:Vector2=at+corners[(i+1)%corners.size()]
			var ah:=_corner_y(a,ground_height);var bh:=_corner_y(b,ground_height)
			# All fan triangles are entirely inside the actual nearest-cell
			# polygon. The surface plane is occluded naturally by sloped bank.
			for v in [[at,y],[b,bh],[a,ah]]:
				var damp:float=clampf((-float(v[1])+.06)/.55,0.,1.)
				_vertex(bed,v[0],v[1],Color(damp,1.,1.))
				_vertex(water,v[0],WATER_Y,Color.WHITE)
			if layout.bridge_cells.has(c):
				var deck:=_mesh_tool(decks,group)
				_vertex(deck,at,0.,Color.WHITE);_vertex(deck,b,0.,Color.WHITE);_vertex(deck,a,0.,Color.WHITE)
	for edge:Dictionary in trim_edges:
		var group:=_chunk(edge.cell);var deck:=_mesh_tool(decks,group)
		var a:Vector2=edge.a;var b:Vector2=edge.b;var outward:Vector2=edge.out
		# Low authentic stone curb and fascia strictly on blocked water side,
		# not on any true deck route cell. World projection proof samples all.
		var ao:=a+outward*.025;var bo:=b+outward*.025
		var ai:=a+outward*.20;var bi:=b+outward*.20
		# Trim starts/ends inset within this actual polygon neighbour,
		# so corner bevels cannot trespass onto an adjacent dry legal cell.
		var along:Vector2=(b-a).normalized()
		ao+=along*.13;ai+=along*.13;bo-=along*.13;bi-=along*.13
		if ao.distance_to(bo)<.05:continue
		var side:=Vector3(outward.x,0.,outward.y)
		_quad(deck,ao,bo,bi,ai,.32,.32,.32,.32,Color(.90,.90,.90,.5),Vector3.UP)
		_quad(deck,ai,bi,bi,ai,-.34,-.34,.32,.32,Color(.72,.72,.72,.5),side)
		_quad(deck,bo,ao,ao,bo,-.03,-.03,.32,.32,Color(.83,.83,.83,.5),-side)
	var root:=Node3D.new();root.name="RiverMarchesPhysicalSurface";parent.add_child(root)
	var bm:=_material(0);var wm:=_material(1);var dm:=_material(2)
	for k in beds:_commit(root,"RiverBank_"+str(k),beds[k],bm,0,k)
	for k in waters:_commit(root,"RiverWater_"+str(k),waters[k],wm,1,k)
	for k in decks:_commit(root,"RiverDeck_"+str(k),decks[k],dm,2,k)
	return not mesh_rows.is_empty()
