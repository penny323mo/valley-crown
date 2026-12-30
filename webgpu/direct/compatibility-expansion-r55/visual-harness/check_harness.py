"""Detached checks using actual old pinned receipt + synthetic current witness.
No browser/render, no new screenshot."""
from copy import deepcopy
from pathlib import Path
import json
import scope_gate as s
root=Path('/tmp/vc-r55-parallel-private')
actual_old=Path('/tmp/vc-r54-parallel-hq-smoke/receipt.json')
checks={}
def chk(k,v):
 checks[k]=bool(v); assert v,k
stage=s.exact_stage(root,root/s.STAGE_RECEIPT,s.STAGE_SHA)
chk('exact 21 R55 additions and unchanged R46 pack', stage['full_additions']==21 and stage['pack']['sha256']==s.EXACT_PACK_SHA)
base=s.baseline_load(actual_old,s.BASELINE)
chk('exact R54 diagnostic receipt and PNG, never full pass',base['priorWholeVisualPass'] is False and base['pngSha']==s.BASE_IMG)
q=json.loads(actual_old.read_text())
a,b=deepcopy(q['preview_before']),deepcopy(q['preview_after'])
def material(m):
 return {'family':m['name'],'actualAlbedoDimensions':m['colorDimensions'],'actualNormalDimensions':m['normalDimensions'],'alphaMask':m['alphaMode']=='MASK','alphaCutoff':m['alphaCutoff'] if m['alphaMode']=='MASK' else 0,'actualOriginalSourceMaps':True,'actualVertexColors':True}
def synth(d):
 r=s.rr(d);rows={x['id']:x for x in r['rendered']}
 x=rows['actor:3'];p=s.PINS['role_pins'][x['key']]
 t={'profile':s.LINEN_PROFILE,'actualSourceDigest':p['sha256'],'actualRole':x['key'],'actualNativeActorId':3,'actualNativeClip':'Walk','actualNativePhase':0.5,'actualAppliedMixerTime':0.5000001,'actualCurrentNativePose':True,'actualCurrentMaterialBound':True,'actualPhotographicMapPins':s.PINS['map_pins'],'sourcePhoto':s.PINS['source'],'actualDecodedTextureSizes':[[2048,2052],[2048,2052]],'actualSourceAtlasSHA':p['sourceAtlasSha'],'actualSourceAtlasDimensions':[512,512],'originalNativeBodyVertices':9240,'actualNativeGarmentVertices':768,'actualNativeGarmentTriangles':1045,'otherNativeBodyTrianglesUnchanged':4105,'actualSkinBones':20,'actualNativeClips':list(p['clips']),'originalSourceUVAndSkinUnchanged':True,'originalOrientedTrianglesUnchanged':True,'originalNonGarmentMaterialUnchanged':True,'originalFaceSkinToolsPackAndOtherMaterialSlotsUnchanged':True,'hardwarePerformanceUnverified':True,'actualNewGarmentUVTransform':[4,4,-3,-1],'actualAddedDrawGroups':1,'actualNewGeometryVertices':0,'actualNewGeometryTriangles':0,'nativeMutation':False}
 x['actualR55WorkerLinen']=t;r['actualR55WorkerLinen']={'profile':s.LINEN_PROFILE,'sourceMapsLoaded':2,'nativeMutation':False}
 x=rows['stock:1'];p=s.PINS['woods']['recipes']['pine-led'];sourceRows=[s.PINS['woods']['sources'][i['source']] for i in p['placements']]
 trees=[{'sourceSha':y['sha256'],'sourceTriangles':y['triangles'],'sourceLOD':y['lod'],'sourceMaterialProof':[material(m) for m in y['materials']]} for y in sourceRows];live=[m for y in trees for m in y['sourceMaterialProof']]
 live=(live*3)[:p['sourcePrimitiveCount']]
 t={'profile':s.WOOD_PROFILE,'recipeName':'pine-led','compositionIdentity':p['sha256'],'canonicalIdentity':p['canonicalIdentity'],'actualSourceTriangles':p['triangles'],'sourcePrimitiveDrawGroups':p['sourcePrimitiveCount'],'exactCurrentNativeMask':True,'maskCells':19,'exactNativeWorld':x['actualWorld'],'exactNativeYaw':x['actualYaw'],'actualWholeSourceTrees':3,'newResourceEntities':0,'actualNativeModelMutation':False,'actualOriginalEmbeddedPBRRetained':True,'actualLiveGeometryMaterialIdentity':True,'actualLiveOriginalPBRBindingsExact':True,'trees':trees,'actualLiveMaterials':live,'actualAdmittedDetailTier':'original-LOD1-leader'}
 x.update({'actualR55Woodland':t,'assetSha':p['sha256'],'triangles':p['triangles']});x['stockFit']['sourceSha']=p['sha256']
 r['actualR55Woodland']={'profile':s.WOOD_PROFILE,'nativeMutation':False,'maxCandidateTriangles':120000,'maxCandidatePrimitiveGroups':54,'actualCandidateTriangles':p['triangles'],'actualCandidatePrimitiveGroups':p['sourcePrimitiveCount'],'actualAdmittedStockIds':[x['id']],'actualSourceRows':[{'id':x['id'],**t,'fit':x['stockFit']}]}
 h=rows['keep:0'];cast={'id':'keep:0','ok':True,'sourceSha':h['assetSha'],'triangles':4158,'actualRasterCoverageSamples':606,'actualProjectedNondegenerateTriangles':3800,'actualRasterBytes':5624,'actualSunOffset':[-4,8,4],'bounds':[-10,-90,-3,-80],'actualMaxCasterHeight':5}
 r['actualR42SixContact']['actualR55StaticDirectionalShade']={'profile':s.SHADOW_PROFILE,'softwareConfirmed':True,'approximateProjectedGroundOnly':True,'onlyNativeCurrentKnownExploredLand':True,'actualSourceGeometryUntouched':True,'existingContactAndResourcePigmentsRetained':True,'textureCutoutApproximationNotPhysicalShadowMap':True,'nativeMutation':False,'addedTriangles':0,'addedDrawCalls':0,'addedSamplers':0,'actualProjectedShadeVertices':447,'deepestProjectedLinearAttenuation':.64,'actualProjectedCasterSources':[cast],'actualAdmittedCasterIds':['keep:0']}
 return d
a,b=synth(a),synth(b)
chk('synthetic actual binding, linen wood and static approximate shade only',s.complete_scope(a) and s.complete_scope(b))
local=s.local_bracket(a,b,s.EXACT_PACK_SHA)
chk('local source targets admitted across actual differing fog/road counts, whole false',local['partial'] and local['local_all_classes'] and local['dynamic_terrain_counts_differ'] and local['whole_scope_qualified'] is False and local['pass'] is False)
c=s.compare_baseline(base,a,b,local)
chk('old diagnostic compared only stable target same camera and static mask',c['eligible'] and 'stock:1' in c['matched_ids']['woodland'] and 'keep:0' in c['matched_ids']['shadow'] and c['priorImageClassification'].startswith('actual R54 diagnostic'))
def rows(d):return {x['id']:x for x in s.rr(d)['rendered']}
x=deepcopy(a);rows(x)['actor:3']['actualR55WorkerLinen']['actualDecodedTextureSizes'][0]=[512,512];chk('reject worker lower-resolution texture',not s.linen_scope(x))
x=deepcopy(a);rows(x)['actor:3']['actualR55WorkerLinen']['actualCurrentMaterialBound']=False;chk('reject linen not bound',not s.linen_scope(x))
x=deepcopy(b);rows(x)['actor:3']['actualYaw']+=1;chk('moving actor cannot claim exact same pose',not s.local_bracket(a,x,s.EXACT_PACK_SHA)['linen'])
x=deepcopy(a);rows(x)['stock:1']['stockFit']['maskCells']=18;chk('reject invalid native stock mask',not s.woodland_scope(x))
x=deepcopy(a);rows(x)['stock:1']['actualR55Woodland']['actualLiveOriginalPBRBindingsExact']=False;chk('reject unbound tree materials',not s.woodland_scope(x))
x=deepcopy(a);rows(x)['stock:1']['actualR55Woodland']['trees'][0]['sourceSha']='0'*64;chk('reject wrong woodland source',not s.woodland_scope(x))
x=deepcopy(a);s.rr(x)['actualR42SixContact']['actualR55StaticDirectionalShade']['onlyNativeCurrentKnownExploredLand']=False;chk('reject shade fabricated beyond current fog',not s.shadow_scope(x,s.r54.hall_scope(x)))
x=deepcopy(b);s.rr(x)['actualCamera']['focus'][0]+=1;chk('reject camera changed',not s.local_bracket(a,x,s.EXACT_PACK_SHA)['partial'])
x=deepcopy(a);s.rr(x)['actualR54HardwareLighting']['framebuffer']=[844,390];chk('reject reduced-raster source',not s.frame_gate(x,s.EXACT_PACK_SHA))
runner=Path(__file__).with_name('smoke_parallel_visual.py').read_text()
chk('one capture, one trusted native title, no retry',runner.count('Page.captureScreenshot')==1 and runner.count("page.touchscreen.tap(*b['point'])")==1 and runner.count("r['preview_touch']=tap_html(page,'vc-r46-parallel-preview')")==1 and runner.count("r['preview_close']=tap_html")==1)
res={'pass':all(checks.values()),'passed':sum(checks.values()),'total':len(checks),'scope':'exact real R55 stage and R54 diagnostic receipt/image rehash; synthetic R55 gate fixtures only; no actual browser or new screenshot','checks':checks}
Path(__file__).with_name('check-result.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
