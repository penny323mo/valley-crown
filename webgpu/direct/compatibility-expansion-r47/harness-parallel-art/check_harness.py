"""Detached synthetic readback examples only. No real R46/R47 parallel capture
or browser loaded. New route exact stage verified, old radial receipt rejected."""
from copy import deepcopy
from pathlib import Path
import json
from scope_gate import *
stage=exact_stage(Path('/tmp/vc-r47-parallel-private'),Path('/tmp/vc-r47-parallel-private/parallel-art-stage-receipt-r47.json'))
h={'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'pack':EXACT_PACK_SHA,'active':True,'nativeAttached':True,'acceptedPackets':5,'authority':{'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'saveMode':MODE,'actualMapCount':6,'exactFogBytes':113569,'currentOnlyEntities':True,'unknownGeometry':False,'sourceArtNotInvented':True,'knownCells':120,'currentCells':110,'nativeCurrentRoadCells':8,'nativeKnownHighlandCells':4,'nativeCurrentHighlandCells':2},'nativeRows':{'actors':27,'keeps':3,'stocks':30},'exactMasks':33,'session':1,'sequence':80,'tick':20,'previewOpen':True}
cam={'logical_rect':[0,0,844,390],'orthographic_size':31,'position':[0,0,0],'basis':[[1,0,0],[0,1,0],[0,0,1]],'keep_aspect':1}
r={'actualFrame':True,'backend':'webgl2','actualMapCount':6,'actualNativeGeometry':GEOMETRY,'actualNativeModel':MODEL,'unknownGeometry':False,'nativeMutation':False,'nativeDrawLease':False,'readOnly':True,'playable':False,'session':1,'sequence':80,'tick':20,'actualKnownCells':120,'actualCurrentCells':110,'actualTerrainTriangles':720,'actualNativeCurrentRoadCells':8,'actualNativeKnownBlockedHighlandCells':4,'actualNativeCurrentBlockedHighlandCells':2,'actualCamera':cam,'rendered':[{'id':'keep:0','assetSha':'a','actualWorld':[1,0,1],'actualYaw':0,'centerOnScreen':True,'fullRigidPieceBounds':True}],'diagnostics':{'assetPool':{'active':0,'queued':0}},'actualR41SixArt':{'ground':{'actualR46ParallelGround':{'knownBlockedHighlandVertices':28,'currentBlockedHighlandVertices':14,'currentReservedRoadVertices':56,'nativeHeightInvented':False,'addedGeometry':0,'addedDrawCalls':0,'addedSamplers':0}}}}
h['renderer']=r
d={'presentation':h,'native':{'schema':'vc-r46-parallel-fronts-six-readback/1','title':False,'active':True,'transition':False,'model_bound':True,'seats':6,'keep_nodes':6,'fog_size':113569,'save_mode':MODE,'tick':20,'mount':{x:True for x in ['entry','controller','rebuild','bound_controller','view_scope','pause_mount','no_legacy_save_button']}},'touches':[{'id':'canvas','trusted':True,'type':'touch'},{'id':'vc-r46-parallel-preview','trusted':True,'type':'touch'}],'elements':{'canvas':{'connected':True,'hidden':False,'visibility':'visible','width':844,'height':390}}}
layout=json.loads(Path('/tmp/vc-r47-prep/parallel-art/fixture-result.json').read_text())
of=json.loads(Path('/tmp/vc-r46-prep/six-resource-model/fixture-result.json').read_text())
hf=json.loads(Path('/tmp/vc-r47-prep/six-unit-art/fixture-result.json').read_text())
def world(p):q,z=p;return [.85*(q+z*.5),0,.85*math.sqrt(3)/2*z]
r['actualR47ParallelArt']={'nativeProfile':PROFILE,'nativeGeometry':GEOMETRY,'nativeModel':MODEL,'nativeSaveMode':MODE,'exactCurrentOnly':True,'nativeMutation':False,'oreAdmittedIds':['stock:2','stock:3'],'helmAdmittedActorIds':['actor:8']}
r['actualR46SixOreOutcrop']={'actualAdmittedStockIds':['stock:2','stock:3'],'actualSourceRows':[],'fallbackStockStatuses':[],'actualAddedTriangles':2040,'actualDrawCallsNotMeasured':True}
r['actualR44SixResourceGround']={'actualR46OreOutcropAdmittedIds':['stock:2','stock:3'],'actualAdmittedStockIds':['stock:2','stock:3'],'onlyNativeCurrentStockMaskAndOneCellFeather':True,'otherNativeOccupancyExcluded':True,'addedTriangles':0,'addedDrawCalls':0,'addedSamplers':0}
r['actualR42SixContact']={'actualResourceGround':r['actualR44SixResourceGround']}
for id in ('stock:2','stock:3'):
 v=next(x for x in layout['oreFits'] if x['id']==id);n=v['maskCells'];f=deepcopy(next(x for x in of['actualOpeningFits'] if x['id']==id));p=next(x for x in of['variants'] if x['maskCells']==n);w=world(v['cell']);f.update(revision=FIT_REV,maskSignature=physical_mask(w,n),pose={'world':w,'yaw':0})
 f.pop('physicalSize');f.pop('triangles')
 q={'profile':ORE_PROFILE,'sourceSha':ORE_SHA,'sourceBytes':250652,'sourceTriangles':2040,'sourceEmbeddedImages':ORE_IMAGES,'actualOriginalMapsRetained':True,'actualSourceMapKeys':sorted(MAPS),'sourceMetallicFactor':0,'existingPhotogrammetricGeometry':True,'sourceGeometryUnaltered':True,'newResourceEntities':0,'sourceCredit':{'creator':'Rico Cilliers / Poly Haven','asset':'Boulder 01','license':'CC0 1.0','notice':ORE_CREDITS},'oreTint':{'before':[1,1,1],'after':[.78,.87,.98]},'priorTriangles':2040,'sourceMaterialDrawGroups':1,'actualDrawCallsNotMeasured':True,'assembledWholeDonorClusters':len(PLANS[n]),'actualSourceTriangles':p['triangles'],'physicalSize':p['physicalSize'],'localBounds':p['localBounds'],'plan':p['plan'],'exactCurrentNativeMask':True,'exactNativeWorld':w,'exactNativeYaw':0,'maskCells':n,'addedTriangles':p['triangles']-2040}
 x={'id':id,'key':'stock:2','assetSha':ORE_SHA,'triangles':p['triangles'],'actualWorld':w,'actualYaw':0,'centerOnScreen':True,'fullStaticBounds':False,'fullRigidPieceBounds':True,'fullPaddedTriangleSupport':False,'actualStockPlacement':f['placement'],'stockFit':f,'actualR46SixOreOutcrop':q}
 r['rendered'].append(x);r['actualR46SixOreOutcrop']['actualSourceRows'].append({'id':id,**q,'fit':f})
id='actor:8';q=deepcopy(hf['fit']);v=next(x for x in layout['syntheticActorSamples'] if x['id']==8);w=world(v['cell']);mat=v['actualHeadMatrix']
q.update(donorBytes=1255176,sourceComponentTriangles=[1120,432,288],sourceVertexCount=hf['sourceVertexCount'],sourceAtlasConstantUV=[.5078125,.2578125],sourceMapKeys=sorted(MAPS),sourceOriginalMaterialName='Mobile single PBR atlas',sourceDrawMeshCount=1,actualOriginalMapsRetained=True,sourceUVAndNormalsRetained=True,sourceOnlyHelmetNoDonorBodyOrAnimation=True,sourceCredit={'creator':'Vinish.Dev','asset':'Man-at-Arms','license':'CC BY 4.0','notice':HELM_CREDITS},nativeActorId=8,nativeActorKind='spear',nativeTeam=0,nativeFaction='wardens',nativeWorld=w,nativeYaw=0,nativeClip='idle',nativePhase=0,nativePlaying=True,nativeSpeed=1,actualAppliedMixerTime=0,actualActionTime=0,clipEndpointWrapped=False,exactNativeClipAndPhase=True,actualHeadWorldMatrix=mat,actualHelmWorldMatrix=mat,actualHeadAttachment=True)
r['rendered'].append({'id':id,'key':'actor:spear:0','assetSha':BODY_SHA,'triangles':10069,'actualWorld':w,'actualYaw':0,'centerOnScreen':True,'actualNativePose':True,'actualR47SixStoneSpearHelm':q})
r['actualR47SixStoneSpearHelm']={'actualAdmittedActorIds':[id],'actualSourceRows':[{'id':id,**q}],'fallbackActorStatuses':[],'actualAddedTriangles':1524,'actualDrawCallsNotMeasured':True}
assert complete_scope(d),json.dumps(art_scope(d),indent=2)
def mutate(f):x=deepcopy(d);f(x);return x
def drop(id,x):row(x,id).pop('actualR46SixOreOutcrop' if id.startswith('stock:') else 'actualR47SixStoneSpearHelm')
def rejects(fn):
 try:fn();return False
 except Exception:return True
# Synthetic old parallel art row shapes only; never saved as actual receipt.
o=deepcopy(d)
for id in ('stock:2','stock:3'):
 x=row(o,id);f=x['stockFit'];x.update(assetSha=OLD_ORE_SHA,triangles=2040);x.pop('actualR46SixOreOutcrop');f.update(sourceSha=OLD_ORE_SHA,revision=OLD_REV,pieceCount=3,pieceChecks=3,vertexCount=2520)
x=row(o,'actor:8');x.pop('actualR47SixStoneSpearHelm');x['triangles']=8545
base={'receiptSha':'synthetic-not-actual','pngSha':'synthetic-not-actual','png':'not-created','originalVisualPass':False,'camera':cam,'ore':{id:old_ore(o,id) for id in ('stock:2','stock:3')},'helm':{'actor:8':old_helm(o,'actor:8')}}
p=bracket(d,d,EXACT_PACK_SHA)
checks={'exact_actual_stage_pins':stage['art_additions']==11,'exact_current_frame_and_full_three_art_classes':frame_gate(d,EXACT_PACK_SHA) and complete_scope(d),
 'exact_full_capture_bracket':p['pass'] and p['exact_same_snapshot'],
 'wrong_native_model_rejected':not frame_gate(mutate(lambda z:rr(z)['actualR47ParallelArt'].update(nativeModel='old')),EXACT_PACK_SHA),
 'wrong_native_pack_rejected':not frame_gate(mutate(lambda z:z['presentation'].update(pack='0'*64)),EXACT_PACK_SHA),
 'wrong_native_mask_rejected':not new_ore(mutate(lambda z:row(z,'stock:2')['stockFit'].update(maskSignature='wrong')),'stock:2'),
 'old_fit_revision_rejected':not new_ore(mutate(lambda z:row(z,'stock:2')['stockFit'].update(revision=OLD_REV)),'stock:2'),
 'wrong_ore_source_rejected':not new_ore(mutate(lambda z:row(z,'stock:3').update(assetSha=OLD_ORE_SHA)),'stock:3'),
 'wrong_ore_geometry_budget_rejected':not new_ore(mutate(lambda z:row(z,'stock:2').update(triangles=2040)),'stock:2'),
 'wrong_native_ground_marker_rejected':not new_ore(mutate(lambda z:rr(z)['actualR44SixResourceGround'].update(actualR46OreOutcropAdmittedIds=['stock:2'])),'stock:3'),
 'wrong_actor_team_rejected':not new_helm(mutate(lambda z:row(z,'actor:8')['actualR47SixStoneSpearHelm'].update(nativeTeam=1)),'actor:8'),
 'wrong_actor_donor_rejected':not new_helm(mutate(lambda z:row(z,'actor:8')['actualR47SixStoneSpearHelm'].update(donorSha=BODY_SHA)),'actor:8'),
 'native_clip_time_mismatch_rejected':not new_helm(mutate(lambda z:row(z,'actor:8')['actualR47SixStoneSpearHelm'].update(actualAppliedMixerTime=1)),'actor:8'),
 'actual_head_transform_mismatch_rejected':not new_helm(mutate(lambda z:row(z,'actor:8')['actualR47SixStoneSpearHelm'].update(actualHelmWorldMatrix=[0]*16)),'actor:8'),
 'native_actor_visibility_required':not new_helm(mutate(lambda z:row(z,'actor:8').update(centerOnScreen=False)),'actor:8'),
 'camera_drift_disqualifies_bracket':not bracket(d,mutate(lambda z:rr(z)['actualCamera'].update(orthographic_size=99)),EXACT_PACK_SHA)['partial'],
 'baseline_missing_rejected':rejects(lambda:baseline_load(None,None)),
 'old_radial_genuine_receipt_never_parallel_baseline':rejects(lambda:baseline_load(Path('/tmp/vc-r44-six-smoke/receipt.json'),'280c650de6db674e4df11b54d3c92b4258baa6a618f2762904f37c88f05105ea')),
 'synthetic_same_pose_compare_all_classes':compare_baseline(base,d,d,p)['full_comparison'],
 'same_camera_different_native_pose_not_matched':not compare_baseline({**base,'helm':{'actor:8':{'pose':{**base['helm']['actor:8']['pose'],'world':[0,0,0]}}}},d,d,p)['full_comparison']}
q=mutate(lambda z:drop('stock:2',z));partial=bracket(q,q,EXACT_PACK_SHA)
checks['partial_screenshot_never_full']=partial['partial'] and not partial['pass'] and partial['matched_classes']=={'19_cell_ore':False,'7_cell_ore':True,'stone_spear_helm':True}
checks['partial_comparison_only_admitted_ids']=compare_baseline(base,q,q,partial)['matched_ore_ids']==['stock:3']
out={'schema':'vc-r47-parallel-art-detached-harness/1','scope':'Actual pinned stage bytes and source detached fixtures; synthetic readback gates and comparisons ONLY. No actual R46 parallel baseline receipt or R47 browser, image or current gameplay evidence.','checks':checks,'passes':sum(checks.values()),'pass':all(checks.values())}
Path(__file__).with_name('check-harness-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));assert out['pass']
