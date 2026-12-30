"""Future explicit local physical stage; no network. Never invoked in dry lane."""
import argparse,hashlib,json,shutil
from pathlib import Path
from generate import pin,need
from virtual_private_stage import verify_routes
def execute(dry,source_sha,original_stage,out):
 physical,parts,r=verify_routes(dry,source_sha,original_stage)
 need(not out.exists() and out.parent.is_dir() and not out.resolve().is_relative_to(original_stage.resolve()),'fresh independent stage')
 total=sum(v['bytes'] for _,v in physical.values())+sum(v['bytes'] for _,v in parts.values())
 need(shutil.disk_usage(out.parent).free>=total+32*1024*1024,'exact physical stage disk guard')
 out.mkdir()
 for n,(p,v) in physical.items():
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);need(pin(q)==v,'exact physical companion copy')
 h=hashlib.sha256();offset=0
 for n,(p,row) in sorted(parts.items(),key=lambda x:x[1][1]['index']):
  need(row['offset']==offset,'exact ordered PCK offset')
  with p.open('rb') as f:f.seek(offset);b=f.read(row['bytes'])
  need(len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],'exact original PCK range')
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:f.write(b)
  need(pin(q)=={'bytes':row['bytes'],'sha256':row['sha256']},'exact physical part');h.update(b);offset+=len(b)
 need(h.hexdigest()==r['original_pack']['sha256'] and offset==r['original_pack']['bytes'],'actual original whole PCK byte coverage')
 files={q.relative_to(out).as_posix():pin(q) for q in sorted(out.rglob('*')) if q.is_file()}
 need(set(files)==set(physical)|set(parts) and all(v['bytes']<100*1024*1024 for v in files.values()) and all(files[n]['bytes']<=8*1024*1024 for n in parts),'exact stage closure and size caps')
 z={'schema':'vc-r103-actual-private-native-multipart-stage/1','source_receipt_sha256':source_sha,'original_stage_sha256':r['source_stage_sha256'],'actual_original_whole_pack_sha256':h.hexdigest(),'actual_original_pack_bytes':offset,'actual_chunks_written':len(parts),'actual_full_pck_file_present':False,'actual_browser':False,'actual_runtime':False,'public':False,'entry':r['entry'],'stable_entry':'index.html','files':files}
 with (out/'stage-receipt.json').open('x') as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
 return {k:v for k,v in z.items() if k!='files'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dry',type=Path,required=True);p.add_argument('--source-sha',required=True);p.add_argument('--original-stage',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--actual-materialize-private-stage',action='store_true');a=p.parse_args()
 need(a.actual_materialize_private_stage,'explicit future local binary stage creation required')
 print(json.dumps(execute(a.dry,a.source_sha,a.original_stage,a.out),indent=2))
