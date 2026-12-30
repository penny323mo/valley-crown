from pathlib import Path
import hashlib,json,difflib
base=Path("vc-r284-integrated-private-source/project")
out=Path("vc-r289-six-terrain-parity-prep")
def change(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
a=base/"frontier_r142_six_ground_atlas.gd"
old=a.read_text();s=old
s=change(s,'const SOURCE="res://candidate-layout-balanced-r102.json"','''const SOURCE="res://candidate-layout-balanced-r102.json"
const R289_SOURCE="res://candidate-layout-balanced-r218.json"
var source_manifest_sha:=""
var source_layout_id:=""
var mask_error:=""
# Separate 2× physical world road coverage, at .425m/texel. Canonical
# 337² axial legal mask and 337² macro atlas remain unchanged.
const R289_ROAD_SUBDIVISION:=2
var r289_road_image:Image
var r289_road_atlas:ImageTexture
var r289_road_width:=0''')
s=change(s,'mask_valid=false;home_radii.clear()\n\tif layout.get_script()!=ParallelMap or not layout.candidate_ready or layout.mirror_layout_id!=ParallelMap.CANDIDATE_ID or layout.width!=337 or not layout.hex or not is_equal_approx(unit,.85):return\n\tif FileAccess.get_sha256(SOURCE)!=ParallelMap.MANIFEST_SHA:return\n\tvar raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(SOURCE))\n\tif not raw is Dictionary or raw.schema!=ParallelMap.CANDIDATE_ID:return','''mask_valid=false;home_radii.clear();source_manifest_sha="";source_layout_id="";mask_error=""
	if layout.get_script()!=ParallelMap or not layout.candidate_ready or layout.width!=337 or not layout.hex or not is_equal_approx(unit,.85):
		mask_error="exact live native six geometry mismatch";return
	var alternate:bool=layout.mirror_layout_id==ParallelMap.R218_ID and ParallelMap.r218_variant_requested()
	if layout.mirror_layout_id!=ParallelMap.CANDIDATE_ID and not alternate:
		mask_error="exact six layout identity not admitted";return
	var path:String=R289_SOURCE if alternate else SOURCE
	var expected:String=ParallelMap.R218_MANIFEST_SHA if alternate else ParallelMap.MANIFEST_SHA
	if FileAccess.get_sha256(path)!=expected:
		mask_error="exact selected six manifest digest mismatch";return
	var raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not raw is Dictionary or raw.schema!=layout.mirror_layout_id:
		mask_error="exact selected six manifest schema mismatch";return
	source_manifest_sha=expected;source_layout_id=layout.mirror_layout_id''')
s=change(s,'if layout.neutral_stock_rows.size()!=49:return\n\tfor row:Dictionary in layout.neutral_stock_rows:\n\t\tif not _admit_mask(row.center,int(row.radius),centers):return','''if layout.neutral_stock_rows.size()!=49 or raw.neutral_stocks.size()!=49:return
	for i:int in 49:
		var row:Dictionary=layout.neutral_stock_rows[i]
		var authored:Dictionary=raw.neutral_stocks[i]
		if row.center!=Vector2i(int(authored.cell[0]),int(authored.cell[1])) or row.kind!=int(authored.kind) or row.amount!=int(authored.amount) or row.flag!=int(authored.flag) or row.radius!=int(authored.radius):return
		if not _admit_mask(row.center,int(row.radius),centers):return''')
s+='''

func build(map_layout,scale_unit:float)->bool:
	r289_road_image=null;r289_road_atlas=null;r289_road_width=0
	# Exact alternate R218 (native or private R272 Web); legacy six remains
	# byte-identical in raster resolution and its original shader profile.
	if map_layout.get_script()==ParallelMap and map_layout.mirror_layout_id==ParallelMap.R218_ID and ParallelMap.r218_variant_requested() and map_layout.width==337 and map_layout.hex:
		r289_road_width=map_layout.width*R289_ROAD_SUBDIVISION
		r289_road_image=Image.create(r289_road_width,r289_road_width,false,Image.FORMAT_RG8)
		if r289_road_image==null:return false
		r289_road_image.fill(Color.BLACK)
	if not super.build(map_layout,scale_unit):
		r289_road_image=null;r289_road_width=0;return false
	if r289_road_image!=null:
		r289_road_atlas=ImageTexture.create_from_image(r289_road_image)
		if r289_road_atlas==null or r289_road_atlas.get_size()!=Vector2(r289_road_width,r289_road_width):
			# Exact 2K source photography remains available via original
			# coverage if the optional finer atlas allocation fails.
			r289_road_atlas=null;r289_road_width=0
		r289_road_image=null
	return true

func raster_segment(a:Vector2,b:Vector2,primary:bool):
	super.raster_segment(a,b,primary)
	if r289_road_image==null:return
	var half:float=1.50 if primary else .80
	var origin:float=float(layout.radius)+.5
	var lo:=Vector2i(floori(((minf(a.x,b.x)-half)/unit+origin)*2.-.5),floori(((minf(a.y,b.y)-half)/unit+origin)*2.-.5))
	var hi:=Vector2i(ceili(((maxf(a.x,b.x)+half)/unit+origin)*2.-.5),ceili(((maxf(a.y,b.y)+half)/unit+origin)*2.-.5))
	var segment:Vector2=b-a
	for y:int in range(maxi(0,lo.y),mini(r289_road_width-1,hi.y)+1):
		for x:int in range(maxi(0,lo.x),mini(r289_road_width-1,hi.x)+1):
			# Physical world-space mask, not axial cell lookup UV. The shader
			# uses this identical centre mapping plus exact nearest axial gate.
			var p:Vector2=((Vector2(x,y)+Vector2.ONE*.5)/2.-Vector2.ONE*origin)*unit
			var c:Vector2i=cell_at(p)
			if not can_walk(c) or (primary and not layout.artery_cells.has(c)):continue
			var along:float=clampf((p-a).dot(segment)/maxf(.0001,segment.length_squared()),0.,1.)
			var distance:float=p.distance_to(a+segment*along)
			if distance>=half:continue
			var coverage:float=1.-smoothstep(half*.31,half,distance)
			var prior_pixel:Color=r289_road_image.get_pixel(x,y)
			if primary:prior_pixel.r=maxf(prior_pixel.r,coverage)
			else:prior_pixel.g=maxf(prior_pixel.g,coverage)
			r289_road_image.set_pixel(x,y,prior_pixel)
'''
shader=base/"frontier_r142_six_ground.gdshader"; shaderold=shader.read_text(); t=shaderold
t=change(t,'uniform bool r98_natural_landscape = false;', '''uniform bool r98_natural_landscape = false;
// Exact R218 private six material parity; no change to legacy R102.
// Only current-visible legal terrain may sample finer physical route art.
uniform bool r289_six_photo_parity=false;
uniform sampler2D r289_road_coverage : filter_linear, repeat_disable;''')
t=change(t,'vec4 design=texture(civic_atlas,world_uv);\n\tfloat meadow=clamp(design.b,0.,1.);','''vec4 design=texture(civic_atlas,world_uv);
	if(r289_six_photo_parity && sight_at(p)>=.75 && !staff_overview)design.rg=texture(r289_road_coverage,world_uv).rg;
	float meadow=clamp(design.b,0.,1.);''')
# Correct native 4P photo mip parity, same world UV on corresponding diffuse/normal.
t=change(t,'photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32*1.65,surface_dy*.32*1.65).rgb);','''float footprint=r289_six_photo_parity?1.18:1.65;
		photo=palette_photo(textureGrad(meadow_photo,p*.32,surface_dx*.32*footprint,surface_dy*.32*footprint).rgb);''')
t=change(t,'if(r130_photo_filter)grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41*1.65,r130_dy*.41*1.65).rgb);','''if(r130_photo_filter){
		float footprint=r289_six_photo_parity?1.18:1.65;
		grit=palette_photo(textureGrad(track_photo,rp*.41+vec2(.29,.71),r130_dx*.41*footprint,r130_dy*.41*footprint).rgb);
	}''')
t=change(t,'vec4 route=texture(civic_atlas,uv);\n\t\t\t\t\t\tfloat main=route.r*step(.75,legal);','''vec4 route=texture(civic_atlas,uv);
						if(r289_six_photo_parity)route.rg=texture(r289_road_coverage,uv).rg;
						float main=route.r*step(.75,legal);''')
t=change(t,'vec2 ndx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y)*.27;\n\t\t\t\t\t\tvec2 ndy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y)*.27;\n\t\t\t\t\t\tfloat road_footprint=r98_natural_landscape?1.65:1.;\n\t\t\t\t\t\tsource_n=textureGrad(r82_track_normal,rp*.27+vec2(.29,.71),ndx*road_footprint,ndy*road_footprint).rgb*2.-1.;','''// Pair actual path normal with its real grass_path_2 photo
						// scale and phase on this non-mature axial route (.41).
						float route_scale=r289_six_photo_parity?.41:.27;
						vec2 ndx=vec2(.9063*surface_dx.x-.4226*surface_dx.y,.4226*surface_dx.x+.9063*surface_dx.y)*route_scale;
						vec2 ndy=vec2(.9063*surface_dy.x-.4226*surface_dy.y,.4226*surface_dy.x+.9063*surface_dy.y)*route_scale;
						float road_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;
						source_n=textureGrad(r82_track_normal,rp*route_scale+vec2(.29,.71),ndx*road_footprint,ndy*road_footprint).rgb*2.-1.;''')
t=change(t,'float leaf_footprint=r98_natural_landscape?1.65:1.;','float leaf_footprint=r98_natural_landscape?(r289_six_photo_parity?1.18:1.65):1.;')
# Sparser regular grid look: feather edges with actual source photoluminance only inside legal support.
t=change(t,'float irregular=clamp((grit_lum-.506)*1.8+.82,.62,1.);','''float irregular=clamp((grit_lum-.506)*1.8+.82,.62,1.);
	// Fine photographic verge modulation only on already admitted physical
	// road coverage, never expands beyond canonical nearest axial legal cells.
	if(r289_six_photo_parity && r130_photo_filter){
		float photo_edge=clamp((grit_lum-.506)*.24,-.060,.060);
		main=clamp(main+photo_edge*main*(1.-main)*3.,0.,1.);
		minor=clamp(minor+photo_edge*minor*(1.-minor)*3.,0.,1.);
		lane=smoothstep(.10,.63,main);
		edge=smoothstep(.08,.35,main)*(1.-smoothstep(.42,.66,main));
		wheel=(1.-smoothstep(.115,.24,abs(main-.58)))*lane;
		median=smoothstep(.79,.98,main)*.41;
	}''')
m=base/"frontier_r142_six_materials.gd";mold=m.read_text();u=mold
u=change(u,'const SHADER_SHA="574ac23e34ca4a5799110ae652bdd2725b914ca2f2d607a83fc31b2e489f4018"','const SHADER_SHA="'+hashlib.sha256(t.encode()).hexdigest()+'"')
u=change(u,'reason="authored axial static mask / primary paths unavailable";return false','reason="authored axial static mask / primary paths unavailable: "+str(art.mask_error);return false')
u=change(u,'material.set_shader_parameter("civic_atlas",art.atlas);material.set_shader_parameter("civic_legal",art.legal_mask)','''material.set_shader_parameter("civic_atlas",art.atlas);material.set_shader_parameter("civic_legal",art.legal_mask)
	var r289:bool=art.source_layout_id==art.ParallelMap.R218_ID and art.r289_road_atlas!=null and art.r289_road_width==674
	if r289:material.set_shader_parameter("r289_road_coverage",art.r289_road_atlas)
	material.set_shader_parameter("r289_six_photo_parity",r289)
	if r289 and material.get_shader_parameter("r289_road_coverage")!=art.r289_road_atlas:reason="exact 674 physical road mask binding mismatch";return false''')
# Use explicit actual readback for receipt; preserve old fields, record only new true state.
u=change(u,'return {"schema":"vc-r142-six-native-2k-ground/1"', '''var r289:bool=live and current.get_shader_parameter("r289_six_photo_parity") and current.get_shader_parameter("r289_road_coverage")==atlas.r289_road_atlas and atlas.r289_road_width==674
	return {"r289_actual_photo_parity":r289,"r289_actual_source_manifest_sha256":atlas.source_manifest_sha if live else "","r289_actual_layout_identity":atlas.source_layout_id if live else "","r289_actual_road_mask_dimensions":[674,674] if r289 else [],"r289_actual_diffuse_and_normal_width":[2048,2048] if r289 else [],"r289_world_photo_scales":[.32,.41] if r289 else [],"r289_original_roughness_map_bound":false,"schema":"vc-r142-six-native-2k-ground/1"''')
changes=[(a,old,s),(shader,shaderold,t),(m,mold,u)];manifest={};patch=""
for p,old,new in changes:
 (out/"project"/p.name).write_text(new)
 patch+="".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile="a/"+p.name,tofile="b/"+p.name))
 manifest[p.name]={"base_sha256":hashlib.sha256(old.encode()).hexdigest(),"candidate_sha256":hashlib.sha256(new.encode()).hexdigest()}
(out/"r289.patch").write_text(patch)
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
