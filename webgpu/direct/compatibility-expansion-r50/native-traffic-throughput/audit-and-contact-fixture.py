#!/usr/bin/env python3
"""Actual R49 receipt extraction plus small abstract contact-policy fixture.
Not native GDScript execution, not new gameplay evidence.
"""
import pathlib,json,hashlib,collections
here=pathlib.Path(__file__).parent
root=pathlib.Path('/tmp/vc-r49-traffic-native-proof')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def check(label,ok):
    assert ok,label
    checks.append(label)
log=root/'run.log'
check('exact actual failed R49 native receipt',sha(log)=='32ba24884785c3402c486af57774f4e426cc126cdb172cff3c6112d5a77b2831')
old=json.loads(log.read_text().splitlines()[-1])
check('strict actual R49 native collision gate passed',old['baseline_overlap_tick13'] and not old['candidate_overlap_tick13'] and not old['candidate_pair_overlap_opening'] and old['candidate_owned_overlap_count']==0)
check('actual R49 food failure every seat at 104/168',all(x['baseline']==[168,208,104] and x['candidate']==[104,200,104] for x in old['deposits']) and len(old['deposits'])==4)
check('actual R49 four economy gates failed, paid path not exercised',len(old['failures'])==4 and all('70%' in x for x in old['failures']) and old['paid_path']=={})
counts=old['native_traffic_mode_counters']
check('actual R49 aggregate 2476 blocks/216 replans/16 holds',counts['gather/blocked']==2476 and counts['gather/rejoin']==216 and counts['gather/hold']==16)
def trace(t,side='candidate_before'):
    return {a['id']:a for a in old['native_first20_routes'][t-1][side]}
first=trace(1)
check('actual two opening food workers have same job0 and goal',first[1]['job']==first[2]['job']==0 and first[1]['goal']==first[2]['goal']==[60,7])
check('actual both original routes traverse worker3 committed stock contact',first[3]['goal']==[63,4] and [63,4] in first[1]['route'] and [63,4] in first[2]['route'])
check('actual worker3 working on own contact ticks9 through20',all(trace(t)[3]['cell']==trace(t)[3]['goal']==[63,4] and trace(t)[3]['phase']=='seek' and trace(t)[3]['work']>0 for t in range(9,21)))
early_events=old['native_first20_step_events']
blocks=[]
for tick,id in [(12,1),(14,2)]:
    events=[e for e in early_events if e['seat']==0 and e['tick']==tick and e['id']==id]
    block=next(e for e in events if e['event']=='blocked')
    rejoin=next(e for e in events if e['event']=='rejoin')
    check('actual worker %d blocked by wood worker3 then +4 rejoin'%id,block['blocker']==3 and block['to']==[63,4] and rejoin['detail']['added_cells']==4)
    blocks.append({'block':block,'rejoin':rejoin})
check('actual both food workers still same contact/no work at tick20',trace(20)[1]['goal']==trace(20)[2]['goal']==[60,7] and trace(20)[1]['work']==trace(20)[2]['work']==0)
base=root/'project'/'frontier_r49_timber_native_traffic_candidate.gd'
check('exact executed R49 hard fence source',sha(base)=='5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50')
s=(here/'frontier_r50_timber_reserved_contacts_candidate.gd').read_text()
check('R50 extends exact R49 and does not override hard native walk',s.startswith('extends "res://frontier_r49_timber_native_traffic_candidate.gd"') and 'func _walk' not in s)
check('explicit separate opt-in and ordinary setup off','throughput_requested=false;_reset_throughput()' in s and 'super.setup_candidate()' in s)
check('assignment after exact native acceptance and all actors available','if not super.gather(seat,id,node):return false' in s and 'for seat:int in players.size():' in s)
check('same stock legal radius three, own claims only','map.area(stock[a.job].pos,3)' in s and '_owned_traffic_ids(a.seat)' in s)
check('exact same native home delivery goal and typed exclusions','a.goal!=players[a.seat].entry' in s and 'found.goal!=before' in s and 'a.has("storehouse_drop")' in s and 'a.has("forward_drop")' in s)
check('old-route length plus 4 bounded, current visibility native','PLAN_EXTRA:=4' in s and 'PLAN_MAX_DEPTH:=56' in s and '_traffic_find(a,blocked,targets,bound)' in s)
check('no direct position/cargo/bank/payment adjustment','a.pos=' not in s and '_pay(' not in s and '_deposit_cargo(' not in s and '.bank=' not in s)
check('later holds kept by phase and resource','throughput_hold_samples.append(' in s and 'blocker_info=' in s and 'stock_kind' in s)
# Pure reference fixture based on observed cells, not actual game map legality.
# Illustrates why reservations avoid duplicate contact and future stationary
# worker before its actual arrival, while target exact delivery is retained.
dirs=[(1,0),(0,1),(-1,0),(0,-1)]
grid={(x,y) for x in range(58,70) for y in range(-4,10)}
stationary={(63,4),(60,4),(67,-4)}
goals={(60,7):1,(63,4):3} # min native ID wins duplicate
def find(start,targets,blocked,maxlen):
    q=collections.deque([(start,[])])
    seen={start}
    while q:
        cur,route=q.popleft()
        if cur in targets:return cur,route
        if len(route)>=maxlen:continue
        for dx,dy in dirs:
            p=(cur[0]+dx,cur[1]+dy)
            if p in seen or p in blocked or p not in grid:continue
            seen.add(p);q.append((p,route+[p]))
    return None
# Abstract alternatives, no claim that these cells are actual stock contacts.
illustrative_contacts={(60,7),(61,7),(62,7)}
b1=find((62,-2),illustrative_contacts,stationary,17)
check('abstract first food route avoids future stationary work cell',b1 is not None and (63,4) not in b1[1])
b2=find((65,-2),illustrative_contacts-{b1[0]},stationary|{b1[0]},18)
check('abstract second food route reserves different contact',b2 is not None and b2[0]!=b1[0] and (63,4) not in b2[1])
entry=(66,0)
delivery=find(b2[0],{entry},stationary|{b1[0]},18)
check('abstract return preserves exact common entry',delivery is not None and delivery[0]==entry)
proof=(here/'proof_r50_timber_reserved_contacts.gd').read_text()
prior=(root/'project'/'proof_r49_timber_native_traffic.gd').read_text()
before=prior.split('func _paid_path(',1)[1].split('func _initialize',1)[0]
after=proof.split('func _paid_path(',1)[1].split('func _initialize',1)[0]
check('future paid path exact R49 proof body unchanged',before==after)
for gate in ['old_at_13,"exact baseline tick13 pair overlaps"','not new_at_13,"candidate avoids actual pair at tick13"','not pair_overlap,"candidate avoids pair across first20 ticks"','candidate_overlap_count==0,"zero actual same-seat overlaps in 600 ticks"','after[kind]>=ceilf(float(prior[kind])*0.70)']:
    check('future exact gate '+gate,gate in prior and gate in proof)
print(json.dumps({'checks':len(checks),'assertions':checks,'actual_R49_native_receipt_sha256':sha(log),'actual_R49_native_model_sha256':sha(base),'actual_R49_result':{k:old[k] for k in ['baseline_overlap_tick13','candidate_overlap_tick13','candidate_owned_overlap_count','deposits','native_traffic_mode_counters','failures','paid_path']},'actual_R49_opening_food_workers':[first[1],first[2]],'actual_R49_stationary_wood_contact':first[3],'actual_R49_early_block_rejoins':blocks,'abstract_example':{'not_native_geometry':True,'first':b1,'second':b2,'delivery':delivery},'r50_native_executed':False,'active_pack_changed':False},indent=2))
