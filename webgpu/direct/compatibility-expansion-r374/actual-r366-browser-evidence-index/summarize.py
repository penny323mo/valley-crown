"""Create a compact verifiable source-control receipt from one FINAL actual browser witness.
Full original receipt and original PNG evidence are retained without rewriting."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r366-six-compact-barracks-spear-browser-proof';p=B/'receipt.json';x=json.loads(p.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
need(x['actual_browser_run'] and x['private'] and not x['public'] and not x['phone_verified'] and isinstance(x.get('elapsed_seconds'),(int,float)),'final actual browser once required')
need(x['pack_sha256']=='0660afd54c50a7a99081821f1bd5669b63834af573fc61b9f9c23364d0851cc9' and x['source_sha256']=='d8d7d45428fb4d9512064ba65d1345d4fe616d5a71d4b027f2cf77418f0c5d38' and x['import_sha256']=='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db','exact actual R366 source/import/export identity')
flags={k:v for k,v in x.items() if k.startswith('actual_') and type(v) is bool}
raster={}
for key,v in x.items():
 if isinstance(v,dict) and isinstance(v.get('path'),str) and v['path'].endswith('.png') and v.get('sha256'):
  f=B/v['path']
  need(f.is_file() and sha(f)==v['sha256'],'original PNG '+key)
  raster[key]={k:w for k,w in v.items() if k in ('path','sha256','raster','actual_pixels','qualified','actual_native_tick','actual_native_tick_bracket')}
summary={'schema':'vc-r374-r366-final-browser-evidence-index/1','actual_full_receipt_sha256':sha(p),'actual_full_receipt_bytes':p.stat().st_size,'actual_full_receipt_preserved':True,'actual_browser_run_once':True,'source_sha256':x['source_sha256'],'import_sha256':x['import_sha256'],'export_sha256':x['export_sha256'],'pack_sha256':x['pack_sha256'],'stage_sha256':x['stage_sha256'],'pass':x['pass'],'failure':x['failure'],'blocked_phase':x['blocked_phase'],'elapsed_seconds':x['elapsed_seconds'],'art_and_gameplay_flags':flags,'actual_paid_site_exact':x.get('actual_r312_paid_site_event_time'),'actual_training_source_normal_fee':x.get('actual_training_source_normal_fee'),'actual_training_net_bank_delta':x.get('actual_training_net_bank_delta'),'actual_native_before_training_bank':x.get('actual_native_before_training_bank'),'actual_training_after_inspection_bank':x.get('actual_training_after_inspection_bank'),'actual_native_barracks_masonry_hold':x.get('actual_paid_barracks_masonry_HOLD'),'actual_native_completed_site_inspection_pass':x.get('actual_authoritative_site_completion_pass'),'original_raster_receipts':raster,'browser_errors_count':len(x.get('errors',[])),'private':True,'public':False,'phone_verified':False}
for k in ('actual_completed_site_event_time','actual_new_spear_event_time_selection','actual_new_spear_visible_candidate','actual_move_down_diagnostic','actual_new_spear_move_pass','actual_new_spear_arrived'):
 v=x.get(k)
 if isinstance(v,(bool,int,str)):summary[k]=v
 elif isinstance(v,dict):summary[k]={a:b for a,b in v.items() if isinstance(b,(bool,int,float,str)) and len(str(b))<1000}
o=D/'summary.json';need(not o.exists(),'fresh exact receipt')
o.write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
print(sha(o),len(flags),len(raster),p.stat().st_size,x['pass'],x['failure'])
