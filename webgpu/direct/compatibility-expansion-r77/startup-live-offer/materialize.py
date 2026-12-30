from pathlib import Path
import argparse,hashlib,json,shutil,sys,importlib.util
HERE=Path(__file__).resolve().parent
r74=Path('/tmp/vc-r74-prep/four-native-product-web/materialize.py')
spec=importlib.util.spec_from_file_location('r74',r74);base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
ROOT=base.BASE
need,sha,rows,manifest,write=base.need,base.sha,base.rows,base.manifest,base.write
def materialize(dst,proof):
 src,imports,full,raw=base.audit()
 dst=dst.absolute();need(not dst.exists() and dst.parent.is_dir() and str(dst.resolve()).startswith('/workspace/scratch/') and not dst.resolve().is_relative_to(ROOT.resolve()),'fresh independent scratch destination')
 size=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file());need(shutil.disk_usage(dst.parent).free>=size+128*1024**2,'disk guard')
 dst.mkdir();p=dst/'project';shutil.copytree(ROOT,p,copy_function=shutil.copy2);need(rows(p,'full')==full,'exact copied source')
 for f in ROOT.rglob('*'):
  if f.is_file():
   g=p/f.relative_to(ROOT);need((f.stat().st_dev,f.stat().st_ino)!=(g.stat().st_dev,g.stat().st_ino),'no hardlinks')
 changed={}
 for f in (HERE/'native').glob('*.gd'):
  if f.name.startswith('proof_') and not proof:continue
  shutil.copy2(f,p/f.name);changed[f.name]=sha(f)
 if proof:
  cfg=p/'export_presets.cfg';s=cfg.read_bytes(); marker=b'proof_r62_native_lease.gd.uid"';need(s.count(marker)==1,'fixture export exclusion anchor')
  cfg.write_bytes(s.replace(marker,b'proof_r62_native_lease.gd.uid,proof_r77_native_combined.gd,proof_r77_native_combined.gd.uid"'));changed[cfg.name]=sha(cfg)
 need(rows(p,'full')=={**full,**changed} and rows(p,'import')==imports and rows(ROOT,'full')==full,'exact additive closure; no base modification')
 for n in ['data','cache','config']:(dst/n).mkdir()
 rec={'schema':'vc-r77-native-live-intent-source-target/1','source':manifest(rows(p)),'imports':manifest(imports),'full':manifest(rows(p,'full')),'base_source':manifest(src),'changes':changed,'proof_only':proof,'proof_export_excluded':proof,'actual_run':False,'actual_gpu':False,'actual_export':False,'web_files':{x.name:sha(x) for x in sorted((HERE/'web').glob('*.mjs'))},'project':str(p)}
 write(dst/'target-receipt.json',rec);print(json.dumps({**rec,'receipt_sha256':sha(dst/'target-receipt.json')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('dst',type=Path);p.add_argument('--proof',action='store_true');a=p.parse_args()
 try:materialize(a.dst,a.proof)
 except Exception as e:sys.exit(str(e))
