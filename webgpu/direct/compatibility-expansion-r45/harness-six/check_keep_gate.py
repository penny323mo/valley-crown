#!/usr/bin/env python3
"""Detached gate-only checks. Old genuine opening receipt and historical detached
GLB fit fixture provide examples, but the synthesized R45 row is NOT browser evidence."""
from copy import deepcopy
import json
from pathlib import Path
from keep_gate import *
p=Path('/tmp/vc-r45-six-preview')
s=Path('/tmp/r45-six-stage-vc-r45-six-preview.json')
contract=source_contract(p,s)
old=json.loads(Path('/tmp/vc-r43-six-smoke/receipt.json').read_text())
prior=old['preview_before']
f=json.loads(Path('/tmp/vc-r45-prep/six-keep-art/fixture-result.json').read_text())
a=deepcopy(prior);row=keep_row(a);r=renderer(a);fit=deepcopy(f['actualNativeOpeningFits'][0]);fit.pop('id')
q={'fit':fit,'profile':PROFILE,'sourceSha':COMPOUND_SHA,'sourceBytes':COMPOUND_BYTES,'sourceTriangles':8570,'sourcePrimitives':23,'sourceEmbeddedImages':22,'sourceMaterialRows':f['sourceMaterialRows'],'physicalSize':f['physicalSize'],'uniformScale':1.6,'selectableEntitiesAdded':0,'priorTevyTriangles':15600,'triangleDelta':-7030,'priorSourceDrawBudget':6,'candidateSourcePrimitiveDrawBudget':23,'actualExistingStoneBannerTint':{'nativeTeamColor':'#71a8bb'},'originalAssetAuthorship':{'creator':'Vinish.Dev','license':'CC BY 4.0','credits':CREDITS}}
for k in ('actualOriginalMapsRetained','actualOriginalNormalsRetained','actualSourceTrianglesUnchanged','authoredKeepGatehouseCurtainAndTwoRoofedTowers','actualDrawCallsNotMeasured'):q[k]=True
row.update(assetSha=COMPOUND_SHA,triangles=8570,fullPaddedTriangleSupport=True,fullStaticBounds=False,actualR45SixKeepCourt=q)
r['actualR45SixKeepCourt']={'actualAdmittedKeepIds':['keep:0'],'actualSourceRows':[{'id':'keep:0',**q}], 'fallbackKeepStatuses':[]}
def change(mutator):
    z=deepcopy(a);mutator(z);return not bool(marker(z,contract))
valid=lambda d: True # fixture, not native browser predicate
r44_path=Path('/tmp/vc-r44-six-smoke/receipt.json');r44=json.loads(r44_path.read_bytes());r44_sha='280c650de6db674e4df11b54d3c92b4258baa6a618f2762904f37c88f05105ea'
assert digest(r44_path)==r44_sha
checks={
'exact_private_stage':contract['new_file_count']==7,
'exact_document_primitives':len(contract['source_material_rows'])==23,
'old_real_r43_keep_not_new_model':old_keep(prior) and not marker(prior,contract),
'synthetic_current_compound_admitted':bool(marker(a,contract)),
'geometry_not_source_aabb_fit':change(lambda z:keep_row(z).update(fullStaticBounds=True)),
'wrong_source_sha_rejected':change(lambda z:keep_row(z).update(assetSha=TEVY_SHA)),
'old_triangles_rejected':change(lambda z:keep_row(z).update(triangles=15600)),
'wrong_fit_mask_rejected':change(lambda z:keep_row(z)['actualR45SixKeepCourt']['fit'].update(maskCells=61)),
'wrong_fit_pose_rejected':change(lambda z:keep_row(z)['actualR45SixKeepCourt']['fit'].update(nativeYaw=0)),
'failed_fit_rejected':change(lambda z:keep_row(z)['actualR45SixKeepCourt']['fit'].update(triangleFallbackFailed=1)),
'noncurrent_native_mask_rejected':change(lambda z:keep_row(z)['actualR45SixKeepCourt']['fit'].update(currentNativeMask=False)),
'wrong_material_map_rejected':change(lambda z:keep_row(z)['actualR45SixKeepCourt']['sourceMaterialRows'][0].update(normalMap=True)),
'missing_global_marker_rejected':change(lambda z:renderer(z).pop('actualR45SixKeepCourt')),
'global_row_mismatch_rejected':change(lambda z:renderer(z)['actualR45SixKeepCourt']['actualSourceRows'][0].update(sourceTriangles=1)),
'candidate_exact_bracket':visual_bracket(a,a,contract,valid)['pass'],
'fallback_not_candidate_bracket':visual_bracket(prior,prior,contract,valid)['partial'] and not visual_bracket(prior,prior,contract,valid)['pass'],
'camera_shift_breaks_bracket':not same_pose_camera(a,{**a,'presentation':{**a['presentation'],'renderer':{**r,'actualCamera':{**r['actualCamera'],'orthographic_size':999}}}}),
'missing_baseline_pin_no_comparison':not baseline_compare(Path('/tmp/ignored'),None,a,a,contract,valid)['eligible'],
'actual_R44_png_and_bracket_match_synthetic_future_candidate':baseline_compare(r44_path,r44_sha,a,a,contract,valid)['eligible'],
'wrong_baseline_pin_no_comparison':not baseline_compare(Path('/tmp/vc-r43-six-smoke/receipt.json'),'bad',a,a,contract,valid)['eligible']
}
out={'schema':'vc-r45-detached-keep-gates/1','scope':'Real exact source+stage/old R43 and completed R44 capture/CPU historical 6P fit inputs; positive candidate synthesized for gate check. No browser or real R45 admission.','checks':checks,'passes':sum(checks.values()),'pass':all(checks.values())}
Path('/tmp/vc-r45-prep/harness-six/check-keep-result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2));assert out['pass']
