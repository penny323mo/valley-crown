#!/usr/bin/env python3
import argparse,hashlib,json,shutil,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent/'vc-r83-four-watchdog-product-source'
TARGET_PIN='3d441c515f2401ceea9e2e36ea489b3f28d8b0e8f71737e928391d5cd5793454'
WORKER_PIN='ec139508ce4a5cae363e37ec194f0eb1cfe13707f9048e08b2de53ce02b9feb2'
def req(v,m):
 if not v:raise ValueError(m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def rows(p,mode='source'):
 out={}
 for f in p.rglob('*'):
  req(not f.is_symlink(),'no unadmitted links')
  if not f.is_file():continue
  rel=f.relative_to(p)
  if mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  if mode=='import' and rel.parts[:2]!=('.godot','imported'):continue
  out[str(rel)]=sha(f)
 return out
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def audit(base):
 req(sha(base/'target-receipt.json')==TARGET_PIN,'exact canonical R83 target')
 receipt=json.loads((base/'target-receipt.json').read_text())
 req(not receipt['actual_export'] and not receipt['proof_only'],'source-only canonical target')
 p=base/'project';ss=rows(p);ii=rows(p,'import');ff=rows(p,'full')
 req(manifest(ss)==receipt['source'] and manifest(ii)==receipt['imports'] and manifest(ff)==receipt['full'],'exact R83 source/import/full closure')
 req(sha(HERE/'source-proof.json')==WORKER_PIN,'exact frozen worker lane source proof')
 w=json.loads((HERE/'source-proof.json').read_text())
 for f,v in w['exact_r82_base'].items():
  if f=='frontier_r51_spacing_view.gd':continue # exact R83 target view audited above
  req(pin(p/f)==v,'shared exact native body/rig/selection source '+f)
 for f,label in [('asset-receipt.json','asset_receipt'),('frontier_r83_native_worker_detail.gd','helper'),('view-hooks.json','hooks'),('prepare_assets.py','recipe')]:req(pin(HERE/f)==w[label],'exact worker module '+f)
 a=json.loads((HERE/'asset-receipt.json').read_text())
 for f,r in a['assets'].items():req(pin(HERE/'art/native-r83-workers'/f)==r,'exact raw donor or cloth '+f)
 return p,ss,ii,ff,w,a
def prepare(base,dst,check):
 p,ss,ii,ff,w,a=audit(base)
 hook=json.loads((HERE/'view-hooks.json').read_text())
 v=(p/'frontier_r51_spacing_view.gd').read_text()
 for h in hook['hooks']:
  k=h['anchor'];req(v.count(k)==1,'exact additive R83 hook '+k)
  v=v.replace(k,h.get('before','')+k+h.get('after',''),1)
 for k in ['r83_worker_detail.tick(self)','r83_worker_detail.reset()','r83_worker_detail.receipt(self)','r82_native_architecture.tick(self)','r82_environment.refresh(self)']:req(v.count(k)==1,'one native lifecycle '+k)
 cfg=(p/'export_presets.cfg').read_text();m=list(re.finditer(r'^include_filter="([^"]*)"$',cfg,re.M));req(len(m)==1,'one export include')
 m=m[0];extra=['art/native-r83-workers/*.bin','art/native-r83-workers/SOURCE-CREDITS.md','art/native-r83-workers/ASSET-RECEIPT.json'];req(not any(i in m.group(1) for i in extra),'worker assets duplicate')
 cfg=cfg[:m.start(1)]+m.group(1)+','+','.join(extra)+cfg[m.end(1):]
 if check:print('CHECK_ONLY canonical R83 source/import/full, exact licensed worker assets and unique hooks PASS');return
 req(dst is not None and not dst.exists() and dst.parent.is_dir(),'fresh isolated output')
 dst.mkdir();target=dst/'project';shutil.copytree(p,target,copy_function=shutil.copy2)
 req(rows(target,'full')==ff,'exact independent pre-delta closure')
 (target/'frontier_r51_spacing_view.gd').write_text(v);(target/'export_presets.cfg').write_text(cfg)
 shutil.copy2(HERE/'frontier_r83_native_worker_detail.gd',target/'frontier_r83_native_worker_detail.gd')
 art=target/'art/native-r83-workers';art.mkdir()
 for f in a['assets']:shutil.copy2(HERE/'art/native-r83-workers'/f,art/f)
 shutil.copy2(HERE/'art/native-r83-workers/SOURCE-CREDITS.md',art/'SOURCE-CREDITS.md');shutil.copy2(HERE/'asset-receipt.json',art/'ASSET-RECEIPT.json')
 for name in ['cache','config','data']:(dst/name).mkdir()
 new=rows(target,'full');changed={k for k,v in ff.items() if new.get(k)!=v};added=set(new)-set(ff)
 req(changed=={'frontier_r51_spacing_view.gd','export_presets.cfg'} and len(added)==6,'exact R84 isolated source changes/additions')
 req(rows(target,'import')==ii and rows(p,'full')==ff,'preexisting import/source unchanged')
 result={'schema':'vc-r84-native-worker-source-target/1','base_target_receipt_sha256':TARGET_PIN,'worker_source_proof_sha256':WORKER_PIN,'reconstruction_recipe_sha256':sha(Path(__file__)),'source':manifest(rows(target)),'imports':manifest(rows(target,'import')),'full':manifest(new),'changed':{k:{'before':ff[k],'after':new[k]}for k in sorted(changed)},'added':{k:new[k] for k in sorted(added)},'base_unchanged':True,'actual_asset_import':False,'actual_game_runtime':False,'actual_browser':False,'export':False,'deploy':False}
 write(dst/'pre-import-source-files.json',rows(target));write(dst/'pre-import-import-files.json',ii);write(dst/'pre-import-full-files.json',new);write(dst/'pre-import-receipt.json',result)
 print(json.dumps({'target':str(dst),'pre_import_receipt_sha256':sha(dst/'pre-import-receipt.json'),'source':result['source'],'import':result['imports'],'full':result['full']},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('target',nargs='?',type=Path);p.add_argument('--base',type=Path,default=BASE);p.add_argument('--check-only',action='store_true');a=p.parse_args();prepare(a.base,a.target,a.check_only)
