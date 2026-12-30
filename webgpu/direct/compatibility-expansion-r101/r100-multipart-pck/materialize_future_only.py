"""Future explicitly authorized local private multipart stage construction.
NOT executed in this lane. No network/publish/CI. Stream exact original bytes."""
import argparse,hashlib,json,shutil
from pathlib import Path
D=Path(__file__).parent;O=D/'overlay';S=Path('/workspace/scratch/539b1a9434de/vc-r100-native-only-stage')
RECEIPT='437338c313bef47fa14700799e737c89a0427492b0137a20ae7aa31499fc018e'
ORIGINAL='1047ddf038426af7df7383d4abe9f4e35065ac6cfb30df6c1643257892143054'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def safe(n):return not Path(n).is_absolute() and all(x not in ('','.','..') for x in n.split('/')) and '\\' not in n
def execute(dest):
 need(sha(D/'source-receipt.json')==RECEIPT and sha(S/'stage-receipt.json')==ORIGINAL,'exact source and original stage receipts')
 r=json.loads((D/'source-receipt.json').read_text());need(not r['actual_pack_chunks_written'] and not r['actual_runtime'] and not r['public'],'exact source-only status')
 need(all(safe(n) and pin(O/n)==p for n,p in r['files'].items()),'exact immutable overlay files')
 need(set(r['files'])=={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()},'exact overlay closure')
 need(not dest.exists() and dest.parent.is_dir() and not dest.resolve().is_relative_to(S.resolve()),'new independent stage only')
 manifest_path=next(x for x in r['files'] if x.startswith('native-only-manifest-'))
 m=json.loads((O/manifest_path).read_text());parts_path=O/m['multipart']['path'];need(pin(parts_path)=={k:m['multipart'][k] for k in ('bytes','sha256')},'exact partition index')
 parts=json.loads(parts_path.read_text());p=S/m['pack']['path'];need(pin(p)=={k:m['pack'][k] for k in ('bytes','sha256')} and parts['pack']==m['pack'],'exact original PCK source')
 need(shutil.disk_usage(dest.parent).free>=p.stat().st_size+m['wasm']['bytes']+32*1024*1024,'independent stage disk headroom')
 # Native required original non-pack data from actual R96 stage. Do not copy
 # superseded HTML/JS/manifest/boot/full PCK or duplicate old versions.
 authored=[m['wasm']['path'],*[m['stem']+x for x in ('.apple-touch-icon.png','.icon.png','.png','.audio.position.worklet.js','.audio.worklet.js')], 'passive-host-source.json',*[n for n in m['files'] if n not in r['files']]]
 need(len(set(authored))==len(authored) and all(safe(n) and (S/n).is_file() for n in authored),'exact original engine companion closure')
 prior=json.loads((S/'stage-receipt.json').read_text())
 # stage receipt pins original file inventory; check exact rows where present.
 oldfiles=prior.get('files') or prior.get('stage_files')
 need(isinstance(oldfiles,dict),'original stage file inventory required')
 for n in authored:need(pin(S/n)=={k:oldfiles[n][k] for k in ('bytes','sha256')},'exact unchanged companion '+n)
 for n in m['files']:
  source=O/n if n in r['files'] else S/n;need(pin(source)==m['files'][n],'exact manifest runtime source '+n)
 dest.mkdir()
 for n in authored:
  q=dest/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/n,q);need(pin(q)==pin(S/n),'exact copied companion')
 for n,v in r['files'].items():
  q=dest/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(O/n,q);need(pin(q)==v,'exact copied overlay')
 h=hashlib.sha256();offset=0
 with p.open('rb') as f:
  for i,row in enumerate(parts['chunks']):
   need(safe(row['path']) and row['index']==i and row['offset']==offset and row['bytes']==min(parts['chunk_bytes'],p.stat().st_size-offset),'exact chunk index/extent')
   b=f.read(row['bytes']);need(len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],'exact source chunk SHA')
   q=dest/row['path'];q.parent.mkdir(parents=True,exist_ok=True)
   with q.open('xb') as out:out.write(b)
   need(pin(q)=={'bytes':row['bytes'],'sha256':row['sha256']},'exact written chunk')
   h.update(b);offset+=len(b)
  need(f.read(1)==b'' and offset==p.stat().st_size and h.hexdigest()==m['pack']['sha256'],'actual reconstructed logical whole SHA')
 need(not (dest/m['pack']['path']).exists(),'no uploaded/redundant full PCK')
 files={q.relative_to(dest).as_posix():pin(q) for q in sorted(dest.rglob('*')) if q.is_file()}
 need(all(v['bytes']<100*1024*1024 for v in files.values()),'all physical files below GitHub 100MiB ceiling')
 result={'schema':'vc-r99-actual-private-multipart-stage/1','source_receipt_sha256':RECEIPT,'original_stage_receipt_sha256':ORIGINAL,'actual_original_whole_pack_sha256':h.hexdigest(),'actual_original_pack_bytes':offset,'actual_binary_chunks_written':len(parts['chunks']),'same_logical_original_pack':True,'no_physical_full_pck':True,'actual_runtime':False,'actual_browser':False,'public':False,'entry':r['entry'],'stable_entry':'index.html','files':files}
 with (dest/'stage-receipt.json').open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 return {k:v for k,v in result.items() if k!='files'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--materialize-private-stage',type=Path);a=ap.parse_args()
 if not a.materialize_private_stage:print('Source-only, no chunks created');raise SystemExit(0)
 print(json.dumps(execute(a.materialize_private_stage),indent=2))
