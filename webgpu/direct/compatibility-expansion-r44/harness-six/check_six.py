#!/usr/bin/env python3
"""Detached R44 predicates. Real historical R43 baseline and synthetic R44 fields only."""
import ast,copy,hashlib,json,struct,sys
from pathlib import Path
home=Path(__file__).resolve().parent
tree=ast.parse((home/'smoke_bridge.py').read_text())
names={'trusted','valid_preview','on_screen','actual_static_rows','fixed_stock_ids','art_marker','keep_source_contract','resource_marker','stock_same','named_scope','complete_scope','same_static','visual_bracket','baseline_compare','camera_key','exact_timing','interaction_proof'}
constants={'FIXED_STOCK_IDS','WOOD_SHA','WOOD_FIT_REV','WOOD_YAW','KEEP_SHA','KEEP_FINISH_PROFILE','RESOURCE_PROFILE','RESOURCE_SHA','BASELINE_RECEIPT_SHA','BASELINE_PNG_SHA'}
defs=[x for x in tree.body if (isinstance(x,ast.FunctionDef) and x.name in names) or (isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in x.targets))]
ns={'json':json,'hashlib':hashlib,'struct':struct};exec(compile(ast.Module(body=defs,type_ignores=[]),'<detached-six-proof>','exec'),ns)
checks={}
p=Path('/tmp/vc-r43-six-smoke/receipt.json');old=json.loads(p.read_text());a=old['preview_before'];b=old['preview_after']
asset=Path('/tmp/vc-r44-six-preview/assets/tevy/castle-keep-lod1.glb')
source=ns['keep_source_contract'](asset)
checks['pinned_source_exact_four_maps_and_color_no_ao_texture']=len(source['sourceMeshContract'])==3 and all(v['sourceOcclusionTexture'] is False and v['sourceColorAttribute']>0 for v in source['sourceMeshContract'].values())
checks['actual_r43_original_partial_corrected_keep_source_qualified']=old['visual_pass'] is False and old['actual_visual_bracket']['partial'] and ns['art_marker'](a) and ns['art_marker'](b)
checks['actual_r43_no_r44_resource_pigment']=not ns['visual_bracket'](a,b)['pass'] and not ns['resource_marker'](a)
q=json.load(open('/tmp/vc-r44-prep/six-art/fixture-result.json'))['ground']
def add_ground(d):
    o=copy.deepcopy(d);r=o['presentation']['renderer'];r['actualR44SixResourceGround']=copy.deepcopy(q);r['actualR42SixContact']['actualResourceGround']=copy.deepcopy(q);return o
aa,bb=add_ground(a),add_ground(b)
checks['detached_all_three_resource_types_both_brackets']=ns['visual_bracket'](aa,bb)['pass'] and set(ns['visual_bracket'](aa,bb)['same_visible_resource_types'])==set(ns['RESOURCE_SHA'])
checks['actual_r43_partial_png_exact_comparable_detached_r44']=ns['baseline_compare'](p,aa,bb)['eligible']
checks['new_resource_after_capture_only_rejected']=not ns['visual_bracket'](a,bb)['pass']
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];r['actualR43SixKeepFinish']['materialGrades'][0]['retainedMaps'].append('aoMap')
checks['invented_ao_texture_rejected']=not ns['art_marker'](bad)
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];r['actualR43SixKeepFinish']['materialGrades'][0]['retainedMaps']=['map']
checks['lost_pbr_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];r['actualR43SixKeepFinish']['sourceAoRetainedMultiplicative']=False
checks['lost_ao_color_rejected']=not ns['art_marker'](bad)
def modify(o,k,v):
    bad=copy.deepcopy(o);r=bad['presentation']['renderer'];r['actualR44SixResourceGround'][k]=v;r['actualR42SixContact']['actualResourceGround'][k]=copy.deepcopy(v);return bad
checks['wrong_current_guard_rejected']=not ns['resource_marker'](modify(bb,'onlyCurrentKnownMeadow',False))
checks['added_triangles_rejected']=not ns['resource_marker'](modify(bb,'addedTriangles',1))
checks['bad_total_vertex_count_rejected']=not ns['resource_marker'](modify(bb,'actualDressedVertices',q['actualDressedVertices']+1))
checks['fake_admitted_stock_rejected']=not ns['resource_marker'](modify(bb,'actualAdmittedStockIds',q['actualAdmittedStockIds']+['stock:999']))
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];row=next(x for x in r['rendered'] if x['id']=='stock:2');row['assetSha']='0'*64
checks['wrong_stock_source_rejected']=not ns['resource_marker'](bad)
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];r['actualCamera']['position'][0]+=1
checks['same_camera_required']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);r=bad['presentation']['renderer'];row=next(x for x in r['rendered'] if x['id']=='stock:2');row['stockFit']['maskSignature']='fake'
row=next(x for x in r['rendered'] if x['id']=='stock:3');row['stockFit']['maskSignature']='fake'
checks['matching_visible_iron_masks_required']=not ns['visual_bracket'](aa,bad)['pass']
# Actual R43 acceptance is genuine but cannot prove new R44 source frame witness.
w=old['interaction_observation']
checks['r43_actual_ack_only_not_r44_frame_timing']=ns['interaction_proof'](w)['exact_native_camera_ack'] and not ns['interaction_proof'](w)['exact_visible_frame_timing']
old42=json.loads(Path('/tmp/vc-r42-six-smoke/receipt.json').read_text())
checks['actual_r42_expiry_still_rejected']=not ns['interaction_proof'](old42['interaction_observation'])['exact_native_camera_ack']
# Synthesize only a timing receipt from known genuine R43 surrounding data.
z=copy.deepcopy(w);j=z['presentation']['interaction'];req=j['lastRequest'];ack=j['lastReply'];r=z['presentation']['renderer'];up=max((x for x in j['pointerTrace'] if x['event']=='pointerup'),key=lambda x:x['at']);released=up['at'];sent=req['sentAt'];acked=sent+1;committed=acked+900;observed=committed+2;event=up['eventTimestampMs']
t={'request_id':req['id'],'session':req['session'],'epoch':req['epoch'],'releasedAt':released,'sentAt':sent,'source':req['projection'],'sourceCameraKey':json.dumps(ns['camera_key'](req['camera'])),
   'releaseEvent':{'eventTimestampMs':event,'eventDispatchLagMs':released-event},'status':'matching-visible-render-committed','ack':{'at':acked,'request_id':ack['request_id'],'sequence':ack['sequence'],'tick':ack['tick'],'cameraKey':json.dumps(ns['camera_key'](ack['camera']))},
   'frame':{'session':r['session'],'sequence':r['sequence'],'tick':r['tick'],'drawCommittedAt':committed,'observedAt':observed,'releaseToFrameCommitMs':committed-released,'releaseToObservationMs':observed-released,'eventReleaseToFrameCommitMs':committed-event,'ackToFrameCommitMs':committed-acked},'endedAt':observed}
j['cameraTiming']=[t]
checks['fixture_exact_native_visible_commit_timing']=ns['interaction_proof'](z)['exact_visible_frame_timing']
checks['no_in_gesture_screenshot_claim_from_timing']=not ns['interaction_proof'](z)['cue_dom_observed_during_motion']
for name,edit in [
 ('wrong_ack_id',lambda v:v['ack'].update(request_id=0)),
 ('wrong_camera',lambda v:v['ack'].update(cameraKey='[]')),
 ('old_frame_sequence',lambda v:v['frame'].update(sequence=ack['sequence']-1)),
 ('false_duration',lambda v:v['frame'].update(releaseToFrameCommitMs=1)),
 ('before_ack_commit',lambda v:v['frame'].update(drawCommittedAt=acked-1)),
 ('wrong_release',lambda v:v.update(releasedAt=released-1)),
 ('ack_only_status',lambda v:v.update(status='awaiting-exact-frame')),
]:
 bad=copy.deepcopy(z);edit(bad['presentation']['interaction']['cameraTiming'][0]);checks[name+'_rejected']=not ns['interaction_proof'](bad)['exact_visible_frame_timing']
bad=copy.deepcopy(z);bad['elements']['canvas']['visibility']='hidden'
checks['hidden_current_frame_rejected']=not ns['interaction_proof'](bad)['exact_visible_frame_timing']
out={'scope':'detached only: exact R43 genuine source/partial screenshot/receipts; R44 marker and timing fixture only; no R44 browser or screenshot','source_contract':source,'checks':checks,'pass_count':sum(checks.values()),'pass':all(checks.values())}
(home/'check-six-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if out['pass'] else 1)
