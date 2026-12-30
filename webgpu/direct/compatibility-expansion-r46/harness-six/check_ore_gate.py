#!/usr/bin/env python3
"""Detached checks only: actual R44 capture + exact source + synthetic R46 receipt."""
from copy import deepcopy
from pathlib import Path
import json,re
from ore_gate import *
ROOT=Path('/tmp/vc-r46-six-preview');STAGE=Path('/tmp/r46-six-stage-vc-r46-six-preview.json')
contract=source_contract(ROOT,STAGE)
prior=Path('/tmp/vc-r44-six-smoke/receipt.json');old=json.loads(prior.read_bytes());assert digest(prior)==R44_RAW_SHA
fixture=json.loads(Path('/tmp/vc-r46-prep/six-resource-model/fixture-result.json').read_text());assert fixture['pass'] and fixture['passes']==7
a=deepcopy(old['preview_before']);r=renderer(a)
r['actualR46SixOreOutcrop']={'actualAdmittedStockIds':list(KEYS),'actualSourceRows':[],'fallbackStockStatuses':[],'actualAddedTriangles':2040,'actualDrawCallsNotMeasured':True}
r['actualR44SixResourceGround']['actualR46OreOutcropAdmittedIds']=list(KEYS);r['actualR42SixContact']['actualResourceGround']=r['actualR44SixResourceGround']
for id,n in KEYS.items():
    row=stock_row(a,id);f=deepcopy(next(x for x in fixture['actualOpeningFits'] if x['id']==id))
    # Strip detached reporting-only extras from runtime stockFit shape.
    for key in ('physicalSize','triangles'):f.pop(key,None)
    v=next(x for x in fixture['variants'] if x['maskCells']==n);count=len(v['plan'])
    proof={'profile':PROFILE,'sourceSha':SOURCE_SHA,'sourceBytes':SOURCE_BYTES,'sourceTriangles':2040,'sourceEmbeddedImages':IMAGES,'actualOriginalMapsRetained':True,'actualSourceMapKeys':sorted(MAPS),'sourceMetallicFactor':0,'existingPhotogrammetricGeometry':True,'sourceGeometryUnaltered':True,'newResourceEntities':0,'sourceCredit':{'creator':'Rico Cilliers / Poly Haven','asset':'Boulder 01','license':'CC0 1.0','notice':CREDITS},'oreTint':{'before':[1,1,1],'after':[.78,.87,.98]},'priorTriangles':2040,'sourceMaterialDrawGroups':1,'actualDrawCallsNotMeasured':True,'assembledWholeDonorClusters':count,'actualSourceTriangles':v['triangles'],'physicalSize':v['physicalSize'],'localBounds':v['localBounds'],'plan':v['plan'],'exactCurrentNativeMask':True,'exactNativeWorld':row['actualWorld'],'exactNativeYaw':row['actualYaw'],'maskCells':n,'addedTriangles':v['triangles']-2040}
    row.update(assetSha=SOURCE_SHA,triangles=v['triangles'],fullStaticBounds=False,fullRigidPieceBounds=True,fullPaddedTriangleSupport=False,stockFit=f,actualR46SixOreOutcrop=proof)
    r['actualR46SixOreOutcrop']['actualSourceRows'].append({'id':id,**proof,'fit':f})
# Synthetic candidate row only; don't use fixture as browser result.
valid=lambda d: True
assert complete_scope(a,contract),json.dumps(named_scope(a,contract),indent=2)
def reject(id,edit):
    q=deepcopy(a);edit(q);return not marker(q,id,contract)
checks={
'exact_private_stage_and_original_licensed_donor':contract['new_file_count']==7 and contract['source_sha256']==SOURCE_SHA and contract['source_metallic_factor']==0,
'actual_prior_R44_visible_large_and_small_ore':all(old_marker(old['preview_before'],id) and old_marker(old['preview_after'],id) for id in KEYS),
'actual_old_ore_not_new_candidate':not complete_scope(old['preview_before'],contract),
'synthesized_exact_both_candidate_markers':complete_scope(a,contract),
'synthesized_both_current_exact_camera_brackets':visual_bracket(a,a,contract,valid)['pass'],
'wrong_asset_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2').update(assetSha=OLD_SHA)),
'wrong_triangle_budget_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2').update(triangles=2040)),
'wrong_native_mask_rejected':reject('stock:3',lambda z:stock_row(z,'stock:3')['stockFit'].update(maskSignature='wrong')),
'wrong_native_session_rejected':reject('stock:3',lambda z:stock_row(z,'stock:3')['stockFit'].update(session=99)),
'wrong_native_kind_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2').update(key='stock:0')),
'wrong_native_pose_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2').update(actualWorld=[0,0,0])),
'wrong_placement_yaw_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2')['actualStockPlacement'].update(artLocalYaw=.5)),
'failed_fit_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2')['stockFit'].update(failedPieceCount=1)),
'false_enclosing_aabb_rejected':reject('stock:3',lambda z:stock_row(z,'stock:3').update(fullStaticBounds=True)),
'wrong_original_map_rejected':reject('stock:3',lambda z:stock_row(z,'stock:3')['actualR46SixOreOutcrop'].update(actualSourceMapKeys=['map','aoMap'])),
'wrong_plan_rejected':reject('stock:2',lambda z:stock_row(z,'stock:2')['actualR46SixOreOutcrop'].update(plan=PLAN[7])),
'wrong_native_fit_global_marker_rejected':reject('stock:2',lambda z:renderer(z)['actualR46SixOreOutcrop']['actualSourceRows'][0].update(actualSourceTriangles=1)),
'ground_admission_required_for_exact_source':reject('stock:3',lambda z:renderer(z)['actualR44SixResourceGround'].update(actualR46OreOutcropAdmittedIds=['stock:2'])),
'camera_change_breaks_bracket':not same_camera(a,{**a,'presentation':{**a['presentation'],'renderer':{**r,'actualCamera':{**r['actualCamera'],'orthographic_size':99}}}}),
'missing_final_R45_pin_cannot_select_R45':not baseline_candidate(None,None,a,a,contract,valid,'r45')['eligible'],
'untrusted_R45_sha_cannot_select_R45':not baseline_candidate(prior,'f'*64,a,a,contract,valid,'r45')['eligible'],
'R44_exact_fallback_matches_both_candidate_ids':baseline_compare(None,None,prior,a,a,contract,valid)['selected']['matched_native_stock_ids']==list(KEYS)
}
partial=deepcopy(a);stock_row(partial,'stock:3').pop('actualR46SixOreOutcrop')
bp=visual_bracket(partial,partial,contract,valid)
checks['one_candidate_never_counts_as_both']=not bp['pass'] and bp['actual_candidate_ids']==['stock:2']
checks['partial_baseline_labels_only_actual_matching_id']=baseline_compare(None,None,prior,partial,partial,contract,valid)['selected']['matched_native_stock_ids']==['stock:2']
out={'schema':'vc-r46-detached-ore-harness-gates/1','scope':'Actual source/stage and historical real R44 capture, actual historical source-fit fixture, synthesized R46 gate example only. Not a R46 browser/render result. R45 final receipt not yet supplied.','checks':checks,'passes':sum(checks.values()),'pass':all(checks.values())}
Path(__file__).with_name('check-ore-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));assert out['pass']
