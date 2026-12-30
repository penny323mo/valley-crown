#!/usr/bin/env python3
"""Independent integer-grid candidate planner (not Godot, renderer, save or runtime).
Uses source-pinned V35 home stock/keep geometry and new mirrored 3-lane layout.
"""
from collections import deque
from pathlib import Path
import json, math, hashlib
D=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
R=168; PITCH=90; Q=50
ID="v44_civic_parallel_fronts_6p_geometry_candidate_v1"
PAIR_OFFSETS=[((-15,-8),0,330,1),((-11,3),1,140,2),((-23,8),2,120,2),((16,-12),2,120,1),((-21,13),1,140,2),((19,8),0,330,1),((34,-16),1,140,2),((31,-5),1,140,2),((26,5),1,140,2),((18,16),1,140,2)]
YARDS=((-9,-8),(0,-11),(9,-8),(-9,8),(0,11),(9,8))
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def reflect(p):return -p[0],p[0]+p[1]
def rad(p):return max(abs(p[0]),abs(p[1]),abs(sum(p)))
def area(p,r):return {add(p,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if rad((x,y))<=r}
def local(p,k,t):return add(k,reflect(p) if t else p)
def cart(p):return p[0]+.5*p[1],math.sqrt(3)*.5*p[1]
def cart_sq(p):x,y=cart(p);return x*x+y*y
def bfs(start, domain, target=None, dirs=D):
    if start not in domain:return {}
    queue=deque([start]); prev={start:None}
    while queue:
        p=queue.popleft()
        if p==target:return prev
        for d in dirs:
            n=add(p,d)
            if n in domain and n not in prev:prev[n]=p;queue.append(n)
    return prev
def path(start,target,domain):
    # Stable ordered by metric to target, then canonical coordinates.
    queue=deque([start]);prev={start:None}
    if start not in domain or target not in domain:return []
    while queue:
        p=queue.popleft()
        if p==target:
            points=[]
            while p is not None:points.append(p);p=prev[p]
            return points[::-1]
        for n in sorted((add(p,d) for d in D), key=lambda c:(rad(sub(c,target)),c)):
            if n in domain and n not in prev:prev[n]=p;queue.append(n)
    return []
def depths(start,domain):
    q=deque([start]); dist={start:0}
    while q:
        p=q.popleft()
        for d in D:
            n=add(p,d)
            if n not in dist and n in domain:dist[n]=dist[p]+1;q.append(n)
    return dist
def nearest(dist,points):return min((dist[p] for p in points if p in dist),default=-1)
def width_mask(points):
    return {add(c,d) for c in points for d in [(0,0),*D]}
def fail(c,msg):
    if not c:raise RuntimeError(msg)
def home_template():
    points=set()
    for y in range(-44,45):
        for x in range(-44,45):
            wx,wy=cart((x,y))
            if (abs(wx)/32)**4+(abs(wy)/24)**4<=1 or (abs(x)/22)**4+(abs(y)/14)**4<=1:points.add((x,y))
    return points
def role_mask(half):
    # Native convex overlap (rotation union) equivalent SAT.
    h=.85*.5; z=.85/math.sqrt(3)
    tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
    def overlap(a,b):
        for poly in (a,b):
            for p,q in zip(poly,poly[1:]+poly[:1]):
                dx,dy=q[0]-p[0],q[1]-p[1]; axis=(-dy,dx)
                norm=math.hypot(*axis); axis=(axis[0]/norm,axis[1]/norm)
                aa=[i*axis[0]+j*axis[1] for i,j in a];bb=[i*axis[0]+j*axis[1] for i,j in b]
                if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
        return True
    polygons=[]
    for i in range(6):
        c=math.cos(i*math.pi/3);s=math.sin(i*math.pi/3)
        polygons.append([(x*c-y*s,x*s+y*c) for x,y in [(-half[0],-half[1]),(half[0],-half[1]),half,(-half[0],half[1])]])
    out=[]
    for p in sorted(area((0,0),4)):
        x,y=cart(p);x*=.85;y*=.85
        if any(overlap([(a+x,b+y) for a,b in tile],poly) for poly in polygons):out.append(p)
    return out
def plan():
    interior=area((0,0),R-1)
    home=home_template()
    teams=[]
    forts=[]; allsolid=set(); allhomes=set(); stock_rows=[]
    flags=[(0,r) for r in (0,-135,-90,-45,45,90,135)]
    for t in (0,1):
        for row in (-1,0,1):
            k=(Q,row*PITCH-Q//2); k=reflect(k) if t else k
            e=local((-5,0),k,t)
            homecells={local(c,k,t) for c in home}
            fail(homecells<=interior,"home out of bounds")
            fail(not allhomes&homecells,"home overlap")
            fail(all(all(rad(sub(c,f))>7 for f in flags) for c in homecells),"flag collar in home")
            allhomes|=homecells
            km=area(k,4)-area(e,1)
            fail(len(km)==60,"keep gate")
            fail(not allsolid&km,"keep overlap")
            allsolid|=km; forts.append(km)
            stock=[]
            for p,kind,amount,sr in PAIR_OFFSETS:
                c=local(p,k,t);mask=area(c,sr)
                fail(mask<=homecells and not allsolid&mask,"private stock overlap/home")
                allsolid|=mask
                stock.append((c,kind,amount,sr))
            stock_rows.append(stock)
            teams.append(dict(team=t,row=row,keep=k,entry=e,home=homecells,stock=stock))
    free=interior-allsolid
    wide={p for p in free if all(add(p,d) in free for d in D)}
    lane_paths=[]; arteries=set()
    for seat,z in enumerate(teams[:3]):
        # Each front owns the matching centerline and both adjacent objectives.
        t=z["row"]*PITCH; starts=z["entry"]
        goals=[(0,t),(0,t-PITCH//2),(0,t+PITCH//2)]
        def try_lanes(order):
            result=[]; forbidden=set()
            for goal in order:
                points=path(starts,goal,wide-forbidden)
                if not points:return None
                result.append(points)
                forbidden|={q for p in points if rad(sub(p,starts))>3 for q in area(p,2) if rad(sub(q,starts))>3}
            return result
        import itertools
        paths=None
        for order in itertools.permutations(goals):
            found=try_lanes(order)
            if found:
                paths=[found[order.index(g)] for g in goals];break
        fail(paths is not None,f"no three independent lanes seat{seat}")
        lane_paths.append(paths)
        for lane in paths:arteries|=width_mask(lane)
    for paths in lane_paths[:3]:
        reflected=[[reflect(c) for c in path_] for path_ in paths]
        lane_paths.append(reflected)
        for path_ in reflected:arteries|=width_mask(path_)
    # Symmetric neutral resources. Physical masks on both sides, plus odd
    # iron seam on reflection axis.  Seven objective positions are kept.
    neutral=[]; claimed=set(); protected=allhomes|arteries|allsolid|set(flags)
    for i,flag in enumerate(flags):
        budget=(50,50,20) if i==0 else (230,260,85)
        for kind,amount in enumerate(budget):
            each=10 if kind==2 and i!=0 else amount//2; odd=amount-2*each
            # Put parity seam on the fixed axis, preserving exact side amounts; outer iron retains a 65-unit central seam.
            # Radius-one mask is conservative even for ordinary flag primary stock.
            chosen=None
            for q in range(8,25):
                for dr in range(-18,19):
                    c=add(flag,(q,dr-q//2)); c2=reflect(c)
                    m=area(c,1)|area(c2,1)
                    if len(m)!=14 or not m<=interior or m&(protected|claimed):continue
                    if any(rad(sub(x,f))<=7 for x in m for f in flags):continue
                    chosen=(c,c2,m);break
                if chosen:break
            fail(chosen is not None,f"neutral pair no room {i} {kind}")
            c,c2,m=chosen;claimed|=m
            neutral.extend([dict(flag=i,cell=c,kind=kind,amount=each,radius=1),dict(flag=i,cell=c2,kind=kind,amount=each,radius=1)])
            if odd:
                seam=None
                for dr in [*range(-21,-7),*range(8,22)]:
                    c=add(flag,(0,dr));m=area(c,1)
                    if m<=interior and not m&(protected|claimed) and all(rad(sub(x,f))>7 for x in m for f in flags):
                        seam=(c,m);break
                fail(seam is not None,f"neutral iron seam no room {i}")
                c,m=seam;claimed|=m;neutral.append(dict(flag=i,cell=c,kind=kind,amount=odd,radius=1))
    allsolid|=claimed;free=interior-allsolid
    housing=role_mask((1.10,.90));fail(len(housing)==13,"housing mask native comparison")
    barracks=role_mask((1.54,.92));fail(len(barracks)==19,"barracks mask native comparison")
    rows=[]
    for s,z in enumerate(teams):
        e=z["entry"];k=z["keep"];t=z["team"]
        d=depths(e,free); domicile=z["home"]&free
        home_d=depths(e,domicile)
        fail(len(home_d)==len(domicile),"home disconnected")
        ext=[width_mask(m)-m for m in forts]
        rival_by_seat={i:nearest(d,ext[i]) for i in range(6) if teams[i]["team"]!=t}
        rivals=list(rival_by_seat.values())
        opposed=(s+3)%6
        fail(rival_by_seat[opposed]==min(rivals),"paired lane is not nearest rival")
        # Mimic exact native muster drive canonical q direction and across axis.
        drive={add(e,reflect((x,y)) if t else (x,y)) for x in range(-6,2) for y in range(-1,2)}
        # Roster not bound yet: subtract worst-case nine unit-occupied candidate footprints
        # (not actual spawn positions) and report raw+screened counts.
        raw={}; screened={}
        for name,mask in [("housing",housing),("barracks",barracks)]:
            n=0
            for c in domicile:
                if any(rad(sub(c,f))<=6 for f in flags):continue
                if c in {local(y,k,t) for y in YARDS}:continue
                m={add(c,q) for q in mask}
                if not m<=domicile or m&arteries or (rad(sub(c,e))<=5 and m&drive):continue
                if not (width_mask(m)-m)&free:continue
                n+=1
            raw[name]=n;screened[name]=max(n-9*len(mask),0)
        routes=lane_paths[s]
        route_masks=[width_mask(x) for x in routes]
        fail(all(m<=free for m in route_masks),"width three failed")
        fail(all(not any(rad(sub(q,e))>4 for q in a&b) for i,a in enumerate(route_masks) for b in route_masks[i+1:]),"width masks overlap past opening")
        contact=[sorted(nearest(d,area(c,3)) for c,kind,amt,sr in z["stock"] if kind==kind_) for kind_ in range(3)]
        rows.append(dict(seat=s,team=t,row=z['row'],entry=e,keep=k,home_cells=len(domicile),housing_candidates_static_upper=raw['housing'],housing_candidates_conservative_9_actor_lower=screened['housing'],barracks_candidates_static_upper=raw['barracks'],stock_contact_steps=contact,private_budget=[sum(amt for c,kind,amt,sr in z["stock"] if kind==j) for j in range(3)],rival_keep_steps=sorted(rivals),rival_keep_by_seat=rival_by_seat,opposed_seat=opposed,opposed_keep_steps=rival_by_seat[opposed],nearest_rival_steps=min(rivals),flag_steps=[d.get(f,-1) for f in flags],route_steps=[len(path_)-1 for path_ in routes],reachable_global=len(d)))
    fail(all(row["home_cells"]>=2759 for row in rows),"90% home reach")
    fail(all(row["housing_candidates_conservative_9_actor_lower"]>=1712 for row in rows),"90% housing screen")
    fail(all(row["reachable_global"]==len(free) for row in rows),"world connectivity")
    rival=[row["nearest_rival_steps"] for row in rows]
    fail(min(rival)>0 and max(rival)<=1.1*min(rival),"max pressure delta 10%")
    fail(all(row["stock_contact_steps"]==rows[0]["stock_contact_steps"] and row["private_budget"]==[660,840,240] for row in rows),"private contact/amount parity")
    club=[min(row["flag_steps"][i] for row in rows if row["team"]==t) for i in range(len(flags)) for t in (0,1)]
    fail(all(club[i]==club[i+1] for i in range(0,len(club),2)),"team neutral earliest parity")
    manifest={"schema":ID,"scope":"independent integer-grid geometry candidate only, no runtime/codec/preview/save bindings", "radius":R,"cell_m":.85,"map_size":2*R+1,"teams":[0,0,0,1,1,1],"team_reflection":"(-q,q+r)","row_pitch":PITCH,"q_offset":Q,"home_local_polygon_cells":sorted(home),"local_stocks":[dict(cell=p,kind=kind,amount=amt,radius=r) for p,kind,amt,r in PAIR_OFFSETS],"seats":[dict(seat=i,team=z["team"],row=z["row"],entry=z["entry"],keep=z["keep"],routes=lane_paths[i]) for i,z in enumerate(teams)],"flags":flags,"neutral_stocks":neutral,"keep_local_cells":sorted(area((0,0),4)-area((-5,0),1)),"housing_mask":housing,"barracks_mask":barracks}
    result={"scope":"Python independent candidate geometry; exact full-grid BFS and masks in candidate; not native setup, actors, fog, paid construction, runtime, rendering, phone or win fairness","schema":ID,"interior_cells":len(interior),"walkable_cells":len(free),"walkable_pct":100*len(free)/len(interior),"blocked_cells":len(allsolid),"artery_cells":len(arteries),"seats":rows,"nearest_rival_min_max":(min(rival),max(rival)),"nearest_rival_ratio":max(rival)/min(rival),"neutral_team_earliest_steps":[club[i:i+2] for i in range(0,len(club),2)],"neutral_totals":[[sum(x['amount'] for x in neutral if x['flag']==i and x['kind']==k) for k in range(3)] for i in range(len(flags))]}
    return manifest,result
if __name__=="__main__":
    m,r=plan()
    out=Path(__file__).parent
    for filename,value in [('candidate-layout.json',m),('audit-result.json',r)]:
        (out/filename).write_text(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(r,indent=2))
