#!/usr/bin/env python3
"""Source-only seal of the small exact detached model/AI/fog project; no engine run."""
import hashlib,json,re,difflib
from pathlib import Path
D=Path(__file__).resolve().parent; W=D.parent
B=W/'vc-r336-integrated-private-source'; P=B/'project'
OLD=W/'vc-r335-r218-save-precommit-identity-prep'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
def load(p,h):
 need(sha(p)==h,'exact '+p.name);return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
a=load(B/'actual-import-receipt.json','09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8')
src=load(B/'actual-source-files.json','642146cee24abb7051ef96c8ec5169010a106e987d551dfc2618b684e4bc49c7')
old=load(OLD/'source-receipt.json','e05bc7f4bda65d4ca65d9aa0e5e5d2b1940a9dbbe29eedd6ae3f466459fd5a8d')
need(a['actual_import_exit']==0 and a['changed_imports']=={} and len(src)==2647,'exact current imported base')
# Source closure follows every literal res:// path, except the exact scope's
# VIEW_PATH identifier (a string equality only, not a resource load).
seeds=['frontier_r46_parallel_fronts_scope.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_compact_satellite_match_checkpoint.gd','frontier_r135_parallel_growth.gd','frontier_dirty_sight.gd']
view='frontier_r46_parallel_fronts_view.gd'; excluded=0; todo=seeds[:]; pins={}
while todo:
 k=todo.pop()
 if k in pins:continue
 f=P/k; need(f.is_file() and sha(f)==src[k],'dependency '+k)
 pins[k]={'sha256':src[k],'bytes':f.stat().st_size}
 if f.suffix!='.gd':continue
 for line in f.read_text().splitlines():
  for ref in re.findall(r'res://([^"\s]+)',line):
   if ref==view:
    need(k=='frontier_r46_parallel_fronts_scope.gd' and line=='const VIEW_PATH="res://frontier_r46_parallel_fronts_view.gd"','unexpected view path');excluded+=1;continue
   need(ref in src and (P/ref).is_file(),'unresolved resource '+k+' '+ref);todo.append(ref)
need(excluded==1 and all(k.endswith('.gd') for k in pins),'pure native authority closure')
for k in ['candidate-layout-balanced-r102.json','candidate-layout-balanced-r218.json']:
 f=P/k; need(sha(f)==src[k],'actual layout '+k);pins[k]={'sha256':src[k],'bytes':f.stat().st_size}
# Guard actual native engine source evidence and prior dormant codec.
evidence={}
for k in ['frontier_v15_civic_crossroads_product_preview_view.gd','frontier_team_view.gd','frontier_v35_civic_crossroads_food_access_match.gd','frontier_v9_openlands_pocket_flag_sight_match.gd','frontier_r46_parallel_fronts_view.gd','frontier_r135_parallel_growth.gd']:
 need(sha(P/k)==src[k],'actual semantic source '+k);evidence[k]=src[k]
v=(P/'frontier_v15_civic_crossroads_product_preview_view.gd').read_text();model=(P/'frontier_v35_civic_crossroads_food_access_match.gd').read_text()
need('for center:Vector2i in sim.pocket_flag_sight_sources(seat):sources.append([center,FlagModel.FLAG_LOCAL_SIGHT])' in v and 'for i:int in range(1,outposts.size()):' in model and 'flag.hp>0.0 and _live(owner) and allied(seat,owner)' in model and 'const FLAG_LOCAL_SIGHT:=4' in model,'actual native outer flag policy')
orig={k:W/row['source'] for k,row in old['candidate_four_dormant_sources'].items()}
for k,f in orig.items():need(sha(f)==old['candidate_four_dormant_sources'][k]['sha256'] and k not in src and k+'.uid' not in src,'dormant '+k)
p3='frontier_r218_ai_fog_view_snapshot.gd';p4='frontier_r218_full_session_stage.gd'
# New still-dormant build identities tied to actual R336 growth + corrected
# fog authority. Prior candidate wire envelopes are deliberately rejected.
old3='05e642aaae2318a73d4f94195f17d01ddd17985c15f6f6c26c90d8556312bdf2'
old4='1347e4b4a9d12616ea58c44d5b3789a751f94b6fdb9f9bd9f4c488efbb8aa8b3'
new3=digest(json.dumps({'old':old3,'base_import':sha(B/'actual-import-receipt.json'),'native':evidence,'policy':'actual living allied outer flag index 1..6 radius 4 validated-record union'},sort_keys=True,separators=(',',':')).encode())
new4=digest(json.dumps({'old':old4,'phase3':new3,'base_import':sha(B/'actual-import-receipt.json'),'prior_precommit':sha(orig[p4])},sort_keys=True,separators=(',',':')).encode())
s=orig[p3].read_text();need(s.count(old3)==1,'old phase3 build')
before='\treturn out\nfunc _seen(m,bytes:PackedByteArray,p:Vector2i)->bool:'
after='''\t# Actual R46 inherits V15.refresh_sight: a live allied outer flag
\t# contributes radius 4. Use only validated captured records, NOT
\t# reference (which is a fresh tick-zero geometry model).
\tif reference.satellite_enabled() and d.players[0].hp>0.:
\t\tfor i:int in range(1,d.outposts.size()):
\t\t\tvar f:Dictionary=d.outposts[i];var owner:int=f.owner
\t\t\tif owner<0 or owner>=d.players.size() or f.hp<=0. or d.players[owner].hp<=0. or d.players[owner].team!=d.players[0].team:continue
\t\t\tfor c:Vector2i in m.area(f.pos,Scope.Model.FLAG_LOCAL_SIGHT):
\t\t\t\tif m.distance(c)<m.radius:out[m.index(c)]=255
\treturn out
func _seen(m,bytes:PackedByteArray,p:Vector2i)->bool:'''
need(s.count(before)==1,'single exact insertion');new=s.replace(before,after).replace(old3,new3)
(D/p3).write_text(new);(D/'phase3-native-outer-flag.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),new.splitlines(True),fromfile='a/'+p3,tofile='b/'+p3)))
s=orig[p4].read_text();need(s.count(old3)==1 and s.count(old4)==1,'old phase4 builds')
new=s.replace(old3,new3).replace(old4,new4)
(D/p4).write_text(new);(D/'phase4-wire-rebase.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),new.splitlines(True),fromfile='a/'+p4,tofile='b/'+p4)))
rows={}
for k in orig:
 f=D/k if k in (p3,p4) else orig[k];rows[k]={'source':str(f.relative_to(W)),'sha256':sha(f),'bytes':f.stat().st_size}
# Every mutable stage file will be a fresh independent copy, not hardlinked
# nor reflinked. Fresh project.godot has no main scene or autoload.
manifest={'base_import_sha256':sha(B/'actual-import-receipt.json'),'base_source_ledger_sha256':sha(B/'actual-source-files.json'),'actual_exact_native_sources':pins,'candidate_dormant_codecs':rows,'semantic_source_evidence':evidence,'scope_string_only_exclusion':view,'authority_files':len(pins),'authority_bytes':sum(v['bytes'] for v in pins.values()),'codec_files':4,'codec_bytes':sum(v['bytes'] for v in rows.values()),'wire_build_phase3':new3,'wire_build_full':new4,'old_dormant_wire_rejected':True,'no_view_or_art_or_import_cache':True}
dump(D/'minimal-authority-manifest.json',manifest)
print(json.dumps({'manifest_sha':sha(D/'minimal-authority-manifest.json'),'native_files':len(pins),'native_bytes':manifest['authority_bytes'],'codec_bytes':manifest['codec_bytes'],'phase3':new3,'phase4':new4},sort_keys=True))
