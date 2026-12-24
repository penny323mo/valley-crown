extends RefCounted
## Original military role facade fitted to the complete licensed barn body.
## Actual slate texture + matched normal from existing Vinish castle kit.
## Thin architectural entry trim / heraldic cloth, not another building.
const SLATE="res://art/strongholds/castle-keep-lod_slate.jpg"
const SLATE_NORMAL="res://art/strongholds/castle-keep-lod_slate_normal.jpg"
const ASHLAR="res://art/settlement/barracks_ashlar.jpg"
static var textures:Dictionary={}
static var slate_material:StandardMaterial3D
static var stone_material:StandardMaterial3D
static func mip(path:String,normal:bool=false)->ImageTexture:
	if textures.has(path):return textures[path]
	var src:=load(path) as Texture2D
	if src==null:return null
	var raw:=src.get_image()
	if raw==null:return null
	var image:=raw.duplicate() as Image
	if image.is_compressed() and image.decompress()!=OK:return null
	image.clear_mipmaps()
	if image.generate_mipmaps(normal)!=OK:return null
	var tex:=ImageTexture.create_from_image(image)
	textures[path]=tex
	return tex
static func slate(src:StandardMaterial3D)->StandardMaterial3D:
	if slate_material!=null:return slate_material
	var photo:=mip(SLATE)
	var normal:=mip(SLATE_NORMAL,true)
	if photo==null or normal==null:return null
	slate_material=src.duplicate() as StandardMaterial3D
	slate_material.albedo_color=Color.WHITE;slate_material.albedo_texture=photo
	slate_material.normal_enabled=true;slate_material.normal_texture=normal
	slate_material.normal_scale=.8;slate_material.roughness=.93
	slate_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return slate_material
static func stone()->StandardMaterial3D:
	if stone_material!=null:return stone_material
	var photo:=mip(ASHLAR)
	if photo==null:return null
	stone_material=StandardMaterial3D.new();stone_material.albedo_texture=photo
	stone_material.roughness=.94;stone_material.metallic_specular=.10
	stone_material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return stone_material
static func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,paint:Color,normal:Vector3,uv_scale:float=.85):
	for p in [a,b,c]:
		st.set_color(paint);st.set_normal(normal)
		st.set_uv(Vector2(p.x+p.z,p.y)*uv_scale)
		st.add_vertex(p)
static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,paint:Color,n:Vector3):
	# Godot front triangle winding is clockwise.
	tri(st,a,b,c,paint,n);tri(st,a,c,d,paint,n)
static func block(st:SurfaceTool,at:Vector3,sz:Vector3):
	var half:=sz*.5
	for face in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=face[0];var u:Vector3=face[1]*half;var v:Vector3=face[2]*half
		var p:=at+n*half
		quad(st,p-u-v,p-u+v,p+u+v,p+u-v,Color.WHITE,n)
static func entry(parent:Node3D)->bool:
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mat:=stone();if mat==null:return false
	# World-measured shallow stone arch: full door face centered on z+.98;
	# all additions are inside existing 4.70 x 2.50 envelope.
	for side in [-1.,1.]:
		block(st,Vector3(side*.52,.29,1.04),Vector3(.15,.56,.14))
		block(st,Vector3(side*.52,.07,1.05),Vector3(.22,.14,.19))
		block(st,Vector3(side*.52,.56,1.05),Vector3(.21,.10,.19))
	var spring:=Vector3(0,.61,1.075)
	const R:=.45
	const THICK:=.14
	for i in 11:
		var a:=PI*float(i)/11.;var b:=PI*float(i+1)/11.
		var u:=Vector3(cos(a),sin(a),0);var v:=Vector3(cos(b),sin(b),0)
		var p:=spring+u*R;var q:=spring+v*R
		var r:=spring+v*(R+THICK);var t:=spring+u*(R+THICK)
		# Front, inner reveal, curved upper joint. Stone actually wraps entry.
		quad(st,p,q,r,t,Color.WHITE,Vector3.BACK)
		quad(st,q,p,p-Vector3.BACK*.085,q-Vector3.BACK*.085,Color.WHITE,-((u+v).normalized()))
		quad(st,t,r,r-Vector3.BACK*.085,t-Vector3.BACK*.085,Color.WHITE,(u+v).normalized())
	st.set_material(mat);st.index()
	var mesh:=MeshInstance3D.new();mesh.name="ActualBarracksStonePortal";mesh.mesh=st.commit();parent.add_child(mesh)
	return true
static func heraldry(parent:Node3D,team:int)->bool:
	# Original heraldic cloth adapted from project training hall and signal
	# cote; thin physical pennant on the real visible stone gable, not a
	# fake HUD icon. Existing owner palette and no hidden state.
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tone:=Color("#4b899e") if team==0 else Color("#ac6848")
	var n:=Vector3.RIGHT
	var p:=Vector3(2.185,1.78,-.29);var q:=Vector3(2.185,1.78,.29)
	var r:=Vector3(2.185,1.30,.22);var t:=Vector3(2.185,1.30,-.22);var tip:=Vector3(2.185,1.15,0)
	quad(st,p,t,r,q,tone,n);tri(st,t,tip,r,tone,n)
	var ink:=Color("#e4d8b2")
	# Shield emblem in the cloth, a flat dyed heraldic mark.
	var x:=2.19;var a:=Vector3(x,1.66,-.145);var b:=Vector3(x,1.66,.145);var c:=Vector3(x,1.48,.11);var d:=Vector3(x,1.48,-.11);var e:=Vector3(x,1.40,0)
	quad(st,a,d,c,b,ink,n);tri(st,d,e,c,ink,n)
	var mat:=StandardMaterial3D.new();mat.vertex_color_use_as_albedo=true;mat.cull_mode=BaseMaterial3D.CULL_DISABLED;mat.roughness=.94
	st.set_material(mat);st.index()
	var cloth:=MeshInstance3D.new();cloth.name="ActualBarracksGableHeraldry";cloth.mesh=st.commit();parent.add_child(cloth)
	return true
static func mount(holder:Node3D,team:int)->bool:
	# Parent holder is uniform1.65. The attached trim is specified in world
	# metres, so its local wrapper inverses that one uniform scale.
	var addon:=Node3D.new();addon.name="BarracksRoleArchitecture";addon.scale=Vector3.ONE/1.65
	holder.add_child(addon)
	return entry(addon) and heraldry(addon,team)
