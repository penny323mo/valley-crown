extends "res://frontier_v17_civic_crossroads_timber_match.gd"
## New exact optional geometry model. No old model/layout or saves modified.
## Known existing Timber/AI internal policy contract remains unchanged, but
## this new script/identity can only be constructed using the new explicit IDs.
const RiverGeometry=preload("res://frontier_riverwood_geometry_v1.gd")
const RIVER_PROFILE:="v23_crossroads_riverwood_model_v1"
const RIVER_VARIANT:="crossroads_riverwood_v1"
const RIVER_IDS:={2:"v23_crossroads_riverwood_2p_v1",4:"v23_crossroads_riverwood_4p_v1",6:"v23_crossroads_riverwood_6p_v1"}
var riverwood_identity:=""
var riverwood_receipt:=""
var riverwood_failure:=""
var initial_repath_receipts:Array=[] # actual setup diagnostics only, never decision input
func riverwood_enabled()->bool:
 return get_script().resource_path=="res://frontier_v23_crossroads_riverwood_match.gd" and riverwood_identity==RIVER_IDS.get(players.size(),"") and not riverwood_identity.is_empty() and riverwood_receipt==RiverGeometry.LAYOUTS[players.size()].receipt_sha256 and roster_enabled() and not map.pond_cells.is_empty() and not map.highland_cells.is_empty()
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
 riverwood_identity="";riverwood_receipt="";riverwood_failure="";initial_repath_receipts.clear()
 if not RIVER_IDS.has(count) or requested_development!=RIVER_PROFILE or requested_layout_identity!=RIVER_IDS[count] or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
 # Ordinary parent allocates proven initial roster, stock IDs, flags and
 # rules, then only this separate new model applies the measured geometry.
 if not super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[count]):riverwood_failure="ordinary base rejected";return false
 var row:Dictionary=RiverGeometry.LAYOUTS[count]
 if not _apply_river_geometry(row):return false
 riverwood_identity=requested_layout_identity;riverwood_receipt=row.receipt_sha256;deployment_dirty=true
 return riverwood_enabled()
func _geometry_fail(reason:String,detail:Variant=null)->bool:
 riverwood_failure=reason+" "+str(detail)
 print("R211C_ACTUAL_SETUP_HOLD ",riverwood_failure)
 return false
func _apply_river_geometry(row:Dictionary)->bool:
 var clear:=RiverGeometry.cells(row.clear);var block:=RiverGeometry.cells(row.block);var water:=RiverGeometry.cells(row.water);var relief:=RiverGeometry.cells(row.relief)
 if clear.size()!=row.clear.count or block.size()!=row.block.count or water.size()!=row.water.count or relief.size()!=row.relief.count or row.moved.size()!=4*players.size():return _geometry_fail("measured coordinate bytes/length",[clear.size(),block.size(),water.size(),relief.size(),row.moved.size()])
 var old_solid:PackedByteArray=map.solid.duplicate();var targets:Dictionary={};var old_centers:Dictionary={};var new_masks:Dictionary={}
 for item:Dictionary in row.moved:
  var id:int=item.id;var old:=Vector2i(item.old[0],item.old[1]);var target:=Vector2i(item.new[0],item.new[1])
  if id<0 or id>=stock.size() or targets.has(id) or old_centers.has(old) or stock[id].kind!=1 or stock[id].left!=item.amount or stock[id].pos!=old or stock[id].source!=-1:return _geometry_fail("original stock identity",[id,old,target,item])
  var owner:int=stock[id].owner
  if owner<0 or owner>=players.size():return _geometry_fail("source owner out of range",[id,owner])
  var i:int=players[owner].stocks.find(id)
  if i<6 or i>9 or map.seats[owner].resources[i].cell!=old:return _geometry_fail("original physical stock slot",[id,owner,i,old])
  if map.stock_mask.get(old,[]).size()!=(19 if map.hex else 25) or map.distance(target)>=map.radius-2:return _geometry_fail("original mask size or new center bounds",[id,old,target,map.stock_mask.get(old,[]).size()])
  for c:Vector2i in map.stock_mask[old]:
   if map.static_solid[map.index(c)]!=0 or int(map.stock_cover.get(map.index(c),0))!=1:return _geometry_fail("old unique physical stock collision",[id,c,map.static_solid[map.index(c)],map.stock_cover.get(map.index(c),0)])
  targets[id]={"old":old,"new":target,"owner":owner,"slot":i};old_centers[old]=true
  if new_masks.has(target):return _geometry_fail("duplicate new stock center",target)
  new_masks[target]=map.area(target,2)
 for old:Vector2i in old_centers:map.stock_mask.erase(old)
 for new:Vector2i in new_masks:
  if map.stock_mask.has(new):return _geometry_fail("unchanged stock center overlaps new",new)
  map.stock_mask[new]=new_masks[new]
 for id:int in targets:
  var item:Dictionary=targets[id]
  stock[id].pos=item.new;map.seats[item.owner].resources[item.slot].cell=item.new
 # All exact candidate released cells and new static classification from
 # native geometry evidence; no arbitrary path/map changes outside this set.
 for c:Vector2i in clear:
  if map.distance(c)>=map.radius or old_solid[map.index(c)]!=1 or blockers.has(c):return _geometry_fail("invalid original released collision",[c,old_solid[map.index(c)],blockers.has(c)])
  map.static_solid[map.index(c)]=0
 for c:Vector2i in water:
  if map.distance(c)>=map.radius or map.artery_cells.has(c) or blockers.has(c):return _geometry_fail("water collides with real route or blockers",[c,map.artery_cells.has(c),blockers.has(c)])
  map.static_solid[map.index(c)]=1
 for c:Vector2i in relief:
  if map.distance(c)>=map.radius or map.artery_cells.has(c) or blockers.has(c) or c in water:return _geometry_fail("relief collides with real route/water/blockers",[c,map.artery_cells.has(c),blockers.has(c),c in water])
  map.static_solid[map.index(c)]=1;map.highland_cells[c]=true;map.crossroads_ridges[c]=true
 # Exact old physical terrain plus new water component IDs, all impassable.
 var remaining:Dictionary={}
 for c:Vector2i in water:remaining[c]=true
 var sizes:Array=[]
 var dirs:Array=map.HEX_DIRS if map.hex else map.SQUARE_DIRS
 while not remaining.is_empty():
  var first:Vector2i=remaining.keys()[0];remaining.erase(first);var points:Array[Vector2i]=[first];var at:=0
  while at<points.size():
   var p:Vector2i=points[at];at+=1
   for d:Vector2i in dirs:
    var c:=p+d
    if not remaining.has(c):continue
    remaining.erase(c);points.append(c)
  var component:int=sizes.size();sizes.append(points.size())
  var sum:=Vector2.ZERO
  for c:Vector2i in points:sum+=Vector2(c);map.pond_cells[c]=component
  var mid:=sum/points.size();points.sort_custom(func(a,b):return Vector2(a).distance_squared_to(mid)<Vector2(b).distance_squared_to(mid) or (Vector2(a).distance_squared_to(mid)==Vector2(b).distance_squared_to(mid) and (a.y<b.y or (a.y==b.y and a.x<b.x))))
  map.pond_centers.append(points[0])
 sizes.sort()
 if sizes!=row.water_components:return _geometry_fail("water component sizes",[sizes,row.water_components])
 # Rebuild the ordinary stock collision reference counts from existing
 # physical masks, not a painted tree collider. All stock quantities exact.
 map.stock_cover.clear();map.solid=map.static_solid.duplicate()
 for center:Vector2i in map.stock_mask:
  for c:Vector2i in map.stock_mask[center]:
   var k:int=map.index(c);map.stock_cover[k]=int(map.stock_cover.get(k,0))+1;map.solid[k]=1
 var expected:PackedByteArray=old_solid.duplicate()
 for c:Vector2i in clear:expected[map.index(c)]=0
 for c:Vector2i in block:expected[map.index(c)]=1
 if map.solid!=expected:
  var mismatch:Array=[];var count:=0
  for j:int in expected.size():
   if map.solid[j]==expected[j]:continue
   count+=1
   if mismatch.size()<20:mismatch.append([map.decode(j),int(map.solid[j]),int(expected[j]),int(map.static_solid[j]),int(map.stock_cover.get(j,0))])
  return _geometry_fail("exact physical collision array mismatch",[count,mismatch])
 for a:Dictionary in people.values():
  if not _free(a.pos):return _geometry_fail("initial actual actor cell blocked",[a.id,a.pos])
  var blocked_path:Array=a.path.filter(func(c):return not _free(c))
  if blocked_path.is_empty():continue
  # Actual R211c 4P worker7 seat0 original job3 had old path through
  # newly relocated real timber. Reissue only that same rotated opening
  # gather job from pristine actual actor position, using ordinary API.
  var p:Dictionary=players[a.seat]
  if players.size()!=4 or a.kind!="worker" or a.mode!="gather" or a.cargo!=0 or ticks!=0 or p.worker_ids.find(a.id)!=6 or p.stocks.find(a.job)!=3:return _geometry_fail("unqualified initial blocked path",[a.id,a.seat,a.kind,a.job,blocked_path])
  var before:Dictionary=a.duplicate(true);var bank_before:Array=bank(a.seat);var job:int=a.job
  if not gather(a.seat,a.id,job):return _geometry_fail("ordinary original gather repath rejected",[a.id,a.seat,job])
  var after:Dictionary=a.duplicate(true);before.erase("goal");before.erase("path");after.erase("goal");after.erase("path")
  if before!=after or bank(a.seat)!=bank_before or ticks!=0 or not a.path.all(func(c):return _free(c)) or not _free(a.goal):return _geometry_fail("ordinary repath altered unrelated authority",[a.id,a.seat,job])
  initial_repath_receipts.append({"id":a.id,"seat":a.seat,"job":job,"blocked_old":blocked_path,"actual_new_steps":a.path.size(),"actual_new_goal":a.goal,"same_original_job":true})
 for p:Dictionary in players:
  if not _open_routes_survive(p.entry,p.seat):return _geometry_fail("actual complete route guard",[p.seat,p.entry])
 return true
# Renderer authority: retain existing current-visibility check. Hidden
# terrain is 0, not a water/ridge hint. Current visible geometry is real.
func riverwood_current_terrain_kind(seat:int,c:Vector2i)->int:
 if not riverwood_enabled() or seat<0 or seat>=players.size() or map.distance(c)>=map.radius or not _visible(seat,c):return 0
 if map.pond_cells.has(c):return 2
 if map.highland_cells.has(c):return 3
 return 1
