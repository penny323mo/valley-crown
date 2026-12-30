#!/usr/bin/env python3
"""Create isolated exact V45 housing-only native preview from qualified R44 source.
No old module/bridge/default/save modifications. Never execute Godot or export.
"""
import argparse,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
MODEL='frontier_v45_civic_parallel_fronts_match_candidate.gd'
MAP='frontier_v45_civic_parallel_fronts_geometry_candidate.gd'
MODULE='frontier_r46_parallel_ground_preview.gd'
MODEL_ID='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
MAP_ID='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'
PROFILE='r46-parallel-ground-preview-v1'
PINS={
 'preview':'15424ff4fff75cda14dbb8dfc5dd0658a17205b2609a18f84e4751c79ada6bed',
 'model':'18572f4dcf3b3efe8863e7cc7222e4db952cada2aaaa33f2f63d8da494bd138e',
 'geometry':'6c2a275dc31bc134e3f5302d21468b56d285dbeb2a63adfb5175e5bfeb3fa80a',
 'layout':'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557',
 'native_qualification':'035d863c3d3a2e5d8cba66a8162c6857616ee4d408d9320023575ede958dea15',
 'base_match':'805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f',
 'base_satellite':'53fb55dc8bb6cc3c045f8c8352588646c30cdd0f5a818a704137c496e54d86e4',
 'base_storehouse':'a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90',
 'base_v35':'7151c1aa9cb56ab54aac88f18f0d98133063ee06ce3459913ceb6ca644845e09',
}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p,k):
 if sha(p)!=PINS[k]:raise ValueError('source pin '+k)
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('source anchor '+a[:100])
 return s.replace(a,b,1)
def generate(a):
 p=a.preview;pin(p,'preview');pin(a.model,'model');pin(a.geometry,'geometry');pin(a.layout,'layout');pin(a.qualification,'native_qualification')
 for k,n in [('base_match','frontier_team_match.gd'),('base_satellite','frontier_compact_satellite_match.gd'),('base_storehouse','frontier_compact_storehouse_match.gd'),('base_v35','frontier_v35_civic_crossroads_food_access_match.gd')]:pin(a.base/n,k)
 q=json.loads(a.qualification.read_text());n=q['native_setup'];h=q['housing'];s=q['source_sha256']
 if q.get('pass') is not True or q.get('process_exit')!=0 or q.get('legacy_identity_rejected') is not True or n['map']!=MAP_ID or n['model']!=MODEL_ID or n['neutral_nodes']!=48 or n['static_ridge_cells']!=2164 or [r['nearest_rival_keep_steps'] for r in n['rows']]!=[90]*6 or s[MODEL]!=PINS['model'] or s[MAP]!=PINS['geometry'] or s['candidate-layout.json']!=PINS['layout'] or h['target']!=[25,-111] or h['worker']!=1 or h['footprint_cells']!=13 or h['bank_before']!=[115,110,24] or h['bank_after_paid']!=[115,65,24] or h['accepted'] is not True or h['all_footprint_reserved'] is not True or h['completed'] is not True or h['ticks']!=151:raise ValueError('native qualification semantic scope')
 src=p.read_text();start=src.index('const TIMBER_SCRIPT:');end=src.index('\nstatic func _result',start)
 src=src[:start]+'''const MODEL_SCRIPT:="res://frontier_v45_civic_parallel_fronts_match_candidate.gd"
const MAP_SCRIPT:="res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd"
const MODEL_ID:="v45_civic_parallel_fronts_6p_native_model_candidate_v1"
const MAP_ID:="v45_civic_parallel_fronts_6p_native_geometry_candidate_v1"
const DEVELOPMENT:="v45_civic_parallel_fronts_model_candidate_v1"
const PROFILE:="r46-parallel-ground-preview-v1"

# Exact script identities and already-admitted new native model/geometry only.
# V35, 2P/4P, unknown subclasses and old save/default identity stay unsupported.
static func supported(model)->bool:
	if model==null or model.get_script()==null or model.get_script().resource_path!=MODEL_SCRIPT:return false
	if model.map==null or model.map.get_script()==null or model.map.get_script().resource_path!=MAP_SCRIPT:return false
	if model.players.size()!=6 or model.map.player_count!=6 or not model.map.hex or model.map.width!=337 or model.map.radius!=168 or not model.map.candidate_ready:return false
	if model.open_identity!=MODEL_ID or model.map.mirror_layout_id!=MAP_ID or model.development_profile!=DEVELOPMENT:return false
	if model.map.team_symmetry_layout() or model.economy_profile!="grand_estates_realm" or model.victory_profile!="conquest" or model.map.profile_id!="stronghold" or model.map.resource_profile!="belt" or model.map.landscape_profile!="plain" or model.map.resource_pattern!=0:return false
	return model.openlands_enabled() and model.roster_enabled() and model.satellite_enabled() and model.doctrine_enabled() and model.storehouse_enabled() and model.valley_compact_hall_combat_enabled() and not model.production_halls_enabled() and model.satellite_fields.size()==48
''' +src[end:]
 src=once(src,'## Read-only, typed open-ground building preview.','## Read-only, exact opt-in V45 parallel housing preview only.')
 src=once(src,'static func capture(model,seat:int,worker:int,kind:String,center:Vector2i,view_visible:Callable)->Dictionary:\n\tif not supported(model) or kind not in ["housing","barracks"] or not view_visible.is_valid():return _result("unsupported","scope")', '''static func capture(model,seat:int,worker:int,kind:String,center:Vector2i,view_visible:Callable)->Dictionary:
	if not supported(model) or kind!="housing" or not view_visible.is_valid():return _result("unsupported","scope")
	var result:=_capture_housing(model,seat,worker,kind,center,view_visible)
	result.merge({"profile":PROFILE,"model":MODEL_ID,"geometry":MAP_ID})
	return result

static func _capture_housing(model,seat:int,worker:int,kind:String,center:Vector2i,view_visible:Callable)->Dictionary:''')
 start=src.index('\t# Exact yard taps use a distinct legacy-pad');end=src.index('\tvar spec:Dictionary',start);src=src[:start]+'''\t# Housing always uses the native build_open route, including suggested pads.
\t# Do not restrict it to home/pads; inherited current visibility and genuine
\t# placement, footprint, resources and road integrity remain authoritative.
'''+src[end:]
 src=once(src,'if footprint.is_empty() or footprint.size()>64:return _result("unsupported","footprint_scope")','if footprint.size()!=13 or not footprint.has(center):return _result("unsupported","footprint_scope")\n\tvar unique:Dictionary={}\n\tfor c:Vector2i in footprint:unique[c]=true\n\tif unique.size()!=13:return _result("unsupported","footprint_scope")')
 src=once(src,'# These exact grand-estates typed modes allow forward buildings. Neither\n\t# base paid housing nor ordinary barracks has an Age II gate.','# Exact grand-estates housing uses forward placement and has no Age II gate.')
 src=once(src,'var cost:Array=spec.cost','var cost:Array=spec.cost\n\tif cost!=[0,45,0]:return _result("unsupported","cost_scope")')
 src=once(src,'if kind=="housing" and model.housing_count(seat)>=model.GRAND_MAX_HOUSES','if model.housing_count(seat)>=model.GRAND_MAX_HOUSES')
 # Explicitly distinguish new scope from old receipt contract. Old consumer stays dormant.
 src=once(src,'const SCHEMA:="vc-current-ground-preview/1"','const SCHEMA:="vc-parallel-current-housing-preview/1"')
 if a.out.exists():raise ValueError('fresh source output required')
 a.out.mkdir(parents=True)
 (a.out/MODULE).write_text(src)
 result={'schema':'r46-parallel-housing-source-stage/1','inputs':PINS,'actual_r45_prior':{'target':h['target'],'worker':h['worker'],'reserved':13,'paid':[115,110,24],'after':[115,65,24],'completed_tick':151,'scope':'actual V45 prior native paid housing; no advisory preview or browser'},'outputs':{MODULE:sha(a.out/MODULE)},'profile':PROFILE,'proof_run':False,'compiled':False,'exported':False,'old_source_unchanged':True}
 (a.out/'source-receipt.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['preview','model','geometry','layout','qualification','base','out']:p.add_argument('--'+k,type=Path,required=True)
 print(json.dumps(generate(p.parse_args()),indent=2))
