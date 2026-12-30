"""R57 exact local correction witness; never a whole-map or quality pass."""
from pathlib import Path
import copy,json,math,re
import r55_scope_gate as prior
import r54_scope_gate as r54
from r55_scope_gate import *
ROUTE='frontier-six-r57-parallel-corrected-visual-pilot.html'
STAGE_RECEIPT='parallel-corrected-visual-stage-receipt-r57.json'
STAGE_SHA='2d9f43a2bfe246ce9941d5b0c20b205cd0535bb20ff47e0c9b89bfbb2cac27d2'
BASELINE='827a3da2ac1c465df3cc1588c497306ed295fb5783883293c1e374ac4d2d5b19'
BASE_IMG='0fabd87d7f032eaf9e568f849db5e149bb3a43829611e2acdc3953813e92725d'
ROAD='r57-hd-path-photographic-feather/1'
LEAF='r56-authentic-leaf-source-coverage-and-daylight/1'
LEAF_PINS=None

def exact_stage(web,receipt,pin):
 global LEAF_PINS
 web=web.resolve();receipt=receipt.resolve()
 need(receipt==web/STAGE_RECEIPT and pin==STAGE_SHA and sha(receipt)==pin,'frozen R57 stage receipt')
 q=json.loads(receipt.read_text()); p=prior.exact_stage(web,web/prior.STAGE_RECEIPT,prior.STAGE_SHA)
 need(q.get('schema')=='vc-r57-private-parallel-corrected-visual-stage/1' and q['route']==ROUTE and q['private'] is True and q['public'] is False and q['browser'] is False and q['new_native_export'] is False and q['native_identity_unchanged'] is True and q['prior_stage_sha256']==prior.STAGE_SHA and q['native_pack']==p['pack'] and q['native_manifest_sha256']==EXACT_MANIFEST_SHA and q['actual_prior_r55_receipt_sha256']==BASELINE and q['prior_r55_localized_pass'] is True and q['prior_r55_whole_scope_qualified'] is False,'current exact source/previous local diagnostic closure')
 need(len(q['added'])==9 and q['new_visual_asset_transfer_bytes']==0 and q['inherited_file_count']==1650 and q['inherited_hardlink_verified'] is True,'exact additive stage')
 for name,row in q['added'].items():
  f=web/name;need(f.resolve().is_relative_to(web) and not f.is_symlink() and f.is_file() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'stage addition '+name)
 page=(web/ROUTE).read_text();rows=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page)
 need(len(rows)==1,'exact one native boot config')
 c=json.loads(rows[0]);need(c['mainPack']==p['pack']['path'] and c['executable']=='frontier-parallel-r46' and c['fileSizes'][p['pack']['path']]==p['pack']['bytes'],'exact R57 native pack')
 LEAF_PINS=read_leaf_pins(web/'runtime/leaf-correction-pins-r56.mjs')
 return {**p,'stage_receipt_sha256':pin,'prior_stage_receipt_sha256':prior.STAGE_SHA,'route':ROUTE,'new_visual_asset_transfer_bytes':0,'full_additions':len(q['added'])}

def read_leaf_pins(p):
 import subprocess
 # Static exported JSON ledger; node imports this exact audited source only, no browser.
 code='import {R56_LEAF_PINS as p} from '+json.dumps(p.as_uri())+';console.log(JSON.stringify(p));'
 return json.loads(subprocess.check_output(['node','--input-type=module','-e',code],text=True))

def leaf_row(x):
 q=x.get('actualR56LeafCorrection') or {};p=(LEAF_PINS or {}).get(x.get('family'))
 if not p:return False
 before=q.get('originalMaterial') or {};after=q.get('correctedMaterial') or {}
 def eq(a,b):return isinstance(a,list) and len(a)==len(b) and all(abs(v-w)<1e-6 for v,w in zip(a,b))
 return bool(q.get('profile')==LEAF and q.get('sourceSha')==p['sourceSha'] and q.get('sourceKTX2Sha')==p['sourceKTX2Sha'] and q.get('sourceDecodedRGBA32Sha')==p['decodedRGBA32Sha'] and q.get('actualAlbedoDimensions')==p['dimensions'] and before.get('alphaTest')==p['originalAlphaCutoff'] and after.get('alphaTest')==x.get('alphaCutoff')==p['correctedAlphaCutoff']==.28 and eq(after.get('color'),p['diffuseLinearGain']) and eq(after.get('emissive'),p['sourceColoredEmissionLinear']) and abs(after.get('emissiveIntensity',-1)-p['emissiveIntensity'])<1e-6 and all(q.get(k) is True for k in ['actualCorrectionVerified','actualOriginalColorMapRetained','actualOriginalNormalMapRetained','actualOriginalAlphaMapRetained','actualOriginalVertexColorsRetained','actualSourceColoredEmissionMapIdentity','actualMaterialDrawGroupsUnchanged','actualRenderedImprovementUnverified']) and q.get('actualExtraTriangles')==q.get('actualNewTextureObjects')==0)

def woodland_scope(d):
 # Reuse prior exact native fit/source recipe validation against original authored alpha,
 # only after each changed material is independently verified. Never alter raw readback.
 clone=copy.deepcopy(d);r=rr(d);c=rr(clone);good={}
 summary=r.get('actualR56WoodlandCorrection') or {}
 if not(summary.get('profile')==LEAF and summary.get('actualNativeGeometryUnchanged') is True and summary.get('actualVisualImprovementUnverified') is True):return {}
 for x,y in zip(r['rendered'],c['rendered']):
  t=x.get('actualR55Woodland') or {};u=y.get('actualR55Woodland') or {}; corr=t.get('actualR56WoodlandCorrection') or {}
  if not(t and corr.get('profile')==LEAF and corr.get('actualAllLeafMaterialCorrectionsExact') is True and corr.get('originalGeometryAndSourceMapsRetained') is True and corr.get('nativeMutation') is False and x['id'] in summary.get('actualCorrectedStockIds',[]) and x['id'] not in summary.get('actualFallbackGreenStockIds',[])):continue
  live=t.get('actualLiveMaterials',[]);source=[z for tr in t.get('trees',[]) for z in tr.get('sourceMaterialProof',[])]
  if sum(bool(z.get('alphaMask')) for z in live)!=3 or sum(bool(z.get('alphaMask')) for z in source)!=3 or not all(leaf_row(z) for z in live+source if z.get('alphaMask')):continue
  for z in u.get('actualLiveMaterials',[])+[z for tr in u.get('trees',[]) for z in tr.get('sourceMaterialProof',[])]:
   if z.get('alphaMask'):z['alphaCutoff']=z['actualR56LeafCorrection']['originalMaterial']['alphaTest']
  for j in c['actualR55Woodland']['actualSourceRows']:
   if j['id']==y['id']:j.update(u)
  good[x['id']]=corr
 old=prior.woodland_scope(clone)
 return {i:{**v,'correction':good[i]} for i,v in old.items() if i in good}

def road_scope(d):
 r=rr(d);g=r.get('actualR54HdGround') or {};q=g.get('actualR57RoadPhoto') or {};p=q.get('actualGroundScope') or {};a=d['presentation']['authority'];n=a['nativeCurrentRoadCells']
 if not(g.get('roadUsesMeadowPigmentNotSeparatePhoto') is False and q.get('profile')==p.get('profile')==ROAD and n>0 and q.get('actualRoadFans')==p.get('actualNativeCurrentRoadFans')==n and q.get('actualRoadGroupIndexCount')==n*18 and p.get('actualRoadTriangles')==n*6 and p.get('originalTotalTriangles')==r['actualTerrainTriangles'] and q.get('actualDecodedDimensions')==[[2048,2048]]*4 and all(q.get(k) is True for k in ['actualMaterialObjectBound','actualPathPhotoAndNormalNodeInputs','onlyNativeCurrentRoadFaces','physicalGPUFrameNotYetQualified']) and all(p.get(k) is True for k in ['exactFanIndexTripletsAndWinding','actualRoadUVExistingR53WorldWarp']) and p.get('resourceStockAndCollisionMutation') is False and p.get('nativeUnknownOrFogRoadFaces')==0 and p.get('addedTriangles')==q.get('addedTriangles')==q.get('newTextureBytes')==0 and q.get('addedDrawGroups')==p.get('addedDrawGroups')==1 and q.get('extraSamplesPerRoadFragment')==2):return {}
 pins=q.get('actualSourcePins') or []
 if len(pins)!=4 or any(z['role'] not in r54.GROUND or z['sha256']!=r54.GROUND[z['role']][0] or z['width']!=2048 or z['height']!=2048 for z in pins):return {}
 return q

def ground_scope(d):
 if not road_scope(d):return {}
 c=copy.deepcopy(d);rr(c)['actualR54HdGround']['roadUsesMeadowPigmentNotSeparatePhoto']=True
 exact=r54.ground_scope(c)
 return rr(d)['actualR54HdGround'] if exact else {}

def art_signature(d):
 hall=r54.hall_scope(d)
 return {'hall':hall,'ground':ground_scope(d),'terrain':r54.terrain_scope(d),'frame':r54.framebuffer_scope(d),'linen':prior.linen_scope(d),'woodland':woodland_scope(d),'shadow':prior.shadow_scope(d,hall),'road':road_scope(d)}

def complete_scope(d):
 q=art_signature(d);return bool(all(q.values()) and any(v['lod1'] for v in q['woodland'].values()))

def bracket(a,b,pack):
 live=pack==EXACT_PACK_SHA and stable_current(a,b,frame_gate);aa,bb=art_signature(a),art_signature(b)
 woods={i:v for i,v in aa['woodland'].items() if live and i in bb['woodland'] and v['pose']==bb['woodland'][i]['pose'] and v['source']==bb['woodland'][i]['source'] and v['fit']['maskSignature']==bb['woodland'][i]['fit']['maskSignature'] and v['correction']==bb['woodland'][i]['correction']}
 retained=bool(live and aa['hall'] and bb['hall'] and aa['ground'] and bb['ground'] and aa['linen'] and bb['linen'] and aa['shadow'] and bb['shadow'])
 road=bool(live and aa['road'] and bb['road'])
 return {'pass':False,'whole_scope_qualified':False,'partial':bool(retained and woods and road),'local_all_classes':bool(retained and woods and road and any(v['lod1'] for v in woods.values())),'same_native_camera_current_readbacks':live,'retained_hd_hall_fabric_shadow_both':retained,'woodland':woods,'road_source_bound_both':road,'road_cell_crop_eligible':False,'before_scope':aa,'after_scope':bb,'scope':'actual localized source and native fit witness only; visual quality human judgement required. Road exact current native fans bound but no per-cell historical mask was recorded, so no road crop claim.'}

def baseline_load(path,pin):
 need(pin==BASELINE and sha(path)==BASELINE,'R55 exact original receipt');q=json.loads(path.read_text())
 need(q['stage']['stage_receipt_sha256']==prior.STAGE_SHA and q['localized_pass'] is True and q['whole_scope_qualified'] is False and q['native_fallback_after_close'] is True and q['capture_count']==1,'R55 actual local diagnostic only')
 a,b=q['preview_before'],q['preview_after'];need(stable_current(a,b,frame_gate),'prior same native camera current frame')
 img=q['actual_localized_diagnostic_screenshot'];p=path.parent/img['path'];need(img['sha256']==BASE_IMG and sha(p)==BASE_IMG and r54.png_size(p)==EXPECTED_VIEW,'actual original R55 raster')
 return {'receiptSha':pin,'pngSha':BASE_IMG,'png':str(p),'camera':rr(a)['actualCamera'],'woodland':q['visual_bracket']['woodland'],'priorImageClassification':'actual R55 local diagnostic; dark/sparse woodland visually unacceptable, whole map not qualified'}

def compare_baseline(base,a,b,proof):
 if not proof['same_native_camera_current_readbacks'] or base['camera']!=rr(a)['actualCamera'] or base['camera']!=rr(b)['actualCamera']:return {'eligible':False,'reason':'same camera unavailable'}
 woods=[i for i,v in proof['woodland'].items() if i in base['woodland'] and v['pose']==base['woodland'][i]['pose'] and v['source']==base['woodland'][i]['source'] and v['fit']['maskSignature']==base['woodland'][i]['fit']['maskSignature']]
 return {'eligible':bool(woods),'matched_ids':{'woodland':woods},'sameNativeCamera':True,'sameRaster':True,'sameNativeWorldYawAndStaticMaskWhereApplicable':True,'priorImageClassification':base['priorImageClassification'],'road_crop_eligible':False,'road_crop_hold':'R55 historical receipt lacks per-cell current-road set; aggregate counts insufficient. No claim of exact same road cell crop.'}

def localized_crops(base,compare,newimage,out,proof):
 return prior.localized_crops(base,compare,newimage,out,proof)
