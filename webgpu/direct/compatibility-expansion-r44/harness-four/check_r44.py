"""Pure readiness/selection/art gate fixtures. Uses archived R40/R43 receipts;
no browser, no actual R44 screenshot or native action generated here.
"""
from pathlib import Path
import json, copy, subprocess,tempfile,ast,hashlib
from aim_readiness import READY_FN
from direct_aim import DIRECT_AIM
from art_proof import art_state_valid,art_bracket,compare_r40,selection_gate
P=Path(__file__).resolve().parent
stage=Path('/tmp/vc-r44-final')
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=='5f4b4823a0f2f76e9b86fe01f35ba54d86fa4c96c79f7b94f2a00f7c6466aae9'
stage=stage/'package'
assert hashlib.sha256((stage/'runtime/compatibility-expansion-r44-console.mjs').read_bytes()).hexdigest()=='28ac129ebb5d5d5f9a9f45f1d7a303a5c72b8a908603b6565b94755b914c7e87'
assert 'r44TouchDiagnostic' in (stage/'runtime/compatibility-expansion-r44-console.mjs').read_text()
assert 'actualR44LimestoneAndWheelClay' in (stage/'runtime/compatibility-expansion-r44-cartway-terrain.mjs').read_text()
r43=json.load(open('/tmp/vc-r43-four-smoke/receipt.json'))
r40=json.load(open('/tmp/vc-r40-smoke/receipt.json')) 
# detached data rows emulate already visible native frame. Negative uses R43
# actual stale gap and sequences, not fake trusted events from the game.
h=r43['runtime_pre_capture'];l=h['actualRenderDiagnostics']['lastLease'];v=h['actualRenderDiagnostics']['lastRender']
d={'session':l['session'],'sequence':l['sequence'],'tick':l['tick'],'active':True,'paused':False,'input_allowed':True}
e={**d,'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[],'actual_backend':'webgl2'}
x={'native':dict(d),'displayed':dict(d),'evidence':e};health={'native':dict(d),'displayed':dict(d),'actualR28RenderDiagnostics':h['actualRenderDiagnostics']}
script='const ready='+READY_FN+'; const x='+json.dumps(x)+'; const h='+json.dumps(health)+'; const now='+str(l['wall']+10)+''';
const C=(f)=>JSON.parse(JSON.stringify(f)),checks={};
checks.current=!!ready(x,h,now);
checks.expired=!ready(x,h,now+1240.6);
const a=C(x),b=C(h);a.native.tick+=2;b.native.tick+=2;a.native.sequence+=3;b.native.sequence+=3;
checks.twoTickLag=!!ready(a,b,now);
a.native.tick+=1;b.native.tick+=1;
checks.threeTickLag=!ready(a,b,now);
const c=C(h);c.actualR28RenderDiagnostics.lastLease.sequence-=1;
checks.leaseMismatch=!ready(x,c,now);
const d=C(h);d.actualR28RenderDiagnostics.lastLease.visible=false;
checks.notVisible=!ready(x,d,now);
const e=C(x);e.native.native_viewport_recovery={hold:true};
checks.hold=!ready(e,h,now);
const f=C(h);f.native.sequence+=1;
checks.crossReadNativeSequenceMismatch=!ready(x,f,now);
const g=C(x);g.evidence.tick+=1;
checks.evidenceTickMismatch=!ready(g,h,now);
checks.clockInvalid=!ready(x,h,later());
function later(){return NaN;}
console.log(JSON.stringify(checks));'''
with tempfile.NamedTemporaryFile(suffix='.mjs',mode='w') as f:
 f.write(script);f.flush();checks=json.loads(subprocess.check_output(['node',f.name],text=True))
# Syntax check the actual evaluated direct and selection scripts.
for n in ast.walk(ast.parse((P/'smoke_four.py').read_text())):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='expression' for t in n.targets) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Constant):
  with tempfile.NamedTemporaryFile(suffix='.mjs',mode='w') as f:
   f.write('export default '+n.value.func.value.value.replace('READY_FN',READY_FN));f.flush();subprocess.run(['node','--check',f.name],check=True)
with tempfile.NamedTemporaryFile(suffix='.mjs',mode='w') as f:
 f.write('export default '+DIRECT_AIM);f.flush();subprocess.run(['node','--check',f.name],check=True)
checks['actual_evaluated_JS_syntax']=True
# Pure R44 hypothetical road receipt using R40 archived exact camera/pose,
# with synthetic R44 marker explicitly identified as fixture.
base=r40['actual_capture_checkpoints']['actual-r40-opening.png']['before'];k=base['displayed']['keep'];v=base['displayed']['camera'];r=base['render']['row'];n={**d,'view':v,'keeps':[k],'hold':False}
marker={'schema':'vc-r44-limestone-cartway/1','actualNativeCrownAndMeasuredTread':True,'actualSameNativeCurrentReservedMask':True,'actualSameExactLicensedPhotoBindings':True,'actualNoNewSamplerDrawGeometryOrGameplay':True,'actualSameCrossSectionAlpha':True,'actualPhotoBodyWeight':.43,'actualPhotoTreadWeight':.23,'visualAdmission':False}
rr={'session':n['session'],'sequence':n['sequence'],'tick':n['tick'],'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','backend':'webgl2','missing':[],'terrain_status':'PRIVATE_LIVE_CURRENT_PBR_TERRAIN','art':marker,'keepArt':[r],'raster':{'actualFramebuffer':[438,202]}}
a={'native':copy.deepcopy(n),'displayed':copy.deepcopy(n),'render':rr,'lease':l,'visible':True,'viewport':[844,390],'canvas':[0,0,844,390]}
checks['hypothetical_art_bracket_exact']=art_bracket(a,copy.deepcopy(a))['pass']
b=copy.deepcopy(a);b['displayed']['view']['orthographic_size']+=1
checks['changed_camera_rejected']=not art_bracket(a,b)['pass']
b=copy.deepcopy(a);b['render']['art']=None
checks['absent_R44_marker_rejected']=not art_state_valid(b)
b=copy.deepcopy(a);b['render']['raster']['actualFramebuffer']=[365,168]
checks['changed_raster_inside_capture_rejected']=not art_bracket(a,b)['pass']
checks['archive_R40_camera_and_pose_exact_if_hypothetical_R44_match']=compare_r40(r40,a,a)['eligible']
# Real R43 no selection response retained; no inferred pass without ACK.
old_aim=copy.deepcopy(r43['worker_aim']);post=r43.get('failure_action_observation') or {}
checks['archived_R43_missing_ack_rejected']=not selection_gate(old_aim,{}, {},post)['pass']
# Hypothetical exact new aim, trusted reader transcript, and native ACK.
aim={**old_aim,'session':1,'sequence':30,'tick':7,'priorRequest':2,'readiness':{'schema':'vc-r44-exact-visible-aim/1','session':1,'native_sequence':30,'native_tick':7,'tick_lag':1,'last_render_age_ms':90,'last_visible_lease_age_ms':80}}
rq={'type':'tap','request_id':3,'session':1};ack={'accepted':True,'session':1,'request_id':3,'selected':[aim['id']]}
post={'trustedEvents':[{'event':q,'target':'battlefield','trusted':True,'type':'touch','point':aim['point'],'at':50+i*80} for i,q in enumerate(['down','up'])]}
checks['hypothetical_exact_selection_gate']=selection_gate(aim,rq,ack,post)['pass']
bad=copy.deepcopy(post);bad['trustedEvents'][1]['trusted']=False
checks['untrusted_selection_rejected']=not selection_gate(aim,rq,ack,bad)['pass']
out={'scope':'detached JS/Python gate tests; actual archived R43 negative and R40 pose readback, positive synthetic R44 fixtures only, no screenshot or browser', 'checks':checks,'pass_count':sum(checks.values()),'pass':all(checks.values())}
(P/'check-r44-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));assert out['pass']
