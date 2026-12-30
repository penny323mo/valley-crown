extends "res://frontier_r76_competitive_growth.gd"
## Native balanced six map uses actual axial 13-cell house, not 4P square 9.
## Inherited bounded employment, paid hires, demand and cooldowns retained.
## This helper is only called by exact R46 current six bot.
const R135_AXIAL_HOUSE_OFFSETS:Array[Vector2i]=[
	Vector2i(-1,6),Vector2i(-1,-6),Vector2i(-4,6),Vector2i(-4,-6),
	Vector2i(-7,5),Vector2i(-7,-5),Vector2i(-8,6),Vector2i(-8,-6),
	Vector2i(-10,7),Vector2i(-10,-7),Vector2i(-6,9),Vector2i(-6,-9),
	Vector2i(-13,7),Vector2i(-13,-7),Vector2i(-8,11),Vector2i(-8,-11)]

# R330: a completed estate farm is real food employment, even after
# the last finite berry pile is exhausted. The inherited stock census
# ALREADY includes active managed labour in slots/active, but drops it
# from material_slots[0]. That causes both safe paid-growth gates to
# reject two actually working farmers as "no sustainable food".
# Count only authenticated CURRENT native farm assignments, not a
# virtual crop sentinel amount, forecast yield, new worker or new bank.
# Keep inherited total slots, active/assigned, nodes and wood/iron
# material slots byte-for-byte; R102 and all other modes are untouched.
func _stock(g,seat:int,p:Dictionary)->Dictionary:
	var result:Dictionary=super._stock(g,seat,p)
	if not g.has_method("r218_identity") or not g.r218_identity() or not g.estate_enabled() or seat<0 or seat>=6 or p.seat!=seat:return result
	var capacity:int=g.farm_capacity()
	if capacity!=2 or p.crop_delivered<=0:return result
	var per_farm:Dictionary={}
	var seen_contacts:Dictionary={}
	var paid_food_slots:int=0
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if a.is_empty() or a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size() or not g._visible(seat,a.pos):continue
		var n:Dictionary=g.stock[a.job]
		if n.id!=a.job or n.kind!=0 or n.owner!=seat or n.source>=0 or n.left<=0 or not n.has("farm_site") or n.get("farm_owner",-1)!=seat or n.get("produced",0)<=0 or not g._visible(seat,n.pos):continue
		var site_id:int=n.farm_site
		if site_id<0 or site_id>=g.sites.size():continue
		var site:Dictionary=g.sites[site_id]
		if site.kind!="farm" or site.owner!=seat or not site.done or site.hp<=0. or site.get("crop",-1)!=n.id or site.pos!=n.pos or not g._visible(seat,site.pos):continue
		var count:int=per_farm.get(site_id,0)
		if count>=capacity or not a.has("farm_contact"):continue
		var contact:Vector2i=a.farm_contact
		# Exact current approach, no duplicate slot or stale/blocked contact.
		if seen_contacts.has(contact) or not g.home_survey[seat].has(contact) or not g._visible(seat,contact) or not g._free(contact) or not contact in g.site_contact("farm",site.pos):continue
		if not g.site_footprint("farm",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		per_farm[site_id]=count+1
		seen_contacts[contact]=true
		paid_food_slots+=1
	# The inherited managed count includes confirmed active farm and
	# woodlot workers. Never add more than that real already-counted
	# capacity and never count prospective empty farm positions.
	result.material_slots[0]+=mini(paid_food_slots,int(result.managed))
	return result

func _house(g,seat:int,p:Dictionary,workers:Array,reserve:Array,work:Dictionary,target:int,accepted:Callable)->bool:
	if not g.map.hex or g.map.width!=337 or (g.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" and not (g.has_method("r218_identity") and g.r218_identity())):return false
	var old:int=_unfinished_house(g,seat)
	if old>=0:
		var existing:Dictionary=g.sites[old]
		var mask:Array=g.site_footprint("housing",existing.pos,existing.get("legacy_pad",false))
		if mask.size()!=13:return false
		# Existing native resume path validates actual owned current completed
		# footprint coverage, builder state and no second payment.
		return super._house(g,seat,p,workers,reserve,work,target,accepted)
	var cost:Array=g._building_spec("housing").cost
	var bank:Array=g.bank(seat)
	if workers.is_empty() or not _afford(bank,cost,reserve):return false
	var probes:=0
	var start:int=int(plot_cursor.get(seat,0))
	for i:int in R135_AXIAL_HOUSE_OFFSETS.size():
		var index:int=posmod(start+i,R135_AXIAL_HOUSE_OFFSETS.size())
		# Actual balanced model's seat reflection, not square/rotational guess.
		var q:Vector2i=p.entry+g.map.seat_local(R135_AXIAL_HOUSE_OFFSETS[index],seat)
		var cells:Array=g.site_footprint("housing",q)
		if cells.size()!=13 or not cells.all(func(c):return g._visible(seat,c) and g.home_survey[seat].has(c)):continue
		probes+=1
		plot_cursor[seat]=posmod(index+1,R135_AXIAL_HOUSE_OFFSETS.size())
		var id:int=workers[posmod(probes-1,workers.size())]
		# Exact model reserves, native collision and full mask, no extra fee.
		if g.build_open(seat,id,"housing",q):
			var site:int=g.sites.size()-1
			accepted.call(seat,"parallel_competitive_paid_house",site,id)
			_record(g,seat,"paid_house",{"site":site,"worker":id,"cell":q,"footprint":cells.size(),"before":bank,"after":g.bank(seat),"cost":cost.duplicate(),"reserve":reserve.duplicate(),"demand":work.slots,"target":target,"native_hex":true,"local_reflection":true})
			return true
		if probes>=MAX_PLOT_PROBES:break
	return false
