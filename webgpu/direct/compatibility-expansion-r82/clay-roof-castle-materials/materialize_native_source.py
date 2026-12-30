#!/usr/bin/env python3
"""Exact R81 -> R82 architecture-only offline source reconstruction. No Godot."""
import argparse,hashlib,json,shutil,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
R80=HERE.parent.parent/'vc-r80-prep/native-paid-hall-hd'
BASE=HERE.parent.parent/'vc-r81-four-combined-product-source'
BASE_PINS={'source-receipt.json':'1623d131bf6c07938a5afebfcfbacc9bd32c462e7f361796f932411061d32700','source-files.json':'06b3658713c0d8e1252ec15408fd62d8e65e9fc0fc4715b08d7ef87f1a8b0551','import-files.json':'db0d25b4a677052ecb6fe446124690d1ab1fa2a92d638dc8f6b9ba492ca9c1d6','full-files.json':'dd62c714c289aa08e64a32abb35bdf8256449e6073ea3331d2ba130f8595d984'}
PROOF='8950ffee6464af3ba9dac567a76e77aab36ab586402b13e0b76efeadb8de7f92'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def req(x,msg):
 if not x:raise ValueError(msg)
def pin(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def inventory(p):
 rows={}
 for f in sorted(p.rglob('*')):
  req(not f.is_symlink(),'symlink out of scoped inventory: '+str(f))
  if f.is_file():rows[f.relative_to(p).as_posix()]=sha(f)
 return rows
def static(base,r80):
 for f,h in BASE_PINS.items():req(sha(base/f)==h,'base receipt pin '+f)
 expected=json.loads((base/'full-files.json').read_text());req(inventory(base/'project')==expected,'exact frozen full source/import inventory')
 req(sha(HERE/'source-proof.json')==PROOF,'exact architecture source receipt pin')
 r=json.loads((HERE/'source-proof.json').read_text())
 for f,h in r['exact_r81_source'].items():
  p=base/'project'/f
  # Source-proof keys use leaf names; actual Tevy scene is nested.
  if f=='tevy-castle-keep-lod1-standard.glb':p=base/'project/art/native-r76-title'/f
  req(pin(p)==h,'actual exact R81 source '+f)
 req(pin(HERE/'frontier_r82_native_architecture.gd')==r['helper'],'exact architecture helper')
 req(pin(HERE/'view-hooks.json')==r['hooks'],'exact architecture hooks')
 req(pin(HERE/'exact-map-manifest.json')==r['map_manifest'],'exact new official map manifest')
 for f,h in r['source_receipts'].items():req(pin(HERE/f)==h,'official metadata '+f)
 for label,root in [('reuse_r80_assets',r80/'art/native-r80-paid-halls'),('new_assets',HERE/'art/native-r82-architecture')]:
  for f,h in r[label].items():req(pin(root/f)==h,'exact raw texture '+f)
 req(pin(r80/'frontier_r80_native_paid_hall_hd.gd')==r['r80_base_helper'],'R80 source pin')
 req(sha(r80/'asset-audit.json')=='2adfec7ec490ffb4613cde539f002a3abb00798b347a0bcf28cdae839961b960','R80 provenance receipt')
 req(sha(r80/'art/native-r80-paid-halls/SOURCE-CREDITS.md')=='399255a56502ff1b6a89a62874dc0514d18b6743cc1b0c81ceae607cd1a436b8','R80 license notice')
 req(sha(HERE/'art/native-r82-architecture/SOURCE-CREDITS.md')=='921fc34babeacefa2748bbd7ccd89b94288db98db7dee7d457718ac0c4620636','R82 license notice')
 return expected,r

def materialize(base,r80,out,check_only):
 expected,r=static(base,r80)
 hooks=json.loads((HERE/'view-hooks.json').read_text())
 view=(base/'project/frontier_r51_spacing_view.gd').read_text();req(pin(base/'project/frontier_r51_spacing_view.gd')==hooks['base_reference'],'exact base view hooks')
 for h in hooks['hooks']:
  a=h['anchor'];req(view.count(a)==1,'unique hook '+a)
  view=view.replace(a,h.get('before','')+a+h.get('after',''),1)
 req(view.count('r82_native_architecture.tick(self)')==1 and view.count('r82_native_architecture.reset()')==1 and view.count('r82_native_architecture.receipt(self)')==1 and 'r80_paid_hall_hd' not in view,'single architecture helper closure')
 cfg=(base/'project/export_presets.cfg').read_text();matches=list(re.finditer(r'^include_filter="([^"]*)"$',cfg,re.M));req(len(matches)==1,'exact export include')
 extras=['art/native-r80-paid-halls/*.bin','art/native-r80-paid-halls/SOURCE-CREDITS.md','art/native-r80-paid-halls/SOURCE-MAPS.json','art/native-r82-architecture/*.bin','art/native-r82-architecture/SOURCE-CREDITS.md','art/native-r82-architecture/SOURCE-MAPS.json']
 m=matches[0];req(not any(x in m.group(1) for x in extras),'no stale duplicate art export include')
 cfg=cfg[:m.start(1)]+m.group(1)+','+','.join(extras)+cfg[m.end(1):]
 if check_only:
  print('CHECK_ONLY exact frozen R81 full inventory, exact source/asset pins and additive closure PASS; no files written')
  return
 req(out is not None and not out.exists(),'fresh isolated output required')
 out.mkdir(parents=True);project=out/'project'
 # Physical independent copy; no hard-link writes can contaminate frozen R81.
 shutil.copytree(base/'project',project,copy_function=shutil.copy2)
 (project/'frontier_r51_spacing_view.gd').write_text(view)
 (project/'export_presets.cfg').write_text(cfg)
 shutil.copy2(HERE/'frontier_r82_native_architecture.gd',project/'frontier_r82_native_architecture.gd')
 for label,root,manifest in [('native-r80-paid-halls',r80/'art/native-r80-paid-halls',r80/'asset-audit.json'),('native-r82-architecture',HERE/'art/native-r82-architecture',HERE/'exact-map-manifest.json')]:
  dest=project/'art'/label;dest.mkdir()
  for p in sorted(root.glob('*.bin')):shutil.copy2(p,dest/p.name)
  shutil.copy2(root/'SOURCE-CREDITS.md',dest/'SOURCE-CREDITS.md')
  if label.startswith('native-r80'):
   old=json.loads(manifest.read_text())
   payload={'schema':'vc-r80-public-source-map-provenance/1','assets':old['exact_2k_licensed_assets'],'asset_bytes':old['asset_bytes']}
   (dest/'SOURCE-MAPS.json').write_text(json.dumps(payload,indent=2)+'\n')
  else:shutil.copy2(manifest,dest/'SOURCE-MAPS.json')
  # Every actual export path is a pinned raw .bin, no runtime image import needed.
  expect=r['reuse_r80_assets' if label.startswith('native-r80') else 'new_assets']
  req({f.name:pin(f) for f in dest.glob('*.bin')}==expect,'candidate raw asset closure '+label)
 full=inventory(project);imports={k:v for k,v in full.items() if k.startswith('.godot/imported/')}
 source={k:v for k,v in full.items() if not k.startswith('.godot/')}
 changed={k for k in expected if expected[k]!=full.get(k)}
 added=set(full)-set(expected)
 req(changed=={'frontier_r51_spacing_view.gd','export_presets.cfg'},'only additive intended R81 source changes')
 req(len(added)==17 and 'frontier_r82_native_architecture.gd' in added and all(k=='frontier_r82_native_architecture.gd' or k.startswith('art/native-r80-paid-halls/') or k.startswith('art/native-r82-architecture/') for k in added),'exact new architecture file count')
 req(imports==json.loads((base/'import-files.json').read_text()),'frozen imports unchanged, new GDScript import not executed')
 req(inventory(base/'project')==expected,'base remains exact')
 for name,rows in [('full-files.json',full),('source-files.json',source),('import-files.json',imports)]:
  (out/name).write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
 result={'schema':'vc-r82-native-architecture-materialized-source/1','base_receipts':BASE_PINS,'architecture_proof_sha256':PROOF,'recipe_sha256':sha(Path(__file__)),'base_unchanged':True,'physical_independent_copy':True,'changed':{k:{'before':expected[k],'after':full[k]} for k in sorted(changed)},'added':{k:full[k] for k in sorted(added)},'inventory':{n:{'rows':len(rows),'sha256':sha(out/n)} for n,rows in [('full-files.json',full),('source-files.json',source),('import-files.json',imports)]},'actual_new_payload_bytes':r['total_architecture_payload_bytes'],'new_distinct_from_r80_bytes':r['new_distinct_payload_bytes'],'native_import_pending_for_new_script':True,'actual_game_runtime':False,'browser':False,'export':False,'deploy':False}
 (out/'source-receipt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'output':str(out),'receipt_sha256':sha(out/'source-receipt.json'),'changes':len(changed),'additions':len(added),'source_rows':len(source),'import_rows':len(imports),'full_rows':len(full)},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=BASE);p.add_argument('--r80',type=Path,default=R80);p.add_argument('output',type=Path,nargs='?');p.add_argument('--check-only',action='store_true');a=p.parse_args()
 materialize(a.base,a.r80,a.output,a.check_only)
