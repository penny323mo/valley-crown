"""Detached actual-readback gates and runner syntax; no application launch."""
import ast,copy,json,subprocess,tempfile
from pathlib import Path
from r46_proof import raw_order_gate,feedback_gate,capture_bracket,landscape_bracket
from aim_readiness import READY_FN
checks=[]
def ck(name,ok):
 checks.append({'name':name,'pass':bool(ok)})
 if not ok:raise AssertionError(name)
ready={'schema':'vc-r44-exact-visible-aim/1','session':1,'native_sequence':20,'native_tick':10,'tick_lag':1,'last_render_age_ms':25,'last_visible_lease_age_ms':20}
def scenario(kind):
 status='村民已出發採集'+('糧食' if kind==0 else '木材')+'。';stock={'id':9,'kind':kind,'owner':0,'cell':[4,5],'left':50}
 a={'kind':kind,'id':3,'raw_canvas_center_only':True,'stock_id':9,'cell':[4,5],'actual_stock_art_id':'stock:9','actual_stock_art_kind':'actual-r210-current-nonwood' if kind==0 else 'actual-tevy-current-woods','current_stock':{'native':stock,'displayed':stock},'readiness':ready,'point':[140,160],'at':[280,320],'session':1,'sequence':20,'tick':10,'priorRequest':3,'eventFloor':100,'worker_before':[{'id':3,'mode':'idle','amount':0}],'eligible_empty_ids':[3],'selected_ids':[3],'prior_status':'已選取 村民 #3'}
 req={'kind':'ui-routed-request','type':'tap','request_id':4,'session':1,'at':[280,320]}
 ack={'request_id':4,'session':1,'accepted':True,'selected':[3],'sequence':21,'tick':11,'native_status':status}
 ev={'kind':'ui-routed-request','type':'r46-native-contextual-feedback','requestId':4,'session':1,'feedback_kind':'food' if kind==0 else 'wood','material':kind,'tone':'success','proof':'exact-current-native-material','nativeEcho':status,**{k:False for k in ('actualTargetVerified','arrivalVerified','damageVerified','cargoVerified','depositVerified')}}
 dom={'request':'4','session':'1','visible':True,'tone':'success','proof':ev['proof'],'nativeText':status,'nativeEchoHidden':True,'nativeEchoMarker':True,'visibleCount':1,'icon':True,'material':str(kind),'title':'採集'+('糧食' if kind==0 else '木材'),'detail':'已下令 · 1 人採集','resourceStatusVisible':False}
 post={'trustedEvents':[{'target':'battlefield','type':'touch','trusted':True,'point':[140,160],'at':t,'event':e} for t,e in ((101,'down'),(102,'up'))],'requests':[req,ev],'feedbackTrace':[dom]}
 return a,req,ack,post
for kind in (0,1):
 a,r,k,p=scenario(kind);o=raw_order_gate(a,r,k,p)
 ck('exact material '+str(kind),o['pass']);ck('single exact compact badge '+str(kind),feedback_gate(o,p)['pass'])
 z=copy.deepcopy(p);z['feedbackTrace'][0]['nativeEchoHidden']=False;ck('duplicate native visible '+str(kind),not feedback_gate(o,z)['pass'])
 z=copy.deepcopy(p);z['feedbackTrace'][0]['resourceStatusVisible']=True;ck('duplicate shortcut visible '+str(kind),not feedback_gate(o,z)['pass'])
 z=copy.deepcopy(p);z['requests'].append(z['requests'][-1]);ck('duplicate actual source event '+str(kind),not feedback_gate(o,z)['pass'])
 z=copy.deepcopy(a);z['readiness']['last_render_age_ms']=999;ck('stale aim rejected '+str(kind),not raw_order_gate(z,r,k,p)['pass'])
 z=copy.deepcopy(k);z['native_status']='已落移動指令。';ck('wrong native status '+str(kind),not raw_order_gate(a,r,z,p)['pass'])
 z=copy.deepcopy(p);z['trustedEvents'][1]['trusted']=False;ck('synthetic pointer rejected '+str(kind),not raw_order_gate(a,r,k,z)['pass'])
 z=copy.deepcopy(p);z['requests'][-1]['actualTargetVerified']=True;ck('fake target claim rejected '+str(kind),not feedback_gate(o,z)['pass'])
 z=copy.deepcopy(p);z['feedbackTrace'][0]['nativeText']='木材不足';z['feedbackTrace'][0]['nativeEchoHidden']=False;ck('unique different warning preserved '+str(kind),feedback_gate(o,z)['pass'])
 z=copy.deepcopy(p);z['feedbackTrace'][0]['visibleCount']=2;ck('two active badges rejected '+str(kind),not feedback_gate(o,z)['pass'])
a,r,k,p=scenario(0);o=raw_order_gate(a,r,k,p);assert o['pass'];z=copy.deepcopy(r);z['direct_iron_r43']={'schema':'fake'};ck('iron repetition forbidden',not raw_order_gate(a,z,k,p)['pass'])
v={'basis':[[1,0,0],[0,1,0],[0,0,1]],'position':[0,0,0],'focus':[0,0,0],'logical_rect':[0,0,844,390],'orthographic_size':31,'keep_aspect':1}
n={'session':1,'sequence':21,'tick':11,'active':True,'paused':False,'input_allowed':True,'view':v}
e={'session':1,'sequence':21,'tick':11,'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','backend':'webgl2','missing':[],'raster':{'actualFramebuffer':[844,390]}}
q={'visible':True,'viewport':[844,390],'canvas':[0,0,844,390],'native':n,'displayed':n,'render':e,'lease':{**e,'presented':True,'visible':True},'feedbackNow':p['feedbackTrace'][0]}
f=feedback_gate(o,p);ck('exact live capture bracket fixture',capture_bracket(q,q,o,f)['pass'])
z=copy.deepcopy(q);z['feedbackNow']['visible']=False;ck('expired badge capture diagnostic only',not capture_bracket(q,z,o,f)['pass'])
shade='2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2'
ke={'id':0,'alive':True,'world':[0,0,0],'cell':[0,0],'yaw':0}
q['native']['keeps']=[ke];q['displayed']['keeps']=[ke]
q['render'].update({'terrainStatus':'PRIVATE_LIVE_CURRENT_PBR_TERRAIN','terrain':{'schema':'vc-r46-connected-groundcover/1','actualExistingLicensedMeadowPhotoSHA':shade,**{k:True for k in ('actualFourExistingPhotoReadsOnly','actualCoherentNativeHabitatRootAndCrownCarpets','actualUnchangedNativePaintAndCurrentGate','actualNoNewTextureDrawGeometryOrGameplay')},'visualAdmission':False},'tuftStatus':'PRIVATE_ACTUAL_CURRENT_TUFTS','tuft':{'sourceSha':shade,'software':True,'rosettes':3,'broadLeaves':9,'uprightBlades':6,'triangles':54,'actualNativeCurrentCellFitChecked':True,'visualAdmission':False},'living':50,'keepArt':[{'id':'keep:0','world':[0,0,0],'yaw':0,'actual_full_triangle_sat':True,'triangles':100,'actual_asset_sha':'fixture'}]})
ck('qualified groundcover exact live bracket fixture',landscape_bracket(q,q)['pass'])
z=copy.deepcopy(q);z['render']['tuft']['triangles']=63;ck('wrong software profile rejected',not landscape_bracket(q,z)['pass'])
z=copy.deepcopy(q);z['render']['living']=0;ck('no actual living instances rejected',not landscape_bracket(q,z)['pass'])
# parse all applicable runner JS literal expressions, no executed page
exprs=[]
for x in ast.walk(ast.parse(Path('smoke_four.py').read_text())):
 if isinstance(x,ast.Constant) and isinstance(x.value,str):
  t=x.value.strip()
  if ('ValleyCrownRenderStatus' in t or 'window.__vcR43Trusted=' in t or 'window.__vcR46Trace' in t) and t.startswith(('()=>','(id)=>','({','async ','history=>','id=>','(arg)=>','window.__vcR43Trusted=')):
   if 'EXPR' not in t:exprs.append(t.replace('READY_FN',READY_FN))
with tempfile.TemporaryDirectory() as td:
 for i,t in enumerate(exprs):
  f=Path(td)/f'{i}.mjs';f.write_text(t+';' if t.startswith('window.') else '('+t+');')
  z=subprocess.run(['node','--check',str(f)],capture_output=True,text=True)
  ck('JS syntax '+str(i),z.returncode==0 or print(z.stderr))
print(json.dumps({'count':len(checks),'passed':sum(x['pass'] for x in checks),'checks':checks,'detached_only':True},indent=2))
