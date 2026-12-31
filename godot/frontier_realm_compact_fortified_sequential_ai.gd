extends "res://frontier_realm_compact_fortified_ai.gd"
## Experimental distinct V7 controller; existing V7 checkpoint must reject.
## Buy workshop with its own fee first, later crew normally. Never weaken the
## real AgeIII/secure guard/mixed escort/urgent defense gates, costs or model.
var sequential_probes:Array=[] # diagnostic only, never read for decisions
var _sequential_scope:=-1

func _economy(seat:int,p:Dictionary)->void:
	_sequential_scope=seat
	super._economy(seat,p)
	_sequential_scope=-1

func _reserve_need(seat:int,p:Dictionary,field:int,farm:int,workshop:int)->Dictionary:
	var prior:Dictionary=super._reserve_need(seat,p,field,farm,workshop)
	if not _selected(seat) or prior.kind!="workshop" or workshop>=0:return prior
	var g=match_state
	var fee:Array=g.SIEGE_WORKSHOP_SPEC.cost.duplicate()
	# The actual build is only issued by the inherited _economy and
	# build_open. An existing unfinished or destroyed facility is handled by
	# inherited model lookup, resume/rebuild policies, and ordinary fees.
	if _sequential_scope==seat and (sequential_probes.is_empty() or sequential_probes[-1].tick!=g.ticks or sequential_probes[-1].seat!=seat):
		sequential_probes.append({"tick":g.ticks,"seat":seat,"bank":g.bank(seat),"combined":prior.cost.duplicate(),"fee":fee.duplicate(),"proof":prior.proof.duplicate(true),"urgent":_home_enemy(seat,p)})
	return {"kind":"workshop","cost":fee,"proof":prior.proof}
