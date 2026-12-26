extends SceneTree
const Model=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const Template=preload("res://frontier_v23_crossroads_riverwood_initial.gd")
const Base=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
const NewCodec=preload("res://frontier_v23_crossroads_riverwood_match_checkpoint.gd")
const OldCodec=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const Geometry=preload("res://frontier_riverwood_geometry_v1.gd")
const HOUSES:={2:[[59,-8],[-59,8]],4:[[66,9],[9,66],[-66,-9],[-9,-66]],6:[[77,13],[13,77],[-77,90],[-77,-13],[-13,-90],[77,-90]]}
var checks:=0
var failures:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R211 HOLD ",msg)
 return ok
func emit(out:String,r:Dictionary):
 r.checks=checks;r.failures=failures
 var f:=FileAccess.open(out,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify(r,"  ",true));f.close();print("R211 ",JSON.stringify({"n":r.seats,"stage":r.stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func xy(c:Vector2i)->Array:return [c.x,c.y]
func digest(g)->String:
 return JSON.stringify([g.ticks,g.players,g.people,g.stock,g.outposts,g.sites,g.blockers,g.map.solid,g.map.static_solid,g.map.stock_mask,g.map.stock_cover,g.map.pond_cells,g.map.highland_cells,g.map.artery_paths,g.map.crossroads_ridges],"",true).sha256_text()
func current_audit(g,seat:int)->Dictionary:
 var counts:=[0,0,0,0];var mismatch:=0;var forbidden:=0
 for i:int in g.map.width*g.map.width:
  var c:Vector2i=g.map.decode(i)
  var value:int=g.riverwood_current_terrain_kind(seat,c)
  var allowed:bool=g.map.distance(c)<g.map.radius and g._visible(seat,c)
  var target:int=(2 if g.map.pond_cells.has(c) else (3 if g.map.highland_cells.has(c) else 1)) if allowed else 0
  if target!=value:mismatch+=1
  if not allowed and value!=0:forbidden+=1
  counts[value]+=1
 return {"counts":counts,"mismatch":mismatch,"hidden_leaks":forbidden}
func run():
 var n:=int(OS.get_environment("VC_N"));var out:=OS.get_environment("VC_OUT")
 if n not in [2,4,6] or DisplayServer.get_name()!="headless" or not out.is_absolute_path() or FileAccess.file_exists(out):quit(2);return
 var base=Base.fresh(n);var g=Model.new()
 var ok:=g.setup(n,"grand_estates_realm","stronghold","belt","plain",Model.VALLEY_COMPACT_HALL_COMBAT,0,Model.RIVER_PROFILE,Model.RIVER_IDS[n])
 var r:Dictionary={"schema":"vc-r211-actual-riverwood-typed-model-codec/1","seats":n,"stage":"actual_setup","public":false,"new_product_menu":false,"new_AI_session":false,"setup_failure":g.riverwood_failure}
 if not ck(base!=null and ok and g.riverwood_enabled(),"exact separately typed geometry model constructed"):emit(out,r);return
 var old:=digest(base);var row:Dictionary=Geometry.LAYOUTS[n];r.geometry_receipt=g.riverwood_receipt
 ck(g.players==base.players and g.outposts==base.outposts and g.satellite_fields==base.satellite_fields and g.map.artery_paths==base.map.artery_paths and g.map.artery_cells==base.map.artery_cells,"exact original player bank/roster/jobs/path/finite neutral fields and three routes at opening")
 r.initial_repaths=g.initial_repath_receipts
 var repaths:Dictionary={}
 for e:Dictionary in g.initial_repath_receipts:repaths[e.id]=e
 ck((n==4 and repaths.size()>0) or (n!=4 and repaths.is_empty()),"only actual 4P blocked route needs ordinary original gather reissue")
 for id:int in g.people:
  var a:Dictionary=g.people[id];var before:Dictionary=base.people[id]
  if repaths.has(id):
   var xa:Dictionary=a.duplicate(true);var xb:Dictionary=before.duplicate(true);xa.erase("goal");xa.erase("path");xb.erase("goal");xb.erase("path")
   ck(xa==xb and before.path.any(func(c):return not g._free(c)) and a.path.all(func(c):return g._free(c)) and a.job==before.job and a.pos==before.pos,"actual ordinary repath only, all original non-route actor authority exact")
  else:ck(a==before,"unaffected original actor state byte exact")
 var route_lengths:Array=[]
 for player:Dictionary in g.players:
  route_lengths.append(player.worker_ids.map(func(id):return g.people[id].path.size()))
 r.initial_actual_worker_path_lengths=route_lengths
 if n==4:
  for i:int in range(1,n):ck(route_lengths[i]==route_lengths[0],"actual symmetric opening path lengths on new geometry")
 var targets:Dictionary={}
 for item:Dictionary in row.moved:targets[item.id]=Vector2i(item.new[0],item.new[1])
 for p:Dictionary in g.stock:
  var prior:Dictionary=base.stock[p.id]
  ck(p.id==prior.id and p.kind==prior.kind and p.left==prior.left and p.owner==prior.owner and p.source==prior.source and p.pos==targets.get(p.id,prior.pos),"actual original stock identity and finite amount, only measured relocation")
  if targets.has(p.id):ck(g.map.stock_mask[p.pos].size()==(19 if g.map.hex else 25),"actual new genuine finite timber physical footprint")
 var water:=Geometry.cells(row.water);var relief:=Geometry.cells(row.relief)
 ck(g.map.pond_cells.size()==water.size() and g.map.highland_cells.size()==relief.size(),"actual authoritative terrain types equal measured source")
 for c:Vector2i in water:ck(g.map.pond_cells.has(c) and not g.map.can_walk(c),"actual water is physically impassable")
 for c:Vector2i in relief:ck(g.map.highland_cells.has(c) and g.map.crossroads_ridges.has(c) and not g.map.can_walk(c),"actual relief is physically impassable")
 var count:=0
 for i:int in g.map.width*g.map.width:
  if g.map.can_walk(g.map.decode(i)):count+=1
 ck(count==row.open,"exact measured total real walkable cells")
 var current:=current_audit(g,0);r.current_initial=current
 ck(current.mismatch==0 and current.hidden_leaks==0,"current-only terrain codes expose no hidden water or relief")
 var new:=NewCodec.new();var old_codec:=OldCodec.new()
 var original:Dictionary=old_codec.save_model(base);var opening:Dictionary=new.save_model(g)
 if not ck(original.ok and opening.ok,"both genuine old and new standalone strict model saves: "+str(opening.get("error",""))):emit(out,r);return
 ck(not old_codec.save_model(g).ok and not new.save_model(base).ok and not old_codec.restore_model(opening.text).ok and not new.restore_model(original.text).ok,"both strict old/new models and envelopes mutually reject")
 var restored:Dictionary=new.restore_model(opening.text)
 if not ck(restored.ok and restored.model.get_script()==Model and new._source_compare(restored.model,g,false).ok,"actual new standalone strict opening reconstruction and exact source"):emit(out,r);return
 r.opening_save_sha256=opening.text.sha256_text();r.old_save_sha256=original.text.sha256_text()
 r.stage="ordinary_paid_house_and_relocated_timber"
 var receipts:Array=[];var orders:Array=[];var movers:Array=[]
 var on_deposit:Callable=func(seat:int,w:int,k:int,amt:int,origin:int):
  if w in movers and k==1:receipts.append({"seat":seat,"worker":w,"kind":k,"amount":amt,"tick":g.ticks})
 g.resource_deposited.connect(on_deposit)
 for p:Dictionary in g.players:
  var seat:int=p.seat;var local:Array=HOUSES[n][seat];var center:=Vector2i(local[0],local[1]);var before:Array=g.bank(seat);var builder:int=p.worker_ids[6]
  var built:bool=g.build_open(seat,builder,"housing",center)
  ck(built and g.bank(seat)==[before[0],before[1]-45,before[2]],"actual equal paid house on measured open geometry")
  var worker:int=p.worker_ids[5];var id:int=p.stocks[6]
  movers.append(worker)
  var accepted:bool=g.gather(seat,worker,id)
  ck(accepted,"actual ordinary gather relocated finite timber")
  orders.append({"seat":seat,"builder":builder,"worker":worker,"stock":id,"stock_cell":xy(g.stock[id].pos),"before":before,"after":g.bank(seat)})
 if not failures.is_empty():g.resource_deposited.disconnect(on_deposit);on_deposit=Callable();emit(out,r);return
 # A real troop sees water only after ordinary source pathing moves it.
 var scout:int=g.players[0].troop_ids[0];var options:Array=[]
 for c:Vector2i in water:
  for q:Vector2i in g.map.area(c,2):
   if not g._free(q):continue
   options.append({"water":c,"contact":q,"step":g.map.distance(g.players[0].entry-q)})
 options.sort_custom(func(a,b):return a.step<b.step)
 var mark:Dictionary={}
 for o:Dictionary in options:
  if g.riverwood_current_terrain_kind(0,o.water)!=0:continue
  if g.order_move(0,scout,o.contact):mark=o;break
 if not ck(not mark.is_empty(),"actual ordinary scout route toward initially hidden water"):g.resource_deposited.disconnect(on_deposit);on_deposit=Callable();emit(out,r);return
 var saw:=false
 for j:int in 1600:
  if g.riverwood_current_terrain_kind(0,mark.water)==2:saw=true
  if saw and g.sites.all(func(s):return s.done) and receipts.size()>=n and movers.all(func(id):return receipts.any(func(e):return e.worker==id)):break
  g.advance_ticks(1)
 g.resource_deposited.disconnect(on_deposit);on_deposit=Callable()
 r.scout={"water":xy(mark.water),"actual_pos":xy(g.people[scout].pos),"visible":saw};r.paid=orders;r.delivery_receipts=receipts;r.ticks=g.ticks
 ck(saw and g.sites.size()==n and g.sites.all(func(s):return s.done and s.hp==180.0),"actual water discovered by scout and paid house physically completed")
 for o:Dictionary in orders:
  ck(receipts.any(func(e):return e.seat==o.seat and e.worker==o.worker and e.amount>0) and g.stock[o.stock].left<base.stock[o.stock].left,"actual finite relocated wood loaded/delivered by each seat")
  var p:Dictionary=g.players[o.seat];var b:Array=base.players[o.seat].bank
  ck(g.bank(o.seat)==[b[0]+p.deposited[0],b[1]+p.deposited[1]-45,b[2]+p.deposited[2]],"actual earned economy and genuine paid ledger")
 var after:=current_audit(g,0);r.current_after=after
 ck(after.mismatch==0 and after.hidden_leaks==0 and after.counts[2]>0,"actual newly currently visible water code2 and no hidden terrain leak")
 r.stage="strict_new_codec_after_real_commands"
 var earned:Dictionary=new.save_model(g)
 if not ck(earned.ok,"strict new standalone save after real paid/gather/scout: "+str(earned.get("error",""))):emit(out,r);return
 var cold:Dictionary=new.restore_model(earned.text)
 if not ck(cold.ok and new._source_compare(cold.model,g,false).ok,"strict new cold model exact geometry+paid+gather state"):emit(out,r);return
 r.earned_save_sha256=earned.text.sha256_text()
 for j:int in 120:
  g.advance_ticks(1);cold.model.advance_ticks(1)
 ck(digest(cold.model)==digest(g),"actual deterministic future continuation120 ticks exact")
 ck(digest(base)==old and old_codec.save_model(base).text==original.text,"original default model and old strict bytes remain immutable")
 r.stage="actual_terminal";r.future_tick=g.ticks
 emit(out,r)
