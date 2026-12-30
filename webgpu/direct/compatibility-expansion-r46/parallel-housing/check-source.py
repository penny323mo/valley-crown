#!/usr/bin/env python3
"""Static source contract only; no parser, model, engine, or browser run."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
receipt=json.loads((here/'candidate/source-receipt.json').read_text())
s=(here/'candidate/frontier_r46_parallel_ground_preview.gd').read_text()
b=(here/'ground_preview_parallel_override.gd.inc').read_text()
p=(here/'proof_parallel_ground_preview.gd').read_text()
checks={
 'exact generated module hash':hashlib.sha256(s.encode()).hexdigest()==receipt['outputs']['frontier_r46_parallel_ground_preview.gd'],
 'specific script path model': 'model.get_script().resource_path!=MODEL_SCRIPT' in s,
 'specific script path geometry':'model.map.get_script().resource_path!=MAP_SCRIPT' in s,
 'specific new map/model/development IDs':'model.open_identity!=MODEL_ID or model.map.mirror_layout_id!=MAP_ID or model.development_profile!=DEVELOPMENT' in s,
 'physical exact 337 axial scope':'model.map.width!=337 or model.map.radius!=168 or not model.map.candidate_ready' in s,
 'old symmetry rejected':'if model.map.team_symmetry_layout() or ' in s,
 'native grand and typed economy gates':all(k in s for k in ['model.openlands_enabled()','model.roster_enabled()','model.satellite_enabled()','model.doctrine_enabled()','model.storehouse_enabled()','model.valley_compact_hall_combat_enabled()']),
 'housing-only no barracks or legacy mask preview':'kind!="housing"' in s and 'reserved_pad_route' not in s,
 'exact unique native 13-cell footprint':'footprint.size()!=13' in s and 'unique.size()!=13' in s and 'model.site_footprint(kind,center)' in s,
 'model and actual human view scope prior to occupancy':'model._visible(seat,c) or not bool(view_visible.call(c))' in s and s.index('model._visible(seat,c)')<s.index('model._free(c)'),
 'no home survey restriction in capture':'home_survey' not in s and 'yards' not in s,
 'paid cost exact':'cost!=[0,45,0]' in s,
 'same native roads and actor constraints':all(k in s for k in ['model.map.artery_cells.has(c)','model._clears_home_drive(player,footprint)','model._actor(seat,worker,true)','model.live_flag_stock_at(c)','model.satellite_fields.has(a.get("satellite_origin",-1))']),
 'same native hypothetical route and worker path':all(k in s for k in ['model._preview_barracks_routes_survive','model._preview_barracks_path_exists','model.site_contact(kind,center)']),
 'no live mutation or paid command in preview':all(k not in s for k in ['.build_open(', '._pay(', '.advance_ticks(', '.blockers[', '._search(', '._build_site(']),
 'new native receipt not old schema': 'vc-parallel-current-housing-preview/1' in s and 'vc-current-ground-preview/1' not in s,
 'bridge opt-in exact matching native and JS profile':'str(host.ground_preview_profile)!=ParallelGroundProfile' in b and 'str(host.six_authority_profile)!=ParallelGroundBridgeProfile' in b and 'not ParallelGroundPreview.supported(g.sim)' in b,
 'bridge no automatic request or paid placement':'request_id:int' in b and '.build_open(' not in b and 'ground_preview_last_ms<GROUND_PREVIEW_MIN_MS' in b,
 'native proof current exact prior target only':'TARGET:=Vector2i(25,-111)' in p and 'g.map.distance(TARGET-g.players[0].entry)!=20' in p and p.count('g.build_open(')==1,
 'one independent paid command only after read-only parity':'if not failures.is_empty():finish();return' in p and 'before_digest==digest(g)' in p and 'after==[115,65,24]' in p,
 'native prior completion bounded proof distinguished':receipt['actual_r45_prior']['completed_tick']==151 and receipt['proof_run'] is False and receipt['compiled'] is False and receipt['exported'] is False,
}
if not all(checks.values()):raise SystemExit([k for k,v in checks.items() if not v])
print(json.dumps({'schema':'r46-parallel-housing-source-check/1','scope':'source pattern checks and actual prior receipt validation only; no GDScript parser, native run, bridge dispatch or browser','checks':checks,'count':len(checks),'pass':True},indent=2))
