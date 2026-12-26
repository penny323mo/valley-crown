extends "res://frontier_v17_civic_crossroads_timber_match.gd"
## Explicit separately typed optional paid opening. Historical Timber setup,
## AI internals, map and saves remain exact. No bank/stock/site injection.
const Prelude=preload("res://frontier_paid_village_opening.gd")
const Proof=preload("res://frontier_paid_village_proofs_v1.gd")
const VILLAGE_PROFILE:="v24_crossroads_paid_village_model_v1"
const VILLAGE_VARIANT:="crossroads_paid_village_v1"
const VILLAGE_IDS:={2:"v24_crossroads_paid_village_2p_v1",4:"v24_crossroads_paid_village_4p_v1",6:"v24_crossroads_paid_village_6p_v1"}
var village_identity:=""
var village_start_tick:=0
var village_fingerprint:=""
var village_ready:=false
var village_failure:=""
func village_base_scope()->bool:
 return get_script().resource_path=="res://frontier_v24_crossroads_paid_village_match.gd" and village_identity==VILLAGE_IDS.get(players.size(),"") and not village_identity.is_empty() and roster_enabled()
func village_enabled()->bool:
 return village_base_scope() and village_ready and village_start_tick==Proof.PROOFS[players.size()].tick and village_fingerprint==Proof.PROOFS[players.size()].fingerprint and ticks>=village_start_tick
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
 village_identity="";village_start_tick=0;village_fingerprint="";village_ready=false;village_failure=""
 if not VILLAGE_IDS.has(count) or requested_development!=VILLAGE_PROFILE or requested_layout_identity!=VILLAGE_IDS[count] or profile!="grand_estates_realm" or map_profile!="stronghold" or resource_profile!="belt" or landscape_profile!="plain" or requested_settlement!=VALLEY_COMPACT_HALL_COMBAT or map_pattern!=0:return false
 if not super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[count]):return false
 village_identity=requested_layout_identity
 return village_base_scope()
func complete_paid_village()->bool:
 if not village_base_scope() or village_ready or ticks!=0 or not sites.is_empty():village_failure="not pristine paid village scope";return false
 var q:=Prelude.new(self)
 if not q.run():village_failure="real ordinary paid prelude failed "+str(q.failures);return false
 var completion_rows:Array=[];var ids:Array=q.completion.keys();ids.sort()
 for id:int in ids:completion_rows.append([id,q.completion[id]])
 var banks:Array=players.map(func(p):return p.bank)
 var deposits:Array=players.map(func(p):return p.deposited)
 var actual:=JSON.stringify([players.size(),ticks,q.orders,completion_rows,q.used_stock_deposit,q.centers,banks,deposits],"",true).sha256_text()
 var expected:Dictionary=Proof.PROOFS[players.size()]
 if actual!=expected.fingerprint or ticks!=expected.tick or sites.size()!=2*players.size() or not banks.all(func(b):return b==expected.bank) or not deposits.all(func(d):return d==expected.deposited):
  village_failure="actual prelude fingerprint/ledger mismatch "+actual;return false
 for x:Dictionary in expected.sites:
  var s:Dictionary=sites[x.id]
  if s.owner!=x.owner or s.kind!=x.kind or s.pos!=Vector2i(x.center[0],x.center[1]) or not s.done or s.hp!=(180.0 if s.kind=="housing" else 220.0):village_failure="actual paid start site mismatch";return false
 village_start_tick=ticks;village_fingerprint=actual;village_ready=true
 return village_enabled()
# Strict persisted site identity includes real purchased original foundations.
# Ordinary later combat may destroy them, release blockers, and rebuild a
# new paid site. Never demand original alive state on a later restore.
func village_original_sites_valid(saved:Array)->bool:
 if not village_base_scope() or saved.size()<2*players.size():return false
 for x:Dictionary in Proof.PROOFS[players.size()].sites:
  var s:Variant=saved[x.id]
  if not s is Dictionary or s.get("owner",-1)!=x.owner or s.get("kind","")!=x.kind or s.get("pos",Vector2i.ZERO)!=Vector2i(x.center[0],x.center[1]) or s.get("legacy_pad",true)!=false or s.get("done",false)!=true:return false
 return true
