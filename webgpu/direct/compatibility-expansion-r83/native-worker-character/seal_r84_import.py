import json,hashlib,struct,argparse
from pathlib import Path
from materialize_r84 import audit,rows,manifest,sha,pin,write,req,BASE
def seal(d,base):
 p=d/'project';pre=json.loads((d/'pre-import-source-files.json').read_text());old=json.loads((d/'pre-import-import-files.json').read_text())
 source=rows(p);imports=rows(p,'import');full=rows(p,'full')
 req(all(source.get(k)==v for k,v in pre.items()),'all pre-import source files unchanged')
 req(all(imports.get(k)==v for k,v in old.items()),'all inherited import files unchanged')
 add=set(source)-set(pre);ai=set(imports)-set(old)
 req(len(add)==26 and len(ai)==24 and all(k.startswith('.godot/imported/vinish-farmer-detail-body') for k in ai),'exact new imported asset closure')
 g=p/'art/native-r83-workers/vinish-farmer-detail-body.glb';b=g.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);binary=b[28+n:];extracted={}
 for im in j['images']:
  v=j['bufferViews'][im['bufferView']];raw=binary[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  q=g.parent/(g.stem+'_'+im['name']+'.jpg');h=hashlib.sha256(raw).hexdigest()
  req(q.is_file() and sha(q)==h,'embedded image extraction mismatch '+im['name']);extracted[q.name]=pin(q)
 req(len(extracted)==11,'all source embedded image bytes')
 scn=[k for k in ai if k.endswith('.scn')];req(len(scn)==1,'one actual native donor scene imported')
 req(all((d/x).read_text().strip()=='0' for x in ['actual-import.exit','check-only.exit','view-check-only.exit']),'asset import/check-only exit PASS')
 log=(d/'actual-import.log').read_text();req(not any(k in log for k in ['SCRIPT ERROR','Parse Error','ERROR:']),'no native import errors')
 for x in ['check-only.log','view-check-only.log']:
  req(not any(k in (d/x).read_text() for k in ['SCRIPT ERROR','Parse Error','ERROR:']),'no check-only syntax errors')
 _,bs,bi,bf,_,_=audit(base)
 for name,r in [('source-files.json',source),('import-files.json',imports),('full-files.json',full)]:write(d/name,r)
 result={'schema':'vc-r84-native-worker-source-imported/1','base_canonical_receipt_sha256':sha(base/'target-receipt.json'),'base_unchanged':True,'pre_import_receipt_sha256':sha(d/'pre-import-receipt.json'),'seal_recipe_sha256':sha(Path(__file__)),'source':manifest(source),'imports':manifest(imports),'full':manifest(full),'source_inventory_sha256':sha(d/'source-files.json'),'import_inventory_sha256':sha(d/'import-files.json'),'full_inventory_sha256':sha(d/'full-files.json'),'pre_existing_source_unchanged':True,'pre_existing_imports_unchanged':True,'new_import_source_files':{k:source[k] for k in sorted(add)},'new_import_files':{k:imports[k] for k in sorted(ai)},'actual_donor_scene_import':{'path':scn[0],**pin(p/scn[0])},'exact_embedded_extracted_jpeg_files':extracted,'actual_asset_import':True,'actual_import_exit':0,'actual_import_log_sha256':sha(d/'actual-import.log'),'actual_helper_check_only_exit':0,'actual_helper_check_only_log_sha256':sha(d/'check-only.log'),'actual_view_check_only_exit':0,'actual_view_check_only_log_sha256':sha(d/'view-check-only.log'),'actual_game_runtime':False,'actual_visual_binding':False,'browser':False,'export':False,'deploy':False}
 write(d/'source-receipt.json',result);print(json.dumps({'receipt_sha256':sha(d/'source-receipt.json'),'source':result['source'],'imports':result['imports'],'full':result['full'],'actual_donor_scene_import':result['actual_donor_scene_import'],'new_import_source_files':len(add),'new_import_files':len(ai),'embedded_exact_jpeg':len(extracted)},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('target',type=Path);p.add_argument('--base',type=Path,default=BASE);a=p.parse_args();seal(a.target,a.base)
