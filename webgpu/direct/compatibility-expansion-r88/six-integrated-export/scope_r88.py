"""Exact new R88 stage; independent visible current render versus physical input readiness."""
from pathlib import Path
import json,sys
from package_r88 import ROOT,BASE_STAGE,BASE_STAGE_PIN,ROUTE,RECEIPT,MANIFEST,inventory,sha,row,audit_all
sys.path.insert(0,'/tmp/vc-r82-prep/six-environment-depth')
import scope_r82 as old
from scope_r82 import PROFILE,GEOMETRY,MODEL,MODE,native_gate,frame_gate,strict_visual_gate,bracket,trusted,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops,architecture_evidence,bracket_architecture,png_size
STAGE_RECEIPT=RECEIPT
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve();assert receipt==web/RECEIPT and sha(receipt)==pin
 r=json.loads(receipt.read_text());assert r['schema']=='vc-r88-private-six-integrated-native-first-stage/1' and r['private'] and not r['public'] and not r['browser'] and r['actual_new_pack_no_old_fallback'] and r['prior_r82_stage_sha256']==BASE_STAGE_PIN
 er,content,post,q,expected=audit_all()
 assert r['native_pack']['sha256']==er['pack_sha256'] and r['post_export_native_proof_sha256']==sha(post)
 m=web.parent/'stage-manifest-r88.json';assert sha(m)==r['stage_manifest_sha256'];actual=inventory(web);actual.pop(RECEIPT);assert actual==json.loads(m.read_text())
 assert inventory(web.parent/'evidence')==r['evidence'] and sha(web/MANIFEST)==r['native_manifest_sha256']
 inherited={k:v for k,v in actual.items() if k not in r['added']};assert len(inherited)==r['inherited_files'] and all(row(BASE_STAGE/k)==v for k,v in inherited.items())
 assert list(web.glob('*.pck'))==[web/r['native_pack']['path']] and list(web.glob('*.html'))==[web/ROUTE] and row(web/r['native_pack']['path'])=={'bytes':r['native_pack']['bytes'],'sha256':r['native_pack']['sha256']}
 return {'stage_receipt_sha256':pin,'manifest_sha256':r['native_manifest_sha256'],'pack':r['native_pack'],'route':ROUTE,'semanticInputProfile':r['semanticInputProfile'],'stage_manifest_sha256':r['stage_manifest_sha256'],'post_export_native_proof_sha256':r['post_export_native_proof_sha256']}
def visual_current(d,pack):
 # Genuine synchronous current displayed frame only, raw screenshot independent
 # of input gate and optional art pool. No hidden/native fallback screenshot.
 if not native_gate(d,pack):return False
 h=d['presentation'];v=h.get('renderer') or {};a=h.get('authority') or {};el=(d.get('elements') or {}).get('canvas') or {}
 return bool(h.get('previewOpen') and not h.get('previewFault') and trusted(d,'vc-r46-parallel-preview') and v.get('actualFrame') and v.get('backend')=='webgl2' and v.get('actualMapCount')==6 and v.get('actualNativeGeometry')==GEOMETRY and v.get('actualNativeModel')==MODEL and v.get('nativeMutation') is False and v.get('unknownGeometry') is False and v.get('session')==h.get('session') and v.get('sequence')==h.get('sequence') and v.get('tick')==h.get('tick') and v.get('actualKnownCells')==a.get('knownCells') and v.get('actualCurrentCells')==a.get('currentCells') and v.get('actualTerrainTriangles')==a.get('knownCells',-1)*6 and v.get('missing')==[] and v.get('rendered') and isinstance(v.get('actualCamera'),dict) and el.get('connected') is True and el.get('hidden') is False and el.get('visibility')=='visible' and el.get('width')==EXPECTED_VIEW[0] and el.get('height')==EXPECTED_VIEW[1])
def environment_evidence(d,pack):
 if not visual_current(d,pack):return {}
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
 # R86 actual camera may change. Do not crop mismatched older world pose.
 return {'eligible':False,'reason':'R88 tactical camera may differ from prior capture; current genuine image only, no same-camera claim'}
