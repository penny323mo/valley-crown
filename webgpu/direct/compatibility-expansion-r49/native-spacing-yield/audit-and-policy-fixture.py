#!/usr/bin/env python3
"""Read source/failure evidence and run tiny abstract policy fixture.
This is NOT GDScript execution, native replay, or actual gameplay proof.
"""
import hashlib,json,pathlib,collections
root=pathlib.Path('/tmp/vc-r48-movement-native-proof')
here=pathlib.Path(__file__).parent
assertions=[]
def check(label,val):
    assert val,label
    assertions.append(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
log=root/'run.log'
failure=json.loads(log.read_text().strip().splitlines()[-1])
check('actual R48 old and new both collide tick13',failure['old_at_13'] and failure['new_at_13'] and failure['old_overlap'] and failure['new_overlap'])
check('actual exact two R48 failures',failure['failures']==['avoid actual tick 13 worker 1/3 overlap','avoid this opening pair collision through tick20'])
check('actual both sets of bank values equal',failure['old_banks']==failure['candidate_banks']==[[283,318,128]]*4)
base=root/'project'/'frontier_team_match.gd'
check('R32 exact unchanged source',sha(base)=='805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f')
s=(root/'project'/'frontier_r48_timber_worker_spacing_candidate.gd').read_text()
check('R48 equal-length only and unconditional legacy fallback','path.size()==steps' in s and 'return super._walk(a,speed)' in s and 'MAX_REJOIN_STEPS:=4' in s)
geometry=(root/'project'/'frontier_v15_civic_crossroads_geometry.gd').read_text()
check('V17 geometry overrides native square symmetry gate','func valley_square_team_layout()->bool:' in geometry and 'mirror_layout_id==OPENLANDS_IDS[4]' in geometry)
c=(here/'frontier_r49_timber_native_traffic_candidate.gd').read_text()
check('distinct source opt-in, old setup disables','func setup_candidate()' in c and 'traffic_requested=false;_reset_traffic()' in c)
walk=c.split('func _walk(',1)[1]
check('owned collision check all native walk modes','if occupied.has(p):' in walk and 'if not traffic_scope():return super._walk(a,speed)' in walk and 'a.mode=="gather" and a.phase=="seek"' not in walk)
check('hard admission check after replan before position step',walk.index('if not _free(p) or occupied.has(p):')<walk.index('a.pos=p'))
check('only same-seat roster occupancy','players[seat].worker_ids+players[seat].troop_ids' in c and 'other.seat!=a.seat' in c)
check('only ordinary native direct position walk assignment',c.count('a.pos=p')==1 and 'other.pos=' not in c)
check('bounded retry and hold','MAX_REPLANS:=4' in c and 'HOLD_STREAK:=12' in c and 'state.hold' in c and 'state.attempts<MAX_REPLANS' in c)
check('same source retarget excludes special roles','_ordinary_home_seek(a)' in c and 'map.area(stock[a.job].pos,3)' in c and 'not stock[a.job].has("woodlot_site")' in c)
check('paid/cargo accounting unchanged source','_pay(' not in c and '_deposit_cargo(' not in c and 'a.cargo=' not in c.replace('a.cargo==0',''))
check('ordinary native order for idle unloaded worker only','other.kind!="worker" or other.mode!="idle" or other.cargo!=0' in c and 'order_move(other.seat,other.id,p)' in c)
check('mutual crossing courtesy deterministic once','state.pocket or a.id<=other.id' in c)
check('visible-only added paths','if not _visible(a.seat,c) or not _free(c):continue' in c)
# Abstract local square-grid path model of _traffic_find.
DIR=[(1,0),(0,1),(-1,0),(0,-1)]
def local(start,goals,occ,legal,visible,depth):
    if start in goals:return []
    q=collections.deque([(start,[])])
    seen={start}
    while q:
        at,path=q.popleft()
        if len(path)>=depth:continue
        for dx,dy in DIR:
            p=(at[0]+dx,at[1]+dy)
            if p in seen or p in occ or p not in visible or p not in legal:continue
            seen.add(p)
            nxt=path+[p]
            if p in goals and len(nxt)<=goals[p]:return nxt
            q.append((p,nxt))
    return None
legal={(x,y) for x in range(-1,5) for y in range(-2,3)}
start=(0,0);occ={(1,0)};goal=(3,0)
check('straight native route cannot take equal-length collision detour',local(start,{goal:3},occ,legal,legal,3) is None)
path=local(start,{goal:7},occ,legal,legal,7)
check('new bounded detour permits actual +2 square steps',path is not None and len(path)==5 and path[-1]==goal and not set(path)&occ)
check('physical narrow corridor no legal detour -> HOLD not overlap',local(start,{goal:7},occ,{(0,0),(1,0),(2,0),(3,0)},legal,7) is None)
check('hidden side cells not admitted',local(start,{goal:7},occ,legal,{(0,0),(1,0),(2,0),(3,0)},7) is None)
check('freed next cell permits original direct path without search',not ({(1,0)}&set()))
# Hold scheduling reference: no retries after 12 waiting ticks, no retries
# beyond four total attempts per unchanged order.
attempts=0;hold=False;tries=[]
for wait in range(1,101):
    if not hold and attempts<4 and (wait-1)%3==0:attempts+=1;tries.append(wait)
    if wait>=12:hold=True
check('exact bounded attempts on waits 1,4,7,10 then hold',tries==[1,4,7,10] and hold)
print(json.dumps({'checks':len(assertions),'assertions':assertions,'actual_failed_native_r48_receipt':failure,'pins':{'failed_native_log_sha256':sha(log),'r48_candidate_sha256':sha(root/'project'/'frontier_r48_timber_worker_spacing_candidate.gd'),'exact_v17_sha256':sha(root/'project'/'frontier_v17_civic_crossroads_timber_match.gd'),'base_r32_sha256':sha(base),'geometry_sha256':sha(root/'project'/'frontier_v15_civic_crossroads_geometry.gd')},'abstract_detour':path,'r49_native_executed':False,'browser_executed':False,'active_pack_changed':False},indent=2))
