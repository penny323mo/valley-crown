from pathlib import Path
import hashlib,json,sys
candidate,basehost,basebattle,out=map(Path,sys.argv[1:5])
H=lambda b:hashlib.sha256(b).hexdigest()
c=candidate.read_bytes();h=basehost.read_bytes();d=basebattle.read_bytes()
assert H(c)=='0b9fa5a01d58dd22a1de9f6fcc97250a2634927eabfaa061ec4b9c200c21eb2e'
assert H(h)=='ba02a712ff727591937a6720c306a27d0bbccc17e06ab4a99a44c11d49af7500'
assert H(d)=='ab6be3d0ae65ac3d9063a501104de98bc9be0d9d82620a2dedfa51e202b26d29'
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
s=c.decode()
s=replace(s,'ck(rendered.length<MAX,\'bounded grove capacity\')','ck(plans.length<MAX,\'bounded grove capacity\')')
s=replace(s,'let outOfView=0;const plans=[];','let outOfView=0;const plans=[],layoutFallbackIds=[];')
s=replace(s,"const proposed=mature?(s.terrain.hex?planAxialCanopy(row,s.terrain):planCanopy(row,s.terrain)):ordinary;if(!proposed)throw Error('no exact supported five-canopy layout; no fallback to unqualified candidate');plans.push({row,ordinary,proposed});","const candidate=mature?(s.terrain.hex?planAxialCanopy(row,s.terrain):planCanopy(row,s.terrain)):ordinary;if(mature&&!candidate)layoutFallbackIds.push(row.id);const proposed=candidate??ordinary;plans.push({row,ordinary,proposed});")
s=replace(s,'const total=plans.reduce((n,r)=>n+r.proposed.reduce((m,p)=>m+p.o.p[3],0),0),budgetFallback=mature&&total>180000;','const total=plans.reduce((n,r)=>n+r.proposed.reduce((m,p)=>m+p.o.p[3],0),0),budgetFallback=mature&&total>180000;const ordinaryTotal=plans.reduce((n,r)=>n+r.ordinary.reduce((m,p)=>m+p.o.p[3],0),0);if(mature&&budgetFallback&&ordinaryTotal>180000)throw Error("HOLD even prior geometry exceeds explicit mature count budget; no omitted stock");')
s=replace(s,'matureFiveCanopy: mature&&!budgetFallback,proposed_source_triangles:total,budgetFallback,','matureFiveCanopy: mature&&!budgetFallback&&!layoutFallbackIds.length,proposed_source_triangles:total,budgetFallback,layoutFallbackIds,actualFallbackGeometryOnly:mature&&(budgetFallback||layoutFallbackIds.length>0),actualFallbackRetainsOpticalPort:mature&&(budgetFallback||layoutFallbackIds.length>0),')
host=h.decode();host=replace(host,'import {createCurrentWoodsPilot as createWoods} from "./current-woods-pilot-count.mjs";','import {createCurrentWoodsPilot as createWoods} from "./current-woods-pilot-count.mjs";\nimport {createCurrentWoodsPilot as createMatureWoods} from "./current-woods-pilot-count-mature.mjs";')
host=replace(host,'safeViewportRecovery=false,mapCount=null}){','safeViewportRecovery=false,mapCount=null,candidateMatureCountCanopy=false}){\n if(typeof candidateMatureCountCanopy!=="boolean")throw Error("HOLD explicit candidateMatureCountCanopy boolean");')
host=replace(host,'countAwarePilots:{createSettlement,createWoods},','countAwarePilots:{createSettlement,createWoods:candidateMatureCountCanopy?(o=>createMatureWoods({...o,composition:"mature-five-canopy"})):createWoods},')
battle=d.decode();battle=replace(battle,'actualCurrentCountCanopyThreeTree:true,','actualCurrentCountCanopyThreeTree:woodsArt?.composition!=="mature-five-canopy",actualCandidateMatureCountCanopy:woodsArt?.composition==="mature-five-canopy"&&woodsArt?.matureFiveCanopy===true,actualCandidateMatureCountCanopyFallback:woodsArt?.actualFallbackGeometryOnly??false,')
rows={'runtime/current-woods-pilot-count-mature.mjs':s.encode(),'runtime/hosted-integrate-count-safe.mjs':host.encode(),'runtime/dynamic-battle-scene-count-safe.mjs':battle.encode()}
rec={'schema':'vc-r727-current-count-live-mature-canopy-source-only/1','prior_actual_frozen_candidate_sha256':H(c),'prior_live_host_sha256':H(h),'prior_live_scene_sha256':H(d),'changed':{k:{'bytes':len(v),'sha256':H(v)}for k,v in rows.items()},'explicit_opt_in':'candidateMatureCountCanopy','default_prior_source_geometry_and_material_exact':True,'candidate_fallback_prior_geometry_only_with_source_optical_port_explicit':True,'bounded_source_triangles':180000,'bounded_stock_count':24,'bounded_instances_per_piece':120,'actual_live_pending':True,'public':False}
for k,v in rows.items():
 f=out/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
(out/'source-receipt.json').write_bytes((json.dumps(rec,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(rec,sort_keys=True))
