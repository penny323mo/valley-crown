#!/usr/bin/env python3
"""Build independent open-market private exact comparator from immutable R247
sources and actual materialized runtime. No engine, no remote mutation."""
from pathlib import Path
import hashlib,json,shutil,sys
OLD,Q,O=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p,h=None):
 b=p.read_bytes()
 if h is not None: assert H(b)==h,(str(p),H(b),h)
 return b
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def put(p,s):
 assert not p.exists();p.write_bytes(s.encode() if isinstance(s,str) else s)
oldsum=read(OLD/'SHA256SUMS','f1952e7be724ef6ea973cf02ff99684c67c5c4ccf54056b6a4fe825e973efacc')
for l in oldsum.decode().splitlines():
 h,p=l.split('  ',1);read(OLD/p,h)
new=read(Q/'open-market-trade-hall.mjs','05f52ecd95d2c5303a0bd6bcaf02f493f9eadd0ec78eac22171cb0309b8d2f3d')
base=O/'source';cand=O/'source-open';assert base.is_dir() and not cand.exists()
pins=json.loads(read(base/'manifest.json'));assert pins['tevy-pilot.mjs']=='2eaa1bbe377df83a6d2ceeb9c17ea6475071910d4aa7d3657afd1cd7adfd8435'
for p,h in pins.items():read(base/p,h)
assert pins['mature-market-geometry.mjs']=='f6c2d7712848110b78fecc02d00f2b86504285f4f1ed99370c30f3a2242cd08b'
assert pins['mature-market-frontage.mjs']=='d3c74925aaca1a1eb832a7bb894d62584e4c875e89a5c46e41cc488d7bcbc673'
p=O/'native-close/paid-market.json';read(p,'6d6f01054451eab8036815b7beb7a093fbbe61455c550f1bca2be1d1214c200c')
packet=json.loads(p.read_bytes());assert packet['tick']==866 and packet['sequence']==7 and packet['seat']==0 and packet['view']['orthographic_size']==12 and packet['hud']['age']==2
assert [(r['key'],len(r['cells'])) for r in packet['settlement_authority']['rows'] if r['kind']=='market']==[('site:8',21),('site:9',21)]
shutil.copytree(base,cand)
t=read(base/'tevy-pilot.mjs').decode()
t=rep(t,"import {createMatureMarket} from './mature-market-frontage.mjs';","import {createActualOpenTradeMarket} from './open-market-trade-hall.mjs';")
t=rep(t,'?createMatureMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get("market")})','?createActualOpenTradeMarket({renderer,materialContext:houseMass.materialContext,stallTemplate:templates.get("market")})')
t=rep(t,'o.tested===(candidateMatureFrontage?3512:4368)','o.tested===(candidateMatureFrontage?3566:4368)')
(cand/'tevy-pilot.mjs').write_bytes(t.encode());put(cand/'open-market-trade-hall.mjs',new)
np=dict(pins);np['tevy-pilot.mjs']=H(t.encode());np['open-market-trade-hall.mjs']=H(new)
(cand/'manifest.json').write_bytes((json.dumps(np,sort_keys=True,indent=2)+'\n').encode())
# Original prior exact native, Chrome, asset, fog, role and camera gates remain.
r=read(OLD/'render_actual_mature_frontage.cjs','e353913c7a69abb3f4cd9ded249d13c887fc7408a1d9d9b0001866a29a880880').decode()
r=rep(r,"['paid-house','paid-market','paid-barracks'].includes(arm)","arm==='paid-market'")
r=rep(r,'candidateMatureFrontage:variant==="new"','candidateMatureFrontage:true')
r=rep(r,'x.triangles===(variant==="new"?3512:4368)','x.triangles===(variant==="new"?3566:3512)')
r=rep(r,'x.triangles===(variant==="new"?2014:10982)','x.triangles===2014')
r=rep(r,'x.triangles===(variant==="new"?1330:4856)','x.triangles===1330')
r=rep(r,' if(variant==="new"){',' {')
oldmarket='  for(const x of markets){const m=x.actual_paid_market_hall;assert(m.original_authored_geometry&&m.actual_source_stall_triangles===2182&&m.actual_original_authored_triangles===1330&&m.actual_total_triangles===3512&&m.actual_open_lower_arcade&&m.actual_original_stall_material_preserved&&m.actual_original_stall_transform_unchanged&&m.actual_selectable_entities_added===0&&m.footprint_authority_unchanged);}'
newmarket='  for(const x of markets){const m=x.actual_paid_market_hall;if(variant==="old")assert(m.original_authored_geometry&&m.actual_source_stall_triangles===2182&&m.actual_original_authored_triangles===1330&&m.actual_total_triangles===3512&&m.actual_open_lower_arcade&&m.actual_original_stall_material_preserved&&m.actual_original_stall_transform_unchanged&&m.actual_selectable_entities_added===0&&m.footprint_authority_unchanged);else assert(m.schema==="vc-current-open-trade-market-source-v1"&&m.actual_original_stall_sha256==="3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82"&&m.actual_original_source_triangles===2182&&m.actual_retained_source_triangles===1948&&m.actual_retired_source_triangles===234&&m.actual_original_source_pbr_uv_color_reuse&&m.actual_unchanged_market_hall_triangles===1330&&m.actual_authored_support_counter_triangles===288&&m.actual_total_triangles===3566&&m.actual_no_gameplay_capacity_added&&m.actual_open_display_table&&m.requires_full_triangle_sat&&!m.public&&!m.visual_admission);}'
r=rep(r,oldmarket,newmarket);r=rep(r,' }else assert(!e.actualExplicitMatureHouseFrontageCandidate);',' }')
r=rep(r,'original_authored_candidate:variant==="new"','original_authored_candidate:true,open_trade_market_candidate:variant==="new"')
put(O/'render-open-market.cjs',r)
# Retain original genuine native packet/close/authority and strict no-crop gates.
c=read(OLD/'compare_actual_mature_frontage.cjs','a6780be93db220c1850e25d384ebdd6f9c59ea4feb3123e2236ebf0118d2ba3e').decode()
c=rep(c,'assert.deepEqual(old.module_sha256,now.module_sha256);','''{const a=old.module_sha256,b=now.module_sha256;assert.equal(a["tevy-pilot.mjs"],"2eaa1bbe377df83a6d2ceeb9c17ea6475071910d4aa7d3657afd1cd7adfd8435");assert.equal(b["tevy-pilot.mjs"],"'''+np['tevy-pilot.mjs']+'''");assert.equal(b["open-market-trade-hall.mjs"],"05f52ecd95d2c5303a0bd6bcaf02f493f9eadd0ec78eac22171cb0309b8d2f3d");const {"tevy-pilot.mjs":x,...X}=a,{"tevy-pilot.mjs":y,"open-market-trade-hall.mjs":z,...Y}=b;assert.deepEqual(X,Y);}''')
c=rep(c,'assert.deepEqual(a.lighting.lighting,b.lighting.lighting);assert(b.lighting.within_target_texel);','''{const {actual_caster_meshes:am,actual_caster_triangles:at,...al}=a.lighting,{actual_caster_meshes:bm,actual_caster_triangles:bt,...bl}=b.lighting;assert.deepEqual(al,bl);assert.equal(am,128);assert.equal(at,142638);assert.equal(bm,am);assert.equal(bt-at,54);assert(b.lighting.within_target_texel);}''')
c=rep(c,'housing:[10982,2014,9,1.275,1.275,3.18],barracks:[4856,1330,21,2.125,2.125,3.83],market:[4368,3512,21,2.125,2.125,3.27]','housing:[2014,2014,9,1.275,1.275,3.18],barracks:[1330,1330,21,2.125,2.125,3.83],market:[3512,3566,21,2.125,2.125,3.27]')
c=rep(c,'assert.deepEqual(y.world,q.pose.world);assert.equal(y.yaw,q.pose.yaw);','assert.deepEqual(y.world,q.pose.world);assert.equal(y.yaw,q.pose.yaw);if(x.kind!=="market"){assert.deepEqual(x,y);continue;}')
c=rep(c,'assert.deepEqual(A.actual_scene_roots.map(r=>r.id).sort(),B.actual_scene_roots.map(r=>r.id).sort());','''assert.deepEqual(A.actual_scene_roots.map(r=>r.id),B.actual_scene_roots.map(r=>r.id));for(const x of A.actual_scene_roots){const y=B.actual_scene_roots.find(r=>r.id===x.id);if(["site:8","site:9"].includes(x.id)){assert.deepEqual(x,{id:x.id,complete_geometry_triangles:3512,source_ground_polygons:332});assert.deepEqual(y,{id:x.id,complete_geometry_triangles:3566,source_ground_polygons:350});}else assert.deepEqual(x,y);}const {actual_scene_roots:ar,actual_raster_visits:av,...ac}=A,{actual_scene_roots:br,actual_raster_visits:bv,...bc}=B;assert.deepEqual(ac,bc);assert.equal(av,135512);assert.equal(bv-av,703);assert.equal(A.actual_current_samples,2306);''')
c=rep(c,'assert(b.draws<=a.draws+12,\'actual same close GPU draw budget\');','assert.equal(a.draws,173);assert.equal(b.draws,a.draws,"actual same seven market material batches");')
c=rep(c,'assert(H(P)===old.screenshots[0].sha256&&H(Q)===now.screenshots[0].sha256);','assert(H(P)===old.screenshots[0].sha256&&H(Q)===now.screenshots[0].sha256&&H(P)==="d1504cf45bc07b1922fa21550ee27c41dbcd376d720ae3e73ea7b9aa91847330");')
c=rep(c,'assert(outside<=Math.max(128,inside*.03),\'actual bounded changed region including conservative source architecture shadow\');','assert(outside<=48,"actual bounded only market and its conservative shadow");')
c=rep(c,"schema:'vc-actual-mature-three-frontage-close-pair/1'","schema:'vc-actual-open-trade-market-only-close-pair/1'")
c=rep(c,"'actual-mature-frontage-pair-proof.json'","'actual-open-market-pair-proof.json'")
put(O/'compare-open-market.cjs',c)
ps=read(OLD/'run-hosted-windows-gpu-pairs.ps1','6b9aa18336372ff658080176b3e431cd25063ff652540d2b5f87cb2dd6d492fb').decode()
ps=rep(ps,"@('paid-house','paid-barracks','paid-market')","@('paid-market')")
ps=rep(ps,"  node (Join-Path $q 'render_actual_mature_frontage.cjs') $s $a $three","  $sourceArm=if($variant -eq 'new'){Join-Path $o 'source-open'}else{$s}\n  node (Join-Path $o 'render-open-market.cjs') $sourceArm $a $three")
ps=rep(ps,"(Join-Path $s 'manifest.json')","(Join-Path $sourceArm 'manifest.json')")
ps=rep(ps,"(Join-Path $q 'compare_actual_mature_frontage.cjs')","(Join-Path $o 'compare-open-market.cjs')")
put(O/'run-open-market-pair.ps1',ps)
print(json.dumps({'baseline_tevy':pins['tevy-pilot.mjs'],'candidate_tevy':np['tevy-pilot.mjs'],'new_module':H(new),'render_runner':H(r.encode()),'compare_runner':H(c.encode()),'pair_runner':H(ps.encode()),'native_packet':H(p.read_bytes()),'changed_modules_exact':['tevy-pilot.mjs','open-market-trade-hall.mjs'],'public':False},indent=2))
