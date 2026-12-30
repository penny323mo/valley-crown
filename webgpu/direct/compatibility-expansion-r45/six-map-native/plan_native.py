#!/usr/bin/env python3
"""R45 candidate, independent geometry-only proof, no Godot/browser."""
from base_plan_r44 import *
from pathlib import Path
from copy import deepcopy
from itertools import product
ID="v45_civic_parallel_fronts_6p_native_geometry_candidate_v1"
MODEL="v45_civic_parallel_fronts_6p_native_model_candidate_v1"
BASE_SHA="86ac3f9163e5abf733e6c438098b4ddc6037e868aebecca9e216d9779a43ae7d"
JOBS=[0,0,1,4,2,5,3]; MIN_SPACING=2.75
def contact_depths(center,domain):
    seeds=area(center,3)&domain
    q=deque(sorted(seeds)); dist={p:0 for p in seeds}
    while q:
        p=q.popleft()
        for delta in D:
            n=add(p,delta)
            if n in domain and n not in dist:dist[n]=dist[p]+1;q.append(n)
    return dist
def localize(p,k,t):return reflect(sub(p,k)) if t else sub(p,k)
def main():
    root=Path(__file__).parent
    raw=(root/'base-layout-r44.json').read_bytes()
    fail(hashlib.sha256(raw).hexdigest()==BASE_SHA,'base manifest changed')
    base=json.loads(raw)
    home=set(map(tuple,base['home_local_polygon_cells'])); local_keep=set(map(tuple,base['keep_local_cells']))
    seats=base['seats']; interior=area((0,0),167)
    homes=[]; keep_masks=[]; private=[]; home_all=set(); allsolid=set()
    routes=[]; arteries=set()
    for z in seats:
        k=tuple(z['keep']);t=z['team']
        h={local(c,k,t) for c in home};f={local(c,k,t) for c in local_keep}
        stock=[(local(tuple(s['cell']),k,t),int(s['kind']),int(s['amount']),int(s['radius'])) for s in base['local_stocks']]
        masks={p for c,_,_,r in stock for p in area(c,r)}
        fail(len(masks)==154 and len(f)==60 and not masks&f,'exact home masks')
        homes.append(h);keep_masks.append(f);private.append(stock)
        home_all|=h;allsolid|=masks|f
        lane=[list(map(tuple,p)) for p in z['routes']]
        routes.append(lane)
        for p in lane:arteries|=width_mask(p)
    nrows=base['neutral_stocks'];flags=list(map(tuple,base['flags']))
    for r in nrows:allsolid|=area(tuple(r['cell']),int(r['radius']))
    # Deterministic, physically bounded mirrored stone ridges in the gaps
    # behind or between home estates. Distinct irregular elliptical edges.
    # Exact current route, flag and stock masks preserved.
    protected=width_mask(home_all|arteries|allsolid|set(flags))
    ridges=[]; ridge_cells=set()
    for center in [(100,-99),(100,-24),(100,33),(100,82),(86,-73),(86,18),(76,-150),(116,-139),(76,27),(132,-56),(132,-11),(115,-41),(116,-91),(115,8),(86,-130),(90,54)]:
        for rx,ry in [(14,8),(12,10),(10,8),(8,6)]:
            c=center
            local_mask=set()
            for x in range(-rx-1,rx+2):
                for y in range(-ry-1,ry+2):
                    p=(x,y)
                    wx,wy=cart(p)
                    # Ellipse plus bounded deterministic edge perturbation.
                    if (wx/rx)**2+(wy/ry)**2 <= 1.+.12*((x*73+y*31)%7-3)/3.:
                        local_mask.add(add(c,p))
            orbit=local_mask|{reflect(p) for p in local_mask}
            if len(orbit)<150 or not orbit<=interior or orbit&(protected|width_mask(ridge_cells)):continue
            if len(ridge_cells)+len(orbit)>3000:continue
            ridges.append({"center":c,"mirrored_center":reflect(c),"radii":(rx,ry),"cells":sorted(orbit)})
            ridge_cells|=orbit
            break
        if len(ridge_cells)>=1800:break
    fail(len(ridge_cells)>=1200,f'insufficient off-home ridge terrain {len(ridge_cells)}')
    allsolid|=ridge_cells; free=interior-allsolid
    fail(not arteries&allsolid,'ridge blocks road')
    # Reserve actual nine actors before selecting pads, all six exact common
    # local candidates permitted. Existing seven job indices preserved.
    local_free=set.intersection(*(set(localize(p,tuple(z['keep']),z['team']) for p in homes[i]&free) for i,z in enumerate(seats)))
    local_road=set.union(*(set(localize(p,tuple(z['keep']),z['team']) for p in arteries&homes[i]) for i,z in enumerate(seats)))
    local_entry=(-5,0)
    drive={(local_entry[0]+x,local_entry[1]+y) for x in range(-6,2) for y in range(-1,2)}
    options=[p for p in local_free-local_road-drive if p!=local_entry and -16<=cart(p)[0]<=-4 and abs(cart(p)[1])<=10]
    dists={j:contact_depths(tuple(base['local_stocks'][j]['cell']),local_free) for j in set(JOBS)}
    baseline={j:dists[j][local_entry] for j in set(JOBS)}
    opts=[]
    for i in range(9):
        if i<7:
            j=JOBS[i]
            values=[p for p in options if p in dists[j] and abs(dists[j][p]-baseline[j])<=5]
            key=lambda p:(6*abs(dists[j][p]-baseline[j])+.20*cart_sq(sub(p,(-8,0))),p)
        else:
            ref=(-9,-2) if i==7 else (-7,2)
            values=options;key=lambda p:(cart_sq(sub(p,ref)),p)
        opts.append(sorted(values,key=key))
    order=sorted(range(9),key=lambda i:len(opts[i])); chosen={}
    budget=250000
    def fill(n):
        nonlocal budget
        if n==9:return True
        i=order[n]
        for p in opts[i]:
            budget-=1
            if budget<0:return False
            if any(cart_sq(sub(p,q))<MIN_SPACING**2-1e-5 for q in chosen.values()):continue
            chosen[i]=p
            if fill(n+1):return True
            del chosen[i]
        return False
    fail(fill(0),'no common opening roster')
    roster=[chosen[i] for i in range(9)]
    # Plan six exact separated yard radius-four masks, maintaining all home
    # service paths after reserving all six full pads simultaneously.
    reserved_roster=set(roster)|drive|{local_entry}
    # Fix a real shortest service trace to each stock before pad search.
    # This drastically bounds failed full-home flood candidates.
    home_prev=bfs(local_entry,local_free)
    home_depth=depths(local_entry,local_free)
    for st in base['local_stocks']:
        target=min(area(tuple(st['cell']),3)&home_depth.keys(),key=lambda p:(home_depth[p],p))
        while target is not None:
            reserved_roster.add(target);target=home_prev[target]
    pad_opts=[]
    for nominal in YARDS:
        choices=[]
        for c in local_free:
            if rad(sub(c,nominal))>16:continue
            mask=area(c,4)
            if not mask<=local_free or mask&(local_road|reserved_roster):continue
            choices.append(c)
        pad_opts.append(sorted(choices,key=lambda p:(rad(sub(p,nominal)),cart_sq(sub(p,nominal)),p)))
    order=sorted(range(6),key=lambda i:len(pad_opts[i])); chosen_pads={}; attempts=0;pad_budget=3000
    def select_pads(n,covered):
        nonlocal attempts,pad_budget
        if n==6:
            attempts+=1
            # Actual full reserve leaves every remaining home cell reachable.
            available=local_free-covered
            seen=depths(local_entry,available)
            if len(seen)!=len(available):return False
            # All 10 stock contacts remain physically reachable, ≤1 extra
            # step from exact no-foundation home baseline.
            d0=depths(local_entry,local_free)
            for c in base['local_stocks']:
                p=tuple(c['cell'])
                if nearest(seen,area(p,3))<0 or nearest(seen,area(p,3))>nearest(d0,area(p,3))+1:return False
            # All six suggested full masks have an exact reachable perimeter.
            return all((area(c,5)-area(c,4))&seen.keys() for c in chosen_pads.values())
        i=order[n]
        for p in pad_opts[i]:
            pad_budget-=1
            if pad_budget<0:return False
            mask=area(p,4)
            if covered&mask:continue
            chosen_pads[i]=p
            if select_pads(n+1,covered|mask):return True
            del chosen_pads[i]
        return False
    fail(select_pads(0,set()),'no six common complete pads without cutting local stock paths')
    pads=[chosen_pads[i] for i in range(6)]; pad_masks=set.union(*(area(p,4) for p in pads))
    # Recheck literal actual seats after reflection, no canonical approximations.
    housing=role_mask((1.10,.90)); rows=[]
    for i,z in enumerate(seats):
        k=tuple(z['keep']); t=z['team'];e=tuple(z['entry'])
        d=depths(e,free); domain=homes[i]&free
        home_d=depths(e,domain)
        fail(len(home_d)==3065 and len(d)==len(free),'ridge home/global connectivity')
        rival={j:nearest(d,width_mask(keep_masks[j])-keep_masks[j]) for j in range(6) if seats[j]['team']!=t}
        fail(min(rival.values())==90 and rival[(i+3)%6]==90,'nearest rival shifted')
        all_seat_pads=[local(p,k,t) for p in pads]; all_seat_roster=[local(p,k,t) for p in roster]
        reserved=set.union(*(area(p,4) for p in all_seat_pads)); remaining=domain-reserved
        gd=depths(e,remaining)
        fail(len(gd)==len(remaining) and len(reserved)==366,'exact six full pads connect home')
        jobs=[]
        for j,actor in enumerate(all_seat_roster):
            fail(actor in remaining and actor not in arteries,'actor reserved or blocked')
            if j<7:
                c=private[i][JOBS[j]][0]; start=contact_depths(c,domain)
                fail(actor in start and abs(start[actor]-start[e])<=5,'actor job path')
                jobs.append(start[actor])
        stock_routes=[nearest(home_d,area(c,3)) for c,*_ in private[i]]
        post=[nearest(gd,area(c,3)) for c,*_ in private[i]]
        fail(all(0<=b<=a+1 for a,b in zip(stock_routes,post)),'pad supply routes')
        fail(all(width_mask(p)<=free for p in routes[i]),'actual road mask')
        actual_drive={local(p,k,t) for p in drive}
        actor_set=set(all_seat_roster)
        static_housing=0
        for c in domain:
            if c in all_seat_pads or any(rad(sub(c,f))<=6 for f in flags):continue
            m={add(c,p) for p in housing}
            if not m<=domain or m&arteries or m&actor_set or (rad(sub(c,e))<=5 and m&actual_drive):continue
            if (width_mask(m)-m)&free:static_housing+=1
        fail(static_housing>=1712,'housing capacity below target')
        rows.append(dict(seat=i,opposed_steps=rival[(i+3)%6],home_cells=len(home_d),reserved_pad_cells=len(reserved),remaining_connected_after_all_pads=len(gd),housing_geometric_candidate_with_actual_roster=static_housing,roster=all_seat_roster,role_job_steps=jobs,supply_steps_before_pads=stock_routes,supply_steps_after_pads=post,flag_steps=[d[f] for f in flags],route_steps=[len(p)-1 for p in routes[i]]))
    for i in range(3):
        for field in ['role_job_steps','supply_steps_before_pads','supply_steps_after_pads','flag_steps','route_steps','home_cells','housing_geometric_candidate_with_actual_roster']:
            fail(rows[i][field]==rows[i+3][field],f'paired mirror {field}')
    for fi in range(7):
        fail(min(row['flag_steps'][fi] for row in rows[:3])==min(row['flag_steps'][fi] for row in rows[3:]),'flag earliest parity')
    fail(all(row['role_job_steps']==rows[0]['role_job_steps'] for row in rows),'all seat opening contacts')
    # Reachability at every neutral physical radius-one perimeter after ridges.
    d=depths(tuple(seats[0]['entry']),free)
    fail(all(nearest(d,area(tuple(s['cell']),2)-area(tuple(s['cell']),1))>=0 for s in nrows),'neutral perimeter inaccessible')
    candidate=deepcopy(base)
    candidate['schema']=ID;candidate['scope']='R45 independent native model setup candidate, no runtime or codec binding'
    candidate['model_identity']=MODEL;candidate['base_manifest_sha256']=BASE_SHA
    candidate['terrain_ridges']=ridges;candidate['terrain_ridge_cells']=sorted(ridge_cells)
    candidate['local_roster']=roster;candidate['local_pads']=pads;candidate['local_muster_drive']=sorted(drive)
    for i,z in enumerate(candidate['seats']):
        z['roster']=rows[i]['roster']; z['pads']=[local(p,tuple(z['keep']),z['team']) for p in pads]
    result=dict(schema=ID,scope='candidate Python geometry only; no native parse/model/tick, full legality, AI play, save, rendering or deployment',ridge_count=len(ridges)*2,ridge_cells=len(ridge_cells),walkable_cells=len(free),walkable_pct=100*len(free)/len(interior),roster_job_indexes=JOBS,local_roster=roster,local_pads=pads,pad_search_attempts=attempts,seat_metrics=rows)
    for name,obj in [('candidate-layout.json',candidate),('audit-result.json',result)]:
        (root/name).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
