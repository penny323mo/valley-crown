from pathlib import Path
import hashlib,json,sys,re,shutil
T,Q,O=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not O.exists();S=T/'runtime';q=json.loads((T/'transfer-manifest.json').read_bytes());base={'dynamic-battle-scene.mjs':'f9b49ea5c62b1fc4f7b99cb4ec3e8c3fda66ab4793d81d183b8d038576241cfd','tevy-pilot.mjs':'f3b1bc2d765d2a533788bd559e2f3dcb78f47f8d72a1583cd4a7536a17c568d3','complete-barracks-loader.mjs':'5f78bc40446d1deb860f32bcf768e3aaa20fcc853708a092b5b4092d4ae67ba0','current-barracks-pilot.mjs':'3d3923e7a9d1904e53c1fd038ceeab564683de2abee4b0f2b27ae82204a30c48'};assert all(H(S/n)==h for n,h in base.items()) and H(T/'actual-windows-webgpu-gate.json')==H(Q/'actual-windows-webgpu-gate.json');O.mkdir();files={};pending=['dynamic-battle-scene.mjs','bridge-client.mjs','battle-console.mjs','console-contract.mjs'];candidate=set(base)|{'paid-settlement-architectural-mass.mjs','current-nonwood-stock-pilot.mjs','actual-topology.mjs','actual-footprint-fit.mjs','bridge-client.mjs','tevy-catalog-loader.mjs','keep-court-architecture.mjs','fortified-keep-court.mjs','masonry-court-geometry.mjs','current-terrain-pbr-r193.mjs','current-architecture-contact.mjs','ground-contact-raster.mjs','market-hall-architecture.mjs','market-structure-geometry.mjs','mature-house-frontage-geometry.mjs','mature-house-frontage.mjs','mature-garrison-geometry.mjs','mature-garrison-frontage.mjs','mature-market-geometry.mjs','mature-market-frontage.mjs'}
while pending:
 n=pending.pop()
 if n in files:continue
 assert re.fullmatch(r'[a-z0-9_-]+\.mjs',n);f=(Q/n)if n in candidate else(S/n);b=f.read_bytes();h=H(f)
 if n not in candidate:assert q['files']['runtime/'+n]['sha256']==h
 (O/n).write_bytes(b);files[n]=h;pending+=re.findall(r"['\"]\./([\w.-]+\.mjs)['\"]",b.decode())
for n in ['battle-console.css']:
 f=S/n;assert H(f)==q['files']['runtime/'+n]['sha256'];shutil.copyfile(f,O/n)
shutil.copyfile(T/'site/index.icon.png',O/'actual-r191-icon.png');assert H(O/'actual-r191-icon.png')=='08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5';(O/'manifest.json').write_bytes((json.dumps(files,sort_keys=True,indent=2)+'\n').encode('utf-8'));print(json.dumps({'exact_base':base,'actual_bound_source_files':files,'explicit_gpu_candidate_source_only':True,'public':False}))
