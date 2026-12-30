"""Pure fixture + Python AST/embedded JS syntax only. No browser, Godot, or actual native model."""
import copy,json,ast,subprocess,hashlib
from pathlib import Path
from r47_proof import paid_site,gate,bracket,MASK,MATS,SHA,TRIS
a={'id':8,'owner':0,'team':0,'kind':'stable','cell':[3,4],'footprint':[[3+x,4+z] for x,z in sorted(MASK)],'done':False,'world':[2.55,0,3.4],'yaw':0}
aim={'oldSites':[],'cell':[3,4],'bank':[100,110,20],'tick':9,'session':1}
reply={'accepted':True,'session':1,'tick':9,'currentBuildEvidence':{'session':1,'tick':9,'ownVisibleSites':[a],'bank':[100,26,20]}}
view={'position':[0,0,0],'focus':[0,0,0],'basis':[[1,0,0],[0,1,0],[0,0,1]],'logical_rect':[0,0,844,390],'orthographic_size':31,'keep_aspect':1}
n={'session':1,'sequence':10,'tick':9,'active':True,'paused':False,'input_allowed':True,'view':view,'sites':[a]}
e={'session':1,'sequence':10,'tick':9,'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[],'raster':{'actualFramebuffer':[844,390]},'staticRows':[]}
l={'session':1,'sequence':10,'tick':9,'presented':True,'visible':True,'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH'}
base={'visible':True,'canvas':[0,0,844,390],'viewport':[844,390],'native':n,'displayed':copy.deepcopy(n),'render':e,'lease':l}
def phase(k):
 q=copy.deepcopy(base)
 for s in ('native','displayed'):
  q[s]['sites'][0]['construction_art_pose']={'schema':'vc-current-native-site-construction-presentation/2','site_id':8,'actual_kind':'stable','actual_owner':0,'actual_team':0,'native_footprint_cells':21,'legacy_pad':False,'native_halted':False,'construction_progress':{'schema':'vc-current-native-construction-progress/1','basis':'actual_paid_work_milestone','phase_count':4,'phase':k}}
 q['render']['staticRows']=[{'id':'site:8','actual_progress_art_v3':{'phase':k,'actual_native_milestone':k,'kind':'stable','actual_current_occupied_cells':21,'actual_full_current_triangle_support':True},'actual_total_stage_triangles':TRIS[k],'actual_not_final_complete_art':True}]
 return q
def complete():
 q=copy.deepcopy(base)
 for s in ('native','displayed'):q[s]['sites'][0]['done']=True
 q['render']['stableSource']={'state':'ready','attempts':1,'existingPayloadBytes':1935151}
 q['render']['staticRows']=[{'id':'site:8','actual_source_sha256':SHA,'actual_full_paid_site_triangle_support':True,'actualR47LicensedStable':{'schema':'vc-r47-current-paid-stable-source/1','actualStableSiteId':8,'actualOwner':0,'actualTeam':0,'actualNativeCell':a['cell'],'actualNativeWorld':a['world'],'actualNativeYaw':a['yaw'],'actualNativeOccupiedCells':21,'actualFullTriangleSAT':True,'actualSourceTriangles':1411,'actualSourcePrimitives':10,'actualSourceEmbeddedImages':11,'actualSourceMaterialNames':MATS,'actualCanonicalSourceSha':SHA,'actualTeamSourceSha':SHA,'actualNativePaidCompleteOnly':True,'visualAdmission':False}}]
 return q
out={}
def check(name,x):out[name]=bool(x)
check('payment exact',paid_site(reply,aim)['pass'] and paid_site(reply,aim)['exact_debit'])
for name,mut in [('rejected',lambda x:x.update(accepted=False)),('wrong session',lambda x:x.update(session=2)),('wrong mask',lambda x:x['currentBuildEvidence']['ownVisibleSites'][0]['footprint'].pop()),('duplicated site',lambda x:x['currentBuildEvidence']['ownVisibleSites'].append(copy.deepcopy(a))),('wrong cell',lambda x:x['currentBuildEvidence']['ownVisibleSites'][0].update(cell=[4,4])),('already complete',lambda x:x['currentBuildEvidence']['ownVisibleSites'][0].update(done=True))]:
 q=copy.deepcopy(reply);mut(q);check(name,not paid_site(q,aim)['pass'])
q=copy.deepcopy(reply);q['currentBuildEvidence']['bank']=[100,27,20];check('wrong debit',not paid_site(q,aim)['exact_debit'])
for i in range(4):check('phase '+str(i),gate(phase(i),a,1)['phase_art_pass'] and not gate(phase(i),a,1)['complete_pass'])
q=phase(1);q['render']['staticRows'][0]['actual_progress_art_v3']['phase']=2;check('wrong phase',not gate(q,a,1)['phase_art_pass'])
q=phase(0);q['native']['sites'][0]['construction_art_pose']['native_halted']=True;check('halted construction',not gate(q,a,1)['phase_art_pass'])
q=complete();check('complete exact',gate(q,a,1)['complete_pass']);check('capture bracket',bracket(q,q,a,1)['pass'])
for name,mut in [('no model',lambda x:x['render']['staticRows'].clear()),('source failure',lambda x:x['render']['stableSource'].update(state='failed')),('source retry',lambda x:x['render']['stableSource'].update(attempts=2)),('wrong source',lambda x:x['render']['staticRows'][0]['actualR47LicensedStable'].update(actualCanonicalSourceSha='x')),('no fit',lambda x:x['render']['staticRows'][0]['actualR47LicensedStable'].update(actualFullTriangleSAT=False)),('phantom complete',lambda x:x['native']['sites'][0].update(done=False)),('different owner',lambda x:x['displayed']['sites'][0].update(owner=1)),('stale frame',lambda x:x['lease'].update(sequence=9)),('false visual admission',lambda x:x['render']['staticRows'][0]['actualR47LicensedStable'].update(visualAdmission=True))]:
 q=complete();mut(q);check(name,not gate(q,a,1)['complete_pass'])
s=Path('smoke_four.py').read_text();ast.parse(s);check('one paid action only',s.count("touch(candidate,'paid_stable','tap')")==1 and s.count("touch(arm,'arm_stable','command'")==1)
check('exact pin requires final manifest/console/scene',all(k in s for k in ["pins['manifest']","pins['console']","pins['scene']"]) and json.loads(Path('integrated-pins.json').read_text())=={'manifest':None,'console':None,'scene':None})
# Syntax compile full extracted action expressions (not execution). 
from aim_readiness import READY_FN
tree=ast.parse(s)
for k in ('WORKER_AIM','CMD','FRESH_PLACE'):
 node=next(x for x in ast.walk(tree) if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id==k for y in x.targets))
 source=node.value.func.value.value.replace('READY_FN',READY_FN)
 r=subprocess.run(['node','--check','-'],input='('+source+');',text=True,capture_output=True)
 check(k+' source JS syntax',r.returncode==0)
 if r.returncode:print(r.stderr)
result={'scope':'detached synthetic gates + source syntax only, no runtime/actual stable proof','checks':out,'passed':sum(out.values()),'total':len(out)}
Path('check-r47-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));assert all(out.values())
