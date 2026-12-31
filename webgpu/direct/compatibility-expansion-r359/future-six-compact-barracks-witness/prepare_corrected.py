#!/usr/bin/env python3
"""Source-only strict compact footprint correction. Never execute browser."""
from pathlib import Path
import hashlib,json,math,re,ast
D=Path(__file__).resolve().parent;W=D.parent
SRC=W/'vc-r354-next-six-paid-barracks-spear-visual-witness-prep'
NATIVE=W/'vc-r354-integrated-private-source/project'
HOLD=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
assert sha(HOLD)=='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e'
h=read(HOLD)
assert h['actual_barracks_armed'] and not h['actual_native_locally_clear_candidate_observed'] and not h['actual_paid_barracks_dispatch_pass'] and 'place_native_barracks' not in h['touches'] and h['blocked_phase']=='actual_native_visible_barracks_ground_candidates' and not h['errors']
prior=read(SRC/'source-receipt.json')
assert sha(SRC/'source-receipt.json')=='3f411236bd8c7cf9a2c232a29f53ab72baf23322673a07e962c2b770e6fcd9d5'
for k in ('capture_once.py','compact.js','observe.js'):
 assert sha(SRC/k)==prior['files'][k]
semantics=read(SRC/'native-source-semantics.json')
for k,v in semantics['source_hashes'].items():assert sha(NATIVE/k)==v
v45=(NATIVE/'frontier_v45_civic_parallel_fronts_match_candidate.gd').read_text()
role=(NATIVE/'frontier_team_role_occupancy.gd').read_text()
model=(NATIVE/'frontier_team_match.gd').read_text()
view=(NATIVE/'frontier_r46_parallel_fronts_view.gd').read_text()
layout=(NATIVE/'frontier_map_layout.gd').read_text()
assert 'requested_settlement!=VALLEY_COMPACT_HALL_COMBAT' in v45 and 'settlement_profile=requested_settlement' in v45 and 'role_masks[kind]=Footprint.cells(map,kind,true,false,settlement_profile)' in v45
assert 'VALLEY_COMPACT_HALL_COMBAT:="valley_compact_hall_combat"' in model and 'for offset in role_masks[kind]:cells.append(center+offset)' in model and 'var blocked:=site_footprint(kind,center,pad>=0)' in model
assert 'var footprint:Array[Vector2i]=sim.site_footprint(kind,center)' in view and 'var footprint:Array[Vector2i]=sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))' in view
assert '"barracks":Vector2(1.54,0.92)' in role and '"barracks":Vector2(4.70,2.50)' in role and 'settlement in ["production_halls","production_halls_combat"] and HALL_DIMS.has(kind)' in role and '2.0*HALF[kind]' in role
assert 'if hex:return Vector2(float(p.x)+0.5*float(p.y),sqrt(3.0)*0.5*float(p.y))*cell_size' in layout
def masks(hx,hy):
 cell=.85;h=cell/2;z=cell/math.sqrt(3)
 tile=[(0,-z),(h,-z/2),(h,z/2),(0,z),(-h,z/2),(-h,-z/2)]
 corners=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
 def rotate(p,angle):return (p[0]*math.cos(angle)-p[1]*math.sin(angle),p[0]*math.sin(angle)+p[1]*math.cos(angle))
 def sat(a,b):
  for poly in (a,b):
   for i,(x,y) in enumerate(poly):
    j,k=poly[(i+1)%len(poly)];dx,dy=j-x,k-y;ln=math.hypot(dx,dy);axis=(-dy/ln,dx/ln)
    pp=[u*axis[0]+v*axis[1] for u,v in a];qq=[u*axis[0]+v*axis[1] for u,v in b]
    if max(pp)<min(qq)-.00001 or max(qq)<min(pp)-.00001:return False
  return True
 polys=[[rotate(p,math.tau*i/6) for p in corners] for i in range(6)]
 result=[]
 for x in range(-4,5):
  for y in range(-4,5):
   if max(abs(x),abs(y),abs(x+y))>4:continue
   wx,wy=(x+y/2)*cell,math.sqrt(3)*.5*y*cell
   translated=[(px+wx,py+wy) for px,py in tile]
   if any(sat(translated,p) for p in polys):result.append((x,y))
 return sorted(result)
compact=masks(1.54,.92);large=masks(2.35,1.25)
assert len(compact)==19 and len(large)==43 and large==sorted(map(tuple,semantics['barracks_43_native_hex_mask_offsets_source_exact_sat']))
def normalize(center,rows):return sorted((p[0]-center[0],p[1]-center[1]) for p in rows)
actual=[]
for key in ('actual_native_barracks_armed','actual_R354_product_visual_before','actual_R354_product_visual_after'):
 q=h['receipts'][key]
 assert q['r']['model_script']=='res://frontier_v45_civic_parallel_fronts_match_candidate.gd' and q['r']['native_identity']=='v218_parallel_fronts_equal_service_model_v1' and q['r']['current_count']==6 and q['n']['pending']=='barracks' and q['n']['picked']==[1] and not q['groundCandidates']
 local=q['n']['r316_native_local_placement'];assert len(local['candidates'])==3
 for x in local['candidates']:
  assert x['footprint_count']==len(x['actual_native_footprint'])==19 and x['full_current_visible'] and x['native_local_clear_only'] and not x['native_legal_permission_claimed'] and not x['known_blocked_cells'] and not x['actual_static_road_cells']
  assert all(not row['blockers'] for row in x['actual_native_footprint'])
  assert normalize(x['cell'],[row['cell'] for row in x['actual_native_footprint']])==compact
  actual.append({'receipt_scope':key,'native_tick':local['tick'],'cell':x['cell'],'native_footprint_count':19,'native_exact_mask_equal_compact':True,'local_clear_only':True,'authoritative_legal_permission_claimed':False})
# Provide a strict same-offset shape check at BOTH readback and physical input
# acquire gates; shape cannot be replaced with any other 19 rows or duplicates.
jsmask=json.dumps([f'{x},{y}' for x,y in compact],separators=(',',':'))
# JS sort lexicographically after normalizing; expected use same ordering.
helper=f''' const exactCompactBarracksMask=x=>{{const c=x?.cell,rows=x?.actual_native_footprint;if(x?.footprint_count!==19||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||!Array.isArray(rows)||rows.length!==19||!rows.every(row=>Array.isArray(row.cell)&&row.cell.length===2&&row.cell.every(Number.isInteger)))return false;const got=rows.map(row=>`${{row.cell[0]-c[0]}},${{row.cell[1]-c[1]}}`).sort();return JSON.stringify(got)===JSON.stringify({jsmask}.sort());}};\n'''
def one(text,a,b):
 assert text.count(a)==1,a
 return text.replace(a,b)
changed={}
for filename,anchor,bad in (
 ('observe.js',' const local=n?.r316_native_local_placement;','x.footprint_count!==43||x.actual_native_footprint?.length!==43'),
 ('compact.js','  const local=n.r316_native_local_placement;','x.footprint_count===43&&x.actual_native_footprint?.length===43')):
 text=(SRC/filename).read_text(); text=one(text,anchor,helper+anchor)
 text=one(text,bad,'!exactCompactBarracksMask(x)' if filename=='observe.js' else 'exactCompactBarracksMask(x)')
 changed[filename]=text
# Native event preview and actual paid appended site use the same shape.
pyhelper=f'''COMPACT_BARRACKS_OFFSETS={repr(set(compact))}\ndef exact_compact_barracks_rows(center, rows):\n if not isinstance(center,list) or len(center)!=2 or not all(type(q) is int for q in center) or not isinstance(rows,list) or len(rows)!=19:return False\n if not all(isinstance(p,list) and len(p)==2 and all(type(q) is int for q in p) for p in rows):return False\n return {{(p[0]-center[0],p[1]-center[1]) for p in rows}}==COMPACT_BARRACKS_OFFSETS\ndef exact_compact_barracks_preview(x):\n rows=x.get('actual_native_footprint')\n return x.get('footprint_count')==19 and isinstance(rows,list) and all(isinstance(row,dict) for row in rows) and exact_compact_barracks_rows(x.get('cell'),[row.get('cell') for row in rows])\n'''
text=(SRC/'capture_once.py').read_text()
text=one(text,'CAP=[1280,720]\n','CAP=[1280,720]\n'+pyhelper)
text=one(text,"preview.get('footprint_count')==43","exact_compact_barracks_preview(preview)")
text=one(text,"site.get('footprint_count')==len(site.get('footprint',[]))==43","site.get('footprint_count')==19 and site.get('legacy_pad') is False and exact_compact_barracks_rows(site.get('cell'),site.get('footprint')) and {tuple(z['cell']) for z in preview['actual_native_footprint']}=={tuple(z) for z in site['footprint']}")
text=one(text,"goal['actual_native_local_clear_footprint']['footprint_count']==43","exact_compact_barracks_preview(goal['actual_native_local_clear_footprint'])")
# Preserve original source guard, but prohibit even accidental old stage execution.
# Future source resealer must replace this marker with independently authenticated
# current route pins AFTER the R358 house session; the old stage cannot run.
text=one(text,'def main():\n','def main():\n raise RuntimeError("SOURCE-ONLY COMPACT WITNESS: future independently sealed native source/import/export/adoption required; spent R354 cannot replay")\n')
ast.parse(text);changed['capture_once.py']=text
for k,text in changed.items(): (D/(k+'.candidate')).write_text(text)
exec(pyhelper)
for row in actual:
 center=row['cell']; cells=[[center[0]+dx,center[1]+dy] for dx,dy in compact]
 assert exact_compact_barracks_rows(center,cells)
 assert not exact_compact_barracks_rows(center,cells[:-1]+[cells[0]])
 assert not exact_compact_barracks_rows(center,cells[:-1]+[[center[0]+4,center[1]+4]])
 assert not exact_compact_barracks_rows(center,[[center[0]+dx,center[1]+dy] for dx,dy in large])
receipt={'schema':'vc-r359-source-only-future-compact-barracks-witness-correction/1','source_only':True,'actual_browser':False,'actual_gameplay':False,'old_hold_not_retried':True,'actual_prior_private_hold_sha256':sha(HOLD),'actual_prior_HOLD_reason':'browser test harness hard-coded large production hall 43 while exact actual V45 6P uses compact footprint 19; no placement touch issued','exact_actual_native_source_hashes':semantics['source_hashes'],'compact_profile':'valley_compact_hall_combat','compact_geometry_dimensions':[3.08,1.84],'large_production_hall_dimensions':[4.7,2.5],'compact_rotated_hex_SAT_cells':compact,'large_rotated_hex_SAT_cells':large,'actual_nine_current_native_candidates_verified':actual,'exact_original_capture_harness_files':{k:sha(SRC/k) for k in changed},'candidate_harness_files':{k:sha(D/(k+'.candidate')) for k in changed},'explicit_future_exact_stage_reseal_required':True,'future_native_paid_placement_actual_fee_work_builder_site_and_spear_guards_unchanged':True,'strict_positive_and_negative_geometry_checks':'9 exact native current prior candidates; duplicate/wrong offsets/large halls rejected','source_only_no_browser_replay_guard':True,'future_primary_R358_house_first':True,'phone_verified':False}
(D/'source-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(sha(D/'source-receipt.json'))
