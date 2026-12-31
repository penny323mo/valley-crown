from pathlib import Path
import hashlib, json, re, subprocess
out=Path(__file__).resolve().parent
root=out.parent
base=root/'vc-r361-integrated-private-source'
project=base/'project'
old_growth=(project/'frontier_r135_parallel_growth.gd').read_text()
old_ai=(project/'frontier_r46_parallel_fronts_ai.gd').read_text()
base_model=(project/'frontier_team_match.gd').read_text()
new_growth=(out/'frontier_r135_parallel_growth.gd').read_text()
new_ai=(out/'frontier_r46_parallel_fronts_ai.gd').read_text()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks={}
def check(k,v):
    checks[k]=bool(v)
    assert v,k
check('native_plantation_has_one_worker_guard','func _realm_woodlot_gather' in base_model and 'other.mode=="gather" and other.job==target.id:return false' in base_model)
check('native_plantation_batch_is_32','const WOODLOT_BATCH=32' in base_model)
check('native_woodlot_delivery_credited_only_after_physical_cargo','managed_wood_delivered=players[a.seat].get("managed_wood_delivered",0)+a.cargo' in base_model)
check('native_market_native_pay_and_delayed_queue','if not _pay(seat,fee):return false\n\tquote["ready"]=ticks+MARKET_TRADE_TICKS\n\tsite.market_order=quote' in base_model)
check('managed_timber_only_adds_category','result.material_slots[1]+=timber_slots' in new_growth and 'result.slots+=' not in new_growth and 'result.active+=' not in new_growth)
check('managed_category_total_bounded','mini(paid_food_slots,maxi(0,int(result.managed)-timber_slots))' in new_growth and 'ids.size()!=1:return {}' in new_growth)
check('finite_stock_and_existing_growth_requirements_untouched','work.material_slots[0]<2 or work.material_slots[1]<2' in new_ai and 'wood_remaining<wood_short+parallel_growth.MIN_STOCK_PER_SLOT' in new_ai and 'g.hire_worker(seat)' in new_ai)
check('managed_real_remaining_and_existing_collector_only','wood_remaining+=int(managed_timber.remaining)' in new_ai and 'wood_collectors+=1' in new_ai and 'wood_cargo+=int(managed_timber' not in new_ai)
check('native_market_alternative_old_no_command','_r186_note_forestry(seat,"native_market_alternative",info);return' in old_ai and 'g.market_trade(seat,market,k,1)' not in old_ai)
check('new_market_orders_once_after_all_old_gates','g.market_trade(seat,market,k,1)' in new_ai and new_ai.count('g.market_trade(seat,market,k,1)')==1 and 'r186_forestry_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS' in new_ai)
check('market_reserve_preserves_other_nonwood','p.bank[2 if k==0 else 0]>=ordinary.goal[2 if k==0 else 0]' in new_ai and 'p.bank[k]>=ordinary.goal[k]+quote.paid' in new_ai)
check('market_credit_not_claimed_at_order','"wood_arrived":false' in new_ai)
check('existing_priorities_and_native_pay_calls_preserved',all(new_ai.count(x)==old_ai.count(x) for x in ['g.hire_worker(seat)','g.replant_woodlot(seat,id,existing)','g.begin_repair(seat,id,target.kind,target.index)','super._try_recruit(seat,p,facility,kind)','_r359_previous_economy(seat,p)']))
for name in ['frontier_r135_parallel_growth.gd','frontier_r46_parallel_fronts_ai.gd']:
    check('patch_roundtrip_restored_'+name,sha(out/'.patch-check'/name)==sha(project/name))
# Independent arithmetic examples, not native simulation or runtime proof.
def categories(finite_food,finite_wood,managed,farm,timber):
    timber=int(bool(timber) and managed>0)
    return [finite_food+min(farm,max(0,managed-timber)),finite_wood+timber]
assert categories(0,1,3,2,True)==[2,2]
assert categories(0,0,3,2,True)==[2,1] # no growth unlock with only one woodlot
assert categories(0,1,2,2,True)==[1,2] # no double-count of managed total
assert categories(0,1,2,2,False)==[2,1]
# Example actual finite remaining 32 plus productive woodlot 24: with
# 24 wood shortage and 32 stock floor, eligible; old 32 alone fails.
assert 32 < 24+32 and 32+24 >= 24+32
assert 40*1*0.75/1==30 and 40*2*0.75/1==60
r={'schema':'r366-native-timber-market-static-review/1','actual_runtime':False,'actual_parser':False,'checks':checks,'count':len(checks),'arithmetic_examples_not_runtime':{'one_finite_wood_slot_plus_one_qualified_managed_wood_slot':[2,2],'zero_finite_wood_slots_even_with_one_woodlot':[2,1],'managed_population_bound':[1,2],'finite_32_woodlot_24_shortage_24_floor_32':{'old':False,'new':True},'native_quotes_40_paid_to_wood':{'food':30,'iron':60}}}
(out/'static-review.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print(json.dumps(r,indent=2))
