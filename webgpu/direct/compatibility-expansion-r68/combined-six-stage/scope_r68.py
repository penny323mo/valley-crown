"""Exact R68 stage with the actual R63 gesture evidence and R67 optional art witness."""
from pathlib import Path
import json
from package_r68 import HERE,STAGE,BASE,RECEIPT,ROUTE,inventory,sha
import scope_r66 as old
from scope_r66 import PROFILE,GEOMETRY,MODEL,MODE,native_gate,strict_visual_gate,bracket,trusted,baseline_load,compare_baseline,complete_scope,art_signature,EXPECTED_VIEW,localized_crops
from r54_scope_gate import pose,fit_ok,on_screen
STAGE_RECEIPT=RECEIPT
STAGE_SHA='d5b80159fa7dedd3695d83e621e65ec49d7f8b614522e85aca85e9dd9b7c5ab3'
HALL=old.HALL
def exact_stage(web,receipt,pin):
 web=web.resolve();receipt=receipt.resolve()
 assert web==STAGE and receipt==web/RECEIPT and pin==STAGE_SHA==sha(receipt)
 r=json.loads(receipt.read_text());parent=old.exact_stage(BASE,BASE/old.STAGE_RECEIPT,old.STAGE_SHA)
 assert r['native_pack']==parent['pack'] and r['native_manifest_sha256']==parent['manifest_sha256'] and r['private'] and not r['public'] and r['route']==ROUTE and r['architecture_preset']=='balanced' and not r['architecture_full_profile_installed'] and r['trusted_preview_open_direct_input']
 m=HERE/'stage-manifest-r68.json';assert sha(m)==r['stage_manifest_sha256']
 expected=json.loads(m.read_text());actual=inventory(web);actual.pop(RECEIPT);assert expected==actual
 inherited=inventory(BASE);assert len(inherited)==r['inherited_files'] and all(actual[n]==v and (BASE/n).stat().st_ino==(STAGE/n).stat().st_ino for n,v in inherited.items())
 assert {n:v for n,v in actual.items() if n not in inherited}==r['added']
 return {**parent,'stage_receipt_sha256':pin,'stage_manifest_sha256':r['stage_manifest_sha256'],'prior_stage_receipt_sha256':old.STAGE_SHA,'route':ROUTE,'new_visual_asset_transfer_bytes':r['new_plaster_transfer_bytes'],'architecture_preset':'balanced'}
def frame_gate(d,pack):
 if not old.frame_gate(d,pack):return False
 h=d['presentation'];i=h.get('interaction') or {};intent=i.get('previewOpenIntent') or {};p=h.get('previewAttempt') or {}
 return bool(h.get('trustedPreviewOpenDirectInput') is True and i.get('enabled') is True and i.get('ready') is True and intent.get('trustedPreviewOpen') is True and intent.get('armedCurrentFrame') is True and intent.get('suspended') is False and intent.get('session')==h.get('session') and intent.get('epoch')==p.get('epoch')==i.get('armedEpoch') and trusted(d,'vc-r46-parallel-preview') and not any(x.get('id')=='vc-r46-parallel-input-mode' for x in d.get('touches',[])))
def architecture_evidence(d,pack):
 if not frame_gate(d,pack):return {}
 r=d['presentation']['renderer'];out={}
 pins={}
 for path in ('architecture-r66','architecture-r67'):pins.update(json.loads((STAGE/'assets'/path/'SOURCE-CREDITS.json').read_text())['selected'])
 for x in r.get('rendered',[]):
  q=x.get('actualR53ExistingWardenHall') or {};f=q.get('actualCurrentNativeFit') or {};art=q.get('actualR67Architecture') or {}
  if not(x.get('assetSha')==HALL and x.get('triangles')==4158 and x.get('centerOnScreen') is True and on_screen(d,x) and fit_ok(f,x,HALL,.84) and art.get('profile')=='vc-r67-original-architecture-pbr/1' and art.get('currentNativeGeometryUnchanged') is True):continue
  bands={}
  for b in art.get('rows',[]):
   name=b.get('band')
   if name not in ('timber','roof','daub') or b.get('actualLiveTextureIdentity') is not True or b.get('preset')!='balanced' or b.get('actualWidths')!=[2048,1024,1024] or b.get('originalDonorWidths')!=[256,128,64] or name not in art['actualBoundBands']:continue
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
 if not a or not b:return {}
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
 result=old.compare_and_crop(before,after,architecture,new_png,out)
 if result.get('eligible'):
  current=out/result['after']['path'];new=out/'actual-r68-keep-after.png'
  assert not new.exists();current.rename(new);result['after']['path']=new.name
 return result
