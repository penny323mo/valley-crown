"""Independent exact R78 stage and current actual rendered environment witness."""
from pathlib import Path
import json,math
from package_r82 import BASE,BASE_PIN,ROUTE,RECEIPT,inventory,sha,row
import scope_r78 as old
from scope_r75 import PROFILE,GEOMETRY,MODEL,MODE,native_gate,frame_gate,strict_visual_gate,bracket,trusted,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops,architecture_evidence,bracket_architecture
from scope_r66 import BASE_RECEIPT,BASE_PIN as IMAGE_BASE_PIN,BASE_PNG_PIN
from r54_scope_gate import png_size
STAGE_RECEIPT=RECEIPT
STAGE_PIN='14e2ecce00ba0b73a184cf7c388c1c0a458b4332ff5529c84359c23ef7dcba33'
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve();assert receipt==web/RECEIPT and pin==STAGE_PIN==sha(receipt)
 r=json.loads(receipt.read_text());assert r['schema']=='vc-r82-private-six-landscape-depth-stage/1' and r['private'] is True and r['public'] is False and r['browser'] is False and r['new_native_export'] is False and r['native_authority_unchanged'] is True and r['route']==ROUTE and r['prior_r78_stage_sha256']==BASE_PIN
 parent=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,BASE_PIN)
 assert r['native_pack']==parent['pack'] and r['native_manifest_sha256']==parent['manifest_sha256'] and r['semanticInputProfile']==parent['semanticInputProfile'] and r['native_proof_sha256']==parent['target_native_proof_sha256'] and r['post_export_native_proof_sha256']==parent['post_export_native_proof_sha256']
 m=web.parent/'stage-manifest-r82.json';assert sha(m)==r['stage_manifest_sha256'];expected=json.loads(m.read_text());actual=inventory(web);actual.pop(RECEIPT);assert actual==expected
 assert inventory(web.parent/'evidence')==r['evidence']
 inherited={k:v for k,v in actual.items() if k not in r['added']};assert len(inherited)==r['inherited_files'] and all(row(BASE/k)==v and (BASE/k).stat().st_ino==(web/k).stat().st_ino and (BASE/k).stat().st_dev==(web/k).stat().st_dev for k,v in inherited.items()) and all(actual[k]==v for k,v in r['added'].items())
 assert list(web.glob('*.pck'))==[web/parent['pack']['path']] and list(web.glob('*.html'))==[web/ROUTE]
 assert row(web/parent['pack']['path'])=={'bytes':parent['pack']['bytes'],'sha256':parent['pack']['sha256']} and sha(web/'parallel-pilot-manifest-r75.json')==parent['manifest_sha256']
 return {**parent,'stage_receipt_sha256':pin,'prior_stage_receipt_sha256':BASE_PIN,'stage_manifest_sha256':r['stage_manifest_sha256'],'route':ROUTE,'new_visual_asset_transfer_bytes':0}
def environment_evidence(d,pack):
 if not frame_gate(d,pack):return {}
 v=d['presentation']['renderer'];e=v.get('actualR82Environment') or {};ground=v.get('actualR54HdGround') or {};n=e.get('actualTufts')
 depth=(v.get('actualR41SixArt') or {}).get('ground',{}).get('actualR82LandscapeDepth') or {}
 if not(depth.get('profile')=='vc-r82-known-landscape-depth/1' and depth.get('actualCurrentVertices',0)>0 and depth.get('unknownGeometryAdded') is False and depth.get('nativeFogBytesUnchanged') is True and depth.get('nativeTerrainTypesUnchanged') is True and depth.get('nativeCameraUnchanged') is True and depth.get('newTriangles')==0 and depth.get('newDrawCalls')==0):return {}
 if not(e.get('profile')=='vc-r82-six-current-meadow-clumps/1' and e.get('status')=='actual-current-decorative-meadow-bound' and e.get('session')==v.get('session') and type(n) is int and 0<n<=288 and e.get('actualTriangles')==n*24 and e.get('maxTriangles')==6912 and e.get('drawBatches')==1 and e.get('additionalTextureObjects')==e.get('additionalTransferBytes')==0 and e.get('sharedOriginalDiffuseSHA')=='8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113' and e.get('actualSharedOriginalTextureIdentity') is True and e.get('actualCurrentPlainNonRoadOutsideStaticMasks') is True and e.get('nativeMutation') is False and e.get('collision') is False and e.get('minCurrentHexClearanceM',-1)>.01 and 0<e.get('maximumActualHeightM',1)<.4 and ground.get('actualRuntimeDecoded') is True and ground.get('actualAllMaterialBindings') is True):return {}
 return {**e,'actualR82LandscapeDepth':depth}
def bracket_environment(before,after,pack):
 a,b=environment_evidence(before,pack),environment_evidence(after,pack)
 if not a or not b:return {}
 A=before['presentation']['renderer'];B=after['presentation']['renderer']
 if not(A['session']==B['session'] and A['sequence']<=B['sequence'] and A['tick']<=B['tick'] and A['actualCamera']==B['actualCamera'] and all(A.get(k)==B.get(k) for k in ('actualKnownCells','actualCurrentCells','actualNativeCurrentRoadCells'))):return {}
 keys=('actualTufts','actualForestEdgeTufts','actualRoadVergeTufts','actualTriangles','sharedOriginalDiffuseSHA','minCurrentHexClearanceM','maximumActualHeightM')
 if not all(a.get(k)==b.get(k) for k in keys):return {}
 return {'scope':'actual current rendered environment binding in both exact frame readbacks; same camera and count/clearance; not claimed pixel-identical layout or phone hardware','before_stamp':{k:A[k] for k in ('session','sequence','tick')},'after_stamp':{k:B[k] for k in ('session','sequence','tick')},'actual_same_camera':True,'actual_instance_receipt':{k:a[k] for k in keys},'exact_same_render_stamp':A['sequence']==B['sequence'] and A['tick']==B['tick']}
def compare_environment(before,after,new_png,out):
 src=BASE_RECEIPT;assert sha(src)==IMAGE_BASE_PIN
 baseline=json.loads(src.read_text());meta=baseline['actual_localized_diagnostic_screenshot'];old_png=src.parent/meta['path']
 assert sha(old_png)==BASE_PNG_PIN and png_size(old_png)==EXPECTED_VIEW and png_size(new_png)==EXPECTED_VIEW and baseline['localized_pass'] is True
 ob,oa=baseline['preview_before'],baseline['preview_after']
 def rr(d):return d['presentation']['renderer']
 cam=rr(ob)['actualCamera'];samecam=all(rr(x)['actualCamera']==cam for x in (oa,before,after))
 def stocks(d):
  return {x['id']:{'world':x['actualWorld'],'yaw':x['actualYaw'],'mask':x['stockFit']['maskSignature'],'center':x['actualViewportCenter'][:2],'source':x['assetSha']} for x in rr(d)['rendered'] if x['key']=='stock:1' and x['centerOnScreen'] and (x.get('stockFit') or {}).get('ok') is True}
 A,B,C,D=map(stocks,(ob,oa,before,after));keys=('world','yaw','mask','center')
 match=[i for i,a in A.items() if samecam and i in B and i in C and i in D and all(a[k]==x[i][k] for k in keys for x in (B,C,D))]
 if not match:return {'eligible':False,'reason':'no exact same camera/raster/current native woodland pose/mask; current actual screenshot only','same_camera':samecam}
 i=sorted(match)[0];cx,cy=C[i]['center'];x=(cx+1)/2;y=(1-cy)/2;w,h=EXPECTED_VIEW
 box=[math.floor(max(0,x-.18)*w),math.floor(max(0,y-.18)*h),math.ceil(min(1,x+.18)*w),math.ceil(min(1,y+.20)*h)]
 from PIL import Image
 def crop(src,name):
  p=out/name
  with Image.open(src) as im:im.crop(box).save(p)
  return {'path':name,'sha256':sha(p),'source_sha256':sha(src),'crop_box':box,'original_raster':list(EXPECTED_VIEW)}
 return {'eligible':True,'scope':'actual unscaled same native woodland pose/mask and camera viewport crops; tree source may differ, native time and fog not claimed identical','stock':i,'old_tree_source':A[i]['source'],'new_tree_source':C[i]['source'],'before':crop(old_png,'actual-r58-woodland-pasture-before.png'),'after':crop(new_png,'actual-r82-woodland-pasture-after.png')}
