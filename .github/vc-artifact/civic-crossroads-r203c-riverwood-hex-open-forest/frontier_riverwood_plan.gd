extends RefCounted
## Pure research planner of a new optional Riverwood layout from an actual
## immutable typed Crossroads opener. NEVER mutates the supplied game/map.
## Proposed topology is NOT a playable map until a separate typed model/codec.
const ROLES:=["housing","barracks","stable","market","farm","woodlot","siege_workshop","watchtower"]
static func gate(m,p:Vector2i)->int:
 var k:=mini(absi(p.x),absi(p.y))
 return mini(k,absi(p.x+p.y)) if m.hex else k
static func walk(g,p:Vector2i,clear:Dictionary={},block:Dictionary={})->bool:
 if g.map.distance(p)>=g.map.radius or g.blockers.has(p) or block.has(p):return false
 return clear.has(p) or g.map.can_walk(p)
static func shortest(g,start:Vector2i,clear:Dictionary={},block:Dictionary={})->PackedInt32Array:
 var m=g.map;var d:=PackedInt32Array();d.resize(m.width*m.width);d.fill(-1)
 if not walk(g,start,clear,block):return d
 var q:=PackedInt32Array([m.index(start)]);d[q[0]]=0;var i:=0
 var dirs:Array=m.HEX_DIRS if m.hex else m.SQUARE_DIRS
 while i<q.size():
  var at:int=q[i];i+=1
  for delta:Vector2i in dirs:
   var c:Vector2i=m.decode(at)+delta
   if not walk(g,c,clear,block):continue
   var k:int=m.index(c)
   if d[k]>=0:continue
   d[k]=d[at]+1;q.append(k)
 return d
static func budget(g,seat:int)->Array:
 var a:=[0,0,0]
 for id:int in g.players[seat].stocks:
  var p:Dictionary=g.stock[id];a[p.kind]+=p.left
 return a
static func add_area(m,target:Dictionary,p:Vector2i,r:int):
 for c:Vector2i in m.area(p,r):target[c]=true
static func protected(g,include_home:bool)->Dictionary:
 var m=g.map;var h:Dictionary={}
 for c:Vector2i in m.artery_cells:add_area(m,h,c,1)
 for p:Dictionary in g.players:
  add_area(m,h,p.keep,5);add_area(m,h,p.entry,m.yard_radius+2)
  for c:Vector2i in m.seats[p.seat].yards:add_area(m,h,c,m.yard_radius+1)
  for id:int in p.worker_ids:add_area(m,h,g.people[id].pos,1)
  for id:int in p.troop_ids:add_area(m,h,g.people[id].pos,1)
 for flag:Dictionary in g.outposts:add_area(m,h,flag.pos,m.yard_radius+3)
 for pile:Dictionary in g.stock:add_area(m,h,pile.pos,3)
 if include_home:
  for district:Dictionary in g.home_survey:
   for c:Vector2i in district:h[c]=true
 return h
static func role_legal(g,seat:int,kind:String,c:Vector2i,clear:Dictionary,block:Dictionary)->bool:
 # Deliberately conservative spatial candidate measure, not actual paid
 # build acceptance (age/cap/worker/payment/path reservation are separate).
 var m=g.map;var home:Dictionary=g.home_survey[seat]
 if not home.has(c) or not g._visible(seat,c) or not walk(g,c,clear,block):return false
 for flag:Dictionary in g.outposts:
  if m.distance(c-flag.pos)<=m.yard_radius+2:return false
 var footprint:Array=g.site_footprint(kind,c)
 for p:Vector2i in footprint:
  if not home.has(p) or not g._visible(seat,p) or not walk(g,p,clear,block) or m.artery_cells.has(p):return false
  for a:Dictionary in g.people.values():
   if a.hp>0.0 and a.pos==p:return false
 for player:Dictionary in g.players:
  if m.distance(c-player.entry)<=m.yard_radius+1 and (player.seat!=seat or not g._clears_home_drive(player,footprint)):return false
 return g.site_contact(kind,c).any(func(p):return home.has(p) and walk(g,p,clear,block))
static func home_delta(g,seat:int,clear:Dictionary,block:Dictionary)->Dictionary:
 var m=g.map;var changed:Dictionary={};var result:Dictionary={}
 for p:Vector2i in clear:changed[p]=true
 for p:Vector2i in block:changed[p]=true
 var home:Dictionary=g.home_survey[seat];var cells_delta:=0
 for p:Vector2i in changed:
  if home.has(p):cells_delta+=int(walk(g,p,clear,block))-int(g._free(p))
 result["walkable_home_delta"]=cells_delta
 for kind:String in ROLES:
  if not g.role_masks.has(kind):continue
  var reach:=1
  for p:Vector2i in g.role_masks[kind]:reach=maxi(reach,m.distance(p)+1)
  var centers:Dictionary={}
  for p:Vector2i in changed:
   if not home.has(p):continue
   for c:Vector2i in m.area(p,reach):
    if home.has(c):centers[c]=true
  var delta:=0
  for c:Vector2i in centers:delta+=int(role_legal(g,seat,kind,c,clear,block))-int(role_legal(g,seat,kind,c,{},{}))
  result[kind]=delta
 return result
static func forest(g)->Dictionary:
 var m=g.map;var n:int=g.players.size();var old:Dictionary={};var moving:Dictionary={};var old_cells:Dictionary={}
 for player:Dictionary in g.players:
  if player.stocks.size()!=10:return {}
  for i:int in range(6,10):
   var id:int=player.stocks[i];var p:Dictionary=g.stock[id]
   if p.kind!=1 or p.left!=140 or p.owner!=player.seat or p.source!=-1:return {}
   var cells:Array=m.stock_mask.get(p.pos,[])
   if cells.size()!=(19 if m.hex else 25):return {}
   moving[id]=true;old[id]=p.pos
   for c:Vector2i in cells:
    if m.static_solid[m.index(c)]!=0 or int(m.stock_cover.get(m.index(c),0))!=1 or g.blockers.has(c):return {}
    old_cells[c]=true
 # All unchanged genuine stock masks and contacts protected; moving old
 # cells may be released, but roads/AI building yards/muster strip stay clear.
 var h:Dictionary={}
 for c:Vector2i in m.artery_cells:add_area(m,h,c,1)
 for player:Dictionary in g.players:
  add_area(m,h,player.keep,5);add_area(m,h,player.entry,m.yard_radius+2)
  for c:Vector2i in m.seats[player.seat].yards:add_area(m,h,c,m.yard_radius+1)
 for p:Dictionary in g.people.values():add_area(m,h,p.pos,1)
 for flag:Dictionary in g.outposts:add_area(m,h,flag.pos,m.yard_radius+3)
 for pile:Dictionary in g.stock:
  if not moving.has(pile.id):add_area(m,h,pile.pos,3)
 var base:int=18 if n==2 else (21 if n==4 else 25)
 # 4 actual rear timber pockets in an edge-connected 2x2 forest, using
 # exact original stock radii and per-seat identities. Search bounded.
 var attempts:=0
 for rx:int in [base,base-4,base+3,base-7,base+6]:
  for dz:int in [0,-5,5,-10,10]:
   # Actual prior hex diagnostic 36 unreachable rear cells = 6
   # cells enclosed per seat by radius-two 2x2 hex rhombus. Use open
   # connected chains/hooks instead of a closed resource loop.
   var shapes:Array=[0,1,2,3,4,5] if m.hex else [0,1]
   for stagger:int in shapes:
    attempts+=1
    var offsets:Array=[Vector2i(rx-3,dz-3),Vector2i(rx-3,dz+2),Vector2i(rx+2,dz-3-stagger),Vector2i(rx+2,dz+2-stagger)]
    if m.hex:
     if stagger==2:offsets=[Vector2i(rx-3,dz-3),Vector2i(rx-3,dz+2),Vector2i(rx+2,dz-5),Vector2i(rx+2,dz-10)]
     elif stagger==3:offsets=[Vector2i(rx-6,dz-3),Vector2i(rx-6,dz+2),Vector2i(rx-1,dz-6),Vector2i(rx+4,dz-9)]
     elif stagger==4:offsets=[Vector2i(rx-3,dz-5),Vector2i(rx-3,dz),Vector2i(rx-3,dz+5),Vector2i(rx+2,dz-8)]
     elif stagger==5:offsets=[Vector2i(rx-6,dz-2),Vector2i(rx-6,dz+3),Vector2i(rx-1,dz-4),Vector2i(rx+4,dz-6)]
    var new_cells:Dictionary={};var positions:Dictionary={};var ok:=true
    for player:Dictionary in g.players:
     for i:int in 4:
      var id:int=player.stocks[i+6]
      var center:Vector2i=player.keep+m.seat_local(offsets[i],player.seat)
      if m.distance(center)>m.radius-5:ok=false;break
      positions[id]=center
      for c:Vector2i in m.area(center,2):
       if h.has(c) or new_cells.has(c) or not walk(g,c,old_cells,{}):ok=false;break
       new_cells[c]=true
      if not ok:break
     if not ok:break
    if not ok or positions.size()!=4*n or new_cells.size()!=old_cells.size():continue
    var clear:=old_cells.duplicate()
    for c:Vector2i in new_cells:clear.erase(c)
    var block:=new_cells.duplicate()
    for c:Vector2i in old_cells:block.erase(c)
    # Exact physical expansion-room nonregression on one canonical seat
    # during search; all seats independently checked by terminal fixture.
    var delta:=home_delta(g,0,clear,block)
    if delta.values().any(func(v):return int(v)<0):continue
    var d:=shortest(g,g.players[0].entry,clear,block)
    if m.hex:
     var open:=0;var reached:=0
     for k:int in m.width*m.width:
      if walk(g,m.decode(k),clear,block):open+=1
      if d[k]>=0:reached+=1
     if open!=reached:
      print("R203C_HEX_FOREST ",JSON.stringify({"shape":stagger,"rx":rx,"dz":dz,"open":open,"reached":reached,"stage":"actual_global_connectivity_reject"}));continue
     print("R203C_HEX_FOREST ",JSON.stringify({"shape":stagger,"rx":rx,"dz":dz,"open":open,"reached":reached,"stage":"actual_global_connectivity_pass"}))
    if positions.values().any(func(p):return not m.area(p,3).any(func(c):return m.distance(c)<m.radius and d[m.index(c)]>=0)):continue
    return {"old":old,"new":positions,"clear":clear,"block":block,"cells":new_cells,"attempts":attempts,"canonical_delta":delta,"shape":stagger}
 return {}
static func river(g,wood:Dictionary)->Dictionary:
 var m=g.map;var h:=protected(g,true)
 # Full original and proposed wood mask collars / contacts remain safe.
 for p:Vector2i in wood.get("new",{}).values():add_area(m,h,p,3)
 var old_ring:Dictionary={}
 for y:int in range(-m.inner_ring-3,m.inner_ring+4):
  for x:int in range(-m.inner_ring-3,m.inner_ring+4):
   var c:=Vector2i(x,y);var rad:int=m.distance(c)
   if absi(rad-m.inner_ring)>2 or gate(m,c)<=m.central_gate_half_width:continue
   if h.has(c) or m.crossroads_ridges.has(c) or m.stock_cover.has(m.index(c)) or g.blockers.has(c) or m.static_solid[m.index(c)]!=1:continue
   old_ring[c]=true
 # Symmetric sinuous ring river, keep broad dry radial crossings. Reopen
 # only specifically proven old static ring cells, not any other blocker.
 # First exact original three shapes; only the hex lane adds alternate
 # genuine symmetric radial meanders. No thresholds or path gates relaxed.
 var shapes:Array=[[3,0.42,1],[2,0.42,1],[1,0.42,1]]
 if m.hex:
  for freq:float in [0.42,0.25,0.62,0.85]:
   for amp:int in [3,2,1]:
    shapes.append([amp,freq,-1])
    if freq!=0.42:shapes.append([amp,freq,1])
 for shape:Array in shapes:
  var amp:int=shape[0];var freq:float=shape[1];var side:int=shape[2]
  var water:Dictionary={};var clear:Dictionary=wood.clear.duplicate();var block:Dictionary=wood.block.duplicate()
  var limit:int=m.inner_ring+amp+5
  for y:int in range(-limit,limit+1):
   for x:int in range(-limit,limit+1):
    var c:=Vector2i(x,y);var rad:int=m.distance(c);var k:=gate(m,c)
    if k<=m.central_gate_half_width or h.has(c):continue
    var offset:=roundi(float(amp*side)*sin(float(k-m.central_gate_half_width)*freq))
    if absi(rad-m.inner_ring-offset)>2:continue
    if old_ring.has(c) or walk(g,c,wood.clear,wood.block):water[c]=true
  var newly:=0;var reopened:=0
  for c:Vector2i in old_ring:
   if not water.has(c):clear[c]=true;reopened+=1
  for c:Vector2i in water:
   if not old_ring.has(c):block[c]=true;newly+=1
  if newly<24 or reopened<12:
   print("R203B_HEX_TRIAL ",JSON.stringify({"shape":shape,"newly":newly,"reopened":reopened,"stage":"delta_threshold"}));continue
  var d:=shortest(g,g.players[0].entry,clear,block);var open:=0;var reached:=0
  for k:int in m.width*m.width:
   if walk(g,m.decode(k),clear,block):open+=1
   if d[k]>=0:reached+=1
  if reached!=open:
   var sample: Array=[]
   for k:int in m.width*m.width:
    if walk(g,m.decode(k),clear,block) and d[k]<0 and sample.size()<16:
     var c:Vector2i=m.decode(k);sample.append([c.x,c.y])
   print("R203B_HEX_TRIAL ",JSON.stringify({"shape":shape,"newly":newly,"reopened":reopened,"open":open,"reached":reached,"unreached_sample":sample,"stage":"global_connectivity"}));continue
  print("R203B_HEX_TRIAL ",JSON.stringify({"shape":shape,"newly":newly,"reopened":reopened,"open":open,"reached":reached,"stage":"global_connectivity_pass"}))
  return {"water":water,"old_ring":old_ring,"clear":clear,"block":block,"newly_blocked":newly,"reopened":reopened,"amplitude":amp,"frequency":freq,"direction":side}
 return {}
static func relief(g,land:Dictionary,wood:Dictionary)->Dictionary:
 var m=g.map;var h:=protected(g,true)
 for p:Vector2i in wood.get("new",{}).values():add_area(m,h,p,3)
 for span:Vector2i in [Vector2i(6,9),Vector2i(5,7),Vector2i(4,6)]:
  for x:int in range(m.inner_ring+12,m.radius-18,8):
   for y:int in range(9,x+1,8):
    var c:=Vector2i(x,y)
    if m.distance(c)+maxi(span.x,span.y)+3>=m.radius:continue
    # Exact existing whole rotational/reflection orbit builder, no clipping.
    var cells:Dictionary=m._crossroads_orbit(c,span.x,span.y)
    if cells.size()<48 or cells.keys().any(func(p):return h.has(p) or not walk(g,p,land.clear,land.block)):continue
    var block:Dictionary=land.block.duplicate()
    for p:Vector2i in cells:block[p]=true
    var d:=shortest(g,g.players[0].entry,land.clear,block);var open:=0;var reached:=0
    for k:int in m.width*m.width:
     if walk(g,m.decode(k),land.clear,block):open+=1
     if d[k]>=0:reached+=1
    if reached==open:return {"highland":cells,"block":block,"center":c,"span":span}
 return {}
