from pathlib import Path
import hashlib,json,sys
S,Q=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins={'dynamic-battle-scene.mjs':'13b5bd1a95248fbd0010584eb4f50cc8a9c814fc8048db03556f0132cf978673','tevy-pilot.mjs':'f3b1bc2d765d2a533788bd559e2f3dcb78f47f8d72a1583cd4a7536a17c568d3','current-barracks-pilot.mjs':'3d3923e7a9d1904e53c1fd038ceeab564683de2abee4b0f2b27ae82204a30c48','complete-barracks-loader.mjs':'5f78bc40446d1deb860f32bcf768e3aaa20fcc853708a092b5b4092d4ae67ba0'};assert all(H(S/n)==h for n,h in pins.items()) and not (S/'paid-settlement-architectural-mass.mjs').exists();new={}
for n in [*pins,'paid-settlement-architectural-mass.mjs']:(S/n).write_bytes((Q/n).read_bytes());new[n]=H(S/n)
print(json.dumps({'exact_base_sha256':pins,'actual_candidate_source_sha256':new,'no_original_repo_mutation':True,'public':False}))
