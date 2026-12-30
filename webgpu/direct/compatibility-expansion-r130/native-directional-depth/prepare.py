from pathlib import Path
import hashlib,json,math
P=Path('/workspace/scratch/539b1a9434de')
B=P/'vc-r127-four-native-quality-hud-private-source'
O=Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
def verify(p,sha):
 assert p.is_file() and not p.is_symlink()
 b=p.read_bytes();assert H(b)==sha,(p,H(b),sha);return b
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
pins={'source-receipt.json':'4ec1e3072085f18060c3d509aa07512f0fd3fa4c058e6d82cac61a7a36f20f86','actual-import-receipt.json':'b1b5caaafb45bfe142d856a50a436042042673ad7b97f351fa452ceb877cd8df','actual-source-files.json':'6197fd80f7c28873be4b67ebfde45b20d52d4973a0f242b29a6ad9c6e719aa6f','actual-hud-native-receipt.json':'b555a33c837c05c60e7403c03b2e85ecf277d2d78010a63e1ea834a003d87493','actual-import-files.json':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b'}
rs={k:json.loads(verify(B/k,v)) for k,v in pins.items()}
src=rs['actual-source-files.json'];imp=rs['actual-import-files.json'];im=rs['actual-import-receipt.json']
assert len(src)==2405 and len(imp)==788 and im['actual_import_exit']==0 and im['source_receipt_sha256']==pins['source-receipt.json']
guard=['frontier_team_view.gd','project.godot','frontier_r78_native_detailed_keep.gd','frontier_r82_native_environment.gd','frontier_r70_native_battle_hud_layout.gd','frontier_r83_startup_transition_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r86_tactical_camera.gd','frontier_v14_civic_product_ground.gdshader','frontier_v14_civic_product_district_ground.gdshader','frontier_r101c_broken_cartway.gdshader','frontier_r83_native_worker_detail.gd']
for k in guard:verify(B/'project'/k,src[k])
n='frontier_r51_spacing_view.gd';b=verify(B/'project'/n,src[n]);assert H(b)=='0aa836a2443feac5b48b09aadcd24939e13af78b02965950e76f4a9fd241c9b5'
s=b.decode()
anchor='const R89Court=preload("res://frontier_r89_native_courtyard.gd")'
quality='''# R130 private native light rig. Change only the existing physical
# directional sun/environment after exact fresh native battle mount.
# No light, caster, contact geometry, postprocess or terrain shader added.
const R130_LIGHTING_PROFILE="vc-r130-native-directional-depth/1"
var r130_sun:DirectionalLight3D
var r130_environment:WorldEnvironment
var r130_light_prior:Dictionary={}
var r130_light_model:int=0
var r130_light_reason:="not_attempted"
func _r130_reset_lighting():
	r130_sun=null;r130_environment=null;r130_light_prior.clear();r130_light_model=0;r130_light_reason="not_attempted"
func _r130_sample_lighting(sun:DirectionalLight3D,holder:WorldEnvironment)->Dictionary:
	if not is_instance_valid(sun) or not is_instance_valid(holder) or holder.environment==null:return {}
	var env:Environment=holder.environment
	var euler:Vector3=sun.rotation_degrees
	return {"ambient_source":int(env.ambient_light_source),"ambient_color":[env.ambient_light_color.r,env.ambient_light_color.g,env.ambient_light_color.b],"ambient_energy":env.ambient_light_energy,"sun_rotation_degrees":[euler.x,euler.y,euler.z],"sun_color":[sun.light_color.r,sun.light_color.g,sun.light_color.b],"sun_energy":sun.light_energy,"actual_shadow_enabled":sun.shadow_enabled,"shadow_mode":int(sun.directional_shadow_mode),"shadow_max_distance":sun.directional_shadow_max_distance,"shadow_split_1":sun.directional_shadow_split_1,"shadow_blend_splits":sun.directional_shadow_blend_splits,"shadow_fade_start":sun.directional_shadow_fade_start,"shadow_bias":sun.shadow_bias,"shadow_normal_bias":sun.shadow_normal_bias,"shadow_blur":sun.shadow_blur,"shadow_opacity":sun.shadow_opacity,"light_cull_mask":sun.light_cull_mask}
func _r130_apply_lighting()->void:
	if not SpacingScope.active_view(self) or staff_overview or not is_instance_valid(world) or not is_instance_valid(camera):r130_light_reason="scope_held";return
	var lights:Array[DirectionalLight3D]=[]
	var envs:Array[WorldEnvironment]=[]
	for child:Node in world.get_children():
		if child is DirectionalLight3D:lights.append(child as DirectionalLight3D)
		elif child is WorldEnvironment:envs.append(child as WorldEnvironment)
	if lights.size()!=1 or envs.size()!=1:r130_light_reason="actual_single_original_light_environment_unavailable";return
	var sun:DirectionalLight3D=lights[0]
	var holder:WorldEnvironment=envs[0]
	var env:Environment=holder.environment
	if env==null or env.ambient_light_source!=Environment.AMBIENT_SOURCE_COLOR or not env.ambient_light_color.is_equal_approx(Color("#bcb8a6")) or not is_equal_approx(env.ambient_light_energy,.64) or not sun.rotation_degrees.is_equal_approx(Vector3(-55.,-33.,0.)) or not sun.light_color.is_equal_approx(Color.WHITE) or not is_equal_approx(sun.light_energy,1.03) or not sun.shadow_enabled or sun.directional_shadow_mode!=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS or not is_equal_approx(sun.directional_shadow_max_distance,100.):
		r130_light_reason="exact_original_native_light_held";return
	# Camera looking 45 degrees down; near opening ground depth 43–62 m.
	# The old sun projects behind the castle. Same single real light now
	# comes across the visible scene for legible lateral cast shadows.
	r130_light_prior=_r130_sample_lighting(sun,holder)
	var old_mask:int=sun.light_cull_mask
	env.ambient_light_color=Color("#b8c1c6")
	env.ambient_light_energy=.49
	sun.rotation_degrees=Vector3(-47.,40.,0.)
	sun.light_color=Color("#ffe5c9")
	sun.light_energy=1.15
	# Two real shadow cascades instead of the prior four. Keep the original
	# 100m range/fade/blend/cull mask so far-zoom range doesn't regress.
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.36
	# Modest bias reduction for contact. Never increase a pre-existing
	# lower bias, and keep the original shadow opacity and filtering.
	sun.shadow_bias=minf(sun.shadow_bias,.07)
	sun.shadow_normal_bias=minf(sun.shadow_normal_bias,1.25)
	if sun.light_cull_mask!=old_mask:r130_light_reason="actual_cull_mask_changed";return
	r130_sun=sun;r130_environment=holder;r130_light_model=sim.get_instance_id();r130_light_reason=""
func _r130_current_lighting_receipt()->Dictionary:
	var known:bool=SpacingScope.active_view(self) and sim.get_instance_id()==r130_light_model and is_instance_valid(r130_sun) and is_instance_valid(r130_environment) and r130_sun.get_parent()==world and r130_environment.get_parent()==world
	var actual:Dictionary=_r130_sample_lighting(r130_sun,r130_environment) if known else {}
	var active:bool=known and not actual.is_empty() and r130_sun.shadow_enabled and r130_sun.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) and r130_sun.light_color.is_equal_approx(Color("#ffe5c9")) and is_equal_approx(r130_sun.light_energy,1.15) and r130_environment.environment.ambient_light_color.is_equal_approx(Color("#b8c1c6")) and is_equal_approx(r130_environment.environment.ambient_light_energy,.49) and r130_sun.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and is_equal_approx(r130_sun.directional_shadow_split_1,.36) and is_equal_approx(r130_sun.directional_shadow_max_distance,float(r130_light_prior.get("shadow_max_distance",-1.))) and r130_sun.light_cull_mask==int(r130_light_prior.get("light_cull_mask",-1))
	var screen_shadow:Array=[]
	if active and is_instance_valid(camera):
		var ray:Vector3=-r130_sun.global_transform.basis.z.normalized()
		if ray.y<-.001:
			var offset:=ray/(-ray.y);offset.y=0.
			var center:Vector3=focus
			var shadow_delta:Vector2=camera.unproject_position(center+offset)-camera.unproject_position(center)
			screen_shadow=[shadow_delta.x,shadow_delta.y]
	return {"schema":R130_LIGHTING_PROFILE,"actual_current_light_properties_bound":active,"actual_live_light":actual,"actual_prior_light":r130_light_prior.duplicate(true),"actual_model_instance":str(r130_light_model) if known else null,"actual_ground_shadow_projection_per_world_height_logical_px":screen_shadow,"actual_projection_only_not_raster":true,"reason":r130_light_reason,"added_light_count":0,"changed_native_visibility_or_caster_set":false,"actual_raster_verified":false,"physical_phone_verified":false}
'''
s=one(s,anchor,quality+'\n'+anchor)
s=one(s,'func _show_lab_menu():\n\t# Reset only the explicit automatic quality candidate','func _show_lab_menu():\n\t_r130_reset_lighting()\n\t# Reset only the explicit automatic quality candidate')
s=one(s,'\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\t_r126_apply_default_render_quality()','\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\t_r130_apply_lighting()\n\t_r126_apply_default_render_quality()')
s=one(s,'\t\tresult["r126_native_render_quality"]=_r126_current_quality_receipt()','\t\tresult["r126_native_render_quality"]=_r126_current_quality_receipt()\n\t\tresult["r130_native_lighting"]=_r130_current_lighting_receipt()')
# Verify native source indentation remains all tabs, no new spaces like R126.
assert not any(line.startswith(' ') and line.strip() for line in s.splitlines())
o=O/'overlay-final';assert not o.exists();o.mkdir()
(o/n).write_text(s)
expected=src|{n:H((o/n).read_bytes())};(o/'expected-source-files.json').write_bytes(encode(expected))
# Genuine prior camera source receipt; projection math only, not raster attribution.
bp=P/'vc-r125-native-only-browser-proof/receipt.json';br=json.loads(bp.read_bytes());q=br['pre_capture_q']['readback']['native']['view'];basis=q['basis'];w,h=q['logical_rect'][2:];scale=h/q['orthographic_size'];pos=q['position'];focus=q['focus']
def dot(a,b):return sum(x*y for x,y in zip(a,b))
depth=dot([x-y for x,y in zip(focus,pos)],[-x for x in basis[2]])
def calc(pitch,yaw):
 p,y=map(math.radians,[pitch,yaw]);ray=[-math.sin(y)*math.cos(p),math.sin(p),-math.cos(y)*math.cos(p)]
 offset=[ray[0]/-ray[1],0,ray[2]/-ray[1]]
 return {'pitch':pitch,'yaw':yaw,'direction_ray':ray,'ground_offset_per_m_height':offset,'ground_shadow_screen_delta_logical_px':[dot(offset,basis[0])*scale,-dot(offset,basis[1])*scale]}
receipt={'schema':'vc-r130-native-directional-depth-source-overlay/1','actual_base_receipt_pins':pins,'actual_guard_source_hashes':{k:src[k] for k in guard},'expected_source_files_sha256':H((o/'expected-source-files.json').read_bytes()),'expected_import_files_sha256':pins['actual-import-files.json'],'changed_source':{n:{'before':H(b),'after':H((o/n).read_bytes())}},'actual_R125_camera_source_receipt_sha256':H(bp.read_bytes()),'actual_R125_camera':q,'actual_R125_camera_focus_depth':depth,'actual_R125_ground_depth_range':[depth-q['orthographic_size']/2,depth+q['orthographic_size']/2],'expected_ground_shadow_projection_math_before':calc(-55,-33),'expected_ground_shadow_projection_math_after':calc(-47,40),'actual_base_source_default_lighting':'single directional key; ambient .64, old sun energy1.03 rotation(-55,-33,0); default 4 cascades max100 official documented','actual_source_quality_candidate':'single physical directional key warm1.15/cool ambient .49, two cascades split.36 same max100, reduced bias; no new caster or light, shader untouched','source_only':True,'actual_runtime':False,'actual_import':False,'actual_export':False,'actual_browser':False,'actual_raster':False,'actual_performance_measured':False,'public':False,'official_docs':['https://docs.godotengine.org/en/4.6/classes/class_directionallight3d.html','https://docs.godotengine.org/en/4.6/classes/class_light3d.html']}
(o/'source-overlay-receipt.json').write_bytes(encode(receipt))
print(H((o/'source-overlay-receipt.json').read_bytes()))
