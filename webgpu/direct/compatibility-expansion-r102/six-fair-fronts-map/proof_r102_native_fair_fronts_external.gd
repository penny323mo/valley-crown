extends SceneTree
## External model-only proof, no native scene, renderer, gameplay grants,
## fixture bank changes, fake actors, fog mutation, or advancing the clock.
const Entry=preload("res://frontier_r46_parallel_fronts_private.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const EXPECTED_FLAG_STEPS=[[115,65,45,70,160,205,250],[45,155,110,65,70,115,160],[110,245,200,155,65,45,70],[115,65,45,70,160,205,250],[45,155,110,65,70,115,160],[110,245,200,155,65,45,70]]
const EXPECTED_EXTRA_STEPS=[92,43,129,92,43,129]
const STOCK_KEYS=["id","kind","left","owner","pos","source"]
const NEW_IRON=Vector2i(0,-21)
var errors:Array[String]=[]
var report:Dictionary={"schema":"vc-r102-six-fair-fronts-native-proof/1","pass":false,"actual_render":false,"actual_web_wire":false,"fixture_grants":false,"direct_state_mutation":false}
func _initialize():call_deferred("run")
func check(condition:bool,why:String)->bool:
 if not condition:errors.append(why);printerr("FAIL ",why)
 return condition
func finish():
 report["failures"]=errors;report["pass"]=errors.is_empty()
 print("R102_SIX_FAIR_FRONTS_NATIVE_PROOF ",JSON.stringify(report))
 quit(0 if errors.is_empty() else 1)
func run():
 var start:Dictionary=Entry.start(Scope.PRESET,6,2)
 if not check(start.get("ok",false),"native fresh entry: "+str(start.get("error",""))):finish();return
 var g=start.model;var ai=start.bot;var m=g.map
 report["model"]=g.open_identity;report["geometry"]=m.mirror_layout_id;report["profile"]=Scope.PROFILE;report["preset"]=Scope.PRESET;report["development_profile"]=g.development_profile
 if not check(Scope.controller(g,ai) and Scope.PROFILE=="vc-r102-parallel-fronts-balanced-six/1" and Scope.PRESET=="parallel_fronts_6p_balanced_private_r102_v1" and g.open_identity=="v102_parallel_fronts_equal_neutral_model_v1" and m.mirror_layout_id=="v102_parallel_fronts_equal_neutral_geometry_v1" and g.development_profile=="v102_parallel_fronts_equal_neutral_model_profile_v1","exact new private native scope"):finish();return
 if not check(m.candidate_ready and m.hex and m.radius==168 and m.width==337 and g.players.size()==6 and g.stock.size()==109 and g.satellite_fields.size()==49 and g.outposts.size()==7 and g.flag_stock_cells.size()==49,"actual 337 axial map and 60 home+49 neutral inventory"):finish();return
 if not check(g.ticks==0 and g.winner<0 and g.people.size()==54 and g.sites.is_empty() and g.blockers.is_empty(),"ordinary native untouched opening"):finish();return
 var old:Dictionary=Entry.start("parallel_fronts_6p_private_r46_v1",6,2)
 check(not old.get("ok",false),"old identity fails closed")
 report["older_preset_rejected"]=not old.get("ok",false)
 var flags:Array=[];var by_center:Dictionary={};var ids:Dictionary={};var wire_shape:=true
 for j:int in g.outposts.size():
  var f:Dictionary=g.outposts[j];var sums:Array=[0,0,0]
  check(f.owner==-1 and f.hp==0. and f.stocks.size()==7,"flag %d ordinary neutral state + seven nodes"%j)
  for id:int in f.stocks:
   if not check(id>=60 and id<g.stock.size() and not ids.has(id) and g.satellite_fields.has(id),"flag %d unique actual stock"%j):finish();return
   ids[id]=true
   var row:Dictionary=g.stock[id]
   var keys:Array=row.keys();keys.sort()
   wire_shape=wire_shape and keys==STOCK_KEYS and row.id==id and row.pos is Vector2i and row.kind is int and row.left is int and row.owner is int and row.source is int
   if not check(row.kind in [0,1,2] and row.owner==-1 and row.source==j and row.left>0 and g.flag_stock_cells.get(row.pos,-1)==id,"actual finite stock source contract"):finish();return
   sums[row.kind]+=row.left
   var field:Dictionary=g.satellite_fields[id]
   if not check(field.center==row.pos and field.proposed_outer_flag==j and field.kind==row.kind and field.amount==row.left and field.radius==1 and m.stock_mask.has(row.pos),"actual native satellite source identity"):finish();return
   var cells:Array=m.stock_mask[row.pos]
   check(cells.size()==7 and cells.all(func(c):return not m.can_walk(c) and not m.artery_cells.has(c) and not m.district_cells.any(func(home):return home.has(c))),"real seven-cell neutral stock outside roads and homes")
   by_center[row.pos]=row
  check(sums==[230,260,85],"equal flag %d material totals"%j)
  flags.append({"flag":j,"actual_stock_count":f.stocks.size(),"actual_totals":sums})
 check(wire_shape and ids.size()==49,"same ordinary native stock row fields for existing resource wire; renderer not exercised")
 for at:Vector2i in by_center:
  var other:Vector2i=Vector2i(-at.x,at.x+at.y)
  var row:Dictionary=by_center[at]
  if not check(by_center.has(other),"actual mirrored neutral stock position"):finish();return
  var pair:Dictionary=by_center[other]
  check(row.kind==pair.kind and row.left==pair.left and row.source==pair.source,"actual mirrored neutral stock amount and flag")
 var extra:int=int(g.flag_stock_cells.get(NEW_IRON,-1))
 if not check(extra==108 and by_center.has(NEW_IRON),"new central finite iron appended, old node IDs unchanged"):finish();return
 var iron:Dictionary=g.stock[extra]
 check(iron.kind==2 and iron.left==65 and iron.owner==-1 and iron.source==0 and Vector2i(-NEW_IRON.x,NEW_IRON.x+NEW_IRON.y)==NEW_IRON and not g._visible(0,NEW_IRON),"new true neutral mirror-axis iron, not hidden resource reveal")
 report["actual_flag_totals"]=flags;report["actual_new_iron"]={"id":extra,"cell":[iron.pos.x,iron.pos.y],"kind":iron.kind,"left":iron.left,"owner":iron.owner,"source_flag":iron.source,"human_current_visible":g._visible(0,iron.pos)}
 report["actual_stock_wire_input_shape_unchanged"]=wire_shape
 var seats:Array=[]
 for seat:int in 6:
  var p:Dictionary=g.players[seat]
  var totals:Array=[0,0,0]
  for id:int in p.stocks:
   var row:Dictionary=g.stock[id]
   check(row.owner==seat and row.source==-1,"owned opening resource")
   totals[row.kind]+=row.left
  check(p.bank==[115,110,24] and p.deposited==[0,0,0] and p.worker_ids.size()==7 and p.troop_ids.size()==2 and p.stocks.size()==10 and totals==[660,840,240] and p.hp==g.HOME_HP and p.worker_ready==0,"equal real native starting bank/roster/stock/health seat %d"%seat)
  if seat>0:check(ai._selected(seat),"actual native AI scope seat %d"%seat)
  var steps:PackedInt32Array=m.distances_from(p.entry)
  var actual_flag_steps:Array=[]
  for f:Dictionary in g.outposts:actual_flag_steps.append(steps[m.index(f.pos)])
  check(actual_flag_steps==EXPECTED_FLAG_STEPS[seat],"actual map BFS flag distances seat %d"%seat)
  var contact_min:=2147483647
  for c:Vector2i in g.satellite_contacts(extra):
   if m.can_walk(c) and steps[m.index(c)]>=0:contact_min=mini(contact_min,steps[m.index(c)])
  check(contact_min==EXPECTED_EXTRA_STEPS[seat],"actual extra iron contact distance seat %d"%seat)
  var route_lengths:Array=[];var route_ids:Array=[];var route_totals:Array=[0,0,0]
  for path:Array in m.artery_paths[seat]:
   route_lengths.append(path.size()-1)
   var id:int=m.neutral.find(path[-1]);route_ids.append(id)
   check(m.area(path[-1],1).all(func(c):return m.can_walk(c) and m.artery_cells.has(c)),"actual route endpoint and protected width")
   for stock_id:int in g.outposts[id].stocks:
    var row:Dictionary=g.stock[stock_id];route_totals[row.kind]+=row.left
  check(route_lengths==[46,65,70] and route_totals==[690,780,255],"actual equal authored three route target stock totals")
  var home:Dictionary=m.district_cells[seat];var after:Dictionary=home.duplicate();var used:Dictionary={}
  var reached:Dictionary=m.spacious_reach(p.entry,home)
  for center:Vector2i in m.seats[seat].yards:
   for c:Vector2i in m.area(center,m.yard_radius):
    check(not used.has(c) and home.has(c) and g._free(c) and not m.artery_cells.has(c) and not c in m.home_muster_cells[seat],"actual free suggested yard square/hex cells")
    used[c]=true;after.erase(c)
  var remaining:Dictionary=m.spacious_reach(p.entry,after)
  check(home.size()==3279 and reached.size()==3065 and used.size()==366 and remaining.size()==2699,"actual same native home and six-yard reach")
  for id:int in p.stocks:check(m.area(g.stock[id].pos,3).any(func(c):return remaining.has(c)),"actual native home resource remains reachable")
  seats.append({"seat":seat,"team":p.team,"actual_bank":p.bank,"actual_home_stock_totals":totals,"workers":p.worker_ids.size(),"troops":p.troop_ids.size(),"actual_flag_bfs_steps":actual_flag_steps,"actual_routes":route_lengths,"actual_route_flags":route_ids,"actual_three_route_stock_total":route_totals,"actual_extra_iron_contact_steps":contact_min,"actual_reached_home":reached.size(),"actual_six_yard_cells":used.size(),"actual_reached_after_yards":remaining.size()})
 report["actual_seats"]=seats;report["actual_neutral_stock_count"]=ids.size();report["actual_total_stock_count"]=g.stock.size();report["actual_ticks"]=g.ticks
 check(g.ticks==0 and g.sites.is_empty(),"no fixture commands or elapsed simulation")
 finish()
