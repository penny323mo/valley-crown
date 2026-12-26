extends RefCounted
## Isolated action-driven CPU camera, supported ordinary Timber4 only.
## Opening focus/size still supplied by actual qualified native opening
## frame solver. Subsequent commands use exact original CPU algorithms.
const CELL:=.85
const OFFSET_Y:=37.
var sim
var camera:Camera3D
var viewport:SubViewport
var focus:=Vector3.ZERO
var match_camera_offset:=Vector3.ZERO
func open(parent:Node,model,logical:Vector2i,initial_focus:Vector3,initial_size:float)->bool:
 if viewport!=null or model==null or model.get_script().resource_path!="res://frontier_v17_civic_crossroads_timber_match.gd" or model.players.size()!=4 or model.map.radius!=128 or model.map.hex or not model.valley_compact_hall_combat_enabled():return false
 if logical.x<=0 or logical.y<=0 or not initial_focus.is_finite() or initial_size<12. or initial_size>145.:return false
 sim=model
 var home:Dictionary=sim.players[0]
 var approach:Vector2=sim.map.world_position(home.entry-home.keep,CELL)
 if not approach.is_finite() or approach.length_squared()<.000001:return false
 var forward:=Vector3(approach.x,0.,approach.y).normalized()
 var heading:=forward.rotated(Vector3.UP,PI/4.)
 match_camera_offset=heading*OFFSET_Y+Vector3.UP*OFFSET_Y
 viewport=SubViewport.new()
 viewport.disable_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED;viewport.size=logical
 parent.add_child(viewport)
 camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=initial_size;camera.far=360.
 viewport.add_child(camera);camera.make_current()
 focus=initial_focus;pan(Vector3.ZERO)
 return true
# Camera3D::project_ray_origin uses Viewport::get_camera_coords and
# get_camera_rect_size, not its visible logical rect. Match actual physical
# render target + logical override, original native stretch arithmetic.
# Godot 4.6.3 MIT source: scene/main/viewport.cpp lines3374-3382,
# camera_3d.cpp lines388-410; no tolerance or handcrafted ray adjustment.
func bind_actual_viewport_geometry(physical:Vector2i,logical:Vector2i,canvas:Transform2D)->bool:
 if not is_instance_valid(viewport) or physical.x<=0 or physical.y<=0 or logical.x<=0 or logical.y<=0:return false
 viewport.size=physical
 viewport.size_2d_override=logical
 viewport.size_2d_override_stretch=true
 viewport.global_canvas_transform=canvas
 return viewport.get_visible_rect().size==Vector2(logical)
func ground_on_screen(screen:Vector2)->Vector3:
 var origin:=Vector3(focus.x,0.,focus.z)
 var center:=camera.unproject_position(origin)
 var x_axis:=camera.unproject_position(origin+Vector3.RIGHT)-center
 var z_axis:=camera.unproject_position(origin+Vector3.BACK)-center
 var det:=x_axis.cross(z_axis)
 if absf(det)<.00001:return origin
 var delta:=screen-center
 return origin+Vector3(delta.cross(z_axis)/det,0.,x_axis.cross(delta)/det)
func pan(delta:Vector3):
 focus+=delta
 var bound:float=sim.map.radius*CELL
 focus.x=clampf(focus.x,-bound,bound)
 focus.z=clampf(focus.z,-bound,bound)
 camera.position=focus+match_camera_offset
 camera.look_at(focus)
func apply(d:Vector2,zoom:float)->bool:
 if not d.is_finite() or not is_finite(zoom):return false
 var rect:Rect2=viewport.get_visible_rect();var size:Vector2=rect.size
 if absf(d.x)>size.x or absf(d.y)>size.y or zoom<.5 or zoom>2.:return false
 camera.size=clampf(camera.size*zoom,12.,145.)
 var center:=rect.get_center()
 pan(ground_on_screen(center+d)-ground_on_screen(center))
 return true
func facts()->Dictionary:
 return {"pose":camera.global_transform,"size":camera.size,"focus":focus,"offset":match_camera_offset,"physical_viewport_rect":viewport.get_visible_rect()}
func close():
 if is_instance_valid(viewport):viewport.queue_free()
 viewport=null;camera=null;sim=null
