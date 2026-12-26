"""Exact old 4P renderer runtime -> distinct source-only integrated runtime.
Do not use if newer terrain/flag/input files need a rebase. Preserve baseline."""
from pathlib import Path
import hashlib,json,shutil,re,sys
S,O=map(Path,sys.argv[1:]);D=Path(__file__).resolve().parent
assert not O.exists()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior={
 'dynamic-battle-scene.mjs':'f9b49ea5c62b1fc4f7b99cb4ec3e8c3fda66ab4793d81d183b8d038576241cfd',
 'tevy-pilot.mjs':'f3b1bc2d765d2a533788bd559e2f3dcb78f47f8d72a1583cd4a7536a17c568d3',
 'tevy-catalog-loader.mjs':'373b9ebfbadda2140440463cefe5cd259b7e463450269d7129582a14d03c5e62',
 'complete-barracks-loader.mjs':'5f78bc40446d1deb860f32bcf768e3aaa20fcc853708a092b5b4092d4ae67ba0',
 'current-barracks-pilot.mjs':'3d3923e7a9d1904e53c1fd038ceeab564683de2abee4b0f2b27ae82204a30c48',
 'bridge-client.mjs':'53541a982e2b43202af30c187a44514fe0d928fc4d894aa95216fcee86d50df7',
 'hosted-integrate.mjs':'4f06e28a80b5b0c241adbdc569058d8cf5c2afdb701f7835b7ea71fd5c823a9a',
 'paid-build-train-save.cjs':'2a032fd263f066be21253d1ffb246536530f12c6b92360989ae1204a6ac26ad4',
 'live-save-cycle.cjs':'eb6e440829ca4860ac6e32c9a04f87e9129d1db675b1c760216c9667d0ca74b4',
}
adds={'keep-court-architecture.mjs','paid-settlement-architectural-mass.mjs','current-nonwood-stock-pilot.mjs','actual-topology.mjs','actual-footprint-fit.mjs'}
assert all((S/n).is_file() and H(S/n)==h for n,h in prior.items()),'HOLD exact prior runtime: rebase needed'
assert all(not (S/n).exists() for n in adds),'HOLD pre-existing module must be reviewed'
# Runtime directory is bounded text/assets metadata only. No copy of PCK or browser tree.
origin={str(p.relative_to(S)):H(p) for p in S.rglob('*') if p.is_file()}
assert sum(p.stat().st_size for p in S.rglob('*') if p.is_file())<=12*1024*1024
shutil.copytree(S,O)
for n in prior.keys()|adds:shutil.copyfile(D/n,O/n)
new={str(p.relative_to(O)):H(p) for p in O.rglob('*') if p.is_file()}
assert set(new)==set(origin)|adds
assert all(new[n]==origin[n] for n in origin if n not in prior)
for n in prior.keys()|adds:
 if n.endswith('.mjs'):
  for k in re.findall(r"['\"]\./([\w.-]+\.mjs)['\"]",(O/n).read_text()):assert (O/k).exists(),k
print(json.dumps({'schema':'vc-r218c-exact-runtime-overlay-v1','previous':prior,'replacement':{n:new[n] for n in prior},'additions':{n:new[n] for n in adds},'exact_unchanged_paths':len(origin)-len(prior),'source_only':True,'public':False},sort_keys=True))
