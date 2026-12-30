"""Exact R54 private stage/current native frame/HD sources and real R46 comparator.
Source gates only. Does not produce runtime evidence or mutate game.
"""
from pathlib import Path
import json,math,struct,hashlib,re
from r48_scope_gate import exact_stage as prior_stage, hud_scope
from r47_scope_gate import rr, on_screen, stable_current
from prior_scope_gate import native_gate, frame_gate as native_frame, trusted, sha, need, hex_, PROFILE, GEOMETRY, MODEL, MODE, EXACT_PACK_SHA, EXACT_MANIFEST_SHA, EXACT_STAGE_SHA as BASE_STAGE
ROUTE='frontier-six-r54-parallel-hq-pilot.html'
STAGE_RECEIPT='parallel-hq-stage-receipt-r54.json'
STAGE_SHA='e363a809d6cdd3de946a56c4abd798c94cb8f07a9a4a7f2962258a26341a8121'
PRIOR_STAGE='204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5'
BASELINE='49d8bf77499109fd3c94d97119d1d63b095e42ad91ace7f0154cdd0ca74d0f3d'
BASE_IMG='22015d8cd6892f4b22177eb05ccf0f377dda28d6d2c8b51ffb0e91bf2e52e716'
EXPECTED_VIEW=(1168,540)
OLD_VIEW=(844,390)
OLD_KEEP='f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c'
HALL='5ea0054dafa7f3de80757499161b4851578ccc9eab8ce7e165a59b9fe05bb40c'
HALL_PROFILE='r53-existing-four-player-warden-hall-fixed-six-hex/1'
WALL={'fort_wall_diff':('de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041',3768092,'modular_fort_01_wall_diff_2k.jpg'),
      'fort_wall_normal':('86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f',4606374,'modular_fort_01_wall_nor_gl_2k.jpg'),
      'fort_wall_arm':('41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de',3485850,'modular_fort_01_wall_arm_2k.jpg')}
GROUND={'meadow_diff':('8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113',4766204,'leafy_grass_diff_2k.jpg'),
        'earth_diff':('e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79',2788295,'grass_path_2_diff_2k.jpg'),
        'meadow_normal':('df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45',6047262,'leafy_grass_nor_gl_2k.jpg'),
        'earth_normal':('e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e',2506245,'grass_path_2_nor_gl_2k.jpg')}
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve()
 need(receipt==web/STAGE_RECEIPT and pin==STAGE_SHA and sha(receipt)==pin,'independently finalized exact R54 stage SHA')
 r=json.loads(receipt.read_text())
 old=prior_stage(web,web/'parallel-full-stage-receipt-r48.json')
 need(r.get('schema')=='vc-r54-private-parallel-integrated-hd-stage/1' and r.get('route')==ROUTE and r.get('private') is True and r.get('public') is False and r.get('browser') is False and r.get('new_native_export') is False and r.get('native_identity_unchanged') is True and r.get('prior_stage_sha256')==PRIOR_STAGE and r.get('native_pack')==old['pack'] and r.get('native_manifest_sha256')==EXACT_MANIFEST_SHA,'exact inherited R48+R46 native pack and additive scope')
 items=r.get('added');need(isinstance(items,dict) and len(items)==19 and r.get('inherited_hardlink_verified') is True and exact_full_rows(r.get('hd_assets') or [],{**WALL,**GROUND}) and ROUTE in items and 'runtime/hd-material-sources-r54.mjs' in items and 'runtime/hd-runtime-pins-r54.mjs' in items and 'runtime/parallel-ground-r53.mjs' in items and 'runtime/compatibility-parallel-warden-hall-r53.mjs' in items and 'runtime/parallel-hardware-lighting-r54.mjs' in items,'required integrated R54 source files')
 for n,q in items.items():
  f=web/n
  need(f.resolve().is_relative_to(web) and not f.is_symlink() and f.is_file() and f.stat().st_size==q['bytes'] and sha(f)==q['sha256'],'exact R54 stage addition '+n)
 for role,(sh,size,name) in {**WALL,**GROUND}.items():
  path='assets/hd-material-r54/'+name
  need(path in items and items[path]['sha256']==sh and items[path]['bytes']==size,'official unscaled 2K original source '+role)
 page=(web/ROUTE).read_text()
 one=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',page)
 need(len(one)==1,'R54 direct route one exact native boot config')
 cfg=json.loads(one[0]);pk=old['pack']
 need(cfg.get('mainPack')==pk['path'] and cfg.get('executable')=='frontier-parallel-r46' and cfg.get('fileSizes',{}).get(pk['path'])==pk['bytes'] and 'engine.startGame(' not in page and 'r54' in page,'no stale/implicit game boot')
 return {**old,'stage_receipt_sha256':pin,'prior_stage_receipt_sha256':PRIOR_STAGE,'route':ROUTE,'full_additions':len(items),'exact_hd_originals':len(WALL)+len(GROUND)}
def finite_number(x):return type(x) in (int,float) and math.isfinite(x)
def exact_full_rows(rows,pins):
 if not isinstance(rows,list) or len(rows)!=len(pins):return False
 found={}
 for x in rows:
  if not isinstance(x,dict) or x.get('role') in found:return False
  role=x.get('role')
  if role not in pins:return False
  d,n,name=pins[role]
  if x.get('sha256')!=d or x.get('bytes')!=n or x.get('file')!='hd-material-r54/'+name or x.get('width')!=2048 or x.get('height')!=2048 or x.get('sourceDimensions')!=[2048,2048] or x.get('derived') is not False or x.get('officialSha256')!=d:return False
  found[role]=x
 return set(found)==set(pins)
def pin_scope(q,pins):
 return bool(isinstance(q,dict) and q.get('profile')=='vc-r54-real-cc0-photo-hd/1' and q.get('actualRuntimeDecoded') is True and q.get('actualExactByteIdentity') is True and q.get('actualSourceDimensionsVerified') is True and q.get('higherResolutionMapSourceNotUpscaled') is True and q.get('preset')=='full' and q.get('actualImageDimensions')==[[2048,2048]]*len(pins) and exact_full_rows(q.get('sourceRows'),pins))
def pose(row):
 return {'id':row['id'],'key':row['key'],'world':row['actualWorld'],'yaw':row['actualYaw'],'centerNdc':row['actualViewportCenter'][:2]}
def fit_ok(f,row,src,scale):
 return bool(isinstance(f,dict) and f.get('ok') is True and f.get('sourceSha')==src and f.get('maskCells')==60 and f.get('nativeWorld')==row.get('actualWorld') and f.get('nativeYaw')==row.get('actualYaw') and f.get('uniformScale')==scale and f.get('exactNativePose') is True and f.get('currentNativeMask') is True and f.get('nativeMutation') is False and f.get('failedPieceCount')==0 and f.get('triangleFallbackFailed')==0 and type(f.get('pieceCount')) is int and f['pieceCount']>0 and (f.get('pieceChecks')==f.get('pieceCount')))
def old_hall(d):
 out={}
 for x in rr(d).get('rendered',[]):
  q=x.get('actualR45SixKeepCourt') or {};f=q.get('fit') or {}
  if x.get('key')=='settlement:town_center' and x.get('assetSha')==OLD_KEEP and x.get('triangles')==8570 and on_screen(d,x) and q.get('actualOriginalMapsRetained') is True and fit_ok(f,x,OLD_KEEP,1.6):
   out[x['id']]={'pose':pose(x),'fit':f,'source':OLD_KEEP}
 return out
def hall_scope(d):
 out={};r=rr(d);rows=r.get('actualR53ExistingWardenHall') or {}
 for x in r.get('rendered',[]):
  q=x.get('actualR53ExistingWardenHall') or {};f=q.get('actualCurrentNativeFit') or {};hd=q.get('actualHdStoneOverride') or {}
  if not (x.get('key')=='settlement:town_center' and x.get('assetSha')==HALL and x.get('triangles')==4158 and on_screen(d,x) and q.get('profile')==HALL_PROFILE and q.get('geometrySourceSHA')==HALL and q.get('reusedExistingFourPlayerAuthoredGeometry') is True and q.get('authoredSourceTriangles')==4158 and q.get('authoredSourceMaterialBatches')==7 and q.get('archedApertures')==27 and q.get('deepJambs')==50 and q.get('volumetricTimberBeams')==40 and q.get('attachedBartizans')==2 and q.get('merlons')==18 and q.get('uniformScale')==.84 and q.get('actualFitNotYetWitnessed') is False and q.get('actualNativeProfile')==PROFILE and q.get('actualNativeGeometry')==GEOMETRY and q.get('actualNativeModel')==MODEL and q.get('actualKeepId')==x['id'] and fit_ok(f,x,HALL,.84) and q.get('otherDonorBandsUnchanged') is True and q.get('nativeMutation') is False):continue
  if x['id'] not in rows.get('actualAdmittedKeepIds',[]) or not any(v=={'id':x['id'],**q} for v in rows.get('actualSourceRows',[])):continue
  # Seven material batches; only the two compatible stone bands may have the
  # shared HD originals. Never advertise the other five as HD.
  donor=q.get('exactDonorRows') or [];bands={v.get('band'):v for v in donor if isinstance(v,dict)}
  if len(donor)!=7 or len(bands)!=7 or not {'stone','dressed'}<=set(bands) or not all(v.get('originalTextureObjectIdentity') is True and not v.get('actualVerifiedHd') for k,v in bands.items() if k not in ('stone','dressed')):continue
  if not (hd.get('actualRuntimePinnedBytesAndDecode') is True and hd.get('notUpscaled') is True and hd.get('actualDecodedDimensions')==[2048,2048] and exact_full_rows(hd.get('pins'),WALL) and pin_scope(hd.get('canonicalProof'),WALL) and q.get('additionalTextureObjects')==3 and all(bands[b].get('actualVerifiedHd')==hd and bands[b].get('sourcePbr') is True and bands[b].get('originalTextureObjectIdentity') is False for b in ['stone','dressed'])):continue
  # Actual clone material identity is separately tested by current render
  # loop, not merely the template build/decoder.
  live=q.get('actualHDLiveMaterialBindings') or []
  lv={v.get('band'):v for v in live if isinstance(v,dict)}
  if q.get('actualHDLiveMaterialBindingsExact') is not True or len(live)!=2 or set(lv)!={'stone','dressed'}:continue
  if not all(v.get('actualLiveNodeMaterialIdentity') is True and v.get('triangles')==bands[k].get('triangles') and isinstance(v.get('actualMaps'),list) and len(v['actualMaps'])==3 and all(m.get('sha256')==sh and m.get('height')==m.get('width')==2048 and m.get('textureBoundToLiveMaterial') is True for m,sh in zip(v['actualMaps'],[WALL[r][0] for r in ('fort_wall_diff','fort_wall_normal','fort_wall_arm')])) for k,v in lv.items()):continue
  out[x['id']]={'pose':pose(x),'fit':f,'source':HALL,'stone_hd':hd,'live_bindings':live,'donor_band_triangles':{b:v.get('triangles') for b,v in bands.items()}}
 return out
def terrain_scope(d):
 r=rr(d);a=(d.get('presentation') or {}).get('authority') or {};q=((r.get('actualR41SixArt') or {}).get('ground') or {}).get('actualR53ParallelGround') or {}
 if not (q.get('nativeProfile')==PROFILE and q.get('nativeModel')==MODEL and q.get('nativeGeometry')==GEOMETRY and q.get('actualCurrentRoadCells')==a.get('nativeCurrentRoadCells') and q.get('currentRoadVertices')==a.get('nativeCurrentRoadCells',-1)*7 and q.get('actualFeatheredBoundaryVertices',0)>0 and q.get('photoUvWarpVertices',0)>0 and all(q.get(k) is True for k in ['exactNativeFanRetained','onlyCurrentReservedRoadPainted','nativeFogRetained','noNewRoadGeometry','existingPhotoAndNormalSamplerCountUnchanged','textureDomainChangedOnlyForKnownLand']) and all(q.get(k)==0 for k in ['addedTriangles','addedMaterialGroups','addedDrawCalls','addedSamplers'])):return {}
 return q
def ground_scope(d):
 q=rr(d).get('actualR54HdGround') or {}
 # Exact original dimensions and digest at decode; separately observe that the
 # material objects used by this specific active scene reference those maps.
 if not (pin_scope(q,GROUND) and q.get('requestedPreset')==q.get('activePreset')=='full' and q.get('actualAllMaterialBindings') is True and q.get('nativeMutation') is False and q.get('roadUsesMeadowPigmentNotSeparatePhoto') is True):return {}
 rows=q.get('actualMaterialBindings')
 if not isinstance(rows,list) or len(rows)!=4:return {}
 found=set();expected={'meadow_diff':{(0,'map'),(3,'map')},'earth_diff':{(2,'map'),(5,'map')},'meadow_normal':{(0,'normalMap')},'earth_normal':{(2,'normalMap')}}
 for b in rows:
  role=b.get('role')
  if role not in GROUND or role in found:return {}
  if b.get('sha256')!=GROUND[role][0] or b.get('width')!=2048 or b.get('height')!=2048 or not isinstance(b.get('consumers'),list) or len(b['consumers'])!=len(expected[role]) or not all(c.get('actualTextureObjectIdentity') is True for c in b['consumers']) or {(c.get('materialIndex'),c.get('property')) for c in b['consumers']}!=expected[role]:return {}
  found.add(role)
 return q if found==set(GROUND) else {}
def framebuffer_scope(d):
 r=rr(d);q=r.get('actualR54HardwareLighting') or {};el=(d.get('elements') or {}).get('canvas') or {}
 physical=q.get('framebuffer')
 if not (q.get('profile')=='r54-hardware-static-shadow-and-anisotropic-sampling/1' and q.get('actualLogicalViewport')==list(EXPECTED_VIEW) and el.get('width')==EXPECTED_VIEW[0] and el.get('height')==EXPECTED_VIEW[1] and el.get('rect')==[0,0,*EXPECTED_VIEW] and physical==list(EXPECTED_VIEW) and q.get('nativeMutation') is False and q.get('currentNativeScopeOnly') is True and q.get('hardwarePerformanceUnverified') is True):return {}
 # Forced SwiftShader must not accidentally acquire an actual hardware claim.
 if q.get('hardwareConfirmed') is True:return {}
 return {'framebuffer':physical,'canvasBacking':[el['width'],el['height']],'canvasCss':el['rect'][2:4],'actualSoftwareRenderer':q.get('softwareConfirmed') is True,'hardwareConfirmed':False,'staticHardwareShadowPassNotQualified':True,'hardwareLighting':q}
def frame_gate(d,pack):
 return bool(native_frame(d,pack) and framebuffer_scope(d))
def complete_scope(d):
 return bool(hall_scope(d) and ground_scope(d) and terrain_scope(d))
def art_signature(d):
 return {'hall':hall_scope(d),'ground':ground_scope(d),'terrain':terrain_scope(d),'frame':framebuffer_scope(d)}
def bracket(a,b,pack):
 live=pack==EXACT_PACK_SHA and stable_current(a,b,frame_gate)
 av,bv=rr(a),rr(b)
 static_keys=['actualNativeGeometry','actualNativeModel','actualKnownCells','actualCurrentCells','actualTerrainTriangles','actualNativeCurrentRoadCells','actualNativeKnownBlockedHighlandCells','actualNativeCurrentBlockedHighlandCells']
 live=bool(live and all(av.get(k)==bv.get(k) for k in static_keys))
 aa,bb=art_signature(a),art_signature(b)
 keeps={i:q for i,q in aa['hall'].items() if q==bb['hall'].get(i)} if live else {}
 grounds=bool(live and aa['ground'] and bb['ground'] and aa['ground'].get('sourceRows')==bb['ground'].get('sourceRows') and aa['ground'].get('actualMaterialBindings')==bb['ground'].get('actualMaterialBindings'))
 terrain=bool(live and aa['terrain'] and bb['terrain'] and aa['terrain'].get('actualCurrentRoadCells')==bb['terrain'].get('actualCurrentRoadCells') and aa['terrain'].get('actualFeatheredBoundaryVertices')==bb['terrain'].get('actualFeatheredBoundaryVertices'))
 return {'pass':bool(live and keeps and grounds and terrain),'partial':bool(live and (keeps or grounds and terrain)), 'same_camera_exact_current_bracket':live,
  'exact_same_snapshot':bool(live and av['sequence']==bv['sequence'] and av['tick']==bv['tick']),'keeps':keeps,'hd_ground_bound':grounds,'new_terrain_bound':terrain,'before_scope':aa,'after_scope':bb}
def png_size(path):
 with Path(path).open('rb') as f:b=f.read(24)
 return tuple(struct.unpack('>II',b[16:24])) if b[:8]==b'\x89PNG\r\n\x1a\n' and len(b)==24 else ()
def baseline_load(path,pin):
 need(path is not None and pin==BASELINE and sha(path)==BASELINE,'root selected exact real prior R46 receipt SHA');q=json.loads(path.read_text())
 need(q.get('schema')=='vc-r46-parallel-web-browser-smoke/1' and q.get('elapsed_seconds')==98.511 and q.get('pass') is True and q.get('native_pass') is True and q.get('visual_pass') is True and q.get('pack_single_request_exact') is True and q.get('pack_single_request_final') is True and not q.get('nonlocal_requests') and q['stage']['stage_receipt_sha256']==BASE_STAGE and q['stage']['manifest_sha256']==EXACT_MANIFEST_SHA and q['stage']['pack']['sha256']==EXACT_PACK_SHA,'real complete prior R46 native/pack proof')
 a,b=q['preview_before'],q['preview_after']
 need(stable_current(a,b,native_frame) and q['visual_bracket']['same_camera_and_current_static_scope'],'genuine prior same-camera native current bracket')
 img=q['actual_game_screenshot'];raw=q['raw_actual_capture'];need(img['path']==Path(img['path']).name and img['sha256']==raw['sha256']==BASE_IMG and img['bytes']==raw['bytes'],'genuine prior PNG')
 p=path.parent/img['path'];need(sha(p)==BASE_IMG and p.stat().st_size==img['bytes'] and png_size(p)==OLD_VIEW,'exact prior PNG full bytes and original raster')
 ca,cb=old_hall(a),old_hall(b);keeps={i:v for i,v in ca.items() if v==cb.get(i)}
 need(keeps,'prior stable on-screen keep/source/native mask')
 return {'receiptSha':pin,'pngSha':BASE_IMG,'png':str(p),'camera':rr(a)['actualCamera'],'keeps':keeps,'raster':list(OLD_VIEW),'canvasBacking':[a['elements']['canvas']['width'],a['elements']['canvas']['height']],'ticks':[rr(a)['tick'],rr(b)['tick']]}
def compare_baseline(base,a,b,proof):
 if not base or not proof['same_camera_exact_current_bracket'] or base['camera']!=rr(a)['actualCamera'] or base['camera']!=rr(b)['actualCamera']:
  return {'eligible':False,'reason':'native camera mismatch or exact current bracket unavailable'}
 ids=[i for i,q in proof['keeps'].items() if q['pose']==base['keeps'].get(i,{}).get('pose') and q['fit']['maskCells']==base['keeps'][i]['fit']['maskCells']]
 return {'eligible':bool(ids),'matched_ids':ids,'baseline':base,'new_raster':list(EXPECTED_VIEW),'same_native_camera_and_keep_pose':bool(ids),'same_pixel_raster':False,'scope':'same exact native parallel geometry, camera, same on-screen keep ID/world/yaw/current 60-cell native mask; architecture source intentionally changed, original unscaled image rasters differ, ticks differ; no pixel-quality or phone-performance inference'}
def localized_crops(base,compare,newimage,out,proof):
 # Crop actual PNG bytes only, not redraw/resize/upscale. Same normalized
 # viewport coordinates tied to the same root keep projection, differing pixel
 # dimensions reported separately and preserved.
 if not compare.get('eligible'):return {}
 from PIL import Image
 i=sorted(compare['matched_ids'])[0];cx,cy=proof['keeps'][i]['pose']['centerNdc']
 x=(cx+1)/2;y=(1-cy)/2
 # Center/ground anchor + headroom for the new and old structure. Both crops
 # cover the same world-space orthographic view patch, not identical pixels.
 norm=[max(0,x-.13),max(0,y-.27),min(1,x+.13),min(1,y+.095)]
 def crop(p,name,expect):
  with Image.open(p) as im:
   need(im.size==expect,'actual crop source raster mismatch')
   w,h=im.size;box=[math.floor(norm[0]*w),math.floor(norm[1]*h),math.ceil(norm[2]*w),math.ceil(norm[3]*h)]
   f=out/name;im.crop(box).save(f,'PNG')
   return {'path':name,'sha256':sha(f),'bytes':f.stat().st_size,'original_raster':[w,h],'crop_box':box,'crop_raster':[box[2]-box[0],box[3]-box[1]],'source_sha256':sha(p)}
 return {'kind':'unscaled actual image crops; same normalized viewport patch, different original raster; not a second render','id':i,'normalized_view_rect':norm,
 'before':crop(Path(base['png']),'r46-actual-before-keep-crop.png',OLD_VIEW),'after':crop(newimage,'r54-actual-after-keep-crop.png',EXPECTED_VIEW)}
