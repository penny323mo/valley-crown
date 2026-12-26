extends RefCounted
## Private new Three presentation-only crop of actual Timber shader design.
## Not installed. Never export a full design atlas or source hidden terrrain.
## Only current visible human cells in exact actual camera-ground crop.
const SCHEMA:="vc-current-terrain-art/1"
const MAX_SIDE:=112
const SOURCE_SHA:="3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978"
static func _hold(reason:String)->Dictionary:return {"schema":SCHEMA,"eligible":false,"reason":reason}
static func _src(material:ShaderMaterial,key:String,w:int,format:int,channels:int)->PackedByteArray:
 var t:Variant=material.get_shader_parameter(key)
 if not t is Texture2D:return PackedByteArray()
 var im:Image=t.get_image()
 if im==null or im.get_width()!=w or im.get_height()!=w or im.get_format()!=format or im.has_mipmaps():return PackedByteArray()
 var data:PackedByteArray=im.get_data()
 return data if data.size()==w*w*channels else PackedByteArray()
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
   var p:Vector3=o+d*t;view_min=view_min.min(Vector2(p.x,p.z));view_max=view_max.max(Vector2(p.x,p.z))
 var r:int=v.sim.map.radius
 var lo:=Vector2i(maxi(-r,floori(view_min.x/v.CELL)-1),maxi(-r,floori(view_min.y/v.CELL)-1))
 var hi:=Vector2i(mini(r,ceili(view_max.x/v.CELL)+1),mini(r,ceili(view_max.y/v.CELL)+1))
 var size:=hi-lo+Vector2i.ONE
 if size.x<=0 or size.y<=0 or size.x>MAX_SIDE or size.y>MAX_SIDE:return {}
 return {"origin":lo,"size":size}
static func snapshot(v)->Dictionary:
 if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim.map.hex or v.sim.players.size()!=4 or v.sim.map.radius!=128 or v.product_landscape==null:return _hold("scope")
 var mat:ShaderMaterial=v.product_landscape.material as ShaderMaterial
 if mat==null or mat.shader==null or mat.shader.code.sha256_text()!=SOURCE_SHA:return _hold("exact current Timber shader")
 var w:int=v.sim.map.width;var r:int=v.sim.map.radius
 if w!=257:return _hold("exact square map")
 var design:=_src(mat,"civic_atlas",w,Image.FORMAT_RGBA8,4)
 var legal:=_src(mat,"civic_legal",w,Image.FORMAT_R8,1)
 var route:=_src(mat,"mature_road_atlas",w*3,Image.FORMAT_RGBA8,4)
 var wheel:=_src(mat,"projected_wheel_atlas",w*3,Image.FORMAT_R8,1)
 var pa:=_src(mat,"paid_court_authority",w,Image.FORMAT_RG8,2)
 var pc:=_src(mat,"paid_court_atlas",w*3,Image.FORMAT_RGBA8,4)
 var ga:=_src(mat,"timber_gate_authority",w,Image.FORMAT_R8,1)
 var gc:=_src(mat,"timber_gate_mask",w*6,Image.FORMAT_RG8,2)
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
     if reserved:
      road[k]=route[j*4];road[k+1]=route[j*4+1];road[k+2]=route[j*4+2];road[k+3]=wheel[j]
     if paid:court[k]=pc[j*4];court[k+1]=pc[j*4+1]
     if gate:
      var dirt:=0;var stone:=0
      for oy:int in 2:
       for ox:int in 2:
        var f:int=((iz*2+oy)*w*6+ix*2+ox)*2
        dirt+=gc[f];stone+=gc[f+1]
      court[k+2]=roundi(float(dirt)/4.);court[k+3]=roundi(float(stone)/4.)
 if count*80>1000000 or current_count<=0:return _hold("crop byte/current budget")
 return {"schema":SCHEMA,"eligible":true,"origin":[origin.x,origin.y],"size":[size.x,size.y],"cell_m":v.CELL,"source_shader_sha":SOURCE_SHA,"current_count":current_count,"reserved_count":reserved_count,"paid_count":paid_count,"gate_count":gate_count,"design_b64":Marshalls.raw_to_base64(out_design),"authority_b64":Marshalls.raw_to_base64(authority),"road_b64":Marshalls.raw_to_base64(road),"court_b64":Marshalls.raw_to_base64(court),"gate_downsample_2x2_within_current_cell":true}
