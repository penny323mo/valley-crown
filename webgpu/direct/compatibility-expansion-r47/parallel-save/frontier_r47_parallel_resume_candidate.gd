extends RefCounted
## Explicit in-memory developer restore proposal; no existing menu, PCK,
## scope, live state or slot is activated. Candidate decoded state is detached.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ViewCodec=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const Session=preload("res://frontier_r47_parallel_session_checkpoint_candidate.gd")
const CANDIDATE_PRESET="parallel_fronts_6p_private_r47_save_candidate_v1"
static func decode_view(preset:String,count:int,text:String)->Dictionary:
	if preset!=CANDIDATE_PRESET or count!=6:return {"ok":false,"error":"parallel_resume_preset_identity"}
	var r:Dictionary=ViewCodec.new().decode(text)
	if not r.ok:return r
	if r.kind!=Session.ParallelKind or r.seed!=6 or not Scope.controller(r.model,r.bot):return {"ok":false,"error":"parallel_resume_controller_identity"}
	r["preset"]=CANDIDATE_PRESET;r["candidate_only"]=true
	return r
static func decode_transport(preset:String,count:int,stored:String)->Dictionary:
	if preset!=CANDIDATE_PRESET or count!=6:return {"ok":false,"error":"parallel_resume_preset_identity"}
	var data:Dictionary=Slot.new().decode_verified(stored)
	if not data.ok:return data
	var r:Dictionary=data.decoded
	if r.kind!=Session.ParallelKind or r.seed!=6 or not Scope.controller(r.model,r.bot):return {"ok":false,"error":"parallel_resume_controller_identity"}
	r["preset"]=CANDIDATE_PRESET;r["candidate_only"]=true;r["transport_view_sha256"]=data.sha
	return r
