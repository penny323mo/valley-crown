extends RefCounted
## Private in-memory typed reconstruction. No FileAccess, no storage writes,
## no mutable model sharing. Existing versioned save codec stays authoritative.
const Session=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
var model
var bot
var initial_sha:=""
var initial_scratch_equal:=false
var failure:=""
var initial_record:Dictionary={}
static func scope(g,b)->bool:
 return g!=null and b!=null and Versions.version(b)==Versions.TIMBER and Versions.controller(g,b) and g.players.size()==4 and g.map.radius==128 and not g.map.hex and g.home_food_handoff_seat==0 and g.ticks>=0
static func scratch(g)->Dictionary:
 # BFS temporary fields are separately observed, never silently omitted.
 return {"epoch":g._bfs_epoch,"seen":g._bfs_seen.duplicate(),"target":g._bfs_target.duplicate(),"parent":g._bfs_parent.duplicate()}
static func canonical(g,b)->Dictionary:
 if not scope(g,b):return {}
 var codec=Session.new()
 var saved:Dictionary=codec._save_session(g,b,1,null)
 if not saved.get("ok",false) or not saved.get("text") is String:return {}
 return {"text":saved.text,"sha256":saved.text.sha256_text()}
func create(g,b)->bool:
 if model!=null or not scope(g,b):failure="typed Timber4 source scope";return false
 var before:=canonical(g,b)
 if before.is_empty():failure="canonical source unavailable";return false
 var codec=Session.new()
 var twin:Dictionary=codec._restore_session(before.text,null)
 if not twin.get("ok",false) or not scope(twin.model,twin.bot) or twin.seed!=1 or is_same(twin.model,g) or is_same(twin.bot,b) or not is_same(twin.bot.match_state,twin.model):failure="typed independent clone rejected";return false
 var after:=canonical(twin.model,twin.bot)
 if after.is_empty() or before.text!=after.text:failure="canonical source/clone mismatch";return false
 var sa:=scratch(g);var sb:=scratch(twin.model)
 initial_scratch_equal=sa==sb
 initial_record={"canonical_exact":before.text==after.text,"source_sha256":before.sha256,"twin_sha256":after.sha256,"source_tick":g.ticks,"twin_tick":twin.model.ticks,"distinct_model":not is_same(twin.model,g),"distinct_bot":not is_same(twin.bot,b),"scratch_exact":initial_scratch_equal,"source_scratch_epoch":sa.epoch,"twin_scratch_epoch":sb.epoch,"source_scratch_sizes":[sa.seen.size(),sa.target.size(),sa.parent.size()],"twin_scratch_sizes":[sb.seen.size(),sb.target.size(),sb.parent.size()],"source_scratch_sha256":Marshalls.raw_to_base64(var_to_bytes(sa)).sha256_text(),"twin_scratch_sha256":Marshalls.raw_to_base64(var_to_bytes(sb)).sha256_text()}
 if not initial_scratch_equal:
  failure="initial BFS scratch differs; use two independently fresh exact worlds, never silently normalize"
  return false
 model=twin.model;bot=twin.bot;initial_sha=before.sha256
 return true
func compare(g,b)->Dictionary:
 if model==null or not scope(g,b) or not scope(model,bot):return {"pass":false,"reason":"typed twin unavailable"}
 var prior:=canonical(g,b);var other:=canonical(model,bot)
 var scratch_equal:bool=scratch(g)==scratch(model)
 var exact:bool=not prior.is_empty() and not other.is_empty() and prior.text==other.text
 return {"pass":exact and scratch_equal,"canonical_exact":exact,"source_sha256":prior.get("sha256",""),"twin_sha256":other.get("sha256",""),"scratch_exact":scratch_equal,"source_tick":g.ticks,"twin_tick":model.ticks,"same_model_object":is_same(g,model),"same_bot_object":is_same(b,bot)}
func advance_one()->bool:
 if not scope(model,bot) or model.winner>=0:return false
 # Existing ordinary Timber4 model + exact AI callback. The fixture must
 # separately verify all native advance_one policy predicates (no pause,
 # title, debrief, retired preview route or alternate handoff).
 model.advance_ticks()
 bot.update()
 return true
