#!/usr/bin/env python3
"""Exact prior native receipts and detached 2P public-grid/route contract audit.
No current native run, game asset load, full geometry reconstruction or browser."""
from argparse import ArgumentParser
from pathlib import Path
import collections,hashlib,json,math,re
a=ArgumentParser(description=__doc__);a.add_argument("repo",type=Path);a.add_argument("native",type=Path);a.add_argument("candidate",type=Path);a.add_argument("--result",type=Path,required=True);x=a.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
receipt=x.repo/"webgpu/direct/compatibility-expansion-r34/maps/native_matrix_result.json"
compiled=x.candidate/"package/assets/current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json"
scene=x.candidate/"package/runtime/compatibility-expansion-r45-scene.mjs"
launcher=x.candidate/"package/vc-compat-expansion-r45-launch.js"
pins={receipt:"f6fc9ebe28bdf664b4e965413d06235931fe086df4e23ffc9d93d623d2b2009e",compiled:"2fafe2f89520668123752df6a968ca62f43d896409cbe06acbb4304a290f5709",scene:"9aaea6032530f73308812974d1349b6d50d7c48980623f065ee52e5b123ce5fd",launcher:"ab3dd1325fd2fa2c4aa0d3850d5d65e64910a487a049c89b90db06aea91a2f1f"}
srcpins={"frontier_team_match.gd":"805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f","frontier_map_layout.gd":"b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b","frontier_v15_civic_crossroads_geometry.gd":"069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1","frontier_v17_civic_crossroads_timber_match.gd":"0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691","frontier_v19_civic_crossroads_timber_secure_composition_ai.gd":"a15bac73c5f4d1e38b2513ee3e03d63f574a1c43e2e789d6cd754c0af9ad3004","frontier_v19_civic_crossroads_product_versions.gd":"102005e794959ea4b2cc80b5634d0e88e91269d22fb86b11c8be0dadd827ec7d","frontier_v21_crossroads_webgpu_bridge.gd":"6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b"}
pins.update({x.native/n:v for n,v in srcpins.items()});checks=[]
def ck(n,v):
 assert v,n;checks.append(n)
ck("exact prior receipt/compiled proof/native/old Web gate source hashes",all(sha(k)==v for k,v in pins.items()))
actual=json.loads(receipt.read_text());r=next(q for q in actual["maps"] if q["count"]==2)
ck("actual R34 native 267-check census, no failures, exact current geometry/model source",actual["checks"]==267 and not actual["failures"] and all(srcpins[k]==v for k,v in actual["actual_source_sha256"].items()))
ck("actual qualified old native duel identity and square count",r["model_identity"]=="v17_civic_crossroads_timber_model_2p_v1" and r["map_identity"]=="v15_civic_crossroads_2p_geometry_v1" and r["radius"]==98 and r["width"]==197 and not r["hex"])
ck("actual equal home stock/bank/roster and connected land",r["home_stock_per_seat"]==[[660,840,240]]*2 and r["home_bank_per_seat"]==[[115,110,24]]*2 and r["roster_per_seat"]==[[7,2]]*2 and r["home_connected_open_cells_per_seat"]==[2482,2482] and r["nearest_local_stock_m_per_seat"][0]==r["nearest_local_stock_m_per_seat"][1])
ck("actual equal rival keep distance, opposite teams and three routes",r["equal_rival_keep_distance_all_seats"] and r["nearest_rival_keep_m_per_seat"]==[108.8,108.8] and r["teams"]==[0,1] and r["reserved_routes_per_seat"]==[3,3])
ck("actual neutral resources, 3 flags, 10 outer field stock identities",r["neutral_sites"]==3 and r["satellite_fields"]==10 and r["neutral_stock_per_site"]==[[50,50,20],[230,260,85],[230,260,85]] and r["neutral_stock_total"]==[510,570,190])
prior=json.loads(compiled.read_text())
ck("older exact native compiled 2P New/Cold and paid2/4/6 evidence, not browser/public",prior["actual_native_compiled_new2"]["checks"]==22 and prior["actual_native_compiled_cold2"]["checks"]==30 and prior["actual_native_compiled_paid_2_4_6"]["checks"]==728 and prior["actual_native_compiled_paid_2_4_6"]["actual_all_15_packets_semantic_exact"] and not prior["actual_browser"] and not prior["public"])
ck("current private R45 Web explicitly gates 4P title and 257-wide lineage3 renderer","r.count===4" in launcher.read_text() and "const routeQualified=" in launcher.read_text() and "s.terrain.radius===128&&s.terrain.width===257" in scene.read_text())
# Detached public square grid with real source anchors/stock masks and ring
# BEFORE actual native ridge/pocket/pad refinements. Not final game geometry.
layout=(x.native/"frontier_map_layout.gd").read_text()
geom=(x.native/"frontier_v15_civic_crossroads_geometry.gd").read_text()
def vecs(line):return [tuple(map(int,a)) for a in re.findall(r"Vector2i\((-?\d+),(-?\d+)\)",line)]
stocks=vecs(next(l for l in layout.splitlines() if l.startswith("const VALLEY_STOCKS_2=")))[:6]
rear=vecs(next(l for l in geom.splitlines() if l.startswith("const REAR_WOOD_BELTS:=")).split("4:")[0])
stocks+=rear
assert len(stocks)==10 and "2:[false,98,64,16,3]" in geom and "keep_entry_offset=5 if count==6 else 6" in geom
def neg(a):return(-a[0],-a[1])
def plus(a,b):return(a[0]+b[0],a[1]+b[1])
def area(p,r):return {(p[0]+i,p[1]+j) for i in range(-r,r+1) for j in range(-r,r+1)}
keep=[(64,0),(-64,0)];entry=[(58,0),(-58,0)];neutral=[(0,0),(0,23),(0,-23)]
centres=[[plus(k,q if i==0 else neg(q)) for q in stocks] for i,k in enumerate(keep)]
ck("native source exact 180-degree keep/entry/ten stock centre separation",centres[1]==[neg(q) for q in centres[0]] and entry[1]==neg(entry[0]) and keep[1]==neg(keep[0]))
masks=[area(q,2) for s in centres for q in s]+[area(k,4) for k in keep]
ck("actual source pre-refinement home stock/keep masks nonoverlap and inside domain",sum(map(len,masks))==len(set().union(*masks)) and all(max(abs(q[0]),abs(q[1]))<98 for m in masks for q in m))
domain={(i,j) for i in range(-97,98) for j in range(-97,98)}
walls={q for q in domain if abs(max(abs(q[0]),abs(q[1]))-16)<=2 and min(abs(q[0]),abs(q[1]))>6}
solid=walls.union(*masks);walk=domain-solid
def bfs(start):
 q=collections.deque([start]);d={start:0}
 while q:
  u=q.popleft()
  for step in ((1,0),(0,1),(-1,0),(0,-1)):
   z=plus(u,step)
   if z in walk and z not in d:d[z]=d[u]+1;q.append(z)
 return d
d0,d1=map(bfs,entry)
route_rows=[[D[n] for n in neutral]+[D[entry[1-i]]] for i,D in enumerate((d0,d1))]
ck("detached pre-ridge four-neighbour routes mirror all neutral objectives/opposite entry",route_rows[0][0]==route_rows[1][0] and route_rows[0][1:3]==route_rows[1][1:3][::-1] and route_rows[0][3]==route_rows[1][3])
contacts=[[min(D[q] for q in area(c,3) if q in D) for c in centres[i]] for i,D in enumerate((d0,d1))]
ck("detached actual source stock masks have equal mirrored contact paths",contacts[0]==contacts[1])
# New route code: static proof only, no Godot compiler.
base=Path(__file__).parent
S=(base/"frontier_r47_duel_scope.gd").read_text();V=(base/"frontier_r47_duel_view.gd").read_text();E=(base/"frontier_r47_duel_private.gd").read_text();B=(base/"frontier_r47_duel_render_bridge.gd").read_text();F=(base/"frontier_r47_duel_slot_fence.gd").read_text();P=(base/"proof_duel_native.gd").read_text()
ck("new native route exact 2P count, model/geometry and V19 real AI",all(y in S for y in ['frontier_v17_civic_crossroads_timber_match.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v19_civic_crossroads_timber_secure_composition_ai.gd','g.players.size()!=2','m.radius==98','m.width==197','not m.hex']) and 'g.setup(2,"grand_estates_realm","stronghold","belt","plain"' in E)
ck("separate actual native title callback, no fake match/4P/count fallback","request_lab_new.bind(2,true)" in V and "if count!=2 or not wide" in V and "sim=r.model" in V and "bots=r.bot" in V and "NewCrossroadsDuelTwo" in V)
ck("fresh-only route refuses old save/restore without modifying existing codec","func resume(" in E and 'return {"ok":false,"error":"duel_fresh_only"}' in E and all(y in V for y in ["func restore_lab_text(_text:String)->bool:return false","func _mount_regional_verified(_r:Dictionary,_ver:int=0)->bool:return false","func restore_realm_session(_text:String)->bool:return false"]) and "DeniedSlot.new()" in F)
ck("new distinct host/lineage/2P square basis and actual model/current-mask helpers",all(y in B for y in ["two_authority_profile==='vc-r47-crossroads-duel-two/1'","two_authority_geometry==='v15_civic_crossroads_2p_geometry_v1'","two_authority_model==='v17_civic_crossroads_timber_model_2p_v1'",'packet["lineage"]=47','"coordinate_space":"square_xz"','TevySettlement.capture(g,2)','CurrentStockArt.capture(g,packet.stocks,2)','NonwoodStockArt.capture(g,packet.stocks)','if not _visible(g,cell):continue','row.footprint.all']))
ck("native fallback remains, explicitly no fabricated terrain atlas/native draw lease","func _native_draw_opted()->bool:return false" in B and "func _set_terrain_art(" in B and "terrain_pbr_admitted" in B and "func external_viewport_recovery_active()->bool:return false" in V)
ck("future proof demands real native title/camera/pause and paid command, not executed","g.title_new.pressed.emit()" in P and 'q.accepted' in P and 'g.sim.build_open(0,worker,"housing",plot)' in P and "bank_before[1]-bank_after[1]==45" in P)
out={"pass":True,"checks":checks,"check_count":len(checks),"scope":"prior actual native receipts + detached pre-ridge geometry/source route audit; no current GDScript parse/run/export/Web","actual_prior_native_row":r,"actual_prior_compiled_summary":{"native_run":prior["actual_run"],"pack":prior["actual_pck"],"new2":prior["actual_native_compiled_new2"],"cold2":prior["actual_native_compiled_cold2"],"paid_matrix":prior["actual_native_compiled_paid_2_4_6"],"browser":prior["actual_browser"]},"inherited_pins":{k.name:v for k,v in pins.items()},"detached_grid":{"scope":"pre-ridge/pocket/pad; not final native actual map","entries":entry,"keeps":keep,"neutral":neutral,"pre_refinement_walkable":len(walk),"bfs_rows_neutral0_1_2_and_rival_entry":route_rows,"contact_distances":contacts}}
x.result.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print("PASS",len(checks))
