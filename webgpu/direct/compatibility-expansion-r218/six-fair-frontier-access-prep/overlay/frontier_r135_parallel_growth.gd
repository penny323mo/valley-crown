extends "res://frontier_r76_competitive_growth.gd"
## Native balanced six map uses actual axial 13-cell house, not 4P square 9.
## Inherited bounded employment, paid hires, demand and cooldowns retained.
## This helper is only called by exact R46 current six bot.
const R135_AXIAL_HOUSE_OFFSETS:Array[Vector2i]=[
	Vector2i(-1,6),Vector2i(-1,-6),Vector2i(-4,6),Vector2i(-4,-6),
	Vector2i(-7,5),Vector2i(-7,-5),Vector2i(-8,6),Vector2i(-8,-6),
	Vector2i(-10,7),Vector2i(-10,-7),Vector2i(-6,9),Vector2i(-6,-9),
	Vector2i(-13,7),Vector2i(-13,-7),Vector2i(-8,11),Vector2i(-8,-11)]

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
