"""Private exact Pages-shaped source surrogate. No browser or remote writes."""
from pathlib import Path
import json,hashlib,re,os,sys,posixpath
D=Path(__file__).resolve().parent; ROOT=D.parent.parent
assert len(sys.argv) in (2,5), 'materialize.py OUT [EXACT_SITE BASELINE_MANIFEST CAPACITY_AUDIT]'
B=Path(sys.argv[2]).resolve() if len(sys.argv)==5 else ROOT/'recovery-current-safe-combined-art-selected-static-LF-RETRY-SOURCE/local-exact-LF-reconstruction'
M=Path(sys.argv[3]).resolve() if len(sys.argv)==5 else B.parent/'local-exact-LF-reconstruction-materialization.json'
A=Path(sys.argv[4]).resolve() if len(sys.argv)==5 else D.parent/'actual-package-capacity-source-audit.json'
H=lambda b:hashlib.sha256(b).hexdigest(); J=lambda p:json.loads(p.read_bytes()); row=lambda b:{'bytes':len(b),'sha256':H(b)}
assert H(M.read_bytes())=='cfd8bf5d442246a7dcb4247cb4d83c6549253a264ebdd2e7d1ff63cfcf46346d'
assert H(A.read_bytes())=='d0841e2938293ed58d80e3293070de49a2612c3267fe66924891b92860aa5b27'
m,a=J(M),J(A);assert not m['public'] and not a['public'] and len(m['files'])==683
assert set(m['files'])=={x.relative_to(B).as_posix() for x in B.rglob('*') if x.is_file()}
for n,p in m['files'].items(): assert row((B/n).read_bytes())==p,n
oldPack={'bytes':24626896,'sha256':'1447abea8932fca97af72402624eb06847bf79677c97a78cb79a076ea73f5d55'}
newPack=m['files']['index.pck'];assert newPack=={'bytes':57938828,'sha256':'4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4'} and newPack!=oldPack
eng=a['existing_public_engine_bytes_exact']; assert len(eng)==4 and all(m['files'][n]==v for n,v in eng.items())
remove=a['removed_vendor'];keep=a['retained_vendor'];assert len(remove)==432 and len(keep)==66 and not set(remove)&set(keep) and all(m['files'][n]==v for n,v in {**remove,**keep}.items())
assert {n for n in m['files'] if n.startswith('vendor/three/')}==set(remove)|set(keep)
oldEngine='../../builds/vc-561fdd2865e3/index'; html=(B/'index.html').read_bytes()
assert html.count(b'<script src="index.js"></script>')==1
html=html.replace(b'<script src="index.js"></script>',f'<script src="{oldEngine}.js"></script>'.encode())
q=re.search(rb'const GODOT_CONFIG = (\{[^\n]+\});',html);assert q
cfg=json.loads(q.group(1));assert cfg['executable']=='index' and cfg['fileSizes']=={'index.pck':newPack['bytes'],'index.wasm':eng['index.wasm']['bytes']} and cfg['persistentPaths']==[] and cfg['args']==[] and 'mainPack' not in cfg and not cfg.get('serviceWorker')
oldCfg=cfg.copy();cfg={**cfg,'executable':oldEngine,'mainPack':'index.pck','fileSizes':{'index.pck':newPack['bytes'],oldEngine+'.wasm':eng['index.wasm']['bytes']}}
html=html[:q.start(1)]+json.dumps(cfg,separators=(',',':')).encode()+html[q.end(1):]
assert b'<base' not in html and b'<script src="index.js"></script>' not in html and html.count(f'{oldEngine}.js'.encode())==1
new={n:p for n,p in m['files'].items() if n not in eng and n not in remove};new['index.html']=row(html)
assert len(new)==247 and len(new)==683-432-4
size=sum(v['bytes'] for v in new.values());assert size==a['projected_new_route_bytes']+len(html)-m['files']['index.html']['bytes']
identity=H(json.dumps(new,sort_keys=True,separators=(',',':')).encode());prefix=f'webgpu/{identity}/'; donor='builds/vc-561fdd2865e3/'
assert posixpath.normpath(prefix+oldEngine+'.js')==donor+'index.js' and posixpath.normpath(prefix+cfg['mainPack'])==prefix+'index.pck'
files={**{prefix+n:p for n,p in new.items()},**{donor+n:p for n,p in eng.items()}}
# This is not the old website; only exact old donor engine bytes in a separate path.
# The old PCK route is explicitly denied by the QA server, not copied or opened.
man={'schema':'vc-private-new-engine-pages-compact-two-route/1','actual_combined_browser_test_pending':True,'actual_pck_sha256':newPack['sha256'],'route_manifest_sha256':identity,'route_prefix':prefix,'engine_donor_prefix':donor,'old_pck_negative_only':{'path':donor+'index.pck',**oldPack},'legacy_public_pin':{'main':a['legacy_release_actual_main'],'run':a['legacy_site_actual_run'],'job':a['legacy_site_actual_job'],'files':a['legacy_site_actual_exact_files'],'bytes':a['legacy_site_actual_exact_bytes']},'baseline_materialization_sha256':H(M.read_bytes()),'capacity_audit_sha256':H(A.read_bytes()),'unchanged_new_route_paths':len(new)-1,'changed_new_route_paths':['index.html'],'removed_vendor_paths':remove,'new_route_bytes':size,'projected_combined_bytes':size+a['legacy_site_actual_exact_bytes'],'projected_headroom_decimal1GB':1000000000-size-a['legacy_site_actual_exact_bytes'],'old_and_new_pck_distinct':True,'actual_engine_browser_verified':False,'public':False,'files':files}
assert man['projected_headroom_decimal1GB']>8000000
out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
site=out/'site';site.mkdir()
for n,p in files.items():
 f=site/n;f.parent.mkdir(parents=True,exist_ok=True)
 if n==prefix+'index.html':f.write_bytes(html)
 else:
  rel=n[len(prefix):] if n.startswith(prefix) else n[len(donor):]
  os.link(B/rel,f)
 assert row(f.read_bytes())==p
assert {x.relative_to(site).as_posix() for x in site.rglob('*') if x.is_file()}==set(files)
(out/'compact-manifest.json').write_bytes((json.dumps(man,sort_keys=True,indent=2)+'\n').encode('utf-8'))
print(json.dumps({k:v for k,v in man.items() if k not in ('files','removed_vendor_paths')},indent=2))
