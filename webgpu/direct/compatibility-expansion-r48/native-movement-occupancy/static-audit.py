#!/usr/bin/env python3
"""Read-only source and R45 evidence check; not a native runtime test."""
import hashlib,json,pathlib
here=pathlib.Path(__file__).parent
project=pathlib.Path('/tmp/vc-r45-native-proof/project')
r32=pathlib.Path('/tmp/vc-r32-work/occupancy')
r45=pathlib.Path('/tmp/vc-r45-four-smoke/receipt.json')
manifest=pathlib.Path('/tmp/vc-r45-qualified/manifest.json')
assertions=[]
def check(label,condition):
    assert condition,label
    assertions.append(label)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
base=project/'frontier_team_match.gd'
base_sha='805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f'
check('exact R32 base equals R45 native source',sha(base)==sha(r32/base.name)==base_sha)
pins={'frontier_v17_civic_crossroads_timber_match.gd':'0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691',
'frontier_compact_satellite_match.gd':'53fb55dc8bb6cc3c045f8c8352588646c30cdd0f5a818a704137c496e54d86e4',
'frontier_compact_storehouse_match.gd':'a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90',
'frontier_v15_civic_crossroads_roster.gd':'01449172513babf5346fbe53d7122acf74007614afa4e6bd32a8fbd3653d7d99'}
for name, digest in pins.items():check('exact '+name,sha(project/name)==digest)
m=json.loads(manifest.read_text())
check('active 4P PCK exact R32/R45 identity',m['expansion_r32_provenance']['current_native_pack']==m['expansion_r45_provenance']['current_native_pack']=={'bytes':57983572,'sha256':'76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe'})
check('R45 passive receipt exact',sha(r45)=='8cb7c36798c30ff00ed71b0fc70226e5a70fc039066c34d85691fb954c71bd23')
r=json.loads(r45.read_text())
check('worker3 aimed tick9',r['selection_aim']['id']==3 and r['selection_aim']['tick']==9)
def walk(obj):
    if isinstance(obj,dict):
        yield obj
        for value in obj.values():yield from walk(value)
    elif isinstance(obj,list):
        for val in obj:yield from walk(val)
events=[]
for obj in walk(r):
    if obj.get('type') not in ('pointerdown','pointerup') or obj.get('tick')!=13 or not obj.get('trusted'):continue
    actors={a['id']:a for a in obj.get('actors',[])}
    if 1 in actors and 3 in actors and actors[1]['world']==actors[3]['world'] and actors[1]['mode']==actors[3]['mode']=='gather':
        events.append({'type':obj['type'],'tick':13,'sequence':obj.get('sequence'),'actors':[actors[1],actors[3]]})
check('trusted native tick13 overlap down AND up',set(x['type'] for x in events)=={'pointerdown','pointerup'})
check('R45 selection failed',r['failure']=="AssertionError('Exact selected worker not established')")
s=base.read_text()
walk_src=s.split('func _walk(',1)[1].split('\nfunc ',1)[0]
check('old walk lacks actor occupancy','if not _free(p):break' in walk_src and 'a.pos=p' in walk_src and 'people' not in walk_src)
gather=s.split('func gather(',1)[1].split('\nfunc ',1)[0]
check('native ordinary stock legal approach radius three','map.area(target.pos,3)' in gather and 'if not _keep_path(a,_search(a.pos,around' in gather)
train=s.split('func _train_tick(',1)[1].split('\nfunc ',1)[0]
check('R32 deployment occupancy only','occupied[actor.pos]=true' in train and 'occupied[deployment.cell]=true' in train)
candidate=(here/'frontier_r48_timber_worker_spacing_candidate.gd').read_text()
check('new isolated explicit setup','func setup_candidate()' in candidate and 'spacing_requested:=false' in candidate)
check('only owned actors used for avoidance','other.seat!=a.seat' in candidate)
check('seek only, non-farm/woodlot home stock','a.phase=="seek"' in candidate and '_home_gather_route_seat' in candidate and 'not stock[node].has("farm_site")' in candidate)
check('equal length path splice, no arbitrary pos/cargo mutation','path.size()==steps' in candidate and 'a.path[a.cursor+i]=replacement[i]' in candidate and 'a.pos=' not in candidate and 'a.cargo=' not in candidate)
check('exact legacy native walk remains fallback','return super._walk(a,speed)' in candidate)
print(json.dumps({'static_checks':len(assertions),'assertions':assertions,'actual_passive_events':events[:2],'native_candidate_executed':False,'browser_executed':False,'old_active_pck_changed':False,'source_pins':{base.name:base_sha,**pins}},indent=2))
