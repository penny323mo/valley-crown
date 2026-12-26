extends SceneTree
const Model=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Template=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
const Plan=preload("res://frontier_riverwood_plan.gd")
var checks:=0
var failures:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R203 HOLD ",msg)
 return ok
func state_digest(g)->String:
 var m=g.map
 return JSON.stringify([g.ticks,g.players,g.people,g.stock,g.outposts,g.sites,g.blockers,m.seats,m.neutral,m.solid,m.static_solid,m.stock_mask,m.stock_cover,m.pond_cells,m.highland_cells,m.artery_paths,m.artery_cells,m.crossroads_ridges,g.home_survey],"",true).sha256_text()
func xy(p:Vector2i)->Array:return [p.x,p.y]
func sorted_cells(h:Dictionary)->Array:
 var coords:Array=h.keys();coords.sort_custom(func(a,b):return a.y<b.y or (a.y==b.y and a.x<b.x))
 return coords.map(func(p):return xy(p))
func distance_to(g,d:PackedInt32Array,center:Vector2i,r:int,ring:bool)->int:
 var min_step:=2147483647
 for c:Vector2i in g.map.area(center,r):
  if g.map.distance(c)>=g.map.radius or (ring and g.map.distance(c-center)!=r):continue
  var steps:int=d[g.map.index(c)]
  if steps>=0:min_step=mini(min_step,steps)
 return -1 if min_step==2147483647 else min_step
func components(m,cells:Dictionary)->Array:
 var todo:=cells.duplicate();var result:Array=[];var dirs:Array=m.HEX_DIRS if m.hex else m.SQUARE_DIRS
 while not todo.is_empty():
  var start:Vector2i=todo.keys()[0];todo.erase(start)
  var q:Array[Vector2i]=[start];var at:=0
  while at<q.size():
   var c:Vector2i=q[at];at+=1
   for delta:Vector2i in dirs:
    var p:=c+delta
    if not todo.has(p):continue
    todo.erase(p);q.append(p)
  result.append(q.size())
 result.sort()
 return result
func emit(output:String,receipt:Dictionary):
 receipt["checks"]=checks;receipt["failures"]=failures
 var f:=FileAccess.open(output,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify(receipt,"  ",true));f.close()
 print("R203_GEOMETRY ",JSON.stringify({"n":receipt.seats,"checks":checks,"failures":failures,"stage":receipt.stage,"actual_candidate_gameplay":false}))
 quit(0 if failures.is_empty() else 1)
func run():
 var n:=int(OS.get_environment("VC_N"));var out:String=OS.get_environment("VC_OUT")
 if n not in [2,4,6] or DisplayServer.get_name()!="headless" or not out.is_absolute_path() or FileAccess.file_exists(out):quit(2);return
 var g=Template.fresh(n)
 var receipt:Dictionary={"schema":"vc-r203-actual-source-map-readonly-riverwood-proposal/1","seats":n,"stage":"ordinary_actual_opening","actual_candidate_gameplay":false,"new_save_codec":false,"public":false}
 if not ck(g!=null and g.get_script()==Model and g.roster_enabled() and g.satellite_enabled() and g.ticks==0,"actual ordinary typed Timber opening"):emit(out,receipt);return
 var m=g.map;var digest:=state_digest(g);receipt.old_digest=digest;receipt.map_width=m.width;receipt.hex=m.hex
 receipt.stage="forest_plan"
 var forest:=Plan.forest(g)
 if not ck(not forest.is_empty(),"candidate entire symmetric rear forest orbit legal within old map"):
  ck(state_digest(g)==digest,"old exact immutable even on candidate HOLD");emit(out,receipt);return
 receipt.forest_attempts=forest.attempts;receipt.forest_shape=forest.shape
 ck(forest.old.size()==4*n and forest.new.size()==4*n,"only each rear four real existing positive timber IDs relocated")
 receipt.forest=[]
 for player:Dictionary in g.players:
  var b:=Plan.budget(g,player.seat)
  ck(b==[660,840,240],"exact finite home resource budget unchanged")
  var s:Dictionary={};var moved:Array=[]
  for i:int in range(6,10):
   var id:int=player.stocks[i];var p:Dictionary=g.stock[id]
   ck(p.kind==1 and p.left==140 and p.owner==player.seat and forest.old[id]==p.pos,"exact original finite stock identity")
   for c:Vector2i in m.area(forest.new[id],2):s[c]=true
   moved.append({"id":id,"old":xy(forest.old[id]),"new":xy(forest.new[id]),"amount":p.left,"original_mask_cells":m.stock_mask[p.pos].size()})
  ck(s.size()==4*(19 if m.hex else 25) and components(m,s).size()==1,"real proposed forest four nonoverlap contiguous occupied masks")
  receipt.forest.append({"seat":player.seat,"budget":b,"moved":moved,"occupied_cells":s.size(),"components":components(m,s)})
 receipt.stage="river_plan"
 var land:=Plan.river(g,forest)
 if not ck(not land.is_empty(),"sinuous proposed physical water and dry crossings remain globally connected"):
  ck(state_digest(g)==digest,"old exact immutable even on river HOLD");emit(out,receipt);return
 var water:Dictionary=land.water;var components_water:=components(m,water)
 ck(land.newly_blocked>=24 and land.reopened>=12,"new river changes actual walkability, not merely repainting old wall")
 ck(components_water.size()==(6 if m.hex else 4) and components_water[0]>=24,"separate contiguous river reaches with same radial dry fords")
 receipt.water={"cells":sorted_cells(water),"components":components_water,"newly_blocked":land.newly_blocked,"old_static_reopened":land.reopened,"meander_amplitude":land.amplitude,"meander_frequency":land.frequency,"meander_direction":land.direction}
 receipt.stage="relief_plan"
 var ridge:=Plan.relief(g,land,forest)
 if not ck(not ridge.is_empty(),"whole symmetric physical highland orbit adds real blocked hill cells, connectivity retained"):
  ck(state_digest(g)==digest,"old exact immutable even on highland HOLD");emit(out,receipt);return
 receipt.relief={"cells":sorted_cells(ridge.highland),"count":ridge.highland.size(),"canonical_center":xy(ridge.center),"span":xy(ridge.span)}
 var clear:Dictionary=land.clear;var block:Dictionary=ridge.block
 receipt.stage="actual_baseline_overlay_metrics"
 var inside:=0;var base_open:=0;var new_open:=0
 for i:int in m.width*m.width:
  var c:Vector2i=m.decode(i)
  if m.distance(c)>=m.radius:continue
  inside+=1
  if g._free(c):base_open+=1
  if Plan.walk(g,c,clear,block):new_open+=1
 ck(new_open>=ceili(float(inside)*.86),"at least 86 percent actual board geometry remains walkable")
 for c:Vector2i in water:ck(not Plan.walk(g,c,clear,block),"real proposed water physical impassable")
 for c:Vector2i in ridge.highland:ck(not Plan.walk(g,c,clear,block) and not water.has(c),"real proposed relief physical impassable")
 var old_d:Array=[];var new_d:Array=[];var seat_rows:Array=[]
 for player:Dictionary in g.players:
  var seat:int=player.seat;var old:=Plan.shortest(g,player.entry);var alt:=Plan.shortest(g,player.entry,clear,block)
  old_d.append(old);new_d.append(alt)
  ck(alt.count(-1)==m.width*m.width-new_open,"all proposed physical walkable cells globally connected from each actual entry")
  var routes:Array=[]
  ck(m.artery_paths[seat].size()==3,"actual three authored routes")
  for p:Array in m.artery_paths[seat]:
   var mid:Vector2i=p[int(p.size()/2)]
   ck(p.all(func(c):return Plan.walk(g,c,clear,block)),"all actual three route cells still dry and walkable")
   ck(alt[m.index(mid)]>=0,"actual route midpoint reachable")
   routes.append({"midpoint":xy(mid),"old_steps":old[m.index(mid)],"new_steps":alt[m.index(mid)]})
  var local:Array=[];var signature:Array=[[],[],[]];var opening:Array=[]
  for i:int in player.stocks.size():
   var id:int=player.stocks[i];var pile:Dictionary=g.stock[id]
   var c:Vector2i=forest.new.get(id,pile.pos)
   var before:=distance_to(g,old,pile.pos,3,false);var after:=distance_to(g,alt,c,3,false)
   ck(before>=0 and after>=0,"each genuine finite home resource contact reachable")
   if i<6:
    ck(c==pile.pos and before==after,"original opening jobs/resource travel exact")
    opening.append(after)
   else:signature[pile.kind].append(after)
   local.append({"id":id,"kind":pile.kind,"amount":pile.left,"old_steps":before,"new_steps":after})
  for a:Array in signature:a.sort()
  var delta:=Plan.home_delta(g,seat,clear,block)
  ck(delta.values().all(func(v):return int(v)>=0),"all actual conservative home role capacity and walkable home cells nonregression")
  var route_signature:Array=routes.map(func(x):return x.new_steps);route_signature.sort()
  seat_rows.append({"seat":seat,"local_resources":local,"opening_contacts":opening,"rear_contact_sorted":signature,"routes":routes,"route_signature":route_signature,"home_geometry_delta":delta})
 for i:int in range(1,n):
  for k:String in ["opening_contacts","rear_contact_sorted","route_signature","home_geometry_delta"]:ck(seat_rows[i][k]==seat_rows[0][k],"all rotated seats same proposed metric "+k)
 for a:Dictionary in g.people.values():ck(Plan.walk(g,a.pos,clear,block),"actual initial actor cell remains walkable")
 var flags:Array=[]
 for id:int in g.outposts.size():
  var p:Dictionary=g.outposts[id]
  ck(Plan.walk(g,p.pos,clear,block),"actual flags remain dry and reachable")
  if id==0:continue
  var d:=Plan.shortest(g,p.pos,clear,block)
  var per_material:Array=[[],[],[]];var pool:=[0,0,0];var pairs:Array=[[],[],[]]
  for stock_id:int in p.stocks:
   if not g.satellite_fields.has(stock_id):continue
   var f:Dictionary=g.satellite_fields[stock_id];var c:Vector2i=f.center
   var dist:=distance_to(g,d,c,int(f.radius)+1,true)
   ck(dist>=0,"actual unchanged neutral finite pocket reachable from flag")
   per_material[f.kind].append(dist);pool[f.kind]+=f.amount
   var neighbor_steps:Array=[]
   for seat:int in f.neighbour_seats:neighbor_steps.append(distance_to(g,new_d[seat],c,int(f.radius)+1,true))
   ck(neighbor_steps.all(func(x):return x>=0),"both actual adjacent entries reach unchanged finite pocket")
   neighbor_steps.sort();pairs[f.kind].append(str(neighbor_steps))
  ck(pool==[180,210,65],"exact finite neutral resource budget unchanged")
  for a:Array in per_material:a.sort()
  for a:Array in pairs:a.sort()
  flags.append({"flag":id,"finite_budget":pool,"flag_contacts":per_material,"neighbor_pairs":pairs})
 for i:int in range(1,flags.size()):
  for k:String in ["finite_budget","flag_contacts","neighbor_pairs"]:ck(flags[i][k]==flags[0][k],"same rotated neutral flag metrics "+k)
 receipt.seat_metrics=seat_rows;receipt.flag_metrics=flags
 receipt.walkability={"inside":inside,"old_open":base_open,"new_open":new_open,"percent_new":100.0*new_open/inside}
 receipt.proposed_released_cells=sorted_cells(clear);receipt.proposed_blocked_cells=sorted_cells(block)
 receipt.stage="read_only_geometry_terminal"
 ck(state_digest(g)==digest,"actual original map/player/resource/model bytes untouched; geometry proposal only")
 receipt.new_digest=state_digest(g)
 emit(out,receipt)
