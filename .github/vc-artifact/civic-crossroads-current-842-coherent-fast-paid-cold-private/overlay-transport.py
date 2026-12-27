#!/usr/bin/env python3
"""Source-only compact exact delta for immutable corrected 833; reuse actual tracked atlas chunks."""
from pathlib import Path,PurePosixPath
import base64,hashlib,json,sys,os,zipfile,io,stat,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
ROW=lambda b:dict(bytes=len(b),sha256=H(b))
BASE='52b1961eb33c6db2c9279b2eb99f4fb3bf64db163c7066c547da58c33f72d9a2'
PCK='b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'
ATLAS='assets/nonwood/r286b-ironstone/'
TRACKED='.github/vc-artifact/civic-crossroads-current-r286b-real-mineral-frozen-signed-private'
PIN={'albedo.png':(1595490,'6301181fd2adeb72602e16a65b0651ef122724d05a9b7528aafb2478bdbe992c'),'normal.png':(544851,'7d80b814139222b876b4d62a7cda86f95d456c420a42273cd03fef51d0f979d3'),'arm.png':(262773,'ac2d8e3c03f8900947d2fb582ddba0c626a41d7f876096b37c4be7390cad4788')}
def valid(n):
 q=PurePosixPath(n);return n==q.as_posix() and not q.is_absolute() and '..' not in q.parts and '\\' not in n and ':' not in n and bool(q.name)
def inventory(p):
 assert p.is_dir() and not p.is_symlink() and not any(x.is_symlink()for x in p.rglob('*'))
 return {x.relative_to(p).as_posix():ROW(x.read_bytes())for x in p.rglob('*')if x.is_file()}
def manifest(b,base=False):
 x=json.loads(b);assert x['private'] and not x['public'] and not x['publish'] and len(x['files'])==x['file_count'] and sum(r['bytes']for r in x['files'].values())==x['payload_bytes'] and all(valid(n)for n in x['files']) and len({n.casefold()for n in x['files']})==len(x['files'])
 assert x['files']['index.pck']=={'bytes':57966004,'sha256':PCK}
 if base:assert H(b)==BASE and x['file_count']==833
 return x
def delta(base,final):
 old=base['files'];new=final['files'];assert set(old)<=set(new)
 change={n for n,v in old.items()if v!=new[n]};adds=set(new)-set(old)
 # Exact unchanged simulation + engine + all other original source assets.
 assert 'index.pck' not in change and 'index.html' not in change and all(not n.endswith(('.wasm','.pck','.glb'))for n in change|adds)
 assert all(new[n]=={'bytes':v[0],'sha256':v[1]} for n,v in [(ATLAS+k,v)for k,v in PIN.items()])
 assert set(ATLAS+k for k in PIN)<=adds
 assert 'runtime/current-nonwood-stock-pilot.mjs' in change and 'runtime/premium-current-console.css' in change and new['runtime/premium-current-console.css']['sha256']=='bfd6f1878a8d3a629676ab986e3e0094ca6bbe09e42385b8b332a59cef701bc1' and new['runtime/battle-console-portraits.mjs']==old['runtime/battle-console-portraits.mjs']
 return change,adds
def encode(bp,bm,fp,fm,finalsha,out):
 b=bm.read_bytes();f=fm.read_bytes();assert H(f)==finalsha;old=manifest(b,True);new=manifest(f);assert inventory(bp)==old['files'] and inventory(fp)==new['files'];ch,ad=delta(old,new)
 atlas={ATLAS+k for k in PIN};files=(ch|ad)-atlas
 # Compressed small actual source delta; no atlas retransmission, no native PCK.
 q=io.BytesIO()
 with zipfile.ZipFile(q,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,data in [('manifest.json',f)]+[(n,(fp/n).read_bytes())for n in sorted(files)]:
   i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 raw=q.getvalue();s=base64.b64encode(raw);assert not out.exists();out.mkdir();
 chunks={}
 for j,i in enumerate(range(0,len(s),48000)):
  n=f'overlay-{j:03d}.b64';b=s[i:i+48000]+b'\n';(out/n).write_bytes(b);chunks[n]=ROW(b)
 rec={'schema':'vc-current-833-fast-coherent-private-exact-overlay/1','private':True,'public':False,'publish':False,'base_manifest_sha256':BASE,'final_manifest_sha256':finalsha,'pck_sha256':PCK,'final_file_count':new['file_count'],'final_payload_bytes':new['payload_bytes'],'actual_overlay_raw':ROW(raw),'chunks':chunks,'changed':sorted(ch),'added':sorted(ad),'actual_prior_atlas_paths_no_retransfer':sorted(atlas)}
 (out/'overlay-transport.json').write_bytes((json.dumps(rec,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(rec,sort_keys=True))
def apply(bp,bm,transport,transportsha,repo,out):
 b=bm.read_bytes();old=manifest(b,True);assert inventory(bp)==old['files'];r=(transport/'overlay-transport.json').read_bytes();assert H(r)==transportsha;t=json.loads(r);assert t['schema']=='vc-current-833-fast-coherent-private-exact-overlay/1' and t['private'] and not t['public'] and not t['publish'] and t['pck_sha256']==PCK and t['base_manifest_sha256']==BASE and not out.exists()
 raw=base64.b64decode(b''.join((transport/n).read_bytes()[:-1] for n,v in sorted(t['chunks'].items()) if ROW((transport/n).read_bytes())==v),validate=True);assert ROW(raw)==t['actual_overlay_raw']
 atlas={ATLAS+k for k in PIN}
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  f=z.read('manifest.json');assert H(f)==t['final_manifest_sha256'];new=manifest(f);ch,ad=delta(old,new);assert sorted(ch)==t['changed'] and sorted(ad)==t['added'] and sorted(atlas)==t['actual_prior_atlas_paths_no_retransfer'] and new['file_count']==t['final_file_count'] and new['payload_bytes']==t['final_payload_bytes'] and set(z.namelist())=={'manifest.json'}|((ch|ad)-atlas)
  src=repo/TRACKED;assert (src/'SHA256SUMS').is_file();sums={n:h for h,n in [x.split('  ',1)for x in (src/'SHA256SUMS').read_text(encoding='utf8').splitlines()]}
  actual={}
  for name,p in PIN.items():
   paths=sorted(k for k in sums if k.startswith('atlas-'+name+'-') and k.endswith('.b64'));assert paths and paths==[f'atlas-{name}-{j:03d}.b64'for j in range(len(paths))]
   chunks=[]
   for n in paths:
    x=(src/n).read_bytes();assert H(x)==sums[n] and x.endswith(b'\n');chunks.append(x[:-1])
   bb=base64.b64decode(b''.join(chunks),validate=True);assert ROW(bb)==new['files'][ATLAS+name] and ROW(bb)==dict(bytes=p[0],sha256=p[1]);actual[ATLAS+name]=bb
  out.mkdir();pkg=out/'package';pkg.mkdir()
  for n in sorted(new['files']):
   p=pkg/n;p.parent.mkdir(parents=True,exist_ok=True)
   if n in actual:bb=actual[n];p.write_bytes(bb)
   elif n in ch|ad:bb=z.read(n);assert ROW(bb)==new['files'][n];p.write_bytes(bb)
   else:os.link(bp/n,p)
  assert inventory(pkg)==new['files'];(out/'manifest.json').write_bytes(f)
  print('Exact combined private immutable closure plus small overlay current native PCK unchanged',H(f),new['file_count'],new['payload_bytes'])
if __name__=='__main__':
 if sys.argv[1]=='encode':encode(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]),sys.argv[6],Path(sys.argv[7]))
 elif sys.argv[1]=='apply':apply(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),sys.argv[5],Path(sys.argv[6]),Path(sys.argv[7]))
 else:raise SystemExit('encode/apply')
