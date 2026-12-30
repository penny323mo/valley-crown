#!/usr/bin/env python3
"""Detached gate checks; synthetic records are NOT browser evidence; actual archived R41 negative cases retained."""
from pathlib import Path
import ast,copy,json,hashlib,sys
from four_proof import order_gate,logistics_gate
home=Path(__file__).resolve().parent
tree=ast.parse((home/'smoke_bridge.py').read_text())
names={'trusted','valid_preview','on_screen','actual_static_rows','fixed_stock_ids','art_marker','named_scope','same_static','visual_bracket','interaction_proof'}
constants={'FIXED_STOCK_IDS','WOOD_SHA','WOOD_FIT_REV','WOOD_YAW'}
defs=[x for x in tree.body if (isinstance(x,ast.FunctionDef) and x.name in names) or (isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in x.targets))]
ns={};exec(compile(ast.Module(body=defs,type_ignores=[]),'<detached-six-proof>','exec'),ns)
checks={}
old=json.load(open('/tmp/vc-r41-six-smoke/receipt.json'));a=old['preview_before'];b=old['preview_after']
checks['archived_r41_actual_does_not_qualify_r42_new_wood']=not ns['visual_bracket'](a,b)['pass']
checks['archived_r41_actual_does_not_qualify_touch']=not ns['interaction_proof'](old['interaction_observation'])['exact_native_camera_ack']
# Model fixture combines the actual old scene camera with detached verified wood
# mask/placement evidence solely for unit testing. No screenshot, live claim or receipt replacement.
f=json.load(open('/tmp/vc-r42-prep/six-fit/fixture-result.json'))['rotatedWood'][0]
def add_wood(d):
    q=copy.deepcopy(d);h=q['presentation'];r=h['renderer'];row={'id':f['id'],'key':'stock:1','assetSha':f['sourceSha'],'triangles':f['triangles'],'fullStaticBounds':False,'fullRigidPieceBounds':False,'fullPaddedTriangleSupport':True,'actualWorld':f['nativeWorld'],'actualYaw':0,'actualStockPlacement':f['placement'],'centerOnScreen':True,'stockFit':f}
    r['rendered'].append(row);return q
aa,bb=add_wood(a),add_wood(b)
checks['fixture_matched_wood_brackets_pass']=ns['visual_bracket'](aa,bb)['pass']
checks['later_only_wood_rejected']=not ns['visual_bracket'](a,bb)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['actualCamera']['position'][0]+=1
checks['changed_camera_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['rendered'][-1]['stockFit']['maskSignature']+='x'
checks['changed_exact_native_mask_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['rendered'][-1]['actualStockPlacement']['nativeYawAbsent']=False
checks['explicit_native_yaw_override_rejected']=not ns['visual_bracket'](aa,bad)['pass']
# Artificial pointer trace with exact native projection is only a gate fixture.
q={'session':1,'sequence':21,'tick':24};t=[{'event':k,'pointerId':i,'predicate':'exact-current','enabled':True,'pending':False,'cameraMatches':True,'inputAllowed':True,'packetAgeMs':150,'native':q,'projection':q} for k,i in [('pointerdown',1),('pointerdown',2),('pointerup',2)]]
i={'sent':1,'accepted':1,'nativeDrawLease':False,'lastRequest':{**q,'projection':q,'type':'camera','id':1,'camera':{'position':[1],'focus':[2]},'packetAgeMs':150,'packetReceivedAt':1,'drawBeganAt':2,'drawCommittedAt':3},'lastReply':{'session':1,'request_id':1,'accepted':True,'sequence':22,'camera':{'position':[2],'focus':[3]}},'pointerTrace':t}
w={'presentation':{'interaction':i,'renderer':{'sequence':22}},'touches':[{'id':z,'trusted':True,'type':'touch'} for z in ('vc-r41-six-input-mode','vc-r39-six-render','vc-r39-six-render')]}
checks['touch_fixture_current_event_and_native_ack']=ns['interaction_proof'](w)['exact_native_camera_ack']
bad=copy.deepcopy(w);bad['presentation']['interaction']['pointerTrace'][-1]['packetAgeMs']=701
checks['stale_pointer_rejected']=not ns['interaction_proof'](bad)['exact_native_camera_ack']
bad=copy.deepcopy(w);bad['presentation']['interaction']['pointerTrace'][-1]['projection']={**q,'sequence':20}
checks['fixture_stale_projection_rejected']=not ns['interaction_proof'](bad)['exact_native_camera_ack']
bad=copy.deepcopy(w);bad['touches'][0]['trusted']=False
checks['untrusted_toggle_rejected']=not ns['interaction_proof'](bad)['exact_native_camera_ack']
raw=json.load(open('/tmp/vc-r41-four-smoke/receipt.json'));req=raw['resource_ack']['request'];ack=raw['resource_ack']['reply'];post=raw['resource_ack']['live'];before=raw['resource_before']['state'];worker=req['selected_ids'][0];kind=req['resource_kind'];stock=req['stock_id_intended'];cell=req['cell'];prior=raw['resource_before']['priorRequest']
checks['r41_material_ack_without_click_event_rejected']=not order_gate(before,post,req,ack,worker,kind,prior,2)['pass']
# Click-time gate fixture of the new shape; earlier poll target 2 differs from click target 3.
cand={'kind':kind,'stock_id':stock,'cell':cell,'session':req['session'],'sequence':req['sequence'],'tick':req['tick'],'displayed_sequence':req['sequence'],'selected_ids':[worker],'eligible_empty_ids':[worker]}
native={'session':req['session'],'sequence':req['sequence'],'tick':req['tick'],'seat':0,'stock':{'id':stock,'cell':cell,'kind':kind,'owner':0,'current':True,'left':100}}
workers=[{'id':worker,'mode':'gather','amount':0,'material':-1,'has_cargo':False}]
witness={'schema':'vc-r42-resource-click/1','event_id':1,'trusted':True,'button_stock':str(stock),'button_kind':str(kind),'displayed_candidate':cand,'fresh_candidate':cand,'local_intent_matched':True,'native_assignment_verified':False,'reason':'exact-current-local-intent','live':native,'shown':native,'camera':[[],[],[],31,1],'renderer':{'session':req['session'],'sequence':req['sequence'],'tick':req['tick'],'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','stock_art':{'id':'stock:'+str(stock),'kind':'actual-r210-current-nonwood'}},'shown_workers':workers,'live_workers':workers}
req=copy.deepcopy(req);req['click_event_r42']=witness;post=copy.deepcopy(post);rr=next(x for x in post['requests'] if x.get('type')=='r40-native-resource-order-receipt');rr['click_event_r42']={'schema':'vc-r42-resource-click/1','event_id':1,'request_id':req['request_id'],'session':req['session'],'sequence':req['sequence'],'tick':req['tick'],'stock_id':stock,'local_intent_matched':True,'material_ack_only':True}
checks['click_target_independent_of_earlier_poll']=order_gate(before,post,req,ack,worker,kind,prior,2)['pass']
bad=copy.deepcopy(req);bad['click_event_r42']['button_stock']='2'
checks['wrong_click_dataset_rejected']=not order_gate(before,post,bad,ack,worker,kind,prior,2)['pass']
bad=copy.deepcopy(req);bad['click_event_r42']['live_workers'][0]['has_cargo']=True
checks['nonempty_worker_rejected']=not order_gate(before,post,bad,ack,worker,kind,prior,2)['pass']
checks['material_ack_without_logistics_does_not_prove_assignment']=not logistics_gate(post,ack,worker,kind,stock,cell)['exact_selected_stock_observed']
n=post['native'];n['tick']=ack['tick']+2;a=next(x for x in n['actors'] if x['id']==worker);a.update(amount=8,material=2,has_cargo=True)
n['logistics']={'schema':'vc-r272-current-own-iron-logistics/1','session':ack['session'],'tick':n['tick'],'workers':[{'worker':worker,'stock':stock,'stock_cell':cell,'cargo':8,'material':2,'phase':'deliver'}],'events':[]}
checks['fixture_exact_native_loaded_source']=logistics_gate(post,ack,worker,kind,stock,cell)['native_loaded_iron_from_exact_stock']
checks['cargo_no_deposit_event_not_deposited']=not logistics_gate(post,ack,worker,kind,stock,cell)['native_exact_deposit_event']
n['logistics']['events']=[{'session':ack['session'],'tick':n['tick'],'worker':worker,'kind':kind,'stock':stock,'stock_cell':cell,'crop_origin':-1,'amount':8}]
checks['fixture_native_deposit_event']=logistics_gate(post,ack,worker,kind,stock,cell)['native_exact_deposit_event']
n['logistics']['events'][0]['worker']=worker+1
checks['other_worker_event_rejected']=not logistics_gate(post,ack,worker,kind,stock,cell)['native_exact_deposit_event']
out={'scope':'detached positive/negative gate fixtures only, plus R41 archived actual negative; no new browser or screenshot','checks':checks,'pass_count':sum(checks.values()),'pass':all(checks.values())}
(home/'check-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if out['pass'] else 1)
