#!/usr/bin/env python3
"""Detached source pins and independent numeric/decision fixtures only.
No GDScript parser, Godot, renderer, export, model simulation or deployment.
"""
from pathlib import Path
import json,hashlib,math,re
HERE=Path(__file__).resolve().parent
FOUR=Path('/tmp/vc-r55-native-four-target/project')
SIX=Path('/tmp/vc-r46-native-route-proof/project')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return p.read_text()
def quota(bank,goal,supply,cargo,counts):
    pressure=[max(0,g-b-min(max(0,g-b),c//2)) for b,g,c in zip(bank,goal,cargo)]
    target=[min(math.ceil(s/8),max(1,min(4,1+math.ceil(p/40)))) if s>0 else 0 for s,p in zip(supply,pressure)]
    priority=[100*max(0,t-c)+min(240,p) if p>=32 and t>c else 0 for t,c,p in zip(target,counts,pressure)]
    return {'pressure':pressure,'target':target,'priority':priority}
def rank(outward,homeward,incoming,left,idle):return outward+2*homeward+7*incoming+(8 if left<=8*(incoming+1) else 0)+(0 if idle else 12)
def stock_admits(left,incoming):return left>0 and incoming<math.ceil(left/8)
def retask_admits(kind,productive,count,target):return not productive or count>max(1,target)
def choose(rows,results,max_tries=3):
    rows=sorted(rows,key=lambda x:(-x['priority'],x['rank'],x['worker_slot'],x['stock_slot']))
    attempted=[]
    for i,row in enumerate(rows[:max_tries]):
        attempted.append(row['node'])
        if results[i]=='accepted':return attempted,row['node']
        if results[i]=='changed_state_hold':break
    return attempted,None
pins={
 '4P':{f:sha(FOUR/f) for f in ['frontier_r51_spacing_ai.gd','frontier_r51_spacing_scope.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r49_timber_native_traffic_candidate.gd','frontier_v9_roster_preview_ai.gd','frontier_realm_ai.gd','frontier_team_match.gd']},
 '6P':{f:sha(SIX/f) for f in ['frontier_r46_parallel_fronts_ai.gd','frontier_r46_parallel_fronts_scope.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_v9_roster_preview_ai.gd','frontier_realm_ai.gd','frontier_team_match.gd']},
}
pin_path=HERE/'source-pins.json'
if pin_path.exists():
    assert json.loads(pin_path.read_text())==pins,'base source pins changed'
else:
    pin_path.write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
planner=read(HERE/'frontier_r56_civic_haul_planner.gd')
tests=[]
def check(name,ok,detail=None):
    tests.append({'name':name,'pass':bool(ok),'detail':detail})
    assert ok, name
check('exact parent source pin paths',len(pins['4P'])==7 and len(pins['6P'])==6)
check('ordinary grand load eight is real source',all('const GRAND_BUNDLE=8' in read(root/'frontier_team_match.gd') and 'mini(target.left,GRAND_BUNDLE if grand_economy() else BUNDLE)' in read(root/'frontier_team_match.gd') for root in [FOUR,SIX]))
check('inherited old balance identified',all('match_state.map.distance(a.pos-node.pos)+5.0*busy' in read(root/'frontier_realm_ai.gd') and 'chosen>=0 and match_state.gather(seat,id,chosen)' in read(root/'frontier_realm_ai.gd') for root in [FOUR,SIX]))
check('baseline exact four native reservation authority', 'if not super.gather(seat,id,node):return false' in read(FOUR/'frontier_r50_timber_reserved_contacts_candidate.gd') and '_throughput_home_plan(a,false,"seek_assignment")' in read(FOUR/'frontier_r50_timber_reserved_contacts_candidate.gd'))
# Independent numeric reference, tied to explicit source constants/formulas.
check('new lane only real pressure',quota([100,100,100],[80,60,30],[100]*3,[0]*3,[1]*3)['priority']==[0,0,0])
check('actual paid opening example 25 wood to 60 age reserve',quota([80,25,24],[80,60,30],[100]*3,[0]*3,[2,1,1])=={'pressure':[0,35,6],'target':[1,2,2],'priority':[0,135,0]})
check('incoming cargo only halves urgency, does not add bank',quota([80,25,24],[80,60,30],[100]*3,[0,16,0],[2,1,1])['pressure']==[0,27,6] and quota([80,25,24],[80,60,30],[100]*3,[0,16,0],[2,1,1])['priority']==[0,0,0])
check('large shortage bounded four labor target',quota([0,0,0],[200,200,200],[500]*3,[0]*3,[0]*3)['target']==[4,4,4])
check('visible exhausted source no labor target',quota([0,0,0],[200]*3,[0,5,8],[0]*3,[0]*3)['target']==[0,1,1])
check('finite load cap disallows excess pending seekers',not stock_admits(5,1) and stock_admits(5,0) and stock_admits(17,2) and not stock_admits(16,2))
check('existing necessary sole collector protected',not retask_admits(0,True,1,0) and not retask_admits(0,True,2,2) and retask_admits(0,True,3,2))
check('depleted target allows empty seeker recovery',retask_admits(0,False,0,2))
check('true return haul overrules nearest approach',rank(1,20,0,100,True)>rank(9,2,0,100,True),{'near_approach_long_return':rank(1,20,0,100,True),'far_approach_short_return':rank(9,2,0,100,True)})
check('contention and near depletion penalized',rank(4,5,2,24,True)>rank(4,5,0,100,True))
check('idle favored when same distance',rank(4,5,0,100,True)<rank(4,5,0,100,False))
rows=[{'priority':100,'rank':10,'worker_slot':0,'stock_slot':k,'node':k} for k in [2,0,3,1]]
check('deterministic ties and alternate accepted native route',choose(rows,['refused','accepted'])==([0,1],1))
check('maximum three attempts even with four choices',choose(rows,['refused']*4)==([0,1,2],None))
check('refusal mutation yields hold rather than overwriting state',choose(rows,['changed_state_hold','accepted'])==([0],None))
check('true greater need ranks before distance',choose([{'priority':101,'rank':100,'worker_slot':2,'stock_slot':0,'node':7},{'priority':100,'rank':1,'worker_slot':0,'stock_slot':0,'node':8}],['accepted'])==([7],7))
# Static source guards; explicitly not parsing/executing GDScript.
check('bounded new lane source constants',all(s in planner for s in ['const BUNDLE:=8','const MIN_PRESSURE:=32','const MAX_TRIES:=3','const RETRY_TICKS:=26','const RECEIPT_LIMIT:=128','pairs.slice(0,MAX_TRIES)','last_attempt[seat]=g.ticks','same_decision_wait','next_probe[seat]=g.ticks+RETRY_TICKS']))
check('actual formulas source pins',all(s in planner for s in ['floori(float(cargo[k])/2.0)','ceili(float(supply[k])/float(BUNDLE))','100*unmet+mini(240,int(pressure[k]))','outward+2*homeward+7*incoming+near_empty','incoming>=trips','int(snap.counts[old_kind])<=maxi(1,int(q.target[old_kind]))']))
check('stock metadata visibility before use',planner.index('if not g._visible(seat,n.pos):continue')<planner.index('if n.id!=sid or n.owner!=seat or n.source>=0') and 'for sid:int in p.stocks:' in planner and 'g.stock:' not in planner)
check('workers visible home and expedition/transport safeguards',all(s in planner for s in ['if not g._visible(seat,a.pos):continue','not g.home_survey[seat].has(a.pos)','a.has("satellite_origin")','a.has("forward_drop")','a.phase!="seek"','a.work!=0.0','a.cargo!=0','not stocks.has(a.job)']))
check('only native gather command; no direct simulation field assignments',planner.count('g.gather(')==1 and not re.search(r'\b(?:g\.(?:stock|people|players)|a\.(?:mode|job|cargo|goal)|p\.bank)\s*(?:\[.*?\])?\s*(?:=|\+=|-=)(?!=)',planner) and not any(x in planner for x in ['g._pay(','g._search(','g._keep_path(','g.order_move(','g.train(','g.build_open(','FileAccess']))
check('same accepted exact job with stable real bank',all(s in planner for s in ['a.mode=="gather" and a.job==pair.node and a.cargo==0 and g.bank(seat)==bank_before','before!=after or g.bank(seat)!=bank_before','if receipts.size()>=RECEIPT_LIMIT']))
for prefix,old in [('spacing','frontier_r51_spacing_ai.gd'),('parallel','frontier_r46_parallel_fronts_ai.gd')]:
    w=read(HERE/f'frontier_r56_{prefix}_civic_haul_ai.gd')
    e=read(HERE/f'frontier_r56_{prefix}_civic_haul_fresh_entry.gd')
    check(f'{prefix} exact new script delegates old policy in all other situations',f'extends "res://{old}"' in w and 'if not _selected(seat) or _home_enemy(seat,p):' in w and w.count('super._balance(seat,p,goal)')==2 and 'civic_haul.balance(match_state,seat,p,goal,_workers(seat,p))' in w)
    check(f'{prefix} no old save or exact old controller admission','Scope.controller(g,bot)' in e and 'bot._selected(0)' in e and 'get_script()==AI' in e and 'fresh_only_civic_haul_codec_unqualified' in e and 'return {"ok":false,"error":"civic_haul_codec_not_qualified"}' in e)
scenario=read(HERE/'frontier_r56_civic_haul_native_scenario.gd')
check('future actual proof uses legal commands and observed signal',all(s in scenario for s in ['g.hire_worker(s)','g.build_open(s,id,"barracks",c)','g.order_move(s,id,at)','bot._balance(s,p,MatchState.AGE2_COST)','g.resource_deposited.connect','g.begin_age2(s)','g.advance_ticks(MatchState.AGE2_TICKS)','p.age!=2']) and 'p.bank=' not in scenario)
result={'schema':'vc-r56-civic-haul-detached/1','scope':'read-only exact source pins + independent Python numeric and bounded decision fixtures; GDScript not parsed or executed, no native result','passed':sum(x['pass'] for x in tests),'total':len(tests),'checks':tests,'source_files':{p.name:sha(p) for p in sorted(HERE.glob('*.gd'))}}
(HERE/'fixture-result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(f"{result['passed']}/{result['total']} detached, no GDScript execution")
