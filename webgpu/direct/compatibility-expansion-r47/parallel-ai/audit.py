#!/usr/bin/env python3
"""Detached R47 strategy/geometry contract check. No Godot or browser."""
import argparse,hashlib,json,math,re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--layout",type=Path,required=True);p.add_argument("--v45-model",type=Path,required=True);p.add_argument("--v45-geometry",type=Path,required=True);p.add_argument("--r46-ai",type=Path,required=True);p.add_argument("--r46-route-receipt",type=Path,required=True);p.add_argument("--native-project",type=Path,required=True);p.add_argument("--result",type=Path,required=True);x=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins={str(x.layout):"f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557",str(x.v45_model):"18572f4dcf3b3efe8863e7cc7222e4db952cada2aaaa33f2f63d8da494bd138e",str(x.v45_geometry):"6c2a275dc31bc134e3f5302d21468b56d285dbeb2a63adfb5175e5bfeb3fa80a",str(x.r46_ai):"b38621824b443088bfee2f6dfca6ff3af0f4668840e7f6ba935f775c5525aee7",str(x.r46_route_receipt):"08c1d5f6c578f40a7a69a2d513fb29f7b527e72cf03fc2eab828c4052b11f3ba"}
extra={"frontier_conquest_ai.gd":"c557d9325e61bb53f801fd525d1203404c7da481658320b6ec06bb8bb4baa188","frontier_v36_civic_crossroads_food_access_ai.gd":"e5d55c504b481840c8bdf4ac7ba81d9ddf1e1b49089db2786a60e626371b0fe4","frontier_v9_roster_preview_ai.gd":"f41b74c6e3a17ebade067883924b0207b1bd2138c043a0c987db885d3cf5001a","frontier_v9_pocket_guarded_economy_ai.gd":"812cb887fa183281eb2a5ede97ffe1594dcb2726e3584602739d38dd7c7417f2","guard_bounded_second_haul_ai.gd":"131e7083fb0338f06c59be11a114adbb55e91c909dc8f2084df5f1394749e8c8","frontier_realm_ai.gd":"ab707df96024e765cc0582c6b17754ef4f4a9fd4c849fd10a8a34e6a8e1549c3","frontier_realm_compact_fortification_ai.gd":"45b5b786c5d63ed363adcbaed2a9439f16d6b1d89cea44c03158924ced8e93a8","frontier_team_ai.gd":"d3799a987654080c3f6c55a199a7f4017ed939ecfeb654fcc239ed201a984ce2","frontier_map_layout.gd":"b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b"}
pins.update({str(x.native_project/n):v for n,v in extra.items()})
checks=[]
def ck(n,v):
 assert v,n;checks.append(n)
ck("all exact inherited source/geometry/route receipt pins",all(sha(Path(k))==v for k,v in pins.items()))
r=json.loads(x.r46_route_receipt.read_text());ck("R46 actual route qualification is PASS but not full AI",r["pass"] and r["checks"]==20 and r["end_tick"]==2 and "No Web host/export" in r["scope_detail"])
d=json.loads(x.layout.read_text());seats=d["seats"];flags=[tuple(v) for v in d["flags"]]
def sub(a,b):return(a[0]-b[0],a[1]-b[1])
def add(a,b):return(a[0]+b[0],a[1]+b[1])
def D(a):return max(abs(a[0]),abs(a[1]),abs(sum(a)))
def reflection(a):return(-a[0],a[0]+a[1])
def canonical(i,a):return a if i<3 else reflection(a)
def W(a):return(a[0]+.5*a[1],math.sqrt(3)*.5*a[1])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def rot(a,n):
 for _ in range(n):a=(-a[1],sum(a))
 return a
# Copy of only the public static geometry ranking branch, no hidden live state.
def lane(s):return [flags.index(tuple(r[-1])) for r in seats[s]["routes"]]
def rank(s,j,at,visible=False,owner=None,hostile=False,army=2,allies=(),committed=-1):
 if visible and owner=="allied":return math.inf
 k=lane(s).index(j) if j in lane(s) else -1
 return D(sub(at,flags[j]))+(22 if k<0 else -12 if k==0 else -4)+(16 if visible and hostile and army<4 else 0)+20*allies.count(j)+(-6 if committed==j else 0)+j*.0001
rows=[]
for i,s in enumerate(seats):
 old=rot((0,0),0 if i<3 else 2);keep=tuple(s["keep"]);entry=tuple(s["entry"]);route=s["routes"][0]
 scouts=[tuple(route[j]) for j in (0,2,4)]
 targets=lane(i);open_flag=min(range(7),key=lambda j:rank(i,j,entry))
 rows.append({"seat":i,"old_guessed_keep":old,"actual_public_keep":keep,"scout_anchors":scouts,"keep_distances":[D(sub(q,keep)) for q in scouts],"primary":targets[0],"secondary":targets[1:],"opening_rank_choice":open_flag,"primary_route_cells":len(route)})
ck("R46 inherited radial base_ring=0 targets all six keeps at incorrect origin",all(v["old_guessed_keep"]!=v["actual_public_keep"] for v in rows) and "base_ring=0;inner_ring=0" in x.v45_geometry.read_text() and "Vector2i(match_state.map.base_ring,0)" in (x.native_project/"frontier_conquest_ai.gd").read_text())
ck("R47 exact actual distinct public keep cells",len(set(v["actual_public_keep"] for v in rows))==6)
ck("R47 three scout choices are true first-artery public points within 5–9 cells of actual keep",all(v["keep_distances"]==[5,7,9] for v in rows))
ck("entry scout and all public artery priorities mirror between teams",all(reflection(q)==tuple(rows[i+3]["scout_anchors"][j]) for i in range(3) for j,q in enumerate(rows[i]["scout_anchors"])) and all(lane(i)==lane(i+3) for i in range(3)))
ck("three opening lane choices independently target -90, centre and +90", [r["opening_rank_choice"] for r in rows]==[2,0,5,2,0,5])
ck("visible allied ownership excludes flag from objective ranking and hidden state irrelevant",all(math.isinf(rank(i,lane(i)[0],tuple(seats[i]["entry"]),True,"allied")) and rank(i,lane(i)[0],tuple(seats[i]["entry"]),False,"allied",True)==rank(i,lane(i)[0],tuple(seats[i]["entry"])) for i in range(6)))
ck("canonical inverse matches V45 involutory reflection",all(canonical(3,reflection((q,z)))==(q,z) for q in range(-15,16) for z in range(-15,16)))
heading=W((0,-1));base=W((1,0));dirs=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
def score(seat,a):
 rel=W(a);side=W(canonical(seat,(1,0)));ss=math.copysign(1,cross(heading,side))
 progress=dot(rel,heading);lateral=cross(heading,rel)*ss
 return progress-1.15*abs(lateral-min(6,progress*.46))
def step(seat,at):
 cand=[add(at,canonical(seat,k)) for k in dirs]
 cand=[a for a in cand if D(a)<=24 and dot(W(a),heading)>dot(W(at),heading)+.01]
 return sorted(cand,key=lambda a:(-round(score(seat,a),10),canonical(seat,a)))[0] if cand else at
traces=[]
for i in (0,3):
 a=(0,0);path=[a]
 for _ in range(12):
  a=step(i,a);path.append(a)
 traces.append(path)
ck("public north-front survey has nonzero progress at centre and mirrored own-side path on empty test geometry",traces[0][1]!=(0,0) and all(reflection(a)==b for a,b in zip(*traces)))
ck("public survey moves adjacent and remains inside old limit without inspecting actual stock rows",all(D(sub(a,b))==1 and D(b)<=24 for q in traces for a,b in zip(q,q[1:])))
ck("centre exact V45 scenario has six physical finite stock slots; old centre exclusion is not applicable",len([s for s in d["neutral_stocks"] if s["flag"]==0])==6)
src=Path(__file__).parent/"frontier_r47_parallel_fronts_strategy_ai.gd";s=src.read_text()
ck("candidate only extends exact R46 controller; unqualified update denied",s.startswith('extends "res://frontier_r46_parallel_fronts_ai.gd"') and "if not _lab_model(match_state):return\n\tsuper.update()" in s)
ck("actual route anchors and canonical reflection replace old ring guesses","return match_state.map.seats[i].keep" in s and "return route[mini(index,route.size()-1)]" in s and "return match_state.map.seat_local(c-origin,seat)" in s)
ck("new centre movement is through one accepted native order with old guard/deadline machinery",s.count("g.order_move(")==1 and "if not g.order_move(seat,worker,f.pos):return false" in s and "_guard_choice(seat,0)" in s and "return super._satellite_tick" in s and "g.ticks+PROBE_INTERVAL" in s)
ck("lane counter can choose only ordinary fee-affordable units; delegates one inherited recruitment","kind not in [\"spear\",\"bow\"]" in s and "g.unit_spec(preference).cost" in s and "MatchState.CLAIM_PRICE" in s and "budget.get(seat,[0,0,0])" in s and s.count("super._try_recruit(seat,p,facility,preference)")==1 and not re.search(r"\b(?:g|match_state)\.(train|_spawn|_create_stock|gather|attack|build_open)\(",s))
ck("no bank/people/stock/outpost/terrain mutation, artificial spawn or hidden stock planning",not any(t in s for t in ['.bank[0]=','.bank[1]=','.bank[2]=','.hp=','.left=','neutral_stock_rows','._spawn(','._create_stock(','._advance(','distances_from(']))
out={"scope":"detached public-geometry/ranking analog and static source assertions only; not GDScript parse/run, native AI result, opponent balance, export or Web","checks":checks,"pass":True,"check_count":len(checks),"candidate_source_sha256":sha(src),"exact_source_pins":{Path(k).name:v for k,v in pins.items()},"actual_r46_route_receipt":sha(x.r46_route_receipt),"actual_geometry_anchor_rows":rows,"detached_empty_frontage_survey":traces}
x.result.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print("PASS",len(checks))
