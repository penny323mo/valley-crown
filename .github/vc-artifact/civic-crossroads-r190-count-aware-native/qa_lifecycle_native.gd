extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const FullArt=preload("res://frontier_v22_current_terrain_authority.gd")
const StockArt=preload("res://frontier_v22_current_stock_art_authority.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=3
var count:int=0
var actual_samples:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var data={"checks":checks,"failures":failures,"lineage":lineage,"count":count,"samples":actual_samples,"native_only":true,"webgpu_rendered":false,"scoped_initial_gate_only":true,"old_gate_transition_qualification":false,"public_admission":false}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 return b.dispatch(JSON.stringify(q))
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
func actual_stock(s:Dictionary,view,label:String)->bool:
 if not s.has("stock_art_current"):return ck(false,"missing actual simultaneous stock packet "+label)
 var model=view.sim
 var expected:Dictionary={}
 for row:Dictionary in s.stocks:
  var pile:Dictionary=model.stock[row.id]
  if pile.kind!=1 or pile.left<=0 or pile.has("woodlot_site") or pile.has("farm_site"):continue
  var mask:Variant=model.map.stock_mask.get(pile.pos,[])
  if not mask is Array or mask.is_empty() or not mask.all(func(q):return view.visible_now(q) and model._visible(view.seat,q)):continue
  var cells:Array=[]
  for c:Vector2i in mask:cells.append([c.x,c.y])
  expected[row.id]={"id":row.id,"cell":row.cell,"left":row.left,"owner":row.owner,"world":row.world,"cells":cells}
 var actual:Dictionary={}
 var legal:=true
 for row:Dictionary in s.stock_art_current.rows:
  if actual.has(row.id) or not expected.has(row.id) or row.kind!=1:legal=false;break
  var e:Dictionary=expected[row.id]
  if row.cell!=e.cell or row.left!=e.left or row.owner!=e.owner or row.world!=e.world or row.cells.size()!=e.cells.size():legal=false;break
  var seen:Dictionary={}
  for q:Array in row.cells:
   var c:=Vector2i(q[0],q[1])
   if seen.has(c) or not q in e.cells or not view.visible_now(c) or not model._visible(view.seat,c):legal=false
   seen[c]=true
  actual[row.id]=true
 return ck(legal and not actual.is_empty() and actual.size()==expected.size() and s.stock_art_current==StockArt.capture(view,s.stocks,count),"actual current full positive timber mask oracle "+label)
func interior_hex(q:Vector2)->bool:
 var p:=Vector2(q.x+.5*q.y,sqrt(3.)*.5*q.y)
 return absf(p.x)<.5-1e-7 and absf(p.dot(Vector2(.5,sqrt(3.)*.5)))<.5-1e-7 and absf(p.dot(Vector2(-.5,sqrt(3.)*.5)))<.5-1e-7
func actual_art(b,s:Dictionary,label:String)->bool:
 var g=v.sim;var art:Dictionary=s.get("terrain_art_current",{});var st:Dictionary=s.get("settlement_authority",{})
 if not ck(art.get("eligible",false) and st.get("eligible",false) and s.has("stock_art_current"),"actual current count-specific art eligible "+label+" "+str(art.get("reason",""))):return false
 var radix:int={2:98,4:128,6:168}[count];var width:int=2*radix+1;var hx:bool=count==6
 ck(s.terrain.width==width and s.terrain.radius==radix and s.terrain.hex==hx and s.terrain==b._terrain(v),"actual exact original typed fog dimensions/bytes "+label)
 ck(art==FullArt.snapshot(v,count) and art.source_shader_sha==FullArt.SOURCE_SHA and art.gate_downsample_2x2_within_current_cell,"actual full source crop/cache oracle + shader "+label)
 if count!=4:
  ck(art.actual_map_count==count and art.actual_map_width==width and art.actual_map_radius==radix and art.hex==hx and art.coordinate_space==("axial_qr" if hx else "square_xz"),"actual new map projection metadata "+label)
  var basis:Array=art.cell_basis_world_xz
  var dx:Vector3=v.where(Vector2i(1,0))-v.where(Vector2i.ZERO)
  var dz:Vector3=v.where(Vector2i(0,1))-v.where(Vector2i.ZERO)
  ck(Vector2(basis[0][0],basis[0][1]).distance_to(Vector2(dx.x,dx.z))<.000001 and Vector2(basis[1][0],basis[1][1]).distance_to(Vector2(dz.x,dz.z))<.000001,"actual native world cell basis exact "+label)
 var look:Vector3=v.camera.global_transform.basis.z.normalized()
 ck(absf(rad_to_deg(asin(absf(look.y)))-45.)<.005 and absf(rad_to_deg(atan2(absf(look.x),absf(look.z)))-45.)<.005,"actual 45 degree native camera "+label)
 var w:int=art.size[0];var h:int=art.size[1];var a:=Marshalls.base64_to_raw(art.authority_b64);var d:=Marshalls.base64_to_raw(art.design_b64);var r:=Marshalls.base64_to_raw(art.road_b64);var p:=Marshalls.base64_to_raw(art.court_b64)
 ck(w<=112 and h<=112 and w*h*80<=1000000 and a.size()==w*h*4 and d.size()==a.size() and r.size()==w*h*36 and p.size()==r.size(),"actual bounded source art byte counts "+label)
 # Independent actual texture readback, not a duplicate candidate call.
 var mat:ShaderMaterial=v.product_landscape.material
 var src:Dictionary={}
 for key:String in ["civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_authority","paid_court_atlas","timber_gate_authority","timber_gate_mask"]:
  var tex:Texture2D=mat.get_shader_parameter(key)
  if not ck(is_instance_valid(tex) and tex.get_image()!=null,"actual original grounded source texture "+key+" "+label):return false
  src[key]=tex.get_image().get_data()
 var genuine:=true;var current:=0;var reserved:=0;var paid:=0;var gate:=0;var hidden:=0;var rejected3:=0;var rejected6:=0
 for z:int in h:
  for x:int in w:
   var cell:=Vector2i(art.origin[0]+x,art.origin[1]+z);var k:int=(z*w+x)*4
   var vis:bool=v.visible_now(cell) and g._visible(v.seat,cell)
   genuine=genuine and (a[k]==255)==vis
   if vis:
    current+=1
    var grid:int=g.map.index(cell)
    for ch:int in 4:genuine=genuine and d[k+ch]==src.civic_atlas[grid*4+ch]
    genuine=genuine and (a[k+1]==255)==(src.civic_legal[grid]>=191 and g.map.artery_cells.has(cell)) and (a[k+2]==255)==(src.paid_court_authority[grid*2]>=128) and (a[k+3]==255)==(src.timber_gate_authority[grid]>=128)
   else:
    hidden+=1
    for ch:int in 4:genuine=genuine and a[k+ch]==0 and d[k+ch]==0
   if a[k+1]==255:reserved+=1;genuine=genuine and g.map.artery_cells.has(cell)
   if a[k+2]==255:paid+=1
   if a[k+3]==255:gate+=1
   for dz:int in 3:
    for dx:int in 3:
     var j:int=((z*3+dz)*w*3+x*3+dx)*4
     var inside3:bool=not hx or interior_hex(Vector2((float(dx)+.5)/3.-.5,(float(dz)+.5)/3.-.5))
     if vis and not inside3:rejected3+=1
     var ix:int=(cell.x+radix)*3+dx;var iz:int=(cell.y+radix)*3+dz
     var raw3:int=iz*width*3+ix
     if a[k+1]==0 or not inside3:
      for ch:int in 4:genuine=genuine and r[j+ch]==0
     else:
      for ch:int in 3:genuine=genuine and r[j+ch]==src.mature_road_atlas[raw3*4+ch]
      genuine=genuine and r[j+3]==src.projected_wheel_atlas[raw3]
     if a[k+2]==0 or not inside3:genuine=genuine and p[j]==0 and p[j+1]==0
     else:genuine=genuine and p[j]==src.paid_court_atlas[raw3*4] and p[j+1]==src.paid_court_atlas[raw3*4+1]
     var inside6:=true
     if hx:
      for oy:int in 2:
       for ox:int in 2:
        if not interior_hex(Vector2((float(dx*2+ox)+.5)/6.-.5,(float(dz*2+oy)+.5)/6.-.5)):inside6=false
     if vis and a[k+3]==255 and inside3 and not inside6:rejected6+=1
     if a[k+3]==0 or not inside3 or not inside6:genuine=genuine and p[j+2]==0 and p[j+3]==0
     else:
      var earth:=0;var stone:=0
      for oy:int in 2:
       for ox:int in 2:
        var raw6:int=((iz*2+oy)*width*6+ix*2+ox)*2
        earth+=src.timber_gate_mask[raw6];stone+=src.timber_gate_mask[raw6+1]
      genuine=genuine and p[j+2]==roundi(float(earth)/4.) and p[j+3]==roundi(float(stone)/4.)
 ck(genuine and current==art.current_count and reserved==art.reserved_count and paid==art.paid_count and gate==art.gate_count and hidden>0,"actual independent raw texture samples current exact and all noncurrent zero "+label)
 if hx:ck(art.hex_subcell_strict_interior and rejected3>0 and rejected3==art.hex_rejected_3x_current_samples and rejected6==art.hex_rejected_6x_downsample_groups,"actual physical hex sub-sample boundary conservative zero "+label)
 var road_current:=Marshalls.base64_to_raw(st.road_current_b64);var road_ok:=road_current.size()==width*width
 if road_ok:
  for i:int in road_current.size():
   var c:Vector2i=g.map.decode(i)
   var want:bool=v.visible_now(c) and g._visible(v.seat,c) and g.map.artery_cells.has(c)
   road_ok=road_ok and road_current[i]==(1 if want else 0)
 ck(road_ok,"actual complete current arterial mask no hidden "+label)
 var own:=false;var complete_keep_rows:=0;var ids:Dictionary={}
 for row:Dictionary in st.rows:
  var cs:Array=g.civic_keep_footprint(row.id) if row.kind=="town_center" else g.site_footprint(row.kind,g.sites[row.id].pos,g.sites[row.id].get("legacy_pad",false))
  if row.key=="keep:0":own=true
  if row.kind=="town_center":complete_keep_rows+=1
  var ok:bool=not ids.has(row.key) and cs.size()==row.cells.size() and row.complete and row.team==0
  ids[row.key]=true
  var seen:Dictionary={}
  for q:Array in row.cells:
   var c:=Vector2i(q[0],q[1]);ok=ok and c in cs and not seen.has(c) and v.visible_now(c) and g._visible(v.seat,c);seen[c]=true
  var pos:Vector3=v.where(Vector2i(row.cell[0],row.cell[1]));ok=ok and Vector3(row.pose.world[0],row.pose.world[1],row.pose.world[2]).distance_to(pos)<.000001
  ck(ok,"exact complete actual keep/site footprint and world pose "+row.key+" "+label)
 var expected_keeps:=0
 for player:Dictionary in g.players:
  if player.team!=0 or player.hp<=0 or not v.keep_views.has(player.seat):continue
  var holder:Node3D=v.keep_views[player.seat]
  if not is_instance_valid(holder) or not holder.is_visible_in_tree() or holder.global_position.distance_to(v.where(player.keep))>.001:continue
  var mask:Array=g.civic_keep_footprint(player.seat)
  if not mask.is_empty() and mask.all(func(q):return v.visible_now(q) and g._visible(v.seat,q)):expected_keeps+=1
 ck(own and complete_keep_rows>0 and complete_keep_rows==expected_keeps,"actual complete eligible own/allied physical keep coverage "+label)
 actual_stock(s,v,label)
 ck(JSON.stringify(s).to_utf8_buffer().size()<2000000,"actual bounded full authoritative packet "+label)
 var encoded:=JSON.stringify(s)
 var sample:Dictionary={"label":label,"tick":g.ticks,"session":s.session,"radius":radix,"width":width,"hex":hx,"crop":art.size,"current":current,"reserved":reserved,"paid":paid,"gate":gate,"noncurrent":hidden,"hex_rejected3":rejected3,"hex_rejected6":rejected6,"settlement_rows":st.rows.size(),"current_wood_rows":s.stock_art_current.rows.size(),"packet_bytes":encoded.to_utf8_buffer().size(),"art_digest_present":s.has("terrain_art_digest"),"gate_revision":v.product_landscape.apron_uploads}
 # Hosted-only bounded private real packet witness. No screenshot or
 # user profile bytes; local lane keeps disk usage minimal.
 var capture_dir:=OS.get_environment("VC_R190_SNAPSHOT_DIR")
 if not capture_dir.is_empty() and label in ["opening","paid_completed_tick601"] and failures.is_empty():
  var name:="actual-current-"+label+".json"
  var f:=FileAccess.open(capture_dir.path_join(name),FileAccess.WRITE)
  if not ck(f!=null,"actual private native packet witness write "+label):return false
  f.store_string(encoded);f.close()
  ck(FileAccess.get_sha256(capture_dir.path_join(name))==encoded.sha256_text(),"actual exact native packet witness hash "+label)
  sample["actual_packet_member"]=name;sample["actual_packet_sha256"]=encoded.sha256_text()
 actual_samples.append(sample)
 return failures.is_empty()
func run():
 count=int(OS.get_environment("VC_R190_COUNT"))
 if count not in [2,4,6] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and initial.is_empty(),"fresh readable isolated saves"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 if not await raw("NewPockets"+str(count)) or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual same map count ordinary Timber3 ready"):finish();return
 v.set_process(false);v.refresh(0.)
 var g=v.sim
 if not ck(Versions.version(v.bots)==3 and Versions.controller(g,v.bots) and FullArt.exact_map_scope(v,count),"actual exact typed count model/AI/map scope"):finish();return
 ck(v._web_render_bridge==null,"default native no renderer host")
 var b=Bridge.new(v,true);var base:Dictionary=b.snapshot()
 b.qa_r186_art=true;b.qa_r188_stock_art=true
 var old:Dictionary=b.snapshot()
 if count!=4:ck(not old.has("terrain_art_current") and not old.has("settlement_authority") and not old.has("stock_art_current"),"old 4P-only profiles not silently widened")
 b.qa_r186_art=false;b.qa_r188_stock_art=false;b.qa_r190_count_art=true
 var opening:Dictionary=b.snapshot()
 var ob:=opening.duplicate(false);var bb:=base.duplicate(false)
 for k:String in ["sequence","terrain_art_current","settlement_authority","stock_art_current"]:ob.erase(k)
 bb.erase("sequence")
 ck(ob==bb,"native baseline wire exact except explicit count-aware art")
 if count==4:
  old.erase("sequence");var op:=opening.duplicate(false);op.erase("sequence")
  ck(old==op,"existing actual 4P art profile preserved exact")
 if not actual_art(b,opening,"opening"):finish();return
 b.qa_r188_art_cache=true
 var first:Dictionary=b.snapshot();var warm:Dictionary=b.snapshot()
 ck(first.terrain_art_current==opening.terrain_art_current and warm.terrain_art_current==opening.terrain_art_current and warm.terrain==opening.terrain and warm.stock_art_current==opening.stock_art_current,"optional native warm art/core/stock exact")
 if not actual_art(b,warm,"optional_cache"):finish();return
 var bank:Array=g.bank(0).duplicate();var tick:int=g.ticks
 var cam:Dictionary=request(b,"camera",1,{"pan":[18.0,-12.0],"zoom":0.9})
 ck(cam.accepted and g.ticks==tick and g.bank(0)==bank,"actual native camera route no model mutation")
 if not actual_art(b,cam.snapshot,"camera_pan"):finish();return
 while g.ticks<201 and g.winner<0:v.advance_one()
 v.refresh(0.)
 if not actual_art(b,b.snapshot(),"tick201_fog"):finish();return
 var fee:Dictionary={};var cost:Array=g._building_spec("barracks").cost
 var centers:Array=g.map.seats[0].yards.duplicate()
 for c:Vector2i in g.map.area(g.players[0].keep,17):
  if c not in centers:centers.append(c)
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint("barracks",c)
  if not mask.all(func(q):return v.visible_now(q) and g._visible(0,q) and g._free(q)):continue
  if g.people.values().any(func(a):return a.pos in mask and a.hp>0.):continue
  for id:int in g.players[0].worker_ids:
   var before:Array=g.bank(0).duplicate();var idx:int=g.sites.size()
   if not g.build_open(0,id,"barracks",c):continue
   ck(g.bank(0)==[before[0]-cost[0],before[1]-cost[1],before[2]-cost[2]],"actual exact ordinary paid one construction fee")
   fee={"site":idx,"cost":cost,"cell":[c.x,c.y]};break
  if not fee.is_empty():break
 if not ck(not fee.is_empty(),"actual legal visible paid site"):finish();return
 v.refresh(0.)
 var foundation:Dictionary=b.snapshot()
 if not actual_art(b,foundation,"paid_foundation"):finish();return
 ck(not foundation.settlement_authority.rows.any(func(row):return row.kind=="barracks" and row.id==fee.site),"incomplete paid site not relabeled complete art")
 while g.ticks<601 and g.winner<0:v.advance_one()
 v.refresh(0.)
 ck(g.sites[fee.site].done,"actual paid barracks finishes")
 var complete:Dictionary=b.snapshot()
 if not actual_art(b,complete,"paid_completed_tick601"):finish();return
 ck(complete.settlement_authority.rows.any(func(row):return row.kind=="barracks" and row.id==fee.site),"actual genuinely completed current paid site mask exported")
 ck(files()==initial,"no save bytes written by art/cache/paid fixture")
 print("R190_NATIVE_COUNT_ACTUAL ",JSON.stringify({"count":count,"lineage":3,"map_hex":g.map.hex,"radius":g.map.radius,"width":g.map.width,"actual_paid":fee,"samples":actual_samples,"native_only":true,"public_admission":false}))
 b.dispose();finish()
