"""Exact R66 stage and optional actual architecture evidence; no gameplay gate additions."""
from pathlib import Path
import json,math
from stage import HERE,STAGE,BASE,RECEIPT,ROUTE,inventory,sha
import scope_r63 as old
from scope_r63 import PROFILE,GEOMETRY,MODEL,MODE,native_gate,frame_gate,strict_visual_gate,bracket,trusted,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops
from r54_scope_gate import pose,fit_ok,on_screen,hall_scope,png_size
STAGE_RECEIPT=RECEIPT
STAGE_SHA='92c8bbf13785f6837de83ceb080c5bf2817ac2bbb5fad37fcd988b88b232c499'
HALL='5ea0054dafa7f3de80757499161b4851578ccc9eab8ce7e165a59b9fe05bb40c'
BASE_RECEIPT=Path('/tmp/vc-r58-six-activation-smoke/receipt.json')
BASE_PIN='179782ef3e25f48bb50b122dfe97e87bedcf3771e9e7a96d0a958e77596a5271'
BASE_PNG_PIN='5daa2a19b2ae2c3c53cd4f1e6056c54e11a0a6b67e43dca3be006906d2d66f37'
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve()
 assert web==STAGE and receipt==web/RECEIPT and pin==STAGE_SHA==sha(receipt),'exact R66 immutable stage receipt'
 r=json.loads(receipt.read_text());parent=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA)
 assert r['native_pack']==parent['pack'] and r['native_manifest_sha256']==parent['manifest_sha256'] and r['private'] and not r['public'] and r['route']==ROUTE and r['architecture_preset']=='balanced' and not r['architecture_full_profile_installed']
 m=HERE/'stage-manifest-r66.json';assert sha(m)==r['stage_manifest_sha256']
 expected=json.loads(m.read_text());actual=inventory(web);actual.pop(RECEIPT);assert expected==actual
 return {**parent,'stage_receipt_sha256':pin,'stage_manifest_sha256':r['stage_manifest_sha256'],'prior_stage_receipt_sha256':old.STAGE_SHA,'route':ROUTE,'new_visual_asset_transfer_bytes':8057672,'architecture_preset':'balanced'}
def architecture_evidence(d,pack):
 # Optional source binding witness: never involved in readiness/touch/movement.
 if not frame_gate(d,pack):return {}
 r=d['presentation']['renderer'];out={}
 pins=json.loads((STAGE/'assets/architecture-r66/SOURCE-CREDITS.json').read_text())['selected']
 for x in r.get('rendered',[]):
  q=x.get('actualR53ExistingWardenHall') or {};f=q.get('actualCurrentNativeFit') or {};art=q.get('actualR66Architecture') or {}
  if not(x.get('assetSha')==HALL and x.get('triangles')==4158 and x.get('centerOnScreen') is True and on_screen(d,x) and fit_ok(f,x,HALL,.84) and art.get('profile')=='vc-r66-original-architecture-pbr/1' and art.get('currentNativeGeometryUnchanged') is True):continue
  bands={}
  for b in art.get('rows',[]):
   name=b.get('band')
   if name not in ('timber','roof') or b.get('actualLiveTextureIdentity') is not True or b.get('preset')!='balanced' or b.get('actualWidths')!=[2048,1024,1024] or b.get('originalDonorWidths')!=[256,128,64] or name not in art['actualBoundBands']:continue
   rows=b.get('actualSourceRows');expected=pins[name+':balanced']
   if not isinstance(rows,list) or len(rows)!=3:continue
   if any(any(p.get(k)!=v.get(k) for k in ('file','role','sha256','bytes','width','height','derived')) for p,v in zip(rows,expected)):continue
   donor=next((v for v in q['exactDonorRows'] if v['band']==name),None)
   if not donor or donor['triangles']!=b.get('actualTriangles'):continue
   bands[name]={'actualWidths':b['actualWidths'],'originalDonorWidths':b['originalDonorWidths'],'sourceRows':rows,'triangles':b['actualTriangles']}
  if bands:out[x['id']]={'pose':pose(x),'fit':f,'source':HALL,'bands':bands}
 return out
def bracket_architecture(before,after,pack):
 a,b=architecture_evidence(before,pack),architecture_evidence(after,pack)
 A=before['presentation']['renderer'];B=after['presentation']['renderer']
 if not (A['session']==B['session'] and A['sequence']<=B['sequence'] and A['tick']<=B['tick'] and A['actualCamera']==B['actualCamera']):return {}
 out={}
 for i,x in a.items():
  y=b.get(i)
  if not y or x['pose']!=y['pose'] or x['source']!=y['source'] or x['fit']!=y['fit']:continue
  both={k:v for k,v in x['bands'].items() if y['bands'].get(k)==v}
  if both:out[i]={**x,'bands':both}
 return out
def compare_and_crop(before,after,architecture,new_png,out):
 """Only verified actual R58 source image; no matched camera/pose means no crop."""
 src=BASE_RECEIPT
 assert sha(src)==BASE_PIN
 old=json.loads(src.read_text());old_img=src.parent/old['actual_localized_diagnostic_screenshot']['path']
 assert sha(old_img)==BASE_PNG_PIN and png_size(old_img)==EXPECTED_VIEW and png_size(new_png)==EXPECTED_VIEW
 assert old.get('localized_pass') is True and old['visual_bracket']['same_native_camera_current_readbacks'] is True
 ob,oa=old['preview_before'],old['preview_after'];h1,h2=hall_scope(ob),hall_scope(oa)
 cam=ob['presentation']['renderer']['actualCamera']
 samecam=cam==oa['presentation']['renderer']['actualCamera']==before['presentation']['renderer']['actualCamera']==after['presentation']['renderer']['actualCamera']
 matched=[i for i,x in architecture.items() if samecam and i in h1 and h1[i]==h2.get(i) and h1[i]['pose']==x['pose'] and h1[i]['source']==x['source'] and h1[i]['fit']==x['fit']]
 if not matched:return {'eligible':False,'reason':'no exact same-camera/raster/current-keep source and pose match; actual new screenshot only','same_camera':samecam,'old_pose':{i:x['pose'] for i,x in h1.items()},'new_pose':{i:x['pose'] for i,x in architecture.items()}}
 i=sorted(matched)[0];cx,cy=architecture[i]['pose']['centerNdc'];x=(cx+1)/2;y=(1-cy)/2;w,h=EXPECTED_VIEW
 box=[math.floor(max(0,x-.13)*w),math.floor(max(0,y-.27)*h),math.ceil(min(1,x+.13)*w),math.ceil(min(1,y+.095)*h)]
 from PIL import Image
 def crop(src,name):
  p=out/name
  with Image.open(src) as im:im.crop(box).save(p)
  return {'path':name,'sha256':sha(p),'source_sha256':sha(src),'crop_box':box,'original_raster':list(EXPECTED_VIEW)}
 return {'eligible':True,'scope':'actual unscaled screenshot crops of same native keep, camera, geometry/source and raster; material band identities verified, exact ticks differ, no phone or objective visual quality claim','keep':i,'bands':list(architecture[i]['bands']),'before':crop(old_img,'actual-r58-keep-before.png'),'after':crop(new_png,'actual-r66-keep-after.png')}
