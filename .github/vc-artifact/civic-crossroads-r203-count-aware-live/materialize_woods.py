"""Ephemeral hosted exact tree source acquisition; no simulation/GLB fake."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
D=Path(__file__).resolve().parent
assert os.environ.get("GITHUB_ACTIONS")=="true" and len(sys.argv)==3
asset,three=map(Path,sys.argv[1:])
J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
A=J(D/'woodland-acquisition-receipt.json');de=J(D/'woodland-decoder-receipt.json');cpu=J(D/'woodland-actual-decoder-audit.json');p=J(D/'woods-source-pins.json')
for f,k in [('woodland-acquisition-receipt.json','acquisition'),('woodland-decoder-receipt.json','decoder'),('woodland-actual-decoder-audit.json','cpu_actual_decode')]:
 assert H((D/f).read_bytes())==p[k]
assert A['license']=='CC0-1.0' and A['total_actual_bytes']==1758648 and not cpu['actual_visual_admission']
assert cpu['acquisition_receipt_sha']==p['acquisition'] and cpu['decoder_receipt_sha']==p['decoder']
assert de['package']['version']=='0.188.0'
known=['scots-pine-lod2.glb','norway-spruce-lod2.glb','european-beech-lod2.glb']
x=next(r for r in cpu['actual_rows'] if r['file']=='apple-tree-lod2.glb');assert x['actual_degenerate_triangles']==1032
existing=J(asset/'verified-assets.json');assert existing['schema']=='vc-r185-actual-assets-materialized-v1'
files=existing['files']
# Existing R187 local decoder assets must be exact same pinned package bytes;
# do not use an unverified new renderer/decoder version.
for r in de['rows']:
 b=(three/r['source_package_path'].removeprefix('package/')).read_bytes()
 assert len(b)==r['bytes'] and H(b)==r['sha256']
 old=files['tevy-decoders/'+r['file']]
 assert old=={'bytes':r['bytes'],'sha256':r['sha256']} and (asset/'tevy-decoders'/r['file']).read_bytes()==b
for name in known:
 r=next(row for row in A['rows'] if row['file']==name)
 q=next(row for row in cpu['actual_rows'] if row['file']==name)
 assert q['sha256']==r['sha256'] and q['actual_degenerate_triangles']==0 and q['actual_decoded_triangles']==r['triangles']
 slug=name.removesuffix('-lod2.glb')
 mf='woodland-'+slug+'.metadata.json';mb=(D/mf).read_bytes();assert H(mb)==p['metadata'][mf]
 meta=json.loads(mb);assert meta['slug']==slug and meta['license']=='CC0-1.0'
 assert r['source_url']=='https://tevy.dev'+r['path'] and r['path'].startswith('/models/'+slug+'/v1/')
 b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize',str(r['bytes']),r['source_url']])
 assert len(b)==r['bytes'] and H(b)==r['sha256']
 for path,data in [('woodland/'+name,b),('woodland/'+slug+'.metadata.json',mb)]:
  dst=asset/path;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();dst.write_bytes(data)
  files[path]={'bytes':len(data),'sha256':H(data)}
existing['current_woods_source_verified']=True
existing['woodland_private_visual_pending']=True
existing['woods_source_pins_sha256']=H((D/'woods-source-pins.json').read_bytes())
existing['apple_held_source_geometry_degenerate']=True
(asset/'verified-assets.json').write_text(json.dumps(existing,indent=2,sort_keys=True)+'\n')
