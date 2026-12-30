from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r214-integrated-private-source';P=B/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def one(t,a,b):
 assert t.count(a)==1,a
 return t.replace(a,b)
base_pin='cdd21ca22b9761ffb5c901fa7e27b838a8bcdbade00423b80d964d08d4f92600'
bi=load(B/'actual-import-receipt.json',base_pin)
old=load(B/'actual-full-files.json',bi['full_files_sha256'])
source=load(B/'actual-source-files.json',bi['source_files_sha256'])
imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
audit=load(D/'static-audit.json','986fce8aea8a24ca2f09c0ae73ec097ac57cd6ba7c87748db732b87305d1a05e')
assert audit['old_manifest_sha256']==old['candidate-layout-balanced-r102.json']
manifest=D/'candidate-layout-balanced-r218.json';assert sha(manifest)==audit['new_manifest_sha256']=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf'
changes={}
def edit(rel,fn):
 p=P/rel;assert sha(p)==old[rel]
 out=D/'overlay'/rel;out.write_text(fn(p.read_text()))
 assert sha(out)!=old[rel]
 changes[rel]={'before':old[rel],'after':sha(out),'from':str(out.relative_to(W)),'bytes':out.stat().st_size}
G='frontier_v45_civic_parallel_fronts_geometry_candidate.gd'
def geometry(s):
 s=one(s,'var candidate_ready := false','''const R218_ID="v218_parallel_fronts_equal_service_geometry_v1"
const R218_MANIFEST_SHA="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf"
const R218_NATIVE_ARG="--r218-native-six-balanced-ore"
static func r218_native_requested()->bool:
	return not OS.has_feature("web") and R218_NATIVE_ARG in OS.get_cmdline_user_args()
var candidate_ready := false''')
 s=one(s,'\tcandidate_ready=false\n\tif count!=6','\tcandidate_ready=false\n\tvar alternate:bool=requested_layout_identity==R218_ID and r218_native_requested()\n\tif count!=6')
 s=one(s,'or requested_layout_identity!=CANDIDATE_ID:', 'or (requested_layout_identity!=CANDIDATE_ID and not alternate):')
 s=one(s,'path_join("candidate-layout-balanced-r102.json")','path_join("candidate-layout-balanced-r218.json" if alternate else "candidate-layout-balanced-r102.json")')
 s=one(s,'source.sha256_text()!=MANIFEST_SHA','source.sha256_text()!=(R218_MANIFEST_SHA if alternate else MANIFEST_SHA)')
 s=one(s,'decoded.get("schema","")!=CANDIDATE_ID','decoded.get("schema","")!=requested_layout_identity')
 s=one(s,'mirror_layout_id=CANDIDATE_ID;profile_id=requested_profile','mirror_layout_id=requested_layout_identity;profile_id=requested_profile')
 return s
edit(G,geometry)
M='frontier_v45_civic_parallel_fronts_match_candidate.gd'
def model(s):
 s=one(s,'const PARALLEL_JOBS:=','''const R218_MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
var r218_access_evidence:Dictionary={}
static func r218_native_requested()->bool:return ParallelMap.r218_native_requested()
func r218_identity()->bool:
	return r218_native_requested() and open_identity==R218_MODEL_ID and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.R218_ID
func parallel_identity_matches()->bool:
	return (open_identity==PARALLEL_MODEL_ID and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.CANDIDATE_ID) or r218_identity()
const PARALLEL_JOBS:=''')
 s=one(s,'\tif count!=6 or requested_layout_identity!=PARALLEL_MODEL_ID','\tvar alternate:bool=requested_layout_identity==R218_MODEL_ID and r218_native_requested()\n\tif count!=6 or (requested_layout_identity!=PARALLEL_MODEL_ID and not alternate)')
 s=one(s,'\topen_ready=false;open_identity="";open_failure=""','\tr218_access_evidence.clear()\n\topen_ready=false;open_identity="";open_failure=""')
 s=one(s,'map_pattern,ParallelMap.CANDIDATE_ID):return','map_pattern,ParallelMap.R218_ID if alternate else ParallelMap.CANDIDATE_ID):return')
 s=one(s,'return open_ready and open_identity==PARALLEL_MODEL_ID and players.size()==6 and map.get_script()==ParallelMap and map.candidate_ready and map.mirror_layout_id==ParallelMap.CANDIDATE_ID','return open_ready and parallel_identity_matches() and players.size()==6')
 s=one(s,'satellite_layout_identity==PARALLEL_MODEL_ID+"-fields"','satellite_layout_identity==open_identity+"-fields"')
 s=one(s,'roster_plan={"plan_id":PARALLEL_MODEL_ID+"-opening"','roster_plan={"plan_id":(R218_MODEL_ID if map.mirror_layout_id==ParallelMap.R218_ID else PARALLEL_MODEL_ID)+"-opening"')
 anchor='\t\t\tif a.mode!="gather" or a.job!=p.stocks[PARALLEL_JOBS[i]]:return _parallel_abort("parallel native opening job rejected")\n\treturn true'
 s=one(s,anchor,anchor.replace('\n\treturn true','\n\tif alternate and not _r218_verify_actual_service():return _parallel_abort("R218 actual iron service fairness held")\n\treturn true'))
 return s+'''
# Setup-only actual native BFS and actual satellite contact ring, never
# exposed as live opponent data or used by AI to peek into current fog.
func _r218_verify_actual_service()->bool:
	if ticks!=0 or not r218_identity() or not roster_enabled():return false
	var rows:Array=[]
	var exact_flag_steps=[
		[115,65,45,70,160,205,250],
		[45,155,110,65,70,115,160],
		[110,245,200,155,65,45,70]]
	for seat:int in players.size():
		var p:Dictionary=players[seat]
		if p.bank!=[115,110,24]:return false
		var steps:PackedInt32Array=map.distances_from(p.entry)
		var flag_steps:Array=[]
		for f:Dictionary in outposts:flag_steps.append(steps[map.index(f.pos)])
		if flag_steps!=exact_flag_steps[seat%3]:return false
		var service:Array=[]
		var flags:Array=[]
		for lane:Array in map.artery_paths[seat]:
			var j:int=map.neutral.find(lane[-1])
			if j<0:return false
			var bonus:int=-1
			for id:int in outposts[j].stocks:
				var s:Dictionary=stock[id]
				if s.kind==2 and s.left==65 and s.source==j and s.owner==-1:
					if bonus>=0:return false
					bonus=id
			if bonus<0:return false
			var best:int=999999
			for c:Vector2i in satellite_contacts(bonus):
				if map.can_walk(c) and steps[map.index(c)]>=0:best=mini(best,steps[map.index(c)])
			service.append(best);flags.append(j)
		if service!=[43,44,87]:return false
		rows.append({"seat":seat,"assigned_lane_flags":flags,"actual_native_bonus_contact_steps":service,"actual_flag_shortest_steps":flag_steps})
	r218_access_evidence={"schema":"vc-r218-actual-native-initial-iron-access/1","actual_model_setup_tick":ticks,"rows":rows,"actual_equal_per_lane":true,"actual_native_home_and_stock_totals_unchanged":true,"scope":"initial native service only; no actual battle outcome or Web admission"}
	return true
'''
edit(M,model)
edit('frontier_r46_parallel_fronts_scope.gd',lambda s:one(one(s,'const PROFILE="vc-r102-parallel-fronts-balanced-six/1"','const PROFILE="vc-r102-parallel-fronts-balanced-six/1"\nconst R218_PRESET="parallel_fronts_6p_equal_iron_service_native_r218_v1"'),'g.open_identity!=Model.PARALLEL_MODEL_ID','not g.parallel_identity_matches()').replace(' and m.mirror_layout_id==Geometry.CANDIDATE_ID and',' and g.parallel_identity_matches() and'))
edit('frontier_r46_parallel_fronts_ai.gd',lambda s:one(s,'g.open_identity==ParallelModel.PARALLEL_MODEL_ID','g.parallel_identity_matches()'))
edit('frontier_r135_parallel_growth.gd',lambda s:one(s,'g.open_identity!="v102_parallel_fronts_equal_neutral_model_v1"','(g.open_identity!="v102_parallel_fronts_equal_neutral_model_v1" and not (g.has_method("r218_identity") and g.r218_identity()))'))
E='frontier_r46_parallel_fronts_private.gd'
def entry(s):
 s=one(s,'if preset!=Scope.PRESET or count!=6:','var alternate:bool=preset==Scope.R218_PRESET and Scope.Model.r218_native_requested()\n\tif (preset!=Scope.PRESET and not alternate) or count!=6:')
 s=one(s,'Scope.Model.PARALLEL_MODEL_PROFILE,Scope.Model.PARALLEL_MODEL_ID):','Scope.Model.PARALLEL_MODEL_PROFILE,Scope.Model.R218_MODEL_ID if alternate else Scope.Model.PARALLEL_MODEL_ID):')
 s=one(s,'return {"ok":true,"preset":Scope.PRESET,','return {"ok":true,"preset":preset,')
 return s
edit(E,entry)
V='frontier_r46_parallel_fronts_view.gd'
def view(s):
 s=one(s,'func _lab_scope()->bool:','''# Only explicit direct native scene test, never the common router row,
# Web, saved session, URL or public route table.
func _r218_direct_variant()->bool:
	if not ParallelScope.Model.r218_native_requested():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return router==null or (not router.pending and router.current_count==4)

func _lab_scope()->bool:''')
 s=one(s,'title_new.pressed.connect(request_lab_new.bind(6,true))','title_new.pressed.connect(request_lab_new.bind(6,true))\n\tif _r218_direct_variant():heading.text="六人均衡鐵礦前線（私人）";title_new.text="開始均衡鐵礦前線"')
 s=one(s,'lab_status.text="對稱初始路距｜AI 戰略尚未完整驗證";','lab_status.text=("同等鐵礦服務距離｜實際戰局待驗證" if _r218_direct_variant() else "對稱初始路距｜AI 戰略尚未完整驗證");')
 s=one(s,'ParallelEntry.start(ParallelScope.PRESET,count,session_seed)','ParallelEntry.start(ParallelScope.R218_PRESET if _r218_direct_variant() else ParallelScope.PRESET,count,session_seed)')
 return s
edit(V,view)
edit('frontier_r46_parallel_render_bridge.gd',lambda s:one(s,'return not disposed and SixScope.active_view(v())','return not disposed and SixScope.active_view(v()) and v().sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID'))
# The original runtime Web export filter is deliberately unchanged.
# New manifest is native direct-file private only. Future native-pack work
# would need its own exact include; never silently add to public Web pack.
rel='candidate-layout-balanced-r218.json'
assert rel not in old
changes[rel]={'before':None,'after':sha(manifest),'from':str(manifest.relative_to(W)),'bytes':manifest.stat().st_size}
target=old|{k:v['after'] for k,v in changes.items()};ts=source|{k:v['after'] for k,v in changes.items()}
assert {k:v for k,v in target.items() if not k.startswith('.godot/')}==ts
for n,x in [('source',ts),('import',imports),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
p102=W/'vc-r102-fair-six-native-proof/actual-native-receipt.json';prior=json.loads(p102.read_text());assert prior['actual']['pass']
receipt={'schema':'vc-r218-six-native-iron-service-fairness-source/1','actual_godot_runtime':False,'actual_source_only':True,'public':False,'base_actual_import_receipt_sha256':base_pin,'base_source_sha256':bi['source_files_sha256'],'base_import_sha256':bi['import_files_sha256'],'base_full_sha256':bi['full_files_sha256'],'prior_actual_r102_native_sha256':sha(p102),'source_static_audit_sha256':sha(D/'static-audit.json'),'changed_source':changes,'expected_source_sha256':sha(D/'expected-source-files.json'),'expected_import_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_sha256':sha(D/'expected-pre-import-full-files.json'),'source_count':len(ts),'import_count':len(imports),'full_count':len(target),'native_direct_only_flag':'--r218-native-six-balanced-ore','new_model':'v218_parallel_fronts_equal_service_model_v1','new_geometry':'v218_parallel_fronts_equal_service_geometry_v1','old_model_preserved':True,'web_admission_changed':False,'old_authority_bridge_scope_preserved':True,'new_web_export_inclusion':False,'new_uid_sidecars_expected':[],'scope':'Actual stock masks relocated on existing axis, exact same all material amounts; source-derived static BFS equal nearest three bonus iron service lengths, future actual native model setup gate verifies actual same; no change to starting units/home/spawn/roads/rules/fees/save or public route. All global ally pair distances need not be equal in parallel teams; not a new radial map.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'))
