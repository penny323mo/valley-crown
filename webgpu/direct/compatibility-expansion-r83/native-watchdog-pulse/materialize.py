from pathlib import Path
import hashlib,json,shutil,sys,argparse
D=Path(__file__).resolve().parent
B=Path('/workspace/scratch/539b1a9434de/vc-r82-four-combined-environment-source')
PIN='4592662d6ceb5c4854770387912a211b542c6fb3a9af8200313baf8771b3bad8'
SOURCE=[2000,'1403e1601d1f3973dd7ae3b3bf77746c0d6983f52077c506f5538afb38d82e75']
IM=[514,'d131dd6b652cbaaa48583f62c89c85ca175f774af4dd35f1eb758411b6e9d782']
FULL=[2590,'cae65a4690aa84eac769e526a409255d63925117e5d4b765ff72bc5ac53d11bb']
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p,mode='source'):
 out={}
 for f in p.rglob('*'):
  need(not f.is_symlink(),'unexpected symlink')
  if not f.is_file():continue
  rel=f.relative_to(p)
  if mode=='source' and any(x.startswith('.') for x in rel.parts):continue
  if mode=='import' and rel.parts[:2]!=('.godot','imported'):continue
  out[str(rel)]=sha(f)
 return out
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,q):
 with p.open('x') as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
def audit():
 need(sha(B/'source-receipt.json')==PIN,'exact R82 source receipt')
 r=json.loads((B/'source-receipt.json').read_text());need(r['actual_new_asset_import'] and r['actual_check_only_exit']==0 and not r['actual_game_runtime'] and r['preexisting_imports_unchanged'],'actual R82 asset-only import scope')
 p=B/'project';a=rows(p);i=rows(p,'import');f=rows(p,'full')
 need(manifest(a)==SOURCE and manifest(i)==IM and manifest(f)==FULL,'exact R82 source/import/full')
 need(a['frontier_r51_spacing_view.gd']=='48bb093f79a81a42914da1e1abab0efeb235ab8718a2d66567b9042c49a91730' and a['frontier_r77_startup_transition_bridge.gd']=='6024bcfa77cea81c15527054d658a973eef4b3ad5bfb201423c0b5f3617ead7e','exact old view/bridge')
 need('f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b' in (p/'frontier_r53_spacing_current_terrain.gd').read_text(),'exact native new current shader pin')
 return p,a,i,f
def prepare(dst,proof):
 p,a,i,f=audit();dst=dst.absolute();need(not dst.exists() and dst.parent.is_dir() and str(dst.resolve()).startswith('/workspace/scratch/') and not dst.resolve().is_relative_to(p.resolve()),'fresh isolated destination')
 need(shutil.disk_usage(dst.parent).free>=sum(q.stat().st_size for q in p.rglob('*') if q.is_file())+128*1024**2,'disk guard')
 dst.mkdir();c=dst/'project';shutil.copytree(p,c,copy_function=shutil.copy2);need(rows(c,'full')==f,'exact copy')
 for n in p.rglob('*'):
  if n.is_file():
   q=c/n.relative_to(p);need((n.stat().st_dev,n.stat().st_ino)!=(q.stat().st_dev,q.stat().st_ino),'no hardlinks')
 delta={}
 for n in (D/'native').glob('*.gd'):
  if n.name.startswith('proof_') and not proof:continue
  shutil.copy2(n,c/n.name);delta[n.name]=sha(n)
 if proof:
  cfg=c/'export_presets.cfg';raw=cfg.read_bytes();marker=b'proof_r62_native_lease.gd.uid"';need(raw.count(marker)==1,'exact proof exclusion anchor')
  cfg.write_bytes(raw.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r83_native_watchdog_pulse.gd,proof_r83_native_watchdog_pulse.gd.uid"'));delta[cfg.name]=sha(cfg)
 need(rows(c,'full')=={**f,**delta} and rows(c,'import')==i and rows(p,'full')==f,'exact new delta and base untouched')
 for n in ['data','cache','config']:(dst/n).mkdir()
 r={'schema':'vc-r83-native-watchdog-pulse-source-target/1','base_receipt_sha256':PIN,'source':manifest(rows(c)),'imports':IM,'full':manifest(rows(c,'full')),'changes':delta,'proof_only':proof,'proof_export_excluded':proof,'actual_native_run':False,'actual_gpu':False,'actual_export':False,'project':str(c),'web_source_files':{n.name:sha(n) for n in (D/'web').glob('*.mjs')}}
 write(dst/'target-receipt.json',r);print(json.dumps({**r,'receipt_sha256':sha(dst/'target-receipt.json')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('target',type=Path);p.add_argument('--proof',action='store_true');a=p.parse_args()
 try:prepare(a.target,a.proof)
 except Exception as e:sys.exit(str(e))
