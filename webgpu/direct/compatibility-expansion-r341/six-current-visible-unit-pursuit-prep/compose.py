from __future__ import annotations
import hashlib,json,difflib,pathlib,subprocess,tempfile
W=pathlib.Path(__file__).resolve().parent
BASE=W.parent/'vc-r336-integrated-private-source'
PROJECT=BASE/'project'
NAME='frontier_v45_civic_parallel_fronts_match_candidate.gd'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def exact(path, h):assert digest(path)==h, (path,digest(path),h)
def dump(name, data):
    p=W/name
    p.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    return digest(p)
BASE_RECEIPT='09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8'
SOURCE_LEDGER='642146cee24abb7051ef96c8ec5169010a106e987d551dfc2618b684e4bc49c7'
FULL_LEDGER='4f9c1db9cb73dd44d0aa82532e2ef3aa611745510c30fe3ab1c014884b0bec3b'
IMPORT_LEDGER='d98e491c274cb36d5252573116f5f383751832594845eb97d543038d19bbdffb'
UID_LEDGER='68579b568d0229127a4317ed6c78be75b97a27889f607f2945d3592b9bd04d91'
for n,h in [('actual-import-receipt.json',BASE_RECEIPT),('actual-source-files.json',SOURCE_LEDGER),('actual-full-files.json',FULL_LEDGER),('actual-import-files.json',IMPORT_LEDGER),('actual-uid-path-map-files.json',UID_LEDGER)]:exact(BASE/n,h)
source=json.loads((BASE/'actual-source-files.json').read_text())
full=json.loads((BASE/'actual-full-files.json').read_text())
imports=json.loads((BASE/'actual-import-files.json').read_text())
assert len(source)==2647 and len(full)==3549 and len(imports)==810
pins={NAME:'491ada4d0490270dc7cd57507c5d803107165471b589ea79d6700b7fb934d046',
    'frontier_v35_civic_crossroads_food_access_match.gd':'7151c1aa9cb56ab54aac88f18f0d98133063ee06ce3459913ceb6ca644845e09',
    'frontier_compact_fortified_match.gd':'840df4cf9bbc8869066a327c3aa454d1f26babdffa10951e6860c4e27153804b',
    'frontier_compact_storehouse_match.gd':'a76c9cedde3eca5092a9a1ffbab246436b6e0814d025b0e981ec5d3dcefa4a90',
    'frontier_team_match.gd':'6bec547938fafc9765d2bd3593e901fce97705789f6b7abce6a0f624deaa5500',
    'frontier_conquest_ai.gd':'c557d9325e61bb53f801fd525d1203404c7da481658320b6ec06bb8bb4baa188',
    'frontier_realm_ai.gd':'ab707df96024e765cc0582c6b17754ef4f4a9fd4c849fd10a8a34e6a8e1549c3',
    'frontier_r46_parallel_fronts_scope.gd':'1c1a4ec4c3a3aa9e8ebe80d4650e45db5cbf7c28dfd6754a6ccfbe1d82f36ffb',
    'frontier_r46_parallel_fronts_private.gd':'78ce11682553ab690124ef5f7fe986d2b13fbbc03f7b4f5132d86362bd548697',
    'frontier_r46_parallel_fronts_ai.gd':'2a233a9dee969332f9f4ae33878b6233efa81d9e5e9d8d45ee7c5ecf6a82c78e'}
for n,h in pins.items():
    assert source[n]==h==full[n]
    exact(PROJECT/n,h)
for n in [NAME+'.uid']:
    assert source[n]==full[n]
    exact(PROJECT/n,source[n])
old=(PROJECT/NAME).read_bytes()
assert old.endswith(b'\n') and b'func attack(' not in old and b'func _attack_tick(' not in old
add=(W/'append.gd.txt').read_bytes()
new=old+add
assert new[:-len(add)]==old and new.count(b'func attack(')==1 and new.count(b'func _attack_tick(')==1
(W/'project').mkdir(exist_ok=True)
(W/'project'/NAME).write_bytes(new)
def patch(a,b,out):
    data=''.join(difflib.unified_diff(a.decode().splitlines(keepends=True),b.decode().splitlines(keepends=True),fromfile='a/'+NAME,tofile='b/'+NAME))
    p=W/out;p.write_text(data)
    with tempfile.TemporaryDirectory(dir=W) as d:
        d=pathlib.Path(d);(d/NAME).write_bytes(a)
        r=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0','-i',str(p)],cwd=d,capture_output=True,text=True)
        assert r.returncode==0,(r.stdout,r.stderr)
        assert (d/NAME).read_bytes()==b
    return digest(p)
forward=patch(old,new,'r341-forward.patch')
inverse=patch(new,old,'r341-inverse.patch')
# Read-only source-contract audit: these are exact branch/text observations,
# not GDScript execution or a substitute for the actual engine qualification.
base=(PROJECT/'frontier_team_match.gd').read_text()
ai=(PROJECT/'frontier_conquest_ai.gd').read_text()
oldtext=old.decode();addtext=add.decode()
unit_attack=base.split('func attack(seat:int,id:int,kind:String,target_id:int)->bool:',1)[1].split('func _lose_outpost',1)[0]
unit_tick=base.split('func _attack_tick(a:Dictionary):',1)[1].split('func _watchtower_tick',1)[0]
visible_route=base.split('func _repair_path(seat:int,start:Vector2i,contacts:Array)->Dictionary:',1)[1].split('func _repair_reserved',1)[0]
walk=base.split('func _walk(a:Dictionary,speed:float)->bool:',1)[1].split('func repair_enabled',1)[0]
keep_path=base.split('func _keep_path(a:Dictionary,found:Dictionary,new_command:bool=true)->bool:',1)[1].split('func _clear_path',1)[0]
checks={
 'R218_exact_variant_source': all(x in oldtext for x in ['func r218_identity()->bool:', 'open_identity==R218_MODEL_ID','map.mirror_layout_id==ParallelMap.R218_ID','func openlands_enabled()->bool:','players.size()==6']),
 'prior_unit_uses_global_search': 'else _search(a.pos,land)' in unit_attack and 'kind=="facility" and _combat_hall(target.data.kind)' in unit_attack,
 'prior_nonhall_failed_replan_ignored': '_keep_path(a,_search(a.pos,_attack_land(order.kind,target,spec)))' in unit_tick,
 'prior_empty_route_preserves_old_path': 'if found.is_empty():return false' in keep_path and keep_path.index('if found.is_empty():return false')<keep_path.index('a.goal=found.goal'),
 'prior_walk_global_fallback': '_search(a.pos,[a.goal],gather_seat)' in walk,
 'native_visible_bfs_checks_visible_before_free': all(x in visible_route for x in ['if visible.has(c) and _free(c):goals[c]=true','not visible.has(land) or not _free(land)']),
 'prior_AI_treats_attack_as_active': 'if t.mode=="attack":return true' in ai,
 'new_target_visibility_before_health': addtext.index('not _visible(seat,target.pos)')<addtext.index('float(target.data.hp)'),
 'new_initial_failure_transactional_source': addtext.index('if not _keep_path(a,route):return false')<addtext.index('a.attack={"kind":"unit"'),
 'new_scope_preserves_other_commands': 'if kind!="unit" or not _r341_unit_pursuit_active():return super.attack(seat,id,kind,target_id)' in addtext and 'if order.get("kind","")!="unit" or not _r341_unit_pursuit_active():' in addtext,
 'new_replan_visible_native_only': addtext.count('_repair_path(')==2 and ' _search(' not in addtext,
 'new_current_prefix_guard': all(x in addtext for x in ['a.goal==a.pos or cursor<0 or cursor>=path.size()','not _visible(a.seat,a.goal) or not _free(a.goal)','not _visible(a.seat,cell) or not _free(cell)','map.distance(cell-previous)!=1','float(spec.speed)*DT+0.00001']),
 'new_failure_stops_stale_attack': 'if not _keep_path(a,route,false) or not _r341_unit_route_current(a,target,spec):' in addtext and 'a.mode="idle"\n\t_clear_path(a)' in addtext,
 'new_damage_sole_inherited': 'if _free(a.pos) and _attack_in_range("unit",target,spec,a.pos):\n\t\tsuper._attack_tick(a)' in addtext and not any(x in addtext for x in ['target.data.hp=', 'a.cool=', '_pay(', '.bank', '.queue', '_spawn(', 'CLAIM_PRICE']),
}
assert all(checks.values()),checks
new_hash=sha(new);old_hash=sha(old)
source2=dict(source);full2=dict(full);source2[NAME]=new_hash;full2[NAME]=new_hash
assert len(source2)==2647 and len(full2)==3549
assert [k for k in source2 if source2[k]!=source[k]]==[NAME]
assert [k for k in full2 if full2[k]!=full[k]]==[NAME]
s2=dump('expected-source-files.json',source2);f2=dump('expected-full-files.json',full2)
contract=dump('source-contract-checks.json',{
  'schema':'vc-r341-source-contract-audit/1','checks':checks,
  'source_inspection_only':True,'actual_godot_parser':False,'actual_runtime':False,
  'base_actual_import':BASE_RECEIPT,'changed_source':NAME,
  'negative_cases_pending_actual':['foreign actor / dead actor / worker -> reject without replacing previous order',
   'friendly target / dead target / eliminated target owner / hidden target -> reject',
   'current-visible enemy but only route through hidden cells -> reject with no hidden-route query',
   'previous accepted contact remains legal but moving target now outside native range -> recompute native current-visible approach',
   'blocked/unseen/invalid next step or obsolete goal -> replan only current-visible; if none, idle plus cleared path, do not continue old goal',
   'target disappears from current sight -> inherited idle contract, not last-known-to-live tracking',
   'current legal in-range hit -> same native counter/HP/cooldown/committed signal; no extra hit on approach',
   'non-R218/R102/2P/4P and keep/facility/outpost -> unchanged inherited implementation'],
  'declared_actual_execution':'none; all assertions are source text/patch/ledger checks; runtime fixture and genuine browser remain pending'
})
receipt={
  'schema':'vc-r341-r218-native-current-visible-unit-pursuit-source-only/1',
  'base_actual_import_receipt_sha256':BASE_RECEIPT,'base_actual_source_files_sha256':SOURCE_LEDGER,
  'base_actual_full_files_sha256':FULL_LEDGER,'base_actual_import_files_sha256':IMPORT_LEDGER,
  'base_actual_uid_semantic_map_sha256':UID_LEDGER,'prior_actual_uid_records':1193,
  'actual_base_source_and_critical_pins':pins,
  'forward_existing_source_changes':{NAME:{'old':old_hash,'new':new_hash}},
  'inverse_existing_source_changes':{NAME:{'old':new_hash,'new':old_hash}},
  'expected_preimport_counts':{'source':2647,'imports':810,'full':3549,'new_uid':0},
  'expected_preimport_source_files_sha256':s2,'expected_preimport_full_files_sha256':f2,
  'source_patch_sha256':forward,'inverse_patch_sha256':inverse,
  'source_contract_checks_sha256':contract,'append_sha256':sha(add), 'recipe_sha256':digest(W/'compose.py'),
  'disjoint':'One existing R218 exact six model script; no R46/R293/R301/R135/R142/V9/R340 touched; no new files inside project, UID, asset, price, resource, AI, save schema or production logic.',
  'source_defect':'Inherited non-hall unit attack initially uses global _search and moving target replan ignores _keep_path(false), which retains old goal/path and attack mode. _walk may global-repair stale path, and inherited AI _threat_order treats attack as already active. Current-visible target pursuit may remain committed to stale path or accept a route dependent on unseen blockers.',
  'authority':'Exact R218 native unit attack only; existing _actor/_target/_visible/_live/allied/_attack_land/_repair_path and _keep_path; revalidate legal/currently-visible goal and immediate path traversable prefix; cancel invalid/unreachable attack using inherited idle/_clear_path. On a legal current in-range tile delegate actual damage/counters/cooldown/death/signals to unchanged native parent. No hidden target live tracking, no knowledge grant. Initial rejected command leaves previous order unchanged. Scope delegates all non-unit and non-R218 orders.',
  'prior_actual_R330_house_evidence_sha256':'2d38d02907a86f45b4f26bdfcf695fd58805fc5fc09b71637333e9e2bb3b23eb',
  'prior_actual_evidence_scope':'R330 real paid completed house only; no actual R341 attack or move proof.',
  'qualification_next':'Native parser of changed model and R46 exact scope/view; exact actual UID/import ledger; deterministic R218 fixture through official native commands with visible moving enemy, replan route then legal attack, obscured target stop, blocked route stop, negative ownership/worker and hidden-route checks. Real normal paid barracks/spear and naturally visible enemy in later one private battle; no fabricated event or forced hidden target. Existing 2/4 and R102 remain inherited, no public claim until observed.',
  'actual_materialization':False,'actual_import':False,'actual_runtime':False,'actual_export':False,
  'actual_browser':False,'actual_public':False,'actual_new_gameplay_proof':False,'source_only':True}
rh=dump('source-receipt.json',receipt)
print(json.dumps({'receipt_sha256':rh,'changed_file':NAME,'old':old_hash,'new':new_hash,'forward':forward,'inverse':inverse,'static_checks':len(checks),'source':s2,'full':f2},indent=2))
