extends "res://frontier_spacious_civic_atlas.gd"
## Authored R102 native axial geometry only. No mutable game, stock, fog,
## reservations or unit input. Existing physical world projection retained.
const ParallelMap=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const R402Gate=preload("res://frontier_r402_private_r102_gate.gd")
var r402_web_road_layout_id:int=0
const SOURCE="res://candidate-layout-balanced-r102.json"
const R289_SOURCE="res://candidate-layout-balanced-r218.json"
const LARGE_SOURCE="res://candidate-layout-large-six-research.json"
var source_manifest_sha:=""
var source_layout_id:=""
var mask_error:=""
# Separate 2× physical world road coverage, at .425m/texel. Canonical
# 337² axial legal mask and 337² macro atlas remain unchanged.
const R289_ROAD_SUBDIVISION:=2
var r289_road_image:Image
var r289_road_atlas:ImageTexture
var r289_road_width:=0
# R331: retain R/G original physical coverage. B is primary paired
# cart wear, A is minor single footpath, inside the same legal cells.
var r331_track_valid:=false
var r331_primary_writes:int=0
var r331_feeder_writes:int=0
const R331_HALF_TRACK_GAP:=.62
const R331_TRACK_CORE:=.16
const R331_TRACK_FADE:=.44
var mask_valid:=false
var home_radii:Array=[]
var primary_count:int=0
var feeder_count:int=0

func static_masks():
	mask_valid=false;home_radii.clear();source_manifest_sha="";source_layout_id="";mask_error=""
	var large:bool=native_large_road_profile(layout)
	if layout.get_script()!=ParallelMap or not layout.candidate_ready or (layout.width!=337 and not large) or not layout.hex or not is_equal_approx(unit,.85):
		mask_error="exact live native six geometry mismatch";return
	var alternate:bool=layout.mirror_layout_id==ParallelMap.R218_ID and ParallelMap.r218_variant_requested()
	if layout.mirror_layout_id!=ParallelMap.CANDIDATE_ID and not alternate and not large:
		mask_error="exact six layout identity not admitted";return
	var path:String=LARGE_SOURCE if large else (R289_SOURCE if alternate else SOURCE)
	var expected:String=ParallelMap.LARGE_MANIFEST_SHA if large else (ParallelMap.R218_MANIFEST_SHA if alternate else ParallelMap.MANIFEST_SHA)
	if FileAccess.get_sha256(path)!=expected:
		mask_error="exact selected six manifest digest mismatch";return
	var raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not raw is Dictionary or raw.schema!=layout.mirror_layout_id:
		mask_error="exact selected six manifest schema mismatch";return
	if large and (raw.get("map_size")!=389 or raw.get("radius")!=194 or raw.get("model_identity")!="vc_large_parallel_research_model_v1"):
		mask_error="exact private 389 manifest dimensions or model mismatch";return
	source_manifest_sha=expected;source_layout_id=layout.mirror_layout_id
	static_open.resize(layout.width*layout.width);static_open.fill(0)
	for i:int in static_open.size():static_open[i]=int(layout.static_solid[i]==0)
	var centers:Dictionary={}
	for seat:int in 6:
		var authored:Array=layout.seats[seat].resources
		if authored.size()!=raw.local_stocks.size():return
		var radii:Array=[]
		for role:int in authored.size():
			var row:Dictionary=raw.local_stocks[role]
			var center:Vector2i=layout.seats[seat].keep+layout.seat_local(Vector2i(int(row.cell[0]),int(row.cell[1])),seat)
			if authored[role].cell!=center or authored[role].kind!=int(row.kind) or authored[role].amount!=int(row.amount):return
			var radius:int=int(row.radius)
			if not _admit_mask(center,radius,centers):return
			radii.append(radius)
		home_radii.append(radii)
	if layout.neutral_stock_rows.size()!=49 or raw.neutral_stocks.size()!=49:return
	for i:int in 49:
		var row:Dictionary=layout.neutral_stock_rows[i]
		var authored:Dictionary=raw.neutral_stocks[i]
		if row.center!=Vector2i(int(authored.cell[0]),int(authored.cell[1])) or row.kind!=int(authored.kind) or row.amount!=int(authored.amount) or row.flag!=int(authored.flag) or row.radius!=int(authored.radius):return
		if not _admit_mask(row.center,int(row.radius),centers):return
	if centers.size()!=109 or layout.stock_mask.size()!=centers.size():return
	mask_valid=true

func _admit_mask(center:Vector2i,radius:int,centers:Dictionary)->bool:
	if centers.has(center) or radius not in [1,2] or not layout.stock_mask.has(center):return false
	var mask:Array=layout.area(center,radius)
	var original:Array=layout.stock_mask[center]
	if original.size()!=mask.size() or not mask.all(func(c):return original.has(c) and layout.distance(c)<layout.radius):return false
	for c:Vector2i in mask:static_open[layout.index(c)]=0
	centers[center]=true
	return true

func _home_tree(seat:int)->PackedInt32Array:
	var previous:=PackedInt32Array();previous.resize(static_open.size());previous.fill(-1)
	var entry:Vector2i=layout.seats[seat].entry
	if not can_walk(entry) or not layout.district_cells[seat].has(entry):return previous
	var index:int=layout.index(entry);var queue:=PackedInt32Array([index]);previous[index]=index
	var cursor:=0
	while cursor<queue.size():
		var old:int=queue[cursor];cursor+=1
		var p:Vector2i=layout.decode(old)
		for d:Vector2i in layout.HEX_DIRS:
			var q:Vector2i=p+layout.seat_local(d,seat)
			if not layout.district_cells[seat].has(q) or not can_walk(q):continue
			var at:int=layout.index(q)
			if previous[at]>=0:continue
			previous[at]=old;queue.append(at)
	return previous

func routes_build()->bool:
	primary_count=0;feeder_count=0
	if not mask_valid:return false
	for seat:int in 6:
		if layout.artery_paths[seat].size()!=3:return false
		for i:int in 3:
			var points:Array=layout.artery_paths[seat][i]
			if points.is_empty() or points[0]!=layout.seats[seat].entry or points[-1] not in layout.neutral:return false
			if not append_route(points,true,seat,"crown" if i==0 else "outer"):return false
			primary_count+=1
		# A physical local feeder may be omitted if no local walk route.
		# No rotated cross-row copying; one bounded home-only search/seat.
		var previous:=_home_tree(seat)
		var entry:Vector2i=layout.seats[seat].entry
		for role:int in layout.seats[seat].resources.size():
			var center:Vector2i=layout.seats[seat].resources[role].cell
			var radius:int=home_radii[seat][role]+1
			var best:Array=[]
			for q:Vector2i in layout.area(center,radius):
				if layout.distance(q-center)!=radius or not layout.district_cells[seat].has(q) or not can_walk(q):continue
				var found:Array=path(entry,q,previous)
				if found.size()>=2 and (best.is_empty() or found.size()<best.size()):best=found
			if best.is_empty():continue
			# Retain every original cell for minor routes, never smooth a
			# line across district boundaries or native resource masks.
			routes.append({"points":best.duplicate(),"smooth":best.duplicate(),"primary":false,"seat":seat,"role":"resource_feeder"})
			minor_segments+=best.size()-1;feeder_count+=1
	return primary_count==18


# R102 is already the exact canonical 3v3 native geometry. Its road
# raster may reuse the original R218 presentation, but never the R218
# manifest or Web admission. The rest of static_masks validates the
# real selected map's 109 exact resource masks.
# Private R402 fresh renderer only. The real router already holds the
# scene at tick zero with input and process stopped. Do not use the mere
# Web flag, matching width, or native R102 identity as admission.
# This authorizes only painting the existing static road atlas.
func authorize_r402_web_road(v)->bool:
	r402_web_road_layout_id=0
	if not R402Gate.enabled() or not is_instance_valid(v) or v.get_tree().current_scene!=v or not v.r402_web_model_admitted() or not v.r402_web_route_gate_valid(true):return false
	var router:Node=v.get_node_or_null("/root/R121NativeMatchRouter")
	if not is_instance_valid(router) or not router.pending or router.r272_pending_count!=6 or router.current_count!=4 or router.r402_fresh_model_proof(v).is_empty():return false
	var m=v.sim.map
	if m==null or m.get_script()!=ParallelMap or not m.candidate_ready or m.mirror_layout_id!=ParallelMap.CANDIDATE_ID or m.width!=337 or m.radius!=168 or not m.hex or FileAccess.get_sha256(SOURCE)!=ParallelMap.MANIFEST_SHA:return false
	r402_web_road_layout_id=m.get_instance_id()
	return true

func private_r402_road_profile(map_layout)->bool:
	return r402_web_road_layout_id!=0 and OS.has_feature("web") and R402Gate.exact_args(OS.get_cmdline_user_args()) and map_layout!=null and map_layout.get_instance_id()==r402_web_road_layout_id and map_layout.get_script()==ParallelMap and map_layout.candidate_ready and map_layout.mirror_layout_id==ParallelMap.CANDIDATE_ID and map_layout.width==337 and map_layout.radius==168 and map_layout.hex

func native_r102_road_profile(map_layout)->bool:
	return not OS.has_feature("web") and map_layout!=null and map_layout.get_script()==ParallelMap and map_layout.candidate_ready and map_layout.mirror_layout_id==ParallelMap.CANDIDATE_ID and map_layout.width==337 and map_layout.hex

# The separate 389 profile authenticates its own manifest only; neither
# old R102 nor R218 source checks are relaxed, and Web never enters here.
func native_large_road_profile(map_layout)->bool:
	return not OS.has_feature("web") and ParallelMap.large_native_requested() and map_layout!=null and map_layout.get_script()==ParallelMap and map_layout.candidate_ready and map_layout.mirror_layout_id==ParallelMap.LARGE_ID and map_layout.width==389 and map_layout.radius==194 and map_layout.hex
# On verified 389 restore, regenerate only the authenticated initial
# visual layout. Never reserve or release a cell on the actual live map.
# Depleted stock remains depleted in the game; its initial designated
# visual exclusion keeps authored cartways identical to their fresh art.
static func restored_large_geometry(g):
	if g==null or not g.large_identity() or not ParallelMap.large_save_native_requested():return null
	var initial:=ParallelMap.new()
	if not initial.setup(6,"stronghold","belt","plain",0,ParallelMap.LARGE_ID):return null
	return _checked_initial_ground(g,initial)

# Normal native R102 has its own exact identity and manifest. Only create
# a detached authored initial visual map; never reserve/fill the live map.
static func restored_r102_geometry(g):
	if OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty() or g==null or g.get_script()==null or g.get_script().resource_path!="res://frontier_v45_civic_parallel_fronts_match_candidate.gd" or g.open_identity!=g.PARALLEL_MODEL_ID or g.development_profile!=g.PARALLEL_MODEL_PROFILE or g.r218_identity() or g.large_identity() or not g.openlands_enabled() or g.players.size()!=6:return null
	if g.map==null or g.map.get_script()!=ParallelMap or not g.map.candidate_ready or g.map.mirror_layout_id!=ParallelMap.CANDIDATE_ID or g.map.width!=337 or g.map.radius!=168 or not g.map.hex or FileAccess.get_sha256(SOURCE)!=ParallelMap.MANIFEST_SHA:return null
	var initial:=ParallelMap.new()
	if not initial.setup(6,"stronghold","belt","plain",0,ParallelMap.CANDIDATE_ID):return null
	return _checked_initial_ground(g,initial)

# Shared immutable comparison. The pre-existing 389 restore checks below
# are exactly preserved, with identity-specific admission above.
static func _checked_initial_ground(g,initial):
	var live=g.map
	# Every immutable visual/placement geometry input must still be the
	# exact actual model's authored layout, not merely a matching width.
	if live.get_script()!=ParallelMap or live.mirror_layout_id!=initial.mirror_layout_id or live.width!=initial.width or live.radius!=initial.radius or live.hex!=initial.hex or live.profile_id!=initial.profile_id or live.resource_profile!=initial.resource_profile or live.landscape_profile!=initial.landscape_profile or live.resource_pattern!=initial.resource_pattern or live.static_solid!=initial.static_solid or live.seats!=initial.seats or live.neutral!=initial.neutral or live.neutral_stock_rows!=initial.neutral_stock_rows or live.district_cells!=initial.district_cells or live.artery_paths!=initial.artery_paths or live.artery_cells!=initial.artery_cells or live.civic_keep_cells!=initial.civic_keep_cells or live.crossroads_ridges!=initial.crossroads_ridges or live.highland_cells!=initial.highland_cells or live.home_muster_cells!=initial.home_muster_cells or live.opening_roster!=initial.opening_roster:return null
	var expected_cover:Dictionary={}
	var expected_reclaimed:Dictionary={}
	for center:Vector2i in live.stock_mask:
		if not initial.stock_mask.has(center) or live.stock_mask[center]!=initial.stock_mask[center]:return null
	for center:Vector2i in initial.stock_mask:
		var cells:Array=initial.stock_mask[center]
		if live.stock_mask.has(center):
			for c:Vector2i in cells:
				var i:int=initial.index(c)
				expected_cover[i]=int(expected_cover.get(i,0))+1
			continue
		# Only genuine exact initial depleted owned wood or authenticated
		# finite satellite field can explain a removed original mask.
		var found:=false
		for stock:Dictionary in g.stock:
			if stock.pos!=center or stock.left!=0 or stock.has("farm_site") or stock.has("woodlot_site"):continue
			var own_wood:bool=stock.source<0 and stock.owner>=0 and stock.kind==1
			var satellite:bool=g.satellite_fields.has(stock.id) and g.satellite_fields[stock.id].center==center and stock.source==g.satellite_fields[stock.id].proposed_outer_flag
			if own_wood or satellite:found=true;break
		if not found:return null
		for c:Vector2i in cells:
			if initial.static_solid[initial.index(c)]!=0:return null
			expected_reclaimed[c]=true
	if live.stock_cover!=expected_cover or live.reclaimed!=expected_reclaimed or live.solid.size()!=initial.static_solid.size():return null
	for i:int in live.solid.size():
		if live.solid[i]!=(1 if initial.static_solid[i]!=0 or expected_cover.has(i) else 0):return null
	return initial

func exact_road_profile(map_layout)->bool:
	if native_large_road_profile(map_layout):return true
	if map_layout==null or map_layout.get_script()!=ParallelMap or not map_layout.candidate_ready or map_layout.width!=337 or not map_layout.hex:return false
	return native_r102_road_profile(map_layout) or private_r402_road_profile(map_layout) or (map_layout.mirror_layout_id==ParallelMap.R218_ID and ParallelMap.r218_variant_requested())

func build(map_layout,scale_unit:float)->bool:
	r289_road_image=null;r289_road_atlas=null;r289_road_width=0
	r331_track_valid=false;r331_primary_writes=0;r331_feeder_writes=0
	# Exact native R102, already admitted private R402 art, and existing
	# alternate R218. No new route, image source, or legal mask.
	if exact_road_profile(map_layout):
		r289_road_width=map_layout.width*R289_ROAD_SUBDIVISION
		r289_road_image=Image.create(r289_road_width,r289_road_width,false,Image.FORMAT_RGBA8)
		if r289_road_image==null:
			r289_road_width=0
			# Optional new R102 atlas allocation must not forfeit its
			# original native 2K material or coarse legal road fallback.
			if not native_r102_road_profile(map_layout) and not private_r402_road_profile(map_layout):return false
		else:r289_road_image.fill(Color(0.,0.,0.,0.))
	if not super.build(map_layout,scale_unit):
		r289_road_image=null;r289_road_width=0;return false
	if r289_road_image!=null:
		r289_road_atlas=ImageTexture.create_from_image(r289_road_image)
		if r289_road_atlas==null or r289_road_atlas.get_size()!=Vector2(r289_road_width,r289_road_width):
			# Exact 2K source photography remains available via original
			# coverage if the optional finer atlas allocation fails.
			r289_road_atlas=null;r289_road_width=0
		else:
			r331_track_valid=r331_primary_writes>0 and r331_feeder_writes>0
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
			if primary:
				prior_pixel.r=maxf(prior_pixel.r,coverage)
				# Two physical cart tracks .62m either side of the lane
				# axis, zero central wear. Feather inside old road bed.
				# Do not create curved rings around segment endcaps.
				var projected:float=(p-a).dot(segment)/maxf(.0001,segment.length_squared())
				if projected>=0. and projected<=1.:
					var rut:float=(1.-smoothstep(R331_TRACK_CORE,R331_TRACK_FADE,absf(distance-R331_HALF_TRACK_GAP)))*coverage
					if rut>0.:
						prior_pixel.b=maxf(prior_pixel.b,rut);r331_primary_writes+=1
			else:
				prior_pixel.g=maxf(prior_pixel.g,coverage)
				# Local resource trails remain single grassy footpaths,
				# not two wide lanes or an additional paved asset.
				var foot:float=(1.-smoothstep(.13,.53,distance))*coverage
				if foot>0.:
					prior_pixel.a=maxf(prior_pixel.a,foot);r331_feeder_writes+=1
			r289_road_image.set_pixel(x,y,prior_pixel)
