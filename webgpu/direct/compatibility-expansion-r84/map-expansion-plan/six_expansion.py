"""Source-only V45 exact geometry expansion layout evaluator. No native runtime."""
from pathlib import Path
import sys,hashlib,json,math
# Reuse exact prior independent Python geometry functions; pinned.
helpers=Path('/tmp/vc-r45-prep/six-map-native/base_plan_r44.py')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
sys.path.insert(0,str(helpers.parent))
from base_plan_r44 import add,sub,local,reflect,rad,area,depths,nearest,width_mask,role_mask,D
root=Path('/workspace/scratch/539b1a9434de/vc-r75-six-semantic-native-export-source/project')
manifest=root/'candidate-layout.json'
assert sha(manifest)=='f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557'
m=json.loads(manifest.read_text());seats=m['seats'];E=(-5,0)
home=set(map(tuple,m['home_local_polygon_cells']))
keep=set(map(tuple,m['keep_local_cells']))
stocks=[(tuple(x['cell']),x['kind'],x['amount'],x['radius']) for x in m['local_stocks']]
stockmask=set().union(*(area(x,r) for x,_,_,r in stocks))
free=home-keep-stockmask
pads=set().union(*(area(tuple(p),4) for p in m['local_pads']))
roster=set(map(tuple,m['local_roster']));drive=set(map(tuple,m['local_muster_drive']))
world_arteries=set().union(*(width_mask([tuple(p) for p in lane]) for s in seats for lane in s['routes']))
local_arteries=set()
for s in seats:
 k=tuple(s['keep']); team=s['team']
 local_arteries|={reflect(sub(p,k)) if team else sub(p,k) for p in world_arteries&{local(c,k,team) for c in home}}
base=free-pads
base_d=depths(E,base)
assert len(base)==len(base_d)==2699
stockbaseline=[nearest(base_d,area(p,3)) for p,*_ in stocks]
# Exact native compact hall masks; validate existing canonical manifest masks
masks={'housing':set(map(tuple,m['housing_mask'])),'barracks':set(map(tuple,m['barracks_mask'])),'farm':set(role_mask((2,1.5))),'stable':set(role_mask((1.84,1.21))),'market':set(role_mask((1.35,1.00))),'woodlot':set(role_mask((1.36,1.25)))}
assert masks['housing']==set(role_mask((1.10,.90))) and masks['barracks']==set(role_mask((1.54,.92)))
# Two farm neighborhoods, production cluster, commercial rear, houses.
# Distinct varied goals, avoid existing six planned legacy pads, stock/roads,
# initial roster and drive. Footprint halo is planning buffer, not gameplay.
program=[('farm',(-12,-19)),('farm',(-10,20)),('housing',(1,-20)),('stable',(-19,-18)),('barracks',(-21,15)),('market',(6,20)),('housing',(11,-17)),('housing',(12,14)),('housing',(19,-19)),('housing',(22,-8)),('woodlot',(22,2))]
remaining=base.copy(); placed=[]; blocked=set(); reserved_buffer=set()
for kind,target in program:
 mask=masks[kind]
 candidates=[]
 for c in base:
  if rad(sub(c,E))<8 or rad(sub(c,E))>36:continue
  block={add(c,d) for d in mask};halo=width_mask(block)
  if not halo<=remaining or halo&reserved_buffer or block&(local_arteries|drive|roster|{E}):continue
  if any(rad(sub(c, p))<=5 for p in [E]):continue
  score=(rad(sub(c,target)),rad(sub(c,E)),c)
  candidates.append((score,c,block,halo))
 candidates.sort(key=lambda r:r[0])
 found=False
 for score,c,block,halo in candidates[:256]:
  post=remaining-block; d=depths(E,post)
  if len(d)!=len(post):continue
  svc=[nearest(d,area(p,3)) for p,*_ in stocks]
  if any(x<0 or x>old+2 for x,old in zip(svc,stockbaseline)):continue
  # Keep at least two physically reachable contacts for every estate farm
  # and at least one for each other actual footprint; recheck all previous.
  if any(len((width_mask(b)-b)&d.keys())<(2 if r['kind']=='farm' else 1) for r,b in [(r,{add(tuple(r['center']),o) for o in masks[r['kind']]}) for r in placed]+[({'kind':kind},block)]):continue
  remaining=post;blocked|=block;reserved_buffer|=halo
  placed.append({'kind':kind,'center':list(c),'mask_cells':len(block),'entry_radial':rad(sub(c,E)),'score_target':list(target)})
  found=True;break
 if not found:raise RuntimeError(('no simultaneous plan',kind,len(placed)))
# Explicit full-world validation at all six actual slots (not native engine).
interior=area((0,0),167);solid=set(map(tuple,m['terrain_ridge_cells']))
for s in seats:
 k=tuple(s['keep']);t=s['team']
 solid|={local(c,k,t) for c in keep|stockmask}
for s in m['neutral_stocks']:solid|=area(tuple(s['cell']),s['radius'])
new_all=set()
metrics=[]
for s in seats:
 k=tuple(s['keep']);t=s['team']
 oldpads={local(c,k,t) for c in pads}
 new={local(c,k,t) for c in blocked}
 allhome={local(c,k,t) for c in home}
 assert not new_all&new and new<=allhome and not new&(solid|oldpads|world_arteries)
 new_all|=new
 d=depths(tuple(s['entry']),allhome-solid-oldpads-new)
 assert len(d)==len(remaining)
 routes=[nearest(d,area(local(p,k,t),3)) for p,*_ in stocks]
 assert all(0<=x<=y+2 for x,y in zip(routes,stockbaseline))
 metrics.append({'seat':s['seat'],'team':t,'keep':s['keep'],'entry':s['entry'],'home_connected_before':len(base),'home_connected_after':len(d),'extra_footprint_cells':len(new),'supply_before':stockbaseline,'supply_after':routes,'placements':[{'kind':r['kind'],'center':list(local(tuple(r['center']),k,t))} for r in placed]})
full=interior-solid-new_all-set().union(*({local(c,tuple(s['keep']),s['team']) for c in pads} for s in seats))
d=depths(tuple(seats[0]['entry']),full)
assert len(d)==len(full)
assert not world_arteries&(interior-full)
for f in m['flags']:assert tuple(f) in d
for r in m['neutral_stocks']:assert nearest(d,area(tuple(r['cell']),3))>=0
result={'scope':'offline static exact V45 6P layout, no native runtime or legal placement claim','geometry_sha':sha(manifest),'helper_sha':sha(helpers),'role_source_sha':sha(root/'frontier_team_role_occupancy.gd'),'geometry_source_sha':sha(root/'frontier_v45_civic_parallel_fronts_geometry_candidate.gd'),'model_source_sha':sha(root/'frontier_v45_civic_parallel_fronts_match_candidate.gd'),'planned_roles':placed,'existing_six_pads_unchanged_cells':len(pads),'extra_conservative_halo_cells':len(reserved_buffer),'per_seat_extra_footprint_cells':len(blocked),'remaining_connected_home_cells':len(remaining),'world_remaining_connected_cells':len(full),'exact_routes_retained':True,'cells_per_role':{k:len(v) for k,v in masks.items()},'per_seat':metrics}
Path(__file__).with_name('six-expansion-plan.json').write_text(json.dumps(result,indent=2)+'\n')
print('all six homes:',len(placed),'mixed-role extra plots; additional footprint cells',len(blocked),'remaining connected',len(remaining),'all-world',len(full),'stock path from/to',stockbaseline,metrics[0]['supply_after'])
