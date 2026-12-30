extends RefCounted
## Private new Three presentation-only crop of actual Timber shader design.
## Not installed. Never export a full design atlas or source hidden terrrain.
## Only current visible human cells in exact actual camera-ground crop.
const SCHEMA:="vc-current-terrain-art/1"
const MAX_SIDE:=112
const SOURCE_SHA:="f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b"
# Explicit exact typed source dimensions; the 6P layout is hexagonal,
# not a square approximation. Existing 4P private profile stays unchanged.
static func exact_map_scope(v,count:int)->bool:
 if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim==null or count not in [2,4,6]:return false
 var g=v.sim
 if g.get_script().resource_path!="res://frontier_v17_civic_crossroads_timber_match.gd" or g.map==null or g.map.get_script().resource_path!="res://frontier_v15_civic_crossroads_geometry.gd":return false
 var radius:int={2:98,4:128,6:168}[count]
 return g.players.size()==count and g.map.player_count==count and g.map.radius==radius and g.map.width==2*radius+1 and g.map.hex==(count==6) and g.map.mirror_layout_id=="v15_civic_crossroads_%dp_geometry_v1"%count and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.map.resource_pattern==0 and g.map.landscape_profile=="plain" and is_equal_approx(v.CELL,.85)
static func _hex_axis(w:Vector3,cell_m:float)->Vector2:
 # Exact native where()/cell_at() inverse basis.
 var r:float=w.z/(cell_m*sqrt(3.)*.5)
 return Vector2(w.x/cell_m-.5*r,r)
static func _hex_interior(q:Vector2)->bool:
 # Physical Voronoi domain for a unit-spacing pointy/axial cell.
 # Conservative strict interior; exact boundary is not copied because
 # two source cells may own that sub-sample. No neighbor detail inferred.
 var p:=Vector2(q.x+.5*q.y,sqrt(3.)*.5*q.y)
 for d:Vector2 in [Vector2(1.,0.),Vector2(.5,sqrt(3.)*.5),Vector2(-.5,sqrt(3.)*.5)]:
  if absf(p.dot(d))>=.5-1e-7:return false
 return true
static func _hold(reason:String)->Dictionary:return {"schema":SCHEMA,"eligible":false,"reason":reason}
static func _src(material:ShaderMaterial,key:String,w:int,format:int,channels:int)->PackedByteArray:
 var t:Variant=material.get_shader_parameter(key)
 if not t is Texture2D:return PackedByteArray()
 var im:Image=t.get_image()
 if im==null or im.get_width()!=w or im.get_height()!=w or im.get_format()!=format or im.has_mipmaps():return PackedByteArray()
 var data:PackedByteArray=im.get_data()
 return data if data.size()==w*w*channels else PackedByteArray()
# Actual producer backing, not a reconstruction or new atlas. Never export
# these full source arrays: the original current-only crop below remains exact.
static func _cpu_sources(v,w:int)->Dictionary:
 var prod=v.product_landscape
 if not is_instance_valid(prod) or prod.get_script().resource_path!="res://frontier_v19_timber_gate_forecourt.gd" or prod.layout!=v.sim.map or not prod.has_signature or not prod.apron_initialized or prod.uploads<1 or prod.authority_uploads<1 or prod.apron_uploads<1:return {}
 if v.terrain_art==null or v.terrain_art.civic_atlas==null:return {}
 var atlas=v.terrain_art.civic_atlas
 var mat:ShaderMaterial=prod.material as ShaderMaterial
 if mat==null or mat.shader==null or mat.shader.code.sha256_text()!=SOURCE_SHA:return {}
 var names:Array[String]=["civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_authority","paid_court_atlas","timber_gate_authority","timber_gate_mask"]
 var textures:Array=[atlas.atlas,atlas.legal_mask,atlas.mature_atlas,atlas.projected_wheel_atlas,prod.authority,prod.texture,prod.apron_authority,prod.apron_texture]
 var images:Array=[atlas.image,atlas.exact_cpu_legal_image,atlas.mature_image,atlas.projected_wheel_image]
 var dynamic_bytes:Array=[prod.combined_authority,prod.shade,prod.apron_cells,prod.apron_bytes]
 var widths:Array[int]=[w,w,w*3,w*3,w,w*3,w,w*6]
 var formats:Array[int]=[Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8,Image.FORMAT_RGBA8,Image.FORMAT_R8,Image.FORMAT_RG8]
 var channels:Array[int]=[4,1,4,1,2,4,1,2]
 var arrays:Dictionary={}
 for i:int in 8:
  var tex:Variant=textures[i]
  if not tex is ImageTexture or mat.get_shader_parameter(names[i])!=tex or tex.get_width()!=widths[i] or tex.get_height()!=widths[i] or tex.get_format()!=formats[i]:return {}
  var bytes:PackedByteArray
  if i<4:
   var im:Image=images[i]
   if im==null or im.get_width()!=widths[i] or im.get_height()!=widths[i] or im.get_format()!=formats[i] or im.has_mipmaps():return {}
   bytes=im.get_data()
  else:
   if not dynamic_bytes[i-4] is PackedByteArray:return {}
   bytes=dynamic_bytes[i-4]
  if bytes.size()!=widths[i]*widths[i]*channels[i]:return {}
  arrays[names[i]]=bytes
 return arrays
static func _crop(v)->Dictionary:
 var rect:Rect2=v.get_viewport().get_visible_rect()
 var view_min:=Vector2(INF,INF);var view_max:=Vector2(-INF,-INF)
 for xx:float in [rect.position.x,rect.end.x]:
  for yy:float in [rect.position.y,rect.end.y]:
   var point:=Vector2(xx,yy)
   var o:Vector3=v.camera.project_ray_origin(point);var d:Vector3=v.camera.project_ray_normal(point)
   if absf(d.y)<.001:return {}
   var t:float=-o.y/d.y
   if t<0:return {}
   var p:Vector3=o+d*t
   var axis:Vector2=_hex_axis(p,v.CELL) if v.sim.map.hex else Vector2(p.x,p.z)
   view_min=view_min.min(axis);view_max=view_max.max(axis)
 var r:int=v.sim.map.radius
 var factor:float=1. if v.sim.map.hex else v.CELL
 var lo:=Vector2i(maxi(-r,floori(view_min.x/factor)-1),maxi(-r,floori(view_min.y/factor)-1))
 var hi:=Vector2i(mini(r,ceili(view_max.x/factor)+1),mini(r,ceili(view_max.y/factor)+1))
 var size:=hi-lo+Vector2i.ONE
 if size.x<=0 or size.y<=0 or size.x>MAX_SIDE or size.y>MAX_SIDE:return {}
 return {"origin":lo,"size":size}
static func snapshot(v,requested_count:int=4,exact_cpu_backing:bool=false)->Dictionary:
 # Old 4P scope checks exactly retained. 2/6 are explicit opt-in only.
 if requested_count==4:
  if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim.map.hex or v.sim.players.size()!=4 or v.sim.map.radius!=128 or v.product_landscape==null:return _hold("scope")
 elif requested_count not in [2,6] or not exact_map_scope(v,requested_count) or v.product_landscape==null:return _hold("exact count/map scope")
 var mat:ShaderMaterial=v.product_landscape.material as ShaderMaterial
 if mat==null or mat.shader==null or mat.shader.code.sha256_text()!=SOURCE_SHA:return _hold("exact current Timber shader")
 var w:int=v.sim.map.width;var r:int=v.sim.map.radius
 if w!=int({2:197,4:257,6:337}[requested_count]):return _hold("exact map dimension")
 var sources:Dictionary=_cpu_sources(v,w) if exact_cpu_backing else {}
 if exact_cpu_backing and sources.size()!=8:return _hold("exact native CPU backing unavailable")
 var design:PackedByteArray=sources["civic_atlas"] if exact_cpu_backing else _src(mat,"civic_atlas",w,Image.FORMAT_RGBA8,4)
 var legal:PackedByteArray=sources["civic_legal"] if exact_cpu_backing else _src(mat,"civic_legal",w,Image.FORMAT_R8,1)
 var route:PackedByteArray=sources["mature_road_atlas"] if exact_cpu_backing else _src(mat,"mature_road_atlas",w*3,Image.FORMAT_RGBA8,4)
 var wheel:PackedByteArray=sources["projected_wheel_atlas"] if exact_cpu_backing else _src(mat,"projected_wheel_atlas",w*3,Image.FORMAT_R8,1)
 var pa:PackedByteArray=sources["paid_court_authority"] if exact_cpu_backing else _src(mat,"paid_court_authority",w,Image.FORMAT_RG8,2)
 var pc:PackedByteArray=sources["paid_court_atlas"] if exact_cpu_backing else _src(mat,"paid_court_atlas",w*3,Image.FORMAT_RGBA8,4)
 var ga:PackedByteArray=sources["timber_gate_authority"] if exact_cpu_backing else _src(mat,"timber_gate_authority",w,Image.FORMAT_R8,1)
 var gc:PackedByteArray=sources["timber_gate_mask"] if exact_cpu_backing else _src(mat,"timber_gate_mask",w*6,Image.FORMAT_RG8,2)
 if [design,legal,route,wheel,pa,pc,ga,gc].any(func(x):return x.is_empty()):return _hold("actual exact source atlas dimensions/format")
 var c:=_crop(v)
 if c.is_empty():return _hold("camera crop above bounded support")
 var origin:Vector2i=c.origin;var size:Vector2i=c.size;var count:int=size.x*size.y
 # Current-only 1x design, coarse RGBA authority, 3x road and court pairs.
 # Actual source gate 6x -> 3x average (2x2 samples entirely in same visible
 # cell). No sample of a hidden neighbour and no artificial path/court.
 var out_design:=PackedByteArray();out_design.resize(count*4);out_design.fill(0)
 var authority:=PackedByteArray();authority.resize(count*4);authority.fill(0)
 var road:=PackedByteArray();road.resize(count*36);road.fill(0)
 var court:=PackedByteArray();court.resize(count*36);court.fill(0)
 var current_count:=0;var reserved_count:=0;var paid_count:=0;var gate_count:=0
 var rejected_hex3:=0;var rejected_hex6:=0;var hex:bool=v.sim.map.hex
 for z:int in size.y:
  for x:int in size.x:
   var cell:=origin+Vector2i(x,z)
   if not v.visible_now(cell) or not v.sim._visible(v.seat,cell):continue
   var i:int=v.sim.map.index(cell);var o:int=(z*size.x+x)*4
   current_count+=1
   # Re-check actual geometry and source legal authority. No secondary
   # decorative feeder paths are admitted in this first new-engine port.
   var reserved:bool=legal[i]>=191 and v.sim.map.artery_cells.has(cell)
   var paid:bool=pa[i*2]>=128
   var gate:bool=ga[i]>=128
   if reserved:reserved_count+=1
   if paid:paid_count+=1
   if gate:gate_count+=1
   authority[o]=255;authority[o+1]=255 if reserved else 0;authority[o+2]=255 if paid else 0;authority[o+3]=255 if gate else 0
   for ch:int in 4:out_design[o+ch]=design[i*4+ch]
   for dz:int in 3:
    for dx:int in 3:
     var ix:int=(cell.x+r)*3+dx;var iz:int=(cell.y+r)*3+dz;var j:int=iz*w*3+ix
     var k:int=((z*3+dz)*size.x*3+x*3+dx)*4
     # Axial grid texture texel corners may belong to an adjacent
     # physical hex. Never copy these samples into a current cell.
     var inside3:bool=not hex or _hex_interior(Vector2((float(dx)+.5)/3.-.5,(float(dz)+.5)/3.-.5))
     if not inside3:
      rejected_hex3+=1
      continue
     if reserved:
      road[k]=route[j*4];road[k+1]=route[j*4+1];road[k+2]=route[j*4+2];road[k+3]=wheel[j]
     if paid:court[k]=pc[j*4];court[k+1]=pc[j*4+1]
     if gate:
      var dirt:=0;var stone:=0;var all_inside:=true
      for oy:int in 2:
       for ox:int in 2:
        if hex and not _hex_interior(Vector2((float(dx*2+ox)+.5)/6.-.5,(float(dz*2+oy)+.5)/6.-.5)):all_inside=false
        var f:int=((iz*2+oy)*w*6+ix*2+ox)*2
        # Never dereference a physical neighbor texel in admitted output.
        if all_inside:dirt+=gc[f];stone+=gc[f+1]
      if all_inside:court[k+2]=roundi(float(dirt)/4.);court[k+3]=roundi(float(stone)/4.)
      else:rejected_hex6+=1
 if count*80>1000000 or current_count<=0:return _hold("crop byte/current budget")
 var packet:Dictionary={"schema":SCHEMA,"eligible":true,"origin":[origin.x,origin.y],"size":[size.x,size.y],"cell_m":v.CELL,"source_shader_sha":SOURCE_SHA,"current_count":current_count,"reserved_count":reserved_count,"paid_count":paid_count,"gate_count":gate_count,"design_b64":Marshalls.raw_to_base64(out_design),"authority_b64":Marshalls.raw_to_base64(authority),"road_b64":Marshalls.raw_to_base64(road),"court_b64":Marshalls.raw_to_base64(court),"gate_downsample_2x2_within_current_cell":true}
 if requested_count!=4:
  packet["actual_map_count"]=requested_count;packet["actual_map_radius"]=r;packet["actual_map_width"]=w;packet["hex"]=hex
  packet["coordinate_space"]="axial_qr" if hex else "square_xz"
  packet["cell_basis_world_xz"]=[[v.CELL,0.],[v.CELL*.5,v.CELL*sqrt(3.)*.5]] if hex else [[v.CELL,0.],[0.,v.CELL]]
  packet["hex_subcell_strict_interior"]=hex
  packet["hex_rejected_3x_current_samples"]=rejected_hex3
  packet["hex_rejected_6x_downsample_groups"]=rejected_hex6
 return packet
