extends SceneTree
const Scene=preload("res://frontier_v37_food_access_view.tscn")
const Bridge=preload("res://frontier_r39_six_render_bridge.gd")
var failures:Array=[]
var checks:=0
func _initialize():call_deferred("run")
func check(q:bool,label:String):
 checks+=1
 if not q:failures.append(label);printerr("FAIL ",label)
func command(b,s,t,attrs:Dictionary,id:int)->Dictionary:
 var req={"schema":"vc-crossroads-render/1","session":s.session,"request_id":id,"type":t}
 req.merge(attrs)
 return b.dispatch(JSON.stringify(req))
func run():
 var g=Scene.instantiate();root.add_child(g)
 await process_frame
 await process_frame
 var b=Bridge.new(g,true)
 check(not b.snapshot().active,"no active data before New")
 check(g.start_lab(6,true),"actual six scene")
 g.set_process(false)
 var p:Dictionary=b.snapshot(true)
 check(p.get("active",false),"exact bridge admitted")
 if not p.get("active",false):finish({});return
 check(p.lineage==39 and p.six_authority.geometry=="v35_civic_crossroads_6p_food_access_geometry_v1","distinct route")
 check(p.terrain.width==337 and p.terrain.radius==168 and p.terrain.hex,"exact axial topology")
 var current:=Marshalls.base64_to_raw(p.terrain.current_b64)
 var explored:=Marshalls.base64_to_raw(p.terrain.explored_b64)
 var known:=Marshalls.base64_to_raw(p.terrain.known_terrain_b64)
 check(current==g.sight_now and explored==g.sight_then and known.size()==113569,"exact native fog")
 var bad:=0
 for i in known.size():
  var cell:Vector2i=g.sim.map.decode(i)
  if (g.sim.map.distance(cell)>=g.sim.map.radius and known[i]!=255) or (g.sim.map.distance(cell)<g.sim.map.radius and explored[i]==0 and known[i]!=0):bad+=1
 check(bad==0,"no secret map terrain")
 check(p.settlement_authority.eligible and not p.settlement_authority.rows.is_empty(),"actual current settlement art")
 var rows:Array=p.settlement_authority.rows+p.stock_art_current.rows+p.nonwood_stock_art_current.rows
 for row:Dictionary in rows:
  for c:Array in row.cells:
   var cell:=Vector2i(c[0],c[1])
   if not g.visible_now(cell) or not g.sim._visible(0,cell):bad+=1
 for key:String in ["actors","sites","keeps","stocks","flags"]:
  for row:Dictionary in p[key]:
   var cell:=Vector2i(row.cell[0],row.cell[1])
   if not g.visible_now(cell) or not g.sim._visible(0,cell):bad+=1
 check(bad==0,"all emitted entities and art support cells current")
 check(not command(b,p,"camera",{"pan":[0,0],"zoom":3.0},1).accepted,"invalid zoom rejected")
 var old:float=g.camera.size
 var reply:Dictionary=command(b,p,"camera",{"pan":[0,0],"zoom":.9},2)
 check(reply.accepted and is_equal_approx(g.camera.size,old*.9),"actual native camera changed")
 check(not command(b,p,"camera",{"pan":[0,0],"zoom":.9},2).accepted,"replay rejected")
 var s:Dictionary=b.snapshot()
 var pause=""
 for row:Dictionary in s.hud.lifecycle_commands:
  if row.action=="pause":pause=row.token
 check(not pause.is_empty(),"actual pause token")
 var q:Dictionary=command(b,s,"lifecycle",{"token":pause},3)
 check(q.accepted and g.match_paused and not q.snapshot.input_allowed,"native pause")
 check(not command(b,q.snapshot,"camera",{"pan":[0,0],"zoom":.9},4).accepted,"paused input denied")
 var resume=""
 for row:Dictionary in q.snapshot.hud.lifecycle_commands:
  if row.action=="resume":resume=row.token
 var resumed:Dictionary=command(b,q.snapshot,"lifecycle",{"token":resume},5)
 check(resumed.accepted and not g.match_paused,"native resume")
 var tick:int=g.sim.ticks;g.advance_one();g.refresh(0.0)
 check(b.snapshot().tick==tick+1,"actual native tick advance")
 var result={"first_packet_bytes":JSON.stringify(p).to_utf8_buffer().size(),"opening":{"session":p.session,"tick":p.tick,"lineage":p.lineage,"owner_actors":p.actors.size(),"keeps":p.keeps.size(),"stocks":p.stocks.size(),"settlements":p.settlement_authority.rows.size(),"wood_rows":p.stock_art_current.rows.size(),"food_ore_rows":p.nonwood_stock_art_current.rows.size(),"fog_current_bytes":current.size(),"six_authority":p.six_authority,"camera_size_before":old,"native_pause_resume":true},"map_hidden_violations":bad,"end_tick":g.sim.ticks,"native_only":true,"browser_rendered":false}
 var f:=FileAccess.open("user://r39-six-opening-packet.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(p));f.close()
 b.dispose()
 root.remove_child(g);g.queue_free();await process_frame
 finish(result)
func finish(r:Dictionary):
 r["checks"]=checks;r["failures"]=failures;r["pass"]=failures.is_empty()
 print("R39_RESULT ",JSON.stringify(r));quit(0 if failures.is_empty() else 1)
