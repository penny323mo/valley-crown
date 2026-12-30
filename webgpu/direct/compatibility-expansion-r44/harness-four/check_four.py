#!/usr/bin/env python3
"""Detached R43 direct body/worker switch proof fixtures. No R43 browser evidence."""
import copy,json,sys
from pathlib import Path
from four_proof import direct_gate,switch_gate,logistics_gate,cargo_gate
p=Path(__file__).resolve().parent
old=json.load(open('/tmp/vc-r42-four-smoke/receipt.json'));r0=old['resource_order_gate'];before=old['resource_before']['state'];post=old['resource_ack']['live'];actor=r0['request']['selected_ids'][0];stock=r0['stock_id'];cell=r0['stock_cell'];ack=r0['ack'];prior=r0['request']['request_id']-1
check={}
aim={'stock_id':stock,'cell':cell,'session':ack['session'],'point':[400,200]}
check['archived_r42_shortcut_does_not_qualify_direct']=not direct_gate(before,post,r0['request'],ack,actor,2,prior,aim)['pass']
# Pure fixture, not actual R43 request/event.
w={'schema':'vc-r43-direct-native-iron/1','session':ack['session'],'sequence':ack['sequence']-1,'tick':ack['tick'],'displayed_sequence':ack['sequence']-1,'shown_tick':ack['tick'],'trusted_pointer_edges':True,'stock_id':stock,'cell':cell,'selected_ids':[actor],'eligible_empty_ids':[actor],'worker_before':[{'id':actor,'amount':0}],'raw_at':[100,100],'raw_cell':[cell[0]+3,cell[1]],'dispatch_at':[110,110],'coordinate_corrected':True,'camera':[[],[],[],31,1],'native_world_tap_only':True,'target_verified':False,'assignment_verified':False,'arrival_verified':False,'deposit_verified':False}
ray={'schema':'vc-r43-actual-iron-ray/1','session':w['session'],'sequence':w['displayed_sequence'],'tick':w['shown_tick'],'stock_id':stock,'stock_cell':cell,'opaque_geometry':True,'actual_stock_art_id':'stock:'+str(stock),'point':w['raw_at'],'hit_world':[1,1,1],'distance':20,'face_index':5,'native_ground_cell':w['raw_cell'],'native_center_lattice_distance':3}
w['down_ray']=copy.deepcopy(ray);w['up_ray']=copy.deepcopy(ray)
src={'id':stock,'cell':cell,'kind':2,'owner':0,'current':True,'left':100};worker={'id':actor,'kind':'worker','seat':0,'current':True,'has_cargo':False,'amount':0}
w['live_stock']=copy.deepcopy(src);w['shown_stock']=copy.deepcopy(src);w['live_workers']=[copy.deepcopy(worker)];w['shown_workers']=[copy.deepcopy(worker)]
req={'type':'tap','request_id':ack['request_id'],'session':ack['session'],'at':w['dispatch_at'],'direct_iron_r43':w}
p1=copy.deepcopy(post);p1['trustedEvents']=[{'event':k,'target':'battlefield','trusted':True,'type':'touch','point':aim['point'],'at':50+i*80} for i,k in enumerate(('down','up'))]
def gate(r=req,ap=ack,q=p1):return direct_gate(before,q,r,ap,actor,2,prior,aim)
check['fixture_exact_direct_corrected_body_and_native_material_ack']=gate()['pass'] and gate()['coordinate_correction_observed']
bad=copy.deepcopy(req);bad['direct_iron_r43']['up_ray']['stock_id']=stock+1
check['other_stock_ray_rejected']=not gate(bad)['pass']
bad=copy.deepcopy(req);bad['direct_iron_r43']['down_ray']['opaque_geometry']=False
check['nonopaque_body_rejected']=not gate(bad)['pass']
bad=copy.deepcopy(req);bad['direct_iron_r43']['coordinate_corrected']=False
check['raw_far_cell_requires_correction']=not gate(bad)['pass']
bad=copy.deepcopy(req);w2=bad['direct_iron_r43'];w2['raw_cell']=cell.copy();w2['dispatch_at']=w2['raw_at'];w2['coordinate_corrected']=False
for key in ('down_ray','up_ray'):w2[key]['native_ground_cell']=cell.copy();w2[key]['native_center_lattice_distance']=0
bad['at']=w2['raw_at']
check['fixture_existing_native_range_preserves_raw_touch']=gate(bad)['pass'] and gate(bad)['raw_body_in_native_range']
bad=copy.deepcopy(req);bad['direct_iron_r43']['live_stock']['owner']=1
check['foreign_stock_rejected']=not gate(bad)['pass']
bad=copy.deepcopy(req);bad['direct_iron_r43']['live_workers'][0]['amount']=8
check['carrying_worker_rejected']=not gate(bad)['pass']
bad=copy.deepcopy(p1);bad['trustedEvents'][-1]['trusted']=False
check['untrusted_pointer_rejected']=not gate(q=bad)['pass']
bad=copy.deepcopy(ack);bad['native_status']='已選主城。'
check['different_native_ack_rejected']=not gate(ap=bad)['pass']
# switch uses actual pointer dataset target rather than earlier UI aim.
sreq={'type':'r43-native-worker-switch','request_id':5,'session':1,'sequence':40,'tick':8,'displayed_sequence':39,'actor':9,'group_before':[actor],'a':[100,100],'b':[140,140],'native_box_only':True,'assignment_issued':False}
sack={'request_id':5,'session':1,'sequence':41,'tick':8,'selected':[9],'accepted':True,'native_status':'已選 1 個單位。'}
spost={'requests':[{'type':'r43-native-worker-switch-receipt','request_id':5,'session':1,'actor':9,'group_before':[actor],'selected_ids':[9],'native_status':'已選 1 個單位。','accepted':True,'selection_confirmed':True,'native_box_only':True,'assignment_issued':False}],'trustedEvents':[{'event':k,'target':'worker-switch','trusted':True,'type':'touch','actor':'9','at':50+i*50} for i,k in enumerate(('down','up'))]}
check['fixture_switch_selection_only_actual_pointer_and_ack']=switch_gate(before,spost,sreq,sack,actor,8,4)['pass']
bad=copy.deepcopy(sreq);bad['assignment_issued']=True
check['switch_nonselection_action_rejected']=not switch_gate(before,spost,bad,sack,actor,8,4)['pass']
bad=copy.deepcopy(spost);bad['trustedEvents'][0]['actor']='8'
check['switch_actual_pointer_actor_mismatch_rejected']=not switch_gate(before,bad,sreq,sack,actor,8,4)['pass']
samples=json.load(open('/tmp/vc-r42-four-smoke/cargo-observations.json'));loaded=next(q for q in samples if logistics_gate(q,ack,actor,2,stock,cell)['native_loaded_iron_from_exact_stock'])
check['archived_r42_exact_native_loaded_but_not_deposit']=logistics_gate(loaded,ack,actor,2,stock,cell)['native_loaded_iron_from_exact_stock'] and not logistics_gate(loaded,ack,actor,2,stock,cell)['native_exact_deposit_event']
out={'scope':'detached gate checks only; synthetic R43 fixtures and exact archived R42 negative/nondeposit; no R43 browser','checks':check,'pass_count':sum(check.values()),'pass':all(check.values())}
(p/'check-four-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if out['pass'] else 1)
