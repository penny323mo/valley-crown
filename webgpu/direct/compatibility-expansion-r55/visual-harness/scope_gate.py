"""Strict localized R55 current frame witness on exact admitted native targets.
Dynamic world, fog/road changes outside targets prevent whole-map equivalence.
No game manipulation or fabricated screen, no old diagnostic promoted to full."""
from pathlib import Path
import json,math,re
from prior_scope_gate import (native_gate, trusted, sha, need, PROFILE, GEOMETRY, MODEL, MODE, EXACT_PACK_SHA, EXACT_MANIFEST_SHA)
from r47_scope_gate import rr,on_screen,stable_current
import r54_scope_gate as r54

ROUTE='frontier-six-r55-parallel-visual-pilot.html'
STAGE_RECEIPT='parallel-visual-stage-receipt-r55.json'
STAGE_SHA='37b7e5171f283ee1f4c57187070e1c2fb79d6728e6d6cb4d911eeee3c9125fc4'
BASELINE='04229b774b1d001a2671c7454d10659d491e60c4a74eab2100c9a7b67db76abf'
BASE_IMG='a3ec3e1826b3bc3843afa1b4a391c70c88bf3f9a632c082a94b75366021244f1'
EXPECTED_VIEW=(1168,540)
PINS=json.loads((Path(__file__).parent/'source-pins.json').read_text())
WOOD_PROFILE='r55-original-tevy-multispecies-current-woodlot/1'
LINEN_PROFILE='vc-r55-exact-native-worker-photographic-linen/1'
SHADOW_PROFILE='r55-software-static-projected-triangle-ground-pigment/1'

def exact_stage(web,receipt,pin):
 web=web.resolve(); receipt=receipt.resolve()
 need(receipt==web/STAGE_RECEIPT and pin==STAGE_SHA and sha(receipt)==pin,'exact R55 final stage receipt')
 q=json.loads(receipt.read_text())
 p=r54.exact_stage(web,web/r54.STAGE_RECEIPT,r54.STAGE_SHA)
 need(q.get('schema')=='vc-r55-private-parallel-visual-stage/1' and q.get('route')==ROUTE and q.get('private') is True and q.get('public') is False and q.get('browser') is False and q.get('new_native_export') is False and q.get('native_identity_unchanged') is True and q.get('prior_stage_sha256')==r54.STAGE_SHA and q.get('native_pack')==p['pack'] and q.get('native_manifest_sha256')==EXACT_MANIFEST_SHA,'exact R55 additive unchanged native')
 added=q.get('added') or {}
 need(len(added)==21 and q.get('inherited_file_count')==1628 and q.get('inherited_hardlink_verified') is True and q.get('new_visual_asset_transfer_bytes')==10546422 and ROUTE in added,'complete frozen stage')
 for n,x in added.items():
  f=web/n;need(f.resolve().is_relative_to(web) and not f.is_symlink() and f.is_file() and f.stat().st_size==x['bytes'] and sha(f)==x['sha256'],'R55 addition '+n)
 for x in PINS['map_pins']:
  f=web/'assets'/x['file']; a=added.get('assets/'+x['file']) or {};need(a.get('sha256')==x['sha256'] and a.get('bytes')==x['bytes'] and sha(f)==x['sha256'],'linen original/derived map bytes')
 for x in PINS['woods']['sources'].values():
  f=web/'assets'/x['file'];need(f.is_file() and not f.is_symlink() and sha(f)==x['sha256'] and f.stat().st_size==x['bytes'],'exact source tree '+x['file'])
 page=(web/ROUTE).read_text();rows=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page)
 need(len(rows)==1,'explicit native pack config');c=json.loads(rows[0]);need(c.get('mainPack')==p['pack']['path'] and c.get('executable')=='frontier-parallel-r46' and c.get('fileSizes',{}).get(p['pack']['path'])==p['pack']['bytes'],'exact native boot config')
 return {**p,'stage_receipt_sha256':pin,'prior_stage_receipt_sha256':r54.STAGE_SHA,'route':ROUTE,'full_additions':len(added),'new_visual_asset_transfer_bytes':10546422}

def frame_gate(d,pack):return bool(r54.frame_gate(d,pack) and r54.framebuffer_scope(d).get('actualSoftwareRenderer') is True)
def pose(x):return r54.pose(x)
def native_pose_ok(x):return isinstance(x.get('actualWorld'),list) and len(x['actualWorld'])==3 and all(r54.finite_number(v) for v in x['actualWorld']) and r54.finite_number(x.get('actualYaw'))

def linen_scope(d):
 r=rr(d); q=r.get('actualR55WorkerLinen') or {};out={}
 if not(q.get('profile')==LINEN_PROFILE and q.get('sourceMapsLoaded')==2 and q.get('nativeMutation') is False):return out
 for x in r.get('rendered',[]):
  t=x.get('actualR55WorkerLinen') or {};p=PINS['role_pins'].get(x.get('key'))
  if not(p and x.get('actualNativePose') is True and native_pose_ok(x) and on_screen(d,x) and t.get('profile')==LINEN_PROFILE and t.get('actualSourceDigest')==x.get('assetSha')==p['sha256'] and t.get('actualRole')==x.get('key') and t.get('actualNativeActorId') is not None and 'actor:'+str(t['actualNativeActorId'])==x['id'] and t.get('actualNativeClip') in p['clips'] and r54.finite_number(t.get('actualNativePhase')) and r54.finite_number(t.get('actualAppliedMixerTime')) and abs(t['actualNativePhase']-t['actualAppliedMixerTime'])<=1e-5 and t.get('actualCurrentNativePose') is True and t.get('actualCurrentMaterialBound') is True and t.get('actualPhotographicMapPins')==PINS['map_pins'] and t.get('sourcePhoto')==PINS['source'] and t.get('actualDecodedTextureSizes')==[[2048,2052],[2048,2052]] and t.get('actualSourceAtlasSHA')==p['sourceAtlasSha'] and t.get('actualSourceAtlasDimensions')==[512,512] and t.get('originalNativeBodyVertices')==9240 and t.get('actualNativeGarmentVertices')==768 and t.get('actualNativeGarmentTriangles')==1045 and t.get('otherNativeBodyTrianglesUnchanged')==4105 and t.get('actualSkinBones')==20 and set(t.get('actualNativeClips',[]))==set(p['clips']) and all(t.get(k) is True for k in ['originalSourceUVAndSkinUnchanged','originalOrientedTrianglesUnchanged','originalNonGarmentMaterialUnchanged','originalFaceSkinToolsPackAndOtherMaterialSlotsUnchanged','hardwarePerformanceUnverified']) and t.get('actualNewGarmentUVTransform')==[4,4,-3,-1] and t.get('actualAddedDrawGroups')==1 and t.get('actualNewGeometryVertices')==0 and t.get('actualNewGeometryTriangles')==0 and t.get('nativeMutation') is False):continue
  out[x['id']]={'pose':pose(x),'source':x['assetSha'],'actualClip':t['actualNativeClip'],'actualPhase':t['actualNativePhase'],'nativeActorId':t['actualNativeActorId'],'witness':t}
 return out

def static_fit(x,r,src,n=19):
 f=x.get('stockFit') or {};s=f.get('maskSignature')
 return bool(native_pose_ok(x) and f.get('ok') is True and f.get('failedPieceCount')==0 and f.get('triangleFallbackFailed')==0 and f.get('id')==x['id'] and f.get('session')==r['session'] and f.get('sourceSha')==src and f.get('maskCells')==n and isinstance(s,str) and len(set(s.split(';')))==n and f.get('pose')=={'world':x['actualWorld'],'yaw':x['actualYaw']})

def woodland_scope(d):
 r=rr(d);q=r.get('actualR55Woodland') or {};out={}
 if not(q.get('profile')==WOOD_PROFILE and q.get('nativeMutation') is False and q.get('maxCandidateTriangles')==120000 and q.get('maxCandidatePrimitiveGroups')==54 and 0<q.get('actualCandidateTriangles',0)<=120000 and 0<q.get('actualCandidatePrimitiveGroups',0)<=54):return out
 for x in r.get('rendered',[]):
  t=x.get('actualR55Woodland') or {};p=PINS['woods']['recipes'].get(t.get('recipeName'))
  if not(p and x.get('key')=='stock:1' and on_screen(d,x) and t.get('profile')==WOOD_PROFILE and x.get('assetSha')==t.get('compositionIdentity')==p['sha256'] and t.get('canonicalIdentity')==p['canonicalIdentity'] and x.get('triangles')==t.get('actualSourceTriangles')==p['triangles'] and t.get('sourcePrimitiveDrawGroups')==p['sourcePrimitiveCount'] and static_fit(x,r,p['sha256']) and t.get('exactCurrentNativeMask') is True and t.get('maskCells')==19 and t.get('exactNativeWorld')==x['actualWorld'] and t.get('exactNativeYaw')==x['actualYaw'] and t.get('actualWholeSourceTrees')==3 and t.get('newResourceEntities')==0 and t.get('actualNativeModelMutation') is False and all(t.get(k) is True for k in ['actualOriginalEmbeddedPBRRetained','actualLiveGeometryMaterialIdentity','actualLiveOriginalPBRBindingsExact'])):continue
  trees=t.get('trees') or [];live=t.get('actualLiveMaterials') or []
  if len(trees)!=3 or len(live)!=p['sourcePrimitiveCount'] or x['id'] not in q.get('actualAdmittedStockIds',[]) or not any(v=={'id':x['id'],**t,'fit':x['stockFit']} for v in q.get('actualSourceRows',[])):continue
  sourceRows=[PINS['woods']['sources'][i['source']] for i in p['placements']]
  if not all(v.get('sourceSha')==s['sha256'] and v.get('sourceTriangles')==s['triangles'] and v.get('sourceLOD')==s['lod'] and isinstance(v.get('sourceMaterialProof'),list) and v['sourceMaterialProof'] for v,s in zip(trees,sourceRows)):continue
  def matched_source(m,p):
   return m.get('family')==p['name'] and m.get('actualAlbedoDimensions')==p['colorDimensions'] and m.get('actualNormalDimensions')==p['normalDimensions'] and m.get('alphaMask')==(p['alphaMode']=='MASK') and (not m.get('alphaMask') or m.get('alphaCutoff')==p['alphaCutoff'])
  if not all(all(any(matched_source(m,p) for p in s['materials']) for m in v['sourceMaterialProof']) and all(any(matched_source(m,p) for m in v['sourceMaterialProof']) for p in s['materials']) for v,s in zip(trees,sourceRows)):continue
  if not all(any(matched_source(m,p) for s in sourceRows for p in s['materials']) for m in live):continue
  if not all(m.get('actualOriginalSourceMaps') is True and m.get('actualVertexColors') is True and isinstance(m.get('actualAlbedoDimensions'),list) and all(type(i) is int and i>0 for i in m['actualAlbedoDimensions']) and isinstance(m.get('actualNormalDimensions'),list) and all(type(i) is int and i>0 for i in m['actualNormalDimensions']) for m in live):continue
  lod1=any(i['lod']==1 for i in sourceRows)
  if t.get('actualAdmittedDetailTier')!=('original-LOD1-leader' if lod1 else 'original-LOD2'):continue
  out[x['id']]={'pose':pose(x),'fit':x['stockFit'],'source':p['sha256'],'lod1':lod1,'sourceTreeLods':[s['lod'] for s in sourceRows],'witness':t}
 return out

def shadow_scope(d,halls):
 r=rr(d);q=((r.get('actualR42SixContact') or {}).get('actualR55StaticDirectionalShade') or {});out={}
 if not(q.get('profile')==SHADOW_PROFILE and q.get('softwareConfirmed') is True and q.get('approximateProjectedGroundOnly') is True and q.get('onlyNativeCurrentKnownExploredLand') is True and q.get('actualSourceGeometryUntouched') is True and q.get('existingContactAndResourcePigmentsRetained') is True and q.get('textureCutoutApproximationNotPhysicalShadowMap') is True and q.get('nativeMutation') is False and all(q.get(k)==0 for k in ['addedTriangles','addedDrawCalls','addedSamplers']) and q.get('actualProjectedShadeVertices',0)>0 and q.get('deepestProjectedLinearAttenuation',0)>0):return out
 for p in q.get('actualProjectedCasterSources',[]):
  i=p.get('id');h=halls.get(i)
  if not(h and i in q.get('actualAdmittedCasterIds',[]) and p.get('ok') is True and p.get('sourceSha')==h['source'] and p.get('triangles')==4158 and p.get('actualRasterCoverageSamples',0)>0 and p.get('actualProjectedNondegenerateTriangles',0)>0 and p.get('actualRasterBytes',0)>0 and p.get('actualSunOffset') and p.get('bounds') and p.get('actualMaxCasterHeight',0)>0):continue
  out[i]={'pose':h['pose'],'fit':h['fit'],'source':h['source'],'caster':p,'frameProjectedShadeVertices':q['actualProjectedShadeVertices'],'frameApproximateLinearAttenuation':q['deepestProjectedLinearAttenuation'],'scope':'current exact admitted caster source and approximate projected ground, shade vertex count is frame aggregate, no per-caster pixel measurement'}
 return out

def art_signature(d):
 base=r54.art_signature(d)
 return {**base,'linen':linen_scope(d),'woodland':woodland_scope(d),'shadow':shadow_scope(d,base['hall'])}
def complete_scope(d):
 q=art_signature(d)
 return bool(q['hall'] and q['ground'] and q['terrain'] and q['frame'] and q['linen'] and q['woodland'] and any(v['lod1'] for v in q['woodland'].values()) and q['shadow'])

def local_bracket(a,b,pack):
 live=pack==EXACT_PACK_SHA and stable_current(a,b,frame_gate)
 aa,bb=art_signature(a),art_signature(b); av,bv=rr(a),rr(b)
 # Camera and exact native current frame independently witnessed each side.
 # The actor is moving in general; qualify only unchanged actual native root
 # world/yaw/ID with native clip/material independently witnessed each side.
 # Native actors do not have static occupancy masks; no invented mask.
 linen={i:v for i,v in aa['linen'].items() if live and i in bb['linen'] and v['pose']==bb['linen'][i]['pose'] and v['source']==bb['linen'][i]['source'] and v['actualClip']==bb['linen'][i]['actualClip']}
 wood={i:v for i,v in aa['woodland'].items() if live and i in bb['woodland'] and v['pose']==bb['woodland'][i]['pose'] and v['source']==bb['woodland'][i]['source'] and v['fit']['maskSignature']==bb['woodland'][i]['fit']['maskSignature'] and v['sourceTreeLods']==bb['woodland'][i]['sourceTreeLods']}
 hall={i:v for i,v in aa['hall'].items() if live and v==bb['hall'].get(i)}
 shadow={i:v for i,v in aa['shadow'].items() if live and i in hall and i in bb['shadow'] and v['caster']==bb['shadow'][i]['caster'] and v['pose']==bb['shadow'][i]['pose'] and v['fit']==bb['shadow'][i]['fit']}
 retained=bool(live and hall and aa['ground'] and bb['ground'] and aa['ground']['actualMaterialBindings']==bb['ground']['actualMaterialBindings'] and aa['terrain'] and bb['terrain'])
 # These are deliberately localized witnesses. Never set a whole-frame pass.
 return {'pass':False,'whole_scope_qualified':False,'partial':bool(retained and (linen or wood or shadow)),'local_all_classes':bool(retained and linen and wood and any(v['lod1'] for v in wood.values()) and shadow),'same_native_camera_current_readbacks':live,'exact_same_snapshot':bool(live and av['sequence']==bv['sequence'] and av['tick']==bv['tick']),'retained_hd_hall_ground_both':retained,'linen':linen,'woodland':wood,'shadow':shadow,'hall':hall,'before_scope':aa,'after_scope':bb,'dynamic_terrain_counts_differ':any(av.get(k)!=bv.get(k) for k in ['actualKnownCells','actualCurrentCells','actualTerrainTriangles','actualNativeCurrentRoadCells']),'scope':'localized only, both independent native current exact frame witnesses; scene outside local admitted target may change; no whole-map, phone FPS, gameplay or hardware-shadow claim'}
bracket=local_bracket

def baseline_load(path,pin):
 need(path is not None and pin==BASELINE and sha(path)==BASELINE,'exact genuine R54 diagnostic receipt')
 q=json.loads(path.read_text())
 need(q.get('schema')=='vc-r54-parallel-hq-web-browser-smoke/1' and q.get('native_pass') is True and q.get('visual_pass') is False and q.get('pass') is False and q.get('pack_single_request_exact') is True and q.get('pack_single_request_final') is True and q.get('native_fallback_after_close') is True and q.get('stage',{}).get('stage_receipt_sha256')==r54.STAGE_SHA and q['stage']['pack']['sha256']==EXACT_PACK_SHA and q['stage']['manifest_sha256']==EXACT_MANIFEST_SHA,'prior exact diagnostic, not an old full pass')
 a,b=q['preview_before'],q['preview_after'];need(stable_current(a,b,r54.frame_gate),'prior exact current native camera bracket')
 need(r54.complete_scope(a) and r54.complete_scope(b),'prior independently observed HD material and native fit at each edge')
 img=q['diagnostic_unqualified_screenshot'];raw=q['raw_actual_capture'];need(img['path']==Path(img['path']).name and img['sha256']==raw['sha256']==BASE_IMG and img['bytes']==raw['bytes'],'exact prior diagnostic image')
 p=path.parent/img['path'];need(sha(p)==BASE_IMG and p.stat().st_size==img['bytes'] and r54.png_size(p)==EXPECTED_VIEW,'exact original R54 PNG bytes/raster')
 old_a,old_b=rr(a),rr(b)
 ba={x['id']:x for x in old_a['rendered']};bb={x['id']:x for x in old_b['rendered']}
 woods={};workers={}
 for i,x in ba.items():
  y=bb.get(i,{})
  if not(native_pose_ok(x) and on_screen(a,x) and on_screen(b,y) and native_pose_ok(y) and pose(x)==pose(y) and x.get('assetSha')==y.get('assetSha')):continue
  if x.get('key')=='stock:1' and static_fit(x,old_a,x['assetSha']) and static_fit(y,old_b,y['assetSha']) and x['stockFit']['maskSignature']==y['stockFit']['maskSignature']:
   woods[i]={'pose':pose(x),'source':x['assetSha'],'maskSignature':x['stockFit']['maskSignature']}
  if x.get('key','').startswith('actor:worker') and x.get('actualNativePose') is True and y.get('actualNativePose') is True:
   workers[i]={'pose':pose(x),'source':x['assetSha']}
 halls_a,halls_b=r54.hall_scope(a),r54.hall_scope(b)
 halls={i:v for i,v in halls_a.items() if v==halls_b.get(i)}
 need(halls and woods,'prior localized stable hall and woodlot required')
 return {'receiptSha':pin,'pngSha':BASE_IMG,'png':str(p),'priorWholeVisualPass':False,'priorImageClassification':'actual R54 diagnostic — global fog/road bracket failed','camera':old_a['actualCamera'],'hall':halls,'woodland':woods,'linen':workers,'raster':list(EXPECTED_VIEW),'ticks':[old_a['tick'],old_b['tick']]}

def compare_baseline(base,a,b,proof):
 if not base or not proof.get('same_native_camera_current_readbacks') or base['camera']!=rr(a)['actualCamera'] or base['camera']!=rr(b)['actualCamera']:
  return {'eligible':False,'reason':'exact same native camera/local current readback bracket unavailable','priorImageClassification':base.get('priorImageClassification') if base else None}
 woods=[i for i,v in proof['woodland'].items() if i in base['woodland'] and v['pose']==base['woodland'][i]['pose'] and v['fit']['maskSignature']==base['woodland'][i]['maskSignature']]
 workers=[i for i,v in proof['linen'].items() if i in base['linen'] and v['pose']==base['linen'][i]['pose'] and v['source']==base['linen'][i]['source']]
 shadows=[i for i,v in proof['shadow'].items() if i in base['hall'] and v['pose']==base['hall'][i]['pose'] and v['fit']==base['hall'][i]['fit'] and v['source']==base['hall'][i]['source']]
 return {'eligible':bool(woods or workers or shadows),'matched_ids':{'woodland':woods,'linen':workers,'shadow':shadows},'sameNativeCamera':True,'sameRaster':True,'sameNativeWorldYawAndStaticMaskWhereApplicable':True,'priorImageClassification':base['priorImageClassification'],'scope':'stable localized target only; prior R54 image remains diagnostic; exact same camera and viewport, target world/yaw and static mask where applicable, independently admitted at four readbacks. Exterior fog/road, other actors and animation may change. No pixel-level causation or whole map comparison.'}

def localized_crops(base,compare,newimage,out,proof):
 if not compare.get('eligible'):return {}
 from PIL import Image
 records={}
 # At most one center-normalized crop for each genuinely comparable class,
 # from the identical single captured current actual PNG; no extra capture.
 extents={'woodland':(.085,.14,.07),'linen':(.018,.035,.012),'shadow':(.14,.25,.15)}
 for typ,ids in compare['matched_ids'].items():
  if not ids:continue
  i=sorted(ids)[0];cx,cy=proof[typ][i]['pose']['centerNdc'];x=(cx+1)/2;y=(1-cy)/2;dx,up,down=extents[typ];norm=[max(0,x-dx),max(0,y-up),min(1,x+dx),min(1,y+down)]
  def crop(p,name):
   with Image.open(p) as im:
    need(im.size==EXPECTED_VIEW,'original actual raster mismatch')
    w,h=im.size;box=[math.floor(norm[0]*w),math.floor(norm[1]*h),math.ceil(norm[2]*w),math.ceil(norm[3]*h)];f=out/name;im.crop(box).save(f,'PNG')
    return {'path':name,'sha256':sha(f),'bytes':f.stat().st_size,'crop_box':box,'crop_raster':[box[2]-box[0],box[3]-box[1]],'source_sha256':sha(p),'resampling':False}
  records[typ]={'id':i,'normalized_view_rect':norm,'oldDiagnosticBefore':crop(Path(base['png']),'r54-diagnostic-'+typ+'-before-crop.png'),'currentLocalDiagnosticAfter':crop(newimage,'r55-local-'+typ+'-after-crop.png')}
 return records
